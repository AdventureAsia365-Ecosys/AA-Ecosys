#!/usr/bin/env python3
"""Assign a branch's migration number at ship time, not when its lane starts (AA-1425 slice F, skill aa-ship).

    python3 tools/github/mig_number.py <repo worktree>                     # dry run: print the plan, change nothing
    python3 tools/github/mig_number.py <repo worktree> --apply             # renumber in ONE local commit (no push)
    python3 tools/github/mig_number.py <code PR worktree> --map 544:545 --apply   # a MIG-4 code PR follows its file

Why (S310 review C2: 9 lessons over 8 sessions; S313 again: two lanes both took CIS 542): a lane picks its number when
it starts, another lane or PR takes the same one, and the renumber touches the file name, the `schema_versions` row,
`compiled_defaults.json`, tests and notes by hand, plus a red CI round. The app's Migration preflight requires the
owner `main` max + 1 (then + 2, ...) at merge time, so the right number is only known at ship.

The owner (`--owner cis|booking|tripplanner|crm`, default from the worktree's origin) and its migrations folder:
CIS `api/migrations/NNN_x.sql`, Booking `migrations/` (key bk-NNN), Partner `api/migrations/` (crm-NNN), TripPlanner
`migrations/` (tp-NNN). The branch's migrations are the files it adds to that folder (`git diff <base>...HEAD`), named
`NNN_<slug>.sql` (a guessed number) or `NEXT_<owner>[<n>]_<slug>.sql` (a placeholder: NEXT_cis, NEXT_bk, NEXT_crm,
NEXT_tp, or NEXT_booking / NEXT_tripplanner; NEXT_cis2 for a second file). Inside the branch's files the placeholder
token stands for the bare number ('NEXT_cis' -> '544', 'bk-NEXT_bk' -> 'bk-099', mNEXT_cis_edit -> m544_edit).

Plan: the numbers taken are the owner's files on the default branch of the app (`origin/main`, fetched first) and
the Infra copies (AA-CIS-Infra `db/migrations/<owner>/` on main and in open copy PRs); the branch's files get
max + 1, + 2, ... in their order (numbered files by number, then placeholders by name), as the preflight wants.
Every other open PR of the app that adds the same number is listed ("also claimed by"): whichever ships first keeps
it, the other is renumbered when it ships. --reserve N[,N] adds numbers taken by PRs shipped earlier in the same
wave (ship_wave.py passes them). --offline reads neither GitHub nor the network (no open PRs; Infra copies from the
local clone).

--apply, on a clean worktree, in ONE commit (`chore: renumber ...`, the branch's own `Refs` line):
  - `git mv` the migration file to its new name (and the branch's test files named by the number);
  - in every file the branch changes, code included, ONLY the known reference forms: the file's stem (`542_slug`),
    temp names (`m542_`), `M542` / `test_542_`, 'migration 542' / 'CIS 542' / 'cis/542' / 'migration:542',
    'AA-1413 (542)', the schema_versions row (`INSERT INTO shared.schema_versions ... VALUES ('542'`,
    `version = '542'`), `REQUIRED_CIS_SCHEMA = 542`, for Booking / CRM / TripPlanner the key (`bk-098`, `crm-106`, `tp-037`) and
    `booking/098`; in notes (.md) and test files also a quoted '542'. A literal that equals the number
    (`varchar(542)`, `BETWEEN 0 AND 542`, `INTERVAL '542 seconds'`, a UUID ...000542) is never touched;
  - in the comments of the migration file and of the tests named by the number (SQL `--`, Python `#`): every number
    token (not inside a word or number, not after '.', '#' or an id prefix like 'AA-', 'PR-', 'bk-');
  - `compiled_defaults.json` regenerated with the app's generator (CIS scripts/settings/gen_compiled_defaults.py,
    Partner api/scripts/gen_settings_defaults.py) when the branch changes it or the migration has a settings block.
Every changed line is printed (all of them for the migration file). An old number still in the code of the migration
file or a numbered test, or quoted in another code file, is listed as "left unchanged"; --strict (the wave tool's
--renumber passes it) then refuses with exit 4 and changes nothing, so a human renumbers that branch. An id derived
from the number in another spelling (Booking's policy id ...b980000...) is neither changed nor listed. The app's `migration_refs.py` check in CI
refuses an added line that still names the old `NNN_slug`.

--map OLD:NEW[,OLD:NEW]: a code PR (MIG-4: no migration file) that names its migration by number; the same rules for
the branch's other files, no file renamed, no generator run. Exit: 0 nothing to do (or done with --apply) | 1 a
renumber is needed (dry run) | 2 usage or an unreadable source | 4 --apply refused (dirty worktree, failed generator,
--strict with an old number left outside a known form).
Never pushes: the orchestrator pushes (ship_wave.py --renumber does it as the App). Holds no secrets.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from ship_common import ORG, ROOT, Result, Runner, ShipError, log

# --- owners ----------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Owner:
    key: str  # cis, booking, crm, tripplanner (ship_copy_apply owner names)
    repo: str
    mig_dir: str  # migrations folder, relative to the repo root
    prefix: str  # schema_versions key prefix: "", "bk-", "crm-", "tp-"
    aliases: tuple[str, ...]  # placeholder spellings: NEXT_<alias>
    gen: str = ""  # compiled defaults generator, relative to gen_cwd
    gen_cwd: str = ""
    defaults: str = ""  # the generated file, relative to the repo root


OWNERS: dict[str, Owner] = {
    "cis": Owner("cis", "AA-CIS-App", "api/migrations", "", ("cis",), "scripts/settings/gen_compiled_defaults.py",
                 ".", "shared/settings/compiled_defaults.json"),
    "booking": Owner("booking", "AA-Booking", "migrations", "bk-", ("booking", "bk")),
    "crm": Owner("crm", "AA-Partner", "api/migrations", "crm-", ("crm",), "scripts/gen_settings_defaults.py", "api",
                 "api/app/platform_settings/compiled_defaults.json"),
    "tripplanner": Owner("tripplanner", "AA-TripPlanner-Web", "migrations", "tp-", ("tripplanner", "tp")),
}
OWNER_ALIASES = {"cis": "cis", "booking": "booking", "bk": "booking", "crm": "crm", "partner": "crm",
                 "tripplanner": "tripplanner", "tp": "tripplanner"}
INFRA = "AA-CIS-Infra"


def owner_of_repo(repo: str) -> Owner | None:
    return next((o for o in OWNERS.values() if o.repo == repo), None)


def get_owner(name: str) -> Owner:
    key = OWNER_ALIASES.get(name.strip().lower())
    if not key:
        raise ShipError(f"unknown owner '{name}' (cis, booking, crm, tripplanner)", 2)
    return OWNERS[key]


# --- names -----------------------------------------------------------------------------------------------------------

NUM_FILE = re.compile(r"^(\d{3})_([A-Za-z0-9_]+)\.sql$")
ALL_ALIASES = sorted({a for o in OWNERS.values() for a in o.aliases}, key=len, reverse=True)
PLACEHOLDER = re.compile(r"NEXT_(" + "|".join(ALL_ALIASES) + r")(\d*)(?![0-9])")
PH_FILE = re.compile(r"^(NEXT_(?:" + "|".join(ALL_ALIASES) + r")\d*)_([A-Za-z0-9_]+)\.sql$")


def fmt(n: int) -> str:
    return f"{n:03d}"


def number_of(name: str) -> int | None:
    m = NUM_FILE.match(name)
    return int(m.group(1)) if m else None


def numbers_of(names) -> set[int]:
    return {n for n in (number_of(Path(x).name) for x in names) if n is not None}


def is_branch_migration(owner: Owner, path: str) -> bool:
    """A file directly in the owner's migrations folder named NNN_slug.sql or NEXT_<alias>[n]_slug.sql."""
    p = Path(path)
    if p.parent.as_posix() != owner.mig_dir:
        return False
    name = p.name
    if NUM_FILE.match(name):
        return True
    m = PH_FILE.match(name)
    return bool(m) and get_owner(PLACEHOLDER.match(m.group(1)).group(1)).key == owner.key


