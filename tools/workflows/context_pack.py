#!/usr/bin/env python3
"""Lane context pack (AA-1425 slice A): one markdown file with what every lane stage would otherwise re-read.

    python3 tools/workflows/context_pack.py AA-1425 --issue-file .tmp-session/S313/AA-1425.json \\
        --repo apps/AA-Booking --paths 'api/services/pricing/**' 'migrations/*.sql' \\
        --out .tmp-session/S313/pack-l3.md [--max-bytes 60000]

S313 measured 4-5 agents per lane, each re-reading the Linear issue, the repo CONTEXT.md (Booking's is ~460 kB), the
lessons for its area (skill/aa-lessons/lessons.md, ~300 kB) and the diff. The orchestrator builds this pack once per
lane and passes its path as args.context_pack to tools/workflows/lane.js; every stage then reads only the pack.

The pack holds, in this order (each part has a share of the size cap; what does not fit is named under "Cut for size"
at the end, so an agent knows what to open by hand):

1. the issue: title, the Done-when section first, then the rest of the text (`--issue-file`: a Linear export .md of
   docs/linear-export/, or the JSON of a Linear get_issue call, optionally with a "comments" list);
2. the files: every tracked file of each --repo that a --paths glob matches, plus the literal paths that do not
   exist yet (new files);
3. the lessons of the touched areas: the output of tools/lessons/for_area.py --paths ... when that tool exists in the
   workspace root, else the lessons.md entries that name a keyword of the touched paths (ranked by keyword hits);
3a. cross-owner grants (GRD-26, S317 l4: `raw_tours.supplier_id` was not granted to `booking` and the lane stopped
   half way): for each table or view of another owner's schema that the issue text (or --goal-file) names as
   `schema.object[.column]`, or as `object.column` / a bare object name with an underscore when the name is unique in
   the reference, the grants docs/architecture/db-schema-reference.md lists for the lane repo's runtime role (schema
   USAGE, table privileges, column privileges); a missing one is flagged in the pack and printed as a WARN, so the
   orchestrator asks the owner for the grant before the lane starts;
4. the CONTEXT.md sections (the core page and its docs/context/*.md detail pages, AA-1353) whose heading or text
   names a keyword of the touched paths or the issue id, best match first; the first section of each core page is
   always kept (what the repo is).

Keywords come from the path components and file names of --paths (split on / _ - .), minus generic words (api, src,
tests, ...). The size cap is a CLI default (--max-bytes, 60000), not a setting: this is an orchestrator tool.

Exit: 0 written | 2 usage (issue file or repo missing). Offline, stdlib only. No secrets.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MAX_BYTES = 60000
# Share of the cap per part (the CONTEXT sections take what is left). Tuned so a large issue cannot crowd out the rest.
ISSUE_SHARE = 0.30
FILES_SHARE = 0.10
LESSONS_SHARE = 0.25
CUT_NOTE_RESERVE = 3000
SECTION_MAX = 6000  # one CONTEXT section longer than this is cut inside (the agent opens the rest when it needs it)
FIRST_SECTION_MAX = 2500
MAX_FILES = 300
FOR_AREA_REL = Path("tools/lessons/for_area.py")
LESSONS_REL = Path("skill/aa-lessons/lessons.md")
SCHEMA_REF_REL = Path("docs/architecture/db-schema-reference.md")
GRANTS_MAX = 4000
# Lane repo -> (owner role of its schemas, its runtime role), as docs/database/schema-ownership.md names them.
REPO_ROLES = {"AA-CIS-App": ("cis_owner", "cis_app"), "AA-Booking": ("bk_owner", "booking"),
              "AA-TripPlanner-Web": ("tp_owner", "tripplanner"), "AA-Partner": ("crm_owner", "crm_app")}
OBJ_HEADING_RE = re.compile(r"^### `([a-z_][a-z0-9_]*)\.([a-z_][a-z0-9_]*)` \(([A-Za-z ]+)")
SCHEMA_ROW_RE = re.compile(r"^\| `([a-z_][a-z0-9_]*)` \| (\w+) \|[^|]*\|[^|]*\| ([^|]*)\|")
GRANT_RE = re.compile(r"^- grant `([^`]+)`: ([A-Z ,*]+)$")
COL_GRANT_RE = re.compile(r"^- column grant `([^`]+)`: ([A-Z ,*]+) \(([^)]*)\)")
IDENT_RE = re.compile(r"(?<![\w.])([a-z_][a-z0-9_]*)(?:\.([a-z_][a-z0-9_]*))?(?:\.([a-z_][a-z0-9_]*))?(?![\w])")

STOPWORDS = frozenset("""
api app apps src lib libs test tests unit integration e2e fixture frontend backend web doc docs readme index init
main common core util utils helper helpers service services route routes model models schema schemas module modules
component components page pages layout script scripts tool tools the and for with new old tmp jsx tsx mjs cjs json
yaml yml sql txt html css scss toml md mdx sh py js ts conftest dist build public static asset assets type types
config configs ecosys
""".split())
GLOB_CHARS = re.compile(r"[*?\[\]{}]")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
DONE_WHEN_RE = re.compile(r"^(#{1,6})\s*done[\s-]*when\b.*$", re.IGNORECASE | re.MULTILINE)


@dataclass
class Section:
    source: str  # repo-relative page path
    trail: str  # heading path, e.g. "## Database rules › ### bk-001"
    text: str
    order: int
    score: int = 0
    first: bool = False


@dataclass
class Pack:
    parts: list[str] = field(default_factory=list)
    cut: list[str] = field(default_factory=list)


def _stem(w: str) -> str:
    # "migrations" -> "migration": the prefix match below then finds both forms
    return w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith("ss") else w


def keywords(paths: list[str], issue_id: str = "", repos: list[str] = ()) -> list[str]:
    """Distinct lowercase words of the touched paths and repo names (no glob characters, extensions or generic
    words), plus the issue id."""
    out: list[str] = []
    for p in [*repos, *paths]:
        for comp in p.replace("\\", "/").split("/"):
            comp = GLOB_CHARS.sub(" ", comp)
            for w in re.split(r"[\s_.\-]+", comp):
                w = _stem(w.lower())
                if len(w) >= 3 and not w.isdigit() and w not in STOPWORDS and w not in out:
                    out.append(w)
    if issue_id and issue_id.lower() not in out:
        out.append(issue_id.lower())
    return out


def _kw_patterns(words: list[str]) -> list[tuple[str, re.Pattern]]:
    # word start boundary, any ending: "pricing" matches "pricing_rules", "invoice" matches "invoices"
    return [(w, re.compile(r"(?<![a-z0-9])" + re.escape(w), re.IGNORECASE)) for w in words]


def hits(text: str, pats: list[tuple[str, re.Pattern]]) -> set[str]:
    return {w for w, rx in pats if rx.search(text)}


# --- issue -------------------------------------------------------------------------------------------------------
def read_issue(path: Path, issue_id: str) -> tuple[str, list[str]]:
    """(markdown text of the issue, warnings)."""
    warnings: list[str] = []
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        obj = json.loads(raw)
        if isinstance(obj, list):
            obj = next((x for x in obj if isinstance(x, dict)), {})
        if isinstance(obj.get("issue"), dict):  # {"issue": {...}, "comments": [...]}
            comments = obj.get("comments")
            obj = {**obj["issue"], "comments": comments}
        ident = str(obj.get("identifier") or obj.get("id") or "")
        if ident and ident.upper().startswith("AA-") and ident.upper() != issue_id.upper():
            warnings.append(f"issue file names {ident}, not {issue_id}")
        lines = [f"# {issue_id} — {obj.get('title') or '(no title)'}", ""]
        status = obj.get("status") or obj.get("state")
        if isinstance(status, dict):
            status = status.get("name")
        if status:
            lines += [f"Status: {status}", ""]
        lines.append(str(obj.get("description") or "").strip())
        comments = obj.get("comments")
        if isinstance(comments, dict):
            comments = comments.get("comments") or comments.get("nodes")
        if isinstance(comments, list) and comments:
            lines += ["", "## Comments", ""]
            for c in comments:
                body = c.get("body") if isinstance(c, dict) else str(c)
                if body:
                    lines += [f"- {str(body).strip()}", ""]
        return "\n".join(lines).strip() + "\n", warnings
    if issue_id.upper() not in raw[:400].upper():
        warnings.append(f"issue file does not name {issue_id} near its top")
    return raw.strip() + "\n", warnings


def split_done_when(text: str) -> tuple[str, str]:
    """(Done-when section, the rest). Empty Done-when when the issue has none."""
    m = DONE_WHEN_RE.search(text)
    if not m:
        return "", text
    level = len(m.group(1))
    end = len(text)
    for nxt in re.finditer(r"^(#{1,6})\s+\S", text[m.end():], re.MULTILINE):
        if len(nxt.group(1)) <= level:
            end = m.end() + nxt.start()
            break
    return text[m.start():end].strip(), (text[: m.start()] + text[end:]).strip()


# --- files -------------------------------------------------------------------------------------------------------
def tracked_files(repo: Path) -> list[str]:
    r = subprocess.run(["git", "-C", str(repo), "ls-files"], capture_output=True, text=True, timeout=120)
    return r.stdout.splitlines() if r.returncode == 0 else []


def match_files(repo: Path, globs: list[str]) -> list[str]:
    files = tracked_files(repo)
    out: list[str] = []
    for g in globs:
        g = g.strip().removeprefix("./")
        if not g:
            continue
        found = [f for f in files if fnmatch.fnmatchcase(f, g) or fnmatch.fnmatchcase(f, g.rstrip("/") + "/*")]
        if not found and not GLOB_CHARS.search(g):
            found = [f"{g} (new)"]
        out.extend(f for f in found if f not in out)
    return out


# --- CONTEXT sections --------------------------------------------------------------------------------------------
def sections_of(text: str, source: str, start_order: int = 0) -> list[Section]:
    """Split a markdown page at every heading outside code fences; each section keeps its heading trail."""
    out: list[Section] = []
    stack: list[tuple[int, str]] = []
    buf: list[str] = []
    in_fence = False
    order = start_order

    def flush():
        nonlocal order
        body = "\n".join(buf).strip()
        if body:
            trail = " › ".join(h for _, h in stack) or "(top)"
            out.append(Section(source, trail, body, order))
            order += 1

    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
        m = None if in_fence else HEADING_RE.match(line)
        if m:
            flush()
            buf = []
            level = len(m.group(1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, f"{m.group(1)} {m.group(2)}"))
        buf.append(line)
    flush()
    return out


def context_pages(repo: Path) -> list[tuple[str, Path]]:
    pages: list[tuple[str, Path]] = []
    core = repo / "CONTEXT.md"
    if core.is_file():
        pages.append(("CONTEXT.md", core))
    detail = repo / "docs" / "context"
    if detail.is_dir():
        pages.extend((f"docs/context/{p.name}", p) for p in sorted(detail.glob("*.md")))
    return pages


def rank_sections(repo: Path, pats: list[tuple[str, re.Pattern]]) -> list[Section]:
    """Matching sections of the repo's CONTEXT pages, best first; the first section of the core page always."""
    chosen: list[Section] = []
    order = 0
    for rel, page in context_pages(repo):
        secs = sections_of(page.read_text(encoding="utf-8", errors="replace"), f"{repo.name}/{rel}", order)
        order += len(secs) + 1
        stem_hits = hits(Path(rel).stem.replace("-", " ").replace("_", " "), pats)
        for i, s in enumerate(secs):
            head = hits(s.trail, pats)
            body = hits(s.text, pats)
            s.score = 3 * len(head) + len(body) + 2 * len(stem_hits)
            if rel == "CONTEXT.md" and i == 0:
                s.first = True
                chosen.append(s)
            elif head or body:
                chosen.append(s)
    return chosen


