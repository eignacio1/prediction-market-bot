"""W189.1: game lines read the one saved game. The age limit, the series' own fee, football team totals, and one game one voice."""
import numpy as np
import pytest

from prediction_market_bot.board_draws import store
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.decision_trees import game_path as GP
from prediction_market_bot.decision_trees.game_path import lines
from prediction_market_bot.quant import money

ON = {GP.SWITCH: "lines"}
MADE = "2026-12-29T12:00:00Z"


def saved(root, sport, suffix, margin=None):
    rng = np.random.default_rng(1)
    home = rng.integers(10, 35, 20000)
    away = rng.integers(10, 35, 20000)
    stamp = {} if margin is None else {"game_rating_margin": str(margin), "market_anchor": "line=0;total=44"}
    store.save(str(root), GameDraws(home, away, {}, None, 1, "test", sport, f"{sport}:{suffix}", MADE, stamp))


def ask(root, ticker, market, band="T1", hours=1, **kw):
    row = {"sport": market.split("_")[0], "market_type": market, "band": band, "market_ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0],
           "yes_bid": 0.45, "yes_ask": 0.47, "ts_utc": f"2026-12-29T{12 + hours:02d}:00:00+00:00", **kw}
    got = GP.decide(row, {"draws_root": root, "ledger_path": str(root / "none.jsonl")}, env=ON).get(GP.KEY)
    assert got is None or not got.get("error"), got
    return got


def test_thirty_cells_and_the_ones_left_out():
    assert len(lines.COVERS) == 30 and not any(c.startswith(("nfl_game_total", "mlb_")) for c in lines.COVERS)


def test_a_game_past_its_bands_limit_answers_nothing_and_says_how_old(tmp_path):
    saved(tmp_path, "nba", "26DEC29BOSNYK")
    args = (tmp_path, "KXNBAGAME-26DEC29BOSNYK-BOS", "NBA_MONEYLINE")
    fresh, old, later_band = ask(*args, hours=8), ask(*args, hours=10), ask(*args, band="T3", hours=10)
    assert fresh["our_p"] is not None and fresh["game_age_h"] == 8.0 and later_band["our_p"] == fresh["our_p"]
    assert old["our_p"] is None and old["pick"] == "NO_BET" and old["lean"]["side"] is None and "10.0 h old" in old["no_price"]
    assert "readable time" in ask(*args, ts_utc="not a time")["no_price"]


def test_the_lean_pays_the_series_own_fee_at_each_sides_price(tmp_path, monkeypatch):
    saved(tmp_path, "nba", "26DEC29BOSNYK")
    asked = []
    monkeypatch.setattr(money, "fee_rate", lambda series, price, *a, **k: asked.append((series, round(price, 2))) or 0.0)
    ask(tmp_path, "KXNBASPREAD-26DEC29BOSNYK-BOS3", "NBA_SPREAD")
    assert asked[-2:] == [("KXNBASPREAD", 0.47), ("KXNBASPREAD", 0.55)]


def test_a_football_team_total_answers_on_our_margin_and_says_whose_total(tmp_path):
    saved(tmp_path, "nfl", "26DEC29BALCIN", margin=0.0)
    ticker = "KXNFLTEAMTOTAL-26DEC29BALCIN-CIN24"
    level = ask(tmp_path, ticker, "NFL_TEAM_TOTAL")
    assert level["basis"] == "total from Kalshi, margin ours" and level["our_p"] is not None
    saved(tmp_path / "up", "nfl", "26DEC29BALCIN", margin=7.0)
    assert ask(tmp_path / "up", ticker, "NFL_TEAM_TOTAL")["our_p"] > level["our_p"]      # CIN is the home side: a better margin, more points
    assert ask(tmp_path, "KXNFLTOTAL-26DEC29BALCIN-44", "NFL_GAME_TOTAL") is None        # not covered: the total is still Kalshi's


@pytest.mark.parametrize("band", ["T1", "T2", "T3"])
def test_winner_and_spreads_come_from_one_game(tmp_path, band):
    saved(tmp_path, "nba", "26DEC29BOSNYK")
    win = ask(tmp_path, "KXNBAGAME-26DEC29BOSNYK-BOS", "NBA_MONEYLINE", band)["our_p"]
    other = ask(tmp_path, "KXNBAGAME-26DEC29BOSNYK-NYK", "NBA_MONEYLINE", band)["our_p"]
    ladder = [ask(tmp_path, f"KXNBASPREAD-26DEC29BOSNYK-BOS{n}", "NBA_SPREAD", band)["our_p"] for n in (2, 5, 9)]
    assert ladder == sorted(ladder, reverse=True) and ladder[0] <= win and win + other <= 1.0001
