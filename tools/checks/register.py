#!/usr/bin/env python3
"""The one check register (AA-1473): docs/ops/check-register.json lists every cross-app data check with its owner role,
schedule and runner, and holds the setting contract_minor_lag_days.

    python3 tools/checks/register.py list                  every check: owner role, schedule, runner, last count
    python3 tools/checks/register.py check [--workspace W] the register is complete and well formed (exit 1 if not)

`list` adds the count of each check from the last tour sync record (tools/tour-sync, last-check.json), so the orphan
plan count shows with its owner. `check` compares the register with the root tour sync checks
(tools/tour-sync/checks/*.sql) and the soft keys of docs/contracts/rules/soft-keys.v1.json; --workspace <checkout> also
with the Booking check files there (apps/AA-Booking/backend/app/ops/tour_sync_checks/; the app repos are present only in
the workspace, not in this repo's CI). Stdlib only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = Path("docs/ops/check-register.json")
SOFT_KEYS = Path("docs/contracts/rules/soft-keys.v1.json")
TOUR_SYNC = Path("tools/tour-sync/checks")
BOOKING_CHECKS = Path("apps/AA-Booking/backend/app/ops/tour_sync_checks")
OWNER_ROLES = ("tech lead", "business owner", "staff")
FIELDS = ("id", "owner_role", "runner", "schedule", "gate", "source", "what")
ID = re.compile(r"^[a-z][a-z0-9_]{2,80}$")
LAG_SETTING = "contract_minor_lag_days"


class RegisterError(ValueError):
    pass


def load(root: Path = ROOT) -> dict:
    try:
        reg = json.loads((root / REGISTER).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise RegisterError(f"{REGISTER}: cannot be read ({e})") from None
    if reg.get("version") != 1 or not isinstance(reg.get("checks"), list) or not isinstance(reg.get("runners"), dict):
        raise RegisterError(f"{REGISTER}: version 1 with runners and a list of checks")
    return reg


def lag_days(reg: dict) -> int:
    """The setting contract_minor_lag_days: its value (the file states its default next to it)."""
    s = (reg.get("settings") or {}).get(LAG_SETTING) or {}
    value, default = s.get("value"), s.get("default")
    for name, v in (("value", value), ("default", default)):
        if not isinstance(v, int) or isinstance(v, bool) or v < 1:
            raise RegisterError(f"{REGISTER}: settings.{LAG_SETTING}.{name} must be a whole number of days >= 1")
    return value


def shape_problems(reg: dict) -> list[str]:
    out = []
    try:
        lag_days(reg)
    except RegisterError as e:
        out.append(str(e))
    seen = set()
    for n, c in enumerate(reg["checks"]):
        where = f"checks[{n}] {c.get('id', '?')}"
        missing = [f for f in FIELDS if f not in c]
        if missing:
            out.append(f"{where}: without {', '.join(missing)}")
            continue
        if not ID.match(c["id"]) or c["id"] in seen:
            out.append(f"{where}: the id is lower case and unique")
        seen.add(c["id"])
        if c["owner_role"] not in OWNER_ROLES:
            out.append(f"{where}: owner_role is one of {', '.join(OWNER_ROLES)}")
        if c["runner"] not in reg["runners"]:
            out.append(f"{where}: runner {c['runner']} is not in runners")
        if not isinstance(c["gate"], bool):
            out.append(f"{where}: gate is true or false")
        if not all(isinstance(c[f], str) and c[f].strip() for f in ("schedule", "source", "what")):
            out.append(f"{where}: schedule, source and what are text")
    return out


def _header(path: Path) -> dict[str, str]:
    return dict(re.findall(r"^--\s*([a-z_]+):\s*(.+?)\s*$", path.read_text(encoding="utf-8"), re.M))


def coverage_problems(reg: dict, root: Path = ROOT, workspace: Path | None = None) -> list[str]:
    """Checks that exist but are not registered, and registered checks that do not exist."""
    by_id = {c.get("id"): c for c in reg["checks"]}
    out = []
    files = {p.stem: _header(p) for p in sorted((root / TOUR_SYNC).glob("*.sql"))}
    # A `reads: job` file is a check of its own when its query names its own id; without that it only carries the
    # checks of an app's job, and those are registered under their own ids.
    runnable = {i for i, h in files.items() if h.get("reads", "count") == "count"
                or f"'{i}' AS id" in (root / TOUR_SYNC / f"{i}.sql").read_text(encoding="utf-8")}
    for i in sorted(runnable - set(by_id)):
        out.append(f"{TOUR_SYNC}/{i}.sql: not in the register")
    for i, c in by_id.items():
        if str(c.get("runner", "")).startswith("tour-sync-") and i not in runnable:
            out.append(f"{i}: the register names a tour sync check that {TOUR_SYNC} does not hold")
    keys = json.loads((root / SOFT_KEYS).read_text(encoding="utf-8")).get("keys", [])
    for k in keys:
        c = by_id.get(k.get("id"))
        if c is None:
            out.append(f"{SOFT_KEYS}: {k.get('id')} is not in the register")
        elif c.get("gate") is not k.get("gate") or (k.get("consumer") == "booking" and c.get("runner") != "booking-job"):
            out.append(f"{k['id']}: gate and runner in the register follow {SOFT_KEYS}")
    folder = workspace / BOOKING_CHECKS if workspace else None
    if folder is not None and folder.is_dir():
        booking = {p.stem for p in folder.glob("*.sql")}
        registered = {i for i, c in by_id.items() if c.get("runner") == "booking-job"}
        out += [f"{BOOKING_CHECKS}/{i}.sql: not in the register" for i in sorted(booking - registered)]
        out += [f"{i}: the register names a Booking check that {BOOKING_CHECKS} does not hold"
                for i in sorted(registered - booking)]
    return out


def last_counts(state_dir: Path | None) -> dict[str, dict]:
    """The checks of the last tour sync record by id ({} when there is none)."""
    if state_dir is None:
        return {}
    try:
        last = json.loads((state_dir / "last-check.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {c["id"]: {**c, "recorded_at": last.get("recorded_at")} for c in last.get("checks", []) if "id" in c}


def list_checks(reg: dict, counts: dict[str, dict]) -> list[str]:
    lines = [f"{'check':44} {'owner role':14} {'gate':5} {'last':>8}  schedule"]
    for c in reg["checks"]:
        got = counts.get(c["id"])
        last = f"{got['count']} {got['result']}" if got else "-"
        lines.append(f"{c['id']:44} {c['owner_role']:14} {'yes' if c['gate'] else 'no':5} {last:>8}  {c['schedule']}")
    lines.append(f"setting {LAG_SETTING} = {lag_days(reg)} days")
    return lines


def _state_dir() -> Path | None:
    sys.path.insert(0, str(ROOT / "tools" / "tour-sync"))
    try:
        import tour_state  # noqa: PLC0415 — the tour sync state files (shared with the hook)

        return tour_state.state_dir()
    except Exception:  # noqa: BLE001 — no state is fine for a listing
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools/checks/register.py", description=(__doc__ or "").split("\n\n")[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    sub.add_parser("list", help="every check with its owner role, schedule and last count")
    chk = sub.add_parser("check", help="the register is complete and well formed")
    chk.add_argument("--workspace", type=Path, help="a checkout with apps/ (the main workspace): also compare with the "
                     "Booking check files there")
    a = ap.parse_args(argv)
    try:
        reg = load()
        if a.mode == "list":
            print("\n".join(list_checks(reg, last_counts(_state_dir()))))
            return 0
        problems = shape_problems(reg) + coverage_problems(reg, ROOT, a.workspace)
    except (RegisterError, OSError, json.JSONDecodeError) as e:
        print(f"check register: {e}", file=sys.stderr)
        return 2
    for p in problems:
        print(f"check register: {p}", file=sys.stderr)
    print(f"check register: {len(reg['checks'])} checks, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