# --- plan ------------------------------------------------------------------------------------------------------------


@dataclass
class Rename:
    old_name: str  # file name in the migrations folder
    new_name: str
    old_token: str  # "542" or "NEXT_cis"
    new_num: str  # "544"


@dataclass
class Plan:
    owner: Owner
    floor: int  # max number taken (main, Infra, reserved)
    files: list[str]  # the branch's migration file names, in assignment order
    targets: list[int]  # the number each file gets, same order
    renames: list[Rename] = field(default_factory=list)
    claims: list[str] = field(default_factory=list)  # "544 also claimed by AA-CIS-App#1900"

    @property
    def keys(self) -> list[str]:
        return [f"{self.owner.prefix}{fmt(n)}" for n in self.targets]

    def lines(self) -> list[str]:
        o = self.owner
        out = [f"owner {o.key}: taken up to {o.prefix}{fmt(self.floor)} (main, Infra copies, reserved)"]
        if not self.files:
            out.append(f"no new migration file under {o.mig_dir}/ on this branch")
        for name, n in zip(self.files, self.targets):
            r = next((x for x in self.renames if x.old_name == name), None)
            out.append(f"  {name} -> {r.new_name} ({o.prefix}{fmt(n)})" if r else f"  {name}: ok ({o.prefix}{fmt(n)})")
        out += [f"  note: {c}" for c in self.claims]
        return out


