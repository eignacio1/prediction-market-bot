"""W145.1 (B-179, EXP-PROFITBANDS-001): regression-backed, BANDED profit acceptance on router v2's pooled model.

Operator 12-04 15:35 PT (SW-10 D8): "Profit needs to be regression backed against quant mechanics based on the type of bet that's being
made, market, size etc etc." 15:39 PT (D10): "our ACCEPTANCE for "profitability" can be banded ... so we can proceed with a range".
Pre-registration (frozen before any run): 12_EXPLORATORY/profit_bands/PREREG.md.

What it does. For each leaf of v1's key (sport, market type, band, favourite-price bin, move bin) it picks the arm on the FIT window
only (router v2's pooled posterior over sport > family > band > price bin: model.fit_tree), then reads that arm on the HELD-OUT window
and reports the evidence in three bands, each anchored on a constant already pre-registered elsewhere:
  loose   held-out mean net > 0 on >= MIN_HELD_GAMES (10) held-out games            (coverage.MIN_HELD_GAMES, W142.5 rule)
  middle  loose AND the pooled posterior P(net > 0) >= 0.90 on the held-out window   (pipeline.Config.bar)
  strict  >= 15 held-out games, 90% game-clustered lower bound > 0, BH q 0.10        (retro_route DRAFT_TEST_GAMES / BH_Q)
          across every leaf tested, or a LEAF-MAP-FWD judged leaf (none exists yet).
A mechanics regression (leaf fixed effects, game-clustered: spread at decision, hours to start, price) is fitted on the fit rows and
checked on the held-out rows; size and placement are fitted on the pre-cut fill subset only. Neither moves a band.

When it applies: pre-cut settled shadow rows (1 contract at the taker touch), basis THEORETICAL. When it doesn't: forward rows
(LEAF-MAP-FWD and H-EXEC-4 are frozen tests; their rows are read only through their own scheduled looks), sizing, orders, any arm.
Nothing here is wired to an order, an arm or a switch: Kelly is 0 on every band and the cost of a wrong accept is N/A until G6.
"""
from __future__ import annotations

import json
import math
from collections import defaultdict
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from prediction_market_bot.decision_trees.evidence import model as M
from prediction_market_bot.decision_trees.evidence import pipeline as P
from prediction_market_bot.quant import retro_route as rr

SCHEMA = 1
PREREG = "12_EXPLORATORY/profit_bands/PREREG.md"
CUT_UTC = "2026-11-12T00:25:00Z"          # LEAF-MAP-FWD freeze: rows that start before it are v1's corpus
FILL_CUT_UTC = "2026-11-20T20:00:00Z"     # H-EXEC-4 freeze: fills at or after it are read only through a scheduled look
MIN_HELD_GAMES = 10                       # coverage.MIN_HELD_GAMES (asserted equal in the tests; not imported so this file loads alone)
STRICT_GAMES = rr.DRAFT_TEST_GAMES        # 15
BH_Q = rr.BH_Q                            # 0.10
BAR = P.Config().bar                      # 0.90
Z_MDE80 = 1.6449 + 0.8416                 # one-sided alpha 0.05, 80% power
BANDS = ("loose", "middle", "strict")
MECH_FEATURES = ("spread_c", "log1p_hours", "fav_price")
FILL_FEATURES = ("spread_c", "log_contracts", "maker_share", "log1p_hours")


# ------------------------------------------------------------------ small linear algebra