# --- lessons -----------------------------------------------------------------------------------------------------
def lessons_for(root: Path, paths: list[str], pats: list[tuple[str, re.Pattern]], limit: int) -> tuple[str, str]:
    """(markdown, how it was chosen)."""
    tool = root / FOR_AREA_REL
    if tool.is_file():
        r = subprocess.run([sys.executable, str(tool), "--paths", *paths], capture_output=True, text=True,
                           timeout=120, cwd=str(root))
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip(), f"{FOR_AREA_REL} --paths"
    page = root / LESSONS_REL
    if not page.is_file() or not pats:
        return "", "none (no lessons file or no keyword)"
    scored: list[tuple[int, int, str, str]] = []
    area = ""
    for n, line in enumerate(page.read_text(encoding="utf-8", errors="replace").splitlines()):
        m = HEADING_RE.match(line)
        if m and len(m.group(1)) == 2:
            area = m.group(2)
            continue
        if not line.startswith("- "):
            continue
        h = hits(line, pats)
        if h:
            scored.append((-len(h), n, area, line))
    scored.sort()
    out: list[str] = []
    for _, _, area, line in scored[:limit]:
        out.append(f"{line}  _(area: {area})_" if area else line)
    return "\n".join(out), f"grep of {LESSONS_REL} by path keywords ({len(scored)} entries matched)"


