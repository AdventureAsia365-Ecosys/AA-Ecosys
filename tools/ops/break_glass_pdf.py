#!/usr/bin/env python3
"""AA-1117 (go-live gate GL-06, second half) — build the break-glass copy of the core runbooks: one self-contained
HTML file and, with a headless Chrome or Chromium on the machine, its PDF.

Why: the admin docs page is served by CIS, so it goes down with CIS; the engineering handbook (section 4.3) asks for
a PDF of the operations index, the rollback runbooks and incident response on Drive before prod, and ADR 0012 decision
11 item 6 puts "the break-glass PDF copy of the core runbooks in place" in the go-live gate.

The copy says which commit it came from (Drive is never a source: handbook 4.3) and lists every page with its path.
Pages are rendered as plain preformatted text (no Markdown library: standard library only), so nothing is lost or
re-interpreted; commands stay copyable.

    python3 tools/ops/break_glass_pdf.py --out .tmp-session/break-glass            # HTML (+ PDF when Chrome exists)
    python3 tools/ops/break_glass_pdf.py --out .tmp-session/break-glass --no-pdf   # HTML only
    python3 tools/ops/break_glass_pdf.py --list                                    # the pages it takes

Then the orchestrator or the tech lead uploads the PDF to the business owner's Drive folder (runbook: docs/ops/
runbooks/break-glass.md, "Offline copy"). Re-run after a change to any listed page; the file name carries the commit.
"""
from __future__ import annotations

import argparse
import html
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Optional, Sequence

REPO_ROOT = Path(__file__).resolve().parents[2]

# The core runbooks: the operations index, incident response, working without the agent, break-glass access, the
# database restore and every rollback runbook (handbook 4.3). A page added to docs/ops/runbooks/rollback-*.md is taken
# automatically; any other page joins by being listed here.
CORE_PAGES = (
    "docs/ops/README.md",
    "docs/ops/incident-response.md",
    "docs/ops/run-without-agent.md",
    "docs/ops/runbooks/break-glass.md",
    "docs/ops/runbooks/restore-rds-pitr.md",
    "docs/ops/runbooks/restore-schema.md",
    "docs/ops/runbooks/secret-rotation.md",
)
ROLLBACK_GLOB = "docs/ops/runbooks/rollback-*.md"
CHROME_NAMES = ("google-chrome", "chromium", "chromium-browser", "chrome")


def pages(root: Path = REPO_ROOT) -> list[str]:
    rollbacks = sorted(str(p.relative_to(root)) for p in root.glob(ROLLBACK_GLOB))
    return list(CORE_PAGES) + [p for p in rollbacks if p not in CORE_PAGES]


def missing_pages(root: Path = REPO_ROOT) -> list[str]:
    return [p for p in pages(root) if not (root / p).is_file()]


def commit_of(root: Path = REPO_ROOT) -> str:
    try:
        out = subprocess.run(["git", "-C", str(root), "rev-parse", "--short=12", "HEAD"], capture_output=True,
                             text=True, check=True, timeout=10)
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def _title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def build_html(root: Path, commit: str, today: date) -> str:
    parts = []
    toc = []
    for i, rel in enumerate(pages(root), 1):
        text = (root / rel).read_text(encoding="utf-8")
        title = _title(text, rel)
        toc.append(f'<li><a href="#p{i}">{html.escape(title)}</a> <code>{html.escape(rel)}</code></li>')
        parts.append(
            f'<section id="p{i}"><h2>{i}. {html.escape(title)}</h2><p class="path">{html.escape(rel)} @ '
            f"{html.escape(commit)}</p><pre>{html.escape(text)}</pre></section>"
        )
    return (
        "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        f"<title>AA break-glass runbooks {html.escape(commit)}</title><style>"
        "body{font-family:sans-serif;margin:1.5cm}pre{white-space:pre-wrap;font-size:9pt;line-height:1.3}"
        "section{page-break-before:always}.path{color:#555;font-size:9pt}h1{font-size:20pt}"
        "</style></head><body>"
        "<h1>Adventure Asia - break-glass copy of the core runbooks</h1>"
        f"<p>Built {today.isoformat()} from commit <code>{html.escape(commit)}</code> of the AA-Ecosys repository. "
        "This copy is for when the admin docs page is down; the repository is the source. A newer commit may have "
        "changed a page: check the date before following a step.</p>"
        f"<ol>{''.join(toc)}</ol>{''.join(parts)}</body></html>"
    )


def find_chrome() -> Optional[str]:
    for name in CHROME_NAMES:
        found = shutil.which(name)
        if found:
            return found
    return None


def print_pdf(chrome: str, html_path: Path, pdf_path: Path) -> bool:
    cmd = [chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}",
           html_path.resolve().as_uri()]
    try:
        subprocess.run(cmd, capture_output=True, check=True, timeout=120)  # noqa: S603
    except (OSError, subprocess.SubprocessError):
        return False
    return pdf_path.is_file() and pdf_path.stat().st_size > 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--out", default=".tmp-session/break-glass")
    p.add_argument("--no-pdf", action="store_true")
    p.add_argument("--list", action="store_true")
    args = p.parse_args(argv)
    if args.list:
        print("\n".join(pages()))
        return 0
    gone = missing_pages()
    if gone:
        print(f"missing pages: {', '.join(gone)}", file=sys.stderr)
        return 1
    commit = commit_of()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"aa-break-glass-runbooks-{date.today().isoformat()}-{commit}"
    html_path = out / f"{stem}.html"
    html_path.write_text(build_html(REPO_ROOT, commit, date.today()), encoding="utf-8")
    print(f"html: {html_path} ({len(pages())} pages)")
    if args.no_pdf:
        return 0
    chrome = find_chrome()
    if not chrome:
        print("no headless Chrome or Chromium found: open the HTML in a browser and print it to PDF", file=sys.stderr)
        return 2
    pdf_path = out / f"{stem}.pdf"
    if not print_pdf(chrome, html_path, pdf_path):
        print("Chrome could not print the PDF: open the HTML in a browser and print it", file=sys.stderr)
        return 2
    print(f"pdf: {pdf_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