def ols_cluster(X: Sequence[Sequence[float]], y: Sequence[float], groups: Sequence[str],
                fe: Optional[Sequence[str]] = None) -> dict:
    """OLS with optional fixed effects (within transform on ``fe``) and game-clustered sandwich SEs.
    -> {"coef": [..], "se": [..] | None, "n": rows, "groups": clusters}. se is None when clusters <= features + 1."""
    import numpy as np
    n, k = len(y), (len(X[0]) if len(X) else 0)
    if n == 0 or k == 0:
        return {"coef": None, "se": None, "n": n, "groups": len(set(groups))}
    A = np.asarray(X, dtype=float)
    b = np.asarray(y, dtype=float)
    if fe is not None:
        idx: Dict[str, List[int]] = defaultdict(list)
        for i, f in enumerate(fe):
            idx[f].append(i)
        for ii in idx.values():
            A[ii] -= A[ii].mean(axis=0)
            b[ii] -= b[ii].mean()
    xtx = A.T @ A
    inv = np.linalg.pinv(xtx)
    beta = inv @ (A.T @ b)
    e = b - A @ beta
    gi: Dict[str, List[int]] = defaultdict(list)
    for i, g in enumerate(groups):
        gi[g].append(i)
    G = len(gi)
    se = None
    if G > k + 1:
        meat = np.zeros((k, k))
        for ii in gi.values():
            s = A[ii].T @ e[ii]
            meat += np.outer(s, s)
        V = G / (G - 1.0) * inv @ meat @ inv
        se = [float(math.sqrt(max(0.0, V[j, j]))) for j in range(k)]
    return {"coef": [float(c) for c in beta], "se": se, "n": n, "groups": G}


# ------------------------------------------------------------------ rows

def _hours_to_start(r: dict) -> float:
    return max(0.0, (P.parse_ts(r["start_time_utc"]) - P.parse_ts(r["ts_utc"])).total_seconds() / 3600.0)


def mech(r: dict) -> Tuple[float, float, float]:
    """(spread at decision in cents, log(1 + hours to start), favourite-side price). The mechanics of a shadow row."""
    return ((float(r["yes_ask"]) - float(r["yes_bid"])) * 100.0, math.log1p(_hours_to_start(r)), rr.fav_price(r))


def corpus(rows: Iterable[dict], cut: str = CUT_UTC) -> List[dict]:
    """Rows whose game starts before the freeze. Nothing at or after it is read: forward rows belong to LEAF-MAP-FWD."""
    c = P.parse_ts(cut)
    out = []
    for r in rows:
        try:
            if P.parse_ts(r["start_time_utc"]) < c:
                out.append(r)
        except (KeyError, ValueError, TypeError):
            continue
    return out


def leaf_id(k: tuple) -> str:
    return "|".join(str(x) for x in k)


def _prep(rows: Iterable[dict]) -> List[Tuple[tuple, str, dict, tuple]]:
    out = []
    for r in rows:
        try:
            out.append((rr.leaf_key(r), rr.game_id(r), rr.arm_nets(r), mech(r)))
        except (KeyError, ValueError, TypeError):
            continue
    return out


# ------------------------------------------------------------------ the model

def choose_arms(fit_obs: Sequence[P.Obs], cfg: P.Config) -> Tuple[Dict[tuple, Tuple[str, float]], Dict[str, M.TreeFit]]:
    """Arm per leaf on the FIT window only: the highest pooled-posterior mean among arms with fit rows in that leaf, if > 0.
    A leaf with no fit row for any arm has nothing to pool at the leaf and is NO_BET."""
    fits, present = {}, defaultdict(set)
    for a in cfg.arms:
        fits[a] = P.fit_arm(fit_obs, a, cfg)
        for k in P.leaf_inputs(fit_obs, a, cfg)[1]:
            present[k].add(a)
    chosen: Dict[tuple, Tuple[str, float]] = {}
    for k, arms in present.items():
        best = max(arms, key=lambda a: fits[a].predict(k).mean)
        m = fits[best].predict(k).mean
        chosen[k] = (best, m) if m > 0 else ("NO_BET", m)
    return chosen, fits


def bands_of(rec: dict, in_bh: bool, judged_forward: bool = False) -> dict:
    """The three flags of one leaf record. A flag is False, never missing."""
    g, mean = rec["held_games"], rec.get("mean")
    loose = bool(rec["arm"] != "NO_BET" and mean is not None and mean > 0 and g >= MIN_HELD_GAMES)
    middle = bool(loose and rec["p_pos"] is not None and rec["p_pos"] >= BAR)
    strict = bool(rec["arm"] != "NO_BET" and ((g >= STRICT_GAMES and rec.get("lo") is not None and rec["lo"] > 0 and in_bh) or judged_forward))
    return {"loose": loose, "middle": middle, "strict": strict}


def highest(flags: dict) -> Optional[str]:
    for b in ("strict", "middle", "loose"):
        if flags.get(b):
            return b
    return None


