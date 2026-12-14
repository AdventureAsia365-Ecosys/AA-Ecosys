#!/usr/bin/env python3
"""Jira drafts from the session record and the state snapshot (AA-1419). Writes a draft file only; never posts.

    python3 tools/session/jira_drafts.py .tmp-session/S313-session.json \\
        --snapshot docs/audits/2026-12-15-S313-<slug>/state-snapshot.md \\
        --out docs/audits/2026-12-15-S313-<slug>/jira-drafts.md

One draft per Jira key that a shipped result of the session names (record.py add <S> result --jira <KEY> --shipped),
following skill aa-jira-update:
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


def group(rec: dict) -> tuple[dict[str, list[dict]], list[tuple[dict, str]]]:
    """({jira key: shipped result entries}, [(entry, why it is not drafted)])."""
    drafts: dict[str, list[dict]] = {}
    skipped: list[tuple[dict, str]] = []
    for e in rec.get("journal", []):
        if e.get("kind") != "result":
            continue
        if not e.get("jira"):
            skipped.append((e, "không gắn issue Jira (việc kỹ thuật / nội bộ)"))
        elif not e.get("shipped"):
            skipped.append((e, "chưa ship / chưa verify live"))
        else:
            for key in e["jira"]:
                drafts.setdefault(key, []).append(e)
    return drafts, skipped


def render(rec: dict, snapshot_text: str | None = None) -> str:
    taken, drift = snapshot_facts(snapshot_text)
    drafts, skipped = group(rec)
    s = rec["session"]
    out = [f"# Nháp Jira {s} ({close_outputs.vi_date(rec['date'])}) — CHƯA ĐĂNG, chờ Nghiệp duyệt", "",
           "Sinh bởi `tools/session/jira_drafts.py` từ bản ghi phiên (`.tmp-session/" + s + "-session.json`) "
           "và snapshot cuối phiên. Không đăng gì: Nghiệp duyệt nguyên văn rồi mới đăng bằng "
           "`tools/jira/post_comment.py` (dry run mặc định, `--post` để đăng). Không tag ai (chỉ báo cáo tuần PR-20 "
           "thứ Sáu mới tag, soạn tay).", ""]
    out.append(f"Số liệu lấy từ snapshot lúc {taken}." if taken else "Chưa có snapshot: lấy số trước khi duyệt.")
    if drift:
        out += ["", "**Snapshot có dòng lệch — kiểm trước khi đăng:**", ""] + [f"- {x}" for x in drift]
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
        drafts, skipped = group(rec)
        print(f"wrote {a.out}: {len(drafts)} draft(s) ({', '.join(sorted(drafts)) or 'none'}), "
              f"{len(skipped)} result(s) not for Jira")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
