"""W146.2 (PROOF P1 / P2, DEPTH D6 layers 4-5): the forward scorer for LEAF-MAP-V2-FWD, built exactly as pre-registered.

Spec (frozen, never edited): 12_EXPLORATORY/leaf_map_v2/PREREG.md (+ Erratum 1) and, for the pot-of-gold arm only,
12_EXPLORATORY/leaf_map_v2/POT_ADDENDUM.md. Pattern: quant/leaf_map_forward.py (W145.4, LEAF-MAP-FWD).

  * Forward rows: settled shadow rows of NBA / NHL / NFL whose router block carries `leaf_challenger_w141` with the frozen map_sha256
    and a NON-NULL leaf_id (Erratum 1), whose start_time_utc is after DEPLOY (the first verified box read), deduped as
    retro_route.dedupe. Each row sits in the challenger leaf the router logged for it. Paper rows, not fills. No orders, no stakes.
  * Arm table (descriptive) = the T-E pairs: per leaf, each of RIDE / FADE / MODEL_FADE / MOMENTUM (the frozen four) and, from the
    addendum, POT_OF_GOLD, net per contract after the exact taker fee held to settlement (retro_route.arm_nets / extra_nets), mean
    pooled over the rows on which the arm takes a position.
  * T-A (paired, challenger vs v1): per leaf where v1 routes an arm (the 113), on rows where the logged challenger arm differs from
    v1's frozen-map arm, d = net(challenger arm) - net(v1 arm); NO_BET (or an arm with no position) contributes 0. One-sided p for
    mean d > 0. Pooled per sport (60 games), reported and outside the BH family.
  * T-E: a leaf-arm pair earns when, at the judged n, its one-sided 90% lower bound on mean net is above 0 AND it is BH-rejected
    (q 0.10). Three BH families, never mixed: E (the frozen four arms), EP (POT_OF_GOLD, addendum), A (T-A leaves).
  * Judged n: per leaf 15 forward games with >= 1 row in the leaf (T-A: with >= 1 row where the arms differ); pooled 60 per sport.
    Counts only below n. Scored once at n; a test already in the looks file is carried through and never re-scored.
  * Bootstrap: 90% game-clustered, 2000 resamples, seed 141 (the PREREG's seed), one-sided.

Pure functions; scripts/leaf_map_v2_forward_read.py does the (streaming, read-only) I/O. Python 3.9-safe (the box).
"""
from __future__ import annotations

import sys
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, Iterable, List, Optional, Tuple

from prediction_market_bot.decision_trees.candidate_arm import is_legacy, own_arm, split_overrode
from prediction_market_bot.quant import retro_route as rr
from prediction_market_bot.quant.leaf_map_forward import routed_leaves
from prediction_market_bot.timeparse import parse_ts

CAND = "leaf_challenger_w141"
MAP_SHA256 = "c9817e45262dd7467c8c025e464429283c2150bcff620c91ee9bf829aff0134b"  # the frozen challenger (PREREG Freeze record)
DEPLOY = datetime(2026, 12, 4, 15, 5, 40, tzinfo=timezone.utc)  # W141.2 handoff: games starting after the first verified box read
# POT_ADDENDUM.md: POT_OF_GOLD's population comes from the addendum's own commit, not the challenger's deploy: games starting after this
# time, which is later than the commit that adds the addendum (committed and pushed before this instant).
POT_START = datetime(2026, 12, 5, 18, 0, 0, tzinfo=timezone.utc)
SPORTS = ("NBA", "NHL", "NFL")
N_LEAF, N_POOLED = 15, 60
BOOT_N, BOOT_SEED, ALPHA, BH_Q = 2000, 141, 0.10, 0.10
ARMS_E = ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM")  # the frozen PREREG's four
ARM_POT = "POT_OF_GOLD"  # POT_ADDENDUM.md
REQUIRED = ("sport", "market_type", "band", "market_ticker", "run_id", "event_ticker", "mid", "yes_bid", "yes_ask", "y",
            "ts_utc", "start_time_utc")
KEEP = REQUIRED[:-1] + ("p_yes",)  # start_time_utc is read once, for the forward test, and not kept (memory)


class Row:
    """A forward row as a slotted mapping (about half a dict's memory; the box task's bound). Reads like the dict retro_route expects:
    r["k"], r.get("k"), r["k"] = v, {**r}. Unset fields are None."""
    __slots__ = KEEP + ("cl", "ca", "pot", "move", "move_open")

    def __init__(self, **kw):
        for k in self.__slots__:
            setattr(self, k, kw.get(k))

    def __getitem__(self, k):
        if k not in self.__slots__:
            raise KeyError(k)
        return getattr(self, k)

    def __setitem__(self, k, v):
        if k not in self.__slots__:
            raise KeyError(k)
        setattr(self, k, v)

    def get(self, k, default=None):
        v = getattr(self, k, None) if k in self.__slots__ else None
        return default if v is None else v

    def keys(self):
        return self.__slots__