def order_files(names: list[str]) -> list[str]:
    """Numbered files by number, then placeholders by name (a second placeholder file: NEXT_cis2)."""
    numbered = sorted((x for x in names if NUM_FILE.match(x)), key=lambda x: (number_of(x), x))
    holders = sorted(x for x in names if not NUM_FILE.match(x))
    return numbered + holders


def plan(owner: Owner, files: list[str], taken: set[int], *, reserved: set[int] | frozenset = frozenset(),
         claims: dict[int, list[str]] | None = None) -> Plan:
    """The branch's files get max(taken | reserved) + 1, + 2, ... (the preflight's rule at merge time)."""
    names = order_files([Path(f).name for f in files])
    floor = max(set(taken) | set(reserved), default=0)
    targets = [floor + i + 1 for i in range(len(names))]
    p = Plan(owner, floor, names, targets)
    for name, n in zip(names, targets):
        m = NUM_FILE.match(name)
        if m and int(m.group(1)) == n:
            continue
        token, slug = (m.group(1), m.group(2)) if m else PH_FILE.match(name).groups()
        p.renames.append(Rename(name, f"{fmt(n)}_{slug}.sql", token, fmt(n)))
    for n in targets:
        for who in sorted((claims or {}).get(n, [])):
            p.claims.append(f"{owner.prefix}{fmt(n)} also claimed by {who} (whichever ships first keeps it; the "
                            f"other is renumbered at its ship)")
    return p


# --- sources ---------------------------------------------------------------------------------------------------------


def _git(runner: Runner, wt, *args: str, timeout: float = 120) -> Result:
    return runner.run(["git", "-C", str(wt), *args], timeout=timeout)


def repo_of_worktree(runner: Runner, wt) -> str:
    r = _git(runner, wt, "config", "--get", "remote.origin.url")
    url = r.out.strip().rstrip("/")
    return re.sub(r"\.git$", "", url.rsplit("/", 1)[-1].rsplit(":", 1)[-1]) if r.ok and url else ""


def branch_files(runner: Runner, wt, base: str, *filters: str) -> list[str]:
    r = _git(runner, wt, "-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", *filters,
             f"{base}...HEAD")
    if not r.ok:
        raise ShipError(f"cannot diff {wt} against {base}: {r.last_line()}", 2)
    return [x.strip() for x in r.out.splitlines() if x.strip()]


def tree_names(runner: Runner, wt, ref: str, folder: str) -> list[str]:
    r = _git(runner, wt, "ls-tree", "--name-only", ref, f"{folder}/")
    if not r.ok:
        raise ShipError(f"cannot list {folder}/ on {ref}: {r.last_line()}", 2)
    return [Path(x.strip()).name for x in r.out.splitlines() if x.strip()]


def gh_names(runner: Runner, repo: str, folder: str, ref: str = "main") -> list[str]:
    """File names of a folder on a branch (GitHub contents API; read-only)."""
    r = runner.run(["gh", "api", f"repos/{ORG}/{repo}/contents/{folder}?ref={ref}", "--jq", ".[].name"], timeout=60)
    if not r.ok:
        raise ShipError(f"cannot list {repo}:{folder} on {ref}: {r.last_line()}", 2)
    return [x.strip() for x in r.out.splitlines() if x.strip()]