# --- assembly ----------------------------------------------------------------------------------------------------
@dataclass
class DbObject:
    schema: str
    name: str
    kind: str
    owner: str = ""
    columns: set[str] = field(default_factory=set)
    grants: dict[str, set[str]] = field(default_factory=dict)  # role -> privileges
    col_grants: dict[str, dict[str, set[str]]] = field(default_factory=dict)  # role -> privilege -> columns


def parse_schema_reference(text: str) -> tuple[dict[str, tuple[str, set[str]]], dict[str, DbObject]]:
    """({schema: (owner, roles with USAGE)}, {"schema.object": DbObject}) from the generated schema reference."""
    schemas: dict[str, tuple[str, set[str]]] = {}
    objects: dict[str, DbObject] = {}
    cur: DbObject | None = None
    in_cols = in_schemas = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_schemas = line.strip() == "## Schemas"
        m = SCHEMA_ROW_RE.match(line) if in_schemas else None
        if m:
            usage = {g.split(":")[0].strip() for g in m.group(3).split(";") if "USAGE" in g}
            schemas[m.group(1)] = (m.group(2), usage)
            continue
        m = OBJ_HEADING_RE.match(line)
        if m:
            cur = DbObject(m.group(1), m.group(2), m.group(3).strip().lower())
            objects[f"{cur.schema}.{cur.name}"] = cur
            in_cols = False
            continue
        if line.startswith("#"):
            cur = None
            continue
        if cur is None:
            continue
        if line.startswith("```"):
            in_cols = not in_cols
        elif in_cols and line.strip():
            cur.columns.add(line.split()[0])
        elif line.startswith("- owner `"):
            cur.owner = line.split("`")[1]
        elif (g := GRANT_RE.match(line)):
            cur.grants[g.group(1)] = {x.strip().rstrip("*") for x in g.group(2).split(",")}
        elif (g := COL_GRANT_RE.match(line)):
            per = cur.col_grants.setdefault(g.group(1), {})
            for priv in (x.strip().rstrip("*") for x in g.group(2).split(",")):
                per.setdefault(priv, set()).update(c.strip() for c in g.group(3).split(","))
    return schemas, objects


