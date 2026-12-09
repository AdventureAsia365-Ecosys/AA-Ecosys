"""Unit tests of tools/ops/break_glass_pdf.py (AA-1117, go-live gate GL-06). No Chrome, no network."""
from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import break_glass_pdf as bg  # noqa: E402


class BreakGlassPdf(unittest.TestCase):
    def test_every_core_page_exists_in_the_repo(self) -> None:
        self.assertEqual(bg.missing_pages(), [])
        listed = bg.pages()
        self.assertIn("docs/ops/incident-response.md", listed)
        self.assertTrue(any(p.startswith("docs/ops/runbooks/rollback-") for p in listed))
        self.assertEqual(len(listed), len(set(listed)))

    def test_html_names_the_commit_every_page_and_escapes_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in bg.CORE_PAGES:
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text(f"# Invented page {rel}\n\nRun `a <b> & c`.\n", encoding="utf-8")
            (root / "docs/ops/runbooks/rollback-widget.md").write_text("# Roll back the widget\n", encoding="utf-8")
            out = bg.build_html(root, "abc123def456", date(2026, 12, 9))
        self.assertIn("commit <code>abc123def456</code>", out)
        self.assertIn("Built 2026-12-09", out)
        self.assertIn("Roll back the widget", out)
        self.assertIn("Run `a &lt;b&gt; &amp; c`.", out)
        self.assertEqual(out.count("<section "), len(bg.CORE_PAGES) + 1)

    def test_list_mode_prints_the_pages(self) -> None:
        self.assertEqual(bg.main(["--list"]), 0)


if __name__ == "__main__":
    unittest.main()
