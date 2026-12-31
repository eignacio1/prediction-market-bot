"""W190.4: what a string's orders did comes back to it, and nothing sealed does."""
import json
import sys
from pathlib import Path

import pytest

from prediction_market_bot.decision_trees import game_board as B
from prediction_market_bot.decision_trees.game_board import record as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import fills_back as F  # noqa: E402

GAME = "26DEC30CLEBOS"


def _order(stream, n, *, arm="RIDE", side="yes", price_yes=0.40, day="2026-12-14", market="NBA_MONEYLINE", sport="nba", game=GAME, **kw):
    return {"event": "arm_order", "ok": True, "order_id": f"{stream}-{n}", "arm": arm, "side": side, "price_yes": price_yes, "stake_usd": 2.0,
            "sport": sport, "market_type": market, "band": "T2", "ticker": f"KXNBAGAME-{game}-X{n}", "ts": f"{day}T20:00:00Z",
            "placement": "rest_touch", **kw}


def _logs(tmp_path, orders, answers):
    """orders {stream: [row]}; answers {order_id: contracts taken off the book, or "executed"}."""
    for stream, rows in orders.items():
        p = tmp_path / stream / "orders.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = []
    for oid, a in answers.items():
        out.append({"event": "cancel_scheduled", "order_id": oid, "ts": "2026-12-14T20:00:00+00:00"})
        out.append({"event": "cancel_already_terminal", "order_id": oid, "order_status": "executed", "ts": "2026-12-14T20:01:00+00:00"} if a == "executed"
                   else {"event": "cancel_ok", "order_id": oid, "response": {"reduced_by": f"{a:.2f}"}, "ts": "2026-12-14T20:01:00+00:00"})
    (tmp_path / F.CANCEL_LOG).write_text("".join(json.dumps(r) + "\n" for r in out))
    return tmp_path


def _strings(*, market="NBA_MONEYLINE", sport="NBA", bid=0.40, ask=0.42):
    row = {"market_ticker": f"KXNBAGAME-{GAME}-BOS", "market_type": market, "band": "T2", "yes_bid": bid, "yes_ask": ask, "ts_utc": "2026-12-30T22:00:00Z"}
    return B.build([(row, {"our_p": 0.5, "price_as_of": "2026-12-30T21:00:00Z"})], {"sport": sport}, {"PM_GAME_BOARD": "arms"})["strings"]


def _get(strings, arm, way, side=None):
    hit = [s for s in strings if s["arm"] == arm and R.way_of(s["how"]) == way and (side is None or s["side"] == side)]
    return hit[0]


def _apply(records, strings=None, sport="NBA"):
    return R.apply([dict(s) for s in (strings or _strings())], {"sport": sport, "records": records})


@pytest.mark.parametrize("stream", F.ORDER_STREAMS[:3])
def test_a_planted_fill_changes_the_string_of_each_stream_that_sends_an_arm(tmp_path, stream):
    # ask .42 >= .5, so RIDE is NO at mid .41; FADE is YES and waits at the .40 bid
    order = _order(stream, 1, arm="FADE", side="yes", price_yes=0.40)
    before, _ = F.build(_logs(tmp_path / "a", {stream: [order]}, {order["order_id"]: 5}), tmp_path / "none")
    after, stats = F.build(_logs(tmp_path / "b", {stream: [order]}, {order["order_id"]: "executed"}), tmp_path / "none")
    s0, s1 = _get(_apply(before), "FADE", "rest"), _get(_apply(after), "FADE", "rest")
    assert (s0["fills"]["filled"], s1["fills"]["filled"]) == (0, 1) and s0["fills"]["scope"] == "demo:own_price" and stats[stream]["usable"] == 1
    assert s1["fills"]["games"] == 1 and s1["fills"]["se"] > 0 and s1["fills"]["median_s"] == 60.0 and s1["worth"] is None


