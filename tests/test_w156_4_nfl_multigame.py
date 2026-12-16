import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import nfl_multigame_combo_shadow as M
import nfl_combo_shadow as SG
from prediction_market_bot.nfl_engine.board_v2 import Board

G1, G2 = "26DEC14ATLMIN", "26DEC14BUFNE"
NOW = datetime(2026, 12, 14, 12, tzinfo=timezone.utc)
B1 = Board(np.array([3, -3, 10, -7]), np.array([40, 40, 50, 44]), np.array([.3, .3, .2, .2]), 100.0)
B2 = Board(np.array([3, -3]), np.array([40, 50]), np.array([.5, .5]), 100.0)
BOARDS = {G1: B1, G2: B2}
AH = {G1: ("ATL", "MIN"), G2: ("BUF", "NE")}


def combo(legs, ask="0", bid="0", vol="0", tk="KXMVECROSSCATEGORY-M1"):
    return {"ticker": tk, "yes_ask_dollars": ask, "yes_bid_dollars": bid, "yes_ask_size_fp": "10" if ask != "0" else "0",
            "yes_bid_size_fp": "10" if bid != "0" else "0", "volume_fp": vol, "last_price_dollars": "0", "mve_collection_ticker": "KXMVECROSSCATEGORY-R",
            "mve_selected_legs": [{"event_ticker": f"{t.split('-')[0]}-{t.split('-')[1]}", "market_ticker": t, "side": s} for t, s in legs]}


def rows(cs, tip_min=30.0, **kw):
    return M.build_rows(cs, BOARDS.get, AH.get, lambda s: NOW + timedelta(minutes=tip_min), NOW, "r", **kw)


def row(cs, **kw):
    return rows(cs, **kw)[0][0]


def test_off_by_default(monkeypatch, capsys):
    monkeypatch.delenv("PM_NFL_MULTIGAME_COMBO", raising=False)
    assert M.main([]) == 0 and "NFL_MULTIGAME_COMBO_OFF" in capsys.readouterr().out


def test_membership():
    t1, t2 = f"KXNFLTOTAL-{G1}-50", f"KXNFLTOTAL-{G2}-50"
    assert M.multigame_games(combo([(t1, "yes"), (t2, "yes")])) == tuple(sorted((G1, G2)))
    assert M.multigame_games(combo([(t1, "yes"), (f"KXNFLSPREAD-{G1}-MIN3", "yes")])) is None        # one game = the same-game ledger's
    other = combo([(t1, "yes"), (t2, "yes")])
    other["mve_selected_legs"][1]["event_ticker"] = "KXNBAPTS-26DEC14PHIHOU"
    assert M.multigame_games(other) is None                                                         # any non-NFL leg: not a member
    assert M.multigame_games({"mve_selected_legs": [{"event_ticker": None}]}) is None               # never raises


def test_price_is_product_over_games():
    t1, t2 = f"KXNFLTOTAL-{G1}-50", f"KXNFLTOTAL-{G2}-50"   # p(total>=50): G1 0.2, G2 0.5
    r = row([combo([(t1, "yes"), (t2, "yes")], ask="0.05")])
    assert abs(r["engine_p"] - 0.1) < 1e-12 and r["status"] == "priced" and r["independence_across_games"] == "assumed"
    assert r["arm"] == "pot_of_gold" and r["n_games"] == 2 and r["model_id"] == M.MODEL_ID != SG.MODEL_ID
    r = row([combo([(t1, "no"), (t2, "yes")], ask="0.5")])
    assert abs(r["engine_p"] - 0.8 * 0.5) < 1e-12


def test_unpriced_leg_is_logged_unpriced_never_guessed():
    t1, bad = f"KXNFLTOTAL-{G1}-50", f"KXNFLRECYDS-{G2}-BUFXX-80"
    r = row([combo([(t1, "yes"), (bad, "yes")], ask="0.05")])
    assert r["engine_p"] is None and r["status"] == "unpriced" and r["arm"] == "no_bet"
    assert abs(r["p_priced_subset"] - 0.2) < 1e-12 and r["unpriced"] and r["unpriced"][0][0] == 1
    r = row([combo([(bad, "yes"), (f"KXNFLRECYDS-{G1}-ATLXX-80", "yes")], ask="0.05")])
    assert r["engine_p"] is None and r["p_priced_subset"] is None


def test_no_board_game_is_unpriced():
    t1, t2 = f"KXNFLTOTAL-{G1}-50", f"KXNFLTOTAL-{G2}-50"
    r = M.build_rows([combo([(t1, "yes"), (t2, "yes")], ask="0.1")], {G1: B1}.get, AH.get, lambda s: NOW + timedelta(minutes=30), NOW, "r")[0][0]
    assert r["engine_p"] is None and any(u[1] == "no_board" for u in r["unpriced"])


def test_window_is_earliest_game_t3_and_counts():
    t1, t2 = f"KXNFLTOTAL-{G1}-50", f"KXNFLTOTAL-{G2}-50"
    c = combo([(t1, "yes"), (t2, "yes")], ask="0.1")
    tips = {G1: NOW + timedelta(minutes=30), G2: NOW + timedelta(hours=5)}
    rs, st = M.build_rows([c], BOARDS.get, AH.get, tips.get, NOW, "r")
    assert len(rs) == 1 and rs[0]["minutes_to_tip"] == 30.0 and rs[0]["game_minutes"] == [30.0, 300.0] or rs[0]["game_minutes"] == [300.0, 30.0]
    rs, st = rows([c], tip_min=90.0)
    assert rs == [] and st["outside_window"] == 1
    rs, st = M.build_rows([c], BOARDS.get, AH.get, {G1: NOW + timedelta(minutes=30)}.get, NOW, "r")
    assert rs == [] and st["no_tip"] == 1


def test_cap_quoted_first_and_counted():
    t1, t2 = f"KXNFLTOTAL-{G1}-50", f"KXNFLTOTAL-{G2}-50"
    cs = [combo([(t1, "yes"), (t2, "yes")], tk=f"K-{i}", vol="0") for i in range(5)] + [combo([(t1, "yes"), (t2, "yes")], ask="0.1", tk="K-Q")]
    one = len(json.dumps(rows([cs[-1]])[0][0])) + 1
    rs, st = rows(cs, run_cap_bytes=one)
    assert len(rs) == 1 and rs[0]["market_ticker"] == "K-Q" and st["capped"] == 5


def test_project_is_compact_and_windowed():
    t1, t2 = f"KXNFLTOTAL-{G1}-50", f"KXNFLTOTAL-{G2}-50"
    c = combo([(t1, "yes"), (t2, "yes")], ask="0.1")
    c["title"] = "x" * 5000
    p = M.project(c, lambda s: NOW + timedelta(minutes=30), NOW)
    assert p and "title" not in p and set(p["mve_selected_legs"][0]) == {"event_ticker", "market_ticker", "side"}
    assert M.project(c, lambda s: NOW + timedelta(hours=9), NOW) is None


def test_same_game_module_untouched():
    assert SG.MODEL_ID == "nfl_combo_shadow_w133_4" and SG.BAND_MODEL_ID == "nfl_combo_shadow_w142_1"


def test_day_budget():
    assert M.day_budget({}, NOW) == M.DAY_CAP_BYTES
    assert M.day_budget({"date": NOW.date().isoformat(), "bytes": 999_000}, NOW) == 1000
    assert M.day_budget({"date": "2026-12-13", "bytes": 999_000}, NOW) == M.DAY_CAP_BYTES
