"""W186.1: a starter change counts in the NFL second price from the day it is public. Default OFF. No network."""
from datetime import datetime, timezone

from prediction_market_bot.nfl_engine import game_rating as GR

ROW = {"season": "2026", "week": "17", "team": "KC", "qb_before": "Old Man", "qb_claimed": "New Man",
       "first_date": "2026-12-29", "verdict": "CONFIRMED"}
GAME = {"home": "KC", "away": "DEN", "home_qb": "a", "away_qb": "c", "home_qb_name": "Old Man", "away_qb_name": "Other",
        "home_qb_why": "incumbent", "away_qb_why": "incumbent", "gameday": "2027-01-03"}
WEEK = {"season": 2026, "week": 17, "state": {"as_of_utc": "2026-12-28T12:00:00Z", "qb": {"a": 1.0, "b": -3.0, "c": 0.0},
        "qb_names": {"Old Man": "a", "New Man": "b"}, "qb_unknown": -4.0}}
AT = lambda d: datetime(2026, 12, d, 15, tzinfo=timezone.utc)


def test_counts_only_from_the_public_date_and_says_since_when():
    g, _, extra, said = GR.known_starter(WEEK, GAME, AT(28), [ROW])
    assert (g["home_qb"], extra) == ("a", 0.0) and "weekly build" not in said["home"] and "2026-12-28" in said["home"]
    g, qb, extra, said = GR.known_starter(WEEK, GAME, AT(29), [ROW])
    assert g["home_qb"] == "b" and abs(extra + GR.QB_DROP_K * 4.0) < 1e-9
    assert said["home"] == "New Man (public 2026-12-29, replaces Old Man)"
    assert GAME["home_qb"] == "a"  # the loaded file is not changed


def test_away_change_moves_the_home_margin_up_and_game_day_news_does_not_count():
    row = {**ROW, "team": "DEN", "qb_before": "Old Man", "qb_claimed": "New Man"}
    _, _, extra, _ = GR.known_starter(WEEK, GAME, AT(30), [row])
    assert extra > 0
    _, _, extra, _ = GR.known_starter(WEEK, GAME, datetime(2027, 1, 3, tzinfo=timezone.utc), [{**ROW, "first_date": "2027-01-03"}])
    assert extra == 0.0


def test_no_worth_for_the_old_man_is_said_not_guessed():
    _, _, extra, said = GR.known_starter(WEEK, GAME, AT(30), [{**ROW, "qb_before": "Nobody"}])
    assert extra == 0.0 and "NOT applied" in said["home"]


def test_switch_off_is_the_same_as_before_and_on_adds_the_term(monkeypatch):
    monkeypatch.setattr(GR, "rate", lambda state, g, **k: {"margin": 1.0, "total": 44.0, "terms": {}})
    monkeypatch.setattr(GR, "load_changes", lambda path=None: [ROW])
    doc = {"weeks": [{**WEEK, "games": [GAME]}]}
    monkeypatch.delenv(GR.QB_KNOWN_FLAG, raising=False)
    off = GR.rating_for("KC", "DEN", AT(30), doc)
    assert off["margin"] == 1.0 and "qb_since" not in off and "quarterback_drop" not in off["terms"]
    monkeypatch.setenv(GR.QB_KNOWN_FLAG, "on")
    on = GR.rating_for("KC", "DEN", AT(30), doc)
    assert on["home_qb"] == "New Man" and on["margin"] < 1.0 and "public 2026-12-29" in on["qb_since"]