def test_a_waiting_order_never_lands_on_the_string_that_pays_the_ask(tmp_path):
    orders = [_order("arm_orders", 1, arm="FADE"), _order("arm_orders", 2, arm="FADE", placement="demo_cross")]
    rows, _ = F.build(_logs(tmp_path, {"arm_orders": orders}, {"arm_orders-1": "executed", "arm_orders-2": 5}), tmp_path / "none")
    got = _apply(rows)
    assert _get(got, "FADE", "rest")["fills"]["filled"] == 1 and _get(got, "FADE", "take")["fills"]["filled"] == 0


def test_partly_filled_and_unanswered(tmp_path):
    orders = [_order("arm_orders", n) for n in (1, 2, 3)]          # $2 at .40 = 5 contracts
    rows, stats = F.build(_logs(tmp_path, {"arm_orders": orders}, {"arm_orders-1": 4, "arm_orders-2": 5}), tmp_path / "none")
    assert (rows[0]["filled"], rows[0]["orders"], rows[0]["unknown"], stats["arm_orders"]["unknown"]) == (1, 2, 1, 1)


def test_shape_and_combo_orders_are_counted_in_a_named_bucket(tmp_path):
    combo = tmp_path / "combo.jsonl"
    combo.write_text(json.dumps({"event": "rfq_created", "ts_utc": "2026-12-14T00:00:00Z"}) + "\n")
    rows, stats = F.build(_logs(tmp_path, {"props_shape_orders": [_order("props_shape_orders", 1, arm="SHAPE")]}, {}), combo)
    assert {(r["stream"], r["bucket"], r["orders"]) for r in rows if r["kind"] == "no_string"} == {("props_shape_orders", "shape", 1), ("combo", "combo", 1)}
    assert not [r for r in rows if r["kind"] == "fills"] and all(F.why_none(stats[s]).startswith("0 usable, because") for s in F.STREAMS)


def test_nothing_sealed_is_readable_from_the_output(tmp_path):
    late = _order("arm_orders", 1, day="2026-12-20", price_yes=0.37)
    prop = _order("props_arm_orders", 2, day="2026-12-02", market="NBA_PLAYER_POINTS", price_yes=0.37)
    rows, stats = F.build(_logs(tmp_path, {"arm_orders": [late], "props_arm_orders": [prop]}, {"arm_orders-1": "executed", "props_arm_orders-2": "executed"}),
                          tmp_path / "none")
    assert [r for r in rows if r["kind"] == "sealed"] == [{"kind": "sealed", "stream": "props_arm_orders", "orders": 1, "note": "0 usable, sealed"}]
    assert F.why_none(stats["props_arm_orders"]) == "0 usable, sealed"
    (line,) = [r for r in rows if r["kind"] == "fills"]
    assert line["price"] == "" and line["market"] == "NBA_MONEYLINE" and "0.37" not in json.dumps(rows)
    assert set(line) == {"kind", "sport", "market", "band", "arm", "side", "way", "price", "orders", "filled", "games", "unknown", "by_game", "secs", "streams"}


def test_the_same_logs_give_the_same_file(tmp_path):
    orders = {"arm_orders": [_order("arm_orders", n, game=f"26DEC{n:02d}AAABBB") for n in range(1, 9)]}
    _logs(tmp_path, orders, {f"arm_orders-{n}": "executed" if n % 2 else 5 for n in range(1, 9)})
    args = ["--logs", str(tmp_path), "--combo", str(tmp_path / "none")]
    for name in ("1", "2"):
        assert F.main(args + ["--out", str(tmp_path / name)]) == 0
    assert (tmp_path / "1").read_bytes() == (tmp_path / "2").read_bytes() and (tmp_path / "1").stat().st_size


def _fill(market, games, filled, *, band="T2", price=""):
    return {"kind": "fills", "sport": "NBA", "market": market, "band": band, "arm": "FADE", "side": "YES", "way": "rest", "price": price,
            "by_game": {f"NBA:{market}{g}": [1, int(g < filled)] for g in range(games)}, "secs": [60.0]}


