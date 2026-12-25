"""W181.5 replay: one evening, in order, with the runner's real steps. CHALLENGER ONLY.

Real: the archived quotes of the night (read only), the real start times, the runner, the challenger subprocesses and the anchor.
Synthetic: the saved draws (none are archived on this machine), and the quote pass, which is answered from the archive instead of Kalshi.
Two failures are thrown in: one game's draws file goes missing through its T3 window, and the machine is full for 40 minutes across the first T3 windows.

    python3 scripts/w181_5_near_start_replay.py --archive <PRICE_ARCHIVE> --out <scratch dir>
"""
from __future__ import annotations

import argparse
import glob
import json
import shutil
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import run_board_near_start as N  # noqa: E402
from prediction_market_bot import io_jsonl as J  # noqa: E402
from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.board_draws.contract import GameDraws  # noqa: E402

DAY = "2026-12-23"
FIRST, LAST = datetime(2026, 12, 23, 16, 0, tzinfo=timezone.utc), datetime(2026, 12, 24, 4, 30, tzinfo=timezone.utc)
FULL = (datetime(2026, 12, 23, 23, 10, tzinfo=timezone.utc), datetime(2026, 12, 23, 23, 50, tzinfo=timezone.utc))


ALIAS = {"SA": "SAS", "NY": "NYK", "GS": "GSW", "NO": "NOP", "UTAH": "UTA", "WSH": "WAS"}


def games(archive: str) -> dict:
    """{event: tip_utc}: event names as the archive lists them, start times from the schedule file (no score columns in it)."""
    tag = datetime.strptime(DAY, "%Y-%m-%d").strftime("%y%b%d").upper()
    events = set()
    with J.open_jsonl(f"{archive}/prices_{DAY}.jsonl") as fh:  # ledger-read-ok: replay on a Mac
        for line in fh:
            if "KXNBAGAME" in line and tag in line:
                events.add(json.loads(line)["event_ticker"].split("-")[1])
    rows = json.loads((ROOT / "data/reference/nba_schedule_2026_27.json").read_text())["games"]  # ledger-read-ok: the season's start times, one committed file
    tips = {frozenset((ALIAS.get(x, x), ALIAS.get(y, y))): tip[:-1] + ":00Z" for d, x, y, tip in rows if d == DAY}
    return {e: tips[k] for e in sorted(events) if (k := frozenset((e[7:10], e[10:]))) in tips}


def make_draws(root: Path, tips: dict) -> None:
    for i, (event, tip) in enumerate(sorted(tips.items())):
        r = np.random.default_rng(i)
        z = r.standard_normal(20000)
        store.save(str(root), GameDraws(np.rint(114 + 11 * z + 9 * r.standard_normal(20000)), np.rint(112 + 11 * z + 9 * r.standard_normal(20000)),
                                        {}, None, i, "replay_synthetic", "nba", event, f"{DAY}T14:40:00Z", {"tip_utc": tip}))


def load_archive(path: str, events: set) -> list:
    rows = []
    for f in J.glob_files(f"{path}/prices_{DAY}.jsonl") + J.glob_files(f"{path}/prices_2026-12-24.jsonl"):
        with J.open_jsonl(f) as fh:  # ledger-read-ok: replay on a Mac
            for line in fh:
                if "KXNBA" not in line:
                    continue
                r = json.loads(line)
                if any(e in r["ticker"] for e in events):
                    rows.append((N.parse_ts(r["run_ts"]), r["series_ticker"], r["ticker"], line))
    return sorted(rows, key=lambda x: x[0])


def morning(out: Path, rows: list, tips: dict) -> None:
    """The morning run's half: the 14:30 to 14:40 quotes, kept by the real ``save_quotes``."""
    cut = datetime(2026, 12, 23, 14, 40, tzinfo=timezone.utc)
    latest = {t: (at, json.loads(line)) for at, _s, t, line in rows if at <= cut}
    with open(out / "morning.jsonl", "w") as fh:
        for ticker, (at, r) in latest.items():
            event = L.parse_ticker(ticker).game_key.partition(":")[2] if ticker.count("-") >= 1 else ""
            if event in tips and r.get("yes_bid") and r.get("yes_ask"):
                fh.write(json.dumps({"game_key": f"nba:{event}", "ticker": ticker, "yes_bid": float(r["yes_bid"]), "yes_ask": float(r["yes_ask"]),
                                     "ts": N.stamp(at), "draws": {"inputs_stamp": {"tip_utc": tips[event]}}}) + "\n")
    N.save_quotes(str(out / "morning.jsonl"), 0, out / "state")


