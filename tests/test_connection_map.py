"""The connection map (operator 2026-12-25 17:35 PT): an improvement must reach every cell, and nothing already joined may be cut loose.
W190.6: the whole-game test too, which must tell a cut wire from a live one."""
import json

import pytest

from scripts import connection_map as cm


def test_the_map_is_current_and_no_number_fell():
    m = cm.measure()
    old = json.loads((cm.ROOT / cm.DATA).read_text(encoding="utf-8"))
    for k, (now, _of) in m["numbers"].items():
        assert now >= old["numbers"][k][0], f"{cm.SAY[k]} fell: something was disconnected"
    assert cm.fallen(old["board"], m["board"]) == [], "a board number fell: something was disconnected"
    assert cm.unboarded(old) == json.loads(json.dumps(cm.unboarded(m))), "python3 scripts/connection_map.py --write"
    assert cm.same_page((cm.ROOT / cm.OUT).read_text(encoding="utf-8"), cm.render(m)), "python3 scripts/connection_map.py --write"


def test_quant_count_sees_both_import_forms():
    used, idle = cm.quant()
    assert {"sgp", "money", "earned_leaf"} <= set(used)      # `quant.earned_leaf` inside a dotted path was missed by the first version
    assert "tails" in idle and not set(used) & set(idle)


def test_text_in_the_registry_cannot_raise_the_map(monkeypatch):
    from dataclasses import replace

    from prediction_market_bot.c5_execution import market_type_registry as R

    before = cm.measure()["numbers"]["cells"]
    said = {k: replace(v, notes=f"{v.notes or ''}; tree decides on the shared game") for k, v in R.MARKET_TYPE_REGISTRY.items()}
    monkeypatch.setattr(R, "MARKET_TYPE_REGISTRY", said)
    assert cm.measure()["numbers"]["cells"] == before


def test_running_comes_from_a_box_read_and_stays_out_of_the_check(monkeypatch, tmp_path):
    monkeypatch.setattr(cm, "READS", str(tmp_path))
    monkeypatch.setattr(cm, "moved", lambda: {"nba_moneyline|T3", "nfl_moneyline|T3"})
    assert cm.running() == {"cells": None, "read": None}
    (tmp_path / "20270101T000000Z_game_path_read.md").write_text(
        "RUNNING|nba_moneyline|T3|5|4|x\nRUNNING|nfl_moneyline|T3|5|0|x\nRUNNING|nhl_moneyline|T3|9|9|x\nRUNNING_TOTAL|cells=3|rows=19\n")
    (tmp_path / "20270102T000000Z_game_path_read.md").write_text("Traceback: the read failed\n")
    assert cm.running() == {"cells": 1, "read": "2027-01-01"}          # priced and built; the failed read is skipped
    assert cm.same_page("a\n" + cm.running_line(cm.running()), "a\n" + cm.running_line({"cells": None, "read": None}))


# ------------------------------------------------------------------ one whole game a sport through the board (W190.6)
@pytest.fixture(scope="module")
def whole():
    import push_test as P

    return P, P.report()


def test_every_plant_is_told_apart_in_all_three_sports(whole):
    P, got = whole
    assert {n.split()[0] for n in got["plants"]} == set(P.SPORTS)
    for name, x in got["plants"].items():
        live, dead, cut = x["live"], x["dead"], x["cut"]
        assert live["turned"] > 0, f"{name}: the live plant turned nothing"
        assert dead["turned"] == 0, f"{name}: a wire cut at {cut} still turned a side"
        if cut == "routes":                                    # the record still writes the fill; only the choice stays
            assert dead["repriced"] == live["turned"]
            continue
        assert dead["repriced"] == 0 and dead["still"] == dead["strings"] == sum(dead["still_by"].values())
        other = [k for k in dead["still_by"] if not k.startswith((f"{cut}:", "arms:"))]
        assert not other, f"{name}: still strings name the wrong stage: {other}"
        assert any(k.startswith(f"{cut}:") for k in dead["still_by"])


def test_every_string_is_turned_re_priced_or_still_with_a_stage(whole):
    P, got = whole
    for sport, by in got["made_up"].items():
        assert set(by) == set(P.PUSHES)
        for push, r in by.items():
            assert r["turned"] + r["repriced"] + r["still"] == r["strings"], (sport, push)
            assert sum(r["still_by"].values()) == r["still"]
            assert all(k.split(":")[0] in ("arms", "clock", "facts", "record", "routes") for k in r["still_by"])


def test_a_fact_that_crosses_the_price_turns_a_side_in_every_sport(whole):
    _P, got = whole
    assert all(got["made_up"][s]["price"]["turned"] > 0 for s in got["made_up"])


def test_taking_our_price_away_removes_no_option(whole):
    """Earl, 12-30 22:09 PT: "stop eliminating options"."""
    P, got = whole
    for sport in P.SPORTS:
        for name, r in got["noprice"][sport].items():
            assert r["lost"] == 0 and r["one_way"] == 0 and not r["lost_by"] and r["longshot"] > 0, (sport, name, r)


def test_a_stage_that_removes_options_without_our_price_is_caught_and_named(whole):
    P, got = whole
    for sport in P.SPORTS:
        live, arms, routes = (got["noprice_plants"][f"{sport} {n}"] for n in ("live", "dead-arms", "dead-routes"))
        assert live["lost"] == 0 and not live["lost_by"]
        assert arms["lost"] > 0 and set(arms["lost_by"]) == {"arms"}
        assert any(k.startswith("routes:") for k in routes["lost_by"]), routes