def test_a_thin_string_leans_on_its_group_and_says_which(tmp_path):
    rows = [_fill("NBA_MONEYLINE", 1, 1), _fill("NBA_SPREAD", 200, 20)]
    thin = _get(_apply(rows), "FADE", "rest")["fills"]
    assert thin["scope"] == "demo:own" and thin["games"] == 1 and 0.1 < thin["rate"] < 0.6      # own 1 of 1, pulled to the group
    other = _get(_apply(rows, _strings(market="NBA_TOTAL")), "FADE", "rest")["fills"]
    assert other["scope"] == "demo:sport" and other["games"] == 201
    abroad = _get(_apply(rows, _strings(sport="NHL", market="NHL_MONEYLINE"), sport="NHL"), "FADE", "rest")["fills"]
    assert abroad["scope"] == "demo:all" and _get(_apply(rows), "RIDE", "rest")["fills"] is None


def test_many_orders_on_one_game_are_one_game():
    rows = [dict(_fill("NBA_MONEYLINE", 1, 0), by_game={"NBA:G": [40, 40]})]
    f = _get(_apply(rows), "FADE", "rest")["fills"]
    assert (f["orders"], f["games"]) == (40, 1) and f["se"] > 0.15


def _night(value, *, games=12, arm="FADE", through="2026-12-29"):
    return {"layer": "execution", "name": f"night:{arm}:{through}", "sport": "NBA", "market": "nba_moneyline", "band": "T2", "value": value,
            "se": 0.05, "games": games, "through": through, "source": "board_ledger", "tickers": [f"KXNBAGAME-26DEC{d:02d}AAABBB-AAA" for d in range(games)]}


def test_a_night_of_results_moves_the_take_string_and_a_replay_the_waiting_ones():
    replay = {"layer": "execution", "name": "rest_worth:over", "sport": "NBA", "market": "NBA_MONEYLINE", "band": "T2", "value": 0.02, "se": 0.01,
              "games": 300, "through": "2026-06-13", "source": "quotes"}
    one = _apply([_night(0.03), replay])
    take, rest = _get(one, "FADE", "take"), _get(one, "FADE", "rest")
    assert take["worth"]["net"] == 0.03 and take["worth"]["games"] == 12 and rest["worth"]["net"] == 0.02 and "replay" in rest["worth"]["source"]
    waiting = [s for s in one if R.way_of(s["how"]) == "rest" and s["side"]]
    assert {s["side"] for s in waiting} == {"YES", "NO"}                                        # an "over" replay: every arm's YES bid, no NO bid
    assert all((s["worth"] or {}).get("net") == (0.02 if s["side"] == "YES" else None) for s in waiting)
    two = _apply([_night(0.03), _night(-0.10, through="2026-12-30"), replay])
    assert _get(two, "FADE", "take")["worth"]["net"] == pytest.approx(-0.035) and _get(two, "FADE", "take")["worth"]["games"] == 12
    assert _get(two, "FADE", "take")["worth"]["se"] > 0 and _get(two, "FADE", "rest")["worth"] == rest["worth"]


def test_only_its_own_fields_change_and_the_frame_takes_it(tmp_path):
    before = _strings()
    after = _apply([_fill("NBA_MONEYLINE", 3, 1), _night(0.03)], before)
    strip = lambda ss: [{k: v for k, v in s.items() if k not in B.OWN["record"]} for s in ss]  # noqa: E731
    assert strip(after) == strip(before) and not [b for s in after for b in B.check(s)]
    with pytest.raises(ValueError, match="records not given"):
        R.apply(before, {"sport": "NBA"})
    row = {"market_ticker": f"KXNBAGAME-{GAME}-BOS", "market_type": "NBA_MONEYLINE", "band": "T2", "yes_bid": 0.4, "yes_ask": 0.42}
    got = B.build([(row, None)], {"sport": "NBA", "records": []}, {"PM_GAME_BOARD": "arms,record"})
    assert got["stages"] == ["arms", "record"] and not got["notes"]
