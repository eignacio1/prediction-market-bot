"""W175.2: split (our price - mid) by cause on October 2026 ladders, which set no parameter. One quote per ticker at the decision time.

    python3 gap.py DIR/exp_output/NHL_EVENTS

Variants, each the real producer with one input swapped:
  before    the layer as W174.5 left it (old lineup rule, no overtime)
  ot        + the overtime goal
  after     + lineup from the team's last game (what ships)
  dressed   after, lineup = the skaters who did dress            (uses the game itself: diagnostic only, never a price)
  toi       dressed, ice share = that game's actual ice time     (diagnostic only)
  level     after, team goals tilted to the market's totals ladder (diagnostic only)
"""
import gzip
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.board_draws import box_sources as BS, legs as L, price as PR, producers as P  # noqa: E402
from prediction_market_bot.nhl_engine import player_layer_v1 as PL  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

QUOTES = ROOT / "12_EXPLORATORY/nhl_props_shape/out/collected_nhl_props.jsonl.gz"
BEFORE = "2026-11-01"
VARIANTS = ("before", "ot", "after", "dressed", "toi")
FAMS = ("KXNHLGOAL", "KXNHLPTS")
REAL_TEAM_INPUTS, REAL_SHOOTOUT = PL.team_inputs, PL.shootout_share


def quoted_games() -> list:
    rows = [json.loads(x) for x in gzip.open(QUOTES, "rt")]
    return sorted((r for r in rows if r["tip"] < BEFORE and any(r["families"].get(f, {}).get("quotes") for f in FAMS)), key=lambda r: r["tip"])


def two_sided(q) -> bool:
    return bool(q["bid"] and q["ask"] and 0 < q["bid"] <= q["ask"] < 1)


def w174_inputs(box, names, team_id):
    """The lineup rule as W174.5 left it: 3+ of the team's last 10 games, top 18 by ice time."""
    _sk, goalies, counts = REAL_TEAM_INPUTS(box, names, team_id)
    team = box[box.team_id == team_id]
    order = team.drop_duplicates("game_id").sort_values("start")["game_id"].tolist()[-PL.LAST_GAMES:]
    agg = team[team.game_id.isin(order) & (team["group"] != "goalies")].groupby("player_id")["toi_s"].agg(["size", "mean"])
    agg = agg[agg["size"] >= 3].sort_values("mean", ascending=False).head(PL.MAX_SKATERS)
    tot = box[box.player_id.isin(agg.index)].groupby("player_id")[["goals", "sog", "assists", "toi_s"]].sum()
    ppw = agg["mean"] ** 2 * (agg["mean"].rank(ascending=False, method="first") <= 12)
    ppw, evw = ppw / ppw.sum(), agg["mean"] / agg["mean"].sum()
    sk = [PL.Skater(str(int(p)), float(evw[p]), float(ppw[p]), float(tot.loc[p, "goals"]), float(tot.loc[p, "sog"]),
                    float(tot.loc[p, "assists"]), float(tot.loc[p, "toi_s"]) / 60.0) for p in agg.index]
    return sk, goalies, counts


def oracle_inputs(actual: pd.DataFrame, use_actual_toi: bool):
    """A ``team_inputs`` whose lineup is who dressed in this game. Counts and (unless ``use_actual_toi``) ice time stay from earlier games."""
    def inputs(box, names, team_id):
        _sk, goalies, counts = REAL_TEAM_INPUTS(box, names, team_id)
        now = actual[(actual.team_id == team_id) & (actual["group"] != "goalies")]
        past = box[box.player_id.isin(now.player_id)].sort_values("start")
        toi = past.groupby("player_id").tail(PL.LAST_GAMES).groupby("player_id")["toi_s"].mean()
        if use_actual_toi:
            toi = now.set_index("player_id")["toi_s"]
        toi = toi.reindex(now.player_id).fillna(toi.min())
        tot = past.groupby("player_id")[["goals", "sog", "assists", "toi_s"]].sum().reindex(now.player_id).fillna(0.0)
        ppw = toi ** 2 * (toi.rank(ascending=False, method="first") <= 12)
        ppw, evw = ppw / ppw.sum(), toi / toi.sum()
        sk = [PL.Skater(str(int(p)), float(evw[p]), float(ppw[p]), float(tot.loc[p, "goals"]), float(tot.loc[p, "sog"]),
                        float(tot.loc[p, "assists"]), float(tot.loc[p, "toi_s"]) / 60.0) for p in now.player_id]
        return sk, goalies, counts
    return inputs


def tilt_to_totals(g, main) -> np.ndarray:
    """Draw weights c ** total goals, c chosen so the mean price error on the totals ladder is zero (Poisson scaling of both teams' rates)."""
    total = np.asarray(g.home) + np.asarray(g.away)
    ladder = [(int(q["ticker"].rsplit("-", 1)[1]), (q["bid"] + q["ask"]) / 2) for q in main
              if q["ticker"].startswith("KXNHLTOTAL-") and two_sided(q) and 0.1 < (q["bid"] + q["ask"]) / 2 < 0.9]
    lo, hi = 0.6, 1.6
    for _ in range(30):
        c = (lo + hi) / 2
        w = c ** (total - total.mean())
        err = np.mean([np.average(total >= k, weights=w) - mid for k, mid in ladder]) if ladder else 0.0
        lo, hi = (lo, c) if err > 0 else (c, hi)
    return (c ** (total - total.mean())) if ladder else np.ones(len(total))


