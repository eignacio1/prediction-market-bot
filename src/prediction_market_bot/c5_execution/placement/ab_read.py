"""W145.2 (B-142): the readers for the placement A/B built OFF in W144.3. READ-ONLY, stdlib only (Python 3.9 on the box).

Two things, both over ``fill_join.run`` records plus the order log read AGAIN by order_id (the fills export has no order ts, no ab fields
and no unfilled orders, and nothing Look 2 imports is edited - ``fill_join.load_placed`` slims the ab fields away, so this module reads the
log itself):

  * ``look_3_cut``  - H-EXEC-4 Look 3 onward judges only orders placed BEFORE T_switch (PREREG_W144_3_AB s3), by
    ``placement_branch.placed_before_switch``. T_switch comes from the orders' own field AND the recorded switch request; if any order
    carries ``ab_arm`` / ``T_switch`` and none is given, or the sources disagree, it REFUSES (``CutRefused``, non-zero exit).
  * ``read_ab``     - PREREG_W144_3_AB s2 exactly. FADE + MODEL_FADE are the comparison; RIDE / MOMENTUM / POT_OF_GOLD are an invariance
    check (identical in both halves by construction), never evidence. Primary 1 (fill rate) and Primary 2 (net per filled contract after
    the fee charged, non-inferiority, delta 0.02), H-EXEC-5 PREREG s3-s4: game-clustered, one-sided 0.05, BH q 0.10. "unjudged" below
    2,108 orders (fill rate) / 15,462 filled contracts (net) per half. The NBA MODEL_FADE 2-6 h crossed candidate is one pre-named test,
    judged only at 310 filled contracts in the branch half and >= 30 games, no BH.

No verdict is issued below n. Demo only, Kelly 0, no real capital (Hard Rule 2).
"""
from __future__ import annotations

import json
import random
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from prediction_market_bot import io_jsonl
from prediction_market_bot.c5_execution.placement.fill_model import family_of
from prediction_market_bot.decision_trees import placement_branch as pb

N_FILL_RATE = 2108      # orders per half (H-EXEC-5 PREREG s4, unchanged)
N_NET = 15462           # filled contracts per half (H-EXEC-5 PREREG s4, unchanged)
LEAD_CONTRACTS = 310    # PREREG_W144_3_AB s5
LEAD_GAMES = 30
DELTA = 0.02            # non-inferiority margin, net per contract (H-EXEC-5 PREREG s3)
Q = 0.10                # BH q
ALPHA = 0.05            # one-sided
BOOT = 2000
SEED = 20261208
EDGE_ARMS = ("FADE", "MODEL_FADE")
INVARIANCE_ARMS = ("RIDE", "MOMENTUM", "POT_OF_GOLD")
AB_HALVES = (pb.AB_BRANCH, pb.AB_CONTROL)
AB_KEYS = ("ab_arm", "T_switch", "ab_game")
TAKER_PLACEMENT = "earned_leaf_taker"   # W148.1: = decision_trees.earned_leaf_taker.PLACEMENT (a test pins it). Those orders are in no A/B half.
SWITCH_REQUEST = Path(__file__).resolve().parents[4] / "12_EXPLORATORY" / "exec_placement" / "SWITCH_REQUEST.md"
_REQ_LINE = re.compile(r"^\s*T_switch\s*[:=]\s*[\"'`]?([0-9][0-9T:.+\-]*Z?)[\"'`]?\s*$", re.M)


class CutRefused(Exception):
    """T_switch is missing where orders show a switch, or the sources disagree. The runner exits non-zero; nothing is cut."""


# ---------------------------------------------------------------- reading the order log (own read, by order_id)

def load_ab_fields(path) -> Dict[str, dict]:
    """order_id -> {ab_arm, T_switch, ab_game} for every placed (ok, order_id) arm order, from the log itself. Orders placed before the
    A/B existed carry none of the keys (all None)."""
    out: Dict[str, dict] = {}
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict) or r.get("event") != "arm_order" or not r.get("ok") or not r.get("order_id"):
                continue
            out[str(r["order_id"])] = {k: r.get(k) for k in AB_KEYS}
    return out