def lane_repo_name(repo: Path) -> str:
    """The repo name of a checkout or worktree: its folder when known, else its origin URL."""
    if repo.name in REPO_ROLES:
        return repo.name
    res = subprocess.run(["git", "-C", str(repo), "remote", "get-url", "origin"], capture_output=True, text=True,
                         check=False)
    return re.sub(r"\.git$", "", res.stdout.strip().rstrip("/").rsplit("/", 1)[-1]) if res.returncode == 0 else ""


def named_objects(text: str, schemas: dict, objects: dict[str, DbObject]) -> list[tuple[DbObject, str]]:
    """(object, column or '') for each object the text names, in order of first mention."""
    by_name: dict[str, list[DbObject]] = {}
    for o in objects.values():
        by_name.setdefault(o.name, []).append(o)
    found: dict[tuple[str, str], tuple[DbObject, str]] = {}
    for a, b, c in IDENT_RE.findall(text):
        hit: tuple[DbObject, str] | None = None
        if b and a in schemas and f"{a}.{b}" in objects:
            o = objects[f"{a}.{b}"]
            hit = (o, c if c in o.columns else "")
        elif not c and "_" in a and len(by_name.get(a, [])) == 1:
            o = by_name[a][0]
            if not b:
                hit = (o, "")
            elif b in o.columns:
                hit = (o, b)
        if hit:
            found.setdefault((f"{hit[0].schema}.{hit[0].name}", hit[1]), hit)
    return list(found.values())