def open_pr_files(runner: Runner, repo: str) -> list[dict]:
    """[{number, headRefName, files: [path]}] of the repo's open PRs (one read-only call)."""
    r = runner.run(["gh", "pr", "list", "-R", f"{ORG}/{repo}", "--state", "open", "--limit", "200", "--json",
                    "number,headRefName,files"], timeout=90)
    if not r.ok:
        raise ShipError(f"cannot list the open PRs of {repo}: {r.last_line()}", 2)
    try:
        data = json.loads(r.out or "[]") or []
    except json.JSONDecodeError as e:
        raise ShipError(f"the open PR list of {repo} is not JSON ({e})", 2) from e
    return [{"number": int(p.get("number") or 0), "headRefName": str(p.get("headRefName") or ""),
             "files": [str(f.get("path") or "") for f in (p.get("files") or []) if isinstance(f, dict)]}
            for p in data if isinstance(p, dict)]


def infra_numbers(runner: Runner, owner: Owner, *, offline: bool = False) -> set[int]:
    """Numbers of the owner's copies on AA-CIS-Infra main and in its open copy PRs."""
    folder = f"db/migrations/{owner.key}"
    if offline:
        co = ROOT / "infra" / INFRA
        if not (co / ".git").exists():
            return set()
        r = _git(runner, co, "ls-tree", "--name-only", "origin/main", f"{folder}/")
        return numbers_of(r.out.split()) if r.ok else set()
    nums = numbers_of(gh_names(runner, INFRA, folder))
    for p in open_pr_files(runner, INFRA):
        nums |= numbers_of(f for f in p["files"] if Path(f).parent.as_posix() == folder)
    return nums


def open_claims(runner: Runner, owner: Owner, *, skip_numbers: set[int] = frozenset(), skip_branches=()) -> dict:
    """{number: ['<Repo>#<pr>', ...]} of the owner's files added by other open PRs of the app."""
    out: dict[int, list[str]] = {}
    for p in open_pr_files(runner, owner.repo):
        if p["number"] in skip_numbers or p["headRefName"] in skip_branches:
            continue
        for f in p["files"]:
            if Path(f).parent.as_posix() == owner.mig_dir:
                n = number_of(Path(f).name)
                if n is not None:
                    out.setdefault(n, []).append(f"{owner.repo}#{p['number']}")
    return out


# --- rewrite ---------------------------------------------------------------------------------------------------------
#
# Only KNOWN reference forms are rewritten in code, in every file (the migration file included): a migration often
# holds a literal that happens to equal its own number (varchar(100), BETWEEN 0 AND 100, INTERVAL '120 seconds', a
# UUID with ...542 in it), and the renumber commit of the wave tool's --renumber is pushed without a human reading it.
# Comments of the migration file and of tests named by the number (SQL '--', Python '#') are prose: there every
# number token is rewritten. A bare number left in the code of those files is reported; --strict refuses the renumber.

_TOKEN_PRE = r"(?<![0-9A-Za-z.#])(?<![A-Za-z]-)"  # not inside a word or a number, not an id (AA-541, PR #541, bk-541)
_TOKEN_POST = r"(?![0-9A-Za-z])"
_COMMENT = {".sql": "--", ".py": "#"}


def _alt(nums) -> str:
    return "|".join(re.escape(x) for x in sorted(nums, key=len, reverse=True))


