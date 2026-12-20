#!/usr/bin/env python3
"""Jira drafts from the session record and the state snapshot (AA-1419). Writes a draft file only; never posts.

    python3 tools/session/jira_drafts.py .tmp-session/S313-session.json \\
        --snapshot docs/audits/2026-12-15-S313-<slug>/state-snapshot.md \\
        --out docs/audits/2026-12-15-S313-<slug>/jira-drafts.md

One draft per Jira issue that the shipped results of the session touch, following skill aa-jira-update:
  * each result is mapped to the Jira epic of its app (S317): the app comes from the result's Linear project
    (record.py add --project) and, when the project does not say (none, or "TripPlanner & AA-Booking"), from the repos
    of its PRs; then CIS -> PR-22, TripPlanner -> PR-24, Booking -> PR-25, CRM -> PR-26, Platform -> PR-27;
  * --jira on the result stays an explicit override for a feature story or a topic issue (PR-34, CON-44 for CIS
    photos by SKU); --jira naming the epic (or topic) of ANOTHER app is the S316 mistake: warned, and the result goes
    to its own app's epic (only a result whose app is a weak Platform guess, root/Infra PRs and no project, keeps it);
  * a result is for Jira when it is shipped and carries --jira or --jira-text; other results go to "Không lên Jira";
  * Vietnamese, opens "Dạ chị,", one bullet per shipped result (its `jira_text`, written for the business reader);
  * only shipped work: a result without --shipped is listed under "Không lên Jira" with the reason, never drafted;
  * no internal ids: a Linear id (AA-n) left in a line is removed and the line is flagged for rewording;
  * no mention, no question (the weekly PR-20 report, the only one with a mention, stays a hand step on Fridays);
  * a "câu → bằng chứng" table per draft for the tech lead (internal, not posted) and the reminder to read the issue's
    latest comments (at most 3-4 comments per feature issue) before posting;
  * numbers carry the snapshot time; a snapshot with DRIFT puts a warning at the top.
Posting stays manual: the tech lead approves, then tools/jira/post_comment.py (REST, dry run by default) posts.
Stdlib only, no network.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import close_outputs  # noqa: E402

INTERNAL_ID = re.compile(r"\s*\(?\bAA-[0-9]+\b\)?")
SNAP_TIME = re.compile(r"^# State snapshot — (?P<local>[0-9/]+ [0-9:]+)")
SNAP_ROW = re.compile(r"^(?P<level>DRIFT|UNKNOWN)\s+(?P<section>\S+)\s+(?P<text>.*)$")


def strip_ids(text: str) -> tuple[str, bool]:
    """(text without Linear ids, whether any was removed): Jira never shows internal codes (aa-jira-update rule 4)."""
    clean = re.sub(r"\s{2,}", " ", INTERNAL_ID.sub("", text)).strip()
    return clean, clean != text.strip()


def snapshot_facts(text: str | None) -> tuple[str | None, list[str]]:
    """(taken at, DRIFT / UNKNOWN summary rows) from a state-snapshot.md written by snapshot.py."""
    if not text:
        return None, []
    lines = text.splitlines()
    m = next((SNAP_TIME.match(x) for x in lines if SNAP_TIME.match(x)), None)
    rows = []
    in_summary = False
    for x in lines:
        if x.startswith("## Tóm tắt"):
            in_summary = True
        elif x.startswith("## ") and in_summary:
            break
        elif in_summary and (r := SNAP_ROW.match(x)):
            rows.append(f"{r.group('level')} {r.group('section')}: {r.group('text')}")
    return (m.group("local") if m else None), rows


# Jira epic of each app (skill aa-jira-update "Cấu trúc Jira"; PR-23 Portal tenant moved into the CRM web, AA-1036).
APP_EPIC = {"CIS": "PR-22", "TripPlanner": "PR-24", "Booking": "PR-25", "CRM": "PR-26", "Platform": "PR-27"}
EPIC_APP = {v: k for k, v in APP_EPIC.items()}
# Topic issues outside the app epics that one app's results may use through --jira (the record says so).
TOPIC_APP = {"CON-44": "CIS"}  # CIS tour photos by SKU
# Linear project (exact name, docs/linear-export) -> app; None = the project spans two apps, the PR repos decide.
PROJECT_APP = {
    "CIS Core — Pipeline, LLM & Platform": "CIS",
    "CIS Portal — Admin & Tenant UI": "CIS",
    "Data Platform — Schema, Ops & Scale": "Platform",
    "Partner CRM — AA-Partner": "CRM",
    "TripPlanner & AA-Booking": None,
}
# PR repo as record.py add --pr writes it (short alias or GitHub repo name), lower case -> app.
REPO_APP = {
    "cis": "CIS", "aa-cis-app": "CIS",
    "tp": "TripPlanner", "tripplanner": "TripPlanner", "aa-tripplanner-web": "TripPlanner",
    "booking": "Booking", "aa-booking": "Booking",
    "partner": "CRM", "crm": "CRM", "aa-partner": "CRM",
    "root": "Platform", "aa-ecosys": "Platform", "infra": "Platform", "aa-cis-infra": "Platform",
    "website": "Platform", "aa-website": "Platform",
}


def project_app(name: str | None) -> tuple[str | None, bool]:
    """(app, whether the project decides it) for a Linear project name; unknown names fall back to keywords."""
    if not name:
        return None, False
    name = name.strip()
    if name in PROJECT_APP:
        app = PROJECT_APP[name]
        return app, app is not None
    low = name.lower()
    for words, app in ((("tripplanner", "booking"), None), (("cis",), "CIS"), (("crm",), "CRM"), (("partner",), "CRM"),
                       (("tripplanner",), "TripPlanner"), (("booking",), "Booking"), (("platform",), "Platform"),
                       (("process",), "Platform")):
        if all(w in low for w in words):  # first match wins: "CIS Core — … & Platform" is CIS
            return app, app is not None
    return None, False


def repo_apps(prs: list[str]) -> list[str]:
    """Distinct apps of the PR repos, in PR order ("cis#12", "AA-Partner#569"); unknown repos are ignored."""
    out: list[str] = []
    for pr in prs:
        app = REPO_APP.get(pr.split("#", 1)[0].strip().lower())
        if app and app not in out:
            out.append(app)
    return out


SHARED_APPS = ("TripPlanner", "Booking")  # the two apps of the shared Linear project "TripPlanner & AA-Booking"


def shared_project(e: dict) -> bool:
    """Whether the result's Linear project is the shared TripPlanner + Booking one (exact name or both keywords)."""
    low = (e.get("project") or "").lower()
    return all(w in low for w in ("tripplanner", "booking"))


