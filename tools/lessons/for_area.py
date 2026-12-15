#!/usr/bin/env python3
"""Print the lessons of the code areas a change touches (AA-1425 C). Stdlib only, read-only.

Every entry of skill/aa-lessons/lessons.md starts with an area tag, `- [area:db,booking] **principle** ...`
(skill/aa-lessons/SKILL.md section 3). This tool maps the paths a lane touches to areas and prints only the entries
tagged with one of them, so a lane (and the context pack of tools/workflows) reads tens of lessons instead of all.

  python3 tools/lessons/for_area.py --paths apps/AA-Booking/backend/migrations/bk-090_x.sql
  python3 tools/lessons/for_area.py --repo cis --paths frontend/app/admin/page.tsx services/x.py
  python3 tools/lessons/for_area.py --areas ship,ecs            # areas named directly
  python3 tools/lessons/for_area.py --list-areas                # the tag list, with the path rules

Paths are workspace-relative (apps/AA-CIS-App/...) or, with --repo, relative to that repo's root (a lane worktree).
The output is capped (--max entries, --max-chars characters); a last line says how many matching entries were left
out. Exit 0 always for a valid call (no match prints a note); 2 on a bad argument.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LESSONS = ROOT / "skill" / "aa-lessons" / "lessons.md"

# The area tags an entry may carry, with what each covers. skill/aa-lessons/SKILL.md lists the same tags
# (test_for_area.py checks that both lists agree) and tools/docs/check_lessons.py refuses any other tag.
AREAS: dict[str, str] = {
    "process": "how lanes, the orchestrator and the tech lead work together: briefs, plans, reports, hand steps",
    "test": "writing and running tests, verify before reporting done, flaky and time-dependent tests",
    "ship": "PRs, merge queue, ship tools, deploy order, Done rules",
    "ci": "GitHub Actions workflows, pre-push, gitleaks, required checks, CI runners",
    "ecs": "ECS exec scripts (ecsx), DB Migrate run-script, live data reads on Dev",
    "db": "migrations, roles and RLS, SQL and asyncpg, schema owners, integration tests on Postgres",
    "jobs": "job runner tables and workers (shared.job, booking.job, crm.job)",
    "infra": "Terraform, AWS accounts and services, IAM, secrets, cost",
    "llm": "LLM gateway, writers, judges, gates, panels, A/B, pipeline quality",
    "frontend": "admin, portal and CRM web pages, the UI kit, Vercel",
    "uat": "Playwright live checks, E2E identities, UAT videos, tools/uat",
    "docs": "docs pages, implementation notes, Jira, Linear and session records",
    "shell": "the local machine: zsh, WSL, RAM, MFA and AWS profiles, git worktrees",
    "ops": "operations that fit no narrower area",
    "cis-api": "AA-CIS-App backend (FastAPI api, worker)",
    "booking": "AA-Booking",
    "partner": "AA-Partner (CRM api and web, tenant portal)",
    "tripplanner": "AA-TripPlanner-Web",
}

REPOS = {"cis": "apps/AA-CIS-App", "booking": "apps/AA-Booking", "partner": "apps/AA-Partner",
         "tp": "apps/AA-TripPlanner-Web", "website": "apps/AA-Website", "infra": "infra/AA-CIS-Infra", "root": ""}

# (regex on the workspace-relative path, areas). Every rule that matches adds its areas.
PATH_RULES: list[tuple[str, tuple[str, ...]]] = [
    (r"^apps/AA-CIS-App/", ("cis-api",)),
    (r"^apps/AA-Booking/", ("booking",)),
    (r"^apps/AA-Partner/", ("partner",)),
    (r"^apps/AA-TripPlanner-Web/", ("tripplanner",)),
    (r"^apps/AA-Website/", ("frontend",)),
    (r"^infra/AA-CIS-Infra/", ("infra",)),
    (r"(^|/)(migrations|db/migrations)/|\.sql$|(^|/)db/", ("db",)),
    (r"(^|/)tests?/|(^|/)test_[^/]*$|_test\.py$|\.test\.[cm]?[jt]sx?$|\.spec\.ts$", ("test",)),
    (r"(^|/)(frontend|web|portal)/|(^|/)_kit/|\.(tsx|jsx|css)$", ("frontend",)),
    (r"(^|/)e2e/|^tools/uat/", ("uat",)),
    (r"(^|/)\.github/(workflows|scripts|actions)/|(^|/)scripts/pre-push\.sh$|^\.githooks/", ("ci",)),
    (r"^tools/github/", ("ship",)),
    (r"^tools/ecs/|(^|/)db/scripts/", ("ecs",)),
    (r"(^|/)(llm_client|llm|writer|writers|judge|judges|gates?|acp_contract|ground_truth|pipeline)(/|_[^/]*\.py$)",
     ("llm",)),
    (r"(^|/)jobs?/|(^|/)job_[^/]*\.py$", ("jobs",)),
    (r"\.tf$|(^|/)terraform/|(^|/)modules/|(^|/)accounts/", ("infra",)),
    (r"(^|/)docs/|\.md$", ("docs",)),
    (r"^\.claude/|^tools/workflows/|^skill/|^\.kiro/", ("process",)),
    (r"^tools/(session|linear)/", ("process", "docs")),
]

TAG_RE = re.compile(r"^- \[area:([a-z0-9,-]+)\] ")


def areas_for_path(path: str, repo: str | None = None) -> list[str]:
    """The areas of one path: workspace-relative, or relative to --repo's root."""
    p = path.strip()
    while p.startswith("./"):
        p = p[2:]
    if repo is not None:
        base = REPOS[repo]
        p = f"{base}/{p}" if base else p
    out: list[str] = []
    for rx, tags in PATH_RULES:
        if re.search(rx, p):
            out += [t for t in tags if t not in out]
    return out


