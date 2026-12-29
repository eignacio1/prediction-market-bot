"""W185.1 / EXP-NBAREST-001: the declared resting NO. No network, no order."""
import importlib.util
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.decision_trees import logging_switches as LS
from prediction_market_bot.decision_trees.arm_costs import resting as R

ROOT = Path(__file__).resolve().parent.parent


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RUN = _load("w185_props_run", "run_nba_engine_props_shadow.py")
NOW = datetime(2027, 1, 5, 19, 40, tzinfo=timezone.utc)
TIP = datetime(2027, 1, 6, 0, 0, tzinfo=timezone.utc)     # 4h21m after the 19:39 minute
EVENT = "KXNBAPTS-27JAN05NOPGSW"


def test_due_is_one_run():
    assert R.due(TIP, NOW)
    assert not R.due(TIP, NOW - timedelta(hours=1))      # 5h21m out
    assert not R.due(TIP, NOW + timedelta(hours=1))      # 3h21m out
    assert sum(R.due(TIP, NOW + timedelta(hours=h)) for h in range(-12, 12)) == 1


def test_strike_and_offer():
    ms = [{"floor_strike": s} for s in (9.5, 14.5, 19.5)]
    assert R.pick_strike(ms, 16)["floor_strike"] == 14.5
    assert R.pick_strike(ms, 12.5)["floor_strike"] == 9.5      # tie takes the lower
    assert R.offer(.40, .44) == .57
    assert R.offer(.40, .41) is None and R.offer(0, .10) is None and R.offer(None, .5) is None


class FC:
    tips = {("2027-01-05", frozenset(("GSW", "NOP"))): TIP}

    def kickoff_for_event(self, ev):
        return (TIP, "static_schedule_snapshot")

    def forecast(self, ticker, as_of):
        raise RuntimeError("no price")


def _market(player, code, strike, bid, ask, series="KXNBAPTS"):
    return {"ticker": f"{series}-27JAN05NOPGSW-{code}-{int(strike + .5)}", "floor_strike": strike, "yes_sub_title": f"{player}: {int(strike + .5)}+",
            "yes_bid_dollars": str(bid), "yes_ask_dollars": str(ask), "yes_bid_size_fp": "10", "_quote_server_date": "Tue, 05 Jan 2027 19:40:05 GMT"}


def _declare(tmp_path, markets, now=NOW):
    row = {"min": 30, "points": 16.0, "rebounds": 5.0, "assists": 4.0, "threes": 2.0}
    pl = {("GSW", "Stephen Curry"): [(f"2026-12-0{i}", row) for i in (1, 2, 3)], ("GSW", "Few Games"): [("2026-12-01", row)]}
    asked = []

    def list_markets(series):
        asked.append(series)
        return True, [m for m in markets if m["ticker"].startswith(series + "-")]
    out = RUN.declare_resting(fc=FC(), pl=pl, list_markets=list_markets, ledger_dir=tmp_path, run_id="r", now=now, sha="abc")
    return out, asked


def test_one_order_a_player_and_stat_never_a_second(tmp_path):
    markets = [_market("Stephen Curry", "GSWSCURRY30", s, .40, .44) for s in (9.5, 14.5, 19.5)]
    markets.append(_market("Few Games", "GSWFGAMES1", 14.5, .40, .44))
    out, _ = _declare(tmp_path, markets)
    assert out["declared"] == 1 and out["fewer_than_3_games"] == 1
    again, _ = _declare(tmp_path, markets)
    assert again["declared"] == 0 and again["already_declared"] == 1
    rows = [json.loads(x) for x in (tmp_path / "orders.jsonl").read_text().splitlines()]
    assert len(rows) == 1
    o = rows[0]
    assert (o["strike"], o["price"], o["side"], o["judged"], o["orders"], o["kelly_fraction"], o["our_p_yes"]) == (15.0, .57, "NO", True, False, 0, None)
    assert o["place_ts"] == "2027-01-05T19:40:05+00:00" and o["cancel_ts"] == "2027-01-05T23:30:00+00:00"
    assert o["rule_version"] == R.rule_version() and o["book_yes_bid_size"] == 10.0


def test_the_nearest_strike_is_chosen_before_the_book(tmp_path):
    markets = [_market("Stephen Curry", "GSWSCURRY30", 14.5, .40, .41), _market("Stephen Curry", "GSWSCURRY30", 19.5, .20, .30)]
    out, _ = _declare(tmp_path, markets)
    assert out["declared"] == 0 and out["book_test_failed"] == 1
    assert not (tmp_path / "orders.jsonl").exists()


