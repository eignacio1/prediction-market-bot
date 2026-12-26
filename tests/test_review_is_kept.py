"""Operator 12-25 23:26 PT: the whole-project review must not "get lost in 2 days ... or in 2 months when SW17 is working on 305"."""
import copy
import json
from pathlib import Path

from scripts import prepush_check, rolling_backlog as rb
from scripts.wave_preflight_check import shape_findings

ROOT = Path(__file__).resolve().parents[1]
AREAS = {"Foundation", "Strategic routing", "Trees for props, parlays, pot of gold", "Learning across cells", "Quant, calculation", "Sizing, risk", "Execution", "Settling, post-bet",
         "Built and off", "Research, experiments", "Memory, handoff", "Data feeds, Muse", "NBA schedule and rest inputs", "Football weekly build", "Alarms, integrity",
         "Infrastructure, backup", "Capture", "Governance, specs, security", "Codebase hygiene"}


def data():
    return json.loads((ROOT / rb.SRC).read_text(encoding="utf-8"))


def test_no_row_is_lost_and_every_row_has_a_home_that_exists():
    d = data()
    assert AREAS <= {r["area"] for r in d["review"]["rows"]}, "a review row was deleted: rows close, they are never removed"
    assert (ROOT / d["review"]["full"]).is_file()
    assert rb.review_state(d)[2] == []


def test_a_row_closes_only_when_its_home_does():
    d = data()
    is_open = lambda x: any(r["area"] == "Execution" for r, _ in rb.review_state(x)[0])
    assert is_open(d) or next(s for s in d["subjects"] if s["id"] == "S-22")["status"] == "DONE"
    e = copy.deepcopy(d)
    for s in e["subjects"]:
        s["status"] = "DONE" if s["id"] == "S-22" else s["status"]
    assert not is_open(e)
    e["review"]["rows"][0]["home"] = ["S-999"]
    e["review"]["rows"][1]["home"] = []
    assert len(rb.review_state(e)[2]) == 2


def test_the_rule_is_where_every_session_reads_it():
    for f in ("02_ARCHITECTURE_DESIGN/DOCTRINE.md", "CLAUDE.md"):
        t = (ROOT / f).read_text(encoding="utf-8")
        assert all(w in t for w in ("One machine", "**down", "**across", "**back up", "one bot per sport")) or all(w in t for w in ("One machine", "**Down", "**Across", "**Back up", "one bot per sport")), f
    assert "`review`" in (ROOT / ".claude/commands/strategic-handoff.md").read_text(encoding="utf-8")


def test_a_block_and_a_handoff_say_how_far_the_gain_goes():
    b = "### W183.1 - x\n```\nW183.1 - DEPTH\nBACKLOG: S-20\n{}SUBJECT: X\nBET TEST: none\nEND OF BLOCK\n```\n"
    good = "TRAVELS: down NFL receivers, team totals, pairs · across NHL shots start from it · back up misses correct the game\n"
    assert any("TRAVELS" in x for x in shape_findings(b.format("")))
    assert any("TRAVELS" in x for x in shape_findings(b.format("TRAVELS: down one cell\n")))
    assert not any("TRAVELS" in x for x in shape_findings(b.format(good)))
    h, s = "11_MEMORY_HANDOFF/SESSION_HANDOFF_x_W183_1.md", "a/SPEC.md"
    run = lambda t: prepush_check.expert_findings([h, s], {h: "LIBRARY: nothing new\n" + t, s: "## Expert sheet"}.get, lambda f: 0)
    assert run("") and run("travelled: 6 NFL cells at T1-T3; NHL next") == []
