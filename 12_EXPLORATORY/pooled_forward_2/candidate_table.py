#!/usr/bin/env python3
"""W156.2: the H-POOLED-2 candidate table (totals and moneylines, NFL / NBA / NHL). Local analysis, NOT a box job, no ledger read.

Inputs are committed files only: W110.5's held-out family x arm tables (retro_route/results.json, results_extra.json: held out to the v1 map fit, the later
30% of games, before the 2026-11-12 freeze), power_table.py (the sequential design and its constants), STEPBACK_W150_1's games per week. No forward row of any
COMMON_RULES_W156 rule-3 test is read or computed. Statuses of tests (closed / live) are quoted from HYPOTHESIS_DOCTRINE, never computed here.

sd is the ROW-pooled, game-clustered scale from each cell's 90% bootstrap interval (power_table.family_sd's recipe): the same label GG-2076 puts on H-POOLED-1's
0.287. It is not the equal-weight per-game sd of a pooled statistic. A candidate that qualified would need that read before any freeze.
Seed 20261209 (the power table's), 1,000,000 paths: the alpha = 0.025 boundaries are new; alpha = 0.05 must reproduce power_table.json's psi (checked, printed).
"""
import json
import math
import os
import sys
from datetime import date, timedelta

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pooled_forward_1"))
sys.path.insert(0, os.path.join(HERE, ".."))
import power_table as pt  # noqa: E402
from _fence import safe_out  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SPORTS = ("NFL", "NBA", "NHL")
CLASSES = ("GAME_TOTAL", "TEAM_TOTAL", "MONEYLINE")
ARMS = ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM", "POT_OF_GOLD", "MOMENTUM_OPEN")
F2 = date(2026, 12, 21)        # first Monday after H-POOLED-1's F (12-14) and a window approval of a draft; every date below moves with the real F2
FRACTION_CAP = 1.0
ALPHAS = {"0.05": 0.05, "0.025": 0.025}   # H-POOLED-2's one-sided alpha; H-POOLED-1's 0.05 is frozen, so only this one can carry a family-wise adjustment


def load():
    main = json.load(open(os.path.join(ROOT, "12_EXPLORATORY", "retro_route", "results.json")))["reference_heldout_all_rows"]
    extra = json.load(open(os.path.join(ROOT, "12_EXPLORATORY", "retro_route", "results_extra.json")))["extra_arms"]["family"]
    return main, extra


def psi_for(alpha):
    """Standardised drift for 80% power at the last of 5 looks, OBF-type spending at one-sided `alpha` (power_table's machinery, patched alpha)."""
    old = pt.ALPHA
    pt.ALPHA = alpha
    try:
        rng = np.random.default_rng(pt.SEED)
        t, cs, Z = pt.boundaries(rng)
        psi = pt.solve(lambda p: pt.cum_cross(Z, cs, p, pt.K - 1))
        return psi, [round(c, 3) for c in cs]
    finally:
        pt.ALPHA = old


def games_by(d, rates):
    tot = 0.0
    for s, r in rates.items():
        days = max(0, (min(d, pt.SEASON_END[s]) - F2).days)
        tot += r / 7.0 * days
    return tot


