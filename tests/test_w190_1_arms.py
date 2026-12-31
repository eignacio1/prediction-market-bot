"""W190.1: the arms on one line and the caller that lists a game (12_EXPLORATORY/board_arms_190/SPEC.md). Made-up rows, no data."""
import copy
import importlib.util
import json
from pathlib import Path

from prediction_market_bot.decision_trees import game_board as B
from prediction_market_bot.decision_trees.game_board import arms
from prediction_market_bot.quant.money import fee_rate

_spec = importlib.util.spec_from_file_location("run_game_board", Path(__file__).resolve().parents[1] / "scripts" / "run_game_board.py")
RUN = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(RUN)

T = "KXNBAPTS-26DEC28CLEBOS-BOSX1-20"
ROW = {"market_ticker": T, "market_type": "NBA_PLAYER_POINTS", "band": "T2", "yes_bid": 0.40, "yes_ask": 0.45,
       "horizon_hours_to_start": 3.0, "ts_utc": "2026-12-28T20:00:00Z"}


def _get(strings, arm, way):
    (s,) = [s for s in strings if s["arm"] == arm and str(s["how"]).startswith(way)]
    return s


def _ticker(mid, **k):
    return {**ROW, "market_ticker": "KXNBAGAME-26DEC28CLEBOS-BOS", "market_type": "NBA_MONEYLINE", "yes_bid": mid - 0.01, "yes_ask": mid + 0.01, **k}


def test_price_fee_and_edge_are_arithmetic():
    got = arms.expand(ROW, {"our_p": 0.30}, {})
    for s in got:
        if not s["can"]:
            continue
        side_ask, side_bid = (0.45, 0.40) if s["side"] == "YES" else (0.60, 0.55)
        if s["how"] == "take":
            assert s["entry"] == side_ask and s["fee"] == round(fee_rate("KXNBAPTS", side_ask), 5)
        else:
            assert side_bid <= s["entry"] < side_ask and s["how"] == f"rest@{s['entry']:g}"
        assert s["edge"] == round((0.30 if s["side"] == "YES" else 0.70) - s["entry"] - s["fee"], 4)


def test_the_model_side_is_picked_after_fees_as_measured():
    """Before fees YES and NO tie at the mid; the fee is not the same on the two prices, so the measured rule takes the cheaper fee."""
    row = {**ROW, "yes_bid": 0.20, "yes_ask": 0.30}
    s = _get(arms.expand(row, {"our_p": 0.25}, {}), "MODEL_FADE", "take")
    assert s["side"] == ("YES" if -0.05 - fee_rate("KXNBAPTS", 0.30) >= -0.05 - fee_rate("KXNBAPTS", 0.80) else "NO")
    assert "neither side clears its cost" in s["note"]


def test_the_measured_waiting_bid_only_on_its_side_and_in_time():
    got = arms.expand(ROW, None, {})
    no = _get(got, "FADE" if _get(got, "FADE", "take")["side"] == "NO" else "RIDE", "rest")
    assert (no["side"], no["entry"]) == ("NO", 0.56) and no["rest"]["cancel_min"] == 30 and "measured waiting rule" in no["note"]
    yes = _get(got, "RIDE" if no["arm"] == "FADE" else "FADE", "rest")
    assert yes["entry"] == 0.40 and "no measured rule" in yes["note"] and "may never fill" in yes["note"]
    late = arms.expand({**ROW, "horizon_hours_to_start": 0.4}, None, {})
    assert _get(late, no["arm"], "rest")["entry"] == 0.55


def test_a_one_sided_book_still_trades_and_a_locked_one_only_takes():
    empty = arms.expand(_ticker(0.5, yes_bid=0.0, yes_ask=0.06), None, {})
    assert (_get(empty, "FADE", "take")["side"], _get(empty, "FADE", "take")["entry"]) == ("YES", 0.06)
    assert _get(empty, "FADE", "rest")["entry"] == 0.01 and "no bid on this side" in _get(empty, "FADE", "rest")["note"]
    assert not _get(empty, "RIDE", "take")["can"] and _get(empty, "RIDE", "take")["why_not"] == "nothing is offered on this side"
    assert _get(empty, "RIDE", "rest")["entry"] == 0.94
    locked = arms.expand(_ticker(0.6, yes_bid=0.6, yes_ask=0.6), None, {})
    assert _get(locked, "RIDE", "take")["can"] and "locked book" in _get(locked, "RIDE", "rest")["why_not"]


