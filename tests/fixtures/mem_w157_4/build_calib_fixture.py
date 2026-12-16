"""W157.4 (B-149, GG-2060): a box-sized SYNTHETIC repo tree for calibration_engine.run. Not a test (pytest does not collect it).

    python tests/fixtures/mem_w157_4/build_calib_fixture.py <outdir> [box|small]

The peak is the largest one cell (cells are scored one at a time), so the fixture carries the big cells of each shape: NFL / MLB / NBA settled
rows that hold the whole ledger row (~1.2 KB each), and an NHL cell with a big ledger and small settled rows joined on (run_id, market_ticker).
Row counts are ESTIMATES (the box's ledgers are "47-90 MB each", W139.3; settled counts are not read from the box). Seeded RNG, no box data.
"""
from __future__ import annotations

import json
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

NOW = datetime(2026, 12, 9, 13, 49, tzinfo=timezone.utc)
SPECS = {   # (ledger rows, settled rows) per cell
    "box": {"NFL_NFL_MONEYLINE_T1": (34000, 26000), "NFL_NFL_SPREAD_T2": (30000, 12000), "MLB_MLB_MONEYLINE_T1": (50000, 38000),
            "NBA_NBA_MONEYLINE_T1": (16000, 9000), "NBA_NBA_PLAYER_POINTS_T1": (24000, 15000), "NHL_NHL_MONEYLINE_T1": (70000, 24000)},
    "small": {"NFL_NFL_MONEYLINE_T1": (600, 400), "NBA_NBA_MONEYLINE_T1": (300, 200), "NBA_NBA_PLAYER_POINTS_T1": (300, 200),
              "NHL_NHL_MONEYLINE_T1": (900, 300), "MLB_MLB_MONEYLINE_T1": (400, 250)},
}


def _iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def build(out: Path, spec: str = "box") -> Path:
    rng = random.Random(1157)
    out = Path(out)
    for cell, (n_led, n_set) in SPECS[spec].items():
        sport = cell.split("_")[0]
        d = out / ("data/shadow/nhl" if sport == "NHL" else "exp_output/PREGAME_SHADOW")
        (d / "settled").mkdir(parents=True, exist_ok=True)
        games = max(40, n_set // 5)
        t0 = datetime(2026, 9, 10, tzinfo=timezone.utc)
        rows = []
        for i in range(n_led):
            g = i % games
            ts = t0 + timedelta(minutes=i * (80 * 24 * 60) / n_led)
            start = t0 + timedelta(hours=g * 1.7, minutes=17)
            p = rng.uniform(.2, .8)
            mid = min(.95, max(.05, p + rng.uniform(-.1, .1)))
            row = {"ts_utc": _iso(ts), "run_id": f"{cell}-{i // 40}", "market_ticker": f"K{sport}-G{g:05d}-{i % 5}", "event_ticker": f"K{sport}-G{g:05d}",
                   "game_key": f"{sport}|G{g:05d}", "band": cell[-2:], "start_time_utc": _iso(start), "p_yes": round(p, 4), "mid": round(mid, 4),
                   "yes_bid": round(mid - .02, 4), "yes_ask": round(mid + .02, 4), "p_clim": 0.5,
                   **{f"feat_{j}": round(rng.random(), 5) for j in range(28)}, "note": "n" * 90}
            if sport == "NHL":
                row.pop("game_key"), row.pop("p_clim")
            rows.append(row)
        with open(d / f"{cell}.jsonl", "w") as fh:
            for r in rows:
                fh.write(json.dumps(r) + "\n")
        pick = rng.sample(range(n_led), min(n_set, n_led))
        with open(d / "settled" / f"{cell}.jsonl", "w") as fh:
            for i in sorted(pick):
                r = rows[i]
                y = float(rng.random() < r["p_yes"])
                s = ({"run_id": r["run_id"], "market_ticker": r["market_ticker"], "outcome": y} if sport == "NHL"
                     else {**r, "y": y, "settled_at": r["start_time_utc"], "final_score": [rng.randint(0, 40), rng.randint(0, 40)]})
                fh.write(json.dumps(s) + "\n")
    (out / "03_DECISIONS").mkdir(parents=True, exist_ok=True)
    (out / "03_DECISIONS" / "GOVERNANCE_GAP_LOG.md").write_text("### GG-401 - x\n**Status:** OPEN\n")
    return out


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "box")
    print("built", sys.argv[1])