def result_app(e: dict) -> tuple[str | None, str, bool]:
    """(app, how it was found, strong) for one result entry; strong = a Linear project or an app repo said so.

    The Platform repos (root, Infra, Website) often carry tooling for one app, so a Platform-only answer is weak."""
    app, decided = project_app(e.get("project"))
    if decided:
        return app, f"project {e['project']}", True
    apps = repo_apps(e.get("prs") or [])
    product = [a for a in apps if a != "Platform"]
    if shared_project(e):
        product = [a for a in product if a in SHARED_APPS]
        if not product:  # the project says TripPlanner or Booking; root/Infra/Website (or other app) PRs cannot pick
            return None, "project chung TripPlanner & AA-Booking, PR không chỉ ra app", False
    if len(product) == 1:
        return product[0], "PR " + ", ".join(e.get("prs") or []), True
    if len(product) > 1:
        return None, "PR của nhiều app (" + ", ".join(product) + ")", False
    if apps:
        return "Platform", "PR " + ", ".join(e.get("prs") or []), False
    return None, "không có project Linear lẫn PR", False


def resolve(e: dict) -> tuple[list[str], list[str]]:
    """(Jira keys the result is drafted under, warnings) for one shipped Jira result."""
    app, how, strong = result_app(e)
    named = list(e.get("jira") or [])
    warnings: list[str] = []
    keys: list[str] = []
    for key in named:
        owner = EPIC_APP.get(key) or TOPIC_APP.get(key)
        if app is None and owner is not None and owner not in SHARED_APPS and shared_project(e):
            warnings.append(f"{key} là epic/chủ đề của {owner}, nhưng project là TripPlanner & AA-Booking → bỏ qua")
        elif owner is None or app is None or owner == app:
            keys.append(key)  # a feature story, or the right app's epic / topic: the explicit override stands
        elif strong:
            warnings.append(f"{key} là epic/chủ đề của {owner}, nhưng việc thuộc {app} ({how}) → gắn {APP_EPIC[app]}")
        else:
            keys.append(key)
            warnings.append(f"{key} ({owner}) giữ theo --jira; app chỉ đoán là {app} ({how})")
    if not keys:
        if app is None:
            warnings.append(f"không xác định được app ({how}): thêm record.py --project hoặc --jira")
        else:
            keys.append(APP_EPIC[app])
    return list(dict.fromkeys(keys)), warnings