def test_no_quote_a_crossed_book_and_a_parlay_say_why():
    for row in (_ticker(0.5, yes_bid=None, yes_ask=None), _ticker(0.5, yes_bid=0.7, yes_ask=0.6), {**_ticker(0.5), "legs": [1, 2]}):
        got = arms.expand(row, {"our_p": 0.5}, {})
        assert {s["arm"] for s in got} == set(B.ARMS) and not any(s["can"] for s in got) and all(s["why_not"] for s in got)
    assert "parlay" in arms.expand({**_ticker(0.5), "legs": [1, 2]}, None, {})[0]["why_not"]


def test_one_model_string_a_view_and_ids_are_unique():
    got = arms.expand(ROW, {"our_p": 0.3, "views": {"ladder": 0.6}}, {"prev_mid": {T: 0.3}})
    assert [s["view"] for s in got if s["arm"] == "MODEL_FADE"] == ["our game", "our game", "ladder", "ladder"]
    assert len({s["sid"] for s in got}) == len(got)


def test_notes_for_an_old_earlier_price_and_for_play():
    row = {**ROW, "band": "T4"}
    s = _get(arms.expand(row, None, {"prev_mid": {T: 0.2}, "prev_mid_note": {T: "earlier price is 20 h old"}}), "MOMENTUM", "take")
    assert "20 h old" in s["note"] and "in play" in s["note"]


def test_the_row_is_not_changed_and_the_compact_file_restores_exactly(tmp_path):
    other = _ticker(0.62)
    rows = {(r["market_ticker"], "T2"): r for r in (ROW, other)}
    before = copy.deepcopy(rows)
    ((_, sport, out),) = RUN.board(rows, {}, now="2026-12-28T20:00:00Z")
    assert rows == before and sport == "NBA" and out["strings"]
    packed = json.loads(json.dumps(RUN.pack(out["strings"])))
    back = [s for r in packed for s in RUN.unpack(r)]
    assert sorted(back, key=lambda s: s["sid"]) == sorted(out["strings"], key=lambda s: s["sid"])
    path, seen = tmp_path / "b.jsonl.gz", {}
    n, text = RUN.write_changed(out["strings"], seen)
    assert n == 2 and RUN.append_pass(path, text) > 0
    assert RUN.write_changed(out["strings"], seen) == (0, "") and RUN.append_pass(path, "") == 0
    moved = [{**s, "entry": 0.99} if s["sid"] == out["strings"][0]["sid"] else s for s in out["strings"]]
    n, text = RUN.write_changed(moved, seen)
    assert n == 1 and RUN.append_pass(path, text) > 0                  # a second block on the same file reads as one
    assert len(list(RUN.read_board(path))) == len(out["strings"])


def test_the_ladder_view_comes_from_the_other_lines_of_the_game():
    rows = [{"market_ticker": f"KXNBATOTAL-26DEC28CLEBOS-{k}", "yes_bid": m - 0.01, "yes_ask": m + 0.01, "ts_utc": "2026-12-28T20:00:00Z"}
            for k, m in ((220, 0.60), (225, 0.58), (230, 0.40))]
    views = RUN.ladder_views(rows)
    assert views and all(0 < p < 1 for p in views.values()) and not RUN.ladder_views(rows[:1])


def test_the_recorder_row_is_copied_to_a_registry_market_and_a_part_of_a_game_is_left_out():
    row = {"market_ticker": "K", "market_type": "moneyline", "sport": "nba", "status": "pre"}
    got = RUN.map_recorder(row)
    assert (got["market_type"], got["band"]) == ("NBA_MONEYLINE", "T3") and row["market_type"] == "moneyline"
    assert RUN.map_recorder({**row, "status": "in"})["band"] == "T4" and RUN.map_recorder({**row, "segment": "q1"}) is None


def test_the_newest_price_of_each_line_over_partial_snapshots(tmp_path):
    q = tmp_path / "prices.jsonl"
    recs = [("2026-12-28T18:00:00+00:00", "A-1", 0.3), ("2026-12-28T18:00:00+00:00", "B-1", 0.5), ("2026-12-28T21:00:00+00:00", "A-1", 0.4)]
    q.write_text("".join(json.dumps({"run_ts": t, "ticker": f"KXNBAGAME-26DEC28CLEBOS-{n}", "series_ticker": "KXNBAGAME",
                                     "yes_bid": m - 0.01, "yes_ask": m + 0.01}) + "\n" for t, n, m in recs))
    ((newest, prev, notes),) = RUN.newest_of(RUN.quote_passes([q], "T2"), 12)
    a = ("KXNBAGAME-26DEC28CLEBOS-A-1", "T2")
    assert len(newest) == 2 and round(prev[a], 2) == 0.30 and "3 h old" in notes[a[0]]
