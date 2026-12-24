#!/usr/bin/env python3
"""W176.1 step 6: replay one finished NFL game and one finished NBA game through the REAL recorder passes, one tick a minute.

State comes from the saved play list, quotes from Kalshi's one-minute candles, the price from the frozen pricers. Every live minute ends as
rows or as counted reasons. Each sport runs in its own process so peak memory is per runner (measured on this Mac, not on the box).

DELAY IS NOT MEASURABLE ON A REPLAY: in these rows feed_lag_s is the age of the newest play at the tick, not the feed's delay. Delay is
measured live only (delay_probe.py). The NFL game is BUF at HOU 9/13: finished games from 9/27 on carry compressed `first_seen` stamps. The NFL play list carries no yard line, so the drive term is off in replay (it is on live).

  PYTHONPATH=src python3 12_EXPLORATORY/w176_1_kalshi_live/replay.py --cache 12_EXPLORATORY/w176_1_kalshi_live/_out/cache --out 12_EXPLORATORY/w176_1_kalshi_live/_out/replay"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import multiprocessing
import resource
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.c1_signal_ingestion import kalshi_live as kx  # noqa: E402

GAMES = {"NFL": "5b287f6a-8103-496e-842e-cf673999878d",     # BUF @ HOU 2026-09-13, clock usable
         "NBA": "53dde224-110b-4e6b-99f5-9add6ad881e1"}     # MEM @ DET 2026-03-13, clock usable
SERIES = {"NFL": ("KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL"), "NBA": ("KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL")}
RUNNER = {"NFL": "run_nfl_inplay_shadow", "NBA": "run_nba_inplay_shadow"}


def safe_out(path) -> Path:   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    here = Path(__file__).resolve().parent
    p = Path(path).resolve()
    if here != p and here not in p.parents:
        raise PermissionError(f"EXPLORATORY fence: refusing to write outside {here}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cached(cache: Path, name: str, fetch):
    p = cache / f"{name}.json"
    if p.exists():
        return json.loads(p.read_text())
    js = fetch()
    safe_out(p).write_text(json.dumps(js))
    return js


class Tape:
    """One finished game: plays, settled markets and their minute candles."""

    def __init__(self, sport: str, mid: str, cache: Path):
        self.sport, self.cache, self.cli = sport, cache, kx.KalshiLive(min_gap_s=1.2)
        now = datetime(2026, 9, 1, tzinfo=timezone.utc) if sport == "NFL" else datetime(2026, 3, 1, tzinfo=timezone.utc)
        ms = cached(cache, f"replay_ms_{mid}", lambda: self.cli.get(f"/milestones/{mid}"))
        m = ms.get("milestone", ms)
        game = kx.parse_games({"milestones": [m]}, sport)[0]
        self.stats = cached(cache, f"stats_{mid}", lambda: self.cli.game_stats(mid))
        self.plays = kx.parse_plays(self.stats, sport)
        self.markets_by_event: dict[str, list] = {}
        body = game.event_ticker.split("-", 1)[1]
        for series in SERIES[sport]:
            ev = f"{series}-{body}"
            js = cached(cache, f"mk_{ev}", lambda: self._markets(ev))
            self.markets_by_event[ev] = js["markets"]
        self.game = kx.with_codes(game, [x["ticker"] for x in self.markets_by_event[game.event_ticker]])
        stamps = [p.wall_clock for p in self.plays if p.wall_clock is not None]
        self.first, self.last = min(stamps), max(stamps)
        self.t = datetime.fromtimestamp(self.first, timezone.utc)
        self.candles: dict[str, list] = {}

    def _markets(self, ev: str) -> dict:
        js = self.cli.get("/historical/markets", [("event_ticker", ev), ("limit", 200)])
        return js if js.get("markets") else self.cli.get("/markets", [("event_ticker", ev), ("limit", 200)])

    def _candles(self, ticker: str) -> list:
        if ticker not in self.candles:
            params = [("start_ts", int(self.first) - 3600), ("end_ts", int(self.last) + 300), ("period_interval", 1)]

            def fetch() -> dict:
                try:
                    return self.cli.get(f"/historical/markets/{ticker}/candlesticks", params)
                except kx.LiveError:
                    return self.cli.get(f"/series/{ticker.split('-')[0]}/markets/{ticker}/candlesticks", params)

            self.candles[ticker] = cached(self.cache, f"c_{ticker}", fetch).get("candlesticks") or []
        return self.candles[ticker]

    def quoted(self, ev: str) -> list[dict]:
        """The event's markets as they were quoted at self.t (last closed minute, at most 5 minutes old)."""
        t, out = self.t.timestamp(), []
        for m in self.markets_by_event.get(ev, []):
            c = next((c for c in reversed(self._candles(m["ticker"])) if t - 300 <= c["end_period_ts"] <= t), None)
            px = lambda k: None if c is None else c[k].get("close_dollars", c[k].get("close"))  # noqa: E731
            out.append({**m, "yes_bid_dollars": px("yes_bid"), "yes_ask_dollars": px("yes_ask")})
        return out

    def state(self) -> kx.LiveState:
        t = self.t.timestamp()
        past = [p for p in self.plays if p.wall_clock is not None and p.wall_clock <= t]
        g, per_s = self.game, kx.SPORTS[self.sport]["period_s"]
        base = dict(sport=self.sport, milestone_id=g.milestone_id, event_ticker=g.event_ticker, home=g.home, away=g.away,
                    strength="", provider="statsperform", fetch_time=t)
        if not past:
            return kx.LiveState(status="pre", period=1, secs_left_period=per_s, secs_left_reg=4 * per_s, home_score=0, away_score=0,
                                possession="", down=0, distance=0, yards_to_endzone=None, provider_time=None,
                                wall_clock_source=None, **base)
        p = past[-1]
        snap = next((x for x in reversed(past) if x.play_type in kx.SCRIMMAGE), None) if self.sport == "NFL" else p
        pid = snap.possession_team_id if snap else ""
        return kx.LiveState(status="break" if p.clock_s <= 0 else "live", period=p.period, secs_left_period=p.clock_s,
                            secs_left_reg=0.0 if p.period > 4 else (4 - p.period) * per_s + p.clock_s,
                            home_score=max(x.home_score for x in past), away_score=max(x.away_score for x in past),
                            possession="home" if pid == g.home_team_id else "away" if pid == g.away_team_id else "",
                            down=snap.down if snap and self.sport == "NFL" else 0,
                            distance=snap.distance if snap and self.sport == "NFL" else 0, yards_to_endzone=None,
                            provider_time=p.wall_clock, wall_clock_source=p.wall_clock_source or "unstated", **base)