def _known_forms(owner: Owner, alt: str, *, loose_quotes: bool) -> list[str]:
    """Regexes whose group 'n' is an old number in a form that can only name the migration."""
    n = r"(?P<n>" + alt + r")"
    pats = [
        r"(?<![A-Za-z0-9_])m" + n + r"(?=_[a-z])",  # temp names m542_edit
        r"(?<![A-Za-z0-9_])M" + n + r"(?![0-9A-Za-z_])",  # a test's M542 path constant
        r"(?<![A-Za-z0-9])test_" + n + r"(?=_)",  # def test_542_registered
        r"(?i)(?<![A-Za-z0-9])(?:migration|mig|cis|version)[ _/:-]?" + n + r"(?![0-9])",  # migration 542, cis/542
        r"REQUIRED_CIS_SCHEMA\s*=\s*" + n + r"(?![0-9])",
        r"(?<![A-Za-z0-9])AA-[0-9]+ \(" + n + r"\)",  # a COMMENT ON text: 'AA-1413 (542): ...'
        # the schema_versions row: INSERT INTO shared.schema_versions ... VALUES ('542', ...) and WHERE version = '542'
        r"(?is)insert\s+into\s+(?:shared\.)?schema_versions\b[^;]*?values\s*\(\s*['\"]" + n + r"(?=['\"])",
        r"(?i)(?<![A-Za-z0-9_])version\s*(?:=|<>|!=)\s*['\"]" + n + r"(?=['\"])",
    ]
    if owner.prefix:
        pats += [r"(?<![A-Za-z0-9])" + re.escape(owner.prefix) + n + r"(?![0-9])",  # bk-098, 'bk-098'
                 r"(?<![A-Za-z0-9])" + re.escape(owner.key) + r"/" + n + r"(?![0-9])"]  # booking/098
    if loose_quotes:  # notes and tests name the key as '542' / "542" (a wrong change there turns CI red)
        pats.append(r"(?<=['\"])" + n + r"(?=['\"])")
    return pats


def _comment_spans(text: str, marker: str) -> list[tuple[int, int]]:
    """(start, end) of each line comment: from the marker (outside a quoted string on that line) to the line end."""
    spans, pos = [], 0
    for line in text.splitlines(keepends=True):
        quote = ""
        for i, ch in enumerate(line):
            if quote:
                if ch == quote:
                    quote = ""
            elif ch in "'\"":
                quote = ch
            elif line.startswith(marker, i):
                spans.append((pos + i, pos + len(line.rstrip("\r\n"))))
                break
        pos += len(line)
    return spans


def _inside(spans, a: int, b: int) -> bool:
    return any(s[0] <= a and b <= s[1] for s in spans)


def _rewrite(text: str, owner: Owner, mapping: dict[str, str], *, broad: bool, stems: dict[str, str],
             path: str = "") -> tuple[str, list[str]]:
    """(new text, ['<line>: <text>' of old numbers left in code]). ONE pass over the original text: every match of
    every rule is collected first (earlier rules win an overlap), so 544->545 and 545->546 never chain."""
    ph = {k: v for k, v in mapping.items() if not k.isdigit()}
    nums = {k: v for k, v in mapping.items() if k.isdigit()}
    edits: list[tuple[int, int, str]] = []

    def take(a: int, b: int, new: str) -> None:
        if all(b <= s or a >= e for s, e, _ in edits):
            edits.append((a, b, new))

    for old, new in stems.items():  # the file's own stem: 542_slug -> 544_slug
        for m in re.finditer(r"(?<![A-Za-z0-9_])" + re.escape(old) + r"(?![A-Za-z0-9_])", text):
            take(m.start(), m.end(), new)
    if ph:
        for m in PLACEHOLDER.finditer(text):
            if m.group(0) in ph:
                take(m.start(), m.end(), ph[m.group(0)])
    left: list[str] = []
    if nums:
        alt = _alt(nums)
        p = Path(path)
        is_test = "tests" in p.parts or p.name.startswith("test_")
        for pat in _known_forms(owner, alt, loose_quotes=not path or p.suffix == ".md" or is_test):
            for m in re.finditer(pat, text):
                take(m.start("n"), m.end("n"), nums[m.group("n")])
        marker = _COMMENT.get(p.suffix, "")
        comments = _comment_spans(text, marker) if broad and marker else []
        token = re.compile(_TOKEN_PRE + r"(?P<n>" + alt + r")" + _TOKEN_POST)
        for s, e in comments:
            for m in token.finditer(text, s, e):
                take(m.start("n"), m.end("n"), nums[m.group("n")])
        if broad or (path and p.suffix != ".md"):
            # what is left: a bare old number in the code of a broad file, a quoted one in any other code file
            rest = token if broad else re.compile(r"(?<=['\"])(?P<n>" + alt + r")(?=['\"])")
            lines = text.splitlines()
            for m in rest.finditer(text):
                a, b = m.span("n")
                if _inside(comments, a, b) or _inside(edits, a, b):
                    continue
                line_no = text.count("\n", 0, a) + 1
                left.append(f"{line_no}: {lines[line_no - 1].strip()[:150]}")
    out, pos = [], 0
    for a, b, new in sorted(edits):
        out += [text[pos:a], new]
        pos = b
    out.append(text[pos:])
    return "".join(out), list(dict.fromkeys(left))


