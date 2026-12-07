#!/usr/bin/env python3
"""W150.1 step-back: for every open pre-registered test, when can it decide, and what would three designs buy?

Extends the power ledger (power_ledger.py / POWER_LEDGER.md); it does not replace it. READ-ONLY on every input; writes only
stepback_w150_1.json and STEPBACK_W150_1.md next to this file (through the 12_EXPLORATORY fence).

NO PEEKING. Inputs are limited to: each PREREG's stated values (transcribed below with the source named on each row), look artifacts
committed before today (LEAF_MAP_FORWARD_LOOKS.json, look_1_obf.json read for COUNTS only), power_ledger.json, power_calendar.json
(router v2's stored calendar at its stated effects), and game / fill COUNTS from the box proof_calendar read. It never reads a forward
outcome of a test that has not reached its look and never re-runs decision_trees/evidence/calendar.py.

usage: stepback_w150_1.py [--asof 2026-12-06] [--blob 04_EXECUTION/BOX_TASKS/results/20261205T222021Z_proof_calendar_read.md]
"""
import argparse
import json
import math
import os
import random
import sys
from datetime import date, timedelta
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from _fence import safe_out  # noqa: E402

N01 = NormalDist()
Z_A = N01.inv_cdf(0.95)      # one-sided alpha 0.05
Z_B = N01.inv_cdf(0.80)      # power 0.80
Z90 = N01.inv_cdf(0.95)      # a 90% two-sided interval half-width in se
Z_POST = N01.inv_cdf(0.90)   # router v2's P(net > 0) >= 0.90 bar

# This season = the sport's 2026-27 regular season (proof_calendar.SEASONS); playoffs add games and are not counted.
SEASON_END = {"NFL": date(2027, 1, 10), "NBA": date(2027, 4, 12), "NHL": date(2027, 4, 17), "MLB": date(2027, 10, 3)}
MLB_OPEN = date(2027, 3, 25)  # EXP-042 / proof_calendar.SEASONS: MLB is idle until then
EFFECTS = (0.02, 0.05)        # the stated effects of router v2's power calendar (RESULT.md ~31-35)
S_CEIL = 0.5                  # the PREREGs' row-net sd ceiling


# ---------------------------------------------------------------- arithmetic (pure, tested)
def n_fixed(sd, delta, alpha=0.05, power=0.80):
    """Independent units for a fixed-n one-sided z test: ((z_a + z_b) sd / delta)^2."""
    if sd <= 0 or delta <= 0:
        return float("nan")
    return ((N01.inv_cdf(1 - alpha) + N01.inv_cdf(power)) * sd / delta) ** 2


def add_weeks(d, weeks):
    return d + timedelta(days=int(round(weeks * 7)))


def reach(asof, n_now, need, per_week, end, n_now_asof=None):
    """Date `need` units are reached at a constant weekly rate from n_now_asof (default asof). Returns (iso|None, in_season, units_by_end)."""
    base = n_now_asof or asof
    by_end = None
    if per_week and per_week > 0 and end:
        by_end = n_now + per_week * max(0.0, (end - base).days / 7.0)
    if need <= n_now:
        return base.isoformat(), True, by_end
    if not per_week or per_week <= 0:
        return None, False, by_end
    d = add_weeks(base, (need - n_now) / per_week)
    return d.isoformat(), bool(end and d <= end), by_end


