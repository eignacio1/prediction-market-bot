import json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import nfl_combo_shadow as S
from prediction_market_bot.nfl_engine.board_v2 import Board

G = "26NOV29ATLMIN"
NOW = datetime(2026, 11, 29, 12, tzinfo=timezone.utc)

def combo(legs, ask="0", bid="0", vol="0", tk="KXMVECROSSCATEGORY-X1"):
    return {"ticker": tk, "yes_ask_dollars": ask, "yes_bid_dollars": bid, "yes_ask_size_fp": "10" if ask != "0" else "0",
            "yes_bid_size_fp": "10" if bid != "0" else "0", "volume_fp": vol, "last_price_dollars": "0",
            "mve_selected_legs": [{"event_ticker": f"{l.split('-')[0]}-{G}", "market_ticker": l, "side": s} for l, s in legs]}

BOARD = Board(np.array([3, -3, 10, -7]), np.array([40, 40, 50, 44]), np.array([.3, .3, .2, .2]), 100.0)
def rows(cs, tip_h=3.0):
    return S.build_rows(cs, lambda s: BOARD, lambda s: ("ATL", "MIN"), lambda s: NOW + timedelta(hours=tip_h), NOW, "r")

def test_off_by_default(monkeypatch, capsys):
    monkeypatch.delenv("PM_NFL_COMBO_SHADOW", raising=False)
    assert S.main([]) == 0 and "NFL_COMBO_SHADOW_OFF" in capsys.readouterr().out

def test_same_game_filter_and_window():
    mixed = combo([(f"KXNFLTOTAL-{G}-50", "yes")], ask="0.2")
    mixed["mve_selected_legs"][0]["event_ticker"] = "KXNBAPTS-26NOV29PHIHOU"
    assert rows([mixed]) == []
    ok = combo([(f"KXNFLTOTAL-{G}-50", "yes")], ask="0.2")
    assert len(rows([ok])) == 1 and rows([ok], tip_h=60) == []   # W142.1: window widened 24 -> 48 h (T1 band)

def test_arm_pot_of_gold_fade_no_ride_no_bet():
    # model p(total>=50)=0.2: ask 0.05 -> big YES edge, longshot -> pot_of_gold
    r = rows([combo([(f"KXNFLTOTAL-{G}-50", "yes")], ask="0.05")])[0]
    assert r["arm"] == "pot_of_gold" and r["engine_p"] == 0.2 and r["edge_yes_after_fee"] > 0.03
    r = rows([combo([(f"KXNFLTOTAL-{G}-50", "yes")], ask="0.50", bid="0.45")])[0]
    assert r["arm"] == "fade_no"
    r = rows([combo([(f"KXNFLTOTAL-{G}-50", "yes")], ask="0.21", bid="0.19")])[0]
    assert r["arm"] == "ride"
    r = rows([combo([(f"KXNFLRECYDS-{G}-ATLX-80", "yes")], ask="0.1")])[0]
    assert r["arm"] == "no_bet" and r["engine_p"] is None and r["legs_unpriced"][0]["reason"] == "receiving_yards_prop_not_drawn"

def test_unquoted_sampling_is_deterministic():
    c = combo([(f"KXNFLTOTAL-{G}-50", "yes")])
    assert rows([c]) == rows([c])

def test_summarise_counts():
    rs = rows([combo([(f"KXNFLTOTAL-{G}-50", "yes")], ask="0.2"), combo([(f"KXNFLRECYDS-{G}-ATLX-80", "yes"), (f"KXNFLTOTAL-{G}-50", "yes")], ask="0.2", tk="Y")])
    s = S.summarise(rs)
    assert s["priced"] == 1 and s["partially_priced"] == 1 and s["unpriced_leg_reasons"] == {"receiving_yards_prop_not_drawn": 1}
