"""W185.1 / EXP-NBAREST-001: the declared resting NO. No network, no order."""
import importlib.util
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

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