def attach(recs: Iterable[dict], ab: Dict[str, dict]) -> List[dict]:
    """Join records + their own ab fields (a new dict per record; the join's records are not mutated)."""
    return [{**r, **ab.get(str(r.get("order_id")), {k: None for k in AB_KEYS})} for r in recs]


def read_switch_request(path: Optional[Path] = None) -> Optional[str]:
    """T_switch as written in the recorded switch request (a line ``T_switch: <ISO-8601 UTC>``), or None when no request is recorded.
    A request that exists but has no parseable T_switch, or two different ones, refuses."""
    p = Path(path) if path is not None else SWITCH_REQUEST
    if not p.exists():
        return None
    vals = {m for m in _REQ_LINE.findall(p.read_text())}  # ledger-read-ok: a few-line switch request file, not a ledger
    parsed = {pb.parse_t_switch(v) for v in vals}
    if not vals or None in parsed:
        raise CutRefused(f"switch request {p.name} exists but has no valid 'T_switch: <ISO-8601 UTC>' line")
    if len(parsed) > 1:
        raise CutRefused(f"switch request {p.name} names more than one T_switch: {sorted(vals)}")
    return next(iter(vals))


def resolve_t_switch(ab: Dict[str, dict], given: Optional[str]) -> Tuple[Optional[str], dict]:
    """The one T_switch, from the orders' own field and the recorded request, or CutRefused. (None, info) = no switch anywhere.
    Refuses when: an order carries ab_arm / T_switch and none is given; the orders carry more than one; the request and the orders
    differ; the request names a T_switch no order carries (the switch is not evidenced in what was placed)."""
    g = pb.parse_t_switch(given) if given else None
    if given and g is None:
        raise CutRefused(f"given T_switch {given!r} is not ISO-8601")
    on_orders = {pb.parse_t_switch(v["T_switch"]) for v in ab.values() if v.get("T_switch")}
    flagged = sum(1 for v in ab.values() if v.get("ab_arm") or v.get("T_switch"))
    info = {"orders_with_ab_fields": flagged, "t_switch_on_orders": sorted(t.isoformat() for t in on_orders if t),
            "t_switch_given": g.isoformat() if g else None}
    if None in on_orders:
        raise CutRefused("an order carries an unparseable T_switch")
    if g is None:
        if flagged:
            raise CutRefused(f"{flagged} orders carry ab_arm / T_switch but no T_switch was given (no recorded switch request)")
        return None, info
    if len(on_orders) > 1:
        raise CutRefused(f"orders carry {len(on_orders)} different T_switch values: {info['t_switch_on_orders']}")
    if not on_orders:
        raise CutRefused("a switch request names T_switch but no order carries ab_arm / T_switch (the switch is not evidenced in the order log)")
    if next(iter(on_orders)) != g:
        raise CutRefused(f"orders say T_switch {info['t_switch_on_orders'][0]}, the request says {g.isoformat()}")
    return g.strftime("%Y-%m-%dT%H:%M:%SZ"), info


# ---------------------------------------------------------------- Look 3 cut

def look_3_cut(recs: Sequence[dict], ab: Dict[str, dict], given: Optional[str]) -> Tuple[List[dict], dict]:
    """(records H-EXEC-4 may judge, info). Drops every order placed at or after T_switch by the tested rule
    ``placed_before_switch``, and also every order that labels itself an A/B order (ab_arm branch / control), so an A/B order can never be
    pooled into H-EXEC-4 even if its log ts and the assignment clock differ by a tick. No T_switch anywhere -> nothing dropped."""
    taker = [r for r in recs if r.get("placement") == TAKER_PLACEMENT]
    if taker:  # W148.1: BEFORE the no-T_switch early return, so a tag-only order is dropped whether or not a switch exists
        recs = [r for r in recs if r.get("placement") != TAKER_PLACEMENT]
    t, info = resolve_t_switch(ab, given)
    joined = attach(recs, ab)
    extra = {"dropped_earned_leaf_taker": len(taker), "dropped_earned_leaf_taker_filled": sum(bool(r.get("filled")) for r in taker)} if taker else {}
    if t is None:
        return list(recs), {**info, "t_switch": None, "dropped_orders": 0, "dropped_filled": 0, "kept_orders": len(recs), **extra}
    keep, by_ts, by_label = [], 0, 0
    drop_filled = 0
    for r in joined:
        late = not pb.placed_before_switch(r.get("ts"), t)
        labelled = r.get("ab_arm") in AB_HALVES
        if late or labelled:
            by_ts += late
            by_label += labelled and not late
            drop_filled += bool(r.get("filled"))
            continue
        keep.append({k: v for k, v in r.items() if k not in AB_KEYS})
    return keep, {**info, "t_switch": t, "dropped_orders": len(joined) - len(keep), "dropped_by_ts": by_ts,
                  "dropped_by_ab_label_only": by_label, "dropped_filled": drop_filled, "kept_orders": len(keep), **extra}


