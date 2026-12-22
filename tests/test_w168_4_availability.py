"""W168.4: NBA playing-probability input and NFL measured-share redistribution. Both are challengers; defaults are unchanged."""
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from prediction_market_bot.nba_engine import availability as AV
from prediction_market_bot.nfl_engine import player_layer as PL
from prediction_market_bot.nba_engine.joint import STATS, JointRoster

LAM = {k: 0.5 for k in ("min",) + STATS}
TIP = datetime(2026, 11, 10, 23, 0, tzinfo=timezone.utc)


def _snap(at="2026-11-10T21:00:00Z"):
    return {"game_id": "MIL@NYK-2026-11-10", "snapshot_at_utc": at, "home_status": "Confirmed", "away_status": "Expected",
            "home_starters": ["Home One"], "away_starters": ["Away One"],
            "out_list": {"home": ["Home Two, left ankle, sprain"], "away": []},
            "day_to_day": {"home": [], "away": ["Away Two, knee"]},
            "late_scratches": ["1:59 PM ET - Away One (MIL) ruled out (wrist) - report"]}


def _roster():
    return JointRoster(("A", "B", "C"), [30.0, 20.0, 10.0], {s: [20.0, 10.0, 5.0] for s in STATS}, 114.0)


def test_statuses_and_probabilities():
    home, away = AV.statuses(_snap(), "home", TIP), AV.statuses(_snap(), "away", TIP)
    assert home == {"Home One": "confirmed", "Home Two": "out"}
    assert away == {"Away One": "out", "Away Two": "day_to_day"}          # the late scratch beats "Expected"
    rates = {"projected": 0.9, "day_to_day": 0.6}
    assert [AV.play_probability(s, rates) for s in ("out", "confirmed", "projected", "day_to_day", None)] == [0.0, 1.0, 0.9, 0.6, None]


def test_point_in_time():
    late = _snap("2026-11-10T23:00:00Z")
    assert AV.latest_before([late, _snap()], "MIL@NYK-2026-11-10", TIP)["snapshot_at_utc"] == "2026-11-10T21:00:00Z"
    assert AV.latest_before([late], "MIL@NYK-2026-11-10", TIP) is None
    with pytest.raises(AV.LeakError):
        AV.statuses(late, "home", TIP)


def test_default_is_unchanged_and_out_volume_moves_by_share():
    r = _roster()
    assert AV.apply(r, [0.0, None, None], LAM) is r
    got = AV.apply(r, [0.0, None, None], LAM, AV.VERSION)
    assert got.mpg[0] < 1e-3 and got.mu["points"][0] < 1e-3
    assert got.mpg[1:] == pytest.approx([20 + 10, 10 + 5])                # 0.5 * 30 split 2:1
    part = AV.apply(r, [0.5, None, None], LAM, AV.VERSION, [0.5, 1.0, 1.0])
    assert part.mpg[0] == 30.0 and part.mpg[1] == pytest.approx(20 + 0.5 * 0.5 * 0.5 * 30 * 2 / 3)
    with pytest.raises(KeyError):
        AV.apply(r, [None] * 3, LAM, "nope")


def _nfl_roster():
    def rec(pid, name, targets, carries):
        usage = {k: 0.0 for k in PL.USAGE}
        usage.update(targets=targets, carries=carries, receptions=targets * 0.6, receiving_yards=targets * 8)
        return dict(pid=pid, name=name, pos="WR", n=10, last=(2026, 10), missed=0, usage=usage, rates={s: 1.0 for s in PL.STATS})

    ro = PL.Roster.__new__(PL.Roster)
    ro.layer, ro.now_idx, ro.out = None, 2026 * 18 + 10, set()
    ro.by_key = {("DET", "AONE"): [rec("a", "Al One", 10.0, 0.0)], ("DET", "BTWO"): [rec("b", "Bo Two", 6.0, 0.0)],
                 ("DET", "CTHREE"): [rec("c", "Cy Three", 2.0, 0.0)]}
    return ro


def test_nfl_measured_share_is_a_version_and_the_default_stays():
    ro = _nfl_roster()
    assert PL.AVAILABILITY_VERSION != PL.SHARE_VERSION
    new, _ = PL.apply_inactives(ro, {"DET": ["Al One"]}, PL.SHARE_VERSION)
    lam = PL.SHARE_LAMBDA["targets"]["WR"]["WR"]
    got = [new.by_key[("DET", c)][0]["rates"]["REC"] - 1.0 for c in ("BTWO", "CTHREE")]
    assert got == pytest.approx([0.75 * lam * 10 * 0.6, 0.25 * lam * 10 * 0.6])   # by own share, his own catch rate
    assert new.out_unpriced and ro.by_key[("DET", "BTWO")][0]["rates"]["REC"] == 1.0
    layer = SimpleNamespace(enabled=lambda s: True)
    leg = SimpleNamespace(stat="REC", player="DETAONE1", ticker="x", yes=True, lo=3)
    board = SimpleNamespace(t=PL.np.array([44.0]), m=PL.np.array([3.0]))
    assert PL.PlayerPricer(layer, new).leg_prob(leg, board, "DET", "CHI", lambda t: t) == (None, "player_listed_out_settles_fair")