class ReplayIo:
    def __init__(self, tape: Tape):
        self.tape = tape

    def now(self):
        return self.tape.t

    def games(self, now):
        return [self.tape.game]

    def live_states(self, games):
        return {self.tape.game.milestone_id: self.tape.state()}, {}

    def markets(self, event_ticker):
        return self.tape.quoted(event_ticker)

    def series(self, series):
        return self.tape.quoted(f"{series}-{self.tape.game.event_ticker.split('-', 1)[1]}")

    def stats(self, milestone_id):
        return self.tape.stats


def replay(sport: str, cache: Path, out: Path) -> dict:
    runner, tape = load(RUNNER[sport]), Tape(sport, GAMES[sport], cache)
    root = out / sport.lower()
    for f in root.glob("*"):
        safe_out(f).unlink()
    run = runner.run_pass_kalshi if sport == "NFL" else runner.run_pass
    io = ReplayIo(tape)
    pre = min(tape.game.start.timestamp(), tape.first) - 600
    tape.t = datetime.fromtimestamp(pre, timezone.utc)
    run(root, io)
    t = datetime.fromtimestamp(tape.first, timezone.utc).replace(second=0) + timedelta(minutes=1)
    ticks = rows = with_rows = silent = 0
    reasons: collections.Counter = collections.Counter()
    empty_reasons: collections.Counter = collections.Counter()
    while t.timestamp() <= tape.last:
        tape.t = t
        s = run(root, io)
        ticks += 1
        rows += s["rows"]
        with_rows += s["rows"] > 0
        reasons.update(s["skips"])
        if not s["rows"]:
            silent += not s["skips"]
            empty_reasons.update(s["skips"].keys())
        t += timedelta(minutes=1)
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {"sport": sport, "event": tape.game.event_ticker, "plays": len(tape.plays), "live_minutes": ticks,
            "minutes_with_rows": with_rows, "minutes_without_rows": ticks - with_rows, "minutes_silent": silent,
            "reasons_in_empty_minutes": dict(empty_reasons), "rows": rows, "all_skips": dict(reasons),
            "peak_rss_mb_mac": round(r / (1024 * 1024 if sys.platform == "darwin" else 1024), 1),
            "delay": "not measurable on replay"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--sport", choices=("NFL", "NBA"))
    a = ap.parse_args()
    a.cache, a.out = safe_out(a.cache), safe_out(a.out)   # both must sit inside this folder
    a.cache.mkdir(exist_ok=True)
    a.out.mkdir(exist_ok=True)
    if a.sport:
        print(json.dumps(replay(a.sport, a.cache, a.out)))
        return 0
    summary = {}
    for sport in ("NFL", "NBA"):
        with multiprocessing.get_context("spawn").Pool(1) as pool:   # a fresh process: its own peak memory
            summary[sport] = pool.apply(replay, (sport, a.cache, a.out))
        print(json.dumps(summary[sport], indent=1))
    safe_out(a.out / "replay_summary.json").write_text(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
