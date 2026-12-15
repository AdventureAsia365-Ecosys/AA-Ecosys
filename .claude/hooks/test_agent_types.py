"""The lane agent types of .claude/agents (AA-1420): shape, model per type, read-only types cannot edit.

Run: python3 .claude/hooks/test_agent_types.py   (root CI: Docs lint, "Claude hook tests")
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENTS = ROOT / ".claude" / "agents"
MODELS = {"haiku", "sonnet", "opus", "inherit"}
STRONGEST = {"aa-designer", "aa-reviewer"}  # design and review stay on the strongest model
LIGHT = {"aa-search", "aa-test-runner", "aa-lint", "aa-review-prep"}  # mechanical lanes
READ_ONLY = {"aa-search", "aa-test-runner", "aa-review-prep", "aa-reviewer"}
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
# a subagent never pushes, merges or deploys (subagent-guardrails.sh refuses it); no prompt may ask for it
RELEASE_STEP = re.compile(r"\b(git +push|gh +pr +merge|terraform +apply|gh +workflow +run)\b", re.IGNORECASE)


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.+)", text, re.DOTALL)
    assert m, f"{path.name}: no front-matter block"
    fields = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    fields["_body"] = m.group(2)
    return fields


class AgentTypesTest(unittest.TestCase):
    def test_every_type_has_a_name_description_and_known_model(self):
        files = sorted(AGENTS.glob("*.md"))
        self.assertEqual({p.stem for p in files}, STRONGEST | LIGHT)
        for p in files:
            f = frontmatter(p)
            self.assertEqual(f.get("name"), p.stem, p.name)
            self.assertGreater(len(f.get("description", "")), 60, p.name)
            self.assertIn(f.get("model"), MODELS, p.name)
            self.assertGreater(len(f["_body"].strip()), 200, f"{p.name}: the system prompt is missing")

    def test_models_per_lane_kind(self):
        for name in STRONGEST:
            self.assertEqual(frontmatter(AGENTS / f"{name}.md")["model"], "opus", name)
        for name in LIGHT:
            self.assertIn(frontmatter(AGENTS / f"{name}.md")["model"], {"haiku", "sonnet"}, name)

    def test_read_only_types_get_no_edit_tool(self):
        for name in READ_ONLY:
            tools = {t.strip() for t in frontmatter(AGENTS / f"{name}.md").get("tools", "").split(",") if t.strip()}
            self.assertTrue(tools, f"{name}: a read-only type lists its tools")
            self.assertFalse(tools & WRITE_TOOLS, f"{name}: {tools & WRITE_TOOLS}")

    def test_no_type_is_asked_to_release(self):
        for p in AGENTS.glob("*.md"):
            self.assertIsNone(RELEASE_STEP.search(frontmatter(p)["_body"]), p.name)


if __name__ == "__main__":
    unittest.main()