def rewrite(text: str, owner: Owner, mapping: dict[str, str], *, broad: bool, stems: dict[str, str],
            path: str = "") -> str:
    """Replace a renumbered migration's references. mapping {old token: new 3-digit number}: old tokens are numbers
    ('542') or placeholders ('NEXT_cis'). broad: the migration file or a test named by the number (comments too)."""
    return _rewrite(text, owner, mapping, broad=broad, stems=stems, path=path)[0]


def test_named(path: str, nums: set[str]) -> bool:
    """A test file of the branch whose name carries a renumbered number (test_aa1413_migration_542.py)."""
    p = Path(path)
    in_tests = "tests" in p.parts or p.name.startswith("test_")
    return in_tests and any(re.search(rf"(?<![0-9]){re.escape(n)}(?![0-9])", p.name) for n in nums)


def renamed_test(path: str, nums: dict[str, str]) -> str:
    p = Path(path)
    name = re.sub(r"(?<![0-9])(" + _alt(nums) + r")(?![0-9])", lambda m: nums[m.group(1)], p.name)
    return (p.parent / name).as_posix()


# --- apply -----------------------------------------------------------------------------------------------------------


def refs_line(runner: Runner, wt, base: str) -> str:
    r = _git(runner, wt, "log", "--format=%B", f"{base}..HEAD")
    m = re.search(r"^Refs (AA-\d+(?:, *AA-\d+)*)\s*$", r.out or "", re.M)
    return f"Refs {m.group(1)}" if m else ""


def _diff_lines(path: str, before: str, after: str, limit: int = 8) -> list[str]:
    a, b = before.splitlines(), after.splitlines()
    out = [f"  {path}:{i + 1}: {y.strip()[:150]}" for i, (x, y) in enumerate(zip(a, b)) if x != y]
    return out[:limit] + ([f"  {path}: ... {len(out) - limit} more changed line(s)"] if len(out) > limit else [])