# ---------------------------------------------------------------- statistics

def bucket(h: Optional[float]) -> Optional[str]:
    """H-EXEC-4's hours buckets, as exec_fills.bucket (copied, not imported: that file is frozen)."""
    if h is None:
        return None
    for lo, hi, name in ((0, 2, "0-2h"), (2, 6, "2-6h"), (6, 24, "6-24h"), (24, 1e9, "24h+")):
        if lo <= h < hi:
            return name
    return None


def game_of_rec(r: dict) -> str:
    g = r.get("ab_game")
    if g:
        return str(g)
    parts = str(r.get("ticker") or "").split("-")
    return parts[1] if len(parts) > 1 else str(r.get("ticker"))


def vec(r: dict) -> Tuple[float, float, float, float]:
    """(known, filled, filled contracts with a settled net, their net sum). Unresolved orders are in no rate; unsettled fills no net."""
    if r.get("filled") is None:
        return (0.0, 0.0, 0.0, 0.0)
    if not r["filled"]:
        return (1.0, 0.0, 0.0, 0.0)
    k, p, fee, won = r.get("contracts"), r.get("fill_price"), r.get("fee_per_contract"), r.get("won")
    if not k or p is None or fee is None or won is None:
        return (1.0, 1.0, 0.0, 0.0)
    return (1.0, 1.0, float(k), float(k) * ((1.0 if won else 0.0) - p - fee))


def clusters(recs: Iterable[dict]) -> Dict[str, List[float]]:
    out: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
    for r in recs:
        v = vec(r)
        c = out[game_of_rec(r)]
        for i in range(4):
            c[i] += v[i]
    return dict(out)


def _tot(cl: Dict[str, List[float]]) -> List[float]:
    return [sum(c[i] for c in cl.values()) for i in range(4)]


def fill_rate(t: Sequence[float]) -> Optional[float]:
    return t[1] / t[0] if t[0] else None


def net_per_contract(t: Sequence[float]) -> Optional[float]:
    return t[3] / t[2] if t[2] else None


def _boot(cl_b: Dict[str, List[float]], cl_c: Dict[str, List[float]], stat, b: int, seed: int) -> List[float]:
    """Draws of stat(branch) - stat(control): games resampled within each half separately (a game is in exactly one half)."""
    kb, kc = list(cl_b), list(cl_c)
    rng = random.Random(seed)
    out: List[float] = []
    for _ in range(b):
        tb, tc = [0.0] * 4, [0.0] * 4
        for _ in kb:
            c = cl_b[kb[rng.randrange(len(kb))]]
            for i in range(4):
                tb[i] += c[i]
        for _ in kc:
            c = cl_c[kc[rng.randrange(len(kc))]]
            for i in range(4):
                tc[i] += c[i]
        sb, sc = stat(tb), stat(tc)
        if sb is not None and sc is not None:
            out.append(sb - sc)
    out.sort()
    return out


def _q(xs: Sequence[float], p: float) -> float:
    return xs[min(len(xs) - 1, max(0, int(p * len(xs))))]


def bh(ps: Dict[str, float], q: float = Q) -> Dict[str, bool]:
    """Benjamini-Hochberg: key -> rejected."""
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, cut = len(items), -1
    for i, (_, p) in enumerate(items, 1):
        if p <= q * i / m:
            cut = i
    return {k: (i <= cut) for i, (k, _) in enumerate(items, 1)}