def date_of(n, rates):
    last = max(pt.SEASON_END[s] for s in rates)
    if games_by(last, rates) < n:
        return None
    lo, hi = F2, last
    while (hi - lo).days > 0:
        mid = lo + timedelta(days=(hi - lo).days // 2)
        if games_by(mid, rates) >= n:
            hi = mid
        else:
            lo = mid + timedelta(days=1)
    return hi


def cell(main, extra, sport, klass, arm):
    fam = "%s|%s_%s" % (sport, sport, klass)
    src = "main" if arm in main.get(fam, {}) else ("extra" if arm in extra.get(fam, {}) else None)
    if src is None:
        return None
    s = (main if src == "main" else extra)[fam][arm]
    se = (s["hi"] - s["lo"]) / (2 * pt.Z90)
    famgames = max(v["games"] for v in main[fam].values())
    return {"sport": sport, "mean": s["mean"], "lo90": s["lo"], "hi90": s["hi"], "games": s["games"], "rows": s["n"], "se": se, "sd": se * math.sqrt(s["games"]),
            "frac_games_with_position": min(FRACTION_CAP, s["games"] / famgames), "source": "results.json" if src == "main" else "results_extra.json"}


# Overlap with closed or live hypotheses, quoted from HYPOTHESIS_DOCTRINE (status text, not recomputed here).
def overlap(klass, arm):
    o = []
    if arm == "RIDE" and klass in ("MONEYLINE", "TEAM_TOTAL"):
        o.append("H-EDGE-5 (RIDE the favourite at the close, ML and team total; CLOSED 11-24, 0 of 7 testable cells net > 0; 2025-26 history, wholly before any forward start)")
    if arm == "RIDE" and klass == "MONEYLINE":
        o.append("LEAF-MAP-FWD family lead NFL ML RIDE (scored 12-05, spans 0, CLOSED)")
    if arm == "MOMENTUM" and klass == "MONEYLINE":
        o.append("LEAF-MAP-FWD family lead NHL ML MOMENTUM (scored 12-05, spans 0, CLOSED)")
    if arm == "MODEL_FADE":
        o.append("H-POOLED-1 mechanism (MODEL_FADE pooled; disjoint families, same games)")
    o.append("LEAF-MAP-FWD / LEAF-MAP-V2-FWD / LEAF-KEY-FAV-FWD leaf-level reads of the same families (live; per leaf, never pooled)")
    return o


# Backward leads already scored forward on 12-05 and CLOSED (HYPOTHESIS_DOCTRINE LEAF-MAP-FWD row): a candidate resting on one is re-pooled without that sport.
# DISCLOSURE: this "ex closed lead" variant was added after the first table was seen (it is not a pre-stated rule); both numbers are printed.
CLOSED_LEAD_SPORT = {("MONEYLINE", "RIDE"): "NFL", ("MONEYLINE", "MOMENTUM"): "NHL", ("MONEYLINE", "MOMENTUM_OPEN"): "NHL"}


def build():
    main, extra = load()
    psis = {a: psi_for(v) for a, v in ALPHAS.items()}
    repro = json.load(open(os.path.join(HERE, "..", "pooled_forward_1", "power_table.json")))["psi_design"]
    out = {"as_of": "2026-12-09", "F2_assumed": F2.isoformat(), "psi_by_alpha": {a: {"psi": round(p[0], 4), "boundaries_z": p[1]} for a, p in psis.items()},
           "psi_alpha_0.05_reproduces_power_table_json": [round(psis["0.05"][0], 4), repro], "games_per_week": pt.GAMES_PER_WEEK,
           "season_end": {k: v.isoformat() for k, v in pt.SEASON_END.items()}, "candidates": []}
    for klass in CLASSES:
        for arm in ARMS:
            cells = [c for c in (cell(main, extra, s, klass, arm) for s in SPORTS) if c]
            if len(cells) < 2:
                continue
            ex = CLOSED_LEAD_SPORT.get((klass, arm))
            variants = [("all", cells)] + ([("ex_closed_lead_" + ex, [c for c in cells if c["sport"] != ex])] if ex else [])
            for vname, cells in variants:
                out["candidates"].append(one(vname, klass, arm, cells, psis))
    out["qualifying_at_alpha_0.05"] = [(r["class"], r["arm"], r["variant"]) for r in out["candidates"] if r["by_alpha"]["0.05"]["backward_net_is_visible"]]
    out["qualifying_at_alpha_0.025"] = [(r["class"], r["arm"], r["variant"]) for r in out["candidates"] if r["by_alpha"]["0.025"]["backward_net_is_visible"]]
    return out


def one(vname, klass, arm, cells, psis):
    if True:
        if True:
            rates = {c["sport"]: pt.GAMES_PER_WEEK[c["sport"]] * c["frac_games_with_position"] for c in cells}
            sd = math.sqrt(sum(rates[c["sport"]] * c["sd"] ** 2 for c in cells) / sum(rates.values()))
            G = sum(c["games"] for c in cells)
            mean = sum(c["mean"] * c["games"] for c in cells) / G
            se = math.sqrt(sum((c["games"] / G) ** 2 * c["se"] ** 2 for c in cells))
            row = {"variant": vname, "class": klass, "arm": arm, "sports": [c["sport"] for c in cells], "per_sport": {c["sport"]: {k: (round(c[k], 4) if isinstance(c[k], float) else c[k]) for k in
                   ("mean", "lo90", "hi90", "games", "rows", "sd", "frac_games_with_position", "source")} for c in cells},
                   "backward_pooled_net": round(mean, 4), "backward_pooled_lo90": round(mean - pt.Z90 * se, 4), "backward_pooled_hi90": round(mean + pt.Z90 * se, 4),
                   "backward_games": G, "sd_row_scale": round(sd, 3), "games_per_week": round(sum(rates.values()), 1), "by_alpha": {}, "overlap": overlap(klass, arm)}
            for a, (psi, _) in psis.items():
                n_max = int(math.ceil((psi * sd / pt.DELTA_DESIGN) ** 2))
                d = date_of(n_max, rates)
                n_av = int(games_by(max(pt.SEASON_END[s] for s in rates), rates))
                detect = psi * sd / math.sqrt(n_av) if n_av else None
                row["by_alpha"][a] = {"n_max_for_+0.03": n_max, "decision_date_expected": d.isoformat() if d else None, "games_through_season_end": n_av,
                                      "smallest_net_seen_at_season_end_80pct": round(detect, 4) if detect else None,
                                      "backward_net_is_visible": bool(detect and mean >= detect and mean > 0)}
            row["backward_interval_excludes_zero_above"] = bool(mean - pt.Z90 * se > 0)
            return row


def main():
    doc = build()
    json.dump(doc, open(safe_out(os.path.join(HERE, "candidate_table.json")), "w"), indent=1, sort_keys=True)
    print(json.dumps({k: doc[k] for k in ("psi_by_alpha", "psi_alpha_0.05_reproduces_power_table_json", "qualifying_at_alpha_0.05", "qualifying_at_alpha_0.025")}, indent=1))
    for r in doc["candidates"]:
        a = r["by_alpha"]["0.05"]
        print("%-10s %-14s %-18s net %+.4f [%+.3f,%+.3f] G %3d sd %.3f gpw %5.1f n_max %5d date %s season_n %5d detect %.4f visible %s" % (
            r["class"], r["arm"], r["variant"], r["backward_pooled_net"], r["backward_pooled_lo90"], r["backward_pooled_hi90"], r["backward_games"], r["sd_row_scale"], r["games_per_week"],
            a["n_max_for_+0.03"], a["decision_date_expected"], a["games_through_season_end"], a["smallest_net_seen_at_season_end_80pct"] or -1, a["backward_net_is_visible"]))


if __name__ == "__main__":
    main()


def render(doc):
    L = ["# H-POOLED-2 candidate table: totals and moneylines, NFL / NBA / NHL (W156.2, as of %s)" % doc["as_of"], "",
         "**Generated by `candidate_table.py` (committed files only, seed %d); never typed by hand.** One-sided, 80%% power, 5 looks, Lan-DeMets OBF-type, +0.03 net per contract after costs. "
         "F2 assumed %s (moves with the real approval). Games per week %s; season ends %s." % (pt.SEED, doc["F2_assumed"], doc["games_per_week"], doc["season_end"]), "",
         "**Alpha.** H-POOLED-1's alpha (0.05, one-sided) is frozen, so a family-wise level across the two tests binds H-POOLED-2 only. psi at alpha 0.05 = %s (reproduces power_table.json: %s); "
         "at 0.025 = %s (boundaries %s). Alpha 0.05 keeps the pair at family-wise <= 0.10 (the program's BH q); 0.025 gives <= 0.075. The window picks; the visible-effect column is shown at both."
         % (doc["psi_by_alpha"]["0.05"]["psi"], doc["psi_alpha_0.05_reproduces_power_table_json"], doc["psi_by_alpha"]["0.025"]["psi"], doc["psi_by_alpha"]["0.025"]["boundaries_z"]), "",
         "**Rows and labels.** Backward numbers are W110.5's held-out table (the later 30% of games, held out to the v1 map fit; NBA 10-20 to 11-10, NHL to 11-11, NFL 10-04 to 11-10), pre-freeze. "
         "They are the leads the candidates were picked from, so they are selected, not clean. sd is the ROW-pooled game-clustered scale (GG-2076's label), not the equal-weight per-game sd. "
         "results_extra.json (POT_OF_GOLD, MOMENTUM_OPEN) shows more games than results.json for the same family, so it was written on a later corpus: unverified.", "",
         "| class | arm | pool | backward net [90%] | games | sd | games/wk | n for +0.03 (a=.05) | decision date | games to season end | smallest net seen | visible a=.05 / .025 |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in doc["candidates"]:
        a, b = r["by_alpha"]["0.05"], r["by_alpha"]["0.025"]
        L.append("| %s | %s | %s | %+.4f [%+.3f, %+.3f] | %d | %.3f | %.1f | %d | %s | %d | %.4f | %s / %s |" % (
            r["class"], r["arm"], r["variant"].replace("ex_closed_lead_", "ex-") if r["variant"] != "all" else "NFL+NBA+NHL" if len(r["sports"]) == 3 else "+".join(r["sports"]),
            r["backward_pooled_net"], r["backward_pooled_lo90"], r["backward_pooled_hi90"], r["backward_games"], r["sd_row_scale"], r["games_per_week"], a["n_max_for_+0.03"],
            a["decision_date_expected"] or "not this season", a["games_through_season_end"], a["smallest_net_seen_at_season_end_80pct"], "yes" if a["backward_net_is_visible"] else "no",
            "yes" if b["backward_net_is_visible"] else "no"))
    L += ["", "visible = the pooled backward net is positive and at least the smallest net the pooled games to season end could see at 80%% power. Qualifying at 0.05: %s. At 0.025: %s." % (
        doc["qualifying_at_alpha_0.05"], doc["qualifying_at_alpha_0.025"]), ""]
    return "\n".join(L)


if __name__ == "__main__":
    open(safe_out(os.path.join(HERE, "CANDIDATE_TABLE.md")), "w").write(render(json.load(open(os.path.join(HERE, "candidate_table.json")))))
