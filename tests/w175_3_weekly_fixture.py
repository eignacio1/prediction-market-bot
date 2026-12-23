"""W175.3: a seeded four-sport ledger set for the weekly evidence run (NBA/NFL/MLB settled files, NHL raw + settled outcomes)."""
import json
import random
from datetime import timedelta
from pathlib import Path

from prediction_market_bot.decision_trees.evidence import pipeline as P

NOW = P.LOOK_ANCHOR + timedelta(weeks=24, hours=1)


def build(root: Path, weeks: int = 12, per_week: int = 30, seed: int = 7):
    rng = random.Random(seed)
    settled, nhl = root / "shadow" / "settled", root / "nhl"
    settled.mkdir(parents=True)
    (nhl / "settled").mkdir(parents=True)
    files = {}
    for sport, fam, p_yes in (("NBA", "SPREAD", 0.82), ("NFL", "TOTAL", 0.55), ("MLB", "MONEYLINE", 0.78), ("NHL", "SPREAD", 0.85), ("NBA", "TOTAL", 0.8)):
        for band in ("T1", "T2"):
            rows = []
            for w in range(10, 10 + weeks):
                for g in range(per_week):
                    start = P.LOOK_ANCHOR + timedelta(weeks=w, days=1, hours=g % 5)
                    ev = f"KX{sport}{fam}-W{w}G{g}"
                    mid = rng.choice([0.70, 0.62])
                    y = 1.0 if rng.random() < p_yes else 0.0
                    for side, hours in (("X", 3), ("X", 2), ("Z", 3)):   # two looks at one market (dedupe, move) and the other side
                        r = {"sport": sport, "market_type": f"{sport}_{fam}", "band": band, "event_ticker": ev,
                             "market_ticker": f"{ev}-{side}", "run_id": f"r{hours}", "yes_bid": round(mid - 0.01, 2),
                             "yes_ask": round(mid + 0.01, 2), "mid": mid, "y": y, "p_yes": 0.6,
                             "start_time_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "ts_utc": (start - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "features": {"a": [1.0] * 20}, "router": {"arm": "RIDE", "leaf": "z"},
                             "router_candidates": {"router_v2": {"arm": "RIDE", "map_arm": "RIDE"},
                                                   "other": {"arm": rng.choice(["RIDE", "FADE", None])}}}
                        rows.append(r)
            files[f"{sport}_{fam}_{band}"] = rows
    for name, rows in files.items():
        if name.startswith("NHL"):
            with open(nhl / f"{name}.jsonl", "w") as fh, open(nhl / "settled" / f"{name}.jsonl", "w") as out:
                for r in rows:
                    y = r.pop("y")
                    fh.write(json.dumps(r) + "\n")
                    out.write(json.dumps({"market_ticker": r["market_ticker"], "run_id": r["run_id"], "outcome": y}) + "\n")
        else:
            with open(settled / f"{name}.jsonl", "w") as fh:
                for r in rows:
                    fh.write(json.dumps(r) + "\n")
    return str(root / "shadow"), str(nhl)
