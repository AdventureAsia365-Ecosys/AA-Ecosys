"""Resolve repo source labels to live GitHub URLs and check each file exists on the default branch."""
import re
import subprocess
from urllib.parse import urlparse
from pathlib import Path

WS = Path("/home/nghiep/projects/AA-Ecosys")
ORG = "https://github.com/AdventureAsia365-Ecosys"
SESSION_BRANCH = "docs/s303-session"


def _exists(repo: Path, ref: str, path: str) -> bool:
    return subprocess.run(["git", "-C", str(repo), "cat-file", "-e", f"{ref}:{path}"],
                          capture_output=True).returncode == 0


def resolve(label: str):
    """(label, url, status) where status is 'ok', 'session' (only on the S303 branch) or 'missing'."""
    if label.startswith("http"):
        url, _, note = label.partition(" ")
        return pretty(url, note), url, "ok"
    path = label.strip().split()[0]
    m = re.match(r"(apps|infra)/([^/]+)/(.+)", path)
    if m:
        repo = WS / m.group(1) / m.group(2)
        rel = m.group(3)
        ok = _exists(repo, "origin/main", rel)
        return label, f"{ORG}/{m.group(2)}/blob/main/{rel}", "ok" if ok else "missing"
    if _exists(WS, "origin/master", path):
        return label, f"{ORG}/AA-Ecosys/blob/master/{path}", "ok"
    sess = WS / ".tmp-session/wt/s303-root-session"
    if (sess / path).exists():
        return label, f"{ORG}/AA-Ecosys/blob/master/{path}", "session"
    return label, f"{ORG}/AA-Ecosys/blob/master/{path}", "missing"


def pretty(url: str, note: str = "") -> str:
    """Short human label for a raw URL (keeps the note in brackets)."""
    m = re.match(r"https://adventure-asia\.atlassian\.net/browse/([A-Z]+-\d+)(?:\?focusedCommentId=(\d+))?", url)
    if m:
        t = f"Jira {m.group(1)}" + (f" (comment {m.group(2)})" if m.group(2) else "")
    elif "SJD31VTYU1YNP98fyePMNT" in url:
        t = "Bảng 36 câu CRM (trả lời 20/10)"
    elif "191pTSn1GuMLYZJ_FfexAQ9NZh5q1GnNqLCbdH7tqmVc" in url:
        t = "Sheet \"Open asks\""
    elif urlparse(url).hostname == "drive.google.com":
        t = "Thư mục Google Drive"
    elif m := re.match(r"https://linear\.app/[^/]+/issue/([A-Z]+-\d+)", url):
        t = f"Linear {m.group(1)}"
    else:
        t = url
    return f"{t} {note}".strip()
