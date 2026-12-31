"""W180.2: the NFL game rating. Live (the committed file) equals the judged offline run, and the stamp is OFF."""
from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from prediction_market_bot.nfl_engine import game_rating as GR

JUDGED = Path(__file__).resolve().parents[1] / "12_EXPLORATORY" / "nfl_rating_180" / "judge_games.csv"


def _judged_2026():
    with open(JUDGED) as f:
        return [r for r in csv.DictReader(f) if r["season"] == "2026" and 4 <= int(r["week"]) <= 8]


def _noon(day: str) -> datetime:
    return datetime.fromisoformat(day[:10]).replace(hour=12, tzinfo=timezone.utc)


def test_live_equals_offline_on_fifty_games():
    doc, rows = GR.load(), _judged_2026()
    assert len(rows) >= 50
    for r in rows:
        got = GR.rating_for(r["home_team"], r["away_team"], _noon(r["gameday"]), doc)
        assert got is not None, r["game_id"]
        assert got["margin"] == pytest.approx(float(r["margin"]), abs=1e-2), r["game_id"]
        assert got["total"] == pytest.approx(float(r["total"]), abs=1e-2), r["game_id"]


def test_terms_add_up_and_the_passer_moves_the_line():
    wk = GR.load()["weeks"][-1]
    game, state = wk["games"][0], wk["state"]
    out = GR.rate(state, game)
    assert sum(t["margin"] for t in out["terms"].values()) == pytest.approx(out["margin"])
    other = GR.rate({**state, "qb": {**state["qb"], game["home_qb"]: state["qb"][game["home_qb"]] - 3.0}}, game)
    assert other["margin"] == pytest.approx(out["margin"] - 3.0)


def test_stamp_is_off_by_default(monkeypatch):
    monkeypatch.delenv(GR.FLAG, raising=False)
    r = _judged_2026()[0]
    assert GR.stamp(r["home_team"], r["away_team"], _noon(r["gameday"])) == {}


def test_stamp_on_logs_the_number_and_says_when_it_has_none(monkeypatch):
    monkeypatch.setenv(GR.FLAG, "1")
    r = _judged_2026()[0]
    when = _noon(r["gameday"])
    assert GR.stamp(r["home_team"], r["away_team"], when)["game_rating"].startswith("margin ")
    assert GR.stamp(r["home_team"], r["away_team"], when + timedelta(days=400))["game_rating"].startswith("no rating")


def test_kalshi_code_for_jacksonville():
    doc = GR.load()
    wk = doc["weeks"][-1]
    g = next(g for g in wk["games"] if "JAX" in (g["home"], g["away"]))
    when = datetime.fromisoformat(wk["state"]["as_of_utc"].replace("Z", "+00:00")) + timedelta(hours=1)      # the live file rebuilds twice a week: its own age, not game day
    home, away = ("JAC" if t == "JAX" else t for t in (g["home"], g["away"]))
    assert GR.rating_for(home, away, when, doc) is not None
