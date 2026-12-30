"""W187.3 step 5: the assumed goalie (the previous game's starter) against the one who started, 2022-23 to 2025-26.

Each season is scored with engine weights fitted on the other three, on the assumed goalie as the shipped engine is.
Reported, not a gate. Env NHL_EVENTS_DIR."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "nhl_182"), str(HERE.parent), str(HERE.parents[1] / "src")]
import goalie as G  # noqa: E402
import totals as T  # noqa: E402

LINES = list(T.LINES)


def losses(m, fr, games):
    """Per game: winner log loss and mean log loss over the total lines."""
    lh, la = m.rates(fr)
    win, over = T.probs(T.base_tables(lh, la, m.k, m.tie_odds), m.p_home_ot)[0], None
    p_home = T.mean_and_win(T.base_tables(lh, la, m.k, m.tie_odds), m.p_home_ot)[1]
    y_tot = np.stack([[g["fh"] + g["fa"] > x for x in LINES] for g in games]).astype(float)
    y_win = np.array([g["fh"] > g["fa"] for g in games], float)
    return {"winner": T.loss(p_home[:, None], y_win[:, None])[:, 0], "totals": T.loss(win, y_tot).mean(axis=1)}, p_home


def starts_again(root):
    """Per season: how often the man who started a team's previous game starts its next one (box scores; a relief man does not count)."""
    fr, bx, _ev, _ = G.NI.build_frame(root)
    g = pd.concat([pd.read_parquet(f"{root}/games_{s}.parquet") for s in G.NI.SEASONS], ignore_index=True)
    g = g[g.game_id.astype("int64").isin(fr.game_id)].assign(day=lambda x: pd.to_datetime(x.game_date_et)).sort_values(["day", "game_id"])
    gl = bx[(bx["group"] == "goalies") & (bx["starter"] == True)].drop_duplicates(["game_id", "team_id"])  # noqa: E712
    gl = {(int(r.game_id), int(r.team_id)): int(r.player_id) for r in gl.itertuples()}
    last, seen = {}, defaultdict(list)
    for r in g.itertuples():
        for team in (int(r.home_team_id), int(r.away_team_id)):
            pid = gl.get((int(r.game_id), team))
            if pid is None:
                continue
            prev = last.get((int(r.season), team))
            if prev:
                again = float(prev[0] == pid)
                seen[(str(r.season)[:4], "all")].append(again)
                seen[(str(r.season)[:4], "back_to_back" if (r.day - prev[1]).days == 1 else "rested")].append(again)
            last[(int(r.season), team)] = (pid, r.day)
    return {f"{s} {k}": {"pct": round(100 * float(np.mean(v)), 1), "team_games": len(v)} for (s, k), v in sorted(seen.items())}


def main():
    import os

    _m, _shares, games, _ev = T.load()
    fr, st = G.starters(os.environ["NHL_EVENTS_DIR"])
    fr = fr.set_index("game_id").loc[[g["gid"] for g in games]].reset_index()
    named = fr.copy()
    differs = {}
    for side, is_home in (("h", True), ("a", False)):
        real = [st[(g["gid"], is_home)]["gs"] if (g["gid"], is_home) in st else fr[f"gs_{side}"].iloc[i] for i, g in enumerate(games)]
        differs[side] = np.abs(np.array(real, float) - fr[f"gs_{side}"].fillna(0).to_numpy()) > 1e-12
        named[f"gs_{side}"] = real
    season = np.array([g["season"] for g in games])
    out, pooled = {"starts_again": starts_again(os.environ["NHL_EVENTS_DIR"])}, {"winner": {}, "totals": {}}
    for s in sorted(set(season.tolist())):
        tr, te = season != s, season == s
        train = [g for g, k in zip(games, tr) if k]
        test = [g for g, k in zip(games, te) if k]
        m = G.M.fit(fr[tr], np.array([g["rh"] for g in train], float), np.array([g["ra"] for g in train], float),
                    np.array([g["fh"] > g["fa"] for g in train], float))
        a, pa = losses(m, fr[te], test)
        b, pb = losses(m, named[te], test)
        row = {"games": int(te.sum()), "sides_real_differs_pct": round(float(100 * np.mean([differs["h"][te], differs["a"][te]])), 1),
               "winner_move_c_mean": round(float(100 * np.abs(pb - pa).mean()), 3), "winner_move_c_max": round(float(100 * np.abs(pb - pa).max()), 2)}
        for k in ("winner", "totals"):
            d = b[k] - a[k]
            row[k] = {"assumed": float(a[k].mean()), "started": float(b[k].mean()), "diff": float(d.mean())}
            pooled[k].update({g["gid"]: [float(x)] for g, x in zip(test, d)})
        out[str(s)] = row
    for k, v in pooled.items():
        mean, lo, hi = T.cluster_bootstrap(v, alpha=0.10)
        out[f"pooled_{k}"] = {"diff": mean, "lo90": lo, "hi90": hi, "games": len(v)}
    print(json.dumps(out, indent=1))
    T.safe_out(HERE / "goalie_worth.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
