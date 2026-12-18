"""W162.4 items 2 and stretch: the sd, the sequential boundary and the power calendar of H-ANCHOR-CMP-1 (final draft), from PRE-FLOOR rows only.

Contrast per game = net(route A) - net(route B), the 397 admissible NBA moneyline games of ``delta_split.py`` (all end 2026-04-12, before the floor):
  route A (anchored p + the delta split) = the proposed split's arm in a kept bin (RIDE the favourite at the ask, ``fix_arms_out.json``), else NO BET: on a liquid leg
            p_anchored equals the market, so the router's model arm has no net edge after the fee. ASSUMED here; the anchored contrast's own sd is replaced at the freeze commit.
  route B (serving p, EXP-038) = ``delta_split.route`` on ``ps``: the router's FADE entry rule, taker fee.
The proposed arms were chosen on the first 2/3 of games, so the sd is reported on ALL games and on the held-out last 1/3 alone (the unbiased one).
Boundary: Lan-DeMets O'Brien-Fleming (``multiplicity.spend_obrien_fleming``), one-sided alpha 0.05, one look per 100 new games, information t = n / N_target.
Run: python3 power_final.py ml_rows.json ../nba_arch_w109/applied_path_out_rows.csv.gz fix_arms_out.json anchored_delta/power_final_out.json
"""
import csv
import gzip
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.quant.money import fill_pnl, net_edge  # noqa: E402
from prediction_market_bot.quant import multiplicity as mp  # noqa: E402

Z = 1.645 + 0.842
# volumes: ASSUMED from the league formats (NBA / NHL 82 games x 30 / 32 teams over ~26 weeks; NFL 16 games a week), NOT read from the forward schedule or the logs.
# NFL: week 18 (16 games, 01-09 / 01-10) + 6 wild card + 4 divisional + 2 conference + 1 Super Bowl = 29 games from 2027-01-04; per_week is only used for the date arithmetic.
SPORTS = {"NBA": dict(per_week=49, start=date(2027, 1, 4), end=date(2027, 4, 12), note="49 a week: the 12-17 draft's figure"),
          "NHL": dict(per_week=48, start=date(2027, 1, 4), end=date(2027, 4, 17), note="~1,312 games / 27 weeks, ASSUMED"),
          "NFL": dict(per_week=16, start=date(2027, 1, 4), end=date(2027, 2, 14), games=29, note="week 18 + 13 postseason games = 29, ASSUMED; ends at the Super Bowl")}


def route_b(p, bid, ask, y):
    e = net_edge(p, bid, ask)
    return 0.0 if e["edge"] <= 0 else fill_pnl(e["side"], ask if e["side"] == "yes" else bid, y)


def main(rows_json, quotes_gz, arms_json, out):
    arms = json.load(open(arms_json))
    kept = {s["bin"]: s["arm"] for s in arms["proposed_splits"]}
    cfg_edges = [-0.05, -0.02, 0.02, 0.05]
    labels = ["engine_much_below", "engine_below", "agree", "engine_above", "engine_much_above"]
    ml = {int(r["gid"]): r for r in json.load(open(rows_json))["moneyline"]}
    q = {int(r["game_id"]): r for r in csv.DictReader(gzip.open(quotes_gz, "rt"))}
    g = []
    for gid, r in ml.items():
        k = q.get(gid)
        if not k or not k["bid"] or not k["ask"]:
            continue
        bid, ask, y = float(k["bid"]), float(k["ask"]), float(r["y"])
        if not (0 < bid < ask < 1):
            continue
        d = float(r["pd"]) - (bid + ask) / 2
        b = next((labels[i] for i, e in enumerate(cfg_edges) if d <= e), labels[-1])
        fav_yes = (bid + ask) / 2 >= 0.5
        ride = fill_pnl("yes", ask, y) if fav_yes else fill_pnl("no", bid, y)
        a = ride if kept.get(b) == "RIDE" else 0.0
        g.append((k["date"], gid, a, route_b(float(r["ps"]), bid, ask, y), kept.get(b) is not None))
    g.sort()
    cut = int(round(len(g) * 2 / 3))
    res = {"n_games": len(g), "kept_bins": kept, "games_where_split_arm_applies": sum(x[4] for x in g)}
    for name, rows in (("all", g), ("heldout_last_third", g[cut:])):
        a = np.array([x[2] for x in rows]); b = np.array([x[3] for x in rows]); c = a - b
        res[name] = {"n": len(rows), "route_A_mean_net": round(float(a.mean()), 4), "route_B_mean_net": round(float(b.mean()), 4),
                     "contrast_mean": round(float(c.mean()), 4), "contrast_sd": round(float(c.std(ddof=1)), 4),
                     "games_where_routes_differ": int((c != 0).sum())}
    sd = max(res["all"]["contrast_sd"], res["heldout_last_third"]["contrast_sd"])      # the larger of the two: conservative
    res["sd_used"] = sd
    res["n_needed_80pct_one_sided_05"] = {f"effect_{e}": int(math.ceil((Z * sd / e) ** 2)) for e in (0.03, 0.04, 0.05, 0.06, 0.08)}
    n_target = res["n_needed_80pct_one_sided_05"]["effect_0.05"]
    res["n_target_effect_0.05"] = n_target
    looks = []
    for n in range(100, n_target + 1, 100):
        t = n / n_target
        spent = mp.spend_obrien_fleming(t, 0.05)
        z = mp._phi_inv(1 - spent) if spent > 0 else float("inf")
        looks.append({"n": n, "t": round(t, 3), "alpha_spent": round(spent, 5), "z_crit": round(z, 3), "min_mean_to_support": round(z * sd / math.sqrt(n), 4)})
    looks.append({"n": n_target, "t": 1.0, "alpha_spent": 0.05, "z_crit": 1.645, "min_mean_to_support": round(1.645 * sd / math.sqrt(n_target), 4)})
    res["looks"] = looks
    cal = {}
    for s, v in SPORTS.items():
        weeks = (v["end"] - v["start"]).days / 7
        games_by_end = v.get("games") or int(weeks * v["per_week"])
        row = {"per_week": v["per_week"], "start_assumed": v["start"].isoformat(), "end_assumed": v["end"].isoformat(), "games_by_season_end": games_by_end, "note": v["note"],
               "mde_at_season_end": round(Z * sd / math.sqrt(games_by_end), 4), "first_judgeable": {}}
        for e in (0.05, 0.08):
            n = res["n_needed_80pct_one_sided_05"].get(f"effect_{e}") or int(math.ceil((Z * sd / e) ** 2))
            d = v["start"] + timedelta(days=7 * n / v["per_week"])
            row["first_judgeable"][f"effect_{e}"] = {"n": n, "date": d.isoformat() if d <= v["end"] else "past season end: not judged this season"}
        cal[s] = row
    res["calendar_one_sport_alone"] = cal
    pooled_per_week = sum(v["per_week"] for s, v in SPORTS.items() if s in ("NBA", "NHL"))
    res["pooled_NBA_NHL_per_week_while_both_run"] = pooled_per_week
    for e in (0.05, 0.08):
        n = res["n_needed_80pct_one_sided_05"].get(f"effect_{e}") or int(math.ceil((Z * sd / e) ** 2))
        res.setdefault("pooled_NBA_NHL_first_judgeable", {})[f"effect_{e}"] = {"n": n, "date": (date(2027, 1, 4) + timedelta(days=7 * n / pooled_per_week)).isoformat()}
    safe_out(out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:5])
