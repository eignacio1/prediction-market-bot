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
          across every leaf tested, or a LEAF-MAP-FWD leaf that earned its arm (scored, interval above 0, BH-rejected: forward_earned()).
          W146.1: the forward-earned flag is read from LEAF_MAP_FORWARD_LOOKS.json by profit_bands_read; it printed 0 on 12-05 because
          nothing passed the looks in. A forward-earned leaf is strict, middle and loose together (strict implies the looser bars) and
          carries the LOOK's evidence, not a held-out one: the pre-cut corpus never sees forward rows.
A mechanics regression (leaf fixed effects, game-clustered: spread at decision, hours to start, price) is fitted on the fit rows and
checked on the held-out rows; size and placement are fitted on the pre-cut fill subset only. Neither moves a band.

When it applies: pre-cut settled shadow rows (1 contract at the taker touch), basis THEORETICAL. When it doesn't: forward rows
(LEAF-MAP-FWD and H-EXEC-4 are frozen tests; their rows are read only through their own scheduled looks), sizing, orders, any arm.
Nothing here is wired to an order, an arm or a switch: Kelly is 0 on every band and the cost of a wrong accept is N/A until G6.
"""
from __future__ import annotations

import json
import math
import sys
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
FORWARD_LOOKS = "12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json"
MECH_FEATURES = ("spread_c", "log1p_hours", "fav_price")
FILL_FEATURES = ("spread_c", "log_contracts", "maker_share", "log1p_hours")


# ------------------------------------------------------------------ small linear algebra

def _inv(m: List[List[float]]) -> List[List[float]]:
    """Inverse of a small symmetric matrix by Gauss-Jordan with a ridge-free pivot; a singular direction gets a zero row / column
    (pseudo-inverse behaviour for a constant feature), so a degenerate feature reports coefficient 0 instead of failing."""
    k = len(m)
    a = [row[:] + [1.0 if i == j else 0.0 for j in range(k)] for i, row in enumerate(m)]
    dead = set()
    for c in range(k):
        piv = max(range(c, k), key=lambda r: abs(a[r][c]))
        if abs(a[piv][c]) < 1e-12:
            dead.add(c)
            continue
        a[c], a[piv] = a[piv], a[c]
        d = a[c][c]
        a[c] = [v / d for v in a[c]]
        for r in range(k):
            if r != c and a[r][c] != 0.0:
                f = a[r][c]
                a[r] = [v - f * w for v, w in zip(a[r], a[c])]
    inv = [row[k:] for row in a]
    for c in dead:
        inv[c] = [0.0] * k
        for r in range(k):
            inv[r][c] = 0.0
    return inv


def ols_cluster(X: Sequence[Sequence[float]], y: Sequence[float], groups: Sequence[str],
                fe: Optional[Sequence[str]] = None) -> dict:
    """OLS with optional fixed effects (within transform on ``fe``) and game-clustered sandwich SEs, pure Python (k is 3 or 4; the box
    model code avoids numpy). -> {"coef": [..], "se": [..] | None, "n": rows, "groups": clusters}. se is None when clusters <= k + 1."""
    n = len(y)
    k = len(X[0]) if n else 0
    if n == 0 or k == 0:
        return {"coef": None, "se": None, "n": n, "groups": len(set(groups))}
    A = [list(map(float, r)) for r in X]
    b = [float(v) for v in y]
    if fe is not None:
        idx: Dict[str, List[int]] = defaultdict(list)
        for i, f in enumerate(fe):
            idx[f].append(i)
        for ii in idx.values():
            mu = [sum(A[i][j] for i in ii) / len(ii) for j in range(k)]
            my = sum(b[i] for i in ii) / len(ii)
            for i in ii:
                A[i] = [A[i][j] - mu[j] for j in range(k)]
                b[i] -= my
    xtx = [[sum(r[i] * r[j] for r in A) for j in range(k)] for i in range(k)]
    xty = [sum(r[i] * v for r, v in zip(A, b)) for i in range(k)]
    inv = _inv(xtx)
    beta = [sum(inv[i][j] * xty[j] for j in range(k)) for i in range(k)]
    e = [v - sum(r[j] * beta[j] for j in range(k)) for r, v in zip(A, b)]
    gi: Dict[str, List[int]] = defaultdict(list)
    for i, g in enumerate(groups):
        gi[g].append(i)
    G = len(gi)
    se = None
    if G > k + 1:
        meat = [[0.0] * k for _ in range(k)]
        for ii in gi.values():
            s = [sum(A[i][j] * e[i] for i in ii) for j in range(k)]
            for p in range(k):
                for q in range(k):
                    meat[p][q] += s[p] * s[q]
        tmp = [[sum(inv[p][r] * meat[r][q] for r in range(k)) for q in range(k)] for p in range(k)]
        f = G / (G - 1.0)
        se = [math.sqrt(max(0.0, f * sum(tmp[p][r] * inv[r][p] for r in range(k)))) for p in range(k)]
    return {"coef": beta, "se": se, "n": n, "groups": G}


# ------------------------------------------------------------------ rows

def _hours_to_start(r: dict) -> float:
    return max(0.0, (P.parse_ts(r["start_time_utc"]) - P.parse_ts(r["ts_utc"])).total_seconds() / 3600.0)


def mech(r: dict) -> Tuple[float, float, float]:
    """(spread at decision in cents, log(1 + hours to start), favourite-side price). The mechanics of a shadow row."""
    return ((float(r["yes_ask"]) - float(r["yes_bid"])) * 100.0, math.log1p(_hours_to_start(r)), rr.fav_price(r))


_INTERN = frozenset(("market_ticker", "run_id", "sport", "market_type", "band", "event_ticker", "start_time_utc"))
_KEEP = ("market_ticker", "run_id", "ts_utc", "sport", "market_type", "band", "event_ticker", "start_time_utc", "mid", "yes_bid", "yes_ask", "p_yes", "y")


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


def load_prepared(shadow_dir: str, nhl_dir: str, cut: str = CUT_UTC) -> list:
    """Stream the settled shadow rows (weekly.load_rows' sources and dedupe), keep a row only when its game starts before ``cut`` (a
    forward row is dropped as it is read, never held), and return the compact per-row tuples ``_prep`` builds. Peak memory is the
    pre-cut rows' slim dicts, then tuples only: the box is 984 MB and this read has a 200 MB bar."""
    import glob
    import os
    from prediction_market_bot.decision_trees.evidence import weekly as W
    c = P.parse_ts(cut)

    def keep(r: dict) -> Optional[dict]:
        try:
            if P.parse_ts(r["start_time_utc"]) >= c:
                return None
        except (KeyError, ValueError, TypeError):
            return None
        # JSON parsing makes a new string per line; a ticker, event, run or start time repeats on thousands of rows, so intern them
        return {k: (sys.intern(r[k]) if k in _INTERN and isinstance(r[k], str) else r[k]) for k in _KEEP if k in r}

    # dedupe (market_ticker, run_id; event, run_id) and move (same ticker) never cross sports, so one sport at a time is exact and
    # holds only that sport's rows: MLB alone is ~60% of the corpus.
    groups: Dict[str, List[Tuple[str, str]]] = defaultdict(list)   # sport prefix -> [("shadow" | "nhl", path)]
    for p in sorted(glob.glob(os.path.join(shadow_dir, "settled", "*.jsonl"))):
        groups[os.path.basename(p).split("_")[0]].append(("shadow", p))
    for p in sorted(glob.glob(os.path.join(nhl_dir, "NHL_*.jsonl"))):
        groups["NHL"].append(("nhl", p))
    prep: list = []
    for sport in sorted(groups):
        rows: List[dict] = []
        for kind, p in groups[sport]:
            if kind == "shadow":
                for r in W._jl(p):
                    x = keep(r)
                    if x is not None:
                        rows.append(x)
                continue
            out = {}
            for q in glob.glob(os.path.join(nhl_dir, "settled", os.path.basename(p))):
                for r in W._jl(q):
                    out[(r.get("market_ticker"), r.get("run_id"))] = r.get("outcome")
            for r in W._jl(p):
                y = out.get((r.get("market_ticker"), r.get("run_id")))
                if y is not None:
                    x = keep(r)
                    if x is not None:
                        x["y"] = float(y)
                        rows.append(x)
            del out
        rows = rr.dedupe(rows)
        rr.add_moves(rows)
        prep.extend(_prep(rows))
        del rows
    return prep