def test_rebounds_are_declared_and_not_judged(tmp_path):
    out, _ = _declare(tmp_path, [_market("Stephen Curry", "GSWSCURRY30", 4.5, .40, .44, "KXNBAREB")])
    assert out["declared"] == 1 and out["declared_judged"] == 0


def test_no_game_due_lists_nothing(tmp_path):
    out, asked = _declare(tmp_path, [], now=NOW + timedelta(hours=1))
    assert out == {"no_game_due": 1} and asked == []


def test_switch_reaches_the_props_run_and_defaults_off(tmp_path, monkeypatch):
    assert "PM_RESTING_ARM" in LS.LOGGING_KEYS
    monkeypatch.delenv("PM_RESTING_ARM", raising=False)
    assert not R.enabled()


class _Leg:
    sport, kind = "nba", "player"


def test_board_row_carries_the_answer_only_when_on(monkeypatch):
    row = {"yes_bid": .40, "yes_ask": .44, "band": "T2", "market_type": "NBA_PLAYER_POINTS", "horizon_hours_to_start": 4.3}
    monkeypatch.delenv("PM_RESTING_ARM", raising=False)
    off = C.prop_decision(row, _Leg(), .5)
    assert "resting" not in off
    monkeypatch.setenv("PM_RESTING_ARM", "on")
    on = C.prop_decision(row, _Leg(), .5)
    assert on.pop("resting")["price"] == .57
    assert on == off
    assert "resting" not in C.prop_decision({**row, "band": "T3"}, _Leg(), .5)


def test_hourly_run_off_writes_nothing_new_and_leaves_exp047_byte_identical(tmp_path, monkeypatch):
    base = _load("w185_fixture", "../tests/test_nba_engine_props_shadow.py")
    now = datetime(2026, 11, 9, 18, 40, tzinfo=timezone.utc)
    tip = datetime(2026, 11, 9, 23, 0, tzinfo=timezone.utc)
    market = {"ticker": "KXNBAPTS-26NOV09NOPGSW-GSWGCURRYA30-18", "event_ticker": "KXNBAPTS-26NOV09NOPGSW", "floor_strike": 17.5,
              "yes_sub_title": "GuyA CurryA: 18+", "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.44"}

    class Adapter:
        def list_series_markets_raw(self, series):
            return True, [dict(market)] if series == "KXNBAPTS" else []

    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / "box.json").write_text(json.dumps(base._store()))
    monkeypatch.setattr(RUN, "make_adapter", Adapter)
    monkeypatch.setattr(RUN, "load_tips", lambda p: {("2026-11-09", frozenset(("NOP", "GSW"))): tip})
    monkeypatch.setattr(RUN, "code_sha", lambda: "x")
    monkeypatch.setattr(LS, "load_logging_switches", lambda *a, **k: {})
    for k in ("PM_PROPS_C2", "PM_PROPS_SHRUNK", "PM_PROPS_PAM5"):
        monkeypatch.setenv(k, "off")
    for k in ("PM_PROPS_C1", "PM_NBA_PROPS_V2", "PM_RESTING_ARM"):
        monkeypatch.delenv(k, raising=False)

    from prediction_market_bot.decision_trees import shadow_route

    def run(name):
        shadow_route._SEEN.clear()       # one process per run on the box; here both runs share the price memory
        d = tmp_path / name / "PREGAME_SHADOW_EXP047"
        assert RUN.main(["--raw", str(tmp_path / "raw"), "--ledger-dir", str(d), "--no-refresh", "--now", now.isoformat()]) == 0
        return {p.name: p.read_bytes() for p in d.iterdir()}, d.parent / "PREGAME_SHADOW_NBAREST" / "orders.jsonl"

    off, off_orders = run("off")
    assert off and not off_orders.parent.exists()
    monkeypatch.setenv("PM_RESTING_ARM", "on")
    on, on_orders = run("on")
    assert on == off
    assert len(on_orders.read_text().splitlines()) == 1


# ---- the morning-after scorer (scripts/resting_forward.py)

SCORE = _load("w185_resting_forward", "resting_forward.py")
PLACED = datetime(2027, 1, 5, 19, 40, 5, tzinfo=timezone.utc)
PULL = datetime(2027, 1, 5, 23, 30, tzinfo=timezone.utc)
MORNING = datetime(2027, 1, 6, 15, 0, tzinfo=timezone.utc)


def _candle(t, high):
    return {"end_period_ts": int(t.timestamp()), "price": {"high_dollars": str(high)}}


