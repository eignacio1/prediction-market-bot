"""The connection map (operator 2026-12-25 17:35 PT): an improvement must reach every cell, and nothing already joined may be cut loose."""
import json

from scripts import connection_map as cm


def test_the_map_is_current_and_no_number_fell():
    m = cm.measure()
    old = json.loads((cm.ROOT / cm.DATA).read_text(encoding="utf-8"))
    for k, (now, _of) in m["numbers"].items():
        assert now >= old["numbers"][k][0], f"{cm.SAY[k]} fell: something was disconnected"
    assert old == json.loads(json.dumps(m)), "python3 scripts/connection_map.py --write"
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
