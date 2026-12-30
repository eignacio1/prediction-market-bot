"""W188.2 (SPEC): the two judged questions, scored once. Orders are 186.4's ``score.orders`` (184.3's rule) unchanged.
    python3.11 judge.py exists      (before any score: what is quoted; reads no settlement, fill or worth)
    python3.11 judge.py check       (200 drawn markets a sport: box stat against Kalshi's settlement)
    python3.11 judge.py score       (judged once)"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE.parent / "resting_baseball_186"), str(ROOT / "src"), str(HERE.parent), str(HERE.parent / "resting_184"),
                str(HERE.parent / "nba_props_tree_182")]

import pull as P  # noqa: E402  (first: 186.4's, before analyze puts other folders' pull.py on the path)
import score as S  # noqa: E402  (186.4's: orders, played, PLACE)
import analyze  # noqa: E402
import resting as R  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

RAW = HERE / "_raw"
P.RAW = RAW
QUESTIONS = {"Q1_baseball": ("MLB", ("KXMLBTB", "KXMLBHR")),
             "Q2_football": ("NFL", ("KXNFLREC", "KXNFLRECYDS", "KXNFLRSHYDS"))}
NFL_COLS = {"KXNFLREC": "receptions", "KXNFLRECYDS": "receiving_yards", "KXNFLRSHYDS": "rushing_yards"}
ALPHA = 0.10


def games(sport: str, digest=None):
    for f in sorted((RAW / sport).glob("*.json.gz")):
        blob = f.read_bytes()
        if digest is not None:
            digest.update(f.name.encode() + hashlib.sha256(blob).digest())
        g = json.loads(gzip.decompress(blob))
        yield g["game"], [m for m in g["rows"] if m["series"] in QUESTIONS["Q1_baseball" if sport == "MLB" else "Q2_football"][1]]


def exists() -> None:
    out = {}
    for name, (sport, kinds) in QUESTIONS.items():
        t = {s: {"markets": 0, "missing_404": 0, "no_candles": 0, "two_sided_at_240": 0, "orders_under": 0, "games": set(),
                 "games_with_order": set(), "first": "9", "last": "0", "route_live": 0, "two_sided_live": 0} for s in kinds}
        for game, rows in games(sport):
            for m in rows:
                x, c = t[m["series"]], m["candles"]
                x["markets"] += 1
                x["games"].add(game["gid"])
                x["first"], x["last"] = min(x["first"], game["date"]), max(x["last"], game["date"])
                x["route_live"] += m.get("route") == "live"
                if c is None:
                    x["missing_404"] += 1
                    continue
                x["no_candles"] += not c
                q = R.quote(c, [r[0] for r in c], game["start"] - 60 * S.PLACE)
                if not q:
                    continue
                x["two_sided_at_240"] += 1
                x["two_sided_live"] += m.get("route") == "live"
                if R.limit_price(S.OFFER, "under", *q) is not None:
                    x["orders_under"] += 1
                    x["games_with_order"].add(game["gid"])
        every = set().union(*(x["games_with_order"] for x in t.values()))
        for x in t.values():
            x["games"], x["games_with_order"] = len(x["games"]), len(x["games_with_order"])
        out[name] = {"games_with_an_order": len(every), "kinds": t}
        print(name, json.dumps(out[name], indent=1))
    safe_out(HERE / "EXISTS.json").write_text(json.dumps(out, indent=1) + "\n")


def nfl_stats() -> pd.DataFrame:
    s = P.nfl_stats(RAW / "nflverse")[1][2026].set_index(["game_id", "player_id"])
    return s[~s.index.duplicated()]


def check() -> None:
    P.END = "2026-12-29"
    stats, out = nfl_stats(), {}
    for sport in ("MLB", "NFL"):
        every = [(game, r) for game, rows in games(sport) for r in rows]
        drawn = random.Random(P.SEED).sample(every, min(200, len(every)))
        c = {"markets": len(every), "drawn": len(drawn), "no_settlement": 0, "no_box_row": 0, "no_box_row_settled": [],
             "compared": 0, "differ": [], "part_paid_all_markets": sum(r["settle"] not in (None, 0.0, 1.0) for _, r in every),
             "unsettled_all_markets": sum(r["settle"] is None for _, r in every)}
        box = {}
        for game, r in drawn:
            if sport == "MLB":
                if game["gid"] not in box:
                    box[game["gid"]] = {x["pid"]: x for x in P.load(RAW / "mlb_box" / f"{game['gid']}.json.gz")}
                x = box[game["gid"]].get(r["pid"], {})
                v = x.get(P.MLB[r["series"]]) if x.get("pa") else None
            else:
                key = (game["gid"], r["pid"])
                v = float(stats.loc[key][NFL_COLS[r["series"]]]) if key in stats.index else None
            if r["settle"] is None:
                c["no_settlement"] += 1
            elif v is None:
                c["no_box_row"] += 1
                c["no_box_row_settled"].append(r["settle"])
            else:
                c["compared"] += 1
                if r["settle"] != float(v > r["strike"]):
                    c["differ"].append([r["ticker"], v, r["strike"], r["settle"]])
        v = c.pop("no_box_row_settled")
        c["no_box_row_paid_yes"], c["no_box_row_paid_part"] = sum(x == 1.0 for x in v), sum(x not in (0.0, 1.0) for x in v)
        out[sport] = c
    safe_out(HERE / "CHECK.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


def orders() -> tuple[pd.DataFrame, str]:
    P.END = "2026-12-29"
    digest, out = hashlib.sha256(), []
    stats, batted = nfl_stats(), S.played()
    for sport in ("MLB", "NFL"):
        for game, rows in games(sport, digest):
            for m in rows:
                if m["candles"] is None or m["settle"] is None:
                    continue
                for r in S.orders(m["candles"], game["start"], game["date"], float(m["settle"]), m["series"]):
                    played = (game["gid"], m["pid"], "bat") in batted if sport == "MLB" else (game["gid"], m["pid"]) in stats.index
                    r.update(sport=sport, game=f"{sport}:{game['gid']}", date=game["date"], stat=m["series"], played=played)
                    out.append(r)
    d = pd.DataFrame(out)
    d["w_worst"], d["w_best"] = np.where(d.worst, d.net, 0.0), np.where(d.best, d.net, 0.0)
    d["half"] = 0
    for s in d.stat.unique():                                    # halves are cut inside each kind (SPEC)
        i = d.stat == s
        g = d.loc[i, ["game", "date"]].drop_duplicates()
        d.loc[i, "half"] = np.where(d.loc[i, "date"].map(dict(zip(g.date, analyze.blocks(g)))) < 3, 1, 2)
    return d, digest.hexdigest()


def per_game(t: pd.DataFrame, col: str) -> pd.DataFrame:
    """One number a game: the mean of that game's orders, one row and one weight a game."""
    return t.groupby("game", as_index=False)[col].mean()