def apply(runner: Runner, wt, owner: Owner, *, base: str, mapping: dict[str, str], renames: list[Rename],
          message: str, strict: bool = False) -> list[str]:
    """Rewrite the branch (see the module help) and commit once. Return the changed paths. ShipError exit 4 when the
    worktree is dirty, the generator fails, or (strict) an old number is left in code where no known form names it:
    then nothing is changed. Every rewrite is planned in memory first, then the files move and are written."""
    wt = str(wt)
    st = _git(runner, wt, "status", "--porcelain", "--untracked-files=no")
    if not st.ok or st.out.strip():
        raise ShipError(f"{wt}: modified tracked files: commit or set them aside (a WIP commit) before renumbering", 4)
    nums = {k for k in mapping if k.isdigit()}
    stems = {r.old_name[:-4]: r.new_name[:-4] for r in renames}
    moves = [(f"{owner.mig_dir}/{r.old_name}", f"{owner.mig_dir}/{r.new_name}") for r in renames]
    mig_paths = {new for _, new in moves}
    old_migs = {old for old, _ in moves}
    paths = [p for p in branch_files(runner, wt, base, "--diff-filter=AMR") if p not in old_migs]
    writes: list[tuple[str, str, str]] = []  # (target, before, after)
    left: list[str] = []
    for src, target in moves + [(p, p) for p in dict.fromkeys(paths) if p not in mig_paths]:
        named = False
        if src not in old_migs and PLACEHOLDER.search(Path(src).name):
            target = (Path(src).parent / rewrite(Path(src).name, owner, mapping, broad=False, stems={})).as_posix()
            named = True
        elif src not in old_migs and nums and test_named(src, nums):
            target = renamed_test(src, {k: mapping[k] for k in nums})
            named = True
        if target != src and src not in old_migs:
            moves.append((src, target))
        full = os.path.join(wt, src)
        if not os.path.isfile(full) or target == owner.defaults:
            continue
        try:
            with open(full, encoding="utf-8") as fh:
                before = fh.read()
        except (OSError, UnicodeDecodeError):
            continue  # binary or unreadable: not a reference holder
        after, rest = _rewrite(before, owner, mapping, broad=target in mig_paths or named, stems=stems, path=target)
        left += [f"  {target}:{x}" for x in rest]
        if after != before:
            writes.append((target, before, after))
    if left:
        log("old number left unchanged (no known reference form: a literal, or a form the rules do not know):")
        for line in left:
            log(line)
        if strict:
            raise ShipError(f"{len(left)} line(s) above still hold an old migration number outside a known form: "
                            f"renumber this branch by hand (nothing was changed in {wt})", 4)
    changed: set[str] = set()
    for src, target in moves:
        mv = _git(runner, wt, "mv", src, target)
        if not mv.ok:
            raise ShipError(f"git mv {src} {target} failed: {mv.last_line()}", 4)
        log(f"renamed {src} -> {target}")
        changed.add(target)
    for target, before, after in writes:
        with open(os.path.join(wt, target), "w", encoding="utf-8") as fh:
            fh.write(after)
        for line in _diff_lines(target, before, after, limit=1000 if target in mig_paths else 8):
            log(line)
        changed.add(target)
    if owner.gen and renames and _needs_defaults(wt, owner, paths, mig_paths):
        cwd = os.path.join(wt, owner.gen_cwd)
        g = runner.run(["bash", "-c", 'cd -- "$1" && exec python3 "$2"', "mig-number", cwd, owner.gen], timeout=300)
        if not g.ok:
            raise ShipError(f"{owner.gen} failed (exit {g.rc}: {g.last_line()}): the renumber is left uncommitted "
                            f"in {wt}", 4)
        log(f"regenerated {owner.defaults} ({owner.gen})")
        changed.add(owner.defaults)
    add = _git(runner, wt, "add", "-A", "--", *sorted(changed))
    if not add.ok:
        raise ShipError(f"git add failed: {add.last_line()}", 4)
    if _git(runner, wt, "diff", "--cached", "--quiet").ok:
        log("nothing changed")
        return []
    c = _git(runner, wt, "commit", "-q", "-m", message, timeout=600)
    if not c.ok:
        raise ShipError(f"git commit failed: {c.last_line()}", 4)
    return sorted(changed)


SETTINGS_BLOCK = re.compile(r"--\s*settings-(seed|guide|edit):begin")


def _needs_defaults(wt: str, owner: Owner, paths: list[str], mig_paths: set[str]) -> bool:
    if not owner.defaults or not os.path.isfile(os.path.join(wt, owner.gen_cwd, owner.gen)):
        return False
    if owner.defaults in paths:
        return True
    for p in mig_paths:
        try:
            if SETTINGS_BLOCK.search(Path(wt, p).read_text(encoding="utf-8")):
                return True
        except OSError:
            continue
    return False


def commit_message(owner: Owner, renames: list[Rename], refs: str, mapped: dict[str, str] | None = None) -> str:
    if renames:
        what = ", ".join(f"{owner.prefix}{r.old_token} -> {owner.prefix}{r.new_num}" for r in renames)
        subject = f"chore: renumber migration {what} (number assigned at ship)"
    else:
        what = ", ".join(f"{owner.prefix}{o} -> {owner.prefix}{n}" for o, n in (mapped or {}).items())
        subject = f"chore: follow the renumbered migration {what} (number assigned at ship)"
    return subject + (f"\n\n{refs}" if refs else "")


# --- CLI -------------------------------------------------------------------------------------------------------------


def parse_map(text: str) -> dict[str, str]:
    out = {}
    for pair in (x.strip() for x in text.split(",") if x.strip()):
        old, _, new = pair.partition(":")
        if not (old.strip().isdigit() and new.strip().isdigit()):
            raise ShipError(f"--map '{pair}': use OLD:NEW numbers (544:545)", 2)
        out[fmt(int(old))] = fmt(int(new))
    if not out:
        raise ShipError("--map needs OLD:NEW", 2)
    return out