def main(store: str) -> None:
    src = BS.NhlBoxSource(store_root=store, muse_dir=str(ROOT / "qualitative_data/archive_vendor/snapshots/live/nhl"))
    full = pd.read_parquet(Path(store) / "box_players_2026.parquet", columns=PL._BOX_COLS)
    legs, scratch, teams, skipped = [], {"w174": [0, 0], "now": [0, 0]}, [], []
    for rec in quoted_games():
        game = P.parse_game("nhl", rec["suffix"])
        game = P.Game("nhl", game.event, game.away, game.home, src.tip_for(game))
        as_of = datetime.strptime(rec["decision"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        actual = full[full.game_id == rec["gid"]]
        if actual.empty:
            skipped.append((rec["suffix"], "no_box"))
            continue
        draws = {}
        for v in VARIANTS:
            os.environ["PM_NHL_PLAYER_DRAWS"] = "1"
            PL.shootout_share = (lambda *a: None) if v == "before" else REAL_SHOOTOUT
            PL.team_inputs = oracle_inputs(actual, v == "toi") if v in ("dressed", "toi") else w174_inputs if v in ("before", "ot") else REAL_TEAM_INPUTS
            draws[v] = P.produce(game, as_of, source=src)
        PL.shootout_share, PL.team_inputs = REAL_SHOOTOUT, REAL_TEAM_INPUTS
        layer = draws["after"].inputs_stamp.get("player_layer", {})
        if "skipped" in layer:
            skipped.append((rec["suffix"], layer["skipped"]))
            continue
        box, _names = PL.read_store(store, src._rows.seasons, as_of)
        m = src._sched(game)
        for t in (m["home_team_id"], m["away_team_id"]):
            dressed = set(actual.player_id.astype(int))
            for name, rule in (("w174", w174_inputs), ("now", REAL_TEAM_INPUTS)):
                listed = [int(s.pid) for s in rule(box, {}, int(t))[0]]
                scratch[name][0] += sum(p not in dressed for p in listed)
                scratch[name][1] += len(listed)
        w = tilt_to_totals(draws["after"], rec["main"])
        w = w / w.sum()
        g = draws["after"]
        real = actual[actual["group"] != "goalies"]
        teams.append(dict(game=rec["suffix"], model=float(np.mean(np.asarray(g.home) + np.asarray(g.away))),
                          level=float(np.average(np.asarray(g.home) + np.asarray(g.away), weights=w)), real=int(real.goals.sum())))
        for fam in FAMS:
            for q in rec["families"].get(fam, {}).get("quotes", []):
                leg = L.parse_ticker(q["ticker"])
                row = dict(fam=fam, ticker=q["ticker"], game=rec["suffix"], two=two_sided(q), mid=(q["bid"] + q["ask"]) / 2 if two_sided(q) else None,
                           yes=None if q.get("result") not in ("yes", "no") else int(q["result"] == "yes"))
                for v in VARIANTS:
                    r = PR.price_leg(draws[v], leg)
                    row[v], row[v + "_why"] = r["p"], r["reason"]
                row["level"] = None if row["after"] is None else PR.price_leg(g, leg, w=w)["p"]
                legs.append(row)
        print(rec["suffix"], flush=True)
    out = dict(games=len(teams), skipped=skipped, late_scratch={k: dict(listed_not_dressed=a, listed=b) for k, (a, b) in scratch.items()},
               team_goals={k: round(float(np.mean([t[k] for t in teams])), 3) for k in ("model", "level", "real")}, fams={})
    for fam in FAMS:
        rows = [x for x in legs if x["fam"] == fam and x["two"]]
        names = VARIANTS + ("level",)
        same = [x for x in rows if all(x[v] is not None for v in names)]
        f = dict(tickers=sum(x["fam"] == fam for x in legs), two_sided=len(rows), priced_after=sum(x["after"] is not None for x in rows),
                 compared_on=len(same), mean_mid=round(float(np.mean([x["mid"] for x in same])), 4), variants={})
        for v in names + ("after_minus_before", "ot_minus_before"):
            cl = {}
            for x in same:
                cl.setdefault(x["game"], []).append(x["after"] - x["before"] if v == "after_minus_before" else x["ot"] - x["before"] if v == "ot_minus_before" else x[v] - x["mid"])
            b = cluster_bootstrap(cl, b=4000, seed=0, alpha=0.10)
            f["variants"][v] = dict(zip(("mean", "lo90", "hi90"), (round(float(x), 4) for x in b)))
        res = [x for x in same if x["yes"] is not None]
        f["vs_result"] = dict(n=len(res), paid=round(float(np.mean([x["yes"] for x in res])), 4), mid=round(float(np.mean([x["mid"] for x in res])), 4),
                              after=round(float(np.mean([x["after"] for x in res])), 4))
        out["fams"][fam] = f
    (HERE / "out").mkdir(exist_ok=True)
    safe_out(HERE / "out" / "gap.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
