#!/usr/bin/env python3
"""W177.5 step 5: one finished game and the saved live night through the REAL recorder, one tick a minute.

finished: MEM @ DET 2026-03-13. Candle quotes for winner, spread, total and period ladders; the play list and the lineup changes are cut to
the tick's game clock. The usual rotation is seeded from the event store's earlier 2025-26 games; the lineup row (starters, listed out) is
built from that game's box score, so it stands in for the pre-game Muse row and is not one.
saved: CHA @ ORL 2026-12-23 (w176_1 delay_nba.jsonl.gz), the live night. Winner quotes and state as recorded; spread, total and period
quotes from candles; rotations fetched after the game and cut to the clock (what the feed showed at that minute is not on file). Usual
rotation is empty, as on a first night. Lineup rows are whatever the repo vendors for that date.

  PYTHONPATH=src python3 12_EXPLORATORY/w177_5_nba_inplay/replay_w177.py
"""
from __future__ import annotations

import gzip
import json
import multiprocessing
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE), str(HERE.parent / "w176_1_kalshi_live")]
import common as C  # noqa: E402
import replay as R  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import kalshi_live as kx  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402

OUT = HERE / "_out"
FINISHED = "53dde224-110b-4e6b-99f5-9add6ad881e1"
SAVED = "2afe02d1-7d2b-5892-b31d-6d3f92c43c1a"
DELAY = HERE.parent / "w176_1_kalshi_live" / "delay_nba.jsonl.gz"
SEASON, BEFORE, TEAMS = 2026, "2026-03-13", ("MEM", "DET")


def cut(stats: dict, period: int, clock_s: float) -> dict:
    """The feed as it stood at (period, seconds left in it)."""
    keep = lambda x: (kx.parse_clock(x.get("clock")) or -1.0) >= clock_s  # noqa: E731
    out = []
    for per in stats["pbp"]["periods"]:
        n = per.get("period_number")
        if per.get("period_type") == "overtime" and n <= 4:
            n += 4
        if n < period:
            out.append(per)
        elif n == period:
            out.append({**per, **{k: [x for x in per[k] if keep(x)] for k in ("events", "rotations") if per.get(k)}})
    return {"pbp": {"periods": out}}


def event_store():
    """({team: last 10 games' shares by name}, the synthetic lineup row of the finished game)."""
    usual: dict = {t: [] for t in TEAMS}
    box = C.read("player_box", SEASON)
    name = {int(r.person_id): norm_name(f"{r.first_name} {r.family_name}") for r in box.itertuples()}
    full = {int(r.person_id): f"{r.first_name} {r.family_name}" for r in box.itertuples()}
    snap = None
    for meta, home, away in C.season_games(SEASON):
        if meta["date"] < BEFORE:
            for tg in (home, away):
                if tg["team"] in usual:
                    sh = {name[p]: round(float(v) / C.N, 4) for p, v in zip(tg["pids"], tg["on"].sum(axis=1)) if v and p in name}
                    usual[tg["team"]] = (usual[tg["team"]] + [{"gid": meta["gid"], "shares": sh}])[-10:]
        elif meta["date"] == BEFORE and {home["team"], away["team"]} == set(TEAMS):
            snap = {"game_id": f"{away['team']}@{home['team']}-{BEFORE}", "snapshot_at_utc": f"{BEFORE}T12:00:00Z",
                    "home_starters": [full[p] for p in home["starters"]], "away_starters": [full[p] for p in away["starters"]],
                    "out_list": {"home": [full[p] for p in sorted(home["out"])], "away": [full[p] for p in sorted(away["out"])]}}
    return usual, snap


class Feed(R.ReplayIo):
    """The finished game: the tape's state and quotes, the feed cut to the tick, lineup rows given."""

    def __init__(self, tape, rows):
        super().__init__(tape)
        self.rows, self.final, self.calls = rows, False, 0

    def live_states(self, games):
        s = self.tape.state()
        if self.final:
            s = kx.replace(s, status="final") if hasattr(kx, "replace") else s.__class__(**{**s.__dict__, "status": "final"})
        self.calls += 1
        return {s.milestone_id: s}, {}

    def series(self, series):
        self.calls += 1
        return super().series(series)

    def stats(self, milestone_id):
        self.calls += 1
        if self.final:
            return self.tape.stats
        s = self.tape.state()
        return cut(self.tape.stats, s.period, s.secs_left_period)

    def lineups(self, date):
        return self.rows


class Saved(Feed):
    """The live night: state and winner quotes exactly as recorded."""

    def __init__(self, tape, ticks):
        super().__init__(tape, None)
        self.ticks, self.i, self.lineup_fn = ticks, 0, R.load("run_nba_inplay_shadow").read_lineups   # the recorder's own read

    def live_states(self, games):
        self.calls += 1
        rec = self.ticks[self.i]
        s = kx.parse_live(rec["state"]["live_data"], self.tape.game, rec["t_state"])
        self.state_now = s
        return {s.milestone_id: s}, {}

    def series(self, series):
        out = super().series(series)
        if series == "KXNBAGAME" and self.i < len(self.ticks):
            out = self.ticks[self.i]["quotes"]
            out = [{**m, "event_ticker": self.tape.game.event_ticker} for m in out]
        return out

    def stats(self, milestone_id):
        self.calls += 1
        s = self.state_now
        return cut(self.tape.stats, s.period, s.secs_left_period)

    def lineups(self, date):
        return self.lineup_fn(date)


