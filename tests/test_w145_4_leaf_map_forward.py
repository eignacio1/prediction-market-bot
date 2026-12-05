"""W145.4: LEAF-MAP-FWD forward scorer, built as pre-registered."""
import json
import shutil

import pytest

from prediction_market_bot.quant import leaf_map_forward as lmf
from prediction_market_bot.quant import retro_route as rr

MAP = "src/prediction_market_bot/decision_trees/leaf_map.json"
DOC = json.load(open(MAP))
BIN_MID = {0: 0.25, 1: 0.42, 2: 0.58, 3: 0.72, 4: 0.88}


def _leaf(arm, sport=None):
    for k, v in sorted(DOC["leaves"].items()):
        s, mt, band, b, mv = k.split("|")
        if v["arm"] == arm and not v["thin"] and mv == "na" and (sport is None or s == sport) and not mt.endswith("MONEYLINE"):
            return s, mt, band, int(b)
    raise AssertionError("no leaf")


def _row(s, mt, band, b, i, start="2026-11-20T00:00:00Z", y=1.0, p=None):
    mid = BIN_MID[b]
    return {"sport": s, "market_type": mt, "band": band, "market_ticker": "KX%s-G%d-T%d" % (s, i, i), "run_id": "r1",
            "event_ticker": "KX%s-G%d" % (s, i), "mid": mid, "yes_bid": mid - 0.01, "yes_ask": mid + 0.01, "y": y,
            "ts_utc": "2026-11-19T20:00:00Z", "start_time_utc": start, "p_yes": p}


def test_map_sha_verified_and_mismatch_stops(tmp_path):
    assert lmf.verify_map(MAP) == lmf.MAP_SHA256
    bad = tmp_path / "m.json"
    shutil.copy(MAP, bad)
    bad.write_text(bad.read_text() + " ")
    with pytest.raises(lmf.MapMismatch):
        lmf.verify_map(str(bad))


def test_116_tests_and_pooled():
    t = lmf.tabulate([], DOC)
    kinds = [v["kind"] for v in t.values()]
    assert kinds.count("leaf") == 113 and kinds.count("family") == 3 and kinds.count("pooled") == 4
    assert all(v["games"] == 0 and not v["reached"] for v in t.values())
    assert {v["judged_n"] for v in t.values() if v["kind"] == "leaf"} == {15}


def test_forward_boundary_and_skips():
    s, mt, band, b = _leaf("RIDE")
    rows = [_row(s, mt, band, b, 1, start="2026-11-12T00:25:00Z"), _row(s, mt, band, b, 2, start="2026-11-12T00:24:59Z"),
            {**_row(s, mt, band, b, 3), "yes_bid": None}]
    sk = {}
    out = lmf.forward_rows(rows, sk)
    assert [r["event_ticker"] for r in out] == ["KX%s-G1" % s]
    assert sk["before_freeze"] == 1 and sk["missing_field"] == 1


def test_below_n_no_look_at_n_scored_once():
    s, mt, band, b = _leaf("RIDE")
    lid = "|".join([s, mt, band, str(b), "na"])
    rows = lmf.forward_rows([_row(s, mt, band, b, i, y=1.0 if i % 3 else 0.0) for i in range(14)])
    res = lmf.look(rows, DOC)
    assert "L|" + lid not in res["new_looks"] and res["tests"]["L|" + lid]["games"] == 14
    rows = lmf.forward_rows([_row(s, mt, band, b, i, y=1.0 if i % 3 else 0.0) for i in range(15)])
    res = lmf.look(rows, DOC, now="2026-12-05T00:00Z")
    v = res["new_looks"]["L|" + lid]
    assert v["scored"] and v["games_with_position"] == 15 and v["lo90"] <= v["mean"] <= v["hi90"]
    exp = [rr.arm_nets(r)["RIDE"] for r in rows]
    assert v["mean"] == pytest.approx(sum(exp) / len(exp))
    # recorded look is carried, never re-scored, even with more games
    more = lmf.forward_rows([_row(s, mt, band, b, i, y=0.0) for i in range(30)])
    again = lmf.look(more, DOC, {"L|" + lid: v})
    assert "L|" + lid not in again["new_looks"]


def test_all_wins_ride_clears_zero_and_bh_reading():
    s, mt, band, b = _leaf("RIDE")
    rows = lmf.forward_rows([_row(s, mt, band, b, i, y=1.0) for i in range(20)])
    v = lmf.look(rows, DOC)["new_looks"]["L|" + "|".join([s, mt, band, str(b), "na"])]
    assert v["lo90"] > 0 and v["bh"] and "stake proposal" in v["reading"]


def test_losing_arm_reads_closed_parked_never_no_edge():
    s, mt, band, b = _leaf("RIDE")
    rows = lmf.forward_rows([_row(s, mt, band, b, i, y=0.0) for i in range(20)])
    v = lmf.look(rows, DOC)["new_looks"]["L|" + "|".join([s, mt, band, str(b), "na"])]
    assert v["lo90"] < 0 and "parked for R&D" in v["reading"] and "no edge" not in v["reading"].lower()


def test_arm_takes_no_position_is_not_scored():
    s, mt, band, b = _leaf("MODEL_FADE")
    rows = lmf.forward_rows([_row(s, mt, band, b, i, p=None) for i in range(15)])
    v = lmf.look(rows, DOC)["new_looks"]["L|" + "|".join([s, mt, band, str(b), "na"])]
    assert v["scored"] is False and "no position" in v["reading"]


def test_bootstrap_uses_pre_registered_seed():
    assert (lmf.BOOT_N, lmf.BOOT_SEED, lmf.ALPHA, lmf.BH_Q) == (2000, 111, 0.10, 0.10)
    s, mt, band, b = _leaf("RIDE")
    rows = lmf.forward_rows([_row(s, mt, band, b, i, y=1.0 if i % 2 else 0.0) for i in range(16)])
    tid = "L|" + "|".join([s, mt, band, str(b), "na"])
    by = lmf._by_game(lmf.test_rows(tid, rows, DOC))
    assert lmf.score_test(tid, rows, DOC)["lo90"] == rr.boot_ci(by, n=2000, seed=111, alpha=0.10)[1]
