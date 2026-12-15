"""Run: python3 -m unittest discover -s tools/uat/tests -p 'test_mem_guard.py' (stdlib; no model, no audio library).

AA-1425, S313 lesson 267: no speech model loads with less than 6 GiB available, and every loader asks."""
from __future__ import annotations

import contextlib
import io
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

UAT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(UAT / "lib"))
import mem_guard  # noqa: E402


class MemGuardTest(unittest.TestCase):
    def meminfo(self, gib: float) -> Path:
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(d))
        p = Path(d) / "meminfo"
        p.write_text(f"MemTotal:       10179000 kB\nMemFree:  100 kB\nMemAvailable: {int(gib * 1024 * 1024)} kB\n")
        return p

    def test_4_gib_is_refused_and_7_gib_passes(self):
        with mock.patch.dict(os.environ, {"UAT_TTS_MIN_GIB": ""}):
            err = io.StringIO()
            with self.assertRaises(SystemExit) as cm, contextlib.redirect_stderr(err):
                mem_guard.require_memory("VieNeu", self.meminfo(4))
            self.assertEqual(cm.exception.code, 4)
            self.assertIn("4.0 GiB RAM available, VieNeu needs 6 GiB", err.getvalue())
            mem_guard.require_memory("VieNeu", self.meminfo(7))
            mem_guard.require_memory("VieNeu", Path("/nonexistent/meminfo"))  # not Linux: unknown, never blocks
        with mock.patch.dict(os.environ, {"UAT_TTS_MIN_GIB": "3"}):
            mem_guard.require_memory("Kokoro", self.meminfo(4))

    def test_every_model_loader_checks_first(self):
        loaders = 0
        for p in sorted(UAT.rglob("*.py")):
            if {"venv", "venv-vi", "node_modules", "tests"} & set(p.relative_to(UAT).parts):
                continue
            text = p.read_text(encoding="utf-8")
            for m in re.finditer(r"^ *from (?:kokoro_onnx|vieneu|faster_whisper) import .*\n((?:.*\n){3})", text, re.M):
                loaders += 1
                self.assertIn("require_memory(", m.group(1), f"{p.relative_to(UAT)} loads a model without require_memory")
        self.assertGreaterEqual(loaders, 6)


if __name__ == "__main__":
    unittest.main()
