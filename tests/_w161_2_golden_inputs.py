"""Fixed draws + legs for the W161.2 golden: the pre-change pricer's output is frozen in fixtures/w161_2_price_golden.json."""
import numpy as np

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws.contract import GameDraws

EV = "26NOV24BOSWAS"
TICKERS = [f"KXNBAGAME-{EV}-WAS", f"KXNBASPREAD-{EV}-BOS5", f"KXNBATOTAL-{EV}-219", f"KXNBATEAMTOTAL-{EV}-BOS110",
           f"KXNBAPTS-{EV}-BOSJTATUM0-30", f"KXNBAREB-{EV}-BOSJTATUM0-8", f"KXNBA1HSPREAD-{EV}-WAS2", f"KXNBABTTS-{EV}-1"]


def draws(seed=7, n=20000):
    r = np.random.default_rng(seed)
    z = r.standard_normal(n)
    home = np.rint(110 + 11 * z + 9 * r.standard_normal(n))
    away = np.rint(106 + 11 * z + 9 * r.standard_normal(n))
    pts = np.clip(np.rint(0.26 * away + 6 * r.standard_normal(n)), 0, None)
    reb = np.clip(np.rint(8 + 3 * r.standard_normal(n)), 0, None)
    return GameDraws(home, away, {("away", "JTATUM", "points"): pts, ("away", "JTATUM", "rebounds"): reb},
                     {"1H": (np.rint(home / 2), np.rint(away / 2))}, seed, "t", "nba", EV, "2026-11-24T20:00:00Z", {"x": "y @ t"})


def legs():
    return [L.parse_ticker(t) for t in TICKERS[:7]] + [L.parse_ticker(TICKERS[0], "no")]


def combo():
    return L.parse_combo({"ticker": "KXMVE-X", "mve_collection_ticker": "KXMVE-C", "mve_selected_legs": [
        {"market_ticker": TICKERS[0], "side": "yes"}, {"market_ticker": TICKERS[2], "side": "no"}, {"market_ticker": TICKERS[4], "side": "yes"}]})
