"""W138.3 fixed fixture for the flag-off byte-identity proof: a deterministic synthetic corpus of settled shadow rows that
includes pot-of-gold-bucket rows (YES mid <= 0.15 or >= 0.85), ordinary rows, and v1 / candidate arms including POT_OF_GOLD.
The golden hashes in test_w138_3_pot_of_gold.py were produced by the code BEFORE this wave touched it (commit 1a11bb5)."""
import hashlib
import json
import os
import random
from datetime import timedelta

from prediction_market_bot.decision_trees.evidence import pipeline as P
from prediction_market_bot.decision_trees.evidence import weekly as W

BASE_WEEK = 10
MIDS = (0.07, 0.93, 0.70, 0.50, 0.12, 0.30)
ARMS = ("RIDE", "FADE", "POT_OF_GOLD", "MOMENTUM", "NO_BET")


def build_rows(weeks=14, per_week=24, seed=7):
    rng = random.Random(seed)
    rows = []
    for w in range(BASE_WEEK, BASE_WEEK + weeks):
        for g in range(per_week):
            start = P.LOOK_ANCHOR + timedelta(weeks=w, days=1, hours=g % 5)
            for j, mid in enumerate(MIDS):
                ev = f"KXNBASPREAD-W{w}G{g}"
                tk = f"{ev}-M{j}"
                y = 1.0 if rng.random() < mid + 0.01 else 0.0
                rows.append({"sport": "NBA", "market_type": "NBA_SPREAD", "band": "T1", "event_ticker": ev, "market_ticker": tk,
                             "run_id": f"r{j % 2}", "yes_bid": round(mid - 0.01, 2), "yes_ask": round(mid + 0.01, 2), "mid": mid,
                             "y": y, "p_yes": round(min(0.95, mid + 0.03), 3),
                             "start_time_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "ts_utc": (start - timedelta(hours=3 + j)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "router": {"arm": ARMS[(g + j) % len(ARMS)]},
                             "router_candidates": {"router_v2": {"arm": ARMS[(g + 2 * j) % len(ARMS)], "map_arm": ARMS[(g + 2 * j) % len(ARMS)]},
                                                   "pot_of_gold": {"arm": "POT_OF_GOLD" if mid < 0.15 or mid > 0.85 else "NO_BET",
                                                                   "map_arm": "POT_OF_GOLD" if mid < 0.15 or mid > 0.85 else "NO_BET"}}})  # W149.3: new-row shape (map_arm)
    return rows


def write_shadow(tmp, rows):
    d = tmp / "shadow" / "settled"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "NBA_A_T1.jsonl", "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    return str(tmp / "shadow"), str(tmp / "nhl")


def now_of(look):
    return P.LOOK_ANCHOR + timedelta(weeks=look, hours=1)


def run_two_looks(tmp, out_name="out"):
    """The weekly run at two cuts with state carried between them -> {file: sha256}. Exactly what the cron writes."""
    sh, nh = write_shadow(tmp, build_rows())
    out = str(tmp / out_name)
    for look in (BASE_WEEK + 7, BASE_WEEK + 14):
        W.run(sh, nh, out, now_of(look))
    hashes = {}
    for f in sorted(os.listdir(out)):
        with open(os.path.join(out, f), "rb") as fh:
            hashes[f] = hashlib.sha256(fh.read()).hexdigest()
    return hashes
