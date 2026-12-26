"""W182.2: the study's three builders must use only what was known before the game, and the totals ruler must recover a total."""
import sys
from pathlib import Path
from statistics import NormalDist

import pandas as pd
import pytest

HERE = Path(__file__).resolve().parents[1] / "12_EXPLORATORY" / "nba_182"
sys.path.insert(0, str(HERE))
import judge as J  # noqa: E402


def games():
    rows = [("1", "2023-01-01", "AAA", "BBB", 10, 0.0), ("2", "2023-01-02", "AAA", "BBB", -4, 2.0),
            ("3", "2023-01-05", "BBB", "AAA", 3, -1.0)]
    return pd.DataFrame([dict(key=k, date=d, season=2023, home=h, away=a, margin=m, shipped=s) for k, d, h, a, m, s in rows])


def test_strength_uses_only_earlier_dates():
    d = games()
    before, wins = J.strength(d)
    assert before[0] == 0 and wins[0] == 0
    assert before[1] == pytest.approx(10 / 31 - (-10 / 31))   # one game each: miss +10 and -10
    d.loc[2, "margin"] = 60                                    # a later result changes nothing earlier
    assert list(J.strength(d)[0]) == list(before)


def test_candidates_skip_listed_players_and_ignore_tonight():
    d = games().iloc[:2]
    played = [(2023, "2023-01-01", "1", "AAA", {"x": 30.0, "y": 30.0}), (2023, "2023-01-01", "1", "BBB", {"z": 30.0}),
              (2023, "2023-01-02", "2", "AAA", {"y": 30.0}), (2023, "2023-01-02", "2", "BBB", {"z": 30.0})]
    who = {("2", "AAA", 240): dict(report=True, players={"x": {"status": "Unreported"}, "y": {"status": "Out"}})}
    c = J.candidates(d, dict(played=played, who=who))
    assert list(c.name) == ["x"] and c.sat.iloc[0] == 1.0 and c.share.iloc[0] == 30 / 240 and c.load.iloc[0] == 0.3


def test_totals_ruler_recovers_the_total(monkeypatch):
    nd = NormalDist(228.0, 18.0)
    rows = [dict(game="23JAN01BBBAAA", date="2023-01-01", family="total", band="T3", strike=k,
                 bid=1 - nd.cdf(k), ask=1 - nd.cdf(k)) for k in (212.5, 227.5, 242.5)]
    monkeypatch.setattr(J.pd, "read_csv", lambda *a, **k: pd.DataFrame(rows))
    out, sigma, n = J.totals_ruler(games())
    assert n == 1 and sigma == pytest.approx(18.0, abs=1e-6) and out[0] == pytest.approx(228.0, abs=1e-6)
