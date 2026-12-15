#!/usr/bin/env python3
"""Export closed Linear issues (with comments) into the repo, then optionally archive them.

Why (S245, 20/10/2026): Linear stays on the Free plan (250 unarchived issues per workspace). The UI has no
manual archive and auto-archive waits at least a month, so closed issues filled the quota. The export in
docs/linear-export/ is the long-term record; archiving through the API frees the quota without losing it.

Usage (from the AA-Ecosys root, MFA profile already unlocked):
    python3 tools/linear/linear_export.py                  # export every closed issue, archive nothing
    python3 tools/linear/linear_export.py --archive        # DRY RUN: list what would be archived
    python3 tools/linear/linear_export.py --archive --apply  # archive exported, closed, unarchived issues
    python3 tools/linear/linear_export.py --only AA-913    # one issue (repeatable)

Rules:
- Only issues whose state type is completed or canceled are exported or archived. Open work is never touched.
- An issue is archived only after its export file exists and matches the issue's current updatedAt.
- Deleted issues still in Linear's 30-day trash are exported too (marked trashed) so their comments survive.
- The API key is read from Secrets Manager (aa-ecosys/ops/linear-api-key, acc2) into memory only; it is
  never printed or written. LINEAR_API_KEY in the environment overrides it (CI / testing). Key lookup and the GraphQL
  call live in linear_api.py (shared with plan_sync.py).
- The export file of every issue in the run (changed or not) and the index are scanned with gitleaks and the root
  .gitleaks.toml before the run reports success or archives anything (S276: an exported comment "Secrets: `<name>`"
  made the generic-api-key rule fire and blocked the session-close PR). Unchanged files are scanned too, so a re-run
  after a failed or unscanned run cannot pass on files it did not rewrite. gitleaks is GITLEAKS_BIN or `gitleaks` on
  PATH (CI pin v8.30.1); without it the run stops non-zero unless --no-gitleaks. A finding stops the run (exit 3)
  with file, line and rule, values redacted.
- Linear text is exported as written except one rewrite: a secret label followed by a colon and a backticked secret
  NAME, path-shaped and lower-case like the ecosystem's names ("Secrets: `<app>/<env>/<name>`", "**Secret:**
  `<app>/<env>/<name>`"), loses the colon ("Secrets — `<app>/<env>/<name>`"). The colon is the assignment the
  generic-api-key rule looks for; the backticks stay (they stop the rule on a name list). Any other backticked token
  after a secret label (a value such as "Secret: `Xk29...`") is left as written, so the gate still sees it.
- A second rewrite (S288): a personal company address `<name>@adventure.asia` becomes `<first letter>***@adventure.asia`.
  The repo is public and a person's work address is personal data; the role mailboxes (`info@`, `admin@`) and the
  `e2e…` test addresses stay as written.
- A third rewrite (AA-1185): the root docs lint fails literal resource IDs in docs/linear-export/, so account IDs
  (`{acc2}` with AWS_ACCOUNT_ALIASES="acc2=<id>,...", else `{aws-account}`), the account of an ARN, VPC / load
  balancer / user-pool ids, API Gateway hosts and e-mail addresses outside the company and test domains
  (`{outside-mailbox}`) are masked in the issue files and the index.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from linear_api import api_key, gql

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "linear-export"
GITLEAKS_CONFIG = ROOT / ".gitleaks.toml"
EXIT_NO_GITLEAKS = 2
EXIT_LEAKS = 3
CLOSED = ("completed", "canceled")

ISSUE_FIELDS = """
  id identifier title description url priority
  createdAt updatedAt startedAt completedAt canceledAt archivedAt trashed
  state { name type }
  team { key }
  project { name }
  parent { identifier }
  children(first: 100) { nodes { identifier state { type } } }
  labels { nodes { name } }
  assignee { name }
  creator { name }
  attachments { nodes { title url } }
  comments(first: 100) { nodes { body createdAt user { name } } }