def worth(t: pd.DataFrame, col: str = "w_worst") -> dict:
    g = per_game(t, col)
    return {**R.ci(g, col), "orders": len(t), "se": round(R.se_clustered(g, col), 5)}


def one(t: pd.DataFrame) -> dict:
    g = per_game(t, "w_worst")
    se = R.se_clustered(g, "w_worst")
    r = {"games": len(g), "orders": len(t), "worth_worst": R.ci(g, "w_worst"), "se": round(se, 5),
         "p_one_sided": float(1 - R.Z.cdf(g.w_worst.mean() / se)),
         "halves": [round(float(per_game(t[t.half == h], "w_worst").w_worst.mean()), 5) for h in (1, 2)],
         "half_games": [int(t[t.half == h].game.nunique()) for h in (1, 2)],
         "games_needed_for_2c": R.games_needed(g, "w_worst"), "fill_worst": round(float(t.worst.mean()), 4),
         "fill_best": round(float(t.best.mean()), 4), "worth_best": worth(t, "w_best"), "through": str(t.date.max())[:10]}
    return r


def score() -> None:
    d, digest = orders()
    under = d[d.side == "under"]
    res = {"inputs_sha256": digest, "rule": [S.OFFER, S.PLACE, S.CANCEL], "questions": {}}
    for name, (sport, _) in QUESTIONS.items():
        res["questions"][name] = one(under[under.sport == sport])
    q = res["questions"]
    for r, adj in zip(q.values(), holm([r["p_one_sided"] for r in q.values()], alpha=ALPHA)):
        r["p_holm"] = round(float(adj["p_adj"]), 5)
        r["pass"] = bool(adj["reject"] and r["worth_worst"]["lo"] > 0 and min(r["halves"]) > 0)
        r["verdict"] = "pass" if r["pass"] else "fail" if r["games_needed_for_2c"] <= r["games"] else "short"
    res["beside_never_judged"] = {
        "each_kind_under": {s: {**worth(t), "fill": round(float(t.worst.mean()), 4),
                                "halves": [worth(t[t.half == h])["mean"] for h in (1, 2)]} for s, t in under.groupby("stat")},
        "overs": {s: worth(t) for s, t in d[d.side == "over"].groupby("stat")},
        "under_at_the_ask": {s: worth(t, "take_now") for s, t in under.groupby("stat")},
        "did_not_play": {s: {"orders": len(t), "no_play": int((~t.played).sum()), "no_play_filled": int((~t.played & t.worst).sum()),
                             "no_play_worth_sum": round(float(t.w_worst[~t.played].sum()), 4),
                             "worth_played_only": worth(t[t.played])} for s, t in under.groupby("stat")},
        "ranges": {f"{s}:{rg}": {**worth(t), "fill": round(float(t.worst.mean()), 4)} for (s, rg), t in under.groupby(["stat", "range"])}}
    safe_out(HERE / "RESULT.json").write_text(json.dumps(res, indent=1) + "\n")
    for name, r in q.items():
        w = r["worth_worst"]
        print(f"{name} games {r['games']} orders {r['orders']} fill {r['fill_worst']}/{r['fill_best']} worth {100*w['mean']:+.2f}c "
              f"se {100*r['se']:.2f} lo {100*w['lo']:+.2f} p_holm {r['p_holm']} halves {r['halves']} need {r['games_needed_for_2c']} "
              f"{r['verdict']}")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("step", choices=("exists", "check", "score"))
    {"exists": exists, "check": check, "score": score}[a.parse_args().step]()
