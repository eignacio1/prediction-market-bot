"""W179.6: the NFL player usage table behind PM_NFL_PLAYER_USAGE. Off is byte-identical; on, shares move rates and yards stay whole."""
import numpy as np
import pytest

from prediction_market_bot.nfl_engine import player_usage as PU
from prediction_market_bot.nfl_engine import v3_players as VP
from tests.test_nfl_v3_players import N, SEED, FakeRoster, cond, roster

MIDS = [1.0, 4.0, 7.0, 10.5, 15.0, 23.0, 40.0]
PROBS = [0.10, 0.17, 0.18, 0.17, 0.18, 0.11, 0.09]
YARDS = dict(edges=[2.5, 5.5, 8.5, 12.5, 18.5, 28.5], mids=MIDS, probs=PROBS)


def _table(week=15, out=(), team="MIN", variant="prop"):
    who = [("p_wr1_h", "TJEFFERSON", "WR", 0.30, 0.0, 16.0), ("p_wr2_h", "JJEFFERSON", "WR", 0.20, 0.0, 9.0),
           ("p_te_h", "KOSTERTAG", "TE", 0.15, 0.0, 10.0), ("p_rb_h", "ACOOK", "RB", 0.10, 0.65, 7.0),
           ("p_rb2_h", "BHALL", "RB", 0.05, 0.25, 7.0)]
    rows = [dict(pid=p, code=c, out=p in out, pos=pos, role=pos + "1", fresh=1.0, base=dict(tshare=t, cshare=k, xshare=t),
                 base_rate=dict(REC=roster().by_key[(team, c)][0]["rates"]["REC"], RSHATT=roster().by_key[(team, c)][0]["rates"]["RSHATT"]),
                 catch=0.65, ypr=ypr, ypc=4.3, starter=False) for p, c, pos, t, k, ypr in who]
    params = dict(variant=variant, scale=False, lam={variant: {k: {g: {g: v} for g in PU.SKILL} for k, v in (("tshare", 0.75), ("cshare", 0.93))}}, other={}, catch_all=0.65,
                  yards=dict(rec=YARDS, rush=YARDS))
    return dict(season=2026, week=week, params=params, teams={team: rows})


@pytest.fixture
def table(monkeypatch):
    def use(t):
        monkeypatch.setenv(PU.SWITCH, "1")
        monkeypatch.setattr(PU, "load_table", lambda season, folder=None: t)
    return use


def _arrays(r=None):
    r = r or roster()
    sl = (VP.team_slots(r, "MIN"), VP.team_slots(r, "ATL"))
    h, a, tap = VP.simulate_with_players(cond(wind_mph=5, temp_f=60, precip_mm=0), sl, N, SEED)
    return sl, h, a, tap


def _same(x, y):
    return all(np.array_equal(x[g][k], y[g][k]) for g in x for k in x[g])


def test_off_is_byte_identical(monkeypatch):
    monkeypatch.delenv(PU.SWITCH, raising=False)
    base = _arrays()
    monkeypatch.setattr(PU, "load_table", lambda *a, **k: pytest.fail("the table is read with the switch off"))
    again = _arrays()
    assert base[0] == again[0] and all(s.rec_yards is None and s.rush_yards is None for s in again[0])
    assert np.array_equal(base[1], again[1]) and _same(base[3], again[3])


def test_stale_or_missing_table_is_off(table):
    base = VP.team_slots(roster(), "MIN")
    table(_table(week=9))
    assert VP.team_slots(roster(), "MIN") == base
    table(None)
    assert VP.team_slots(roster(), "MIN") == base


def test_on_shares_follow_the_table_and_the_game_is_unchanged(table, monkeypatch):
    monkeypatch.delenv(PU.SWITCH, raising=False)
    off = _arrays()
    table(_table())
    sl, h, a, tap = _arrays()
    assert np.array_equal(h, off[1]) and np.array_equal(a, off[2])
    shares = {p["pid"]: p["rec"] for p in sl[0].players}
    assert shares["p_wr1_h"] / shares["p_te_h"] == pytest.approx(2.0, rel=1e-3)
    assert sl[1].rec_yards is None          # a team the table does not hold keeps one share for every gain


def test_yard_tilts_keep_shares_and_move_yards():
    share = [0.4, 0.4, 0.2]
    cond_ = np.array(PU.yard_tilts(share, [14.0, 8.0, None], MIDS, PROBS))
    got = (cond_ * np.array(PROBS)[:, None]).sum(0)
    assert np.allclose(got, share, atol=1e-3) and np.allclose(cond_.sum(1), 1.0)
    ypr = (cond_ * (np.array(PROBS) * np.array(MIDS))[:, None]).sum(0) / got
    assert ypr[0] > ypr[1] and ypr[0] == pytest.approx(14.0, abs=0.05) and ypr[1] == pytest.approx(8.0, abs=0.05)


def test_team_yards_equal_the_sum_of_players(table):
    table(_table())
    tap = _arrays()[3]
    pairs = ((tap["rec"], {"n": "cmp", "yds": "pyds", "td": "ptd"}), (tap["rush"], {"n": "ratt", "yds": "ryds", "td": "rtd"}))
    for book, names in pairs:
        for stat, team_key in names.items():
            assert np.array_equal(book[stat].sum(axis=1), tap["team"][team_key]), team_key          # "everyone else" included


def test_an_absent_player_is_moved_once(table):
    table(_table(out=("p_wr1_h",)))
    here = {p["pid"]: p["rec"] for p in VP.team_slots(roster(), "MIN").players}
    gone = roster()
    gone.out = {("MIN", "TJEFFERSON")}          # the availability step listed him and already moved his work
    gone.by_key.pop(("MIN", "TJEFFERSON"))
    there = {p["pid"]: p["rec"] for p in VP.team_slots(gone, "MIN").players}
    assert "p_wr1_h" not in here and "p_wr1_h" not in there
    assert there["p_wr2_h"] / there["p_te_h"] == pytest.approx(0.20 / 0.15, rel=1e-3)


def test_a_scaled_rate_stays_scaled(table):
    table(_table())
    rested = roster()
    rested.by_key[("MIN", "TJEFFERSON")][0]["rates"]["REC"] *= 0.5          # season stakes scales the roster's rates first
    full = {p["pid"]: p["rec"] for p in VP.team_slots(roster(), "MIN").players}
    half = {p["pid"]: p["rec"] for p in VP.team_slots(rested, "MIN").players}
    assert half["p_wr1_h"] / half["p_te_h"] == pytest.approx(0.5 * full["p_wr1_h"] / full["p_te_h"], rel=1e-3)
