"""W187.4: peak memory of the nightly job's night rows, with the line reader, on a made-up ledger of a given size.

    PYTHONPATH=src python3 12_EXPLORATORY/lines_learn_187/memory.py ROWS

Every row is a priced game line of one of 4 bands, so the line reader holds as much as it can. The ledger is written under _raw/ and removed at the end."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "12_EXPLORATORY")]

import results_back as J  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.memory_guard import peak_rss_mb  # noqa: E402

BANDS = ("T1", "T2", "T3", "T4")
LINES = [("GAME", "NBA_MONEYLINE", "ml", "NYK"), ("GAME", "NBA_MONEYLINE", "ml", "BOS")] + [
    ("TOTAL", "NBA_TOTAL", "total", str(k)) for k in range(200, 250, 3)] + [("SPREAD", "NBA_SPREAD", "spread", f"NYK{k}") for k in (2, 5, 8)]


def make(n: int, out: Path) -> None:
    start = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
    with safe_out(out).open("w") as fh:
        i = 0
        game = 0
        while i < n:
            tip = start + timedelta(hours=3 * game)
            gk = f"26DEC{1 + game // 8 % 28:02d}A{game % 1000:03d}B"
            for hour in range(8, 0, -1):
                for band in BANDS:
                    for series, mt, kind, tail in LINES:
                        fh.write(json.dumps({
                            "sport": "NBA", "market_type": mt, "band": band, "ticker": f"KXNBA{series}-{gk}-{tail}", "game_key": f"nba:{gk}",
                            "leg": {"kind": kind}, "outcome": i % 2, "yes_bid": 0.44, "yes_ask": 0.46,
                            "ts": (tip - timedelta(hours=hour)).strftime("%Y-%m-%dT%H:%M:%S+00:00"), "engine_p": 0.55,
                            "draws": {"model_id": "m" * 30, "as_of": "2026-12-01T00:00:00+00:00", "inputs_stamp": {"tip_utc": tip.strftime("%Y-%m-%dT%H:%M:%SZ"), "note": "x" * 400}},
                            "candidate_arms": {"ride": {"side": "YES", "price": 0.46}, "fade": {"side": "NO", "price": 0.56}, "momentum": None},
                        }) + "\n")
                        i += 1
            game += 1


if __name__ == "__main__":
    n = int(sys.argv[1])
    folder = Path(__file__).resolve().parent / "_raw"
    safe_out(folder / f"ledger_{n}.jsonl").parent.mkdir(parents=True, exist_ok=True)
    ledger = safe_out(folder / f"ledger_{n}.jsonl")
    make(n, ledger)
    skipped: dict = {}
    base = peak_rss_mb()
    rows = J.night_rows(J._rows(ledger), (), lambda r: False, J.line_reader(ledger, folder / "shadow"), skipped)
    print(json.dumps({"ledger_rows": sum(1 for _ in ledger.open()), "bytes": ledger.stat().st_size, "night_rows": len(rows), "unanswered": skipped,
                      "peak_mb_before": base, "peak_mb_after": peak_rss_mb()}))
    safe_out(ledger).unlink()
