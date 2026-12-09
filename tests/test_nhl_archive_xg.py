"""W152.3: NHL game-level xG splits (decision_trees/filters/nhl_archive_xg.py). Point-in-time is the property that matters most."""
import csv
import gzip

import pytest

from prediction_market_bot.decision_trees.filters import nhl_archive_xg as x


def games(n, start=1, gf=3.0, ga=2.0, xgf=2.5, xga=2.5, month="10"):
    """n games, one per day from day ``start`` of the month, constant per-game values."""
    return [{"game_id": f"g{month}{start + i:02d}", "date": f"2025{month}{start + i:02d}", "gf": gf, "ga": ga, "xgf": xgf, "xga": xga}
            for i in range(n)]


def test_off_by_default(monkeypatch):
    monkeypatch.delenv("PM_NHL_ARCHIVE_XG", raising=False)
    assert x.nhl_archive_xg_on() is False
    monkeypatch.setenv("PM_NHL_ARCHIVE_XG", "on")
    assert x.nhl_archive_xg_on() is True


def test_same_day_and_later_rows_are_never_prior():
    g = games(12)
    day = g[10]["date"]  # the 11th game's own date
    pri = x.prior_games(g, day)
    assert [r["game_id"] for r in pri] == [r["game_id"] for r in g[:10]]  # strictly earlier only
    assert all(r["date"] < day for r in pri)


def test_features_do_not_move_when_same_day_or_future_rows_change():
    fav, dog = games(14, gf=3.0, ga=1.0), games(14, gf=1.0, ga=3.0)
    day = fav[12]["date"]
    base = x.split_leaves(day, fav, dog, {s: (-0.5, 0.5) for s in x.SPLIT_NAMES})
    base_feat = x.team_features(x.prior_games(fav, day))
    # poison the same-day row and every later row with absurd values: nothing about the game's features may change
    poisoned = [dict(r) for r in fav]
    for r in poisoned:
        if r["date"] >= day:
            r.update(gf=99.0, ga=0.0, xgf=0.0, xga=99.0)
    assert x.team_features(x.prior_games(poisoned, day)) == base_feat
    assert x.split_leaves(day, poisoned, dog, {s: (-0.5, 0.5) for s in x.SPLIT_NAMES}) == base


def test_min_prior_gives_unknown_never_imputed():
    fav, dog = games(9), games(20)
    day = "20251101"
    assert x.team_features(x.prior_games(fav, day)) is None  # 9 prior < MIN_PRIOR
    out = x.split_leaves(day, fav, dog, {s: (-0.5, 0.5) for s in x.SPLIT_NAMES})
    assert set(out.values()) == {"unknown"}
    assert x.team_features(x.prior_games(games(10), day))["n_prior"] == 10


def test_luck_arithmetic_and_window():
    # 25 games: first 5 wildly different, last 20 constant: luck must read only the last 20 prior games
    old = games(5, gf=9.0, ga=0.0, xgf=0.0, xga=9.0)
    rec = games(20, start=6, gf=3.0, ga=2.0, xgf=2.0, xga=2.5)
    f = x.team_features(x.prior_games(old + rec, "20251101"))
    assert f["luck"] == pytest.approx((3.0 - 2.0) - (2.0 - 2.5))  # 1.0 - (-0.5) = 1.5 goals per game
    assert f["n_prior"] == 25


def test_trend_is_short_share_minus_long_share():
    a = games(15, xgf=2.0, xga=3.0)            # share 0.4
    b = games(5, start=16, xgf=3.0, xga=2.0)    # share 0.6 over the last 5
    f = x.team_features(x.prior_games(a + b, "20251101"))
    long_share = (15 * 2.0 + 5 * 3.0) / (20 * 5.0)
    assert f["trend"] == pytest.approx(0.6 - long_share)
    assert f["trend"] > 0