def post_rule(sd, delta, tau, mu0=0.0, bar=Z_POST, power=0.80, cap=200000):
    """Pooled (partial-pooling) rule: claim when P(theta > 0 | data) >= 0.90 under a N(mu0, tau^2) prior.
    Claim iff xbar >= x*(n) = (bar*sqrt(P) - mu0/tau^2 * 1) * sd^2 / n  with P = 1/tau^2 + n/sd^2.  Returns (n at `power`, false-claim rate at theta = 0).
    Power(n) = Phi((delta - x*)/(sd/sqrt n))."""
    def xstar(n):
        p = 1.0 / tau ** 2 + n / sd ** 2
        return (bar * math.sqrt(p) - mu0 / tau ** 2) * sd ** 2 / n

    def pw(n, d):
        return N01.cdf((d - xstar(n)) * math.sqrt(n) / sd)
    n = 1
    while n < cap and pw(n, delta) < power:
        n += 1 if n < 400 else max(1, n // 200)
    fp = 1 - N01.cdf(xstar(n) * math.sqrt(n) / sd)
    return (n if n < cap else None), fp


def dersimonian_laird(items):
    """items = [(mean, se)] -> (k, pooled mean, tau, rms se). tau floors at 0."""
    y = [m for m, _ in items]
    w = [1 / s ** 2 for _, s in items]
    sw = sum(w)
    mu = sum(a * b for a, b in zip(w, y)) / sw
    q = sum(wi * (yi - mu) ** 2 for wi, yi in zip(w, y))
    k = len(y)
    c = sw - sum(x * x for x in w) / sw
    t2 = max(0.0, (q - (k - 1)) / c)
    return k, mu, math.sqrt(t2), (sw / k) ** -0.5


def _obf_c(k_looks, paths, rng, alpha=0.05):
    """C such that P0(max_k z_k sqrt(k/K) >= C) = alpha, z_k the cumulative z at look k of K."""
    mx = []
    for _ in range(paths):
        s = 0.0
        m = -1e9
        for k in range(1, k_looks + 1):
            s += rng.gauss(0, 1)
            m = max(m, s / math.sqrt(k) * math.sqrt(k / k_looks))
        mx.append(m)
    mx.sort()
    return mx[int((1 - alpha) * paths)]


def sequential_factors(seed=20261206, paths=6000, k_looks=5):
    """Standardised (sd = 1, effect = 1 per unit, so every n here is n * theta^2; divide by theta^2 for a real test).
    fixed: 6.18. OBF group-sequential with k_looks equal looks, total one-sided alpha 0.05, 80% power at theta: max n, mean n at theta,
    2 theta, and at 0. mSPRT (half-normal mixture, tau = theta, looks every 1/40 of fixed n, capped at 4x fixed): n at 80% power, mean n at theta / 2 theta,
    false-claim rate at 0 up to the cap."""
    rng = random.Random(seed)
    fixed = n_fixed(1.0, 1.0)
    # --- OBF
    C = _obf_c(k_looks, paths, rng)
    base = [[rng.gauss(0, 1) for _ in range(k_looks)] for _ in range(paths)]

    def run(nmax, th):
        mu = th * math.sqrt(nmax / k_looks)  # per-look mean in z units for theta = 1 standardised
        hits = 0
        asn = 0.0
        for w in base:
            s = 0.0
            stop = k_looks
            for k in range(1, k_looks + 1):
                s += w[k - 1] + mu
                if s / math.sqrt(k) * math.sqrt(k / k_looks) >= C:
                    stop = k
                    hits += 1
                    break
            asn += stop / k_looks * nmax
        return hits / paths, asn / paths
    lo, hi = fixed * 0.8, fixed * 2.5
    for _ in range(30):
        mid = (lo + hi) / 2
        if run(mid, 1.0)[0] < 0.80:
            lo = mid
        else:
            hi = mid
    obf_max = hi
    obf = {"looks": k_looks, "n_max": obf_max, "inflation": obf_max / fixed,
           "asn_at_theta": run(obf_max, 1.0)[1], "asn_at_2theta": run(obf_max, 2.0)[1], "asn_at_0": run(obf_max, 0.0)[1],
           "false_claim_at_0": run(obf_max, 0.0)[0]}

    # --- mSPRT (one-sided half-normal mixture), tau = 1 in standardised units
    cap = 4 * fixed
    step = fixed / 40.0
    nsteps = int(cap / step)

    def lam(n, s):
        return 2 * (1 + n) ** -0.5 * math.exp(s * s / (2 * (1 + n))) * N01.cdf(s / math.sqrt(1 + n))

    def stop_times(th):
        out = []
        r = random.Random(seed + int(th * 100))
        for _ in range(paths):
            s = 0.0
            t = None
            for j in range(1, nsteps + 1):
                s += r.gauss(th * step, math.sqrt(step))
                if s > 0 and lam(j * step, s) >= 20.0:
                    t = j * step
                    break
            out.append(t)
        return out
    res = {}
    for name, th in (("0", 0.0), ("1", 1.0), ("2", 2.0), ("0.5", 0.5)):
        ts = stop_times(th)
        done = sorted(t for t in ts if t is not None)
        res[name] = {"stopped": len(done) / paths, "mean_n": (sum(done) + cap * (paths - len(done))) / paths,
                     "n80": (done[int(0.8 * paths) - 1] if len(done) >= 0.8 * paths else None)}
    msprt = {"cap": cap, "n80_at_theta": res["1"]["n80"], "inflation": (res["1"]["n80"] / fixed if res["1"]["n80"] else None),
             "asn_at_theta": res["1"]["mean_n"], "asn_at_2theta": res["2"]["mean_n"], "stopped_at_half_theta": res["0.5"]["stopped"],
             "false_claim_at_0": res["0"]["stopped"], "asn_at_2theta_n80": res["2"]["n80"]}
    return {"fixed": fixed, "obf": obf, "msprt": msprt, "paths": paths, "seed": seed}


# ---------------------------------------------------------------- inputs
def load_blob(md_path):
    """The box task result carries the --emit blob on one line; the box's 60 KB bound can cut bytes out of the middle
    (here: of archive_games_per_day). Returns (blob, note). Cells are required intact; the archive map is kept from its first intact entry."""
    lines = open(md_path).read().split("\n")
    first = next(l for l in lines if l.startswith('{"generated"'))
    try:
        return json.loads(first), "intact"
    except ValueError:
        pass
    pre = first[:first.index('"archive_games_per_day"')]
    tail = next((l for l in lines if l.startswith('LTOTAL') or (l and l[0] != '{' and '"2026-' in l and l.rstrip().endswith('}}}'))), None)
    if tail is None:
        raise ValueError("blob cut and no intact tail found")
    j = tail.index('"20', tail.index('"20') if tail.startswith('"') else 0)
    # first full date key in the tail
    import re
    m = re.search(r'"(20\d\d-\d\d-\d\d)": \{', tail)
    blob = json.loads(pre + '"archive_games_per_day": {' + tail[m.start():])
    return blob, "cut by the box 60 KB bound; archive days before %s dropped (cells intact)" % m.group(1)


def games_per_week(blob, asof):
    """Settled-game counts per sport over the trailing 14 days (counts of settle dates, never outcomes): max over the sport's game cells."""
    out = {}
    for c in blob["cells"]:
        if c["market_type"] not in ("MONEYLINE", "SPREAD", "GAME_TOTAL", "TEAM_TOTAL"):
            continue
        k = sum(v for d, v in c.get("settle_dates", {}).items() if 0 <= (asof - date.fromisoformat(d)).days <= 14)
        out[c["sport"]] = max(out.get(c["sport"], 0), k)
    return {s: v / 2.0 for s, v in out.items()}


def leaf_look_stats(path):
    d = json.load(open(path))["looks"]
    sds, items, by_arm = [], [], {}
    for v in d.values():
        g = v.get("games_with_position") or v.get("games")
        se = (v["hi90"] - v["lo90"]) / (2 * Z90)
        sds.append(se * math.sqrt(g))
        if v.get("kind") == "leaf":
            items.append((v["mean"], se))
            by_arm.setdefault(v["arm"], []).append((v["mean"], se))
    below = sum(1 for x in sds if x < 0.1126)
    sds.sort()
    q = lambda p: sds[min(len(sds) - 1, int(p * len(sds)))]
    k, mu, tau, rse = dersimonian_laird(items)
    return {"looks": len(sds), "sd_min": sds[0], "sd_q1": q(0.25), "sd_med": q(0.5), "sd_q3": q(0.75), "sd_max": sds[-1],
            "tau": tau, "tau_by_arm": {a: round(dersimonian_laird(i)[2], 4) for a, i in by_arm.items() if len(i) > 2}, "earned_sd_rank": below + 1, "pooled_mean": mu, "leaves": k, "rms_se": rse}


def leaf_reach(pc_path, asof, targets=(15, 89)):
    """Per sport: of router v2's calendar leaves (v1's 365, stored games_per_week from the W110.5 rate window), how many reach each target
    forward-games by the sport's season end at that rate. Leaf-level game counts, an UPPER bound for one arm (arms share games)."""
    pc = json.load(open(pc_path))
    out = {}
    for sport in ("NFL", "NBA", "NHL"):
        wk = max(0.0, (SEASON_END[sport] - asof).days / 7.0)
        ls = [x for x in pc if x["sport"] == sport]
        out[sport] = {"leaves": len(ls), "weeks_left": round(wk, 1), "median_games_per_week": sorted(x["games_per_week"] for x in ls)[len(ls) // 2],
                      "rates": sorted(x["games_per_week"] for x in ls)}
        for t in targets:
            out[sport]["reach_%d" % t] = sum(1 for x in ls if x["games_per_week"] * wk >= t)
    ratios = {}
    for e in EFFECTS:
        for sport in ("NFL", "NBA", "NHL"):
            both = [x["v1_weeks_at_%s" % e] / x["v2_weeks_at_%s" % e] for x in pc if x["sport"] == sport
                    and x.get("v1_weeks_at_%s" % e) and x.get("v2_weeks_at_%s" % e)]
            v1 = sum(1 for x in pc if x["sport"] == sport and x.get("v1_weeks_at_%s" % e) is not None)
            v2 = sum(1 for x in pc if x["sport"] == sport and x.get("v2_weeks_at_%s" % e) is not None)
            ratios["%s@%s" % (sport, e)] = {"v1_leaves_earned": v1, "v2_leaves_earned": v2,
                                            "median_v1_over_v2_weeks": (sorted(both)[len(both) // 2] if both else None), "paired": len(both)}
    return out, ratios


def leaves_reaching(reach_t, n):
    """Per sport: leaves whose stored games/week x weeks left in the season reach n forward games (an upper bound for one arm)."""
    return {sp: sum(1 for g in v["rates"] if g * v["weeks_left"] >= n) for sp, v in reach_t.items()}


def exec4_counts(path):
    """Fill COUNTS per arm x series from the look-1 artifact (judged cells only: >= 10 fills and >= 5 games). Nets are never read."""
    d = json.load(open(path))
    by = {}
    for c in d["cells"]:
        if c.get("judgeable"):
            by[(c["arm"], c["series"])] = by.get((c["arm"], c["series"]), 0) + c["n"]
    top = max(by.items(), key=lambda kv: kv[1])
    return {"top_cell": "%s %s" % top[0], "top_cell_fills": top[1], "judged_cells_fills": sum(by.values())}


# ---------------------------------------------------------------- the table
def build(asof, blob, blob_note, looks, reach_t, ratios, ex4, seqf):
    gpw = games_per_week(blob, asof)
    s_med = looks["sd_med"]
    tau = looks["tau"]
    T = []

    def row(**k):
        T.append(k)
        return k

    def mk(id, unit, n_rule, n_src, n_now, now_src, per_wk, wk_src, sport, asof_n=None, status="COLLECTING", sd=None, delta=None,
           extra=None, poolable=False, deff=1.0, group_seq=False):
        end = SEASON_END[sport]
        d, in_season, by_end = reach(asof, n_now, n_rule, per_wk, end, asof_n)
        base = {"id": id, "unit": unit, "judged_n": n_rule, "judged_n_src": n_src, "n_now": n_now, "n_now_src": now_src,
                "per_week": round(per_wk, 2) if per_wk else per_wk, "per_week_src": wk_src, "sport": sport,
                "earliest": d, "this_season": in_season, "units_by_season_end": (round(by_end) if by_end is not None else None),
                "season_end": end.isoformat(), "margin_to_n": (round(by_end / n_rule, 3) if (by_end is not None and n_rule) else None), "status": status, "sd": sd, "delta": delta, "poolable": poolable, "deff": deff,
                "group_seq": group_seq, "asof_n": (asof_n or asof).isoformat()}
        if extra:
            base.update(extra)
        return row(**base)

    nfl, nba, nhl = gpw.get("NFL", 0), gpw.get("NBA", 0), gpw.get("NHL", 0)
    # --- execution
    d3 = date(2026, 12, 3)
    mk("H-EXEC-4 named lead (2-6 h, all arms)", "fills (game-clustered, design factor 2 assumed)", 310, "PREREG s6: +0.10, sd 0.5, 155 independent x2",
       97, "LOOK_1.md: 97 fills / 26 games at look 1 (12-03)", 97 / 13 * 7, "LOOK_1.md: 97 lead fills in 13 days", "NBA", asof_n=d3,
       sd=S_CEIL, delta=0.10, deff=2.0, group_seq=True,
       extra={"note": "SUPPORTED needs the OBF lower bound above 0; next look 12-08. LOOK_1.md itself says ~2027-01-12 for 310; the constant-rate arithmetic here gives the date shown (their derivation is not in the file)."})
    mk("H-EXEC-4 arm x family cell (best-filled)", "fills", 1238, "PREREG s6: +0.05, 619 x2", ex4["top_cell_fills"],
       "look_1_obf.json counts, %s (judged cells only: a lower bound)" % ex4["top_cell"], ex4["top_cell_fills"] / 13 * 7, "same 13 days", "NBA", asof_n=d3,
       sd=S_CEIL, delta=0.05, deff=2.0, group_seq=True, poolable=True,
       extra={"note": "Every other arm x family cell fills slower, so its date is later than this one."})
    mk("H-EXEC-4 all fills pooled", "fills", 3436, "PREREG s6: +0.03, 1,718 x2", 294, "LOOK_1.md: 294 fills / 70 games", 294 / 13 * 7, "LOOK_1.md: 296 in 13 days",
       "NBA", asof_n=d3, sd=S_CEIL, delta=0.03, deff=2.0, group_seq=True)
    mk("H-EXEC-2 FADE crossing the spread", "games (settlement)", 3128, "power_ledger.json: sd 0.4948, cost 0.022", 20, "doctrine H-EXEC-2 (11-18)", 8.24,
       "power_ledger.json (/wk, as of 11-23)", "NBA", asof_n=date(2026, 11, 23), sd=0.4948, delta=0.022, extra={"note": "On CLV the ledger dates it 2026-12-01 only if H-MEAS-1 licenses CLV; it licensed 1 of 50 family cells, so that date is not earned."})
    mk("EXP-W119.3 FADE one tick inside", "resolved orders", 100, "PREREG minimum n; no outcome sd applies", 17, "power_ledger.json (as of 11-23)", 7.0,
       "power_ledger.json", "NBA", asof_n=date(2026, 11, 23), extra={"note": "n now is the 11-23 count; a fresh count needs a box read (counts only)."})
    mk("H-EXEC-5 placement rule (fill rate)", "orders per arm", 2108, "HYPOTHESIS_DOCTRINE II.3 (~24 d at the switch-on rate)", 0,
       "challenger OFF; switches on only after Look 2 is recorded and the operator approves", None, "no clock until switched on", "NBA", status="PRE-REGISTERED",
       extra={"note": "Net non-inferiority needs 15,462 fills per arm: not judgeable pooled in a year (registry)."})
    # --- leaf-level routing tests
    r = reach_t
    for sp in ("NFL", "NBA", "NHL"):
        pass
    mk("LEAF-MAP-V2-FWD (442 leaf-arm tests)", "forward games per leaf-arm", 15, "PREREG: minimum n, not power-derived", 0,
       "box read 12-05 17:34Z: 0 of 442 at n, max 4 games in any leaf", None, "leaf-level, see reach below", "NBA", sd=s_med, delta=0.05, poolable=True,
       extra={"reach": r, "note": "15 is a minimum; the net a leaf must show to clear zero at 15 games is large (see MDE)."})
    mk("LEAF-KEY-FAV-FWD", "position-games per (leaf, arm)", 15, "PREREG: minimum n, not power-derived", 0, "forward start 2026-12-05; not read", None,
       "leaf-level; the favoured-side key splits each v1 leaf, so per-leaf rate is at most the v1 leaf rate", "NBA", sd=s_med, delta=0.05, poolable=True,
       extra={"reach": r})
    mk("LEAF-MAP-FWD (113 leaves + 3 leads)", "forward games per leaf", 15, "PREREG: minimum n", 107, "registry: 107 of 113 leaves at n; 83 looks recorded, 29 pending",
       None, "scored once, never re-scored (PREREG)", "NFL", status="LOOKED", extra={"note": "First look held 12-05. Remaining: 29 pending reads (next run) and 6 leaves below n. A later look needs a new pre-registration."})
    # --- NFL depth
    for lab, nn, src, sdv in (("ladder 5c", 387, "PREREG s5: sd implied 0.396", 0.3956), ("side 5c", 619, "PREREG s5: sd 0.5", S_CEIL), ("ladder 3c", 1074, "PREREG s5", 0.3956 * 0 + 0.3956), ("side 3c", 1718, "PREREG s5: sd 0.5", S_CEIL)):
        delta = 0.05 if "5c" in lab else 0.03
        per_season = 91
        have = 25
        seasons = max(0, math.ceil((nn - have) / per_season))
        endyear = 2026 + seasons
        mk("H-DEPTH-NFL-V3-1 tercile leaf (%s)" % lab, "games per leaf", nn, src, have, "PREREG s6: ~25 games per tercile leaf in 2026", None,
           "PREREG s6: ~91 games per leaf per season", "NFL", status="PRE-REGISTERED", sd=sdv, delta=delta, poolable=True,
           extra={"earliest": "end of the %d season (Jan %d)" % (endyear, endyear + 1), "this_season": False, "seasons_to_n": seasons})
    # --- earned leaf
    qn, qs = 40, 0.1126
    mk("Earned leaf qualification (taker, filled games)", "games with a filled leaf order", qn, "QUAL DRAFT s4: sd 0.1126 x sqrt(39) from the look; +0.0448", 0,
       "no order placed yet; taker earliest 12-08 10:00Z", 13.0, "earned_leaf_read 12-05: 13.0 qualifying games a week (upper bound: needs every one filled)", "NFL",
       status="DRAFT", sd=qs, delta=0.0448, extra={"earliest": "2026-12-08 + 40 / 13 wk = %s at 100%% fill; needs >= %d%% of qualifying games filled to land by 01-10" % (add_weeks(date(2026, 12, 8), 40 / 13.0).isoformat(), math.ceil(100 * 40 / (13.0 * (SEASON_END['NFL'] - date(2026, 12, 8)).days / 7.0))),
                                                               "this_season": True, "note": "this-season only if >= 62% of qualifying games fill; the sd is from ~1-2 losses in 39 games (see sensitivity)."})
    mk("Earned leaf decay watch (ZERO / LOWER_BOUND)", "post-look games, weekly increments >= 5", 0, "PREREG decay watch: e-process, no judged n", 0, "0 post-look games at 12-05", 10.0,
       "PREREG: ~10 a week", "NFL", status="WATCH", extra={"earliest": "weekly from 12-10 (no verdict date)", "this_season": True,
       "note": "Power stated in its PREREG: ZERO alarms only on a full reversal; it does not alarm on a fall to 0 or -0.03 inside the season."})
    # --- in-play
    mk("EXP-NFLINPLAY-002 (T5, Q4 scoreboard) / -003 (Q1-Q4)", "games per cell (>= 300 priceable rows per cell also)", 40, "PREREG: judged n >= 40 games and >= 300 rows per cell",
       0, "CODE-READY, NO ROWS; first live Sunday 12-06 reads the timer", nfl, "box proof_calendar_read 12-05: NFL settled games, trailing 14 d / 2", "NFL", status="CODE-READY",
       extra={"note": "Games bound only. Rows per game per cell are not measurable offline, so the 300-row bound is not dated here. EXP-NFLINPLAY-001 (ESPN feed) is BLIND since 12-04 (GG-2037)."})
    mk("EXP-NHLINPLAY-001 / -002 / -003 (ARITH / final 5 min / FLOW)", "games per cell (>= 300 priceable rows per cell also)", 40, "PREREGs: judged n >= 40 games and >= 300 rows per cell",
       0, "001 install awaits approval; 003 behind PM_NHL_INPLAY_FLOW (OFF); 002 pre-registered", nhl, "box proof_calendar_read 12-05: NHL settled games, trailing 14 d / 2", "NHL",
       status="NOT RUNNING", extra={"note": "Games bound would clear in about a week of NHL games; the clock has not started (no rows)."})
    # --- calendar rows
    for sp, lab, nrule, left in (("NFL", "engine cells, second look (n=150)", 150, None),):
        pass
    # --- carried from the regenerated PROOF_CALENDAR (counts-only generator)
    cal = [
        {"id": "Engine cells NFL (12 cells + QB), second look", "unit": "judged games", "judged_n": 150, "judged_n_src": "EXP-037/EXP-NFL: second look n",
         "earliest": "2026-12-15 .. 2026-12-27", "this_season": True, "src": "PROOF_CALENDAR.md (box read 12-05)"},
        {"id": "Engine cells NBA T1/TT1 (2 cells), second look", "unit": "judged games", "judged_n": 400, "judged_n_src": "EXP-038 second look",
         "earliest": "2026-12-16 .. 2026-12-17", "this_season": True, "src": "PROOF_CALENDAR.md"},
        {"id": "Engine cells NBA player points (3 cells)", "unit": "judged games", "judged_n": 800, "judged_n_src": "EXP-039/040",
         "earliest": "no accrual in the trailing 14 d", "this_season": False, "src": "PROOF_CALENDAR.md"},
        {"id": "Engine cells NHL (9 cells)", "unit": "judged games", "judged_n": 2500, "judged_n_src": "EXP-036",
         "earliest": "2028-03-10 .. 2028-04-07 (4 cells not reached by 2029-01-01)", "this_season": False, "src": "PROOF_CALENDAR.md"},
        {"id": "Engine cells MLB (12 cells)", "unit": "judged games", "judged_n": 600, "judged_n_src": "EXP-037 (first look 150)",
         "earliest": "MLB idle; judged games begin 2027-03-01", "this_season": False, "src": "PROOF_CALENDAR.md"},
        {"id": "EXP-041 NFL market-anchored (pooled, 12 cells)", "unit": "games", "judged_n": 500, "judged_n_src": "EXP-041",
         "earliest": "2026 season alone cannot reach it; descriptive count 2027-01-10", "this_season": False, "src": "PROOF_CALENDAR.md"},
        {"id": "EXP-043 H-B ladder trigger (pooled)", "unit": "games", "judged_n": 7535, "judged_n_src": "EXP-043",
         "earliest": "not reached by 2029-01-01", "this_season": False, "src": "PROOF_CALENDAR.md"},
        {"id": "EXP-043 H-A (MLB totals, 2 cells)", "unit": "games", "judged_n": 284, "judged_n_src": "EXP-043 (284 / 61)",
         "earliest": "MLB idle until 2027-03-25", "this_season": False, "src": "PROOF_CALENDAR.md"},
        {"id": "EXP-045 NFL engine forward", "unit": "games", "judged_n": 165, "judged_n_src": "EXP-045 (MDE ~0.032 at 165)",
         "earliest": "2027-01-12 (dated, pre-registered); second look at 337 per family", "this_season": True, "src": "PROOF_CALENDAR.md"},
        {"id": "EXP-042 ride cells (10 of 11 live)", "unit": "games", "judged_n": "158 .. 1,367", "judged_n_src": "EXP-042",
         "earliest": "NFL cell 6 (408) and MLB cells: not reached by 2029-01-01 / MLB idle", "this_season": False, "src": "PROOF_CALENDAR.md"},
        {"id": "H-EDGE-1 NBA props (re-run)", "unit": "games per family", "judged_n": 234, "judged_n_src": "power_ledger.json (proxy sd 0.114)",
         "earliest": "2027-01-28", "this_season": True, "src": "POWER_LEDGER.md (11-23)"},
        {"id": "H-EDGE-1 NFL props (re-run)", "unit": "games per family", "judged_n": 234, "judged_n_src": "power_ledger.json (proxy sd 0.114)",
         "earliest": "2028-02-09", "this_season": False, "src": "POWER_LEDGER.md (11-23)"},
        {"id": "H-EDGE-3 NBA lineup confirmations", "unit": "events", "judged_n": 30, "judged_n_src": "power_ledger.json (minimum n)",
         "earliest": "2027-01-02", "this_season": True, "src": "POWER_LEDGER.md (11-23)"},
        {"id": "H-DEPTH-NBA S1/S2/S4 best leaf", "unit": "games per leaf", "judged_n": 238, "judged_n_src": "power_ledger.json (proxy sd 0.130)",
         "earliest": "2027-05-22", "this_season": False, "src": "POWER_LEDGER.md (11-23)"},
        {"id": "EXP-044 / 044b / 044c NBA engine blend", "unit": "games", "judged_n": "see doctrine", "judged_n_src": "doctrine Part II",
         "earliest": "2027-02-15 (cited)", "this_season": True, "src": "power_ledger.json cited"},
        {"id": "Router v2 (H-ROUTER-2) pooled + sequential", "unit": "leaves", "judged_n": "e-process 1/alpha and P(net>0) >= 0.90", "judged_n_src": "ROUTER_V2_PREREGISTRATION",
         "earliest": "at +0.05: first 2027-01-20; at +0.02: first 2027-07-21 (NHL)", "this_season": False,
         "src": "RESULT.md power calendar (stated effects, 11-11); 0 of 442 armed"},
        {"id": "Profit bands (D8 / D10)", "unit": "none (reads other tests)", "judged_n": "loose 10 / middle 10 / strict 15 held-out games", "judged_n_src": "profit_bands PREREG",
         "earliest": "no own clock: strict follows LEAF-MAP-FWD, realised follows H-EXEC-4 looks", "this_season": True, "src": "PREREG"},
    ]
    return {"asof": asof.isoformat(), "blob_note": blob_note, "games_per_week": gpw, "looks": looks, "tests": T, "carried": cal, "reach": reach_t,
            "router_v2_vs_v1": ratios, "seq": seqf, "exec4": ex4}


# ---------------------------------------------------------------- designs
def designs(tbl):
    """Arithmetic for each design on the tests that do not decide this season. Every n is units; dates use the row's own rate."""
    looks, seqf = tbl["looks"], tbl["seq"]
    tau, s_med = looks["tau"], looks["sd_med"]
    asof = date.fromisoformat(tbl["asof"])
    out = []
    ob, ms = seqf["obf"], seqf["msprt"]
    for t in tbl["tests"]:
        borderline = t.get("margin_to_n") is not None and 0.9 <= t["margin_to_n"] <= 1.1
        if t.get("sd") is None or t.get("delta") is None or (t["this_season"] is True and not borderline) or t["status"] in ("LOOKED",):
            continue
        sd, dl, deff = t["sd"], t["delta"], t.get("deff", 1.0)
        base_n = n_fixed(sd, dl) * deff
        e = {"id": t["id"], "sd": sd, "delta": dl, "n_fixed": round(base_n), "n_frozen": t["judged_n"]}
        rate = t.get("per_week")
        end = date.fromisoformat(t["season_end"])
        n0 = t["n_now"]
        asof_n = date.fromisoformat(t["asof_n"])
        # (a) partial pooling toward the measured cross-leaf tau (leaf-level tests only)
        if t.get("poolable"):
            na, fp = post_rule(sd, dl, tau)
            e["a"] = {"n": (na * deff if na else None), "false_claim_at_null": fp, "borrowed_games": round(sd ** 2 / tau ** 2),
                      "ratio_to_fixed": (na / n_fixed(sd, dl) if na else None)}
        # (b) sequential: mSPRT / OBF on data after a dated amendment (running tests restart their count)
        restart = t.get("group_seq", False)
        nb = ms["inflation"] * base_n if ms["inflation"] else None
        e["b"] = {"n80_msprt": nb, "asn_at_effect": ms["asn_at_theta"] / seqf["fixed"] * base_n, "asn_at_2x_effect": ms["asn_at_2theta"] / seqf["fixed"] * base_n,
                  "n_obf_max": ob["inflation"] * base_n, "restarts_count": restart}
        # (c) bigger effect the test is powered for: delta x 2 and the merge arithmetic
        e["c"] = {"n_at_2x_effect": n_fixed(sd, 2 * dl) * deff, "n_at_4x_effect": n_fixed(sd, 4 * dl) * deff}
        # dates
        def d_of(n, start_n=n0, start=asof_n):
            if n is None or not rate:
                return None
            return reach(asof, start_n, n, rate, end, start)[0]
        e["dates"] = {"frozen": t["earliest"], "a": (d_of(e["a"]["n"]) if "a" in e else None), "b_msprt": d_of(nb, 0 if restart else n0, asof if restart else asof_n),
                      "b_asn_effect": d_of(e["b"]["asn_at_effect"], 0 if restart else n0, asof if restart else asof_n),
                      "b_asn_2x": d_of(e["b"]["asn_at_2x_effect"], 0 if restart else n0, asof if restart else asof_n),
                      "c_2x": d_of(e["c"]["n_at_2x_effect"]), "c_4x": d_of(e["c"]["n_at_4x_effect"])}
        if tbl.get("reach") and t["id"].startswith(("LEAF-MAP-V2", "LEAF-KEY")):
            e["leaf_counts"] = {k: leaves_reaching(tbl["reach"], v) for k, v in
                                (("frozen_15", 15), ("a", e["a"]["n"]), ("b_obf_max", e["b"]["n_obf_max"]), ("b_msprt", e["b"]["n80_msprt"]),
                                 ("b_asn_2x", e["b"]["asn_at_2x_effect"]), ("c_2x", e["c"]["n_at_2x_effect"]), ("fixed", e["n_fixed"]))}
        if t.get("seasons_to_n") is not None:
            def yr(n):
                if n is None:
                    return None
                k = max(0, math.ceil((n - 25) / 91.0))
                return "end of %d season" % (2026 + k)
            ns = {"frozen": t["judged_n"], "a": (e.get("a") or {}).get("n"), "b_obf_max": e["b"]["n_obf_max"], "b_msprt": e["b"]["n80_msprt"],
                  "b_asn_2x": e["b"]["asn_at_2x_effect"], "c_2x": e["c"]["n_at_2x_effect"], "c_4x": e["c"]["n_at_4x_effect"],
                  "measured_sd": n_fixed(s_med, dl)}
            e["season_dates"] = {k: yr(v) for k, v in ns.items()}
            e["season_ns"] = {k: (round(v) if v else None) for k, v in ns.items()}
        out.append(e)
    # leaf-pair tests have no rate on the row; give the per-sport reach counts instead
    # coarser-leaf break-even: merge m leaves, fraction f of merged games carry the effect: weeks ratio = 1 / (m f^2)
    merge = {m: round(1 / math.sqrt(m), 3) for m in (2, 3, 4, 8)}
    return {"rows": out, "coarse_breakeven_f": merge,
            "mde_at_n": {str(n): round((Z_A + Z_B) * s_med / math.sqrt(n), 3) for n in (15, 39, 89, 139, 387)},
            "n_by_effect": {"%.2f" % dl: {"sd_%.2f" % sd: round(n_fixed(sd, dl)) for sd in (0.11, s_med, S_CEIL)} for dl in (0.02, 0.03, 0.05, 0.10)}}


# ---------------------------------------------------------------- markdown
def _f(x, nd=0):
    return "n/a" if x is None else (f"{x:,.{nd}f}")


def render_md(tbl):
    asof = tbl["asof"]
    L, D, Q = tbl["looks"], tbl["designs"], tbl["seq"]
    ob, ms = Q["obf"], Q["msprt"]
    T = {t["id"]: t for t in tbl["tests"]}
    rows = D["rows"]
    by = {r["id"]: r for r in rows}
    sm, tau = L["sd_med"], L["tau"]
    nf = lambda sd, d: n_fixed(sd, d)
    decide = [t["id"] for t in tbl["tests"] if t["this_season"] is True] + [c["id"] for c in tbl["carried"] if c["this_season"]]
    cannot = [t["id"] for t in tbl["tests"] if t["this_season"] is False] + [c["id"] for c in tbl["carried"] if not c["this_season"]]
    lead = T["H-EXEC-4 named lead (2-6 h, all arms)"]
    lead_ms = ms["inflation"] * 310
    lead_ms_date = add_weeks(date.fromisoformat(asof) + timedelta(days=3), lead_ms / lead["per_week"]).isoformat()
    pair = by["LEAF-MAP-V2-FWD (442 leaf-arm tests)"]
    lc = pair["leaf_counts"]
    v3 = [r for r in rows if r["id"].startswith("H-DEPTH-NFL-V3-1")]
    e1 = {k: v for k, v in tbl["router_v2_vs_v1"].items()}
    q40 = {q: nf(math.sqrt(q * (1 - q)), 0.0448) for q in (0.024, 0.05)}
    o = []
    o += [f"# Step-back W150.1: which tests can decide this season, and which designs would let more of them (as of {asof})", "",
          "**Last reviewed:** %s. Generated by `stepback_w150_1.py` from the files named in section 5; never typed by hand. Extends `POWER_LEDGER.md`." % asof,
          "Nothing here is pre-registered, amended or routed. No PREREG, LOOKS.json or frozen file was edited. A design below applies only to data after a dated amendment the operator approves.", "",
          "## 1. One page (3 minutes)", "",
          "**Headline.** %d of the open tests can reach their frozen n inside the 2026-27 seasons (NFL 01-10, NBA 04-12, NHL 04-17); %d cannot. The ones that can are mostly execution and in-play tests that count fills or games, not the leaf-routing tests that carry the \"first earned arm\" question." % (len(decide), len(cannot)),
          "", "- **Can decide this season (dated):** H-EXEC-4 named lead (310 fills, ~%s at today's fill rate; look 12-08 is the next look), EXP-W119.3 (100 orders, ~2027-02-14), EXP-045 (look 2027-01-12), NFL engine cells second look (12-15 .. 12-27), NBA cells (12-16), earned-leaf qualification (40 filled games, only if about two thirds of the ~13 qualifying games a week fill), NFL in-play 002/003 (40 games ~%s if rows are captured), LEAF-MAP-FWD's remaining 29 reads." % (lead["earliest"], T["EXP-NFLINPLAY-002 (T5, Q4 scoreboard) / -003 (Q1-Q4)"]["earliest"]),
          "- **Cannot:** every leaf-routing test. LEAF-MAP-V2-FWD and LEAF-KEY-FAV-FWD judge at 15 games, but a leaf at 15 games can only show a net of about %s per contract (80%% power, sd %.2f); to see +0.05 it needs ~%s games, and the stored leaf rates reach that in only %d / %d / %d leaves (NFL / NBA / NHL) by season end. NFL v3 splits: end of 2030 at the earliest (PREREG), 2029 if the sd were the measured %.2f instead of the 0.5 ceiling. H-EXEC-4 pooled and per-cell: %s / %s at the current rate. H-EXEC-2: %s on settlement." % (
              _f(D["mde_at_n"]["15"], 2), sm, _f(nf(sm, 0.05)), lc["fixed"]["NFL"], lc["fixed"]["NBA"], lc["fixed"]["NHL"], sm, T["H-EXEC-4 all fills pooled"]["earliest"],
              T["H-EXEC-4 arm x family cell (best-filled)"]["earliest"] + " (knife-edge)", T["H-EXEC-2 FADE crossing the spread"]["earliest"]),
          "- **Why one leaf in three months.** Across the 83 recorded LEAF-MAP-FWD looks, per-game sd of a leaf's net has median %.2f (quartiles %.2f-%.2f, range %.2f-%.2f); at ~44 games that is a standard error near 0.03. The cross-leaf spread of true nets is small (tau %.3f), so most leaves are indistinguishable from zero and the one BH-rejected leaf has sd 0.113, rank %d lowest of the 83. Treat that sd with care: it rests on one or two losses in 39 games (section 4)." % (sm, L["sd_q1"], L["sd_q3"], L["sd_min"], L["sd_max"], tau, L["earned_sd_rank"]),
          "", "**Three designs, with arithmetic** (sd %.2f measured median; effects +0.02 / +0.05 are router v2's stated ones)." % sm, "",
          "| Design | What it buys | What it costs | New earliest dates | PREREGs it touches |", "|---|---|---|---|---|",
          "| (a) Partial pooling | Borrows ~sd^2/tau^2 = %s games per leaf (tau %.3f measured), but the P(net>0) >= 0.90 rule then needs %s games for +0.05 against %s unpooled (%.2fx): it does **not** speed an effect larger than ~1.3 tau, it protects the null (false claims %.1f%%). At +0.03 it is %.2fx. Router v2 already pools: v1 / v2 median weeks at +0.05 is %.1fx NBA, %.1fx NFL, %.1fx NHL for leaves that earn at all; at +0.02 v1 earns 0 leaves and v2 12. H-EXEC-4 pre-registers shrinkage but Look 1 did not apply it. | The leaf's own effect is no longer tested alone; a leaf far from the pool (>2 tau) is delayed, not found. | No date moves at +0.05 (%s games -> %s). NFL v3 ladder 3c: %s -> %s. | LEAF-MAP-V2-FWD, LEAF-KEY-FAV-FWD, H-DEPTH-NFL-V3-1 (via router v2 pooling), H-EXEC-4 s3.3 |" % (
              _f(sm ** 2 / tau ** 2), tau, _f(pair["a"]["n"]), _f(pair["n_fixed"]), pair["a"]["ratio_to_fixed"], 100 * pair["a"]["false_claim_at_null"],
              v3[2]["a"]["ratio_to_fixed"], e1["NBA@0.05"]["median_v1_over_v2_weeks"], e1["NFL@0.05"]["median_v1_over_v2_weeks"], e1["NHL@0.05"]["median_v1_over_v2_weeks"],
              _f(pair["n_fixed"]), _f(pair["a"]["n"]), v3[2]["season_dates"]["frozen"], v3[2]["season_dates"]["a"]),
          "| (b) Sequential, always valid | Weekly looks with no spending plan. mSPRT (half-normal mixture): 80%% power needs %.2fx the fixed n, mean n %.2fx at the assumed effect, **%.2fx if the effect is double**; false claims at 0 are %.1f%%. OBF (what H-EXEC-4 uses, 5 looks): max n %.2fx, mean n %.2fx at the effect, %.2fx at double. So it buys **speed only if the true effect is bigger than assumed**, and validity under peeking either way. | At the assumed effect it is later, not earlier. Switching a running test restarts its count: the H-EXEC-4 lead would drop its 97 fills and reach mSPRT 80%% power (%s fills) about %s. | Double effect: H-EXEC-4 pooled %s (frozen %s); NFL v3 ladder 3c %s (frozen %s); H-EXEC-2 %s. | H-EXEC-4 (already group-sequential: amendment only if mSPRT replaces OBF), any new PREREG |" % (
              ms["inflation"], ms["asn_at_theta"] / Q["fixed"], ms["asn_at_2theta"] / Q["fixed"], 100 * ms["false_claim_at_0"], ob["inflation"], ob["asn_at_theta"] / Q["fixed"], ob["asn_at_2theta"] / Q["fixed"],
              _f(lead_ms), lead_ms_date, by["H-EXEC-4 all fills pooled"]["dates"]["b_asn_2x"], by["H-EXEC-4 all fills pooled"]["dates"]["frozen"],
              v3[2]["season_dates"]["b_asn_2x"], v3[2]["season_dates"]["frozen"], by["H-EXEC-2 FADE crossing the spread"]["dates"]["b_asn_2x"]),
          "| (c) Larger effect or coarser leaf | n goes as 1/effect^2: a test powered for 2x the effect needs 1/4 the games, 4x needs 1/16. NFL v3 ladder 3c at 2x (+0.06): %s games (%s). H-EXEC-4 pooled at +0.06: %s fills (%s). A coarser leaf merging m leaves wins only if the effect is shared by more than 1/sqrt(m) of the merged games: m=2 -> %.0f%%, m=4 -> %.0f%%, m=8 -> %.0f%%. | The test no longer asks about the small effect it was written for: \"earned\" would mean an effect of at least that size, and a smaller true effect is invisible. H-ROUTER-4 already found coarse leaves 6-40 weeks **later** on settlement. | NFL v3 ladder 3c: %s; H-EXEC-4 pooled: %s; leaf pairs at 2x (+0.10): leaves reaching n by season end NFL / NBA / NHL = %d / %d / %d. | H-DEPTH-NFL-V3-1, H-EXEC-4 s6, leaf-key and leaf-map tests (new PREREG) |" % (
              _f(v3[2]["c"]["n_at_2x_effect"]), v3[2]["season_dates"]["c_2x"], _f(by["H-EXEC-4 all fills pooled"]["c"]["n_at_2x_effect"]), by["H-EXEC-4 all fills pooled"]["dates"]["c_2x"],
              100 * D["coarse_breakeven_f"][2], 100 * D["coarse_breakeven_f"][4], 100 * D["coarse_breakeven_f"][8],
              v3[2]["season_dates"]["c_2x"], by["H-EXEC-4 all fills pooled"]["dates"]["c_2x"], pair["leaf_counts"]["c_2x"]["NFL"], pair["leaf_counts"]["c_2x"]["NBA"], pair["leaf_counts"]["c_2x"]["NHL"]),
          "", "**The window's recommendation, as options (not decisions).**",
          "1. **Start the clocks that are not running.** The largest gain in tests decided this season is not a statistic: NHL in-play (001 install awaits approval, 003 OFF) needs ~1 week of NHL games to reach 40 games (%s games a week), and NFL in-play 002/003's first live Sunday is 12-06 (whether the flip happened is not verified here). Cost: an install approval (yours)." % _f(tbl["games_per_week"]["NHL"], 1),
          "2. **Re-register NFL v3 with the measured sd** (a new PREREG, data after its date only): the 0.5 ceiling is %.1fx the measured median variance; at %.2f the ladder-3c leaf moves from end of 2038 to %s. Cost: it replaces a ceiling with a measurement from other cells' leaves (not v3's own), so it needs its own justification." % ((S_CEIL / sm) ** 2, sm, v3[2]["season_dates"]["measured_sd"]),
          "3. **Report power beside every 15-game leaf test** (a note on the next look's output, no rule change): a leaf at 15 games can show only |net| >= %s. This changes how an \"earned\" or \"closed\" look reads, not what is tested." % _f(D["mde_at_n"]["15"], 2),
          "4. **Leave the rest as is.** The leaf-routing tests read out in 2027; the cost is one more year of one earned leaf. This is the do-nothing option and it is consistent with the frozen rules.",
          "My lean: 1, 3 and (when you want it) 2. Sequential and pooling do not move dates at the assumed effects; they are for validity, not for speed.", "",
          "## 2. Every open pre-registered test", "",
          "Unit and judged n come from the PREREG named in the row. Rate = games or fills per week from counts only. \"This season\" = by the sport's 2026-27 regular season end (playoffs not counted). Games / week from the box read of 2026-12-05: NFL %s, NBA %s, NHL %s." % (_f(tbl["games_per_week"]["NFL"], 1), _f(tbl["games_per_week"]["NBA"], 1), _f(tbl["games_per_week"]["NHL"], 1)),
          "", "| Test | Unit | Judged n (source) | n now (source) | /wk (source) | Earliest decision | This season? | Note |", "|---|---|---|---|---|---|---|---|"]
    for t in tbl["tests"]:
        flag = "yes" if t["this_season"] is True else "no"
        if t.get("margin_to_n") is not None and 0.9 <= t["margin_to_n"] <= 1.1:
            flag += " (knife-edge: %s of n by season end)" % _f(t["units_by_season_end"])
        o.append("| %s | %s | %s (%s) | %s (%s) | %s (%s) | %s | %s | %s |" % (t["id"], t["unit"], _f(t["judged_n"]) if isinstance(t["judged_n"], (int, float)) else t["judged_n"], t["judged_n_src"],
                                                                         _f(t["n_now"]), t["n_now_src"], _f(t["per_week"], 1) if t["per_week"] else "none", t["per_week_src"],
                                                                         t["earliest"] or "no date", flag, t.get("note", "")))
    for c in tbl["carried"]:
        o.append("| %s | %s | %s (%s) | carried | carried | %s | %s | source: %s |" % (c["id"], c["unit"], c["judged_n"] if isinstance(c["judged_n"], str) else _f(c["judged_n"]), c["judged_n_src"], c["earliest"], "yes" if c["this_season"] else "no", c["src"]))
    o += ["", "## 3. The three designs, test by test (arithmetic)", "",
          "n = ((z_a + z_b) sd / effect)^2 x design factor, one-sided 0.05, 80%% power. Sequential factors are Monte Carlo (%s paths, seed %d); expect +-2%% on each factor." % (_f(Q["paths"]), Q["seed"]), "",
          "| Test | sd, effect | Fixed n | (a) pooled n | (b) OBF max / mSPRT n80 / mean n at 2x effect | (c) n at 2x effect | Dates: frozen / (a) / (b) mean at 2x / (c) 2x |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        dd = r.get("season_dates") or r["dates"]
        key = ("frozen", "a", "b_asn_2x", "c_2x")
        o.append("| %s | %.3f, %.3f | %s | %s | %s / %s / %s | %s | %s |" % (r["id"], r["sd"], r["delta"], _f(r["n_fixed"]), _f((r.get("a") or {}).get("n")),
                 _f(r["b"]["n_obf_max"]), _f(r["b"]["n80_msprt"]), _f(r["b"]["asn_at_2x_effect"]), _f(r["c"]["n_at_2x_effect"]),
                 " / ".join(str(dd.get(k)) for k in key)))
    o += ["", "Leaf-pair tests (no single rate): leaves, of those with a stored rate, whose games reach n by season end (NFL / NBA / NHL; an upper bound for one arm):", "",
          "| n | NFL | NBA | NHL |", "|---|---|---|---|"]
    for k, lab in (("frozen_15", "frozen 15"), ("fixed", "%s (+0.05, fixed)" % _f(pair["n_fixed"])), ("a", "pooled %s" % _f(pair["a"]["n"])),
                   ("b_obf_max", "OBF max %s" % _f(pair["b"]["n_obf_max"])), ("b_msprt", "mSPRT n80 %s" % _f(pair["b"]["n80_msprt"])),
                   ("b_asn_2x", "mean n at 2x effect %s" % _f(pair["b"]["asn_at_2x_effect"])), ("c_2x", "n at +0.10 %s" % _f(pair["c"]["n_at_2x_effect"]))):
        o.append("| %s | %d of %d | %d of %d | %d of %d |" % (lab, lc[k]["NFL"], tbl["reach"]["NFL"]["leaves"], lc[k]["NBA"], tbl["reach"]["NBA"]["leaves"], lc[k]["NHL"], tbl["reach"]["NHL"]["leaves"]))
    o += ["", "n by effect and sd (independent games, no design factor):", "", "| effect | sd 0.11 | sd %.2f (measured median) | sd 0.50 (PREREG ceiling) |" % sm, "|---|---|---|---|"]
    for k, v in D["n_by_effect"].items():
        o.append("| +%s | %s | %s | %s |" % (k, *[_f(x) for x in v.values()]))
    o += ["", "## 4. What the numbers rest on", "",
          "- **sd per game (%d looks):** %.3f median from each recorded LEAF-MAP-FWD look as (hi90 - lo90) / (2 x 1.645) x sqrt(games). These are bootstrap intervals; a win-heavy leaf with few losses understates sd (the defect W116.1 fixed in the e-process). The earned leaf's 0.113 ranks %d lowest of the %d: at a true loss rate of 2.4%% or 5%% on an ~88c buy its sd is ~0.15 or ~0.22, and its judged n would be %s or %s games instead of 40. Not verified; derived from the decay-watch PREREG's own payoff (-0.88 on a loss)." % (L["looks"], sm, L["earned_sd_rank"], L["looks"], _f(q40[0.024]), _f(q40[0.05])),
          "- **tau %.4f** is DerSimonian-Laird over %d leaf looks (pooled mean %+.4f); tau by arm: %s." % (tau, L["leaves"], L["pooled_mean"], ", ".join("%s %.3f" % kv for kv in sorted(L["tau_by_arm"].items()))),
          "- **router v2 vs v1 weeks** are read from `power_calendar.json` as stored (stated +0.02 / +0.05; no posterior mean was used and `calendar.py` was not re-run).",
          "- **Fill and game rates are counts.** H-EXEC-4 rates use LOOK_1.md's 13 days; the best cell's count uses `look_1_obf.json` judged cells only (a lower bound). No net, mean or interval of any unreached test was read.",
          "- **The box read** of 2026-12-05T22:20Z was cut by the box's 60 KB bound in the middle of `archive_games_per_day` (9,099 bytes). Cells are intact; archive days before 2026-09-14 are dropped, which no frozen hypothesis reads (freezes are 2026-10-22 and later). %s." % tbl["blob_note"],
          "", "## 5. Sources", "",
          "`HYPOTHESIS_DOCTRINE.md` Part II; `PROOF_CALENDAR.md` (regenerated this session from the box read above); `exec_fills/PREREG.md`, `LOOK_1.md`, `look_1_obf.json`; `leaf_map_v2/PREREG.md`, `POT_ADDENDUM.md`; `leaf_key_fav/PREREG.md`; `nfl_v3_splits/PREREG.md`; `earned_leaf/*`; `profit_bands/PREREG.md`; EXP-NFLINPLAY-002 / -003, EXP-NHLINPLAY PREREGs; `retro_route/LEAF_MAP_FORWARD_LOOKS.json`; `evidence_design/RESULT.md`, `power_calendar.json`; `power_ledger.json`, `variance_measurements.json`.", ""]
    return "\n".join(o)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asof", default=date.today().isoformat())
    ap.add_argument("--blob", default=os.path.join(REPO, "04_EXECUTION/BOX_TASKS/results/20261205T222021Z_proof_calendar_read.md"))
    ap.add_argument("--paths", type=int, default=20000)
    ap.add_argument("--out", default="edge_location/power_ledger/stepback_w150_1.json")
    a = ap.parse_args()
    asof = date.fromisoformat(a.asof)
    blob, note = load_blob(a.blob)
    looks = leaf_look_stats(os.path.join(REPO, "12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json"))
    reach_t, ratios = leaf_reach(os.path.join(REPO, "12_EXPLORATORY/evidence_design/power_calendar.json"), asof)
    ex4 = exec4_counts(os.path.join(REPO, "12_EXPLORATORY/edge_location/exec_fills/look_1_obf.json"))
    seqf = sequential_factors(paths=a.paths)
    tbl = build(asof, blob, note, looks, reach_t, ratios, ex4, seqf)
    tbl["designs"] = designs(tbl)
    with open(safe_out(a.out), "w") as fh:
        json.dump(tbl, fh, indent=1, default=str)
    with open(safe_out("edge_location/power_ledger/STEPBACK_W150_1.md"), "w") as fh:
        fh.write(render_md(tbl))
    print("wrote", a.out, "| tests", len(tbl["tests"]), "| carried", len(tbl["carried"]), "| blob:", note)


if __name__ == "__main__":
    main()