def parse_entries(text: str) -> list[tuple[list[str], str]]:
    """(tags, entry text with its continuation lines) of every top-level bullet under a `## ` section."""
    entries: list[tuple[list[str], list[str]]] = []
    in_section = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_section = True
            continue
        if not in_section:
            continue
        if line.startswith("- "):
            m = TAG_RE.match(line)
            entries.append(((m.group(1).split(",") if m else []), [line]))
        elif entries and line.strip() and not line.startswith(">"):
            entries[-1][1].append(line)
        elif not line.strip() and entries:
            entries.append(([], []))  # a blank line closes the entry; empty records are dropped below
    return [(tags, "\n".join(lines)) for tags, lines in entries if lines]


APP_AREAS = frozenset({"cis-api", "booking", "partner", "tripplanner"})


def select(entries: list[tuple[list[str], str]], areas: set[str]) -> list[str]:
    """The entries with a tag among `areas`, best match first: an app tag counts twice (it is the narrower match),
    then the number of matching tags; ties keep the log's order."""
    def score(tags: list[str]) -> int:
        return sum(2 if t in APP_AREAS else 1 for t in areas.intersection(tags))
    hits = [(score(tags), i, text) for i, (tags, text) in enumerate(entries) if areas.intersection(tags)]
    return [text for _, _, text in sorted(hits, key=lambda h: (-h[0], h[1]))]


def render(selected: list[str], areas: list[str], total: int, max_entries: int, max_chars: int) -> str:
    head = f"# lessons for areas {', '.join(areas)}: {len(selected)} of {total} entries"
    out, used, shown = [head], len(head), 0
    for text in selected:
        if shown >= max_entries or used + len(text) + 1 > max_chars:
            break
        out.append(text)
        used += len(text) + 1
        shown += 1
    if shown < len(selected):
        out.append(f"# ... {len(selected) - shown} more matching entries left out (cap: --max {max_entries}, "
                   f"--max-chars {max_chars}); narrow with --areas or read skill/aa-lessons/lessons.md")
    return "\n".join(out)


def main(argv: list[str] | None = None, lessons: Path = LESSONS) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--paths", nargs="*", default=[], help="paths the change touches")
    ap.add_argument("--repo", choices=sorted(REPOS), help="the --paths are relative to this repo's root")
    ap.add_argument("--areas", default="", help="extra areas, comma-separated")
    ap.add_argument("--max", type=int, default=40, help="most entries to print (default 40)")
    ap.add_argument("--max-chars", type=int, default=24000, help="most characters to print (default 24000)")
    ap.add_argument("--list-areas", action="store_true", help="print the area tags and exit")
    a = ap.parse_args(argv)
    if a.list_areas:
        for tag, what in AREAS.items():
            print(f"{tag:12} {what}")
        return 0
    areas: list[str] = []
    for p in a.paths:
        areas += [t for t in areas_for_path(p, a.repo) if t not in areas]
    for t in filter(None, (x.strip() for x in a.areas.split(","))):
        if t not in AREAS:
            print(f"for_area: unknown area '{t}' (see --list-areas)", file=sys.stderr)
            return 2
        if t not in areas:
            areas.append(t)
    if not areas:
        print("# no area matched the given paths; pass --areas (see --list-areas)")
        return 0
    entries = parse_entries(lessons.read_text(encoding="utf-8"))
    print(render(select(entries, set(areas)), areas, len(entries), a.max, a.max_chars))
    return 0


if __name__ == "__main__":
    sys.exit(main())
