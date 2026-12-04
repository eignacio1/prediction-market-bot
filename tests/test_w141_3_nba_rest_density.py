"""W141.3 -- NBA rest / density split S6 (EXP-NBADEPTH-002): leaf grammar, point in time, never raises, cannot move an arm."""
from datetime import datetime, timedelta, timezone

import pytest

from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.decision_trees.filters import nba_depth as nd

UTC = timezone.utc


def _g(day, h, a, hour=0):
    tip = datetime(2026, 11, day, hour, 0, tzinfo=UTC)
    return tip, f"2026-11-{day:02d}"


def _idx(games):
    """games: [(day, home, away)] -> the index shape rest_leaves consumes."""
    by_team, pair = {}, {}
    for day, h, a in games:
        e = _g(day, h, a, 23)
        for t in (h, a):
            by_team.setdefault(t, []).append(e)
        pair.setdefault((h, a), []).append(e)
    for v in list(by_team.values()) + list(pair.values()):
        v.sort()
    return {"by_team": by_team, "pair": pair}


TS = datetime(2026, 11, 10, 12, 0, tzinfo=UTC)


def test_rest_leaves_grammar():
    # game under test: BOS home v NYK away on the 10th. BOS played the 9th (b2b); NYK last played the 7th (2 days rest).
    idx = _idx([(7, "NYK", "MIA"), (9, "BOS", "CHI"), (10, "BOS", "NYK")])
    assert nd.rest_leaves("BOS", "NYK", TS, idx)["rest@side"] == "home_b2b_only"
    idx = _idx([(9, "CHI", "NYK"), (7, "BOS", "MIA"), (10, "BOS", "NYK")])
    assert nd.rest_leaves("BOS", "NYK", TS, idx)["rest@side"] == "away_b2b_only"
    idx = _idx([(9, "CHI", "NYK"), (9, "BOS", "MIA"), (10, "BOS", "NYK")])
    assert nd.rest_leaves("BOS", "NYK", TS, idx)["rest@side"] == "both_b2b"
    idx = _idx([(7, "CHI", "NYK"), (6, "BOS", "MIA"), (10, "BOS", "NYK")])
    assert nd.rest_leaves("BOS", "NYK", TS, idx)["rest@side"] == "neither_b2b"


def test_density_is_three_in_four_not_two():
    # BOS: 8th and 9th then 10th = 3 in 3 nights -> dense. NYK: only the 9th -> not dense.
    idx = _idx([(8, "BOS", "A"), (9, "BOS", "B"), (9, "NYK", "C"), (10, "BOS", "NYK")])
    assert nd.rest_leaves("BOS", "NYK", TS, idx)["density@total"] == "home_dense"
    idx = _idx([(8, "BOS", "A"), (9, "BOS", "B"), (7, "NYK", "C"), (9, "NYK", "D"), (10, "BOS", "NYK")])
    assert nd.rest_leaves("BOS", "NYK", TS, idx)["density@total"] == "both_dense"
    idx = _idx([(9, "BOS", "A"), (10, "BOS", "NYK")])
    assert nd.rest_leaves("BOS", "NYK", TS, idx)["density@total"] == "normal_density"   # b2b alone is not density
    idx = _idx([(5, "BOS", "A"), (6, "NYK", "B"), (10, "BOS", "NYK")])                    # 4+ days back is outside the window
    assert nd.rest_leaves("BOS", "NYK", TS, idx)["density@total"] == "normal_density"


def test_season_opener_is_unknown_rest_not_a_guess():
    idx = _idx([(10, "BOS", "NYK")])
    out = nd.rest_leaves("BOS", "NYK", TS, idx)
    assert out["rest@side"] == "unknown" and out["density@total"] == "normal_density"


def test_unknown_game_or_missing_inputs_never_raise():
    idx = _idx([(9, "BOS", "A"), (10, "BOS", "NYK")])
    assert nd.rest_leaves("NYK", "BOS", TS, idx) == {"rest@side": "unknown", "density@total": "unknown"}   # wrong orientation
    assert nd.rest_leaves("BOS", "NYK", None, idx) == {"rest@side": "unknown", "density@total": "unknown"}
    assert nd.rest_leaves("BOS", "NYK", "not a time", idx) == {"rest@side": "unknown", "density@total": "unknown"}


