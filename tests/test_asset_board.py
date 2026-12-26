"""The board of built assets (operator 2026-12-25 16:35 PT): nobody can build a price and leave it off."""
import copy

from scripts import asset_board as ab


def test_the_board_is_complete_and_current():
    d = ab.load()
    assert ab.findings(d) == []
    assert (ab.ROOT / ab.OUT).read_text(encoding="utf-8") == ab.render(d), "python3 scripts/asset_board.py --write"


def test_a_built_module_left_off_the_board_fails():
    d = copy.deepcopy(ab.load())
    d["built"] = [b for b in d["built"] if b["id"] != "nba_player_price"]
    assert any("NOT ON THE BOARD: nba_engine/props_v2.py" in f for f in ab.findings(d))


def test_a_comment_is_not_a_reader_and_an_import_is():
    import re
    r = ab._reads("nfl_engine/passer")
    assert not re.search(r, "# no-op unless apply_weekly stamped a passer")
    assert re.search(r, "from prediction_market_bot.nfl_engine import passer as PQ")
    assert re.search(r, '("x", "prediction_market_bot.nfl_engine.passer")')


def test_on_comes_from_the_code_and_on_is_not_seen():
    on = ab.switched_on()
    assert "PM_NHL_TEAM_FORM" in on and "PM_NBA_PROPS_V2" not in on
    b = {"switch": ["PM_NHL_TEAM_FORM"]}
    assert ab.state(b, on) == "ON, not yet seen in rows"
    assert ab.state({**b, "seen": "12-25"}, on) == "ON, seen: 12-25"
    assert ab.state({"switch": ["PM_NBA_PROPS_V2"]}, on) == "OFF"


def test_a_skill_one_sport_lacks_shows_as_missing():
    rows = dict(ab.matrix(ab.load(), ab.switched_on()))
    assert rows["What a team is playing for"][ab.SPORTS.index("NBA")] == "on"
    assert "MISSING" in rows["What a team is playing for"][ab.SPORTS.index("NHL")]


def test_from_wave_183_a_block_names_the_assets_it_uses():
    from scripts.wave_preflight_check import shape_findings
    b = "### W183.1 - x\n```\nW183.1 - DEPTH\nSUBJECT: X\nBET TEST: none\n{}END OF BLOCK\n```\n"
    assert any("ASSETS" in f for f in shape_findings(b.format("")))
    assert any("not on the board" in f for f in shape_findings(b.format("ASSETS: made_up_thing, nba_game_price\n")))
    assert not any("ASSETS" in f or "on the board" in f for f in shape_findings(b.format("ASSETS: nba_game_price\n")))


def test_the_start_page_prints_the_files_owned_not_the_subject():
    from scripts.session_start import block_of
    q = ("## ▶ NOW — WAVE 9\n\n| Block | Subject |\n|---|---|\n| 9.1 | the total |\n\n| Block | Owns |\n|---|---|\n| 9.1 | `src/a/b.py` |\n\n"
         "### W9.1 — X\n\n```\nW9.1 - DEPTH\nPURPOSE: x\nEND OF BLOCK\n```\n")
    assert "`src/a/b.py`" in block_of(q, "W9.1")["owns"]
