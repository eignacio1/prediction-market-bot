"""W189.4: PM_NBA_TEAM_MINUTES. A team's counted minutes add to 240 less what others play, the bench moves first, and a
player's means (so his price) move with his minutes."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from prediction_market_bot.nba_engine import joint as J, who_plays as WP
from test_w178_4_season_shifts import build  # noqa: F401 - the one-game _who_plays harness

MPG = [36.0, 34.0, 32.0, 30.0, 28.0, 24.0, 20.0, 18.0, 14.0, 12.0, 10.0, 8.0]      # 266 listed
RULE = {"named": {"10": 225.0, "12": 225.0}, "give": {"starter": [.01, .01], "rotation": [.07, .04], "bench": [.16, .07]},
        "idle_out": True}


def _mu(mpg):
    return {s: [m * r for m in mpg] for s, r in zip(J.STATS, (.5, .2, .12, .06))}


def test_minutes_add_to_240_and_the_bench_moves_first():
    new, mu, unlisted = WP.hold_240(MPG, _mu(MPG), RULE)
    assert sum(new) == pytest.approx(225.0, abs=0.05) and unlisted == 15.0
    lost = [1 - b / a for a, b in zip(MPG, new)]
    assert lost[0] < lost[6] < lost[-1]                                 # star least, bench most
    for s in J.STATS:                                                   # rate a minute unchanged
        assert [v / m for v, m in zip(mu[s], new)] == pytest.approx([v / m for v, m in zip(_mu(MPG)[s], MPG)])


def test_one_scale_factor_and_a_short_team_goes_up_to_the_cap():
    new, _, _ = WP.hold_240(MPG, _mu(MPG), {**RULE, "give": None})
    assert [b / a for a, b in zip(MPG, new)] == pytest.approx([225 / 266] * 12)
    up = WP.share_minutes([41.0, 30.0, 20.0, 10.0], 200.0, RULE["give"])
    assert max(up) <= WP.MIN_CAP and sum(up) == pytest.approx(min(200.0, 4 * WP.MIN_CAP), abs=0.05)


def test_a_man_who_sat_the_last_games_is_not_counted():
    share = [5] * 11 + [0]
    new, _, _ = WP.hold_240(MPG, _mu(MPG), RULE, share)
    assert new[-1] == MPG[-1] and sum(new[:-1]) == pytest.approx(225.0, abs=0.05)


def test_play_share_counts_the_teams_last_games():
    rows = {("BOS", "a"): [(f"2026-12-0{i}", {}) for i in range(1, 8)], ("BOS", "b"): [("2026-12-07", {}), ("2026-12-01", {})]}
    assert WP.play_share(rows, "BOS", "2026-12-09", ["a", "b", "c"]) == [5, 1, 0]


def _draw(mpg, mu):
    ros = J.JointRoster(tuple(map(str, range(len(mpg)))), np.array(mpg), {s: np.array(v) for s, v in mu.items()},
                        float(sum(mu["points"])))
    T = np.full(4000, 112)
    return J.simulate_team(T, np.zeros(4000), ros, np.random.default_rng(2), J.JointParams())


def test_a_price_moves():
    new, mu, _ = WP.hold_240(MPG, _mu(MPG), RULE)
    before, after = _draw(MPG, _mu(MPG)), _draw(new, mu)
    bench = lambda j: j.stat["points"][:, -1].mean()
    star_share = lambda j: j.stat["points"][:, 0].mean() / 112
    assert bench(after) < bench(before) - 0.3 and star_share(after) > star_share(before)


def test_team_minutes_uses_the_rate_before_the_absence_bump():
    base = {"players": [str(i) for i in range(12)], "mpg": MPG, "mu": _mu(MPG), "share": [5] * 12}
    bumped = [m + 1.0 for m in MPG[1:]]                                 # one man out, apply_absences added minutes
    new, mu, held = WP.team_minutes(base, base["players"][1:], bumped, RULE)
    assert held == [225.0, 15.0, 0]
    assert mu["points"][0] / new[0] == pytest.approx(0.5)


def test_switch_off_by_default_and_the_table_loads(monkeypatch, tmp_path):
    monkeypatch.delenv(WP.MINUTES_SWITCH, raising=False)
    assert not WP.team_minutes_on()
    rule = WP.load_minutes_rule()
    assert rule["idle_out"] and set(rule["give"]) == {"starter", "rotation", "bench"} and "blind" in rule
    assert json.dumps(rule)


def test_the_live_path_holds_the_total_and_the_late_pass_gets_it(build, monkeypatch):  # noqa: F811
    seen = []
    real = WP.compose
    monkeypatch.setattr(WP, "compose", lambda *a, **k: seen.append(real(*a, **k)) or seen[-1])
    monkeypatch.setattr(WP, "load_minutes_rule", lambda *_a: {"named": {"8": 225.0}, "give": None, "idle_out": True})
    monkeypatch.delenv(WP.MINUTES_SWITCH, raising=False)
    off, _, rec_off = build("")
    monkeypatch.setenv(WP.MINUTES_SWITCH, "on")
    on, _, rec_on = build("")
    assert "team_minutes" not in rec_off and "team_minutes" not in off.stamps and "team_minutes" in on.stamps
    assert sum(off.home_roster.mpg) == pytest.approx(240.0) and sum(on.home_roster.mpg) == pytest.approx(225.0, abs=0.05)
    assert on.home_roster.mu["points"][0] == pytest.approx(off.home_roster.mu["points"][0] * 225 / 240)
    late = real(json.loads(json.dumps(rec_on)), WP.load_prior(), {"official": {"nobody": "Out"}, "official_at": None, "lineup": {}, "lineup_at": None},
                datetime(2026, 12, 21, 23, 0, tzinfo=timezone.utc), WP.load_share_table())
    assert sum(late[0].home_roster.mpg) == pytest.approx(225.0, abs=0.05)