def _in(v):
    return sys.intern(v) if isinstance(v, str) else v


def challenger(row: dict, skipped: Optional[Dict[str, int]] = None) -> Optional[Tuple[str, str]]:
    """(leaf_id, arm) the challenger logged on this row, or None. A row counts only with the frozen sha and a non-null leaf_id
    (PREREG Erratum 1: band-less rows and the pre-fix `arm: RIDE, leaf_id: null` rows are excluded)."""
    sk = skipped if skipped is not None else {}
    c = row.get("router_candidates")
    rec = c.get(CAND) if isinstance(c, dict) else None
    if not isinstance(rec, dict):
        sk["no_challenger_block"] = sk.get("no_challenger_block", 0) + 1
        return None
    if rec.get("map_sha256") != MAP_SHA256:
        sk["challenger_sha_mismatch"] = sk.get("challenger_sha_mismatch", 0) + 1
        return None
    lid, arm = rec.get("leaf_id"), rec.get("arm")
    if not lid:
        sk["challenger_leaf_id_null"] = sk.get("challenger_leaf_id_null", 0) + 1
        return None
    if arm == "ERROR" or not arm:
        sk["challenger_error"] = sk.get("challenger_error", 0) + 1
        return None
    return str(lid), str(arm)


def is_forward(row: dict) -> bool:
    t = parse_ts(row.get("start_time_utc"))
    return t is not None and t > DEPLOY and str(row.get("sport", "")).upper() in SPORTS


def slim(row: dict, skipped: Optional[Dict[str, int]] = None, chal_arms: Optional[Dict[str, str]] = None) -> Optional["Row"]:
    """A Row of the fields the scorer reads (memory bound) plus the logged challenger leaf `cl` and arm `ca`; None when the row is not in
    the population (counted by reason by the caller)."""
    sk = skipped if skipped is not None else {}
    if not is_forward(row):
        sk["not_forward"] = sk.get("not_forward", 0) + 1
        return None
    if any(row.get(k) is None for k in REQUIRED):
        sk["missing_field"] = sk.get("missing_field", 0) + 1
        return None
    ch = challenger(row, sk)
    if ch is None:
        return None
    if chal_arms is not None:
        # The arm is the MAP's arm (PREREG: router v2's arm for the leaf; Erratum 1: "the MAP's arm only"). The router lets the live
        # filter splits override a leaf's arm, and the candidate block logs that override (first box read 12-05: 93 of 1,052 rows logged
        # RIDE / MOMENTUM from an all-NO_BET map). So the arm is read from the frozen artifact by leaf id, never from the logged arm.
        if ch[0] not in chal_arms:
            sk["challenger_leaf_not_in_frozen_map"] = sk.get("challenger_leaf_not_in_frozen_map", 0) + 1
            return None
        rec = row["router_candidates"][CAND]
        if is_legacy(rec):
            if chal_arms[ch[0]] != ch[1]:
                sk["logged_arm_differs_from_map_arm_split_override"] = sk.get("logged_arm_differs_from_map_arm_split_override", 0) + 1
        else:  # W147.2: the row logged the map's own arm; it must equal the frozen artifact's, and a split override is its own count
            if own_arm(rec) != chal_arms[ch[0]]:
                sk["logged_map_arm_differs_from_frozen_artifact"] = sk.get("logged_map_arm_differs_from_frozen_artifact", 0) + 1
            if split_overrode(rec):
                sk["split_override_logged_arm_ignored"] = sk.get("split_override_logged_arm_ignored", 0) + 1
        ch = (ch[0], chal_arms[ch[0]])
    out = Row(**{k: _in(row.get(k)) for k in KEEP})
    out.cl, out.ca = _in(ch[0]), _in(ch[1])
    out.pot = parse_ts(row.get("start_time_utc")) > POT_START  # POT_OF_GOLD counts only rows of games after the addendum's cut
    return out


