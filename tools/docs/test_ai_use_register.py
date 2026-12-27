"""AA-1168 register guard: every LLM route has a row in the AI Use Register (docs/architecture/ai-use-register.md).

Run: python -m unittest discover -s tools/docs -p 'test_*.py' (the docs-lint "Unit tests of the lint tools" step).

The routes are the stages of the committed route snapshot docs/generated/llm-routes.snapshot.json (every row of
`shared.llm_role_config`, active or not; recaptured with tools/docs/gen_llm_routes.py) plus GATEWAY_STAGES_WITHOUT_ROUTE:
stages an app's gateway runs without a route row of its own, which the snapshot cannot show. A register row names
its stages in backticks in the first cell of a table row of the "## Register" section; a name with `*` covers every
stage it matches (`crm_*`). The first tests use invented names only; the last ones check the committed
files.

AA-1346: the "Public summary" block (between the public-ai-summary markers) is what the public legal pages show. Every
active traveller or agency stage is in one of its rows, and a row names exactly the model makers its routes use.
"""

from __future__ import annotations

import fnmatch
import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REGISTER = REPO_ROOT / "docs" / "architecture" / "ai-use-register.md"
SNAPSHOT = REPO_ROOT / "docs" / "generated" / "llm-routes.snapshot.json"

# Stage -> where its gateway runs it with no `shared.llm_role_config` row (so no snapshot row). Remove an entry once
# CIS seeds the stage's own route row: the snapshot then carries it.
GATEWAY_STAGES_WITHOUT_ROUTE = {
    "tp_plan_chat": "AA-TripPlanner-Web backend/shared/llm_gateway.py (borrows the tp_compose route)",
}

# AA-1346: the stages a traveller or an agency meets, which the public summary must cover (the rest is platform work).
PUBLIC_STAGE = re.compile(r"^(t\d+|tp|crm)_")
# The CRM runs its stages through its own gateway, with no route row: the makers of its register row (`crm_*`).
CRM_MAKERS = {
    "crm_draft_reply": {"Anthropic", "Amazon"},
    "crm_notes_options": {"Amazon"},
    "crm_supplier_confirm": {"Amazon"},
    "crm_scrub": {"Amazon"},
}
# A stage without a route row runs the route of another stage.
BORROWED_ROUTE = {"tp_plan_chat": "tp_compose"}
# Model id prefix in a route -> the maker's public name.
MAKERS = {"sonnet": "Anthropic", "haiku": "Anthropic", "opus": "Anthropic", "gpt": "OpenAI", "nova": "Amazon",
          "llama": "Meta", "cohere": "Cohere"}
# Named in a public row but not a routed model: yes-or-no checks for allowlisted partners (register row "Other Jev").
NOT_ROUTED = {"Jev"}
PUBLIC_BEGIN, PUBLIC_END = "<!-- public-ai-summary:begin -->", "<!-- public-ai-summary:end -->"

_STAGE_NAME = re.compile(r"`([a-z0-9_*]+)`")


def register_section(page: str) -> str:
    """The text of the "## Register" section (up to the next level-2 heading)."""
    match = re.search(r"^## Register\s*$(.*?)(?=^## )", page, flags=re.M | re.S)
    if not match:
        raise ValueError("the register page has no '## Register' section")
    return match.group(1)


def register_stage_names(page: str) -> set[str]:
    """Every backticked stage name in the first cell of a table row of the Register section (header and rule rows
    excluded)."""
    names: set[str] = set()
    for line in register_section(page).splitlines():
        if not line.startswith("|") or set(line) <= set("|-: "):
            continue
        first = line.split("|")[1]
        names.update(_STAGE_NAME.findall(first))
    return names


def snapshot_stages(snapshot: dict) -> set[str]:
    return {r["stage"] for r in snapshot.get("routes", []) if r.get("stage")}


def missing_rows(stages: set[str], names: set[str]) -> list[str]:
    """Stages with no register row: no exact name and no `*` pattern that matches."""
    patterns = [n for n in names if "*" in n]
    return sorted(s for s in stages if s not in names and not any(fnmatch.fnmatchcase(s, p) for p in patterns))


def public_rows(page: str) -> list[dict[str, str]]:
    """The rows of the public summary block, one dict per row, keyed by the column heading."""
    block = page.split(PUBLIC_BEGIN, 1)[1].split(PUBLIC_END, 1)[0]
    lines = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in block.splitlines() if ln.startswith("|")]
    head, rows = lines[0], [c for c in lines[1:] if not set("".join(c)) <= set("-: ")]
    return [dict(zip(head, cells, strict=True)) for cells in rows]


def maker(model_id: str) -> str:
    """The public name of a routed model's maker; an unknown model is an error, so a new maker is never skipped."""
    for prefix, name in MAKERS.items():
        if model_id.startswith(prefix):
            return name
    raise ValueError(f"no maker for model {model_id}: add its prefix to MAKERS")


def route_makers(snapshot: dict) -> dict[str, set[str]]:
    """Active stage -> the makers of its route (first model and fallbacks), borrowed routes included."""
    makers = {r["stage"]: {maker(m) for m in [r["model_id"], *(r.get("fallback_model_ids") or [])]}
              for r in snapshot.get("routes", []) if r.get("is_active")}
    makers.update({stage: makers[source] for stage, source in BORROWED_ROUTE.items() if source in makers})
    return makers


def named_makers(cell: str) -> set[str]:
    """"Anthropic (Claude), through Amazon Bedrock; OpenAI" -> {"Anthropic", "OpenAI"}."""
    return {re.split(r"[ ,(]", part.strip(), maxsplit=1)[0] for part in cell.split(";")} - NOT_ROUTED


