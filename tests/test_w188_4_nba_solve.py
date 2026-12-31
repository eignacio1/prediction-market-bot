"""W188.4: PM_NBA_SOLVE_POINTS. Off = the draw is byte-identical; on = a team with room draws each man at his price."""
import json
from dataclasses import replace

import numpy as np

from prediction_market_bot.nba_engine import joint as J

MPG = np.array([36.0, 34.0, 32.0, 28.0, 26.0, 20.0, 16.0, 14.0, 12.0, 10.0])
SHARE = np.array([.80, .60, .55, .45, .40, .38, .35, .33, .30, .28])


def _roster(team_mean: float, scale: float = 1.0) -> J.JointRoster:
    mu = {"points": MPG * SHARE * scale, "rebounds": MPG * 0.18, "assists": MPG * 0.1, "threes": MPG * 0.04}
    return J.JointRoster(tuple("abcdefghij"), MPG, mu, team_mean)


def _draw(ros, **kw):
    rng = np.random.default_rng(3)
    T = np.rint(rng.normal(ros.team_mean_pts, 11.0, 8000)).astype(int)
    margin = np.abs(rng.normal(0.0, 13.5, 8000))
    p = replace(J.JointParams(), blow_center=True, three_floor=True, **kw)
    return T, J.simulate_team(T, margin, ros, np.random.default_rng(4), p)


def test_off_is_byte_identical():
    ros = _roster(float((MPG * SHARE).sum()) * 1.06)
    _, a = _draw(ros)
    _, b = _draw(ros, solve_points=False)
    for s in J.STATS:
        assert a.stat[s].tobytes() == b.stat[s].tobytes()
    assert not a.solved


def test_a_team_with_room_draws_each_man_at_his_price():
    ros = _roster(float((MPG * SHARE).sum()) * 1.05)            # fairly full: the case that cuts the star
    price = np.asarray(ros.mu["points"])
    T, off = _draw(ros)
    _, on = _draw(ros, solve_points=True)
    assert on.solved and price[0] - off.stat["points"][:, 0].mean() > 0.3
    assert np.abs(on.stat["points"].mean(axis=0) - price).max() < 0.25
    assert (on.stat["points"].sum(axis=1) + on.rest_points == T).all()
    for s in ("rebounds", "assists"):                            # only points and the threes inside them move
        assert on.stat[s].tobytes() == off.stat[s].tobytes()


def test_the_next_team_draws_from_the_same_stream_with_the_switch():
    ros = _roster(float((MPG * SHARE).sum()) * 1.05)
    T = np.full(2000, int(ros.team_mean_pts))
    after = []
    for on in (False, True):
        rng = np.random.default_rng(5)
        J.simulate_team(T, np.zeros(2000), ros, rng, replace(J.JointParams(), solve_points=on))
        after.append(rng.random(4))
    assert (after[0] == after[1]).all()


def test_a_full_team_is_left_as_it_was():
    ros = _roster(float((MPG * SHARE).sum()) * 0.95)
    _, off = _draw(ros)
    _, on = _draw(ros, solve_points=True)
    assert not on.solved and on.stat["points"].tobytes() == off.stat["points"].tobytes()


def test_the_stamp_carries_priced_and_drawn_points_only_with_the_switch(monkeypatch):
    ros = _roster(float((MPG * SHARE).sum()) * 1.06)
    _, d = _draw(ros, solve_points=True)
    sides = {"home": (list("abcdefghij"), ros, d)}
    monkeypatch.delenv(J.SOLVE_SWITCH, raising=False)
    assert all(len(v) == 2 for v in json.loads(J.minutes_stamp(sides)).values())
    monkeypatch.setenv(J.SOLVE_SWITCH, "on")
    rows = json.loads(J.minutes_stamp(sides)).values()
    assert all(len(v) == 5 and v[4] == 1 for v in rows)
