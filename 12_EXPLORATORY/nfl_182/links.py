"""Eight pair classes, the simulated game against history on the same games.
  PYTHONPATH=src python links.py <nflverse> <passyds_cache> <seasons, e.g. 2021,2022,2023>
The shipped layer only. The other versions tried (PM_NFL_LINKS, not kept) are commit 06a2733 and links_versions.patch."""
from __future__ import annotations

import itertools
import json
import pickle
import sys
from collections import defaultdict
from multiprocessing import get_context
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent / "parlay_181"))
sys.path.append(str(HERE.parent))
from _fence import safe_out  # noqa: E402
from common import ASOF, CACHE, COND, S  # noqa: E402

N, SEED = 2000, 20261201
CLASSES = ("rec_rec_mates", "rec_rec_opps", "pass_rec_mates", "pass_td_mates", "rush_td_same", "td_td_mates", "td_td_opps",
           "rec_td_opps")
ACCEPTED = ("rec_rec_mates", "pass_rec_mates", "pass_td_mates", "rush_td_same", "td_td_mates", "rec_td_opps")   # 181.6 judge.json


def classify(a, b):
    """The pair class of two entities (history.ent), or None."""
    x, y = a.stat, b.stat
    if x in ("ml", "spread", "total") or y in ("ml", "spread", "total"):
        return None
    same_p, same_s = a.player == b.player, a.side == b.side
    pair = {x, y}
    if pair == {"RECYDS"} and not same_p:
        return "rec_rec_mates" if same_s else "rec_rec_opps"
    if pair == {"PASSYDS", "RECYDS"} and same_s and not same_p:
        return "pass_rec_mates"
    if pair == {"PASSYDS", "TD"} and same_s and not same_p:
        return "pass_td_mates"
    if pair == {"RSHYDS", "TD"} and same_p:
        return "rush_td_same"
    if pair == {"TD"} and not same_p:
        return "td_td_mates" if same_s else "td_td_opps"
    if pair == {"RECYDS", "TD"} and not same_s:
        return "rec_td_opps"
    return None


def entities(nflverse: Path, cache: Path) -> dict:
    f = CACHE / "entities.pkl"
    if not f.exists():
        import history as H

        class Collect:
            games: dict = {}

            def game(self, sport, season, gk, ents):
                self.games[gk] = ents

        bought = json.loads((HERE.parent / "parlay_181" / "bought.json").read_text())
        out = Collect()
        H.nfl(cache, nflverse, H.Lines(bought["lines"]), out)
        safe_out(f).write_bytes(pickle.dumps(out.games))
    return pickle.loads(f.read_bytes())


def one_game(job) -> list:
    gm, ents = job
    d = CACHE / f"wk_{gm['season']}_{gm['week']}"
    if not (d / "roster.pkl").exists():
        return []
    S.PU.TABLE_DIR = d
    roster = pickle.loads((d / "roster.pkl").read_bytes())
    g = S.DA.nfl_game_draws(COND, gm["spread_line"], gm["total_line"], gm["home_team"], gm["away_team"], roster, gm["game_id"], ASOF,
                            n=N, seed=SEED, contract_cls=dict)
    hits, who = {}, []
    for i, (e, legs) in enumerate(ents):
        who.append(e)
        v = g["players"].get((e.side, e.player, e.stat))
        if v is None:
            continue
        for line, p, y in legs:
            hits[(i, line, p, y)] = np.asarray(v) >= line
    ek = defaultdict(list)
    for k in hits:
        ek[(who[k[0]].side, who[k[0]].player, who[k[0]].stat)].append(k)
    rows = []
    for ka, kb in itertools.combinations(list(ek), 2):
        ea, eb = who[ek[ka][0][0]], who[ek[kb][0][0]]
        c = classify(ea, eb)
        if c is None:
            continue
        for a in ek[ka]:
            for b in ek[kb]:
                ha, hb = hits[a], hits[b]
                rows.append((c, gm["game_id"], (ea.stat, a[1], int(a[2] * 10)), (eb.stat, b[1], int(b[2] * 10)), a[3], b[3],
                             float(ha.mean()), float(hb.mean()), float((ha & hb).mean())))
    return rows


