"""Guard (AA-1425, S313 lesson 359): an ad hoc script that writes shared.llm_call_log passes the reply's billing facts
(`**billed_fields(resp)`): the cache split, the pricing basis and the connection, or the spend report prices the call
wrong. AA-CIS-App scans its own code (tests/unit/test_aa1002_s6_billed_fields.py); this is the same AST scan over the
root tools.

Run: python3 -m unittest discover -s tools/llm -p 'test_*.py'
"""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
LOG_FUNCS = {"record_call", "record_call_sync", "record_call_with_pool"}


def called_name(node: ast.AST) -> str:
    func = node.func if isinstance(node, ast.Call) else None
    if isinstance(func, ast.Name):
        return func.id
    return func.attr if isinstance(func, ast.Attribute) else ""


def unbilled(source: str, filename: str = "<text>") -> list[int]:
    """Lines of the record_call* calls that do not spread billed_fields(...)."""
    return [node.lineno for node in ast.walk(ast.parse(source, filename))
            if isinstance(node, ast.Call) and called_name(node) in LOG_FUNCS
            and not any(k.arg is None and called_name(k.value) == "billed_fields" for k in node.keywords)]


class RecordCallBilledTest(unittest.TestCase):
    def test_rule(self):
        self.assertEqual(unbilled("record_call_sync(stage='adhoc_x', model=r.model_used, cost_usd=r.cost_usd)\n"), [1])
        self.assertEqual(unbilled("await_ = gw.record_call_with_pool(pool, stage='x', **extra)\n"), [1])
        self.assertEqual(unbilled("record_call_sync(stage='adhoc_x', model=r.model_used, **billed_fields(r))\n"), [])
        self.assertEqual(unbilled("gw.record_call_with_pool(pool, stage='x', **gw.billed_fields(r))\n"), [])
        self.assertEqual(unbilled("f = staticmethod(record_call_with_pool)\n"), [])  # a reference, not a call

    def test_every_root_tool(self):
        files = [p for p in sorted(TOOLS.rglob("*.py")) if not p.name.startswith("test_") and "node_modules" not in p.parts]
        self.assertGreater(len(files), 50)
        bad = []
        for p in files:
            text = p.read_text(encoding="utf-8", errors="replace")
            if any(name in text for name in LOG_FUNCS):
                bad += [f"{p.relative_to(TOOLS.parent)}:{line}" for line in unbilled(text, str(p))]
        self.assertEqual(bad, [], "pass **billed_fields(resp) (shared.llm_client.call_log) on these calls")


if __name__ == "__main__":
    unittest.main()