def group(rec: dict) -> tuple[dict[str, list[dict]], list[tuple[dict, str]], list[tuple[dict, str]]]:
    """({jira key: shipped result entries}, [(entry, why it is not drafted)], [(entry, epic warning)])."""
    drafts: dict[str, list[dict]] = {}
    skipped: list[tuple[dict, str]] = []
    warned: list[tuple[dict, str]] = []
    for e in rec.get("journal", []):
        if e.get("kind") != "result":
            continue
        if not (e.get("jira") or e.get("jira_text")):
            skipped.append((e, "không gắn issue Jira (việc kỹ thuật / nội bộ)"))
        elif not e.get("shipped"):
            skipped.append((e, "chưa ship / chưa verify live"))
        else:
            keys, warnings = resolve(e)
            warned += [(e, w) for w in warnings]
            if not keys:
                skipped.append((e, "chưa rõ epic app (xem cảnh báo epic)"))
            for key in keys:
                drafts.setdefault(key, []).append(e)
    return drafts, skipped, warned


def render(rec: dict, snapshot_text: str | None = None) -> str:
    taken, drift = snapshot_facts(snapshot_text)
    drafts, skipped, warned = group(rec)
    s = rec["session"]
    out = [f"# Nháp Jira {s} ({close_outputs.vi_date(rec['date'])}) — CHƯA ĐĂNG, chờ Nghiệp duyệt", "",
           "Sinh bởi `tools/session/jira_drafts.py` từ bản ghi phiên (`.tmp-session/" + s + "-session.json`) "
           "và snapshot cuối phiên. Không đăng gì: Nghiệp duyệt nguyên văn rồi mới đăng bằng "
           "`tools/jira/post_comment.py` (dry run mặc định, `--post` để đăng). Không tag ai (chỉ báo cáo tuần PR-20 "
           "thứ Sáu mới tag, soạn tay).", ""]
    out.append(f"Số liệu lấy từ snapshot lúc {taken}." if taken else "Chưa có snapshot: lấy số trước khi duyệt.")
    if drift:
        out += ["", "**Snapshot có dòng lệch — kiểm trước khi đăng:**", ""] + [f"- {x}" for x in drift]
    if warned:
        out += ["", "**Cảnh báo epic — kiểm trước khi đăng** (mỗi kết quả gắn epic của app nó, AA-1419):", ""]
        out += [f"- {strip_ids(e['text'])[0][:80]}: {w}" for e, w in warned]
    out.append("")
    if not drafts:
        out += ["Không có việc đã ship gắn issue Jira trong phiên này: không có nháp.", ""]
    for n, (key, entries) in enumerate(sorted(drafts.items()), 1):
        out += ["---", "", f"## {n}. {key}", "",
                f"**Trước khi đăng:** đọc comment gần nhất trên {key} để không lặp; mỗi issue tính năng tối đa 3–4 "
                "comment (sắp vượt → tách story mới, `aa-jira-update`).", "",
                "**Nội dung sẵn đăng:**", "", "Dạ chị,", ""]
        evidence_rows = []
        for e in entries:
            line, had_id = strip_ids(e.get("jira_text") or e["text"])
            flag = "" if e.get("jira_text") and not had_id else "  ⚠ soạn lại cho người đọc nghiệp vụ"
            out.append(f"* {line}{flag}")
            ev = "; ".join(e.get("evidence") or []) or "⚠ thiếu bằng chứng"
            evidence_rows.append(f"| {line} | {ev} | {e['at'][11:16]} |")
        out += ["", "**Câu → bằng chứng** (nội bộ, không đăng):", "", "| Câu | Bằng chứng | Ghi lúc |", "|---|---|---|",
                *evidence_rows, ""]
    if skipped:
        out += ["---", "", "## Không lên Jira", ""]
        for e, why in skipped:
            text, _ = strip_ids(e["text"])
            out.append(f"- {text} — {why}")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("record", help=".tmp-session/S<nnn>-session.json")
    ap.add_argument("--snapshot", help="state-snapshot.md of the session close (tools/session/snapshot.py --out)")
    ap.add_argument("--out", help="write the drafts here (docs/audits/<date>-S<nnn>-<slug>/jira-drafts.md); "
                                  "default: print")
    a = ap.parse_args(argv)
    try:
        rec = json.loads(Path(a.record).read_text(encoding="utf-8"))
        snap = Path(a.snapshot).read_text(encoding="utf-8") if a.snapshot else None
    except (OSError, ValueError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1
    for key in ("session", "date"):
        if key not in rec:
            print(f"ERROR record has no {key!r}", file=sys.stderr)
            return 1
    text = render(rec, snap)
    problems = close_outputs.plan_sync.safety_problems(text)
    if problems:
        print("ERROR public safety: " + "; ".join(problems), file=sys.stderr)
        return 1
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")
        drafts, skipped, warned = group(rec)
        print(f"wrote {a.out}: {len(drafts)} draft(s) ({', '.join(sorted(drafts)) or 'none'}), "
              f"{len(skipped)} result(s) not for Jira, {len(warned)} epic warning(s)")
    else:
        print(text, end="")
    for e, w in group(rec)[2]:
        print(f"WARN epic: {strip_ids(e['text'])[0][:60]}: {w}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