def test_gap_is_favourite_minus_underdog_and_leaf_orientation():
    fav = {"luck": 1.0, "trend": 0.10, "n_prior": 20}
    dog = {"luck": -0.5, "trend": -0.05, "n_prior": 20}
    g = x.game_gaps(fav, dog)
    assert g == {"xg_luck@side": pytest.approx(1.5), "xg_trend@side": pytest.approx(0.15)}
    cuts = (-0.4, 0.4)
    assert x.leaf("xg_luck@side", 1.5, cuts) == "fav_luckier"
    assert x.leaf("xg_luck@side", 0.0, cuts) == "even"
    assert x.leaf("xg_luck@side", -1.0, cuts) == "dog_luckier"
    assert x.leaf("xg_trend@side", 0.15, (-0.03, 0.03)) == "fav_rising"
    assert x.leaf("xg_trend@side", -0.15, (-0.03, 0.03)) == "dog_rising"
    assert x.leaf("xg_trend@side", 0.15, None) == "unknown"
    assert x.leaf("xg_trend@side", None, (-0.03, 0.03)) == "unknown"
    assert x.game_gaps(None, dog) is None


def test_fit_cuts_matches_numpy_percentiles():
    np = pytest.importorskip("numpy")
    v = [0.3, -1.2, 0.8, 2.2, -0.1, 0.0, 1.4, -0.7, 0.5, 0.9]
    assert x.fit_cuts(v) == pytest.approx(tuple(np.quantile(v, [1 / 3, 2 / 3])))


def test_assert_pit():
    x.assert_pit("20251009", "20251010")
    with pytest.raises(x.PITViolation):
        x.assert_pit("20251010", "20251010")
    with pytest.raises(x.PITViolation):
        x.assert_pit("20251011", "20251010")


def test_load_table_keeps_5on5_only(tmp_path):
    p = tmp_path / "t.csv.gz"
    cols = ["game_id", "date", "team", "opp", "ha", "situation", "goalsFor", "goalsAgainst", "xGoalsFor", "xGoalsAgainst"]
    with gzip.open(p, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        w.writerow(["1", "20251002", "ANA", "SEA", "HOME", "all", 4, 3, 3.1, 2.9])
        w.writerow(["1", "20251002", "ANA", "SEA", "HOME", "5on5", 2, 2, 2.0, 2.2])
        w.writerow(["2", "20251001", "ANA", "SEA", "AWAY", "5on5", 1, 0, 1.5, 1.0])
    t = x.load_table(str(p))
    assert [r["game_id"] for r in t["ANA"]] == ["2", "1"]  # sorted by date, 5on5 only
    assert t["ANA"][1]["gf"] == 2.0 and t["ANA"][1]["xga"] == 2.2


# ---- the committed 2025-26 table (12_EXPLORATORY/archive_nhl_xg/xg_team_games_2025-26.csv.gz, Muse @ feab5346, MoneyPuck)
import os  # noqa: E402

_TABLE = os.path.join(os.path.dirname(__file__), "..", "12_EXPLORATORY", "archive_nhl_xg", "xg_team_games_2025-26.csv.gz")
needs_table = pytest.mark.skipif(not os.path.exists(_TABLE), reason="committed table not present")


@needs_table
def test_committed_table_is_complete_and_mirrored():
    t = x.load_table(_TABLE)
    assert len(t) == 32
    assert all(len(v) == 82 for v in t.values())  # 82 regular-season games per team, 5on5 slice
    by_game = {}
    for team, rows in t.items():
        for r in rows:
            by_game.setdefault(r["game_id"], []).append((team, r))
    assert all(len(v) == 2 for v in by_game.values())  # every game appears once per team
    for (ta, ra), (tb, rb) in by_game.values():
        assert ra["opp"] == tb and rb["opp"] == ta and ra["date"] == rb["date"]
        assert ra["gf"] == rb["ga"] and ra["ga"] == rb["gf"]          # one team's goals for are the other's against
        assert ra["xgf"] == pytest.approx(rb["xga"], abs=1e-9)
        assert {ra["ha"], rb["ha"]} == {"HOME", "AWAY"}


@needs_table
def test_real_table_features_use_only_earlier_dates():
    t = x.load_table(_TABLE)
    team = "BOS"
    rows = t[team]
    for k in (12, 30, 55, 80):
        day = rows[k]["date"]
        full = x.team_features(x.prior_games(rows, day))
        trunc = x.team_features([r for r in rows if r["date"] < day])
        assert full == trunc
        assert full["n_prior"] == k  # this game's own row and everything after are excluded