class Night:
    """``subprocess.run`` with the quote pass answered from the archive (latest quote per ticker in the last 30 minutes)."""

    def __init__(self, rows):
        self.rows, self.now = rows, FIRST

    def __call__(self, cmd, **kw):
        if not any(str(c).endswith("archive_market_prices.py") for c in cmd):
            return subprocess.run(cmd, **kw)
        series = set(cmd[cmd.index("--series") + 1:cmd.index("--out")])
        latest = {t: line for at, s, t, line in self.rows if s in series and self.now - timedelta(minutes=30) <= at <= self.now}
        out = Path(cmd[cmd.index("--out") + 1])
        out.mkdir(parents=True, exist_ok=True)
        (out / f"prices_{self.now.date().isoformat()}.jsonl").write_text("".join(latest.values()))
        return subprocess.CompletedProcess(cmd, 0 if latest else 2, '{"event": "BOARD_QUOTES"}\n', "")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    shutil.rmtree(out, ignore_errors=True)
    tips = games(a.archive)
    make_draws(out / "draws", tips)
    night = Night(load_archive(a.archive, set(tips)))
    morning(out, night.rows, tips)
    print(f"games {len(tips)} archived_rows {len(night.rows)}")
    # the game that loses its file: the first of the latest starts, through its T3 window only
    lost = max(sorted(tips), key=lambda e: tips[e])
    lost_file = out / "draws" / "nba" / f"{lost}.npz"
    lost_from, lost_to = N.parse_ts(tips[lost]) - timedelta(minutes=60), N.parse_ts(tips[lost])
    now, peaks, firings, worked = FIRST, Counter(), 0, 0
    while now <= LAST:
        night.now = now
        if lost_from <= now <= lost_to and lost_file.exists():
            lost_file.rename(lost_file.with_suffix(".gone"))
        if now > lost_to and lost_file.with_suffix(".gone").exists():
            lost_file.with_suffix(".gone").rename(lost_file)
        free = 180 if FULL[0] <= now <= FULL[1] else 600
        before = (out / "runs.jsonl").stat().st_size if (out / "runs.jsonl").exists() else 0
        N.main(["--sports", "nba", "--draws-root", str(out / "draws"), "--state-root", str(out / "state"), "--ledger", str(out / "ledger.jsonl"),
                "--log", str(out / "runs.jsonl"), "--now", N.stamp(now)], runner=night, available=lambda: free)
        firings += 1
        worked += (out / "runs.jsonl").exists() and (out / "runs.jsonl").stat().st_size > before
        now += timedelta(minutes=10)
    rows = [json.loads(x) for x in (out / "ledger.jsonl").read_text().splitlines()]  # ledger-read-ok: this replay's own output, one evening on a Mac
    for x in (out / "runs.jsonl").read_text().splitlines():  # ledger-read-ok: this replay's own output, one evening on a Mac
        r = json.loads(x)
        if r.get("peak_mb"):
            peaks[r["step"]] = max(peaks[r["step"]], r["peak_mb"])
    cells = Counter((r.get("market_type"), r.get("band")) for r in rows if not r.get("error"))
    print(f"firings {firings} firings_with_a_log_line {worked} rows {len(rows)} errors {sum(bool(r.get('error')) for r in rows)} peaks_mb {dict(peaks)}")
    print("cell | band | rows | games | with a move | median move minutes | with a move since morning")
    for (cell, band), n in sorted(cells.items(), key=str):
        these = [r for r in rows if r.get("market_type") == cell and r.get("band") == band]
        moves = sorted(r["near"]["move"]["minutes"] for r in these if r["near"]["move"])
        print(f"{cell} | {band} | {n} | {len({r['game_key'] for r in these})} | {len(moves)} | {moves[len(moves) // 2] if moves else '-'} | {sum(bool(r['near']['move_since_first']) for r in these)}")
    print("game | tip | T2 | T3")
    for event, tip in sorted(tips.items(), key=lambda kv: (kv[1], kv[0])):
        s = N.load_state(out / "state", "nba", event)
        say = lambda b: f"{s['done'][b]['rows']} rows" if b in s["done"] else f"none: {s['missed'].get(b, 'not_closed')}"  # noqa: E731
        print(f"{event} | {tip[11:16]}Z | {say('T2')} | {say('T3')}")
    print("news", dict(Counter(r["near"]["news"] for r in rows if not r.get("error"))))
    print("left behind in TMPDIR:", glob.glob(f"{N.tempfile.gettempdir()}/{N.SCRATCH}*"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
