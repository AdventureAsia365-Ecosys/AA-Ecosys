#!/usr/bin/env python3
"""Contract minor lag (AA-1473): does a consumer handle a minor of a contract older than the producer has served for too
long? Red after contract_minor_lag_days (setting of docs/ops/check-register.json, default stated there).

    python3 tools/contracts/minor_lag.py [--lag-days N] [--consumers FILE] [--today YYYY-MM-DD] [--workspace DIR]

Each consumer declares the newest minor it handles in docs/contracts/rules/consumer-minors.v1.json. The producer's
current minor is the contract file: `info.version` of an HTTP contract (`<name>.v<major>.openapi.yaml`), or the newest
`<name>.v<major>.<minor>.json` of a JSON Schema contract. The day the producer first served a minor newer than the
declared one comes from git history: the first commit whose `info.version` passed it (or that added the newer JSON
file). Lag = today - that day; red when it is above the setting. Needs the history back to that commit (CI:
fetch-depth 0; a shallow clone that ends earlier is refused).
--workspace: also compare each declaration with the version of the consumer's own copy (`declared_in`, present only
in the workspace), so a stale declaration shows.

Exit: 0 every consumer within the setting | 1 a consumer lags too long, or a declaration is wrong | 2 cannot run.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = Path("docs/contracts")
CONSUMERS = CONTRACTS / "rules" / "consumer-minors.v1.json"
REGISTER = Path("docs/ops/check-register.json")
SETTING = "contract_minor_lag_days"
NAME = re.compile(r"^[a-z][a-z0-9_.]*\.v(\d+)$")
VERSION = re.compile(r"^(\d+)\.(\d+)$")
INFO_VERSION = re.compile(r"^[ \t]+version:\s*[\"']?(\d+(?:\.\d+)?)[\"']?\s*$")

# (path relative to the repo) -> ([(commit day, file text at that commit)] newest first, truncated): truncated = the
# oldest commit listed is the edge of a shallow clone, so older history of the file may be missing
History = Callable[[Path], tuple[list[tuple[date, str]], bool]]


class Refused(Exception):
    pass


def parse(version: str) -> tuple[int, int]:
    m = VERSION.match(str(version))
    if m:
        return int(m.group(1)), int(m.group(2))
    if re.fullmatch(r"\d+", str(version)):
        return int(version), 0
    raise Refused(f"{version!r} is not <major>.<minor>")


def info_version(text: str) -> tuple[int, int] | None:
    """`info.version` of an OpenAPI file: the first indented `version:` line of the top-level `info:` block."""
    inside = False
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            inside = line.rstrip() == "info:"
            continue
        m = INFO_VERSION.match(line) if inside else None
        if m:
            return parse(m.group(1))
    return None


def git_history(root: Path) -> History:
    shallow_file = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-path", "shallow"],
                                  capture_output=True, text=True, check=False).stdout.strip()
    edge = set()
    if shallow_file:
        p = Path(shallow_file) if Path(shallow_file).is_absolute() else root / shallow_file
        edge = set(p.read_text().split()) if p.is_file() else set()

    def history(path: Path) -> tuple[list[tuple[date, str]], bool]:
        log = subprocess.run(["git", "-C", str(root), "log", "--format=%H %cs", "--", str(path)],
                             capture_output=True, text=True, check=False)
        if log.returncode != 0:
            raise Refused(f"git log failed: {log.stderr.strip()[:200]}")
        out, sha = [], ""
        for line in log.stdout.splitlines():
            sha, day = line.split()
            shown = subprocess.run(["git", "-C", str(root), "show", f"{sha}:{path.as_posix()}"],
                                   capture_output=True, text=True, check=False)
            out.append((date.fromisoformat(day), shown.stdout if shown.returncode == 0 else ""))
        return out, sha in edge

    return history


@dataclass
class Lag:
    contract: str
    consumer: str
    handles: tuple[int, int]
    serves: tuple[int, int]
    since: date | None  # the day the producer first served a newer minor; None = no lag

    def days(self, today: date) -> int:
        return (today - self.since).days if self.since else 0


def producer(root: Path, contract: str, history: History) -> tuple[tuple[int, int], Callable[[tuple[int, int]], date]]:
    """(the minor the producer serves, a function: declared minor -> the day the producer first served a newer one)."""
    m = NAME.match(contract)
    if not m:
        raise Refused(f"{contract}: a contract is named <name>.v<major>")
    major = int(m.group(1))
    yaml_file = root / CONTRACTS / f"{contract}.openapi.yaml"
    if yaml_file.exists():
        serves = info_version(yaml_file.read_text(encoding="utf-8"))
        if serves is None or serves[0] != major:
            raise Refused(f"{yaml_file.name}: no info.version of major {major}")
        rel = yaml_file.relative_to(root)

        def passed_yaml(handles: tuple[int, int]) -> date:
            first, entries, truncated = None, *history(rel)
            for day, text in entries:  # newest first: walk back while the file serves a newer minor
                v = info_version(text)
                if v is None or v <= handles:
                    break
                first = day
            else:
                if truncated:
                    raise Refused(f"{rel}: the shallow clone ends before the file served {handles[0]}.{handles[1]} "
                                  "(CI: fetch-depth 0)")
            if first is None:
                raise Refused(f"{rel}: no commit serves a minor newer than {handles[0]}.{handles[1]}")
            return first

        return serves, passed_yaml
    stem = contract[: contract.rindex(".v")]
    files = {}
    for p in (root / CONTRACTS).glob(f"{stem}.v{major}*.json"):
        fm = re.fullmatch(rf"{re.escape(stem)}\.v{major}(?:\.(\d+))?\.json", p.name)
        if fm:
            files[(major, int(fm.group(1) or 0))] = p
    if not files:
        raise Refused(f"{contract}: no contract file in {CONTRACTS}")

    def passed_json(handles: tuple[int, int]) -> date:
        days = []
        for p in (p for v, p in files.items() if v > handles):
            entries, truncated = history(p.relative_to(root))
            if truncated:
                raise Refused(f"{p.name}: the shallow clone ends before the file was added (CI: fetch-depth 0)")
            if entries:
                days.append(entries[-1][0])  # the oldest commit adds the file
        if not days:
            raise Refused(f"{contract}: no history for the files newer than {handles[0]}.{handles[1]}")
        return min(days)

    return max(files), passed_json


def lags(root: Path, consumers: dict, history: History) -> list[Lag]:
    if consumers.get("version") != 1 or not isinstance(consumers.get("consumers"), list):
        raise Refused(f"{CONSUMERS}: version 1 with a list of consumers")
    out = []
    for c in consumers["consumers"]:
        try:
            contract, consumer, handles = c["contract"], c["consumer"], parse(c["handles"])
        except KeyError as e:
            raise Refused(f"{CONSUMERS}: a consumer without {e}") from None
        serves, passed = producer(root, contract, history)
        if handles[0] != serves[0]:
            raise Refused(f"{contract} {consumer}: handles a minor of another major ({c['handles']})")
        out.append(Lag(contract, consumer, handles, serves, passed(handles) if handles < serves else None))
    return out


def copy_problems(consumers: dict, workspace: Path) -> list[str]:
    """A declaration that differs from the version of the consumer's own copy (workspace only)."""
    out = []
    for c in consumers.get("consumers", []):
        copy = workspace / c.get("declared_in", "")
        if not c.get("declared_in") or not copy.is_file():
            continue
        v = info_version(copy.read_text(encoding="utf-8"))
        if v is not None and v != parse(c["handles"]):
            out.append(f"{c['contract']} {c['consumer']}: declares {c['handles']}, its copy {c['declared_in']} is "
                       f"{v[0]}.{v[1]}: raise the declaration in {CONSUMERS}")
    return out


