"""W176.3: ten players and a date -> value, or a named unknown; the gap; the feed parser; the widening ladder."""
from pathlib import Path

import pytest

from prediction_market_bot.nba_engine import floor_state as fs

ROOT = Path(__file__).resolve().parent.parent
HOME, AWAY = [f"ann {c}" for c in "abcde"], [f"bob {c}" for c in "abcde"]


def _book():
    players = {str(i): {"off": 0.0, "def": 0.0, "roles": [], "poss": 500, "team": "BOS" if i < 10 else "NYK"}
               for i in range(1, 16)}
    players["1"]["off"] = 0.05          # a better scorer
    players["11"]["def"] = 0.02         # a worse defender (allows more)
    names = {f"ann {c}": [str(i)] for i, c in enumerate("abcdef", 1)}      # norm_name drops digits
    names.update({f"bob {c}": [str(i)] for i, c in enumerate("abcde", 10)})
    names["twin"] = ["7", "12"]
    zero = dict.fromkeys(fs.ROLES, 0.0)
    return dict(asof="2026-01-10", intercept=1.1, home=0.02, role_off=zero, role_def=zero, players=players, names=names,
                fives={}, net_quantiles=[i / 10 - 5 for i in range(101)])


def test_value_reads_both_sides_and_names_the_lines():
    v = fs.floor_value(_book(), HOME, AWAY)
    assert v["home_ppp100"] == pytest.approx(119.0)     # base 110 + home 2 + the scorer 5 + the weak defender 2
    assert v["away_ppp100"] == pytest.approx(110.0)
    assert v["net"] == pytest.approx(9.0) and v["total"] == pytest.approx(229.0)
    assert v["moves"] == {"net": ["winner", "spread"], "total": ["total"]}
    assert v["sample"]["five_possessions"] == [0, 0] and v["stage"]


def test_unknown_is_named_never_guessed():
    assert fs.floor_value(_book(), HOME[:4] + ["nobody"], AWAY) == {"unknown": ["nobody"]}
    assert "unknown" in fs.floor_value(_book(), HOME[:4], AWAY)
    assert fs.resolve(_book(), "twin") is None and fs.resolve(_book(), "twin", "NYK") == "12"


def test_a_book_dated_after_the_game_is_refused():
    assert "unknown" in fs.value_on(_book(), "2026-01-09", HOME, AWAY)
    assert fs.value_on(_book(), "2026-01-12", HOME, AWAY)["stale_days"] == 2


def test_gap_is_against_the_floor_of_the_last_six_minutes():
    bench = ["ann f"] + HOME[1:]
    history = [(0, HOME, AWAY), (600, bench, AWAY)]
    out = fs.gap(_book(), history, 600)
    assert out["gap"] == pytest.approx(-5.0) and out["total_gap"] == pytest.approx(-5.0)
    assert out["trail_seconds"] == fs.TRAIL_SECS
    assert "unknown" in fs.gap(_book(), history[:1], 30)


def test_game_seconds_across_periods_and_overtime():
    assert fs.game_seconds(1, "12:00") == 0 and fs.game_seconds(4, "0:00") == 2880
    assert fs.game_seconds(5, "00:02.5") == pytest.approx(3177.5)


def test_feed_lineup_changes_come_out_in_game_order():
    ev = lambda clock, team, wall: {"event_type": "lineupchange", "clock": clock, "attribution": team,
                                    "wall_clock": wall, "home_points": 1, "away_points": 2,
                                    "description": "X lineup change (A, B, C, D, E)"}
    payload = {"pbp": {"periods": [{"period_number": 2, "events": [ev("5:00", "h", 30)]},
                                   {"period_number": 1, "events": [ev("3:00", "v", 20), ev("12:00", "h", 10)]}]}}
    source, rows = fs.feed_floors(payload, "h", "v")
    assert source == "lineupchange" and [r["wall"] for r in rows] == [10, 20, 30]
    assert [r["side"] for r in rows] == ["home", "away", "home"] and rows[0]["names"] == list("ABCDE")


def test_committed_book_answers_for_real_names():
    book = fs.load_book(ROOT / "12_EXPLORATORY/nba_floor/data/book_2026-07-01.json.gz")
    out = fs.value_on(book, "2026-10-25",
                      ["Jalen Brunson", "Mikal Bridges", "OG Anunoby", "Josh Hart", "Karl-Anthony Towns"],
                      ["Derrick White", "Jaylen Brown", "Jayson Tatum", "Sam Hauser", "Neemias Queta"])
    assert "unknown" not in out, out
    assert -40 < out["net"] < 40 and 180 < out["total"] < 280 and 0 <= out["net_percentile"] <= 100


def test_widen_reports_no_ranking_when_the_sample_is_thin():
    pd = pytest.importorskip("pandas")
    from prediction_market_bot.nba_engine.situation_splits import widen
    plays = pd.DataFrame({"person_id": [1, 2], "make": [1, 0], "season": [2026, 2026], "game_id": ["g", "g"],
                          "date": ["2026-01-01", "2026-01-01"]})
    out = widen(plays, [("asked", pd.Series([True, True]))])
    assert out[0]["attempts"] == 2 and out[0]["can_rank"] is False and out[0]["rankable"] == 0


def test_feed_rotations_give_both_fives_in_game_order():
    entry = lambda clock: {"clock": clock, "home": HOME, "away": AWAY}
    payload = {"pbp": {"periods": [{"period_number": 1, "events": [], "rotations": [entry("2:32"), entry("6:57")]}]}}
    source, rows = fs.feed_floors(payload, "h", "v")
    assert source == "rotations" and [r["clock"] for r in rows] == ["6:57", "6:57", "2:32", "2:32"]
    assert [r["side"] for r in rows[:2]] == ["home", "away"] and rows[0]["names"] == HOME and rows[0]["wall"] is None