def _box(tmp_path, days=()):
    raw = tmp_path / "raw"
    raw.mkdir(exist_ok=True)
    keys = ["minutes", "points", "rebounds", "assists", "threePointFieldGoalsMade-threePointFieldGoalsAttempted"]

    def game(date):
        team = lambda c, who: {"team": {"abbreviation": c}, "statistics": [{"keys": keys, "athletes": [
            {"athlete": {"displayName": who}, "stats": ["30", "10", "5", "4", "2-5"]}]}]}
        return {"date": date, "box": {"players": [team("GS", "Stephen Curry"), team("NO", "Other Guy")]},
                "hdr": ["GS:home:110", "NO:away:100"]}
    (raw / "box.json").write_text(json.dumps({str(i): game(d) for i, d in enumerate(days)}))
    return SCORE.Box(raw)


def _order(tmp_path, ticker="KXNBAPTS-27JAN05NOPGSW-GSWSCURRY30-15", player="Stephen Curry", stat="points", strike=15.0, price=.57, **kw):
    o = dict(ticker=ticker, event_ticker=EVENT, game_date="2027-01-05", player=player, stat=stat, strike=strike,
             judged=stat in R.JUDGED, price=price, rule_version="v", ts_utc=PLACED.isoformat(), place_ts=PLACED.isoformat(),
             cancel_ts=PULL.isoformat(), tip_utc=TIP.isoformat())
    o.update(kw)
    SCORE.append(tmp_path / "orders.jsonl", o)
    return o


def _fetch(candles, settle="0.0000"):
    def fetch(path):
        if path.startswith("/markets/candlesticks?"):
            return {"markets": [{"market_ticker": t, "candlesticks": c} for t, c in candles.items() if t in path]}
        if "candlesticks" in path:
            return None
        if settle is None:
            return {"market": {"result": ""}}
        return {"market": {"settlement_value_dollars": settle}}
    return fetch


def _score(tmp_path, fetch, box=None, now=MORNING, inj=None):
    counts = SCORE.score(fetch=fetch, box=box or _box(tmp_path), ledger_dir=tmp_path, inj_dir=inj or tmp_path / "inj", now=now)
    return counts, SCORE.rows(tmp_path / "fills.jsonl")


def test_a_fill_is_a_print_strictly_through_never_a_touch(tmp_path):
    a = _order(tmp_path)
    b = _order(tmp_path, ticker="KXNBAREB-X", stat="rebounds")
    later = PLACED + timedelta(hours=1)
    _, fills = _score(tmp_path, _fetch({a["ticker"]: [_candle(later, .44)], b["ticker"]: [_candle(later, .43)]}))
    got = {f["stat"]: f for f in fills}
    assert (got["points"]["filled"], got["points"]["touched"], got["points"]["worth"]) == (True, True, .43)
    assert (got["rebounds"]["filled"], got["rebounds"]["touched"], got["rebounds"]["worth"]) == (False, True, 0.0)


def test_only_trades_between_placement_and_pull_count(tmp_path):
    o = _order(tmp_path)
    straddles = _candle(PLACED.replace(second=0) + timedelta(minutes=1), .90)     # began before we were in line
    after_pull = _candle(PULL + timedelta(minutes=1), .90)
    _, fills = _score(tmp_path, _fetch({o["ticker"]: [straddles, after_pull, {"end_period_ts": int(PULL.timestamp()), "price": {}}]}))
    assert (fills[0]["filled"], fills[0]["touched"], fills[0]["worth"]) == (False, False, 0.0)


def test_nothing_is_inferred_when_candles_or_settlement_are_missing(tmp_path):
    o = _order(tmp_path)
    counts, fills = _score(tmp_path, _fetch({}))
    assert counts["no_candles"] == 1 and not fills
    counts, fills = _score(tmp_path, _fetch({o["ticker"]: [_candle(PLACED + timedelta(hours=1), .9)]}, settle=None))
    assert counts["not_settled"] == 1 and not fills and not (tmp_path / "nights.jsonl").exists()
    counts, fills = _score(tmp_path, _fetch({o["ticker"]: [_candle(PLACED + timedelta(hours=1), .9)]}))
    assert counts["scored"] == 1 and len(fills) == 1 and counts["nights_written"] == 1
    again, fills = _score(tmp_path, _fetch({}))
    assert again["due"] == 0 and len(fills) == 1 and len(SCORE.rows(tmp_path / "nights.jsonl")) == 1