def lag_setting(root: Path) -> int:
    s = (json.loads((root / REGISTER).read_text(encoding="utf-8")).get("settings") or {}).get(SETTING) or {}
    if not isinstance(s.get("value"), int) or s["value"] < 1:
        raise Refused(f"{REGISTER}: settings.{SETTING}.value must be a whole number of days >= 1")
    return s["value"]


def main(argv: list[str] | None = None, history: History | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools/contracts/minor_lag.py", description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("--lag-days", type=int, help=f"override the setting {SETTING} for this run")
    ap.add_argument("--consumers", type=Path, help=f"another declaration file (default {CONSUMERS})")
    ap.add_argument("--today", type=date.fromisoformat, help="the day to measure the lag at (default today, UTC)")
    ap.add_argument("--workspace", type=Path, help="a checkout with apps/: compare declarations with the copies")
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    root = a.root.resolve()
    try:
        limit = a.lag_days if a.lag_days is not None else lag_setting(root)
        if limit < 1:
            raise Refused("--lag-days must be >= 1")
        consumers = json.loads((a.consumers or root / CONSUMERS).read_text(encoding="utf-8"))
        today = a.today or datetime.now(UTC).date()
        found = lags(root, consumers, history or git_history(root))
        problems = copy_problems(consumers, a.workspace) if a.workspace else []
    except (Refused, OSError, json.JSONDecodeError, ValueError) as e:
        print(f"minor lag: REFUSED: {e}", file=sys.stderr)
        return 2
    red = False
    for x in found:
        days = x.days(today)
        state = "RED" if days > limit else ("LAG" if x.since else "OK")
        red = red or state == "RED"
        since = f" since {x.since.isoformat()} ({days} days, limit {limit})" if x.since else ""
        print(f"{state:4} {x.contract} {x.consumer}: handles {x.handles[0]}.{x.handles[1]}, the producer serves "
              f"{x.serves[0]}.{x.serves[1]}{since}")
    for p in problems:
        print(f"WRONG {p}")
    print(f"minor lag: {len(found)} consumer(s), limit {limit} days ({SETTING})")
    return 1 if red or problems else 0


if __name__ == "__main__":
    sys.exit(main())
