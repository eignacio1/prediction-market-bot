"""W176.1: the NBA in-game recorder, no network."""
from __future__ import annotations

import importlib.util
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from prediction_market_bot.c1_signal_ingestion import kalshi_live as kx

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("run_nba_inplay_shadow", ROOT / "scripts" / "run_nba_inplay_shadow.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)

TIP = datetime(2026, 12, 24, 0, 0, tzinfo=timezone.utc)
GAME = kx.Game("NBA", "m1", "KXNBAGAME-26DEC23CHAORL", TIP, "h", "a", "", "")


def mk(series: str, suffix: str, bid: float, ask: float, strike=None) -> dict:
    ev = f"{series}-26DEC23CHAORL"
    return {"ticker": f"{ev}-{suffix}", "event_ticker": ev, "yes_bid_dollars": f"{bid:.2f}", "yes_ask_dollars": f"{ask:.2f}",
            "floor_strike": strike}


MARKETS = {
    "KXNBAGAME": [mk("KXNBAGAME", "ORL", .60, .62), mk("KXNBAGAME", "CHA", .38, .40)],
    "KXNBASPREAD": [mk("KXNBASPREAD", "ORL2", .55, .57, 1.5), mk("KXNBASPREAD", "ORL5", .40, .42, 4.5)],
    "KXNBATOTAL": [mk("KXNBATOTAL", "220", .50, .52, 219.5), mk("KXNBATOTAL", "300", .01, .02, 299.5)],
}


class Fake(r.Io):
    def __init__(self, now, status="live", play_age=5.0, blind=None):
        self.t, self.status, self.play_age, self.blind = now, status, play_age, blind

    def now(self):
        return self.t

    def games(self, now):
        return [GAME]

    def live_states(self, games):
        if self.blind:
            return {}, {"m1": self.blind}
        f = self.t.timestamp()
        pre = self.status == "pre"
        return {"m1": kx.LiveState("NBA", "m1", GAME.event_ticker, "", "", self.status, 1 if pre else 3, 300.0, 2880.0 if pre else 1020.0,
                                   0 if pre else 60, 0 if pre else 55, "home", 0, 0, None, "", "txodds",
                                   None if pre else f - self.play_age, None if pre else "last_event_created", f)}, {}

    def series(self, series):
        return MARKETS.get(series, [])

    def lineups(self, date):
        return None

    def stats(self, milestone_id):
        return {"pbp": {"periods": [{"period_number": 3, "rotations": [{"clock": "6:00", "home": list("abcde"), "away": list("fghij")}]}]}}


def rows(root):
    return [json.loads(x) for p in sorted(root.glob("rows_*.jsonl")) for x in p.read_text().splitlines()]


def test_line_before_the_start_then_one_row_per_rung_per_minute(tmp_path):
    before = r.run_pass(tmp_path, Fake(TIP - timedelta(minutes=10), status="pre"))
    assert before["recency"] == "IDLE" and before["rows"] == 0
    t = TIP + timedelta(hours=1)
    s = r.run_pass(tmp_path, Fake(t))
    assert s["recency"] == "OK" and s["rows"] == 5 and s["skips"]["rung_decided"] == 1
    got = {x["market_ticker"].rsplit("-", 1)[1]: x for x in rows(tmp_path)}
    assert got["ORL"]["home"] == "ORL" and got["ORL"]["floor_home"] == list("abcde") and got["ORL"]["feed_lag_s"] == 5.0
    assert abs(got["ORL"]["p_yes"] + got["CHA"]["p_yes"] - 1.0) < 1e-3 and got["ORL"]["p_yes"] > 0.5
    assert got["ORL2"]["p_yes"] > got["ORL5"]["p_yes"] and 0 < got["220"]["p_yes"] < 0.2 and got["220"]["p_w103"] is None
    again = r.run_pass(tmp_path, Fake(t + timedelta(seconds=20)))
    assert again["rows"] == 0 and again["skips"]["already_this_minute"] == 1


def test_no_pregame_line_still_records_state_and_quote(tmp_path):
    s = r.run_pass(tmp_path, Fake(TIP + timedelta(hours=1)))
    assert s["rows"] == 5 and {x["p_note"] for x in rows(tmp_path)} == {"no_pregame_line"}


def test_stale_and_blind_are_not_idle(tmp_path):
    t = TIP + timedelta(hours=1)
    assert r.run_pass(tmp_path / "a", Fake(t, play_age=900))["recency"] == "STALE"
    s = r.run_pass(tmp_path / "b", Fake(t, blind="unknown_provider"))
    assert s["recency"] == "BLIND" and s["skips"] == {"blind_unknown_provider": 1}
    assert r.health(tmp_path / "b", t)[0] == "BLIND"


def test_off_by_default():
    assert not r.enabled({}) and r.enabled({"PM_NBA_INPLAY": "1"})
