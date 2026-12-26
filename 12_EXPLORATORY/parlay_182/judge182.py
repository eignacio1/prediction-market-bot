"""W182.5 (SPEC.md): reproduce 181.6, judge the hockey pairs, judge three legs holding a strong link.

    PYTHONPATH=src python judge182.py repro  --hist <181 hist.npz>
    PYTHONPATH=src python judge182.py strong --nfl <passyds_cache> --nflverse <dir> --nba <NBA_EVENTS/raw> --out <strong.npz>
    PYTHONPATH=src python judge182.py three  --hist <strong.npz>
    PYTHONPATH=src python judge182.py hockey --nhl <NHL_EVENTS>
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from prediction_market_bot.board_draws import pairs as P

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "parlay_181"
sys.path[:0] = [str(OLD), str(HERE.parent)]
import fit as F  # noqa: E402
import history as H  # noqa: E402
from _fence import safe_out  # noqa: E402

F.CLASS["goals"] = "count"
STRONG_CENTS, SETS, DRAWS = 1.0, 12, 40000
ACCEPTED = {k for k, v in P.LINKS.items() if v[1] == "accepted"}
HOCKEY = (("nhl", "points", "points", "mates"), ("nhl", "ml", "points", "own"), ("nhl", "points", "total", "game"), ("nhl", "goals", "total", "game"))
NHL_FIT, NHL_JUDGE = (2022, 2023, 2024), 2025


def write(name, obj):
    safe_out(HERE / name).write_text(json.dumps(obj, indent=1) + "\n")


def strong_sets(wanted_cents: dict):
    """Out.sets replacement: 3 legs of one game, every pair in ``wanted_cents``, at least one link of STRONG_CENTS or more."""
    def sets(self, g, season, entities, tries=SETS):
        live = [e for e in entities if e[1]]
        strong = []
        for a, b in itertools.combinations(range(len(live)), 2):
            k = P.pair_key(live[a][0], live[b][0])
            if k in wanted_cents and abs(wanted_cents[k]) >= STRONG_CENTS:
                strong.append((a, b))
        seen = set()
        for _ in range(tries if strong else 0):
            a, b = self.rng.choice(strong)
            third = [c for c in range(len(live)) if c not in (a, b)
                     and all(P.pair_key(live[c][0], live[i][0]) in wanted_cents for i in (a, b))]
            if not third:
                continue
            idx = (a, b, self.rng.choice(third))
            if frozenset(idx) in seen:
                continue
            seen.add(frozenset(idx))
            pick = [live[i] for i in idx]
            kids = [self.kid[P.pair_key(pick[i][0], pick[j][0])] for i, j in ((1, 0), (2, 0), (2, 1))]
            legs = [(e[0], self.rng.choice(e[1])) for e in pick]
            cells = [self.cell(e.sport, P.leg_type(e), l, p) for e, (l, p, _) in legs]
            self.multi.append([3, season, g] + cells + [-1] + [y for _, (_, _, y) in legs] + [0] + kids + [-1] * 3)
    return sets


def cell_freq(keys, coarse, sport, mask_of):
    """The realised frequency of every cell over the pair instances of the judged rows."""
    c, y, w = [], [], []
    for k, key in keys.items():
        if k[0] == sport:
            t = mask_of(key)
            c += [key.ca[t], key.cb[t]]
            y += [key.ya[t], key.yb[t]]
            w += [key.w[t], key.w[t]]
    c, y, w = np.concatenate(c), np.concatenate(y), np.concatenate(w)
    n, hit = np.bincount(c, w, minlength=len(coarse)), np.bincount(c, w * y, minlength=len(coarse))
    cn, ch = np.bincount(coarse, n), np.bincount(coarse, hit)
    return np.clip(np.where(n >= 30, hit / np.maximum(n, 1e-12), ch[coarse] / np.maximum(cn[coarse], 1e-12)), 0.005, 0.995)


def fold_rho(keys, coarse, mask_of):
    est = {}
    for k, key in keys.items():
        f = F.Fold(key, mask_of(key), coarse)
        r = f.fit()
        est[k] = (r, f.se(r))
    return F.shrink(est)


def kind(kk) -> str:
    return " + ".join(sorted("|".join(k[1:]) for k in kk))


def three_rows(rows, mkeys, probs_of, rho_of):
    """Per set: (log loss ours - product, ours - strong-pair-times-third, game, kind)."""
    out, cache = [], {}
    ll = lambda p, y: -math.log(min(max(p if y else 1 - p, 1e-6), 1.0))
    for row in rows:
        season, g = int(row[1]), int(row[2])
        ps = [float(probs_of(season)[c]) for c in row[3:6]]
        kk = [mkeys[i] for i in row[11:14]]
        rho = [rho_of(season)[k] for k in kk]
        tag = tuple(round(x, 4) for x in ps + rho)
        if tag not in cache:
            pair = []
            for (i, j), r in zip(((1, 0), (2, 0), (2, 1)), rho):
                joint = float(F.both(ps[i], ps[j], norm.ppf(ps[i]), norm.ppf(ps[j]), r))
                pair.append((abs(joint - ps[i] * ps[j]), joint * ps[3 - i - j]))
            cache[tag] = (P.joint_all(ps, P.matrix(3, rho), n=DRAWS), max(pair)[1])
        ours, one = cache[tag]
        y = int(all(row[7:10]))
        out.append((ll(ours, y) - ll(math.prod(ps), y), ll(ours, y) - ll(one, y), g, kind(kk)))
    return out


def score(vals) -> dict:
    if not vals:
        return {"sets": 0, "games": 0, "vs_product": None, "vs_strong_pair_times_third": None, "status": "unproven"}
    d, one, g = (np.array([v[i] for v in vals]) for i in range(3))
    w = np.ones(len(d))
    m, lo, hi, G = F.ratio_ci(d, w, g)
    m1, lo1, hi1, _ = F.ratio_ci(one, w, g)
    return {"sets": len(d), "games": G, "vs_product": [m, lo, hi], "vs_strong_pair_times_third": [m1, lo1, hi1],
            "status": "proven" if G >= 200 and hi < 0 else "unproven"}


def report(vals) -> dict:
    by = defaultdict(list)
    for v in vals:
        by[v[3]].append(v)
    res = {"all": score(vals), "kinds": {k: score(x) for k, x in sorted(by.items(), key=lambda i: -len(i[1]))}}
    print(json.dumps(res["all"]))
    return res


def three(path) -> None:
    keys, coarse, meta, z = F.load(path)
    mkeys = [tuple(k) for k in json.loads(str(z["multi_keys"]))]
    games = meta["games"]
    out = {}
    for sport in ("nfl", "nba"):
        mine = {k: v for k, v in keys.items() if k[0] == sport}
        rows = [r for r in z["multi"].astype(np.int64) if games[int(r[2])][0] == sport]
        seasons = sorted({int(r[1]) for r in rows})
        rho = {s: fold_rho(mine, coarse, lambda k: k.season != s) for s in seasons}
        probs = {s: cell_freq(mine, coarse, sport, lambda k: k.season == s) for s in seasons}
        print(sport, len(rows))
        out[sport] = report(three_rows(rows, mkeys, probs.__getitem__, rho.__getitem__))
    write("three.json", out)


def nhl_history(root: Path):
    """An Out of NHL pair rows (same format as history.py) for the four declared pairs, and the lines it drew."""
    bought = json.loads((OLD / "bought.json").read_text())
    lines, out = H.Lines(bought["lines"]), H.Out(set(HOCKEY))
    years = range(2021, NHL_JUDGE + 1)
    games = pd.concat([pd.read_parquet(root / f"games_{y}.parquet") for y in years])
    games = games[games.game_type == 2].sort_values(["start_time_utc", "game_id"])
    box = pd.concat([pd.read_parquet(root / f"box_players_{y}.parquet") for y in years])
    box = box[box.group != "goalies"]
    by_game = {g: d for g, d in box.groupby("game_id")}
    past, team = defaultdict(list), defaultdict(list)
    for r in games.itertuples():
        d = by_game.get(r.game_id)
        if d is None or pd.isna(r.home_score):
            continue
        season, gk = int(r.season), f"nhl:{r.game_id}"
        sides = {r.home: (r.home_team_id, r.home_score, r.away_score), r.away: (r.away_team_id, r.away_score, r.home_score)}
        entities = []
        for code, (tid, gf, ga) in sides.items():
            side = "home" if code == r.home else "away"                 # pair_key reads own/opp from it
            for p in d[d.team_id == tid].itertuples():
                h = past[p.player_id][-H.TRAIL:]
                val = {"points": p.goals + p.assists, "goals": p.goals}
                if len(h) >= H.MIN_PRIOR:
                    for typ in ("points", "goals"):
                        pl = [(l, q, int(val[typ] >= l)) for l, q in lines.draw("nhl", typ, H.trailing_p([x[typ] for x in h]))]
                        entities.append((H.ent("nhl", gk, typ, code, p.player_id, side), pl))
                past[p.player_id].append(val)
            t = team[code][-H.TRAIL:]
            diff = sum(x[0] - x[1] for x in t) / max(len(t), 1)
            entities.append((H.ent("nhl", gk, "ml", code, None, side), [(1, H.phi(diff / 2.4), int(gf > ga))]))
        tot = [x[0] + x[1] for code in sides for x in team[code][-H.TRAIL:]]
        mu, y = (sum(tot) / len(tot) if tot else 6.1), r.home_score + r.away_score
        tl = lines.draw("nhl", "total", lambda l: H.phi((mu - (l - 0.5)) / 2.3))
        entities.append((H.ent("nhl", gk, "total", "", None), [(l, q, int(y >= l)) for l, q in tl]))
        for code, (tid, gf, ga) in sides.items():
            team[code].append((gf, ga))
        if season >= NHL_FIT[0]:
            out.game("nhl", season, int(r.game_id), entities)
    return out


def hockey(root: Path) -> None:
    ACC3 = {}                                                              # accepted hockey keys -> cents, for three legs
    H.Out.sets = lambda *a, **k: None
    out = nhl_history(root)
    keys = {k: F.Key(np.array(v, dtype=float)) for k, v in out.rows.items()}
    lines = {}
    coarse = np.array([lines.setdefault(c[:3], len(lines)) for c in out.cells])
    fit_of = lambda k: np.isin(k.season, NHL_FIT)
    judge_of = lambda k: k.season == NHL_JUDGE
    sh = fold_rho(keys, coarse, fit_of)
    res = {}
    for k, key in sorted(keys.items()):
        te = F.Fold(key, judge_of(key), coarse)
        d = np.log(te.prob(te.pa, te.pb, te.a, te.b, te.ya, te.yb, 0.0)) - np.log(te.prob(te.pa, te.pb, te.a, te.b, te.ya, te.yb, sh[k]))
        m, lo, hi, G = F.ratio_ci(te.w * d, te.w, te.g)
        W = te.w.sum()
        pa, pb = float(np.dot(te.w, te.pa) / W), float(np.dot(te.w, te.pb) / W)
        cents = float(100 * (F.both(pa, pb, norm.ppf(pa), norm.ppf(pb), sh[k]) - pa * pb))
        res["|".join(k)] = {"status": "accepted" if G >= 200 and hi < 0 else "refused", "rho": sh[k], "cents": cents, "games": G,
                            "diff": m, "lo": lo, "hi": hi, "pa": pa, "pb": pb, "both_happened": float(np.dot(te.w, te.ya * te.yb) / W),
                            "product_of_two": float(np.dot(te.w, te.pa * te.pb) / W)}
        if res["|".join(k)]["status"] == "accepted":
            ACC3[k] = cents
        print("|".join(k), json.dumps(res["|".join(k)]))
    out3 = None
    if ACC3:
        H.Out.sets = strong_sets(ACC3)
        o = nhl_history(root)
        mkeys = sorted(o.wanted)
        rows = [r for r in o.multi if r[1] == NHL_JUDGE]
        k3 = {k: F.Key(np.array(v, dtype=float)) for k, v in o.rows.items()}
        lines = {}
        coarse3 = np.array([lines.setdefault(c[:3], len(lines)) for c in o.cells])
        probs, rho = cell_freq(k3, coarse3, "nhl", judge_of), fold_rho(k3, coarse3, fit_of)
        if rows:
            out3 = report(three_rows(rows, mkeys, lambda s: probs, lambda s: rho))
    write("hockey.json", {"pairs": res, "three": out3})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("repro", "strong", "three", "hockey"))
    for x in ("hist", "nfl", "nflverse", "nba", "nhl", "out"):
        ap.add_argument(f"--{x}", type=Path)
    a = ap.parse_args()
    if a.what == "repro":
        F.HERE = HERE                                                      # writes judge.json here, never over parlay_181's
        F.judge(a.hist)
        (HERE / "judge.json").rename(safe_out(HERE / "repro_181.json"))
    elif a.what == "strong":
        H.Out.sets = strong_sets({k: v[2] for k, v in P.LINKS.items() if v[1] == "accepted"})
        sys.argv = ["history.py", "--nfl", str(a.nfl), "--nflverse", str(a.nflverse), "--nba", str(a.nba), "--out", str(a.out)]
        H.main()
    elif a.what == "three":
        three(a.hist)
    else:
        hockey(a.nhl)


if __name__ == "__main__":
    main()