def compare(recs_b: Sequence[dict], recs_c: Sequence[dict], n_fill: int, n_net: int, b: int = BOOT, seed: int = SEED) -> dict:
    """One branch-vs-control comparison. Fill rate is hidden below n_fill orders in EACH half ("No score is read below judged n");
    net is an interval at every look and its pass verdict is "unjudged" below n_net filled contracts in each half."""
    cb, cc = clusters(recs_b), clusters(recs_c)
    tb, tc = _tot(cb), _tot(cc)
    out = {"orders_branch": int(tb[0]), "orders_control": int(tc[0]), "filled_branch": int(tb[1]), "filled_control": int(tc[1]),
           "contracts_branch": round(tb[2], 2), "contracts_control": round(tc[2], 2), "games_branch": len(cb), "games_control": len(cc),
           "p1": None, "p2": None, "fill_diff": None, "net_diff": None}
    out["p1_judged"] = min(tb[0], tc[0]) >= n_fill
    out["p2_judged"] = min(tb[2], tc[2]) >= n_net
    if not cb or not cc:
        return out
    if out["p1_judged"]:
        d = _boot(cb, cc, fill_rate, b, seed)
        if d:
            out["fill_branch"], out["fill_control"] = round(fill_rate(tb), 4), round(fill_rate(tc), 4)
            out["fill_diff"] = {"est": round(fill_rate(tb) - fill_rate(tc), 4), "lo": round(_q(d, ALPHA), 4), "hi": round(_q(d, 1 - ALPHA), 4)}
            out["p1"] = (1 + sum(1 for x in d if x <= 0.0)) / (len(d) + 1)  # H0: branch fill rate <= control
    if tb[2] and tc[2]:
        d = _boot(cb, cc, net_per_contract, b, seed + 1)
        if d:
            out["net_branch"], out["net_control"] = round(net_per_contract(tb), 4), round(net_per_contract(tc), 4)
            out["net_diff"] = {"est": round(net_per_contract(tb) - net_per_contract(tc), 4), "lo": round(_q(d, ALPHA), 4),
                               "hi": round(_q(d, 1 - ALPHA), 4)}
            out["p2"] = (1 + sum(1 for x in d if x <= -DELTA)) / (len(d) + 1)  # H0: branch net is below control by >= delta
            out["t_net"] = round(min(1.0, min(tb[2], tc[2]) / n_net) if n_net else 1.0, 4)
            out["harm_boundary_crossed"] = _harm(d, out["t_net"])
    return out


def _harm(d: Sequence[float], t: float) -> bool:
    """Stop for harm only on the OBF boundary of H-EXEC-4 s5: the interval at the spent level lies wholly below -delta."""
    from statistics import NormalDist
    import math
    N = NormalDist()
    a = min(0.05, 2 - 2 * N.cdf(N.inv_cdf(1 - 0.025) / math.sqrt(t))) if t > 0 else 0.0
    return bool(d) and a > 0 and _q(d, 1 - a) < -DELTA


def _verdicts(cells: Dict[str, dict]) -> None:
    """BH over the cells that reached n, per primary; writes ``p1_pass`` / ``p2_pass`` and ``verdict`` into each cell."""
    for key, pk, jk, ok in (("p1", "p1", "p1_judged", "p1_pass"), ("p2", "p2", "p2_judged", "p2_pass")):
        rej = bh({c: v[pk] for c, v in cells.items() if v[jk] and v[pk] is not None})
        for c, v in cells.items():
            v[ok] = rej.get(c) if v[jk] and v[pk] is not None else None
    for v in cells.values():
        if not (v["p1_judged"] and v["p2_judged"]):
            v["verdict"] = "unjudged"
        else:
            v["verdict"] = "pass (fill rate up, net not worse by > delta)" if v["p1_pass"] and v["p2_pass"] else "not passed"