def cross_owner_grants(text: str, repos: list[Path], root: Path) -> tuple[str, list[str]]:
    """GRD-26: the pack section listing the lane role's grants on other owners' objects the text names, and one
    warning per missing grant. ('', []) when no lane repo has a runtime role or nothing cross-owner is named."""
    ref = root / SCHEMA_REF_REL
    lanes = [(n, *REPO_ROLES[n]) for n in (lane_repo_name(r) for r in repos) if n in REPO_ROLES]
    if not lanes or not ref.is_file():
        return "", []
    schemas, objects = parse_schema_reference(ref.read_text(encoding="utf-8", errors="replace"))
    named = named_objects(text, schemas, objects)
    lines, warnings = [], []
    for repo, owner_role, role in lanes:
        for o, col in named:
            schema_owner, usage = schemas.get(o.schema, (o.owner, set()))
            if schema_owner == owner_role:
                continue  # the lane repo's own schema
            privs = o.grants.get(role, set())
            cols = {p for p, cs in o.col_grants.get(role, {}).items() if col and col in cs}
            what = f"`{o.schema}.{o.name}{'.' + col if col else ''}` ({o.kind}, owner {o.owner or schema_owner})"
            missing = []
            if role not in usage:
                missing.append(f"USAGE on schema {o.schema}")
            if "SELECT" not in privs and "SELECT" not in cols:
                missing.append("SELECT" + (f" on column {col}" if col else ""))
            have = ", ".join(sorted(privs)) or "none"
            if cols:
                have += f"; column {col}: {', '.join(sorted(cols))}"
            if missing:
                lines.append(f"- {what}: `{role}` has {have}. **MISSING: {'; '.join(missing)}** (a grant migration "
                             f"of the owner repo first, or read it through a granted view)")
                warnings.append(f"GRD-26: {repo} role {role} lacks {', '.join(missing)} on {o.schema}.{o.name}"
                                f"{'.' + col if col else ''}")
            else:
                lines.append(f"- {what}: `{role}` has {have}")
    if not lines:
        return "", []
    head = ("## Cross-owner grants\n\nFrom docs/architecture/db-schema-reference.md, for the lane repo's runtime role "
            "(GRD-26). A MISSING line means the lane cannot read that object as written: settle the grant before the "
            "lane starts.\n\n")
    return head + "\n".join(lines) + "\n", warnings


def clip(text: str, budget: int, what: str, pack: Pack) -> str:
    data = text.encode("utf-8")
    if len(data) <= budget:
        return text
    keep = data[: max(0, budget - 120)].decode("utf-8", errors="ignore")
    keep = keep[: keep.rfind("\n")] if "\n" in keep else keep
    pack.cut.append(f"{what}: cut at {budget} bytes of {len(data)}")
    return keep + f"\n\n_[{what} cut here for size; read the source for the rest]_\n"


def short_name(s: Section) -> str:
    last = s.trail.split(" › ")[-1].lstrip("# ")
    return f"{s.source} \"{last[:90]}\""


def nbytes(s: str) -> int:
    return len(s.encode("utf-8"))