"""

LIST_QUERY = """
query($after: String) {
  issues(first: 50, after: $after, includeArchived: true) {
    pageInfo { hasNextPage endCursor }
    nodes { %s }
  }
}
""" % ISSUE_FIELDS

ONE_QUERY = "query($id: String!) { issue(id: $id) { %s } }" % ISSUE_FIELDS

ARCHIVE_MUTATION = "mutation($id: String!) { issueArchive(id: $id, trash: false) { success } }"
UNARCHIVE_MUTATION = "mutation($id: String!) { issueUnarchive(id: $id) { success } }"
STATE_QUERY = "query($id: String!) { issue(id: $id) { identifier trashed archivedAt } }"
DETACH_MUTATION = "mutation($id: String!) { issueUpdate(id: $id, input: { parentId: null }) { success } }"
OPEN = ("triage", "backlog", "unstarted", "started")


def open_children(issue: dict) -> list[str]:
    """Sub-issues still open. Linear archives every sub-issue together with its parent (S247: archiving AA-821
    took its 53 open CRM sub-issues with it), so a parent with open children must not be archived."""
    return [c["identifier"] for c in ((issue.get("children") or {}).get("nodes") or [])
            if c["state"]["type"] in OPEN]


def keep(issue: dict) -> bool:
    """Exported: every closed issue, and every archived or trashed issue whatever its state."""
    return issue["state"]["type"] in CLOSED or bool(issue.get("archivedAt")) or bool(issue.get("trashed"))


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "no-project").lower()).strip("-")
    return s[:60] or "no-project"


def path_for(issue: dict) -> Path:
    return OUT / slug((issue.get("project") or {}).get("name")) / f"{issue['identifier']}.md"


# "Secrets: `app/env/name`" / "**Secret:** `app/env/name`" / "Secrets Manager: `app/env/name`": a secret label, a
# colon, then a backticked secret NAME. gitleaks generic-api-key reads `<keyword>[ \t\w.-]{0,20}:` as an assignment
# and the name as its value. Only a path-shaped, lower-case token counts as a name (how every ecosystem secret is
# named, e.g. <app>/<env>/<name>); a random-looking token is a possible VALUE and must reach the gitleaks gate as
# written, colon and all. The label match is case-insensitive, the name match is not.
_SECRET_NAME = r"`[a-z0-9][a-z0-9._-]*(?:/[a-z0-9._-]+)+`"
_SECRET_LABEL = re.compile(r"(\b(?i:secrets?)\b[ \t\w.-]{0,20}?)(\*\*)?:(\*\*)?[ \t]*(?=" + _SECRET_NAME + ")")


def neutralise_secret_labels(text: str) -> str:
    """Drop the colon after a secret label that introduces a backticked, path-shaped secret name, so a name is not
    read as a value (S276 export: "- Secrets: `<name>` written" fired generic-api-key). Backticks stay: on a name list
    they are what stop the rule (`a_key`, `b` without them reads as key=value). Everything else, including a
    backticked token that is not path-shaped (it may be a real value), is left as written for the gitleaks gate."""
    return _SECRET_LABEL.sub(lambda m: f"{m.group(1).rstrip()}{m.group(2) or ''}{m.group(3) or ''} — ", text)


_COMPANY_ADDRESS = re.compile(r"\b([A-Za-z0-9][A-Za-z0-9._%+-]*)@adventure\.asia\b", re.IGNORECASE)
_ROLE_MAILBOXES = {"info", "admin"}


def mask_personal_addresses(text: str) -> str:
    """`thu@adventure.asia` -> `t***@adventure.asia`; role mailboxes and `e2e…` test addresses unchanged (S288)."""
    def one(m: re.Match) -> str:
        local = m.group(1)
        if local.lower() in _ROLE_MAILBOXES or local.lower().startswith("e2e"):
            return m.group(0)
        return f"{local[0]}***@adventure.asia"
    return _COMPANY_ADDRESS.sub(one, text)


# AA-1185 (S295 audit SA-40): docs/linear-export/ is in the scope of the root docs lint `resource-ids --mode error`
# (tools/docs/check_docs_text.py), so every kind it fails on is masked here, the way the Infra generators mask
# (Infra tools/docs/aws_mask.py): an account ID becomes `{acc2}` (label from AWS_ACCOUNT_ALIASES, "acc2=<id>,...",
# never written in the repo) or `{aws-account}`, an ARN keeps its service and region with the account masked, VPC /
# load balancer / user-pool ids and API Gateway hosts lose the id, and an address outside the company and test domains
# becomes `{outside-mailbox}`. A UUID (its last group can be 12 digits) and a bucket name with the account suffix
# (`aa-cis-bronze-<id>`, allowed by docs/STYLE.md) stay.
ALIASES_ENV = "AWS_ACCOUNT_ALIASES"
_UUID = r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}"
_ARN_ACCOUNT = re.compile(r"\barn:aws[a-z-]*:([a-z0-9-]+):([a-z0-9-]*):(\d{12}):")
_ACCOUNT_OR_UUID = re.compile(rf"(?P<uuid>{_UUID})|(?<![\w./:-])(?P<id>\d{{12}})(?![\w-])")
_VPC_ID = re.compile(r"(?<![\w-])(sg|subnet|vpc|vpce|rtb|igw|nat|eni|acl|eipalloc|tgw)-[0-9a-f]{8}(?:[0-9a-f]{9})?(?![\w-])")
_ELB_ID = re.compile(r"(?<![\w-])(app|net|gwy|targetgroup)/([A-Za-z0-9-]{1,32})/[0-9a-f]{16}(?![\w-])")
_USER_POOL_ID = re.compile(r"(?<![\w-])[a-z]{2}-[a-z]+-\d_[A-Za-z0-9]{9}(?![\w-])")
_APIGW_HOST = re.compile(r"(?<![\w-])[a-z0-9]{10}\.execute-api\.")
_OUTSIDE_ADDRESS = re.compile(
    r"(?<![\w.%+-])[A-Za-z0-9._%+-]+@(?!(?:[A-Za-z0-9-]+\.)*(?:adventure\.asia|lumiguides\.it\.com|"
    r"example\.(?:com|org|net)|anthropic\.com|users\.noreply\.github\.com)(?![\w.-]))"
    r"(?:[A-Za-z0-9-]+\.)+(?:com|net|org|asia|io|vn|sg|co|uk|me|ai)(?![\w-])", re.I)


def account_aliases(env: dict | None = None) -> dict[str, str]:
    """AWS_ACCOUNT_ALIASES "acc2=<id>,acc3=<id>" -> {id: label}; a malformed entry is skipped (never echoed)."""
    out: dict[str, str] = {}
    for item in re.split(r"[,\s]+", ((os.environ if env is None else env).get(ALIASES_ENV) or "").strip()):
        label, sep, acct = item.partition("=")
        if sep and re.fullmatch(r"[a-z][a-z0-9-]{0,31}", label.strip()) and re.fullmatch(r"\d{12}", acct.strip()):
            out[acct.strip()] = label.strip()
    return out


def mask_resource_ids(text: str, aliases: dict[str, str] | None = None) -> str:
    """Mask what the root docs lint `resource-ids` fails on (AA-1185); see the comment above."""
    aliases = account_aliases() if aliases is None else aliases

    def label(acct: str) -> str:
        return "{" + aliases.get(acct, "aws-account") + "}"

    text = _ARN_ACCOUNT.sub(lambda m: f"arn:...:{m.group(1)}:{m.group(2)}:{label(m.group(3))}:", text)
    text = _ACCOUNT_OR_UUID.sub(lambda m: m.group(0) if m.group("uuid") else label(m.group("id")), text)
    text = _VPC_ID.sub(lambda m: f"{m.group(1)}-{{masked}}", text)
    text = _ELB_ID.sub(lambda m: f"{m.group(1)}/{m.group(2)}/{{masked}}", text)
    text = _USER_POOL_ID.sub("{user-pool-id}", text)
    text = _APIGW_HOST.sub("{apigw-id}.execute-api.", text)
    return _OUTSIDE_ADDRESS.sub("{outside-mailbox}", text)


# S313 lesson 64 (AA-1425): the owner's Drive folders are shared "anyone with the link"; the export is public.
# tools/repo/lean_guard.py (drive-link) refuses a new link, so every session's export would go red without this.
_DRIVE_LINK = re.compile(r"https://(?:drive|docs)\.google\.com/[^\s)\]>\"'<|]+")


def mask_drive_links(text: str) -> str:
    return _DRIVE_LINK.sub("{drive-link}", text)


def _clean(text: str) -> str:
    return mask_resource_ids(mask_personal_addresses(neutralise_secret_labels(text)))


def render(issue: dict) -> str:
    meta = {
        "identifier": issue["identifier"],
        "title": _clean(issue["title"]),
        "state": issue["state"]["name"],
        "state_type": issue["state"]["type"],
        "project": (issue.get("project") or {}).get("name"),
        "parent": (issue.get("parent") or {}).get("identifier"),
        "labels": [n["name"] for n in issue["labels"]["nodes"]],
        "priority": issue.get("priority"),
        "assignee": (issue.get("assignee") or {}).get("name"),
        "creator": (issue.get("creator") or {}).get("name"),
        "created_at": issue["createdAt"],
        "started_at": issue.get("startedAt"),
        "completed_at": issue.get("completedAt"),
        "canceled_at": issue.get("canceledAt"),
        "updated_at": issue["updatedAt"],
        "trashed": bool(issue.get("trashed")),
        "url": issue["url"],
    }
    # Metadata as a fenced yaml block, not front-matter: docs lint validates every docs/**/*.md front-matter
    # against the catalog schema, and these generated pages are not catalog pages.
    lines = [f"# {issue['identifier']} — {_clean(issue['title'])}", "", "```yaml"]
    lines += [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items()] + ["```", ""]
    lines += [_clean(issue.get("description") or "_(no description)_"), ""]
    atts = issue["attachments"]["nodes"]
    if atts:
        lines += ["## Links", ""] + [f"- [{_clean(a['title'])}]({mask_resource_ids(a['url'])})" for a in atts] + [""]
    comments = sorted(issue["comments"]["nodes"], key=lambda c: c["createdAt"])
    if comments:
        lines += ["## Comments", ""]
        for c in comments:
            who = (c.get("user") or {}).get("name") or "unknown"
            lines += [f"### {c['createdAt'][:16].replace('T', ' ')} — {who}", "", _clean(c["body"]),
                      ""]
    return mask_drive_links("\n".join(lines).rstrip() + "\n")


def exported_matches(issue: dict) -> bool:
    p = path_for(issue)
    if not p.exists():
        return False
    head = p.read_text(encoding="utf-8").split("\n```\n", 1)[0]
    return f'updated_at: "{issue["updatedAt"]}"' in head


def fetch(key: str, only: list[str]) -> list[dict]:
    if only:
        out = []
        for ident in only:
            issue = gql(key, ONE_QUERY, {"id": ident})["issue"]
            if issue and keep(issue):
                out.append(issue)
            else:
                print(f"skip {ident}: not found or not closed")
        return out
    issues, after = [], None
    while True:
        page = gql(key, LIST_QUERY, {"after": after})["issues"]
        issues += [i for i in page["nodes"] if keep(i)]
        if not page["pageInfo"]["hasNextPage"]:
            return issues
        after = page["pageInfo"]["endCursor"]


def move_from_trash(key: str, issue_id: str) -> str:
    """Trash -> archive. issueArchive(trash: false) first; if the issue is still trashed, restore it and archive."""
    gql(key, ARCHIVE_MUTATION, {"id": issue_id})
    st = gql(key, STATE_QUERY, {"id": issue_id})["issue"]
    if st["archivedAt"] and not st["trashed"]:
        return "archived (direct)"
    gql(key, UNARCHIVE_MUTATION, {"id": issue_id})
    gql(key, ARCHIVE_MUTATION, {"id": issue_id})
    st = gql(key, STATE_QUERY, {"id": issue_id})["issue"]
    return "archived (restore + archive)" if st["archivedAt"] and not st["trashed"] else f"NOT moved: {st}"


def _resolve_gitleaks() -> str | None:
    """The root pre-push resolver (tools/github/gitleaks_resolve.py): skips a candidate whose `gitleaks version` fails
    and also finds the mise install of the CI pin."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "github"))
    import gitleaks_resolve  # noqa: E402 (root tool, stdlib only)

    return gitleaks_resolve.resolve([ROOT]).path


