"""W152.3 backward look-back: NHL game-level xG splits (finishing vs xG, xG trend) scored on 2025-26 KXNHLGAME moneyline. Spec: SPEC.md.

Two stages (the Kalshi store is 40 MB and stays local; the priced table it yields is small and committed):
  python3 -I score.py build <KALSHI_HISTORY_NHL dir> <muse root dir holding L3-closing-lines/...>   -> priced_games_2025_26.csv.gz, build_notes.json
  python3 -I score.py score                                                                           -> result.json, RESULT_TABLE.md, scored_games.csv.gz
Only 2025-26 Kalshi markets are read: every market whose season is not 2025-26 is dropped at load, before its result is looked at (COMMON_RULES_W152 rule 3).
Net per contract = payoff - mid - (half spread + taker fee at the ask), `quant.costs.taker_entry_cost` (the H-EDGE-5 convention).
"""
from __future__ import annotations

import csv
import gzip
import importlib.util
import json
import math
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees.filters import nhl_archive_xg as X  # noqa: E402
from prediction_market_bot.quant.costs import taker_entry_cost  # noqa: E402
from prediction_market_bot.quant.multiplicity import benjamini_hochberg, one_sided_p  # noqa: E402
from prediction_market_bot.quant.variance import clustered_mean  # noqa: E402

SERIES = "KXNHLGAME"
SEASON = "2025-26"
TRAIN_FRAC = 0.60
TEAMS = {  # Muse closing-table team name -> MoneyPuck abbreviation
    "Anaheim Ducks": "ANA", "Boston Bruins": "BOS", "Buffalo Sabres": "BUF", "Calgary Flames": "CGY", "Carolina Hurricanes": "CAR",
    "Chicago Blackhawks": "CHI", "Colorado Avalanche": "COL", "Columbus Blue Jackets": "CBJ", "Dallas Stars": "DAL", "Detroit Red Wings": "DET",
    "Edmonton Oilers": "EDM", "Florida Panthers": "FLA", "Los Angeles Kings": "LAK", "Minnesota Wild": "MIN", "Montreal Canadiens": "MTL",
    "Nashville Predators": "NSH", "New Jersey Devils": "NJD", "New York Islanders": "NYI", "New York Rangers": "NYR", "Ottawa Senators": "OTT",
    "Philadelphia Flyers": "PHI", "Pittsburgh Penguins": "PIT", "San Jose Sharks": "SJS", "Seattle Kraken": "SEA", "St. Louis Blues": "STL",
    "Tampa Bay Lightning": "TBL", "Toronto Maple Leafs": "TOR", "Utah Mammoth": "UTA", "Vancouver Canucks": "VAN",
    "Vegas Golden Knights": "VGK", "Washington Capitals": "WSH", "Winnipeg Jets": "WPG"}