def summarise(label, runner, root, ticks, walls, calls, io_tape) -> dict:
    rows = [json.loads(x) for p in sorted(root.glob("rows_*.jsonl")) for x in p.read_text().splitlines()]
    live = [r for r in rows if r["status"] in ("live", "break")]
    minutes: dict = {}
    for r in live:
        minutes.setdefault(r["ts_utc"], r)
    both = sum(1 for r in minutes.values() if r["floor_home"] and r["floor_away"])
    skips: dict = {}
    for line in (root / runner.PASS_LOG).read_text().splitlines():
        for k, v in json.loads(line)["skips"].items():
            skips[k] = skips.get(k, 0) + v
    return {"run": label, "event": io_tape.game.event_ticker, "ticks": ticks, "rows": len(rows), "minutes_with_rows": len(minutes),
            "minutes_both_fives": both, "rows_by_segment": {s: sum(r["segment"] == s for r in rows) for s in sorted({r["segment"] for r in rows})},
            "rows_with_p_yes": sum(r["p_yes"] is not None for r in rows), "rows_with_p_floor": sum(r["p_floor"] is not None for r in rows),
            "rows_with_p_w103": sum(r["p_w103"] is not None for r in rows),
            "mean_abs_floor_minus_base": (lambda d: round(sum(d) / len(d), 4) if d else None)(
                [abs(r["p_floor"] - r["p_base"]) for r in rows if r["p_floor"] is not None and r["p_base"] is not None]),
            "notes": {n: sum(r["p_note"] == n for r in rows) for n in sorted({str(r["p_note"]) for r in rows})},
            "skips": skips, "compute_s_max": round(max(walls), 3), "compute_s_median": round(sorted(walls)[len(walls) // 2], 3),
            "peak_rss_mb_mac": runner.peak_mb(), "kalshi_calls_max_per_pass": max(calls)}


def one(label: str, seed=None) -> dict:
    os.environ.update(PM_MUSE_SNAPSHOT_VENDOR="on", PM_MUSE_SNAPSHOT_FAMILIES="nba:lineups")
    R.safe_out = lambda p: (Path(p).parent.mkdir(parents=True, exist_ok=True), Path(p))[1]
    runner = R.load("run_nba_inplay_shadow")
    R.SERIES["NBA"] = tuple(runner.SERIES) + tuple(runner.PERIOD_SERIES)
    root = OUT / label
    C.safe_out(root).mkdir(parents=True, exist_ok=True)
    for f in root.glob("*"):
        C.safe_out(f).unlink()
    tape = R.Tape("NBA", FINISHED if label == "finished" else SAVED, OUT / "cache")
    walls, calls = [], []

    def tick(io):
        before, t0 = io.calls, time.perf_counter()
        runner.run_pass(root, io)
        walls.append(time.perf_counter() - t0)
        calls.append(io.calls - before)

    if label == "finished":
        usual, snap = seed   # built in another process: the event store is not the recorder's memory
        C.safe_out(root / runner.STATE_FILE).write_text(json.dumps({"usual": usual}))
        io = Feed(tape, [snap] if snap else None)
        pre = min(tape.game.start.timestamp(), tape.first) - 600
        times = [pre]
        t = datetime.fromtimestamp(tape.first, timezone.utc).replace(second=0) + timedelta(minutes=1)
        while t.timestamp() <= tape.last:
            times.append(t.timestamp())
            t += timedelta(minutes=1)
        for t in times:
            tape.t = datetime.fromtimestamp(t, timezone.utc)
            tick(io)
        io.final, tape.t = True, datetime.fromtimestamp(tape.last + 120, timezone.utc)
        tick(io)
    else:
        with gzip.open(DELAY, "rt") as f:
            recs = [json.loads(x) for x in f]
        by_min: dict = {}
        for r in recs:
            if r.get("quotes"):
                by_min.setdefault(int(r["t_state"] // 60), r)
        picked = [by_min[k] for k in sorted(by_min)]
        io = Saved(tape, picked)
        # the pre-game line: one pass ten minutes before the start, on candle quotes
        tape.t = tape.game.start - timedelta(minutes=10)
        pre_io = Feed(tape, None)
        pre_io.live_states = lambda games: ({SAVED: tape.state().__class__(**{**tape.state().__dict__, "status": "pre"})}, {})
        pre_io.lineups = io.lineups
        tick(pre_io)
        for i, rec in enumerate(picked):
            io.i, tape.t = i, datetime.fromtimestamp(rec["t_state"], timezone.utc)
            tick(io)
    out = summarise(label, runner, root, len(walls), walls, calls, tape)
    state = json.loads((root / runner.STATE_FILE).read_text())
    out["usual_games_learned"] = {t: len(v) for t, v in state.get("usual", {}).items()}
    out["learned_milestones"] = len(state.get("learned", []))
    out["line"] = state.get("lines", {})
    return out


def main() -> int:
    summary = {}
    spawn = multiprocessing.get_context("spawn")   # fresh processes: each run has its own peak memory
    with spawn.Pool(1) as pool:
        seed = pool.apply(event_store)
    for label in ("finished", "saved"):
        with spawn.Pool(1) as pool:
            summary[label] = pool.apply(one, (label, seed))
        print(json.dumps(summary[label], indent=1), flush=True)
    C.safe_out(HERE / "replay.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