def test_an_order_not_written_before_the_game_is_never_scored(tmp_path):
    _order(tmp_path, ts_utc=(TIP + timedelta(minutes=1)).isoformat())
    counts, fills = _score(tmp_path, _fetch({}))
    assert counts["due"] == 0 and not fills
    _order(tmp_path, stat="threes")
    counts, _ = _score(tmp_path, _fetch({}), now=PULL)                            # not pulled long enough ago
    assert counts["due"] == 0


def test_a_postponed_game_is_void_and_a_stale_box_voids_nothing(tmp_path):
    _order(tmp_path)
    counts, _ = _score(tmp_path, _fetch({}), box=_box(tmp_path, ["2027-01-04"]))
    assert counts["void"] == 0
    counts, fills = _score(tmp_path, _fetch({}), box=_box(tmp_path, ["2027-01-06"]))
    assert counts["void"] == 1 and fills[0]["void"] is True
    assert SCORE.record(tmp_path)["pooled"]["orders"] == 0


def test_the_box_is_checked_against_the_settlement(tmp_path):
    o = _order(tmp_path)
    _, fills = _score(tmp_path, _fetch({o["ticker"]: [_candle(PLACED + timedelta(hours=1), .9)]}, settle="1.0000"),
                      box=_box(tmp_path, ["2027-01-05"]))
    assert fills[0]["box_value"] == 10.0 and fills[0]["box_mismatch"] is True and fills[0]["worth"] == -.57


def test_pulled_at_the_first_report_change_is_reported_not_judged(tmp_path):
    o = _order(tmp_path)
    inj = tmp_path / "inj"
    inj.mkdir()
    name = SCORE.norm_name("Stephen Curry")
    (inj / "inj_2027-01-05_1430.json").write_text(json.dumps({}))                  # 19:30Z, the latest report at placement
    (inj / "inj_2027-01-05_1600.json").write_text(json.dumps({name: "Out"}))       # 21:00Z
    candles = {o["ticker"]: [_candle(datetime(2027, 1, 5, 22, 0, tzinfo=timezone.utc), .9)]}
    _, fills = _score(tmp_path, _fetch(candles), box=_box(tmp_path, ["2027-01-04"]), inj=inj)
    assert fills[0]["worth"] == .43 and fills[0]["worth_news"] == 0.0
    out = SCORE.record(tmp_path)
    assert out["pooled"]["net"] == .43 and out["pulled_at_news_not_judged"]["net"] == 0.0
    assert out["verdict"] == "not at the judged number"
    assert out["arms"]["points"]["REST"]["orders"] == 1 and out["arms"]["threes"]["REST"]["orders"] == 0


def test_later_nights_never_move_the_verdict(tmp_path):
    day = datetime(2027, 1, 1)
    for i in range(SCORE.JUDGED_NIGHTS + 3):
        d = str((day + timedelta(days=i)).date())
        worth = (.02 + .001 * (i % 3)) if i < SCORE.JUDGED_NIGHTS else -.9
        SCORE.append(tmp_path / "fills.jsonl", dict(event_ticker=f"E{i}", game_date=d, player="p", stat="points", judged=True,
                                                    void=False, filled=True, touched=True, worth=worth, box_mismatch=False))
    out = SCORE.record(tmp_path)
    assert out["judged_nights"] == 92 and out["pooled"]["orders"] == 92 and out["verdict"] == "passed" and out["harm_stop"] is False


def test_command_line_runs_and_reads(tmp_path, capsys):
    o = _order(tmp_path)
    _box(tmp_path)
    args = ["--run", "--read", "--ledger-dir", str(tmp_path), "--raw", str(tmp_path / "raw"), "--injury-cache", str(tmp_path / "inj")]
    assert SCORE.main(args, fetch=_fetch({o["ticker"]: [_candle(PLACED + timedelta(hours=1), .9)]}), now=MORNING) == 0
    text = capsys.readouterr().out
    assert "'scored': 1" in text and "peak_mb=" in text and "declared 1 scored 1 waiting 0" in text


def test_the_box_store_is_read_in_pieces_and_a_cut_file_raises(tmp_path):
    store = {"1": {"date": "2027-01-05", "x": "a}b\""}, "2": {"date": "2027-01-06", "n": [1, {"k": 2.5}]}}
    p = tmp_path / "box.json"
    p.write_text(json.dumps(store))
    for chunk in (1, 7, 1 << 16):
        assert dict(SCORE.store_games(p, chunk)) == store
    p.write_text("{}")
    assert list(SCORE.store_games(p)) == []
    p.write_text(json.dumps(store)[:-1])
    with pytest.raises(ValueError):
        list(SCORE.store_games(p, 5))
