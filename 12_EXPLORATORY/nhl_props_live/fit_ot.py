"""W175.2: how overtime goals and assists spread over a lineup. Fit on 2023-24 + 2024-25, checked on 2025-26. No quotes are read.

    python3 fit_ot.py DIR/exp_output/NHL_EVENTS

For each OT goal the candidates are the scoring team's dressed skaters; a skater's weight is (mean ice time over his last 10 games) ** gamma x the
layer's own scoring (or assist) multiplier, both from earlier games only. gamma = 1 is the regulation weight. Writes out/fit_ot.json.
"""
import gzip
import json
import sys
from collections import defaultdict, deque
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.nhl_engine import player_layer_v1 as PL  # noqa: E402

FIT, TEST = (2023, 2024), (2025,)
GAMMAS = np.round(np.arange(0.0, 6.01, 0.25), 2)


def ot_assists(store: Path, season: int, game_id: int) -> list:
    """[(scorer, [assisters])] for the OT goals of one game, from the raw play-by-play."""
    d = json.load(gzip.open(store / "raw" / "pbp" / str(season) / f"{game_id}.json.gz", "rt"))["payload"]
    out = []
    for p in d["plays"]:
        if p.get("typeDescKey") == "goal" and p["periodDescriptor"]["periodType"] == "OT":
            x = p["details"]
            out.append((x["scoringPlayerId"], [x[k] for k in ("assist1PlayerId", "assist2PlayerId") if x.get(k)]))
    return out


def observations(store: Path) -> list:
    seasons = FIT + TEST
    games = pd.concat([pd.read_parquet(store / f"games_{s}.parquet") for s in seasons])
    games = games[games.game_type == 2].sort_values(["start_time_utc", "game_id"])
    box = pd.concat([pd.read_parquet(store / f"box_players_{s}.parquet", columns=PL._BOX_COLS) for s in seasons])
    box = box[box["group"] != "goalies"]
    by_game = {g: v for g, v in box.groupby("game_id")}
    hist, tot, obs = defaultdict(lambda: deque(maxlen=10)), defaultdict(lambda: np.zeros(4)), []
    lg = {s: PL.league_rates(pd.concat([pd.read_parquet(store / f"box_players_{t}.parquet", columns=PL._BOX_COLS) for t in (s - 2, s - 1)]), s) for s in seasons}
    for g in games.itertuples():
        b = by_game.get(g.game_id)
        if b is None:
            continue
        if g.last_period_type == "OT":
            for scorer, assisters in ot_assists(store, g.season, g.game_id):
                team = b[b.team_id == int(b[b.player_id == scorer].team_id.iloc[0])]
                toi, ms, ma, ids = [], [], [], []
                for r in team.itertuples():
                    if len(hist[r.player_id]) < 1:
                        continue
                    goals, sog, ast, minutes = tot[r.player_id]
                    m = PL.multipliers(PL.Skater(str(r.player_id), 0.0, 0.0, goals, sog, ast, minutes), lg[g.season])
                    ids.append(r.player_id)
                    toi.append(np.mean(hist[r.player_id]))
                    ms.append(m[0])
                    ma.append(m[1])
                if scorer in ids:
                    obs.append(dict(season=g.season, game=g.game_id, ids=ids, toi=np.array(toi), ms=np.array(ms), ma=np.array(ma),
                                    scorer=scorer, assisters=assisters))
        for r in b.itertuples():
            hist[r.player_id].append(r.toi_s)
            tot[r.player_id] += (r.goals, r.sog, r.assists, r.toi_s / 60.0)
    return obs


def loglik(o: dict, gamma: float, kind: str) -> float:
    rel = (o["toi"] / o["toi"].mean()) ** gamma
    if kind == "goal":
        w = rel * o["ms"]
        return float(np.log(w[o["ids"].index(o["scorer"])] / w.sum()))
    w = rel * o["ma"]
    w[o["ids"].index(o["scorer"])] = 0.0
    total = 0.0
    for a in o["assisters"]:
        if a in o["ids"]:
            i = o["ids"].index(a)
            total += float(np.log(w[i] / w.sum()))
            w[i] = 0.0
    return total


def main(store: str) -> None:
    obs = observations(Path(store))
    fit, test = [o for o in obs if o["season"] in FIT], [o for o in obs if o["season"] in TEST]
    out = dict(n_fit=len(fit), n_test=len(test))
    for kind in ("goal", "assist"):
        g = float(GAMMAS[int(np.argmax([sum(loglik(o, x, kind) for o in fit) for x in GAMMAS]))])
        d = np.array([loglik(o, g, kind) - loglik(o, 1.0, kind) for o in test])
        rng = np.random.default_rng(0)
        boot = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(4000)]
        out[kind] = dict(gamma=g, test_gain_per_goal_vs_regulation_weight=round(float(d.mean()), 4),
                         ci90=[round(float(x), 4) for x in np.percentile(boot, [5, 95])])
    n = np.array([len(o["assisters"]) for o in fit])
    out["ot_assist_split"] = [round(float((n == k).mean()), 4) for k in (0, 1, 2)]
    nt = np.array([len(o["assisters"]) for o in test])
    out["ot_assist_split_test"] = [round(float((nt == k).mean()), 4) for k in (0, 1, 2)]
    (HERE / "out").mkdir(exist_ok=True)
    safe_out(HERE / "out" / "fit_ot.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1])