def forward_rows(rows: Iterable[dict], skipped: Optional[Dict[str, int]] = None, chal_arms: Optional[Dict[str, str]] = None) -> List[dict]:
    """Forward, settled, deduped challenger rows with `move` / `move_open` annotated.

    The dedupe is retro_route.dedupe's, done while streaming so only one copy of the rows is ever held (the box task's memory bound):
    first row per (market_ticker, run_id) wins; a MONEYLINE keeps the higher-mid ticker per (event, run_id); two-sided uncrossed quotes
    only. tests/test_w146_2_leaf_map_v2_forward.py pins it equal to retro_route.dedupe."""
    skipped = skipped if skipped is not None else {}
    seen = set()
    out: Dict[tuple, dict] = {}
    for r in rows:
        s = slim(r, skipped, chal_arms)
        if s is None:
            continue
        if not (0.0 < float(s["yes_bid"]) < float(s["yes_ask"]) < 1.0):
            continue
        k = (s["market_ticker"], s["run_id"])
        if k in seen:
            continue
        seen.add(k)
        if s["market_type"].endswith("MONEYLINE"):
            k = (s["event_ticker"], s["run_id"])
            if k not in out or float(s["mid"]) > float(out[k]["mid"]):
                out[k] = s
        else:
            out[(s["market_ticker"], s["run_id"])] = s
    res = list(out.values())
    skipped["after_dedupe_rows"] = len(res)
    rr.add_moves(res)
    return res


def row_nets(r: dict) -> Dict[str, Optional[float]]:
    """Net per contract by arm for the row; None = the arm takes no position. The frozen four plus POT_OF_GOLD (addendum)."""
    n = rr.arm_nets(r)
    return {**{a: n[a] for a in ARMS_E}, ARM_POT: rr.extra_nets(r)[ARM_POT]}


def pos(x: Optional[float]) -> float:
    return 0.0 if x is None else x


def v1_arms(v1doc: dict) -> Dict[str, str]:
    """leaf id -> v1's frozen-map arm for the routed, non-thin leaves (113)."""
    return routed_leaves(v1doc)


def tabulate(rows: List[dict], v1doc: dict) -> dict:
    """Forward game counts per test (counts only: no mean, no interval)."""
    v1 = v1_arms(v1doc)
    leaf_games: Dict[str, set] = defaultdict(set)
    pot_games: Dict[str, set] = defaultdict(set)
    ta_games: Dict[str, set] = defaultdict(set)
    pool_games: Dict[str, set] = defaultdict(set)
    for r in rows:
        g = rr.game_id(r)
        lid = r["cl"]
        leaf_games[lid].add(g)
        if r["pot"]:
            pot_games[lid].add(g)
        if lid in v1 and r["ca"] != v1[lid]:
            ta_games[lid].add(g)
            pool_games[r["sport"]].add(g)
    tests: Dict[str, dict] = {}
    for lid, gs in leaf_games.items():
        for arm in ARMS_E + (ARM_POT,):
            fam = "EP" if arm == ARM_POT else "E"
            n = len(pot_games.get(lid, ())) if arm == ARM_POT else len(gs)
            tests["%s|%s|%s" % (fam, lid, arm)] = {"kind": "pair", "family": fam, "leaf": lid, "arm": arm, "games": n,
                                                  "judged_n": N_LEAF, "reached": n >= N_LEAF}
    for lid, arm in v1.items():
        n = len(ta_games.get(lid, ()))
        if lid in leaf_games:
            tests["A|" + lid] = {"kind": "ta", "family": "A", "leaf": lid, "arm": arm, "games": n, "judged_n": N_LEAF,
                                 "reached": n >= N_LEAF}
    for sp in SPORTS:
        n = len(pool_games.get(sp, ()))
        tests["APOOL|" + sp] = {"kind": "ta_pooled", "family": None, "leaf": None, "arm": "routed", "games": n,
                                "judged_n": N_POOLED, "reached": n >= N_POOLED}
    return tests


def _score(by: Dict[str, List[float]]) -> dict:
    if not by:
        return {"scored": False, "why": "the arm took no position on any forward row (nothing to score)"}
    mean, lo, hi, p = rr.boot_ci(by, n=BOOT_N, seed=BOOT_SEED, alpha=ALPHA)
    return {"scored": True, "mean": mean, "lo90": lo, "hi90": hi, "p_gt0": p,
            "rows": sum(len(v) for v in by.values()), "games_with_position": len(by)}