def leaf_results(corp: List[dict], cfg: Optional[P.Config] = None, judged_forward: Iterable[str] = ()) -> dict:
    """The whole banded read on a corpus of settled shadow rows. -> {"leaves": [...], "games": {...}, "mechanics": {...}}."""
    cfg = cfg or P.Config()
    fit_g, held_g = rr.split_games(corp)
    prep = _prep(corp)
    fit_obs = [P.Obs(k, g, 0, n) for (k, g, n, _) in prep if g in fit_g]
    held_obs = [P.Obs(k, g, 0, n) for (k, g, n, _) in prep if g in held_g]
    chosen, _ = choose_arms(fit_obs, cfg)
    held_fits = {a: P.fit_arm(held_obs, a, cfg) for a in cfg.arms}
    vals: Dict[Tuple[tuple, str], Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    for k, g, nets, _ in prep:
        if g in held_g:
            for a, x in nets.items():
                if x is not None and a in cfg.arms:
                    vals[(k, a)][g].append(x)
    recs: List[dict] = []
    pv: Dict[tuple, float] = {}
    for k in sorted(chosen, key=repr):
        arm, fit_mean = chosen[k]
        rec = {"leaf": leaf_id(k), "sport": k[0], "market_type": k[1], "band": k[2], "arm": arm, "fit_post_mean": round(fit_mean, 5),
               "held_games": 0, "held_rows": 0, "mean": None, "lo": None, "hi": None, "p": None, "p_pos": None, "mde80": None, "bh": False}
        by = vals.get((k, arm)) if arm != "NO_BET" else None
        if by:
            rec["held_games"], rec["held_rows"] = len(by), sum(len(v) for v in by.values())
            if len(by) >= 2:
                mean, lo, hi, p = rr.boot_ci(by)
                rec.update(mean=round(mean, 5), lo=round(lo, 5), hi=round(hi, 5), p=round(p, 5))
                v = M.Cluster.empty()
                for g, xs in by.items():
                    for x in xs:
                        v.add(g, x)
                vc = v.var_cr()
                rec["mde80"] = round(Z_MDE80 * math.sqrt(vc), 5) if vc else None
                rec["p_pos"] = round(held_fits[arm].predict(k).p_pos, 4)
                rec["held_post_mean"] = round(held_fits[arm].predict(k).mean, 5)
                if len(by) >= MIN_HELD_GAMES:
                    pv[k] = p
            else:
                rec["mean"] = round(sum(sum(v) for v in by.values()) / rec["held_rows"], 5)
        recs.append(rec)
    keep = {leaf_id(k) for k in rr.bh_reject(pv, BH_Q)} if pv else set()
    jf = set(judged_forward)
    for rec in recs:
        rec["bh"] = rec["leaf"] in keep
        rec["flags"] = bands_of(rec, rec["bh"], rec["leaf"] in jf)
        rec["highest"] = highest(rec["flags"])
    return {"leaves": recs, "games": {"fit": len(fit_g), "held": len(held_g)}, "tested_for_bh": len(pv),
            "mechanics": mechanics_check(prep, fit_g, held_g, cfg)}


# ------------------------------------------------------------------ mechanics regression (shadow rows)

def mechanics_check(prep: list, fit_g: set, held_g: set, cfg: P.Config) -> dict:
    """Per arm: net ~ spread + log(1+hours) + price with leaf fixed effects, game-clustered, on the FIT rows; then the held-out check
    (does the leaf's fit mean plus the mechanics adjustment predict held-out net better than the leaf's fit mean alone?).
    skill = 1 - sum(adjusted error^2) / sum(leaf-mean error^2); <= 0 means the mechanics add nothing beyond the leaf."""
    out = {}
    for a in cfg.arms:
        X, y, grp, fe = [], [], [], []
        stat: Dict[tuple, List[float]] = {}
        for k, g, nets, mx in prep:
            x = nets.get(a)
            if x is None or g not in fit_g:
                continue
            X.append(list(mx)); y.append(x); grp.append(g); fe.append(leaf_id(k))
            s = stat.setdefault(k, [0.0, 0.0, 0.0, 0.0, 0])
            s[0] += x; s[1] += mx[0]; s[2] += mx[1]; s[3] += mx[2]; s[4] += 1
        fitres = ols_cluster(X, y, grp, fe)
        rec = {"fit_rows": fitres["n"], "fit_games": fitres["groups"], "features": list(MECH_FEATURES),
               "coef": None if fitres["coef"] is None else [round(c, 6) for c in fitres["coef"]],
               "se": None if fitres["se"] is None else [round(c, 6) for c in fitres["se"]]}
        if fitres["coef"] is not None:
            b = fitres["coef"]
            e_base = e_adj = 0.0
            n = 0
            games = set()
            for k, g, nets, mx in prep:
                x = nets.get(a)
                if x is None or g not in held_g or k not in stat:
                    continue
                s = stat[k]
                base = s[0] / s[4]
                adj = base + sum(b[j] * (mx[j] - s[1 + j] / s[4]) for j in range(3))
                e_base += (x - base) ** 2
                e_adj += (x - adj) ** 2
                n += 1
                games.add(g)
            rec.update(held_rows=n, held_games=len(games), skill=round(1.0 - e_adj / e_base, 6) if e_base > 0 else None)
        out[a] = rec
    return out


# ------------------------------------------------------------------ realised basis (scheduled look outputs only)

def realised_block(look: Optional[dict]) -> dict:
    """The realised basis, read ONLY from an H-EXEC-4 look output (exec_fills look_N_result.json): per (arm, series, hours bucket) cell
    its fills, games, net after the fee actually charged, and the look's interval at its spent level. Loose = net > 0 on >= 10 games.
    Middle and strict need a per-cell posterior and the look's BH list, which the output does not carry: reported as null, not guessed."""
    if not look:
        return {"basis": "realised", "source": None, "cells": [], "note": "no look output supplied"}
    cells = []
    for c in look.get("forward", []):
        g = c.get("games", 0)
        cells.append({"arm": c.get("arm"), "series": c.get("series"), "bucket": c.get("bucket"), "fills": c.get("fills"), "games": g,
                      "net": c.get("net"), "lo": c.get("lo"), "hi": c.get("hi"), "judgeable": c.get("judgeable"),
                      "loose": bool(c.get("net") is not None and c["net"] > 0 and g >= MIN_HELD_GAMES), "middle": None, "strict": None})
    return {"basis": "realised", "source": "H-EXEC-4 look output, cut " + str(look.get("cut")), "n_fills": look.get("n_fwd"), "cells": cells,
            "loose_cells": sum(c["loose"] for c in cells), "cells_total": len(cells),
            "note": "middle / strict not computable from the published look output (no per-cell posterior, no BH list)"}


# ------------------------------------------------------------------ size and placement (fill subset only, box)

def fill_mechanics(recs: Iterable[dict], spread_by_order: Dict[str, float], cut: str = FILL_CUT_UTC) -> dict:
    """DESCRIPTIVE. Settled net per contract of PRE-CUT filled arm orders ~ spread at submit + log(contracts) + maker share + log(1+hours),
    arm fixed effects, clustered by game (the order's event). recs = fill_join.join_orders output; spread from logs/arm_orders book_at_submit
    by order_id. Fills at or after ``cut`` are never read here: their interval is computed only at a scheduled H-EXEC-4 look."""
    c = P.parse_ts(cut)
    X, y, grp, fe = [], [], [], []
    seen = skipped = 0
    for r in recs:
        if not r.get("filled") or r.get("won") is None or r.get("fill_price") is None or r.get("fee_per_contract") is None:
            continue
        ft = r.get("fill_ts") or r.get("ts")
        try:
            if P.parse_ts(ft) >= c:
                continue
        except (ValueError, TypeError):
            continue
        seen += 1
        sp = spread_by_order.get(str(r.get("order_id")))
        k = float(r.get("contracts") or 0)
        h = r.get("hours")
        if sp is None or k <= 0 or h is None:
            skipped += 1
            continue
        ms = r.get("maker_share")
        X.append([sp * 100.0, math.log(k), 0.0 if ms is None else float(ms), math.log1p(max(0.0, float(h)))])
        y.append((1.0 if r["won"] else 0.0) - float(r["fill_price"]) - float(r["fee_per_contract"]))
        grp.append(str(r["ticker"]).rsplit("-", 1)[0])
        fe.append(str(r.get("arm")))
    res = ols_cluster(X, y, grp, fe) if X else {"coef": None, "se": None, "n": 0, "groups": 0}
    return {"basis": "realised (pre-cut, DESCRIPTIVE)", "cut": cut, "fills_settled_pre_cut": seen, "skipped_missing_spread_or_size": skipped,
            "n": res["n"], "games": res["groups"], "features": list(FILL_FEATURES),
            "coef": None if res["coef"] is None else [round(v, 6) for v in res["coef"]],
            "se": None if res["se"] is None else [round(v, 6) for v in res["se"]]}


# ------------------------------------------------------------------ the result document and what D6 reads of it

def build(leaf_doc: dict, realised: dict, fills: Optional[dict], read_utc: str, frozen_map: Optional[dict] = None) -> dict:
    leaves = leaf_doc["leaves"]
    cells: Dict[str, dict] = {}
    for r in leaves:
        c = cells.setdefault(r["market_type"] + "|" + r["band"], {"sport": r["sport"], "flags": {b: False for b in BANDS}})
        for b in BANDS:
            c["flags"][b] = c["flags"][b] or r["flags"][b]
    for c in cells.values():
        c["highest"] = highest(c["flags"])
    by_sport: Dict[str, dict] = {}
    for key, c in cells.items():
        d = by_sport.setdefault(c["sport"], {"cells_with_leaves": 0, **{b: 0 for b in BANDS}})
        d["cells_with_leaves"] += 1
        for b in BANDS:
            d[b] += bool(c["flags"][b])
    total = {"cells_with_leaves": len(cells), **{b: sum(bool(c["flags"][b]) for c in cells.values()) for b in BANDS}}
    leaf_counts = {b: sum(bool(r["flags"][b]) for r in leaves) for b in BANDS}
    doc = {"schema": SCHEMA, "prereg": PREREG, "read_utc": read_utc, "basis": "theoretical", "corpus_cut_utc": CUT_UTC,
           "games": leaf_doc["games"], "tested_for_bh": leaf_doc["tested_for_bh"],
           "constants": {"MIN_HELD_GAMES": MIN_HELD_GAMES, "STRICT_GAMES": STRICT_GAMES, "BH_Q": BH_Q, "BAR": BAR, "alpha_mde": "one-sided 0.05, power 0.80"},
           "counts": {"cells": total, "by_sport": by_sport, "leaves": leaf_counts},
           "range_cells": [total["strict"], total["middle"], total["loose"]],
           "cells": cells, "leaves": leaves, "mechanics": leaf_doc["mechanics"], "realised": realised, "fills_mechanics": fills}
    if frozen_map is not None:
        doc["frozen_map_games"] = {"fit": frozen_map.get("fit_games"), "test": frozen_map.get("test_games"),
                                   "same_split": frozen_map.get("fit_games") == leaf_doc["games"]["fit"] and frozen_map.get("test_games") == leaf_doc["games"]["held"]}
    return doc


def summary(doc: dict) -> dict:
    """What d6_read prints: the band counts only (per-leaf results stay in the result file)."""
    c = doc["counts"]
    return {"basis": doc["basis"], "read_utc": doc["read_utc"], "corpus_cut_utc": doc["corpus_cut_utc"], "games": doc["games"],
            "cells": c["cells"], "by_sport": c["by_sport"], "leaves": c["leaves"], "range_cells": doc["range_cells"],
            "realised_loose_cells": (doc.get("realised") or {}).get("loose_cells")}


def cell_flags(doc: Optional[dict]) -> Dict[Tuple[str, str], dict]:
    """{(market_type, band): {"loose","middle","strict": bool, "highest": str|None}} for coverage.d6_layers (key 'MT|BAND' -> tuple)."""
    out = {}
    for key, c in ((doc or {}).get("cells") or {}).items():
        mt, band = key.rsplit("|", 1)
        out[(mt, band)] = {**c["flags"], "highest": c.get("highest")}
    return out


def load(path: str) -> Optional[dict]:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            j = json.load(fh)
    except (OSError, ValueError):
        return None
    return j if j.get("schema") == SCHEMA else None