def branch_plan(runner: Runner, wt, owner: Owner, *, base: str, reserved: set[int], offline: bool,
                branch: str = "") -> Plan:
    files = [f for f in branch_files(runner, wt, base, "--diff-filter=A") if is_branch_migration(owner, f)]
    main_names = tree_names(runner, wt, base, owner.mig_dir)
    taken = numbers_of(main_names) | infra_numbers(runner, owner, offline=offline)
    claims = {} if offline else open_claims(runner, owner, skip_branches={branch} if branch else ())
    return plan(owner, files, taken, reserved=reserved, claims=claims)


def main(argv: list[str] | None = None, runner: Runner | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("worktree", help="a worktree of the app repo, on the branch to ship")
    ap.add_argument("--owner", help="cis | booking | tripplanner | crm (default: from the worktree's origin)")
    ap.add_argument("--apply", action="store_true", help="renumber in one local commit (default: dry run)")
    ap.add_argument("--base", default="origin/main", help="the default branch ref (default origin/main, fetched)")
    ap.add_argument("--no-fetch", action="store_true", help="do not fetch the base first")
    ap.add_argument("--reserve", default="", help="numbers taken by PRs shipped earlier in the wave (544,545)")
    ap.add_argument("--map", dest="mapping", default="", help="code PR: OLD:NEW[,...] references only, no file")
    ap.add_argument("--offline", action="store_true", help="no GitHub reads (no open PRs; Infra from the local clone)")
    ap.add_argument("--strict", action="store_true",
                    help="refuse (exit 4, nothing changed) when an old number is left in code outside a known form")
    a = ap.parse_args(argv)
    runner = runner or Runner()
    wt = os.path.abspath(a.worktree)
    try:
        if not os.path.isdir(wt):
            raise ShipError(f"no such worktree: {wt}", 2)
        repo = repo_of_worktree(runner, wt)
        owner = get_owner(a.owner) if a.owner else owner_of_repo(repo)
        if owner is None:
            raise ShipError(f"{wt}: cannot tell the owner from origin '{repo or '?'}': pass --owner", 2)
        if not a.no_fetch and a.base.startswith("origin/"):
            br = a.base.split("/", 1)[1]
            f = _git(runner, wt, "fetch", "-q", "origin", f"+refs/heads/{br}:refs/remotes/origin/{br}", timeout=300)
            if not f.ok:
                raise ShipError(f"git fetch origin {br} failed: {f.last_line()}", 2)
        branch = _git(runner, wt, "rev-parse", "--abbrev-ref", "HEAD").out.strip()
        refs = refs_line(runner, wt, a.base)
        if a.mapping:
            mapping = parse_map(a.mapping)
            log(f"map {', '.join(f'{owner.prefix}{o} -> {owner.prefix}{n}' for o, n in mapping.items())} in the "
                f"files this branch changes")
            if not a.apply:
                log("dry run: --apply rewrites and commits")
                return 1
            changed = apply(runner, wt, owner, base=a.base, mapping=mapping, renames=[],
                            message=commit_message(owner, [], refs, mapping), strict=a.strict)
            log(f"committed {len(changed)} file(s)" if changed else "nothing to change")
            return 0
        reserved = {int(x) for x in a.reserve.split(",") if x.strip().isdigit()}
        p = branch_plan(runner, wt, owner, base=a.base, reserved=reserved, offline=a.offline,
                        branch="" if branch == "HEAD" else branch)
        for line in p.lines():
            log(line)
        if not p.renames:
            return 0
        if not a.apply:
            log(f"dry run: renumber with: python3 tools/github/mig_number.py {wt} --apply"
                + (f" --reserve {a.reserve}" if a.reserve else ""))
            log("note: only known reference forms move in code; --apply lists any old number left in code (a "
                "literal like varchar(N), or an id derived from the number): read those lines once")
            return 1
        mapping = {r.old_token: r.new_num for r in p.renames}
        changed = apply(runner, wt, owner, base=a.base, mapping=mapping, renames=p.renames,
                        message=commit_message(owner, p.renames, refs), strict=a.strict)
        log(f"committed {len(changed)} file(s); new keys: {', '.join(p.keys)} (push is the orchestrator's step)")
        return 0
    except ShipError as e:
        print(f"ERROR {e}", file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
