import numpy as np
from prediction_market_bot.nfl_engine.board_v2 import Board
from prediction_market_bot.nfl_engine import combo_price as CP

def board():
    # 4 support points: (m,t) = (3,40),(−3,40),(10,50),(−7,44), p sums to 1
    return Board(np.array([3, -3, 10, -7]), np.array([40, 40, 50, 44]), np.array([.3, .3, .2, .2]), 100.0)

G = "26NOV29ATLMIN"
def t(series, tail): return f"{series}-{G}-{tail}"

def test_parse_kinds_and_strike_ge():
    assert CP.parse_leg(t("KXNFLSPREAD", "MIN11"), "yes").lo == 11 and CP.parse_leg(t("KXNFLSPREAD", "MIN11"), "yes").kind == "spread"
    assert CP.parse_leg(t("KXNFLTOTAL", "39"), "no").yes is False
    w = CP.parse_leg(t("KXNFLWINMARGIN", "ATL7TO14"), "yes"); assert (w.lo, w.hi) == (7, 14)
    assert CP.parse_leg(t("KXNFLWINMARGIN", "ATL15PLUS"), "yes").hi is None

def test_unpriced_reasons_never_guessed():
    for s, r in (("KXNFLRECYDSPROT", "player_prop_prot_variant_not_drawn"), ("KXNFL1HSPREAD", "half_market_not_drawn")):
        assert CP.parse_leg(f"{s}-{G}-X-5", "yes").reason == r
    # player series parse as player legs (W134.4); with no player layer given they stay unpriced with the old reason
    assert CP.parse_leg(f"KXNFLRECYDS-{G}-X-5", "yes").kind == "player"
    r = CP.price_combo(board(), "MIN", "ATL", [(f"KXNFLRECYDS-{G}-X-5", "yes")])
    assert r["p_all"] is None and r["legs_unpriced"][0]["reason"] == "receiving_yards_prop_not_drawn"

def test_exact_joint_and_negation():
    b = board()  # home MIN, away ATL
    r = CP.price_combo(b, "MIN", "ATL", [(t("KXNFLGAME", "MIN"), "yes"), (t("KXNFLTOTAL", "50"), "yes")])
    assert abs(r["p_all"] - 0.2) < 1e-12 and "ml_tie_rule_unverified" in r["flags"]
    r = CP.price_combo(b, "MIN", "ATL", [(t("KXNFLGAME", "ATL"), "no")])      # NO on ATL = MIN win (no ties here)
    assert abs(r["p_all"] - 0.5) < 1e-12
    r = CP.price_combo(b, "MIN", "ATL", [(t("KXNFLTEAMTOTAL", "ATL22"), "yes")])  # away pts: 18.5,21.5,20,25.5 -> only (-7,44)? (44+7)//2=25
    assert abs(r["p_all"] - 0.2) < 1e-12
    r = CP.price_combo(b, "MIN", "ATL", [(t("KXNFLWINMARGIN", "MIN1TO6"), "yes")])
    assert abs(r["p_all"] - 0.3) < 1e-12

def test_dependence_carried_and_unpriced_blocks_p_all():
    b = board()
    r = CP.price_combo(b, "MIN", "ATL", [(t("KXNFLSPREAD", "MIN10"), "yes"), (t("KXNFLTOTAL", "50"), "yes")])
    assert r["p_priced_subset"] == 0.2 and abs(r["p_naive"] - 0.04) < 1e-12 and r["lift"] > 4   # perfectly dependent in this toy
    r = CP.price_combo(b, "MIN", "ATL", [(t("KXNFLTOTAL", "50"), "yes"), (f"KXNFLRECYDS-{G}-ATLX1-80", "yes")])
    assert r["p_all"] is None and r["p_priced_subset"] == 0.2 and r["legs_unpriced"][0]["reason"] == "receiving_yards_prop_not_drawn"

def test_no_board_and_foreign_team():
    r = CP.price_combo(None, "MIN", "ATL", [(t("KXNFLTOTAL", "50"), "yes")])
    assert r["p_all"] is None and r["legs_unpriced"][0]["reason"] == "no_board"
    r = CP.price_combo(board(), "MIN", "ATL", [(t("KXNFLGAME", "DAL"), "yes")])
    assert r["legs_unpriced"][0]["reason"] == "team_not_in_game"