def measure(rows: list) -> dict:
    """Both links the 181.6 way: a leg's marginal is its cell's realised (or simulated) rate over the scored games."""
    y, p = defaultdict(list), defaultdict(list)
    for r in rows:
        y[r[2]].append(r[4]); y[r[3]].append(r[5])
        p[r[2]].append(r[6]); p[r[3]].append(r[7])
    y = {k: float(np.mean(v)) for k, v in y.items()}
    p = {k: float(np.mean(v)) for k, v in p.items()}
    out = {}
    for c in CLASSES:
        rs = [r for r in rows if r[0] == c]
        if not rs:
            continue
        gid = np.unique([r[1] for r in rs], return_inverse=True)[1]
        res = {}
        for name, v in (("hist", [r[4] * r[5] - y[r[2]] * y[r[3]] for r in rs]),
                        ("sim", [r[8] - p[r[2]] * p[r[3]] for r in rs])):
            v = 100 * np.array(v)
            m = v.mean()
            s = np.bincount(gid, weights=v - m)
            res[name] = float(m)
            res[name + "_se"] = float(np.sqrt((s ** 2).sum()) / len(v))
        res["n"], res["games"] = len(rs), int(gid.max() + 1)
        out[c] = res
    return out


def log_loss(rows: list) -> dict:
    """"Both legs hit": the games' own joint price against multiplying the same games' two single prices. Negative = the games win.
    Intervals are 95%, clustered by game."""
    def ll(p, y):
        p = np.clip(p, 0.5 / N, 1 - 0.5 / N)
        return -(y * np.log(p) + (1 - y) * np.log(1 - p))

    y = np.array([r[4] * r[5] for r in rows], float)
    d = ll(np.array([r[8] for r in rows]), y) - ll(np.array([r[6] * r[7] for r in rows]), y)
    cls = np.array([r[0] for r in rows])
    gid = np.unique([r[1] for r in rows], return_inverse=True)[1]
    out = {}
    for name, keep in [(c, cls == c) for c in CLASSES] + [("pooled_accepted", np.isin(cls, ACCEPTED)), ("pooled_all_eight", np.isin(cls, CLASSES))]:
        if not keep.any():
            continue
        v, g = d[keep], np.unique(gid[keep], return_inverse=True)[1]
        m = float(v.mean())
        se = float(np.sqrt((np.bincount(g, weights=v - m) ** 2).sum()) / len(v))
        out[name] = {"diff": m, "lo": m - 1.96 * se, "hi": m + 1.96 * se, "n": len(v), "games": int(g.max() + 1)}
    return out


def rows_for(ents: dict, seasons: list, pool) -> list:
    gm = S.games[S.games.season.isin(seasons)]
    jobs = [({k: getattr(r, k) for k in ("game_id", "season", "week", "spread_line", "total_line", "home_team", "away_team")},
             ents[r.game_id]) for r in gm.itertuples() if r.game_id in ents]
    return [x for part in pool.map(one_game, jobs, chunksize=4) for x in part]


if __name__ == "__main__":
    ents = entities(Path(sys.argv[1]), Path(sys.argv[2]))
    seasons = [int(s) for s in sys.argv[3].split(",")]
    with get_context("spawn").Pool(6) as pool:
        rows = rows_for(ents, seasons, pool)
    res = {"links": measure(rows), "log_loss": log_loss(rows)}
    tag = sys.argv[3].replace(",", "-")
    safe_out(CACHE / f"links_{tag}.json").write_text(json.dumps(res, indent=1))
    safe_out(HERE / f"links_{tag}.json").write_text(json.dumps(res, indent=1))
    print({c: (round(v["sim"], 2), round(v["hist"], 2), round(v["hist_se"], 2), v["n"], v["games"]) for c, v in res["links"].items()})
    print({c: (round(v["diff"], 5), round(v["lo"], 5), round(v["hi"], 5)) for c, v in res["log_loss"].items()})