def lead_candidate(recs_b: Sequence[dict], b: int = BOOT, seed: int = SEED) -> dict:
    """NBA MODEL_FADE, 2-6 h to start, CROSSED, branch half only. One pre-named test (no BH): net per filled contract > 0 at the 90%
    interval; judged at 310 filled contracts and >= 30 games, else descriptive."""
    sel = [r for r in recs_b if str(r.get("sport")).upper() == "NBA" and r.get("arm") == "MODEL_FADE" and bucket(r.get("hours")) == "2-6h"
           and r.get("placement") == "branch_cross"]
    cl = {g: c for g, c in clusters(sel).items() if c[2] > 0}
    t = _tot(cl) if cl else [0.0] * 4
    out = {"orders_crossed": len(sel), "contracts": round(t[2], 2), "games": len(cl), "judged": t[2] >= LEAD_CONTRACTS and len(cl) >= LEAD_GAMES,
           "needs": f"{LEAD_CONTRACTS} filled contracts and {LEAD_GAMES} games in the branch half"}
    if cl:
        rng = random.Random(seed + 2)
        keys, draws = list(cl), []
        for _ in range(b):
            n = s = 0.0
            for _ in keys:
                c = cl[keys[rng.randrange(len(keys))]]
                n, s = n + c[2], s + c[3]
            draws.append(s / n)
        draws.sort()
        out["net"] = {"est": round(t[3] / t[2], 4), "lo": round(_q(draws, ALPHA), 4), "hi": round(_q(draws, 1 - ALPHA), 4)}
    out["result"] = ("descriptive (below n)" if not out["judged"] else "supports" if out["net"]["lo"] > 0
                     else "does not support (interval below zero)" if out["net"]["hi"] < 0 else "continue (interval spans zero)")
    return out


def read_ab(recs: Sequence[dict], ab: Dict[str, dict], given: Optional[str], n_fill: int = N_FILL_RATE, n_net: int = N_NET,
            b: int = BOOT) -> dict:
    """PREREG_W144_3_AB s2. ``recs`` = fill_join records, ``ab`` = ``load_ab_fields`` of the same log."""
    t, info = resolve_t_switch(ab, given)
    out: dict = {**info, "t_switch": t, "n_fill_per_half": n_fill, "n_net_per_half": n_net, "delta": DELTA, "q": Q}
    if t is None:
        out["status"] = "no A/B yet: no order carries ab_arm / T_switch"
        return out
    pop, no_fields, pre, mismatch, taker = [], 0, 0, 0, 0
    for r in attach(recs, ab):
        if r.get("placement") == TAKER_PLACEMENT:  # W148.1: an earned-leaf taker order is in no half and not in the invariance check
            taker += 1
            continue
        a = r.get("ab_arm")
        if a is None:
            no_fields += 1
        elif a == pb.AB_PRE_SWITCH:
            pre += 1
        elif a in AB_HALVES:
            if pb.placed_before_switch(r.get("ts"), t):
                mismatch += 1  # labelled A/B but its ts reads before T_switch: counted, kept (its own label is the assignment)
            pop.append(r)
    out["population"] = {"ab_orders": len(pop), "pre_switch_not_in_ab": pre, "no_ab_fields_not_in_ab": no_fields, "label_ts_mismatch": mismatch}
    if taker:
        out["population"]["earned_leaf_taker_excluded"] = taker
    unres = sum(1 for r in pop if r.get("filled") is None)
    out["population"]["unresolved_excluded_from_rates"] = unres

    def halves(rs):
        return [r for r in rs if r["ab_arm"] == pb.AB_BRANCH], [r for r in rs if r["ab_arm"] == pb.AB_CONTROL]

    edge = [r for r in pop if r.get("arm") in EDGE_ARMS]
    cells: Dict[str, dict] = {}
    eb, ec = halves(edge)
    cells["ALL fade+model_fade"] = compare(eb, ec, n_fill, n_net, b)
    by_sport: Dict[str, List[dict]] = defaultdict(list)
    by_cell: Dict[str, List[dict]] = defaultdict(list)
    for r in edge:
        sp = str(r.get("sport") or "?").upper()
        by_sport[sp].append(r)
        by_cell[f"{sp} {r.get('arm')} {family_of(r.get('series'))} {r.get('side')}"].append(r)
    for k in sorted(by_sport):
        cells[f"{k} fade+model_fade"] = compare(*halves(by_sport[k]), n_fill, n_net, b)
    for k in sorted(by_cell, key=lambda x: -len(by_cell[x])):
        cells[k] = compare(*halves(by_cell[k]), n_fill, n_net, b)
    _verdicts(cells)
    out["comparison"] = cells
    inv = {}
    for sp in sorted({str(r.get("sport") or "?").upper() for r in pop if r.get("arm") in INVARIANCE_ARMS}):
        rs = [r for r in pop if r.get("arm") in INVARIANCE_ARMS and str(r.get("sport") or "?").upper() == sp]
        c = compare(*halves(rs), 0, 0, b)  # check only: n gates are for the comparison, not for the invariance look
        c.pop("p1", None), c.pop("p2", None)
        inv[sp] = c
    out["invariance_check"] = inv
    out["lead_nba_model_fade_2_6h_crossed"] = lead_candidate(halves([r for r in pop if r.get("arm") == "MODEL_FADE"])[0], b)
    return out


