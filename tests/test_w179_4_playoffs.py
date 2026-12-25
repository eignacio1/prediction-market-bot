"""W179.4: the football paths price a playoff slate. Every playoff game of the 2025 season (January and February 2026), committed schedule,
synthetic Kalshi ladders, no network. Player rates are not in git, so the draws are team-level here."""
import importlib.util
import json
from datetime import datetime, timedelta, timezone
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.board_draws import box_sources as B
from prediction_market_bot.board_draws import producers as P
from prediction_market_bot.nfl_engine import matchup_book_v3 as MB
from prediction_market_bot.nfl_engine.forward_test import games_from_schedule

ROOT = Path(__file__).resolve().parents[1]
SCHEDULE = ROOT / "src/prediction_market_bot/decision_trees/filter_data/nfl_schedule.csv"
CODE = {"JAX": "JAC", "LA": "LAR"}                        # nflverse code -> Kalshi code


def _playoffs():
    s = pd.read_csv(SCHEDULE)
    return s[(s.season == 2025) & (s.week >= 19)]


def _suffix(r) -> str:
    d = pd.Timestamp(r.gameday)
    return f"{d:%y}{d.strftime('%b').upper()}{d:%d}{CODE.get(r.away, r.away)}{CODE.get(r.home, r.home)}"


def _ladder(f, event, home, away, line, total, ts):
    cdf = lambda x: 0.5 * (1 + erf(x / sqrt(2)))   # noqa: E731
    rows = []
    for n in range(1, 18):
        rows += [("KXNFLSPREAD", f"{home}{n}", cdf((line - (n - 0.5)) / 13.2)), ("KXNFLSPREAD", f"{away}{n}", cdf((-line - (n - 0.5)) / 13.2))]
    rows += [("KXNFLTOTAL", str(n), cdf((total - (n - 0.5)) / 13.3)) for n in range(int(total) - 9, int(total) + 10, 3)]
    for series, suffix, p in rows:
        f.write(json.dumps({"series_ticker": series, "ticker": f"{series}-{event}-{suffix}", "run_ts": ts,
                            "yes_bid": round(p - 0.01, 3), "yes_ask": round(p + 0.01, 3)}) + "\n")


def test_playoff_rows_are_in_the_schedule_and_get_a_kickoff():
    g = _playoffs()
    assert len(g) == 13 and sorted(g.week.unique()) == [19, 20, 21, 22]
    sched = pd.DataFrame([dict(season=2025, game_type=t, gameday="2026-01-10", gametime="16:30", home_team="CAR", away_team="LA",
                               home_score=None, away_score=None) for t in ("REG", "WC", "DIV", "CON", "SB", "PRE")])
    sched["home_team"] = ["CAR", "CHI", "JAX", "PHI", "NE", "PIT"]
    assert len(games_from_schedule(sched, 2025)) == 5            # every round, never a preseason row


def test_every_playoff_game_prices_end_to_end_and_none_ties(tmp_path, monkeypatch):
    prov = MB.V3Providers()
    prov.forecaster = None                                        # no weather call in a test
    monkeypatch.setattr(MB, "_V3", prov)
    src = B.NflBoxSource(str(tmp_path))
    for r in _playoffs().itertuples():
        ko = datetime.fromisoformat(r.kickoff_utc.replace("Z", "+00:00"))
        as_of = ko - timedelta(hours=3)
        home, away = CODE.get(r.home, r.home), CODE.get(r.away, r.away)
        event = _suffix(r)
        ts = (as_of - timedelta(minutes=5)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(tmp_path / f"prices_{ts[:10]}.jsonl", "a") as f:
            _ladder(f, event, home, away, float(r.spread_line), float(r.total_line), ts)
        g = P.produce(P.Game("nfl", event, away, home, ko), as_of, source=src, n_draws=4000)
        margin, total = g.home.astype(int) - g.away, g.home.astype(int) + g.away
        assert not (margin == 0).any(), event
        assert g.inputs_stamp["playoff"].startswith("no_tie")
        # The adapter anchors the NEUTRAL draws to the ladder and keeps the matchup shift, so the median sits near the line, not on it
        # (2025 playoffs: up to 5.6 points of margin, 3.7 of total).
        assert f"line={float(r.spread_line):g};total={float(r.total_line):g}" in g.inputs_stamp["market_anchor"].replace(".000", ""), event
        assert abs(np.median(margin) - float(r.spread_line)) <= 7, (event, np.median(margin))
        assert abs(np.median(total) - float(r.total_line)) <= 7, (event, np.median(total))


@pytest.mark.parametrize("seed", [0, 7])
def test_no_tie_only_moves_tied_draws(seed):
    g = P.GameDraws(home=np.array([20, 17, 24, 3], dtype=np.int16), away=np.array([20, 10, 24, 9], dtype=np.int16), seed=seed, sport="nfl",
                    players={}, inputs_stamp={})
    out = P._no_tie(g)
    assert not (out.home == out.away).any()
    assert list(out.home[[1, 3]]) == [17, 3] and list(out.away[[1, 3]]) == [10, 9]
    assert set(np.abs(out.home[[0, 2]].astype(int) - out.away[[0, 2]])) <= {3, 7}


def test_regular_season_board_is_byte_identical_with_the_stakes_switch_off(monkeypatch):
    """Off and not a playoff: the two hooks ``produce_nfl`` gained add nothing to the adapter's own draws."""
    from prediction_market_bot.nfl_engine import draws_adapter as A
    from prediction_market_bot.nfl_engine import season_stakes_nfl as SS
    spec = importlib.util.spec_from_file_location("nfl_fx_179", ROOT / "tests" / "test_nfl_v3_players.py")
    fx = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fx)
    monkeypatch.delenv("PM_NFL_SEASON_STAKES", raising=False)
    roster = fx.roster()
    as_of = datetime(2027, 1, 10, 15, tzinfo=timezone.utc)
    same, stamps = SS.apply_weekly(roster, as_of, "MIN", "ATL")
    assert same is roster and stamps == {}
    game = P.Game("nfl", "27JAN10ATLMIN", "ATL", "MIN", as_of + timedelta(hours=3))
    cond = fx.cond(wind_mph=5, temp_f=60, precip_mm=0)

    class Source:
        def nfl(self, g, at):
            return {"cond": cond, "line": 3.0, "total": 45.0, "home": "MIN", "away": "ATL", "roster": roster, "stamps": {}, "playoff": False}

    got = P.produce(game, as_of, source=Source(), n_draws=2000)
    raw = A.nfl_game_draws(cond, 3.0, 45.0, "MIN", "ATL", roster, game.game_key, as_of, n=2000,
                           seed=P.derive_seed(game.game_key, as_of, "nfl"), stamps={})
    assert SS.scale_passing(raw) is raw
    want = P.finalize(P._key_by_code(raw), game, as_of)
    assert got.home.tobytes() == want.home.tobytes() and got.away.tobytes() == want.away.tobytes()
    assert set(got.players) == set(want.players) and got.players
    assert all(got.players[k].tobytes() == want.players[k].tobytes() for k in got.players)
    assert "playoff" not in got.inputs_stamp