def gitleaks_bin() -> str | None:
    """GITLEAKS_BIN (a path) when set, else the root pre-push resolver, else None.

    S294: `shutil.which("gitleaks")` picked the mise shim, which answers "No version is set" when no global version is
    set, so the gate failed with "reported leaks but wrote no findings"."""
    env = os.environ.get("GITLEAKS_BIN", "").strip()
    if env:
        return env if Path(env).is_file() and os.access(env, os.X_OK) else None
    return _resolve_gitleaks()


def scan_files(paths: list[Path], binary: str, config: Path = GITLEAKS_CONFIG) -> list[dict]:
    """gitleaks findings in `paths` (each a file under OUT), as {file, line, rule}; values are never kept (--redact).
    The files are copied into one temporary tree (same relative paths) and scanned once with `gitleaks dir`.
    Raises RuntimeError when gitleaks itself fails (exit code other than 0 / 1, or an unreadable report)."""
    if not paths:
        return []
    out_dir = OUT.resolve()
    with tempfile.TemporaryDirectory(prefix="linear-export-scan-") as tmp:
        tree = Path(tmp) / "tree"
        for p in paths:
            dest = tree / p.resolve().relative_to(out_dir)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dest)
        report = Path(tmp) / "report.json"
        cmd = [binary, "dir", str(tree), "--config", str(config), "--redact", "--no-banner", "--log-level", "error",
               "--report-format", "json", "--report-path", str(report), "--exit-code", "1"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode not in (0, 1):
            raise RuntimeError(f"gitleaks exited {r.returncode}: {(r.stderr or r.stdout).strip()[:400]}")
        try:
            found = json.loads(report.read_text(encoding="utf-8") or "[]") if report.exists() else []
        except json.JSONDecodeError as e:
            raise RuntimeError(f"gitleaks report unreadable: {e}") from e
        if r.returncode == 1 and not found:
            raise RuntimeError("gitleaks reported leaks but wrote no findings")
        out = []
        for f in found or []:
            hit = Path(f.get("File", "")).resolve()
            src = out_dir / hit.relative_to(tree.resolve()) if hit.is_relative_to(tree.resolve()) else hit
            shown = src.relative_to(ROOT).as_posix() if src.is_relative_to(ROOT) else str(src)
            out.append({"file": shown, "line": f.get("StartLine"), "rule": f.get("RuleID")})
        return sorted(out, key=lambda x: (x["file"], x["line"] or 0, x["rule"] or ""))


def gitleaks_gate(paths: list[Path], skip: bool) -> int:
    """0 when the run's export files are clean (or there are none, or --no-gitleaks); EXIT_NO_GITLEAKS when no
    gitleaks binary is found; EXIT_LEAKS on a finding or a gitleaks failure. Prints what to do."""
    if not paths:
        return 0
    if skip:
        print(f"WARNING: --no-gitleaks: {len(paths)} exported file(s) NOT scanned; run gitleaks on docs/linear-export "
              f"before committing (root .gitleaks.toml, CI secret scan).", file=sys.stderr)
        return 0
    binary = gitleaks_bin()
    if not binary:
        print("ERROR: gitleaks not found (set GITLEAKS_BIN=<path> or put gitleaks v8.30.1 on PATH). The "
              f"{len(paths)} exported file(s) were written but NOT scanned, and nothing was archived. Scan them, or "
              "re-run with --no-gitleaks to skip the scan on purpose.", file=sys.stderr)
        return EXIT_NO_GITLEAKS
    try:
        findings = scan_files(paths, binary)
    except (OSError, RuntimeError) as e:
        print(f"ERROR: gitleaks scan of the export failed: {e}. Nothing was archived.", file=sys.stderr)
        return EXIT_LEAKS
    if not findings:
        print(f"gitleaks: {len(paths)} exported file(s) clean")
        return 0
    print(f"ERROR: gitleaks found {len(findings)} finding(s) in the export (values redacted). Nothing was archived; "
          "the CI secret scan would refuse the commit:", file=sys.stderr)
    for f in findings:
        print(f"  {f['file']}:{f['line']}  {f['rule']}", file=sys.stderr)
    print("Fix: edit that text in Linear (or in the exported file before committing: a secret NAME after a label "
          "with a colon reads as key=value; write 'Secret named <name>' instead). A real secret: rotate it first.",
          file=sys.stderr)
    return EXIT_LEAKS


def write_index(issues: list[dict]) -> None:
    rows = sorted(issues, key=lambda i: (slug((i.get("project") or {}).get("name")), i["identifier"]))
    lines = ["# Linear export", "",
             "Closed Linear issues (Done / Canceled), plus every archived or trashed issue, with their comments, exported by "
             "`tools/linear/linear_export.py` before they are archived (Linear Free plan, S245). "
             "Generated — do not edit by hand; re-run the script.", "",
             "| Issue | Title | State | Closed | Project |", "|---|---|---|---|---|"]
    for i in rows:
        rel = path_for(i).relative_to(OUT).as_posix()
        closed = (i.get("completedAt") or i.get("canceledAt") or "")[:10]
        title = _clean(i["title"]).replace("|", "\\|")
        state = i["state"]["name"] + (" (trashed)" if i.get("trashed") else "")
        lines.append(f"| [{i['identifier']}]({rel}) | {title} | {state} | {closed} | "
                     f"{(i.get('project') or {}).get('name') or '—'} |")
    (OUT / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--archive", action="store_true", help="archive exported closed issues (dry run unless --apply)")
    ap.add_argument("--apply", action="store_true", help="with --archive: really archive")
    ap.add_argument("--only", action="append", default=[], help="issue identifier, e.g. AA-913 (repeatable)")
    ap.add_argument("--rescue-trash", action="store_true",
                    help="move exported issues from Linear's 30-day trash to the archive (dry run unless --apply)")
    ap.add_argument("--rescue-open-archived", action="store_true",
                    help="unarchive open issues archived with their parent and detach them (dry run unless --apply)")
    ap.add_argument("--no-gitleaks", action="store_true",
                    help="do not scan the files just written with gitleaks (default: scan, and stop on a finding)")
    args = ap.parse_args(argv)

    key = api_key()
    issues = fetch(key, args.only)
    written: list[Path] = []
    for issue in issues:
        p = path_for(issue)
        text = render(issue)
        if not p.exists() or p.read_text(encoding="utf-8") != text:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
            written.append(p)
    if not args.only:
        # A file is stale when its issue was reopened (no longer closed/archived/trashed) or now lives under another
        # project folder. Stale files are removed so the export stays one file per issue (history keeps the rest).
        wanted = {path_for(i).resolve() for i in issues}
        stale = sorted(f for f in OUT.glob("*/AA-*.md") if f.resolve() not in wanted)
        for f in stale:
            f.unlink()
        if stale:
            print(f"removed {len(stale)} stale files: {', '.join(f.stem for f in stale[:10])}")
        write_index(issues)
        written.append(OUT / "README.md")
    # Scan every file of this run's issues, not only the ones rewritten now: a run that stopped on the gate (or had
    # no gitleaks) leaves its files on disk, and a re-run that rewrites nothing must still not pass on them.
    scan = [path_for(i) for i in issues] + ([] if args.only else [OUT / "README.md"])
    gate = gitleaks_gate(scan, args.no_gitleaks)
    if gate:
        return gate
    print(f"closed issues: {len(issues)} | files written/updated: {len(written) - (0 if args.only else 1)} | "
          f"trashed: {sum(1 for i in issues if i.get('trashed'))} | archived: {sum(1 for i in issues if i.get('archivedAt'))}")

    if args.rescue_trash:
        # Only closed issues go to the archive. A trashed open issue (Backlog / In Progress) is reported, never
        # archived: an archived open issue disappears from every Linear view (AA-779 / AA-800, S245).
        open_trashed = [i for i in issues if i.get("trashed") and i["state"]["type"] not in CLOSED]
        for i in open_trashed:
            print(f"  skip (open, restore by hand or --only + unarchive): {i['identifier']} {i['state']['name']}")
        rescue = [i for i in issues if i.get("trashed") and i["state"]["type"] in CLOSED and exported_matches(i)]
        print(f"{'RESCUE' if args.apply else 'DRY RUN, would move trash -> archive'}: {len(rescue)} issue(s)")
        for i in rescue:
            if not args.apply:
                print(f"  {i['identifier']}  {i['state']['name']}  {i['title'][:80]}")
                continue
            print(f"  {i['identifier']}: {move_from_trash(key, i['id'])}")
        return 0
    if args.rescue_open_archived:
        # An archived open issue disappears from every Linear view. Unarchive it and detach it from its closed
        # parent, so archiving the parent again cannot take it along.
        hit = [i for i in issues if i.get("archivedAt") and not i.get("trashed") and i["state"]["type"] in OPEN]
        print(f"{'RESCUE' if args.apply else 'DRY RUN, would unarchive + detach'}: {len(hit)} open issue(s)")
        for i in hit:
            parent = (i.get("parent") or {}).get("identifier")
            if not args.apply:
                print(f"  {i['identifier']}  {i['state']['name']}  parent={parent}  {i['title'][:70]}")
                continue
            gql(key, UNARCHIVE_MUTATION, {"id": i["id"]})
            if parent:
                gql(key, DETACH_MUTATION, {"id": i["id"]})
            st = gql(key, STATE_QUERY, {"id": i["id"]})["issue"]
            print(f"  {i['identifier']}: {'unarchived' if not st['archivedAt'] else 'STILL ARCHIVED'}"
                  f"{f', detached from {parent}' if parent else ''}")
        return 0
    if not args.archive:
        return 0
    todo = [i for i in issues if not i.get("archivedAt") and not i.get("trashed") and exported_matches(i)]
    held = [i for i in todo if open_children(i)]
    for i in held:
        print(f"  skip (open sub-issues would be archived with it): {i['identifier']} -> "
              f"{', '.join(open_children(i)[:8])}{' …' if len(open_children(i)) > 8 else ''}")
    todo = [i for i in todo if not open_children(i)]
    print(f"{'ARCHIVE' if args.apply else 'DRY RUN, would archive'}: {len(todo)} issue(s)")
    for i in todo:
        if not args.apply:
            print(f"  {i['identifier']}  {i['state']['name']}  {i['title'][:80]}")
            continue
        ok = gql(key, ARCHIVE_MUTATION, {"id": i["id"]})["issueArchive"]["success"]
        print(f"  {i['identifier']}: {'archived' if ok else 'NOT archived'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
