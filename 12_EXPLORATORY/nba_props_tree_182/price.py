"""W182.1 step 3: Wave 180's v2 price as of tip-240 for every listed player-stat in the pull, played or not.

Wave 180's `walk` prices only players who have a box row in the game (its rows were played rows), so choosing from them
would look ahead. This runs the same function with that one rule replaced: the wanted players are those Kalshi listed, on
their latest team. Check: on rows Wave 180 also priced, the means must match its rows180.pkl. No result is used here.
Usage: price.py --store <NBA_EVENTS/raw> --w180 <nba_180 cache dir> --raw <pull dir>
Writes cache/prices.json in this folder."""
from __future__ import annotations

import argparse
import collections
import gzip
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
import props as P  # noqa: E402  (W180.1: families, read_box; V, R)
import walk_listed as WL  # noqa: E402
from _fence import safe_out  # noqa: E402

V, R, STATS = P.V, P.R, P.STATS
SEASON = 2026
def pulled(raw: Path) -> list:
    return [json.load(gzip.open(f, "rt")) for f in sorted(raw.glob("g*.json.gz"))]


def sch_dates(store: Path) -> pd.DataFrame:
    s = pd.read_parquet(store / "schedule" / f"schedule_{SEASON}.parquet", columns=["game_id", "game_date"])
    return pd.DataFrame({"gk": s.game_id.astype(str).str.lstrip("0"),
                         "date": s.game_date.astype(str).str[:10]}).drop_duplicates("gk")


def main(store: Path, w180: Path, raw: Path) -> None:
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

    # wanted: every player with a box row for that team on an earlier date this season (the whole roster, for the team
    # sums), which covers every listed player-stat. Chosen from earlier games only.
    cur = box[box.season == SEASON].merge(sch_dates(store), on="gk")
    first = cur.groupby(["team_id", "person_id"]).date.min()
    team_first = {t: g.droplevel(0).to_dict() for t, g in first.groupby(level=0)}
    want, skipped = [], collections.Counter()
    for gk, tid, date in cur[["gk", "team_id", "date"]].drop_duplicates().itertuples(index=False):
        mate = team_rows.get((gk, tid))
        if mate is None:
            skipped["team_game_not_priced_in_w180"] += 1
            continue
        for player, d0 in team_first[tid].items():
            if d0 < date:
                want.append(dict(season=SEASON, game=gid_type[gk], player=player, team_id=tid, date=mate["date"],
                                 vacated=mate["vacated"], **{f"xopp_{s}": mate[f"xopp_{s}"] for s in STATS}))
    # one team per player and game: the team Kalshi listed them on, else the team of their latest earlier box row (a traded
    # player sits in both teams' histories)
    listed = {(g["game"].lstrip("0"), m["player"]): tri.get((g["game"].lstrip("0"), m["team"]))
              for g in games for m in g["markets"]}
    seen = {p: sorted(zip(g.date, g.team_id)) for p, g in cur.groupby("person_id")}
    def team_for(w):
        t = listed.get((str(w["game"]).lstrip("0"), w["player"]))
        return t if t is not None else [tm for d0, tm in seen[w["player"]] if d0 < w["date"]][-1]
    rows = pd.DataFrame([w for w in want if w["team_id"] == team_for(w)])

    cache = safe_out(HERE / "cache" / "walked.pkl")
    if cache.exists():
        d = pd.read_pickle(cache)
    else:
        _shots, rbox, sch, _codes = R.load(store)
        minutes = pickle.loads((w180 / "minutes.pkl").read_bytes())
        WL.SHARES = json.loads((HERE.parent / "nba_props_path" / "SHARE_TABLE.json").read_text())
        d = WL.walk(box.drop(columns="gk"), rbox, sch, R.pretip_outs(store), minutes["who"], P.families(store), rows)
        d.to_pickle(safe_out(HERE / "cache" / "walked.pkl"))

    priced = d[d["games_n"].notna()].copy()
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
            mean, size = float(getattr(r, f"v2_{s}")), float(V.size(props["r"][s]["v2"], r.sd_min, r.min_if))
            quotes.append(dict(game=g["game"], player=m["player"], stat=s, ticker=m["ticker"],
                               v2=round(float(V.at_least(mean, size, line)), 5), mean=round(mean, 4), size=round(size, 4),
                               nb_r=props["r"][s]["v2"], min_exp=round(float(r.min_if), 3),
                               sd_min=round(float(r.sd_min), 3), role_min=round(float(r.season_min), 2),
                               last5=round(float(r.last5), 2), games_n=int(r.games_n), stars_out=int(r.stars),
                               vac_min=round(float(r.vac_now), 1), listed_out=bool(r.listed_out),
                               found_in_lineup=bool(r.found)))
    skipped["outside_the_roster_rule"] = int(sum((g["game"].lstrip("0"), m["player"]) not in by
                                                 for g in games for m in g["markets"]))
    roster = [dict(game=str(r.game).lstrip("0"), team_id=int(r.team_id), player=int(r.player), listed_out=bool(r.listed_out),
                   min_exp=round(float(r.min_if), 3), points=round(float(r.v2_points), 4)) for r in priced.itertuples()]
    safe_out(HERE / "cache" / "prices.json").write_text(json.dumps({"parity": parity, "skipped": skipped, "prices": quotes, "roster": roster}))
    print(json.dumps({"parity": parity, "skipped": skipped, "priced": len(quotes)}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for a in ("store", "w180", "raw"):
        ap.add_argument(f"--{a}", type=Path, required=True)
    a = ap.parse_args()
    main(a.store, a.w180, a.raw)