def test_only_earlier_games_count_and_later_game_is_never_read():
    # a game on the 11th (after the one under test) must not change the 10th's leaves
    a = _idx([(9, "BOS", "A"), (10, "BOS", "NYK")])
    b = _idx([(9, "BOS", "A"), (10, "BOS", "NYK"), (11, "BOS", "Z"), (11, "NYK", "Y")])
    assert nd.rest_leaves("BOS", "NYK", TS, a) == nd.rest_leaves("BOS", "NYK", TS, b)


def test_row_picks_the_meeting_it_is_about():
    # same ordered pair twice: a row logged after game 1 ended is about game 2
    idx = _idx([(2, "BOS", "NYK"), (3, "NYK", "X"), (20, "BOS", "NYK"), (19, "BOS", "Y")])
    ts_after_first = datetime(2026, 11, 3, 12, 0, tzinfo=UTC)
    tip, d = nd.schedule_game(idx, "BOS", "NYK", ts_after_first)
    assert d == "2026-11-20"
    assert nd.rest_leaves("BOS", "NYK", ts_after_first, idx)["rest@side"] == "home_b2b_only"   # BOS played the 19th; NYK last played the 3rd
    tip1, d1 = nd.schedule_game(idx, "BOS", "NYK", datetime(2026, 11, 2, 20, 0, tzinfo=UTC))
    assert d1 == "2026-11-02"


def test_vendored_schedule_end_to_end_and_shares():
    """Real file: every game maps to a leaf; unknown only for openers; leaf names are exactly the registered set."""
    from prediction_market_bot.c1_signal_ingestion import nba_static_schedule as ss
    from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code

    d = ss.load()
    seen_r, seen_d, unk = set(), set(), 0
    for date_et, home, away, tip in d["games"]:
        out = nd.rest_leaves(kalshi_code(home), kalshi_code(away), ss._utc(tip) - timedelta(hours=1))
        seen_r.add(out["rest@side"])
        seen_d.add(out["density@total"])
        unk += out["rest@side"] == "unknown"
    assert seen_r <= set(nd.LEAVES_REST) | {"unknown"} and seen_d <= set(nd.LEAVES_DENSITY)
    assert unk == 16 and len(d["games"]) == 1226          # the 30 openers; shares in 12_EXPLORATORY/nba_rest_density/leaf_shares.json


def test_depth_filters_adds_s6_and_leaves_s1_s5_untouched():
    from tests.test_nba_depth import _prof  # same synthetic profile
    p = _prof()
    f = nd.depth_filters("T5", "T0", p, row_season=2026, ts_utc="2026-11-10T12:00:00Z")
    assert set(nd.S6_NAMES) <= set(f) and set(f) == set(nd.SPLIT_NAMES)
    base = {k: v for k, v in f.items() if k not in nd.S6_NAMES}
    assert base == {k: v for k, v in nd.depth_filters("T5", "T0", p, row_season=2026).items() if k not in nd.S6_NAMES}


def test_s6_cannot_move_an_arm():
    """The shipped nba_depth_v2.json has no S6 entry, so adding the S6 leaves changes neither the kept arm nor the logged list."""
    ds = lm.DepthSplits.load()
    assert not any(s["filter"] in nd.S6_NAMES for s in ds.doc["splits"])
    depth = {"pace_prod@total": "high", "net_rating@side": "home_edge", "shotzone_matchup@side": "neutral", "home_road_gap@side": "away_edge"}
    s6 = {"rest@side": "away_b2b_only", "density@total": "both_dense"}
    for mt in ("NBA_SPREAD", "NBA_MONEYLINE", "NBA_GAME_TOTAL", "NBA_TEAM_TOTAL"):
        for band in ("T1", "T2", "T3"):
            assert ds.lookup(mt, band, depth) == ds.lookup(mt, band, {**depth, **s6})
