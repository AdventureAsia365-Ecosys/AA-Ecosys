"""Tests for display_format_check.py (GRD-21, AA-1209 S311). Offline: a temporary git repo with invented files.
Run: python3 -m unittest discover -s tools/kit -p 'test_*.py'"""
from __future__ import annotations

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import display_format_check as d  # noqa: E402

# git's repo-local variables (set when this runs under a git hook) would point the temp repo at the real clone (S272)
for _git_var in ("GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT",
                 "GIT_OBJECT_DIRECTORY", "GIT_DIR", "GIT_WORK_TREE", "GIT_IMPLICIT_WORK_TREE", "GIT_GRAFT_FILE",
                 "GIT_INDEX_FILE", "GIT_NO_REPLACE_OBJECTS", "GIT_REPLACE_REF_BASE", "GIT_PREFIX", "GIT_SHALLOW_FILE",
                 "GIT_COMMON_DIR"):
    os.environ.pop(_git_var, None)

SMOKE = """// the studio from price on the Marketplace card (invented tour "Lantern Bay loop")
// it used to read "From $245 per person"
const priceLine = (amount: number) => `From $${amount} per person`;
const total = 'Total $1,250.50';
const kept = `From ${amount} USD per person`;
const day = 'Starts 12/31/2026';
const named = 'Starts Oct 9, 2026';
const ok = 'Starts 9 Oct 2026';
const regex = text.replace(/(a)/, '$1');
await form.getByTestId('date-input').fill('01/12/2027');
"""


class Repo:
    def __init__(self, tmp: str):
        self.dir = Path(tmp)
        self.git("init", "-q", "-b", "main")
        self.write("web/app/_kit/core/format.ts", "export const v = 1\n")
        self.write("web/app/_kit/core/Badge.tsx", "export const b = 1\n")
        self.write("e2e/smoke-portal/studio-price.spec.ts", SMOKE)
        self.write("web/app/tours/page.tsx", "const label = 'From $245';\n")  # app code, not e2e: never read
        self.write("tests/e2e/helpers/money.py", "EXPECTED = 'US$ 12'\n# 'From $999' in a comment\n")
        self.commit("base")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.dir), "-c", "user.email=t@example.invalid", "-c", "user.name=t",
                               *args], check=True, capture_output=True, text=True).stdout

    def write(self, rel: str, text: str) -> None:
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def commit(self, msg: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)


def run(argv: list[str]) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = d.main(argv)
    return rc, out.getvalue()


class DisplayFormatTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Repo(self.tmp.name)

    def test_a_money_rule_change_lists_the_old_strings(self):
        self.repo.write("web/app/_kit/core/format.ts", "export const v = 2\n")
        self.repo.commit("money rule")
        rc, out = run(["check", "--repo-dir", str(self.repo.dir), "--base", self.repo.base])
        self.assertEqual(rc, 0)
        self.assertIn("rule(s) money, date changed by this diff", out)
        self.assertIn("e2e/smoke-portal/studio-price.spec.ts:3: [money] a symbol before a template amount", out)
        self.assertIn("e2e/smoke-portal/studio-price.spec.ts:4: [money] a currency symbol before the amount", out)
        self.assertIn("e2e/smoke-portal/studio-price.spec.ts:6: [date] a numeric date with slashes", out)
        self.assertIn("e2e/smoke-portal/studio-price.spec.ts:7: [date] a month-first date", out)
        self.assertIn("tests/e2e/helpers/money.py:1: [money] a US$ amount", out)
        for absent in (":2:", ":5:", ":8:", ":9:", ":10:", "web/app/tours/page.tsx", "money.py:2"):
            self.assertNotIn(absent, out)  # comments, the new format, regex groups and app code are not hits

    def test_only_the_touched_rule_is_checked(self):
        self.repo.write("web/app/_kit/core/Money.tsx", "export const m = 1\n")
        self.repo.commit("money component")
        _, out = run(["check", "--repo-dir", str(self.repo.dir), "--base", self.repo.base])
        self.assertIn("rule(s) money changed by this diff", out)
        self.assertNotIn("[date]", out)

    def test_an_app_adopting_the_kit_money_rule_counts(self):
        """S310 Partner #519: the kit adoption touched no formatter file, only pages that started using <Money>."""
        self.repo.write("web/app/tours/page.tsx", "const label = <Money amount={a} currency=\"USD\" />;\n")
        self.repo.write("e2e/smoke-portal/other.spec.ts", "const s = formatDay(x);\n")  # e2e lines never trigger
        self.repo.commit("adopt the kit money rule")
        _, out = run(["check", "--repo-dir", str(self.repo.dir), "--base", self.repo.base])
        self.assertIn("rule(s) money changed by this diff", out)
        self.assertIn("studio-price.spec.ts:3: [money]", out)

    def test_no_display_rule_change_checks_nothing(self):
        self.repo.write("web/app/_kit/core/Badge.tsx", "export const b = 2\n")
        self.repo.commit("badge")
        rc, out = run(["check", "--repo-dir", str(self.repo.dir), "--base", self.repo.base, "--strict"])
        self.assertEqual(rc, 0)
        self.assertIn("no shared display rule changed", out)

    def test_github_annotations_strict_all_and_unreadable_base(self):
        rc, out = run(["check", "--repo-dir", str(self.repo.dir), "--all", "--github", "--strict"])
        self.assertEqual(rc, 1)
        self.assertIn("::warning file=e2e/smoke-portal/studio-price.spec.ts,line=3,title=Display format::[money]", out)
        rc, out = run(["check", "--repo-dir", str(self.repo.dir), "--base", "no-such-ref", "--github", "--strict"])
        self.assertEqual(rc, 0)
        self.assertIn("::warning title=Display format::diff no-such-ref...HEAD not read", out)

    def test_e2e_scope(self):
        for path in ("e2e/smoke-portal/a.spec.ts", "tests/e2e/smoke/b.ts", "scripts/smoke-dev.mjs", "e2e/helpers/c.py"):
            self.assertTrue(d.is_e2e_file(path), path)
        for path in ("web/app/page.tsx", "e2e/visual/base.png", "e2e/node_modules/x/index.js", "docs/e2e.md",
                     ".github/scripts/ecs_smoke_rollback.py"):
            self.assertFalse(d.is_e2e_file(path), path)
        self.assertEqual(d.rules_touched(["frontend/ui/core/DateText.tsx"]), ["date"])
        self.assertEqual(d.rules_touched(["frontend/app/_kit/core/format.ts"]), ["money", "date"])
        self.assertEqual(d.rules_touched(["frontend/app/format.ts"]), [])


if __name__ == "__main__":
    unittest.main()