def accumulate(rows: List[dict], v1doc: dict) -> dict:
    """One pass over the rows: per-game net lists for every pair (E / EP) and every paired difference (A), nets computed once per row.
    {'E': {(leaf, arm): {game: [net]}}, 'A': {leaf: {game: [d]}}, 'APOOL': {sport: {game: [d]}}}. Floats only (memory bound)."""
    v1 = v1_arms(v1doc)
    E: Dict[tuple, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    A: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    P: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        lid, g = r["cl"], rr.game_id(r)
        nets = row_nets(r)
        for arm, x in nets.items():
            if x is not None and (arm != ARM_POT or r["pot"]):
                E[(lid, arm)][g].append(x)
        if lid in v1 and r["ca"] != v1[lid]:
            d = pos(nets.get(r["ca"])) - pos(nets.get(v1[lid]))  # NO_BET is absent from nets: 0
            A[lid][g].append(d)
            P[r["sport"]][g].append(d)
    return {"E": E, "A": A, "APOOL": P}


def score_test(tid: str, acc: dict) -> dict:
    kind = tid.split("|", 1)[0]
    if kind in ("E", "EP"):
        lid, arm = tid.split("|", 1)[1].rsplit("|", 1)
        return _score(acc["E"].get((lid, arm), {}))
    if kind == "A":
        return _score(acc["A"].get(tid[2:], {}))
    return _score(acc["APOOL"].get(tid.split("|", 1)[1], {}))  # APOOL|sport


def reading(tid: str, res: dict) -> str:
    """The PREREG's reading, in the doctrine's words (a routing result; never 'no edge')."""
    kind = tid.split("|", 1)[0]
    if not res.get("scored"):
        return "reached n, arm took no position: nothing to score; this look is spent (new pre-registration to look again)"
    clears = res["lo90"] > 0
    if kind in ("E", "EP"):
        if clears and res.get("bh"):
            return ("EARNED: a candidate arm for this leaf in the next map; switches nothing (needs LEAF-MAP-FWD read out, the "
                    "operator's approval and its own pre-registration)")
        return "not earned at this look: routed to ride / no bet in this leaf; hypothesis closed (LEAF-MAP-V2-FWD T-E, parked for R&D)"
    if kind == "A":
        if clears and res.get("bh"):
            return "no bet beats v1's arm in this leaf (interval above 0, BH): v1's arm routed away in the next map's candidate list"
        return "no bet does not beat v1's arm here at this look; hypothesis closed (LEAF-MAP-V2-FWD T-A, parked for R&D)"
    return ("pooled: no bet beats v1's routed arms (interval above 0)" if clears else
            "pooled: no bet does not beat v1's routed arms at this look; hypothesis closed (LEAF-MAP-V2-FWD T-A pooled, parked for R&D)")


def look(rows: List[dict], v1doc: dict, looks: Optional[dict] = None, now: Optional[str] = None) -> dict:
    """First look on every test at its judged n that is not already in `looks` (test id -> recorded result)."""
    looks = looks or {}
    tests = tabulate(rows, v1doc)
    new = {}
    todo = [tid for tid, t in sorted(tests.items()) if tid not in looks and t["reached"]]
    acc = accumulate(rows, v1doc) if todo else None
    for tid in todo:
        t = tests[tid]
        new[tid] = {**{k: t[k] for k in ("kind", "family", "leaf", "arm", "games", "judged_n")}, **score_test(tid, acc)}
    # BH per family over tests with a p: recorded ones set the pool, only this look's flags are issued.
    pools: Dict[str, int] = {}
    for fam in ("E", "EP", "A"):
        pool = {tid: v["p_gt0"] for tid, v in looks.items() if v.get("family") == fam and v.get("scored")}
        pool.update({tid: v["p_gt0"] for tid, v in new.items() if v["family"] == fam and v.get("scored")})
        pools[fam] = len(pool)
        rejected = rr.bh_reject(pool, BH_Q) if pool else set()
        for tid, v in new.items():
            if v["family"] == fam:
                v["bh"] = tid in rejected
    for tid, v in new.items():
        if v["family"] is None:
            v["bh"] = None
        v["reading"] = reading(tid, v)
        if now:
            v["scored_at"] = now
    return {"tests": tests, "new_looks": new, "bh_pools": pools}


def arm_table(rows: List[dict], tests: dict, looks: dict, new: dict) -> dict:
    """Per leaf that reached n: each arm's scored result (recorded or this run's), the best arm by mean (descriptive) and the earned
    pairs. Reported, never a verdict by itself."""
    allv = {**looks, **new}
    out: Dict[str, dict] = {}
    for tid, t in tests.items():
        if t["kind"] != "pair" or not t["reached"]:
            continue
        v = allv.get(tid)
        e = out.setdefault(t["leaf"], {"games": t["games"], "arms": {}})
        if v is None:
            continue
        e["arms"][t["arm"]] = ({"mean": v.get("mean"), "lo90": v.get("lo90"), "p": v.get("p_gt0"),
                                "earned": bool(v.get("bh") and (v.get("lo90") or 0) > 0)}
                               if v.get("scored") else {"mean": None, "note": "no position"})
    for e in out.values():
        scored = {a: x for a, x in e["arms"].items() if x.get("mean") is not None}
        e["best_by_mean"] = max(scored, key=lambda a: scored[a]["mean"]) if scored else None
        e["earned"] = sorted(a for a, x in scored.items() if x["earned"])
    return out