# ---------------------------------------------------------------- text

def _f(x, nd=4):
    return "n/a" if x is None else (f"{x:+.{nd}f}" if isinstance(x, float) else str(x))


def _iv(d):
    return "n/a" if not d else f"{d['est']:+.4f} [{d['lo']:+.4f}, {d['hi']:+.4f}]"


def render(res: dict, top: int = 25) -> str:
    L = ["ab_read (W145.2, EXP-EXECPLACE-001 addendum PREREG_W144_3_AB s2): read-only, demo only, Kelly 0"]
    if res.get("status"):
        L.append(res["status"])
        return "\n".join(L)
    p = res["population"]
    L.append(f"T_switch {res['t_switch']}  A/B orders {p['ab_orders']} (unresolved {p['unresolved_excluded_from_rates']} excluded from rates)  "
             f"pre_switch {p['pre_switch_not_in_ab']}  no ab fields {p['no_ab_fields_not_in_ab']}  label/ts mismatch {p['label_ts_mismatch']}")
    L.append(f"Judged n per half: fill rate {res['n_fill_per_half']} orders, net {res['n_net_per_half']} filled contracts; delta {res['delta']}, BH q {res['q']}, one-sided 0.05")
    L.append("branch minus control. Fill rate is not shown below n. Net is an interval at every look; verdict 'unjudged' until n.")
    for i, (k, v) in enumerate(res["comparison"].items()):
        if i > top:
            L.append(f"... {len(res['comparison']) - top} more cells omitted (bridge cap)")
            break
        fr = _iv(v["fill_diff"]) if v["p1_judged"] else "unjudged"
        L.append(f"{k}: orders b/c {v['orders_branch']}/{v['orders_control']}  games {v['games_branch']}/{v['games_control']}  filled {v['filled_branch']}/{v['filled_control']}  "
                 f"contracts {v['contracts_branch']}/{v['contracts_control']}  fill-rate diff {fr}  net diff {_iv(v['net_diff'])}  "
                 f"p1 pass {v['p1_pass']} p2 pass {v['p2_pass']}  harm boundary {v.get('harm_boundary_crossed')}  => {v['verdict']}")
    L.append("Invariance check (RIDE / MOMENTUM / POT_OF_GOLD; identical in both halves by construction; a check, never evidence):")
    for sp, v in res["invariance_check"].items():
        L.append(f"  {sp}: orders b/c {v['orders_branch']}/{v['orders_control']}  fill {_f(v.get('fill_branch'))}/{_f(v.get('fill_control'))}  "
                 f"fill diff {_iv(v['fill_diff'])}  net diff {_iv(v['net_diff'])}")
    ld = res["lead_nba_model_fade_2_6h_crossed"]
    L.append(f"Named candidate NBA MODEL_FADE 2-6 h crossed (branch half, one test, no BH): contracts {ld['contracts']} games {ld['games']} "
             f"(needs {ld['needs']}); net {_iv(ld.get('net'))}  => {ld['result']}")
    return "\n".join(L)