def leaf_id(k: tuple) -> str:
    return "|".join(str(x) for x in k)


def _prep(rows: Iterable[dict]) -> List[tuple]:
    """Per row: (leaf key, game id, {arm: net}, (spread_c, log1p hours, fav price), game start time). Strings are interned."""
    out = []
    for r in rows:
        try:
            out.append((rr.leaf_key(r), sys.intern(rr.game_id(r)), rr.arm_nets(r), mech(r), r["start_time_utc"]))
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


def forward_earned(looks: Optional[dict]) -> Dict[str, dict]:
    """leaf id (this module's form: no 'L|' prefix) -> the recorded LEAF-MAP-FWD look, for each leaf that earned its arm: a LEAF test
    (not a family lead or a pooled test), scored, 90% lower bound above 0 and BH-rejected (the PREREG's 'keeps its arm'). `looks` is
    the file's {"looks": {...}} document or its inner dict. Nothing else qualifies, whatever its mean."""
    inner = (looks or {}).get("looks", looks or {})
    return {tid[2:]: v for tid, v in inner.items()
            if tid.startswith("L|") and v.get("kind") == "leaf" and v.get("scored") and v.get("bh") is True
            and v.get("lo90") is not None and v["lo90"] > 0}


def load_forward_looks(path: str) -> Dict[str, dict]:
    """forward_earned() of the looks file; {} when the file is absent or unreadable (the bands then read as before)."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return forward_earned(json.load(fh))  # ledger-read-ok: the looks file, at most 116 small entries
    except (OSError, ValueError):
        return {}


def bands_of(rec: dict, in_bh: bool, judged_forward: bool = False) -> dict:
    """The three flags of one leaf record. A flag is False, never missing. A leaf that earned its arm in LEAF-MAP-FWD is all three
    (its evidence is the look, not this record's held-out numbers, and v2's own arm for it may differ from the map's)."""
    if judged_forward:
        return {"loose": True, "middle": True, "strict": True}
    g, mean = rec["held_games"], rec.get("mean")
    loose = bool(rec["arm"] != "NO_BET" and mean is not None and mean > 0 and g >= MIN_HELD_GAMES)
    middle = bool(loose and rec["p_pos"] is not None and rec["p_pos"] >= BAR)
    strict = bool(rec["arm"] != "NO_BET" and g >= STRICT_GAMES and rec.get("lo") is not None and rec["lo"] > 0 and in_bh)
    return {"loose": loose, "middle": middle, "strict": strict}


def highest(flags: dict) -> Optional[str]:
    for b in ("strict", "middle", "loose"):
        if flags.get(b):
            return b
    return None


def split_prepared(prep: list, frac: float = 0.7) -> Tuple[set, set]:
    """retro_route.split_games on prepared rows: earliest 70% of games (by first start time) fit, the rest held out."""
    first: Dict[str, str] = {}
    for _, g, _, _, st in prep:
        if g not in first or st < first[g]:
            first[g] = st
    order = sorted(first, key=lambda g: (first[g], g))
    cut = int(len(order) * frac)
    return set(order[:cut]), set(order[cut:])


def leaf_results(corp, cfg: Optional[P.Config] = None, judged_forward: Iterable[str] = ()) -> dict:
    """The whole banded read. ``corp`` = settled shadow rows (dicts, already cut) or the tuples load_prepared returns.
    ``judged_forward`` = forward_earned()'s dict (leaf id -> look) or just leaf ids: each is strict; one with no pre-cut record is added
    as a record of its own (arm NO_BET so no power count moves, ``from_forward`` True, held_games 0, the look under ``forward``).
    -> {"leaves": [...], "games": {...}, "mechanics": {...}, "calibration": {...}}."""
    cfg = cfg or P.Config()
    prep = corp if (corp and isinstance(corp[0], tuple)) else _prep(corp)
    fit_g, held_g = split_prepared(prep)
    fit_obs = [P.Obs(k, g, 0, n) for (k, g, n, _, _) in prep if g in fit_g]
    held_obs = [P.Obs(k, g, 0, n) for (k, g, n, _, _) in prep if g in held_g]
    chosen, fits = choose_arms(fit_obs, cfg)
    held_fits = {a: P.fit_arm(held_obs, a, cfg) for a in cfg.arms}
    vals: Dict[Tuple[tuple, str], Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    for k, g, nets, _, _ in prep:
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
    fwd = dict(judged_forward) if isinstance(judged_forward, dict) else {}
    have = {r["leaf"] for r in recs}
    for lid in sorted(jf - have):
        parts = lid.split("|")
        if len(parts) < 3:
            continue
        recs.append({"leaf": lid, "sport": parts[0], "market_type": parts[1], "band": parts[2], "arm": "NO_BET", "fit_post_mean": None,
                     "held_games": 0, "held_rows": 0, "mean": None, "lo": None, "hi": None, "p": None, "p_pos": None, "mde80": None,
                     "bh": False, "from_forward": True})
    for rec in recs:
        rec["bh"] = rec["leaf"] in keep
        rec["flags"] = bands_of(rec, rec["bh"], rec["leaf"] in jf)
        rec["highest"] = highest(rec["flags"])
        if rec["leaf"] in jf and fwd.get(rec["leaf"]):
            f = fwd[rec["leaf"]]
            rec["forward"] = {k: f.get(k) for k in ("arm", "mean", "lo90", "hi90", "p_gt0", "games", "rows", "scored_at")}
    return {"forward_earned": sorted(jf), "leaves": recs, "games": {"fit": len(fit_g), "held": len(held_g)}, "tested_for_bh": len(pv),
            "mechanics": mechanics_check(prep, fit_g, held_g, cfg), "calibration": selection_calibration(prep, fit_g, held_g, fits, cfg)}


# ------------------------------------------------------------------ is the arm-choice rule calibrated?

MIN_FIT_ROWS = rr.MIN_FIT_ROWS


def selection_calibration(prep: list, fit_g: set, held_g: set, fits: Dict[str, M.TreeFit], cfg: P.Config) -> dict:
    """The check that makes a profit claim regression-backed: for the leaves an arm-choice rule picks on the FIT window, what the rule
    predicted vs what the HELD-OUT window paid, weighted by held-out rows. Two rules: v1's (best raw fit mean > 0, >= 60 fit rows)
    and this module's (best pooled posterior mean > 0). A rule that predicts more than it earns is selecting noise (winner's curse)."""
    raw: Dict[Tuple[tuple, str], List[float]] = defaultdict(lambda: [0.0, 0])
    for k, g, nets, _, _ in prep:
        if g in fit_g:
            for a in cfg.arms:
                x = nets.get(a)
                if x is not None:
                    v = raw[(k, a)]
                    v[0] += x
                    v[1] += 1
    best_raw: Dict[tuple, Tuple[str, float]] = {}
    for (k, a), (sm, n) in raw.items():
        if n >= MIN_FIT_ROWS and (k not in best_raw or sm / n > best_raw[k][1]):
            best_raw[k] = (a, sm / n)
    picks = {"raw_fit_rule": {k: (a, m) for k, (a, m) in best_raw.items() if m > 0}, "pooled_rule": {}}
    for k, (a, m) in best_raw.items():   # pooled rule over the same leaves, so the two are comparable
        best = max((x for x in cfg.arms if (k, x) in raw), key=lambda x: fits[x].predict(k).mean)
        if fits[best].predict(k).mean > 0:
            picks["pooled_rule"][k] = (best, fits[best].predict(k).mean)
    out = {}
    for rule, pk in picks.items():
        by: Dict[str, List[float]] = defaultdict(list)
        pred_raw = pred_pool = 0.0
        rows = 0
        for k, g, nets, _, _ in prep:
            if g not in held_g or k not in pk:
                continue
            a = pk[k][0]
            x = nets.get(a)
            if x is None:
                continue
            by[g].append(x)
            rows += 1
            pred_raw += best_raw[k][1] if rule == "raw_fit_rule" else raw[(k, a)][0] / raw[(k, a)][1]
            pred_pool += fits[a].predict(k).mean
        rec = {"leaves_picked": len(pk), "held_rows": rows, "held_games": len(by)}
        if len(by) >= 2:
            mean, lo, hi, _ = rr.boot_ci(by)
            rec.update(raw_fit_mean_predicted=round(pred_raw / rows, 5), pooled_posterior_predicted=round(pred_pool / rows, 5),
                       held_out_realised=round(mean, 5), held_out_lo=round(lo, 5), held_out_hi=round(hi, 5))
        out[rule] = rec
    return out


# ------------------------------------------------------------------ mechanics regression (shadow rows)

def mechanics_check(prep: list, fit_g: set, held_g: set, cfg: P.Config) -> dict:
    """Per arm: net ~ spread + log(1+hours) + price with leaf fixed effects, game-clustered, on the FIT rows; then the held-out check
    (does the leaf's fit mean plus the mechanics adjustment predict held-out net better than the leaf's fit mean alone?).
    skill = 1 - sum(adjusted error^2) / sum(leaf-mean error^2); <= 0 means the mechanics add nothing beyond the leaf."""
    out = {}
    for a in cfg.arms:
        X, y, grp, fe = [], [], [], []
        stat: Dict[tuple, List[float]] = {}
        for k, g, nets, mx, _ in prep:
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
            for k, g, nets, mx, _ in prep:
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

def spread_by_order(path) -> Dict[str, float]:
    """{order_id: spread at submit in dollars} from the arm-order log's own ``book_at_submit`` (placement.join.spread_at_submit), for
    placed orders only. the placement join's order loader slims the book away, so the spread is joined here by order_id; that join module is not edited."""
    from prediction_market_bot import io_jsonl
    from prediction_market_bot.c5_execution.placement import join as pj
    out: Dict[str, float] = {}
    try:
        with io_jsonl.open_jsonl(path) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("event") == "arm_order" and r.get("ok") and r.get("order_id"):
                    sp = pj.spread_at_submit(r)
                    if sp is not None:
                        out[str(r["order_id"])] = sp
    except (OSError, EOFError):
        pass
    return out


def fill_mechanics(recs: Iterable[dict], spread_by_order: Dict[str, float], cut: str = FILL_CUT_UTC) -> dict:
    """DESCRIPTIVE. Settled net per contract of PRE-CUT filled arm orders ~ spread at submit + log(contracts) + maker share + log(1+hours),
    arm fixed effects, clustered by game (the order's event). recs = the placement fill join's per-order records (read here by shape, never imported); spread from logs/arm_orders book_at_submit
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
    armed = [r for r in leaves if r["arm"] != "NO_BET"]
    mde = sorted(r["mde80"] for r in armed if r["held_games"] >= MIN_HELD_GAMES and r["mde80"] is not None)
    power = {"leaves": len(leaves), "leaves_with_arm": len(armed), "armed_with_min_games": sum(r["held_games"] >= MIN_HELD_GAMES for r in armed),
             "armed_with_no_held_games": sum(r["held_games"] == 0 for r in armed), "median_mde80_at_min_games": mde[len(mde) // 2] if mde else None}
    doc = {"schema": SCHEMA, "prereg": PREREG, "read_utc": read_utc, "basis": "theoretical", "corpus_cut_utc": CUT_UTC,
           "games": leaf_doc["games"], "tested_for_bh": leaf_doc["tested_for_bh"], "forward_earned": leaf_doc.get("forward_earned", []),
           "constants": {"MIN_HELD_GAMES": MIN_HELD_GAMES, "STRICT_GAMES": STRICT_GAMES, "BH_Q": BH_Q, "BAR": BAR, "alpha_mde": "one-sided 0.05, power 0.80"},
           "counts": {"cells": total, "by_sport": by_sport, "leaves": leaf_counts},
           "range_cells": [total["strict"], total["middle"], total["loose"]],
           "power": power, "calibration": leaf_doc["calibration"],
           "cells": cells, "leaves": leaves, "mechanics": leaf_doc["mechanics"], "realised": realised, "fills_mechanics": fills}
    if frozen_map is not None:
        doc["frozen_map_games"] = {"fit": frozen_map.get("fit_games"), "test": frozen_map.get("test_games"),
                                   "same_split": frozen_map.get("fit_games") == leaf_doc["games"]["fit"] and frozen_map.get("test_games") == leaf_doc["games"]["held"]}
    return doc


def summary(doc: dict) -> dict:
    """What d6_read prints: the band counts only (per-leaf results stay in the result file)."""
    c = doc["counts"]
    return {"basis": doc["basis"], "read_utc": doc["read_utc"], "corpus_cut_utc": doc["corpus_cut_utc"], "games": doc["games"],
            "cells": c["cells"], "by_sport": c["by_sport"], "leaves": c["leaves"], "range_cells": doc["range_cells"], "power": doc.get("power"),
            "realised_loose_cells": (doc.get("realised") or {}).get("loose_cells"),
            "forward_earned_leaves": doc.get("forward_earned", [])}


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
            j = json.load(fh)  # ledger-read-ok: this module's own result file (~150 KB, a few hundred leaves)
    except (OSError, ValueError):
        return None
    return j if j.get("schema") == SCHEMA else None
