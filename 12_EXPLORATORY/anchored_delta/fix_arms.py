"""W162.4 item 2: fix each engine-delta bin's arm from rows BEFORE the floor (2026-11-06T01:03Z), never from a forward look. Pure retro scoring.

Rows: the same 397 admissible NBA moneyline games as ``delta_split.py`` (real quote at tip - 1 h, ``ml_rows.json`` raw engine p, outcome ``y``). All of them
end 2026-04-12, before the floor. Rule = the leaf map's own (``leaf_map.py`` / HYPOTHESIS_DOCTRINE I.6): the arm of a bin is the arm with the best mean net after the
taker fee on the FIT window (earliest 2/3 of games by date), if that mean is > 0 and the bin has >= 20 fit games; otherwise NO_BET. The held-out third NEVER chooses the arm; it only
gates KEEPING it, the house rule of ``FilterSplits`` (filter_splits.json): kept = arm != NO_BET, held-out games >= 10 and held-out mean net of that arm > 0. A bin whose arm is
not kept is logged and carries no arm in the config. Arms scored (the three a single moneyline quote supports):
  MODEL_FADE  the router's entry rule on the RAW engine p (``quant.money.net_edge``): buy the side with positive net edge, else no bet (scores 0)
  RIDE        buy the favourite (YES iff mid >= 0.5) at the ask
  FADE        buy the other side
Net = ``money.fill_pnl``: taker fee ``fee_k007``, YES at the ask, NO at 1 - bid. Bins and edges = ``leaf_maps/delta_split_config.json``.
Run: python3 fix_arms.py ml_rows.json ../nba_arch_w109/applied_path_out_rows.csv.gz ../../src/prediction_market_bot/decision_trees/leaf_maps/delta_split_config.json anchored_delta/fix_arms_out.json  (output paths are relative to 12_EXPLORATORY/, the fence)
"""
import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.quant.money import fill_pnl, net_edge  # noqa: E402

FLOOR = "2026-11-06T01:03Z"
FIT_SHARE, MIN_FIT_GAMES, MIN_HELD_GAMES = 2 / 3, 20, 10     # MIN_HELD_GAMES = filter_splits.json's min_held_games
ARMS = ("MODEL_FADE", "RIDE", "FADE")
SCOPE = "NBA|NBA_MONEYLINE|T3"          # tip - 1 h is the pre-tip band; the only market / band these rows can speak for
rng = np.random.default_rng(20261218)


def nets(pd, bid, ask, y):
    mid = (bid + ask) / 2
    fav_yes = mid >= 0.5
    e = net_edge(pd, bid, ask)
    mf = fill_pnl(e["side"], ask if e["side"] == "yes" else bid, y) if e["edge"] > 0 else 0.0
    yes = fill_pnl("yes", ask, y)
    no = fill_pnl("no", bid, y)
    return {"MODEL_FADE": mf, "RIDE": yes if fav_yes else no, "FADE": no if fav_yes else yes}


def ci90(x):
    x = np.asarray(x, float)
    if len(x) < 2:
        return None
    m = rng.choice(x, (4000, len(x))).mean(1)
    return [round(float(np.percentile(m, 5)), 4), round(float(np.percentile(m, 95)), 4)]


def main(rows_json, quotes_gz, cfg_json, out):
    cfg = json.load(open(cfg_json))
    edges, labels = cfg["bin_edges"], cfg["bin_labels"]
    ml = {int(r["gid"]): r for r in json.load(open(rows_json))["moneyline"]}
    q = {int(r["game_id"]): r for r in csv.DictReader(gzip.open(quotes_gz, "rt"))}
    games = []
    for gid, r in ml.items():
        k = q.get(gid)
        if not k or not k["bid"] or not k["ask"]:
            continue
        bid, ask = float(k["bid"]), float(k["ask"])
        if not (0 < bid < ask < 1):
            continue
        d = float(r["pd"]) - (bid + ask) / 2
        b = next((labels[i] for i, e in enumerate(edges) if d <= e), labels[-1])
        games.append({"gid": gid, "date": k["date"], "bin": b, "delta": d, **nets(float(r["pd"]), bid, ask, float(r["y"]))})
    assert max(g["date"] for g in games) < FLOOR[:10], "a row at or after the floor"
    games.sort(key=lambda g: (g["date"], g["gid"]))
    cut = int(round(len(games) * FIT_SHARE))
    fit, held = games[:cut], games[cut:]
    res = {"floor": FLOOR, "n_games": len(games), "fit_games": len(fit), "heldout_games": len(held), "fit_window": [fit[0]["date"], fit[-1]["date"]],
           "heldout_window": [held[0]["date"], held[-1]["date"]], "rule": "arm = best fit mean net > 0 with fit games >= %d else NO_BET (held-out never chooses); KEPT iff arm != NO_BET, held-out games >= %d, held-out mean net of the arm > 0" % (MIN_FIT_GAMES, MIN_HELD_GAMES),
           "input_sha256": hashlib.sha256((Path(rows_json).read_bytes() + Path(quotes_gz).read_bytes())).hexdigest(), "bins": {}}
    for lab in labels:
        f = [g for g in fit if g["bin"] == lab]
        h = [g for g in held if g["bin"] == lab]
        fm = {a: (float(np.mean([g[a] for g in f])) if f else None) for a in ARMS}
        best = max(ARMS, key=lambda a: fm[a]) if f else None
        arm = best if (best and len(f) >= MIN_FIT_GAMES and fm[best] > 0) else "NO_BET"
        res["bins"][lab] = {"fit_games": len(f), "heldout_games": len(h), "fit_mean_net": {a: None if v is None else round(v, 4) for a, v in fm.items()},
                            "arm": arm, "thin": len(f) < MIN_FIT_GAMES,
                            "kept": bool(arm != "NO_BET" and len(h) >= MIN_HELD_GAMES and np.mean([g[arm] for g in h]) > 0),
                            "heldout_mean_net": {a: (round(float(np.mean([g[a] for g in h])), 4) if h else None) for a in ARMS},
                            "heldout_ci90_of_chosen": ci90([g[arm] for g in h]) if arm != "NO_BET" and h else None}
    res["proposed_splits"] = [{"scope": SCOPE, "bin": lab, "arm": b["arm"]} for lab, b in res["bins"].items() if b["kept"]]
    safe_out(out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:5])