def public_problems(rows: list[dict[str, str]], makers: dict[str, set[str]]) -> list[str]:
    """What is wrong with the public rows, given the makers of every active stage."""
    out: list[str] = []
    seen: set[str] = set()
    for row in rows:
        stages = _STAGE_NAME.findall(row["Stages"])
        unknown = [s for s in stages if s not in makers]
        seen.update(stages)
        if unknown or not stages:
            out.append(f"{row['Key']}: no active route for {', '.join(unknown) or 'any stage'}")
            continue
        want = set().union(*(makers[s] for s in stages))
        if named_makers(row["AI providers"]) != want:
            out.append(f"{row['Key']}: names {sorted(named_makers(row['AI providers']))}, its routes use {sorted(want)}")
    missing = sorted(s for s in makers if PUBLIC_STAGE.match(s) and s not in seen)
    return out + [f"{s}: no row in the public summary" for s in missing]


_PAGE = """# Register page

## Register

| Stage | App | Purpose |
|---|---|---|
| `zz_write` | CIS | Writes |
| `zz_judge`, `zz_audit` | CIS | Judges `zz_not_a_row_name` in a later cell |
| `crm_*` (gateway v2) | CRM | Drafts |
| None | Booking | No AI |

## Machine-readable marking

| Surface | What |
|---|---|
| `zz_marking_only` | not a register row |
"""


class ParseTest(unittest.TestCase):
    def test_first_cell_names_only_in_the_register_section(self) -> None:
        self.assertEqual(register_stage_names(_PAGE), {"zz_write", "zz_judge", "zz_audit", "crm_*"})

    def test_missing_rows_honour_patterns(self) -> None:
        names = register_stage_names(_PAGE)
        self.assertEqual(missing_rows({"zz_write", "crm_draft_reply", "zz_new_stage"}, names), ["zz_new_stage"])
        self.assertEqual(missing_rows({"zz_marking_only", "zz_not_a_row_name"}, names),
                         ["zz_marking_only", "zz_not_a_row_name"])

    def test_page_without_register_section_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            register_section("# Page\n\n## Other\n\ntext\n")

    def test_snapshot_stages(self) -> None:
        snap = {"routes": [{"stage": "zz_write", "is_active": True}, {"stage": "zz_off", "is_active": False}]}
        self.assertEqual(snapshot_stages(snap), {"zz_write", "zz_off"})


_PUBLIC = f"""{PUBLIC_BEGIN}
| Key | Surface | Stages | AI providers |
|---|---|---|---|
| zz-chat | zz | `tp_zz_chat`, `zz_judge` | Anthropic (Claude), through Zz Cloud; OpenAI; Jev (Zz), for some |
{PUBLIC_END}
"""


class PublicSummaryTest(unittest.TestCase):
    def test_a_row_names_exactly_the_makers_of_its_routes(self) -> None:
        rows = public_rows(_PUBLIC)
        self.assertEqual(public_problems(rows, {"tp_zz_chat": {"Anthropic"}, "zz_judge": {"OpenAI"}}), [])
        self.assertIn("its routes use", public_problems(rows, {"tp_zz_chat": {"Anthropic"}, "zz_judge": {"Meta"}})[0])

    def test_an_active_public_stage_without_a_row_and_a_row_without_a_route_are_reported(self) -> None:
        makers = {"tp_zz_chat": {"Anthropic"}, "zz_judge": {"OpenAI"}, "t9_zz_new": {"OpenAI"},
                  "a3_zz_platform": {"Meta"}}
        self.assertEqual(public_problems(public_rows(_PUBLIC), makers), ["t9_zz_new: no row in the public summary"])
        self.assertEqual(public_problems(public_rows(_PUBLIC), {"zz_judge": {"OpenAI"}}),
                         ["zz-chat: no active route for tp_zz_chat"])

    def test_route_makers_skip_inactive_routes_and_refuse_an_unknown_model(self) -> None:
        route = {"stage": "zz_write", "is_active": True, "model_id": "sonnet-9", "fallback_model_ids": ["nova-zz"]}
        off = {"stage": "zz_off", "is_active": False, "model_id": "zz-unknown", "fallback_model_ids": []}
        self.assertEqual(route_makers({"routes": [route, off]}), {"zz_write": {"Anthropic", "Amazon"}})
        with self.assertRaises(ValueError):
            route_makers({"routes": [{**off, "is_active": True}]})


class CommittedRegisterTest(unittest.TestCase):
    def test_the_public_summary_follows_the_routes(self) -> None:
        makers = route_makers(json.loads(SNAPSHOT.read_text(encoding="utf-8"))) | CRM_MAKERS
        self.assertEqual(public_problems(public_rows(REGISTER.read_text(encoding="utf-8")), makers), [])

    def test_every_route_and_gateway_stage_has_a_register_row(self) -> None:
        names = register_stage_names(REGISTER.read_text(encoding="utf-8"))
        stages = snapshot_stages(json.loads(SNAPSHOT.read_text(encoding="utf-8"))) | set(GATEWAY_STAGES_WITHOUT_ROUTE)
        self.assertGreater(len(stages), 30, "the route snapshot looks empty")
        missing = missing_rows(stages, names)
        self.assertEqual(missing, [], "LLM stages with no row in docs/architecture/ai-use-register.md (Register "
                                      "section): add a row per stage (AA-1168, EU AI Act Art. 50)")

    def test_gateway_stages_without_route_are_not_in_the_snapshot(self) -> None:
        """Once CIS seeds a stage's own route row, the snapshot carries it: drop the hand entry."""
        stages = snapshot_stages(json.loads(SNAPSHOT.read_text(encoding="utf-8")))
        self.assertEqual(sorted(set(GATEWAY_STAGES_WITHOUT_ROUTE) & stages), [])


if __name__ == "__main__":
    unittest.main()
