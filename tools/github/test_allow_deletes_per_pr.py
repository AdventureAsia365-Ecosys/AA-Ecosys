"""S309 T9: the deletion guard of the merge gate is allowed per PR ('<Repo>#<pr>@allow-deletes[=<list>]').

Offline: gh is scripted (FakeRunner). Run: python -m unittest discover -s tools/github -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import ship_common
import ship_merge
import ship_wave
from ship_common import Result, ShipError
from ship_fakes import FakeRunner, healthy_host, pr


def js(obj) -> Result:
    return Result(0, json.dumps(obj))


def wave_runner(deleted: dict[int, list[str]], repo: str = "AA-Ecosys") -> FakeRunner:
    """Each PR is OPEN and green until its merge call ran, then MERGED; `deleted` {n: [files]} is what it removes."""
    merged: set[int] = set()
    r = FakeRunner()
    r.on(("export-credentials",), Result(1, "", "no session"))

    def paginate(argv):
        n = int(next(a for a in argv if "/pulls/" in a).split("/pulls/")[1].split("/")[0])
        if any("removed" in a for a in argv):
            return js(deleted.get(n, []))
        return js(["docs/notes.md"])

    r.on(("--paginate",), paginate)
    base = ship_common.default_branch(repo)
    for n in deleted:
        def view(argv, n=n):
            if n in merged:
                return js(pr(n, state="MERGED", merge_oid=f"{n % 10}" * 40, base=base))
            return js(pr(n, base=base))

        def merge(argv, n=n):
            merged.add(n)
            return Result(0, "")
        r.on(("gh", "pr", "view", str(n)), view)
        r.on(("gh", "pr", "merge", str(n)), merge)
        r.on((ship_common.MERGEQ, str(n)), merge)
    return r


class SplitTest(unittest.TestCase):
    def test_forms(self):
        self.assertEqual(ship_merge.split_allow_deletes("cis#1867@allow-deletes"), ("cis#1867", True))
        self.assertEqual(ship_merge.split_allow_deletes("root#9@allow-deletes=a.md, docs/x/**"),
                         ("root#9", ("a.md", "docs/x/**")))
        self.assertEqual(ship_merge.split_allow_deletes("cis#1867"), ("cis#1867", False))
        with self.assertRaises(ShipError) as cm:
            ship_merge.split_allow_deletes("cis#1867@allow-deletes=")
        self.assertEqual(cm.exception.code, 2)

    def test_unlisted_deletes_globs(self):
        gone = ["skill/kiro-delegate/SKILL.md", "skill/kiro-delegate/refs/a.md", "tools/x.py", "README.md"]
        self.assertEqual(ship_merge.unlisted_deletes(gone, True), [])
        self.assertEqual(ship_merge.unlisted_deletes(gone, ()), gone)
        self.assertEqual(ship_merge.unlisted_deletes(gone, ("skill/kiro-delegate/**", "README.md")), ["tools/x.py"])
        # one * stays inside a folder; ** crosses folders
        self.assertEqual(ship_merge.unlisted_deletes(gone, ("skill/kiro-delegate/*",)),
                         ["skill/kiro-delegate/refs/a.md", "tools/x.py", "README.md"])
        # a literal path is exact (no prefix match, dots are not wildcards)
        self.assertEqual(ship_merge.unlisted_deletes(["READMEXmd", "README.md.bak"], ("README.md",)),
                         ["READMEXmd", "README.md.bak"])

    def test_global_flag_wins(self):
        self.assertIs(ship_merge.combine_allow(True, ("a",)), True)
        self.assertEqual(ship_merge.combine_allow(False, ("a",)), ("a",))
        self.assertIs(ship_merge.combine_allow(False, False), False)


class MergeToolTest(unittest.TestCase):
    def setUp(self):
        self.out = io.StringIO()
        self._r = contextlib.redirect_stdout(self.out)
        self._r.__enter__()

    def tearDown(self):
        self._r.__exit__(None, None, None)

    def test_parse_targets_with_flags(self):
        targets, per = ship_merge.parse_targets_with_flags(
            ["cis#1867@allow-deletes", "root#9@allow-deletes=a.md", "booking#3", "AA-Partner 4"])
        self.assertEqual(targets, [("AA-CIS-App", 1867), ("AA-Ecosys", 9), ("AA-Booking", 3), ("AA-Partner", 4)])
        self.assertEqual(per, {("AA-CIS-App", 1867): {"allow_deletes": True},
                               ("AA-Ecosys", 9): {"allow_deletes": ("a.md",)}})
        _, per = ship_merge.parse_targets_with_flags(["root#9@allow-deletes=a.md"], allow_all=True)
        self.assertEqual(per, {("AA-Ecosys", 9): {"allow_deletes": True}})
        with self.assertRaises(ShipError):  # the suffix on the number of a loose pair
            ship_merge.parse_targets_with_flags(["AA-Booking", "3@allow-deletes"])

    def test_only_the_flagged_pr_may_delete(self):
        r = wave_runner({11: ["old.md"], 12: ["old.md"]})
        code = ship_merge.main(["root#11@allow-deletes", "root#12"], runner=r)
        out = self.out.getvalue()
        self.assertEqual(code, 4, out)
        self.assertIn("AA-Ecosys#11: ok - MERGED", out)
        self.assertIn("AA-Ecosys#12 REFUSED: the PR deletes 1 file(s): old.md", out)
        self.assertIn("'AA-Ecosys#12@allow-deletes=<paths>'", out)
        self.assertEqual(len(r.called("gh", "pr", "merge")), 1)

    def test_a_list_must_name_every_deleted_file(self):
        r = wave_runner({11: ["skill/old/SKILL.md", "tools/keep.py"]})
        code = ship_merge.main(["root#11@allow-deletes=skill/old/**"], runner=r)
        out = self.out.getvalue()
        self.assertEqual(code, 4, out)
        self.assertIn("its @allow-deletes list does not name: tools/keep.py", out)
        self.assertFalse(r.called("gh", "pr", "merge"))
        r = wave_runner({11: ["skill/old/SKILL.md", "tools/keep.py"]})
        self.assertEqual(ship_merge.main(["root#11@allow-deletes=skill/old/**,tools/keep.py"], runner=r), 0)
        self.assertIn("deletes 2 file(s), each named by its @allow-deletes list", self.out.getvalue())

    def test_global_flag_still_allows_every_pr(self):
        r = wave_runner({11: ["a.md"], 12: ["b.md"]})
        self.assertEqual(ship_merge.main(["root#11", "root#12", "--allow-deletes"], runner=r), 0, self.out.getvalue())
        self.assertFalse([c for c in r.calls if any("removed" in a for a in c)])


class WaveToolTest(unittest.TestCase):
    def setUp(self):
        self.out = io.StringIO()
        self._r = contextlib.redirect_stdout(self.out)
        self._r.__enter__()
        self._tmp = tempfile.TemporaryDirectory(prefix="allow-deletes-")
        self._p = [mock.patch.object(ship_wave, "local_checkout", lambda repo: Path(self._tmp.name) / "no-clone"),
                   mock.patch.object(ship_wave, "LOCK_DIR", Path(self._tmp.name) / "locks"),
                   mock.patch.object(ship_wave, "host_state", lambda runner: healthy_host())]
        for p in self._p:
            p.start()

    def tearDown(self):
        for p in self._p:
            p.stop()
        self._tmp.cleanup()
        self._r.__exit__(None, None, None)

    def test_parse_mixes_with_chains(self):
        items = ship_wave.parse_items(["cis#1867@allow-deletes", "cis#1351@after=cis/384@allow-deletes=a.md,b/**",
                                       "cis#1349>apply:cis/384", "cis#1350"])
        self.assertEqual([i.allow_deletes for i in items], [True, ("a.md", "b/**"), False, False])
        self.assertEqual(items[1].after, [("cis", "384")])
        lines = ship_wave.plan_lines(items)
        self.assertIn("deletions allowed in AA-CIS-App#1867: any", lines)
        self.assertIn("deletions allowed in AA-CIS-App#1351: only a.md, b/**", lines)
        for bad in ("cis#1@allow-deletes=", "cis#1@allow-deletesX", "cis#1@allow-deletes@allow-deletes",
                    "cis#1@after="):
            with self.assertRaises(ShipError, msg=bad):
                ship_wave.parse_items([bad])

    def test_only_the_flagged_pr_of_the_wave_may_delete(self):
        r = wave_runner({11: ["old.md"], 12: ["old.md"], 13: []})
        code = ship_wave.main(["root#11@allow-deletes=old.md", "root#12", "root#13"], runner=r,
                              apply_fn=lambda o, n: 0, fetch=lambda url: {})
        out = self.out.getvalue()
        self.assertEqual(code, 4, out)
        self.assertIn("AA-Ecosys#11: ok - MERGED", out)
        self.assertIn("AA-Ecosys#13: ok - MERGED", out)
        self.assertIn("AA-Ecosys#12: exit 4 - AA-Ecosys#12 REFUSED: the PR deletes 1 file(s)", out)

    def test_global_flag_still_allows_every_pr_of_the_wave(self):
        r = wave_runner({11: ["old.md"], 12: ["old.md"]})
        code = ship_wave.main(["root#11@allow-deletes=other.md", "root#12", "--allow-deletes"], runner=r,
                              apply_fn=lambda o, n: 0, fetch=lambda url: {})
        self.assertEqual(code, 0, self.out.getvalue())


if __name__ == "__main__":
    unittest.main()