KALSHI = {"LA": "LAK", "NJ": "NJD", "SJ": "SJS", "TB": "TBL"}  # Kalshi two-letter codes -> MoneyPuck abbreviation
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def _h5():
    """H-EDGE-5's `close_row` (the pre-registered close rules), imported from its file so the rules cannot drift."""
    p = os.path.join(HERE, "..", "edge_location", "h5_flb", "run_h5.py")
    spec = importlib.util.spec_from_file_location("run_h5", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def split_event(ev: str):
    m = re.match(r"KXNHLGAME-(\d\d)([A-Z]{3})(\d\d)([A-Z]+)$", ev)
    if not m or m.group(2) not in MONTHS:
        return None
    day = date(2000 + int(m.group(1)), MONTHS.index(m.group(2)) + 1, int(m.group(3)))
    tail = m.group(4)
    known = set(KALSHI) | set(KALSHI.values()) | set(TEAMS.values())
    for k in (3, 2):
        a, h = tail[:k], tail[k:]
        if a in known and h in known:
            return day, KALSHI.get(a, a), KALSHI.get(h, h)
    return None


def build(kdir: str, muse_root: str) -> None:
    from pathlib import Path
    from prediction_market_bot.archive_intake.closing_lines import load_nhl_closing
    h5 = _h5()
    muse = load_nhl_closing(Path(muse_root))["regular"]  # sha256-verified; regular season only (playoffs never pooled)
    idx = {}
    for g in muse:
        idx[(g["date_et"], TEAMS[g["away_team"]], TEAMS[g["home_team"]])] = g
    notes = {"muse_regular_games": len(muse)}
    mk = {}
    dropped_other_season = 0
    for line in open(os.path.join(kdir, "markets", f"{SERIES}.jsonl")):
        r = json.loads(line)
        if r.get("season") != SEASON:  # 2026-27 rows are dropped here, unread (rule 3)
            dropped_other_season += 1
            continue
        if r["result"] in ("yes", "no"):
            mk[r["ticker"]] = (r["result"], r["event_ticker"])
    notes["markets_2025_26_settled"] = len(mk)
    notes["markets_dropped_other_season"] = dropped_other_season
    cands = {}
    for line in open(os.path.join(kdir, "candles", f"{SERIES}.jsonl")):
        d = json.loads(line)
        if d["ticker"] in mk:
            cands[d["ticker"]] = [(c["t"], c["bid"]["close"], c["ask"]["close"]) for c in d["candles"]]
    by_ev: dict = {}
    for t, (res, ev) in mk.items():
        by_ev.setdefault(ev, []).append(t)
    out, drops = [], {"no_event_parse": 0, "no_muse_match": 0, "no_fav_close": 0, "not_two_markets": 0, "playoff_or_unlisted": 0}
    for ev, tks in sorted(by_ev.items()):
        p = split_event(ev)
        if not p:
            drops["no_event_parse"] += 1
            continue
        day, away, home = p
        if len(tks) != 2:
            drops["not_two_markets"] += 1
            continue
        g = None
        for dd in (0, -1, 1):
            g = idx.get(((day + timedelta(days=dd)).isoformat(), away, home))
            if g:
                break
        if not g:
            drops["no_muse_match"] += 1
            continue
        start = int(datetime.fromisoformat(g["start_time_utc"].replace("Z", "+00:00")).timestamp())
        best = None
        for t in tks:
            b, a, fl = h5.close_row(dict(cs=cands.get(t, []), start=start))
            if b is None:
                continue
            mid = (b + a) / 2
            if best is None or mid > best["mid"]:
                best = dict(ticker=t, bid=b, ask=a, mid=mid, flag=bool(fl))
        if best is None or best["mid"] < 0.5:
            drops["no_fav_close"] += 1
            continue
        team = best["ticker"].rsplit("-", 1)[1]
        fav = KALSHI.get(team, team)
        home_fav = fav == home
        out.append(dict(game_id=g["game_id"], date_et=g["date_et"], start_utc=g["start_time_utc"], start_ts=start, home=home, away=away,
                        fav=fav, dog=away if home_fav else home, fav_is_home=int(home_fav), bid=best["bid"], ask=best["ask"],
                        mid=round(best["mid"], 6), backfilled=int(best["flag"]), y_fav=int(mk[best["ticker"]][0] == "yes"),
                        home_score=g["home_score"], away_score=g["away_score"], overtime=g["overtime"],
                        close_home_win_prob=g["close_home_win_prob"], close_spread_home=g["close_spread_home"],
                        close_home_cover_prob=g["close_home_cover_prob"], ats_result=g["ats_result"], close_total=g["close_total"],
                        close_over_prob=g["close_over_prob"], total_result=g["total_result"]))
    notes.update(priced_games=len(out), drops=drops, kalshi_events_2025_26=len(by_ev))
    cols = list(out[0])
    with gzip.open(safe_out(os.path.join(HERE, "priced_games_2025_26.csv.gz")), "wt", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for r in sorted(out, key=lambda r: (r["start_ts"], r["game_id"])):
            w.writerow([r[c] for c in cols])
    json.dump(notes, open(safe_out(os.path.join(HERE, "build_notes.json")), "w"), indent=1)
    print(json.dumps(notes))


# ------------------------------------------------------------------ scoring
def f(v):
    return float(v) if v not in ("", None, "None") else None


def read_priced() -> list:
    out = []
    with gzip.open(os.path.join(HERE, "priced_games_2025_26.csv.gz"), "rt", newline="") as fh:
        for r in csv.DictReader(fh):
            for k in ("start_ts", "fav_is_home", "backfilled", "y_fav", "home_score", "away_score"):
                r[k] = int(float(r[k]))
            for k in ("bid", "ask", "mid", "close_home_win_prob", "close_spread_home", "close_home_cover_prob", "close_total", "close_over_prob"):
                r[k] = f(r[k])
            out.append(r)
    return out


def read_all_sit(path: str) -> dict:
    """{(team, game_id): goalsFor} at situation 'all', for the integrity cross-check against Muse's final scores."""
    out = {}
    with gzip.open(path, "rt", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["situation"] == "all":
                out[(r["team"], r["game_id"])] = float(r["goalsFor"])
    return out


def mde(sd: float, n: int) -> float:
    return 2.5 * sd / math.sqrt(n) if n > 0 else float("nan")


def cell(vals, ids, label=None) -> dict:
    n = len(vals)
    if n == 0:
        return {"label": label, "n": 0}
    cm = clustered_mean(vals, ids, 0.90)
    sd = math.sqrt(sum((v - cm["mean"]) ** 2 for v in vals) / max(n - 1, 1))
    out = {"label": label, "n": n, "net": cm["mean"], "se": cm["se"], "lo": cm["lo"], "hi": cm["hi"], "sd": sd, "mde80": mde(sd, n)}
    if cm["se"] == cm["se"] and cm["se"] > 0:
        out["z"] = cm["mean"] / cm["se"]
        out["p"] = one_sided_p(out["z"])
    return out


def slope(x, y) -> dict:
    """OLS slope of y on standardized x (per 1 sd of x), HC1 SE, 90% interval; mde80 = 2.5 x SE (per sd)."""
    n = len(x)
    mx = sum(x) / n
    sx = math.sqrt(sum((a - mx) ** 2 for a in x) / (n - 1))
    z = [(a - mx) / sx for a in x]
    my = sum(y) / n
    b = sum(a * (v - my) for a, v in zip(z, y)) / sum(a * a for a in z)
    e = [(v - my) - b * a for a, v in zip(z, y)]
    se = math.sqrt(n / (n - 2) * sum((a * r) ** 2 for a, r in zip(z, e))) / sum(a * a for a in z)
    return {"n": n, "slope_per_sd": b, "se": se, "lo": b - 1.645 * se, "hi": b + 1.645 * se, "mde80_per_sd": 2.5 * se}


def score() -> None:
    games = read_priced()
    table_path = os.path.join(HERE, f"xg_team_games_{SEASON}.csv.gz")
    tbl = X.load_table(table_path)
    allg = read_all_sit(table_path)
    series_cost = SERIES
    rows, notes = [], {"priced_games": len(games), "table_teams": len(tbl)}
    date_diff = score_ok = score_n = unmatched = 0
    for g in games:
        d_et = g["date_et"].replace("-", "")
        cand = [r for r in tbl.get(g["fav"], []) if r["opp"] == g["dog"]]
        fav_rows = [r for r in cand if r["date"] == d_et]  # exact date first: the same pair can meet on consecutive days
        if not fav_rows:
            fav_rows = [r for r in cand if abs((datetime.strptime(r["date"], "%Y%m%d") - datetime.strptime(d_et, "%Y%m%d")).days) <= 1]
        if len(fav_rows) != 1:
            unmatched += 1
            continue
        tgt = fav_rows[0]
        date_diff += tgt["date"] != d_et
        day = min(tgt["date"], d_et)  # the game's own table row is dated >= day, so it can never be "prior" (point-in-time guard)
        if g["overtime"] in ("False", "false", "0", ""):  # regulation: all-situation goals must equal the Muse final score
            score_n += 1
            fs = g["home_score"] if g["fav_is_home"] else g["away_score"]
            score_ok += abs(allg.get((g["fav"], tgt["game_id"]), -1) - fs) < 1e-9
        fp = X.team_features(X.prior_games(tbl[g["fav"]], day))
        dp = X.team_features(X.prior_games(tbl.get(g["dog"], []), day))
        gaps = X.game_gaps(fp, dp)
        hs = (g["ask"] - g["bid"]) / 2
        mid, y = g["mid"], g["y_fav"]
        rows.append(dict(g, day=day, gaps=gaps, ride=(y - mid) - taker_entry_cost(series_cost, mid, hs),
                         fade=(mid - y) - taker_entry_cost(series_cost, 1 - mid, hs), nobet=0.0))
    notes.update(table_unmatched_dropped=unmatched, table_date_differs_from_muse=date_diff,
                 score_crosscheck_regulation_games=score_n, score_crosscheck_agree=int(score_ok))
    known = [r for r in rows if r["gaps"]]
    notes.update(games_after_table_join=len(rows), known_both_teams_ge_min_prior=len(known), unknown_min_prior=len(rows) - len(known))
    known.sort(key=lambda r: (r["start_ts"], r["game_id"]))
    ntr = int(TRAIN_FRAC * len(known))
    train, held = known[:ntr], known[ntr:]
    notes.update(train_games=len(train), held_out_games=len(held), train_last_date=train[-1]["date_et"], held_first_date=held[0]["date_et"],
                 held_last_date=held[-1]["date_et"])
    ARMS = ("ride", "fade", "nobet")
    res = {"notes": notes, "pooled": {}, "splits": {}, "cells": []}
    for arm in ("ride", "fade"):
        for nm, rs in (("all_known", known), ("train", train), ("held_out", held)):
            res["pooled"][f"{arm}|{nm}"] = cell([r[arm] for r in rs], [r["game_id"] for r in rs], f"{arm}|{nm}")
    for part, rs in (("all_priced_after_join_incl_unknown", rows),):
        for arm in ("ride", "fade"):
            res["pooled"][f"{arm}|{part}"] = cell([r[arm] for r in rs], [r["game_id"] for r in rs], f"{arm}|{part}")
    # single arm picked on train pooled (the baseline the routed result must beat)
    tr_single = max(ARMS, key=lambda a: (sum(r[a] for r in train) / len(train), a == "nobet"))
    res["single_arm_from_train"] = tr_single
    for split in X.SPLIT_NAMES:
        S = {}
        cuts = X.fit_cuts([r["gaps"][split] for r in train])
        S["cuts"] = cuts
        for r in known:
            r.setdefault("leaf", {})[split] = X.leaf(split, r["gaps"][split], cuts)
        S["slope_ride_net_all_known"] = slope([r["gaps"][split] for r in known], [r["ride"] for r in known])
        S["slope_ride_net_held_out"] = slope([r["gaps"][split] for r in held], [r["ride"] for r in held])
        S["leaves"] = {}
        picks = {}
        for lf in X.LEAVES[split]:
            tr = [r for r in train if r["leaf"][split] == lf]
            ho = [r for r in held if r["leaf"][split] == lf]
            pick = max(ARMS, key=lambda a: (sum(r[a] for r in tr) / max(len(tr), 1), a == "nobet")) if tr else "nobet"
            picks[lf] = pick
            L = {"pick_from_train": pick, "train": {a: cell([r[a] for r in tr], [r["game_id"] for r in tr], a) for a in ("ride", "fade")},
                 "held_out": {a: cell([r[a] for r in ho], [r["game_id"] for r in ho], a) for a in ("ride", "fade")},
                 "mean_gap_held": sum(r["gaps"][split] for r in ho) / max(len(ho), 1)}
            S["leaves"][lf] = L
            for a in ("ride", "fade"):
                c = L["held_out"][a]
                if "p" in c:
                    res["cells"].append(dict(split=split, leaf=lf, arm=a, **{k: c[k] for k in ("n", "net", "lo", "hi", "sd", "mde80", "z", "p")}))
        routed = [r[picks[r["leaf"][split]]] for r in held]
        single = [r[tr_single] for r in held]
        S["routed_held_out"] = cell(routed, [r["game_id"] for r in held], "routed")
        S["single_held_out"] = cell(single, [r["game_id"] for r in held], tr_single)
        S["routed_minus_single"] = cell([a - b for a, b in zip(routed, single)], [r["game_id"] for r in held], "diff")
        res["splits"][split] = S
    bh = benjamini_hochberg([c["p"] for c in res["cells"]], 0.10)
    for c, b in zip(res["cells"], bh):
        c["q"], c["bh_reject"] = b["q"], b["reject"]
        c["verdict"] = ("SUPPORTED" if c["lo"] > 0 and b["reject"] else "LEAD" if c["lo"] > 0
                        else "NOT SUPPORTED, UNDERPOWERED" if c["mde80"] > 0.05 else "NOT SUPPORTED")
    # ---- puck line, descriptive: gross vs the de-vigged book close (Kalshi has no 2025-26 puck-line price; no costs, no net, no BH)
    pl = []
    for r in rows:
        if r["close_spread_home"] is None or r["close_home_cover_prob"] is None or r["ats_result"] not in ("home", "away"):
            continue
        fav_home = r["close_spread_home"] < 0
        fav, dog = (r["home"], r["away"]) if fav_home else (r["away"], r["home"])
        gp = X.game_gaps(X.team_features(X.prior_games(tbl[fav], r["day"])), X.team_features(X.prior_games(tbl[dog], r["day"])))
        if not gp:
            continue
        p = r["close_home_cover_prob"] if fav_home else 1 - r["close_home_cover_prob"]
        y = 1.0 if r["ats_result"] == ("home" if fav_home else "away") else 0.0
        pl.append(dict(game_id=r["game_id"], start_ts=r["start_ts"], gaps=gp, ride=y - p, fade=p - y))
    pl.sort(key=lambda r: (r["start_ts"], r["game_id"]))
    npt = int(TRAIN_FRAC * len(pl))
    ptr, pho = pl[:npt], pl[npt:]
    res["puck_line_descriptive"] = {"games_known": len(pl), "train": len(ptr), "held_out": len(pho), "splits": {}}
    for split in X.SPLIT_NAMES:
        cuts = X.fit_cuts([r["gaps"][split] for r in ptr])
        Lv = {}
        for lf in X.LEAVES[split]:
            ho = [r for r in pho if X.leaf(split, r["gaps"][split], cuts) == lf]
            Lv[lf] = {a: cell([r[a] for r in ho], [r["game_id"] for r in ho], a) for a in ("ride", "fade")}
        res["puck_line_descriptive"]["splits"][split] = {"cuts": cuts, "leaves": Lv}
    with gzip.open(safe_out(os.path.join(HERE, "scored_games.csv.gz")), "wt", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["game_id", "date_et", "fav", "dog", "mid", "y_fav", "ride", "fade", "xg_luck_gap", "xg_trend_gap", "luck_leaf", "trend_leaf", "part"])
        trs = {r["game_id"] for r in train}
        for r in known:
            w.writerow([r["game_id"], r["date_et"], r["fav"], r["dog"], r["mid"], r["y_fav"], round(r["ride"], 5), round(r["fade"], 5),
                        round(r["gaps"]["xg_luck@side"], 5), round(r["gaps"]["xg_trend@side"], 5), r["leaf"]["xg_luck@side"],
                        r["leaf"]["xg_trend@side"], "train" if r["game_id"] in trs else "held_out"])
    json.dump(res, open(safe_out(os.path.join(HERE, "result.json")), "w"), indent=1, default=float)
    write_table(res)
    print(json.dumps(notes, indent=1))


def fmt(c, key="net"):
    if not c or c.get("n", 0) == 0:
        return "n=0"
    return f"{c['net']:+.4f} [{c['lo']:+.4f}, {c['hi']:+.4f}]"


def write_table(res: dict) -> None:
    L = ["# W152.3 RESULT_TABLE: every number (generated by score.py; held-out = last 40% of known games by start time)", "",
         "Net per contract after the Kalshi taker fee and half spread. Interval = 90% game-clustered. MDE80 = smallest |net| this n detects at 80% power, one-sided 0.05 (2.5 x sd / sqrt(n)).", "",
         "## Notes", "```", json.dumps(res["notes"], indent=1), "```", "", "## Pooled (before any split)",
         "| arm | part | n | net [90% interval] | sd | MDE80 |", "|---|---|---|---|---|---|"]
    for k, c in res["pooled"].items():
        a, p = k.split("|")
        L.append(f"| {a} | {p} | {c['n']} | {fmt(c)} | {c.get('sd', float('nan')):.3f} | {c.get('mde80', float('nan')):.3f} |")
    L += ["", f"Single arm picked on train pooled: **{res['single_arm_from_train']}**."]
    for split, S in res["splits"].items():
        L += ["", f"## {split}", f"Cuts fitted on train (33rd, 67th pct of the favourite-minus-underdog gap): {S['cuts'][0]:+.4f}, {S['cuts'][1]:+.4f}", "",
              "Pooled slope of RIDE net on the standardized gap (per 1 sd), HC1, 90% interval:",
              f"- all known games n={S['slope_ride_net_all_known']['n']}: {S['slope_ride_net_all_known']['slope_per_sd']:+.4f} [{S['slope_ride_net_all_known']['lo']:+.4f}, {S['slope_ride_net_all_known']['hi']:+.4f}], MDE80 {S['slope_ride_net_all_known']['mde80_per_sd']:.4f}",
              f"- held-out n={S['slope_ride_net_held_out']['n']}: {S['slope_ride_net_held_out']['slope_per_sd']:+.4f} [{S['slope_ride_net_held_out']['lo']:+.4f}, {S['slope_ride_net_held_out']['hi']:+.4f}], MDE80 {S['slope_ride_net_held_out']['mde80_per_sd']:.4f}", "",
              "| leaf | arm picked on train | arm | train n | train net | held-out n | held-out net [90%] | sd | MDE80 |", "|---|---|---|---|---|---|---|---|---|"]
        for lf, Lf in S["leaves"].items():
            for a in ("ride", "fade"):
                tr, ho = Lf["train"][a], Lf["held_out"][a]
                L.append(f"| {lf} | {Lf['pick_from_train']} | {a} | {tr.get('n', 0)} | {tr.get('net', float('nan')):+.4f} | {ho.get('n', 0)} | {fmt(ho)} | {ho.get('sd', float('nan')):.3f} | {ho.get('mde80', float('nan')):.3f} |")
        r, s, d = S["routed_held_out"], S["single_held_out"], S["routed_minus_single"]
        L += ["", f"Held out: routed (each leaf plays its train-picked arm) {fmt(r)}, n={r['n']}; best single arm ({res['single_arm_from_train']}) {fmt(s)}; routed minus single {fmt(d)}."]
    L += ["", "## BH q 0.10 over the held-out leaf-arm cells", "| split | leaf | arm | n | net | 90% interval | MDE80 | p (net>0) | q | verdict |", "|---|---|---|---|---|---|---|---|---|---|"]
    for c in res["cells"]:
        L.append(f"| {c['split']} | {c['leaf']} | {c['arm']} | {c['n']} | {c['net']:+.4f} | [{c['lo']:+.4f}, {c['hi']:+.4f}] | {c['mde80']:.3f} | {c['p']:.3f} | {c['q']:.3f} | {c['verdict']} |")
    pl = res["puck_line_descriptive"]
    L += ["", "## Puck line, descriptive only: GROSS vs the de-vigged book close (no Kalshi 2025-26 puck-line price exists; no costs, no net, no BH)",
          f"games with both teams' features: {pl['games_known']} (train {pl['train']}, held-out {pl['held_out']}). Ride = the puck-line favourite (-1.5) covers; fade = the other side.", "",
          "| split | leaf | arm | held-out n | gross [90%] | MDE80 |", "|---|---|---|---|---|---|"]
    for split, S in pl["splits"].items():
        for lf, ar in S["leaves"].items():
            for a in ("ride", "fade"):
                c = ar[a]
                L.append(f"| {split} | {lf} | {a} | {c.get('n', 0)} | {fmt(c)} | {c.get('mde80', float('nan')):.3f} |")
    open(safe_out(os.path.join(HERE, "RESULT_TABLE.md")), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(sys.argv[2], sys.argv[3])
    else:
        score()
