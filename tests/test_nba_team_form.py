"""W178.1 team_form: the live function never raises, uses only earlier games, and carries the constants the study fitted."""
import json
from pathlib import Path

from prediction_market_bot.nba_engine import team_form as T

HERE = Path(__file__).resolve().parents[1] / "12_EXPLORATORY" / "nba_team_form"


def game(i, date, home, away, margin, total=230.0):
    return dict(game_id=i, date=date, home=home, away=away, eng_margin=0.0, eng_total=230.0, margin=margin, total=total)


def season(n=10, margin=12.0):
    return [game(i, "2026-11-%02d" % (i + 1), "BOS", "NYK", margin) for i in range(n)]


def test_missing_input_is_zero_with_a_reason():
    for inputs in ({}, {"residuals": []}, {"residuals": [{"date": "2026-11-01"}]}, None):
        out = T.shift("BOS", "NYK", "2026-12-01", "2026-12-01", inputs)
        assert out["margin"] == 0.0 and out["total"] == 0.0 and out["why"]


def test_winning_beyond_the_engine_raises_the_rating():
    out = T.shift("BOS", "NYK", "2026-12-01", "2026-12-01", {"residuals": season()})
    assert out["margin"] > 0 and abs(out["total"]) < 0.5 and "luck and trades not applied" in out["why"]


def test_games_on_or_after_the_date_or_as_of_are_not_used():
    base = {"residuals": season(5)}
    later = {"residuals": season(5) + [game(99, "2026-11-20", "BOS", "NYK", -60.0)]}
    for day, as_of in (("2026-11-20", "2026-11-25T00:00:00Z"), ("2026-11-25", "2026-11-20T00:00:00Z")):
        assert T.shift("BOS", "NYK", day, as_of, base) == T.shift("BOS", "NYK", day, as_of, later)


def test_three_point_luck_is_removed():
    res = season(6)
    rows = {("BOS", "A B"): [(g["date"], {"min": 30.0, "threes": 5.0}) for g in res]}
    att = {("BOS", "A B"): [(g["date"], 10.0) for g in res]}
    plain = T.shift("BOS", "NYK", "2026-12-01", "2026-12-01", {"residuals": res})
    lucky = T.shift("BOS", "NYK", "2026-12-01", "2026-12-01", {"residuals": res, "player_rows": rows, "attempts": att})
    assert 0 < lucky["margin"] < plain["margin"]


def test_trade_jump_needs_fifteen_percent_of_minutes():
    def moved(mins):
        return T.trade_jumps([("2026-11-01", "BOS", "x", mins), ("2026-11-05", "NYK", "x", mins)])
    assert moved(36.0) == {"BOS": ["2026-11-05"], "NYK": ["2026-11-05"]}
    assert moved(30.0) == {}


def test_live_constants_match_the_study():
    assert T.LIVE == json.loads((HERE / "results.json").read_text())["live"]
