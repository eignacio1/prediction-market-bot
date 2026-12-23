"""W174.5: the NHL player inputs read from the event store, behind PM_NHL_PLAYER_DRAWS (default OFF)."""
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.nhl_engine import player_layer_v1 as PL
from prediction_market_bot.nhl_engine.board_draws_v1 import GameDraws

AS_OF = datetime(2026, 10, 20, 22, tzinfo=timezone.utc)
ON = {PL.PLAYER_FLAG: "1"}


def _store(root, *, future_goals=0):
    for season, days in ((2025, [f"2026-01-{d:02d}" for d in range(1, 13)]), (2026, [f"2026-10-{d:02d}" for d in range(1, 13)] + ["2026-10-25"])):
        games, box, ros = [], [], []
        for i, day in enumerate(days):
            gid = season * 1000000 + i
            games.append(dict(game_id=gid, start_time_utc=f"{day}T23:00:00Z", game_state="OFF"))
            for team in (1, 2):
                for k in range(20):
                    pid = team * 100 + k
                    goalie = k >= 18
                    g = 0 if goalie else (int(k < 3) + (future_goals if day == "2026-10-25" else 0))
                    box.append(dict(game_id=gid, season=season, team_id=team, player_id=pid, group="goalies" if goalie else "forwards",
                                    toi_s=3600 if goalie else 1200 - 30 * k, goals=g, assists=0 if goalie else 1, sog=0 if goalie else 3,
                                    pp_goals=int(k == 0), shots_against=30 if goalie else 0, saves=27 if goalie else 0, starter=k == 18))
                    # players 100+1 and 100+2 share a Kalshi code on purpose
                    first, last = ("Alex", "Smith") if pid in (101, 102) else ("Jo", f"Player{chr(65 + team)}{chr(65 + k)}")
                    ros.append(dict(game_id=gid, player_id=pid, first=first, last=last))
        for name, rows in (("games", games), ("box_players", box), ("rosters", ros)):
            pd.DataFrame(rows).to_parquet(root / f"{name}_{season}.parquet")


def _draws(n=4000):
    rng = np.random.default_rng(1)
    h, a = rng.poisson(3.1, n), rng.poisson(2.8, n)
    z = np.zeros(n, dtype=np.int64)
    return GameDraws(sport="nhl", game_id="nhl:26OCT20AAABBB", as_of=AS_OF.isoformat(), n=n, home=h, away=a, players={}, periods={"OT": (z, z)},
                     inputs_stamp={"rates": {"lam_h": 3.1, "lam_a": 2.8}, "goalie": {}})


ROW = pd.DataFrame([{f"{k}_{s}": v for s in "ha" for k, v in dict(sec5=2900.0, f5=2.4, a5=2.4, ppt=300.0, sht=300.0, pp=7.0, pk=7.0).items()}
                    | {"lg_f5_h": 2.4, "lg_pp_h": 7.0}])


def _layer(root, env=ON):
    return PL.box_player_layer(root, [2025, 2026], season=2026, team_ids={"home": 1, "away": 2}, row=ROW, as_of=AS_OF, env=env)


def test_off_by_default(tmp_path, monkeypatch):
    monkeypatch.delenv(PL.PLAYER_FLAG, raising=False)
    assert _layer(tmp_path, env=None) is None
    assert _layer(tmp_path, env={PL.PLAYER_FLAG: "0"}) is None


@pytest.fixture
def _no_pp_check(monkeypatch):
    monkeypatch.setattr(PL, "pp_share_from_row", lambda row, side: 0.2)


def test_rows_by_kalshi_code_and_team_goals_unchanged(tmp_path, _no_pp_check):
    _store(tmp_path)
    d = _draws()
    out = _layer(tmp_path)(d)
    assert out.home is d.home and out.away is d.away and not d.players
    stats = {k[2] for k in out.players}
    assert stats == {"goals", "assists", "points", "saves"}
    assert ("home", "JPLAYERBA", "goals") in out.players
    assert ("home", "ASMITH", "goals") not in out.players                     # two Alex Smiths: neither is priced, both are counted
    assert out.inputs_stamp["player_layer"]["players_without_a_unique_code"] == {"home": 2, "away": 0}
    saves = out.players[("away", "JPLAYERCS", "saves")]
    assert (saves > 0).all()                                                  # given he plays: no zero-for-not-starting draws
    assert out.inputs_stamp["player_layer"]["timestamp"] <= "2026-10-20T18:00:00Z"
    again = _layer(tmp_path)(d)
    assert all(np.array_equal(out.players[k], again.players[k]) for k in out.players)


def test_later_games_are_not_read(tmp_path, _no_pp_check):
    a, b = tmp_path / "a", tmp_path / "b"
    for root, extra in ((a, 0), (b, 5)):
        root.mkdir()
        _store(root, future_goals=extra)
    x, y = _layer(a)(_draws()), _layer(b)(_draws())
    assert all(np.array_equal(x.players[k], y.players[k]) for k in x.players)


def test_missing_input_keeps_team_draws_and_says_why(tmp_path):
    d = _draws()
    out = _layer(tmp_path)(d)
    assert out.players == {} and np.array_equal(out.home, d.home)
    assert out.inputs_stamp["player_layer"]["skipped"].startswith("FileNotFoundError")


def test_codes_cover_both_accent_spellings():
    assert PL.kalshi_codes("Juraj", "Slafkovský") == ("JSLAFKOVSKY", "JSLAFKOVSK")        # Kalshi writes the second
    assert PL.kalshi_codes("Alexis", "Lafrenière") == ("ALAFRENIERE", "ALAFRENIRE")       # Kalshi writes the first
    assert PL.kalshi_codes("Michael", "Brandsegg-Nygard") == ("MBRANDSEGGNYGARD",)
    assert PL.kalshi_codes("J.T.", "Miller") == ("JMILLER",)
    assert PL.kalshi_codes("", "Miller") == ()


def test_lineup_is_the_last_games_skaters_still_with_the_team():
    """W175.2: a skater who sat the team's last game, or has dressed elsewhere since, is not listed however much they played before."""
    start = pd.date_range("2026-10-01", periods=5, freq="D", tz="UTC")
    rows = []
    for g in range(4):                                    # team 1 plays games 0..3
        for p in range(1, 17):
            if not (p == 15 and g == 3):                  # skater 15 sits the last one
                rows.append(dict(game_id=g, start=start[g], team_id=1, player_id=p, group="forwards", toi_s=900, goals=0, assists=0, sog=1,
                                 saves=0, shots_against=0, starter=False))
        rows.append(dict(game_id=g, start=start[g], team_id=1, player_id=99, group="goalies", toi_s=3600, goals=0, assists=0, sog=0,
                         saves=27, shots_against=30, starter=True))
    rows.append(dict(rows[0], game_id=4, start=start[4], team_id=2, player_id=16))             # skater 16 has since dressed for team 2
    skaters, _g, counts = PL.team_inputs(pd.DataFrame(rows), {}, 1)
    assert {int(s.pid) for s in skaters} == set(range(1, 15)) and counts == {"skaters_seen": 16, "skaters_listed": 14}
