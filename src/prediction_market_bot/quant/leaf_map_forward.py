"""W145.4 (PROOF P1 / P2): the forward scorer for LEAF-MAP-FWD, built exactly as pre-registered.

Spec (frozen 2026-11-12T00:25Z, never edited): 12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_PREREGISTRATION_2026-11-12.md.

  * Forward rows: settled shadow rows whose start_time_utc >= FREEZE, deduped as retro_route.dedupe, each placed in its v1 leaf by
    retro_route.leaf_key. Paper rows, not fills. No orders, no stakes.
  * 116 tests = the 113 routed non-thin leaves (the map's arm on every forward row in the leaf) + 3 family leads (RIDE on NFL
    moneyline, MODEL_FADE on NHL puck line, MOMENTUM on NHL moneyline, on every forward row of the family).
  * Judged n: leaf 15 forward games with >= 1 row in the leaf; family lead 40 forward games in the family; pooled 60 forward games
    per sport (a game counts when it has >= 1 row in a routed leaf of that sport).
  * Score: net per contract after the exact taker fee (retro_route.side_net / arm_nets), mean pooled over rows, 90% game-clustered
    bootstrap interval (2000 resamples, seed 111), one-sided p for mean > 0. No interval is computed for a test below its n.
  * Multiplicity: Benjamini-Hochberg q = 0.10 over the leaf and family tests that reach n. Pooled tests are reported with their own
    interval and are not in the BH family (the PREREG's 116 are the leaves and leads).
  * Scored once: a test already in the looks file is never re-scored; its recorded result is carried through unchanged.

Pure functions; scripts/leaf_map_forward_read.py does the (streaming, read-only) I/O. Python 3.9-safe (the box).
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, Iterable, List, Optional, Tuple

from prediction_market_bot.quant import retro_route as rr
from prediction_market_bot.timeparse import parse_ts

FREEZE = datetime(2026, 11, 12, 0, 25, 0, tzinfo=timezone.utc)
MAP_SHA256 = "14cb271e963ae760c89592e8fa4c5b18c9cf2e6dbd755f62f523d12056da73ec"
N_LEAF, N_FAMILY, N_POOLED = 15, 40, 60
BOOT_N, BOOT_SEED, ALPHA, BH_Q = 2000, 111, 0.10, 0.10  # the PREREG's seed is 111 (retro_route's default 110 was the W110.5 fit)
FAMILY_LEADS = {  # (sport, market_type) -> arm, "held-out leads from W110.5, not verdicts"
    "FAM|NFL|NFL_MONEYLINE": ("NFL", "NFL_MONEYLINE", "RIDE"),
    "FAM|NHL|NHL_PUCK_LINE": ("NHL", "NHL_PUCK_LINE", "MODEL_FADE"),
    "FAM|NHL|NHL_MONEYLINE": ("NHL", "NHL_MONEYLINE", "MOMENTUM"),
}
REQUIRED = ("sport", "market_type", "band", "market_ticker", "run_id", "event_ticker", "mid", "yes_bid", "yes_ask", "y",
            "ts_utc", "start_time_utc")
KEEP = REQUIRED + ("p_yes",)


class MapMismatch(RuntimeError):
    pass


def verify_map(path: str) -> str:
    """The frozen map's sha256. A mismatch stops the block: any change to the map starts a new pre-registration."""
    with open(path, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()  # ledger-read-ok: the frozen leaf map (~100 KB JSON), not a ledger
    if sha != MAP_SHA256:
        raise MapMismatch("leaf_map.json sha256 %s != frozen %s" % (sha, MAP_SHA256))
    return sha


def is_forward(row: dict) -> bool:
    t = parse_ts(row.get("start_time_utc"))
    return t is not None and t >= FREEZE


def slim(row: dict) -> Optional[dict]:
    """Keep only the fields the scorer reads (memory bound); None when a required field is missing (counted by the caller)."""
    if any(row.get(k) is None for k in REQUIRED):
        return None
    return {k: row.get(k) for k in KEEP}


def forward_rows(rows: Iterable[dict], skipped: Optional[Dict[str, int]] = None) -> List[dict]:
    """Forward, settled, deduped rows with `move` annotated. Dedupe and moves are exactly retro_route's. `rows` may be the whole
    history: pre-freeze rows are dropped here (a ticker belongs to one game, so its forward rows never need an earlier game's rows)."""
    skipped = skipped if skipped is not None else {}
    kept = []
    for r in rows:
        s = slim(r)
        if s is None:
            skipped["missing_field"] = skipped.get("missing_field", 0) + 1
            continue
        if not is_forward(s):
            skipped["before_freeze"] = skipped.get("before_freeze", 0) + 1
            continue
        kept.append(s)
    out = rr.dedupe(kept)
    skipped["after_dedupe_rows"] = len(out)
    rr.add_moves(out)
    return out


def routed_leaves(doc: dict) -> Dict[str, str]:
    """leaf id -> arm for the routed, non-thin leaves (113 in the frozen map)."""
    return {k: v["arm"] for k, v in doc["leaves"].items() if v["arm"] != "NO_BET" and not v.get("thin", False)}


def leaf_id(r: dict) -> str:
    return "|".join(str(x) for x in rr.leaf_key(r))


def tabulate(rows: List[dict], doc: dict) -> dict:
    """Forward game counts per test (counts only: no mean, no interval)."""
    routed = routed_leaves(doc)
    leaf_games: Dict[str, set] = defaultdict(set)
    fam_games: Dict[Tuple[str, str], set] = defaultdict(set)
    pool_games: Dict[str, set] = defaultdict(set)
    for r in rows:
        g = rr.game_id(r)
        lid = leaf_id(r)
        fam_games[(r["sport"], r["market_type"])].add(g)
        if lid in routed:
            leaf_games["L|" + lid].add(g)
            pool_games[r["sport"]].add(g)
    tests = {}
    for lid, arm in routed.items():
        n = len(leaf_games.get("L|" + lid, ()))
        tests["L|" + lid] = {"kind": "leaf", "arm": arm, "games": n, "judged_n": N_LEAF, "reached": n >= N_LEAF}
    for tid, (sp, mt, arm) in FAMILY_LEADS.items():
        n = len(fam_games.get((sp, mt), ()))
        tests[tid] = {"kind": "family", "arm": arm, "games": n, "judged_n": N_FAMILY, "reached": n >= N_FAMILY}
    for sp in sorted({k.split("|")[0] for k in routed}):
        n = len(pool_games.get(sp, ()))
        tests["POOLED|" + sp] = {"kind": "pooled", "arm": "routed", "games": n, "judged_n": N_POOLED, "reached": n >= N_POOLED}
    return tests


def _by_game(rows: Iterable[Tuple[dict, str]]) -> Dict[str, List[float]]:
    by: Dict[str, List[float]] = defaultdict(list)
    for r, arm in rows:
        x = rr.arm_nets(r)[arm]
        if x is not None:
            by[rr.game_id(r)].append(x)
    return by


def test_rows(tid: str, rows: List[dict], doc: dict) -> List[Tuple[dict, str]]:
    """(row, arm) pairs the test takes."""
    routed = routed_leaves(doc)
    if tid.startswith("L|"):
        lid, arm = tid[2:], routed[tid[2:]]
        return [(r, arm) for r in rows if leaf_id(r) == lid]
    if tid.startswith("FAM|"):
        sp, mt, arm = FAMILY_LEADS[tid]
        return [(r, arm) for r in rows if r["sport"] == sp and r["market_type"] == mt]
    sp = tid.split("|", 1)[1]
    return [(r, routed[leaf_id(r)]) for r in rows if r["sport"] == sp and leaf_id(r) in routed]


def score_test(tid: str, rows: List[dict], doc: dict) -> dict:
    by = _by_game(test_rows(tid, rows, doc))
    if not by:
        return {"scored": False, "why": "the arm took no position on any forward row (nothing to score)"}
    mean, lo, hi, p = rr.boot_ci(by, n=BOOT_N, seed=BOOT_SEED, alpha=ALPHA)
    return {"scored": True, "mean": mean, "lo90": lo, "hi90": hi, "p_gt0": p,
            "rows": sum(len(v) for v in by.values()), "games_with_position": len(by)}


def reading(tid: str, res: dict) -> str:
    """The PREREG's reading, in the doctrine's words (a routing result; never 'no edge')."""
    if not res.get("scored"):
        return "reached n, arm took no position: nothing to score; this look is spent (new pre-registration to look again)"
    clears = res["lo90"] > 0
    if tid.startswith("POOLED|"):
        return ("pooled routing keeps its arms (interval above 0)" if clears else
                "pooled routing does not clear zero after costs yet; hypothesis closed (LEAF-MAP-FWD pooled, parked for R&D)")
    if clears and res.get("bh"):
        return "keeps its arm; candidate for a stake proposal (own pre-registration, ADR-0076 gates; none here)"
    return "arm routed away: no bet or the arm with the best forward net, decided by the next map; hypothesis closed (LEAF-MAP-FWD, parked for R&D)"


def look(rows: List[dict], doc: dict, looks: Optional[dict] = None, now: Optional[str] = None) -> dict:
    """First look on every test at its judged n that is not already in `looks` (test id -> recorded result)."""
    looks = looks or {}
    tests = tabulate(rows, doc)
    new = {}
    for tid, t in sorted(tests.items()):
        if tid in looks or not t["reached"]:
            continue
        new[tid] = {**{k: t[k] for k in ("kind", "arm", "games", "judged_n")}, **score_test(tid, rows, doc)}
    # BH over the leaf and family tests with a p: previously recorded ones set the pool, only this look's flags are issued.
    pool = {tid: v["p_gt0"] for tid, v in looks.items() if v.get("kind") in ("leaf", "family") and v.get("scored")}
    pool.update({tid: v["p_gt0"] for tid, v in new.items() if v["kind"] in ("leaf", "family") and v.get("scored")})
    rejected = rr.bh_reject(pool, BH_Q) if pool else set()
    for tid, v in new.items():
        v["bh"] = tid in rejected if v["kind"] in ("leaf", "family") else None
        v["reading"] = reading(tid, v)
        if now:
            v["scored_at"] = now
    return {"tests": tests, "new_looks": new, "bh_pool": len(pool)}
