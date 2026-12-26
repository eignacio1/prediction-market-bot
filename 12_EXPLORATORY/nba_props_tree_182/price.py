"""W182.1 step 3: Wave 180's v2 price as of tip-240 for every listed player-stat in the pull, played or not.

Wave 180's `walk` prices only players who have a box row in the game (its rows were played rows), so choosing from them
would look ahead. This runs the same function with that one rule replaced: the wanted players are those Kalshi listed, on
their latest team. Check: on rows Wave 180 also priced, the means must match its rows180.pkl. No result is used here.
Usage: price.py --store <NBA_EVENTS/raw> --w180 <nba_180 cache dir> --raw <pull dir> --out <dir>"""
from __future__ import annotations

import argparse
import collections
import gzip
import inspect
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "src", HERE.parent / "nba_180", HERE.parent / "nba_props_179", HERE.parent):
    sys.path.insert(0, str(p))
import props as P  # noqa: E402  (W180.1: walk, families, read_box; V, R)

V, R, STATS = P.V, P.R, P.STATS
SEASON = 2026
SWAPS = (
    ("here = [p for p in g.person_id if p in mine]", "here = [p for p, v in mine.items() if v[1] == team and p in hist[team]]"),
    ("i = mine[p]", "i = mine[p][0]"),
    ("name = g.key_name[g.person_id == p].iloc[0]\n                    rows_p = h[p]",
     'rows_p = h[p]\n                    name = rows_p[-1]["name"]'),
    ("want[(r.season, r.game)][r.player] = i", "want[(r.season, r.game)][r.player] = (i, r.team_id)"),
    ("recs: list = [None] * len(rows)", "recs: list = [{} for _ in range(len(rows))]"),
)


def walk_listed():
    src = inspect.getsource(P.walk)
    for old, new in SWAPS:
        if src.count(old) != 1:
            raise SystemExit(f"walk changed: {old!r}")
        src = src.replace(old, new)
    ns = dict(vars(P))
    exec(compile(src, "walk_listed", "exec"), ns)
    ns["SHARES"] = json.loads((HERE.parent / "nba_props_path" / "SHARE_TABLE.json").read_text())
    return ns["walk"]


def pulled(raw: Path) -> list:
    return [json.load(gzip.open(f, "rt")) for f in sorted(raw.glob("g*.json.gz"))]


def main(store: Path, w180: Path, raw: Path, out: Path) -> None:
    games = [g for g in pulled(raw) if g["markets"]]
    old = pd.read_pickle(w180 / "rows180.pkl")
    old = old[old.season == SEASON].copy()
    old["gk"] = old.game.astype(str).str.lstrip("0")
    team_rows = {}                      # team-level inputs (opponent, vacated minutes) from any teammate's row
    box = P.read_box(store)
    box["gk"] = box.game_id.astype(str).str.lstrip("0")
    tri = {(r.gk, r.team_tricode): r.team_id for r in box[["gk", "team_tricode", "team_id"]].drop_duplicates().itertuples()}
    team_of = {(r.gk, r.person_id): r.team_id for r in box[["gk", "person_id", "team_id"]].itertuples()}
    for r in old.to_dict("records"):
        t = team_of.get((r["gk"], r["player"]))
        if t is not None:
            team_rows.setdefault((r["gk"], t), r)
    gid_type = {str(g).lstrip("0"): g for g in old.game.unique()}

    want, skipped = [], collections.Counter()
    for g in games:
        gk = g["game"].lstrip("0")
        for player, team in {(m["player"], m["team"]) for m in g["markets"]}:
            tid = tri.get((gk, team))
            mate = team_rows.get((gk, tid))
            if mate is None:
                skipped["team_not_priced_in_w180"] += 1
                continue
            want.append(dict(season=SEASON, game=gid_type[gk], player=player, team_id=tid, date=mate["date"],
                             vacated=mate["vacated"], **{f"xopp_{s}": mate[f"xopp_{s}"] for s in STATS}))
    rows = pd.DataFrame(want)

    cache = out / "walked.pkl"
    if cache.exists():
        d = pd.read_pickle(cache)
    else:
        _shots, rbox, sch, _codes = R.load(store)
        minutes = pickle.loads((w180 / "minutes.pkl").read_bytes())
        d = walk_listed()(box.drop(columns="gk"), rbox, sch, R.pretip_outs(store), minutes["who"], P.families(store), rows)
        out.mkdir(parents=True, exist_ok=True)
        d.to_pickle(cache)

    priced = d[d["games_n"].notna()].copy()
    skipped["outside_the_roster_rule"] = len(d) - len(priced)
    props = json.loads((HERE.parent / "nba_180" / "PROPS.json").read_text())
    coefs = json.loads((HERE.parent / "nba_props_179" / "FIT.json").read_text())
    for s in STATS:
        priced[f"v2_{s}"] = [V.mean(a, m, coefs[s]["b_b"], x, inc) for a, m, x, inc in
                             zip(priced[f"rate_{s}"], priced.min_if, priced[f"xopp_{s}"], priced[f"inc_{s}"])]
    priced["sd_min"] = [V.sd_minutes(props["sd_coef"], a, b, c, n) for a, b, c, n in
                        zip(priced.season_min, priced.last5, priced.vac_now, priced.games_n)]

    # parity: the same player-game as Wave 180's own row
    both = priced.merge(old, on=["game", "player"], suffixes=("", "_w180"))
    parity = {"rows_compared": len(both),
              **{f"max_abs_{c}": float((both[c] - both[f"{c}_w180"]).abs().max())
                 for c in ["min_if", "sd_min"] + [f"v2_{s}" for s in STATS]},
              "share_of_means_within_001": float(np.mean(np.concatenate(
                  [(both[f"v2_{s}"] - both[f"v2_{s}_w180"]).abs().to_numpy() <= 0.01 for s in STATS])))}

    by = {(str(r.game).lstrip("0"), r.player): r for r in priced.itertuples()}
    quotes = []
    for g in games:
        for m in g["markets"]:
            r = by.get((g["game"].lstrip("0"), m["player"]))
            if r is None:
                skipped["market_without_a_price"] += 1
                continue
            s = m["stat"]
            line = int(m["strike"] + 0.5)
            p = V.at_least(getattr(r, f"v2_{s}"), V.size(props["r"][s]["v2"], r.sd_min, r.min_if), line)
            quotes.append(dict(game=g["game"], player=m["player"], stat=s, ticker=m["ticker"], v2=round(float(p), 5),
                               role_min=round(float(r.season_min), 2), stars_out=int(r.stars),
                               found_in_lineup=bool(r.found)))
    out.mkdir(parents=True, exist_ok=True)
    (out / "prices.json").write_text(json.dumps({"parity": parity, "skipped": skipped, "prices": quotes}))
    print(json.dumps({"parity": parity, "skipped": skipped, "priced": len(quotes)}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for a in ("store", "w180", "raw", "out"):
        ap.add_argument(f"--{a}", type=Path, required=True)
    a = ap.parse_args()
    main(a.store, a.w180, a.raw, a.out)
