"""W176.1: the NFL in-play recorder's Kalshi path, on a fake feed (no network)."""
import importlib.util
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from prediction_market_bot.c1_signal_ingestion import kalshi_live as kx

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("nfl_inplay_kx", ROOT / "scripts" / "run_nfl_inplay_shadow.py")
run = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run)

NOW = datetime(2026, 12, 27, 19, 0, tzinfo=timezone.utc)
BODY = "26DEC27LARSEA"      # the Rams: Kalshi says LAR where price_market's alias map says LA
GAME = kx.Game("NFL", "m1", f"KXNFLGAME-{BODY}", NOW - timedelta(hours=1), "H", "A")


def state(status="live", period=4, clock=300.0, fetched=None, stamped=10.0, **kw):
    t = (fetched or NOW).timestamp()
    base = dict(sport="NFL", milestone_id="m1", event_ticker=GAME.event_ticker, home="SEA", away="LAR", status=status,
                period=period, secs_left_period=clock, secs_left_reg=(4 - period) * 900 + clock if period <= 4 else 0.0,
                home_score=17, away_score=14, possession="home", down=1, distance=10, yards_to_endzone=25, strength="",
                provider="statsperform", provider_time=t - stamped, wall_clock_source="first_seen", fetch_time=t)
    return kx.LiveState(**{**base, **kw})


def mk(ticker, bid, strike=None):
    m = {"ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0], "yes_bid_dollars": f"{bid:.2f}",
         "yes_ask_dollars": f"{bid + 0.02:.2f}"}
    return m if strike is None else {**m, "floor_strike": strike}


class Fake:
    def __init__(self, states=None, blind=None, start=None, plays_error=False, now=NOW):
        self.states, self.blind, self.plays_error, self._now = states or {}, blind or {}, plays_error, now
        self.game = GAME if start is None else kx.Game("NFL", "m1", GAME.event_ticker, start, "H", "A")

    def now(self):
        return self._now

    def games(self, now):
        return [self.game]

    def live_states(self, games):
        return dict(self.states), dict(self.blind)

    def markets(self, ev):
        series = ev.split("-")[0]
        if series == "KXNFLGAME":
            return [mk(f"{ev}-SEA", 0.60), mk(f"{ev}-LAR", 0.38)]
        if series == "KXNFLSPREAD":
            return [mk(f"{ev}-SEA3", 0.60, 2.5), mk(f"{ev}-SEA7", 0.30, 6.5), mk(f"{ev}-LAR3", 0.20, 2.5)]
        if series == "KXNFLTOTAL":
            return [mk(f"{ev}-44", 0.55, 43.5), mk(f"{ev}-51", 0.30, 50.5)]
        return [mk(f"{ev}-SEA24", 0.55, 23.5)]

    def stats(self, mid):
        if self.plays_error:
            raise kx.LiveError("http", "503")
        return json.loads((ROOT / "tests/fixtures/kalshi_live/stats_NFL.json").read_text())


def rows(root, band):
    return [json.loads(l) for f in root.glob(f"*_{band}.jsonl") for l in f.read_text().splitlines()]


def line(root, M=3.0, T=45.0):
    (root / run.KX_STATE_FILE).write_text(json.dumps({"_lines": {"m1": {
        "margin": M, "total": T, "first_seen_utc": NOW.isoformat(), "last_seen_utc": NOW.isoformat(), "pre_kickoff": True}}}))


def test_pregame_line_is_read_before_kickoff_only(tmp_path):
    pre = state(status="pre", period=1, clock=900.0, home_score=0, away_score=0)
    s = run.run_pass_kalshi(tmp_path, Fake({"m1": pre}, start=NOW + timedelta(hours=1)))
    got = json.loads((tmp_path / run.KX_STATE_FILE).read_text())["_lines"]["m1"]
    assert s["rows"] == 0 and 2.5 < got["margin"] < 6.5 and 43.5 < got["total"] < 50.5


def test_fourth_quarter_writes_arith_flow_t5_with_rams_priced(tmp_path):
    line(tmp_path)
    s = run.run_pass_kalshi(tmp_path, Fake({"m1": state()}))
    assert s["recency"] == "OK" and s["priceable_markets"] == 8
    arith, flow, t5 = rows(tmp_path, "T4NFL-ARITH"), rows(tmp_path, "T4NFL-FLOW"), rows(tmp_path, "T5")
    assert len(arith) == len(flow) == len(t5) == 8
    assert any(r["market_ticker"].endswith("-LAR") for r in arith)
    assert {r["drive_term"] for r in arith} == {"on"} and {r["experiment"] for r in arith} == {run.KX_EXP}
    assert all("flow_plays_home" in r for r in flow) and not any("flow_plays_home" in r for r in arith)


def test_no_play_list_means_no_flow_row_and_a_counted_reason(tmp_path):
    line(tmp_path)
    s = run.run_pass_kalshi(tmp_path, Fake({"m1": state(period=2)}, plays_error=True))
    assert rows(tmp_path, "T4NFL-ARITH") and not rows(tmp_path, "T4NFL-FLOW") and not rows(tmp_path, "T5")
    assert s["skips"]["flow_no_plays_http"] == 1


def test_every_refusal_is_counted(tmp_path):
    line(tmp_path)
    for st_, why in ((state(period=5), "overtime_abstain"), (state(status="break", period=2, clock=0.0), "break_abstain"),
                     (state(stamped=600.0), "stale_newest_play_old")):
        s = run.run_pass_kalshi(tmp_path, Fake({"m1": st_}))
        assert s["rows"] == 0 and s["skips"][why] == 1
    assert s["recency"] == "STALE"
    assert run.health(tmp_path, NOW)[0] == "BLIND"


def test_no_line_in_play_is_a_counted_skip(tmp_path):
    s = run.run_pass_kalshi(tmp_path, Fake({"m1": state()}))
    assert s["rows"] == 0 and s["skips"]["no_pregame_line"] == 1


def test_unreadable_feed_is_blind_not_idle(tmp_path):
    s = run.run_pass_kalshi(tmp_path, Fake(blind={"m1": "rate_limited"}))
    assert s["recency"] == "BLIND" and s["skips"]["blind_rate_limited"] == 1
    assert run.health(tmp_path, NOW)[0] == "BLIND"