def build(issue_id: str, issue_file: Path, repos: list[Path], paths: list[str], max_bytes: int,
          root: Path = ROOT, goal: str = "") -> tuple[str, list[str], list[str]]:
    """(pack markdown, warnings, what was cut for size)."""
    pack = Pack()
    issue_text, warnings = read_issue(issue_file, issue_id)
    words = keywords(paths, issue_id)
    pats = _kw_patterns(words)  # CONTEXT ranking: a repo's own name would match every section of its page
    lesson_pats = _kw_patterns(keywords(paths, issue_id, [r.name for r in repos]))
    body_budget = max_bytes - CUT_NOTE_RESERVE

    head = (f"# Context pack {issue_id}\n\n"
            f"Built by tools/workflows/context_pack.py for one lane. Read THIS file for the issue, its Done-when, the "
            f"CONTEXT.md sections and the lessons of the touched areas; do not re-read the Linear issue, CONTEXT.md or "
            f"lessons.md. Open a source page only for a part named under \"Cut for size\" or a section this pack does "
            f"not hold.\n\nRepos: {', '.join(r.name for r in repos)}. Paths: {', '.join(paths) or '(none)'}. "
            f"Keywords: {', '.join(words) or '(none)'}.\n")
    pack.parts.append(head)

    done, rest = split_done_when(issue_text)
    issue_md = "## Issue\n\n"
    if done:
        issue_md += "### Done when (from the issue)\n\n" + re.sub(r"^#{1,6}\s*done[\s-]*when[^\n]*\n?", "", done,
                                                                   flags=re.IGNORECASE).strip() + "\n\n"
    else:
        warnings.append("the issue has no Done-when section")
    issue_md += "### Issue text\n\n" + rest + "\n"
    pack.parts.append(clip(issue_md, int(max_bytes * ISSUE_SHARE), "issue text", pack))

    grants_md, grant_warnings = cross_owner_grants(f"{issue_text}\n{goal}", repos, root)
    warnings.extend(grant_warnings)
    if grants_md:
        pack.parts.append(clip(grants_md, GRANTS_MAX, "cross-owner grants", pack))

    files_md = "## Files\n\n"
    total_files = 0
    for repo in repos:
        found = match_files(repo, paths)
        total_files += len(found)
        files_md += f"### {repo.name}\n\n" + ("\n".join(f"- {f}" for f in found[:MAX_FILES]) or "- (no match)") + "\n"
        if len(found) > MAX_FILES:
            pack.cut.append(f"file list of {repo.name}: {len(found) - MAX_FILES} more files")
        files_md += "\n"
    pack.parts.append(clip(files_md, int(max_bytes * FILES_SHARE), "file list", pack))

    lessons_md, how = lessons_for(root, paths, lesson_pats, limit=200)
    pack.parts.append(clip(f"## Lessons of the touched areas\n\nChosen by: {how}.\n\n{lessons_md or '(none)'}\n",
                           int(max_bytes * LESSONS_SHARE), "lessons", pack))

    used = sum(nbytes(p) for p in pack.parts)
    left = body_budget - used
    secs: list[Section] = []
    for repo in repos:
        secs.extend(rank_sections(repo, pats))
    firsts = [s for s in secs if s.first]
    others = sorted((s for s in secs if not s.first), key=lambda s: (-s.score, s.order))
    ctx = ["## CONTEXT sections\n\nBest match first; the first section of each core page is always kept.\n"]
    left -= nbytes(ctx[0])
    kept: list[Section] = []
    for s in firsts + others:
        cap = FIRST_SECTION_MAX if s.first else SECTION_MAX
        scratch = Pack()
        text = clip(s.text, cap, short_name(s), scratch)
        block = f"\n### {s.source} › {s.trail}\n\n{text}\n"
        if nbytes(block) <= left:
            ctx.append(block)
            left -= nbytes(block)
            kept.append(s)
            pack.cut.extend(scratch.cut)
        else:
            pack.cut.append(f"{short_name(s)}: left out ({nbytes(s.text)} bytes, {s.score} keyword hits)")
    if not secs:
        ctx.append("\n(no CONTEXT.md section matched the touched paths)\n")
    pack.parts.append("".join(ctx))

    if pack.cut:
        shown = pack.cut[:15]
        note = "\n## Cut for size\n\n" + "\n".join(f"- {c}" for c in shown)
        if len(pack.cut) > len(shown):
            note += f"\n- ... and {len(pack.cut) - len(shown)} more CONTEXT sections"
        pack.parts.append(clip(note + "\n", CUT_NOTE_RESERVE, "cut note", Pack()))
    out = "\n".join(pack.parts)
    if nbytes(out) > max_bytes:  # defensive: never above the cap
        out = out.encode("utf-8")[:max_bytes].decode("utf-8", errors="ignore")
    return out, warnings, pack.cut


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("issue", help="issue id, e.g. AA-1425")
    ap.add_argument("--issue-file", required=True, help="Linear export .md or get_issue JSON the orchestrator saved")
    ap.add_argument("--repo", action="append", required=True, help="repo checkout or worktree (repeat for several)")
    ap.add_argument("--paths", nargs="+", default=[], help="touched paths or globs, relative to each repo root")
    ap.add_argument("--out", required=True, help="pack file to write (markdown)")
    ap.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES, help="size cap of the pack (default %(default)s)")
    ap.add_argument("--root", default=str(ROOT), help="workspace root holding skill/ and tools/lessons (default: this repo)")
    ap.add_argument("--goal-file", default="", help="the lane goal text, scanned with the issue for cross-owner "
                                                   "tables and views (GRD-26)")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"AA-\d+", a.issue):
        print(f"context_pack: '{a.issue}' is not AA-<n>", file=sys.stderr)
        return 2
    if a.max_bytes < 5000:
        print("context_pack: --max-bytes below 5000 leaves no room for the issue", file=sys.stderr)
        return 2
    issue_file = Path(a.issue_file)
    if not issue_file.is_file():
        print(f"context_pack: no issue file at {issue_file}", file=sys.stderr)
        return 2
    repos = [Path(r).resolve() for r in a.repo]
    missing = [str(r) for r in repos if not r.is_dir()]
    if missing:
        print(f"context_pack: no repo at {', '.join(missing)}", file=sys.stderr)
        return 2
    goal = Path(a.goal_file).read_text(encoding="utf-8") if a.goal_file and Path(a.goal_file).is_file() else ""
    text, warnings, cut = build(a.issue, issue_file, repos, a.paths, a.max_bytes, Path(a.root), goal)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    for w in warnings:
        print(f"WARN {w}", file=sys.stderr)
    print(f"context pack {out}: {nbytes(text)} bytes (cap {a.max_bytes}); {len(cut)} part(s) cut for size")
    return 0


if __name__ == "__main__":
    sys.exit(main())
