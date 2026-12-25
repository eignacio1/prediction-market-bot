"""W181.1 step 2: what goes with the 300 biggest gaps between today's price and Kalshi's in 2025-26. Descriptive; nothing is fitted
into a price. Each cause is a set of home-minus-away columns; "carries" is the share of the squared gap a least-squares line on those
columns alone explains on these 300 games (and the loss when that cause is dropped from the joint line).
"known" columns use only the injury report an hour before tip and earlier games; "after" columns use tonight's box."""
import json
import pickle
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nba_180"))
import team as T  # noqa: E402

TOP = 300


def history(played):
    """{(game key, team): facts from earlier games only}"""
    out, games, last_team, joined, season = {}, defaultdict(list), {}, {}, None
    for s, day, gid, team, mins in sorted(played, key=lambda r: (r[0], r[1], r[2])):
        if s != season:
            season, games, last_team, joined = s, defaultdict(list), {}, {}
        key = gid.lstrip("0")
        prev = set(games[team][-1][1]) if games[team] else set()
        had = defaultdict(list)
        for _d, g in games[team]:
            for n, m in g.items():
                had[n].append(m)
        out[(key, team)] = dict(prev=prev, avg={n: sum(v) / len(v) for n, v in had.items()},
                                new={n for n, k in joined.items() if k[0] == team and len(games[team]) - k[1] <= 20},
                                played=mins)
        for n in mins:
            if n in last_team and last_team[n] != team:
                joined[n] = (team, len(games[team]))
            last_team[n] = team
        games[team].append((day, mins))
    return out


def side(who, hist):
    out = dict.fromkeys(("sat_listed", "back", "starters_down", "new_player", "sat_unlisted", "after_starters_short"), 0.0)
    for n, v in who["players"].items():
        avg = v["season"]
        listed_out = v["status"] == "Out"
        if listed_out:
            out["sat_listed"] += avg
        elif hist["prev"] and n not in hist["prev"] and n in hist["avg"]:
            out["back"] += avg
        if avg >= 24 and not listed_out:
            out["starters_down"] += v["last5"] - avg
        if n in hist["new"] and not listed_out:
            out["new_player"] += avg
        if not listed_out and n not in hist["played"] and avg >= 12:
            out["sat_unlisted"] += avg
        if avg >= 24 and n in hist["played"]:
            out["after_starters_short"] += hist["played"][n] - avg
    return out


def main() -> None:
    m = pickle.loads((HERE / "cache" / "minutes.pkl").read_bytes())
    hist = history(m["played"])
    d = T.table()
    d = d[(d.season == 2026) & d.kalshi_margin.notna()].copy()
    d["ours"] = d.eng_margin + sum(T.SHIPPED[k] * d[k] for k in T.BASE)
    d["gap"] = d.ours - d.kalshi_margin
    st = pd.read_csv(HERE.parent / "nba_season_stakes" / "states.csv.gz", dtype={"game_id": str})
    state = {(g.lstrip("0"), t): s for g, h, a, hs, as_ in zip(st.game_id, st.home, st.away, st.home_state, st.away_state)
             for t, s in ((h, hs), (a, as_))}
    # record, elimination (ten teams in the conference already past this team's best finish) and the date it happened
    from prediction_market_bot.nba_engine.season_stakes import EAST, SEASON_GAMES, WEST
    wl, elim, rows = defaultdict(lambda: [0, 0]), {}, []
    full = T.table()
    full = full[full.season == 2026]
    info = {}
    for day, g in full.groupby("date", sort=True):
        for conf in (EAST, WEST):
            for t in conf:
                if t not in elim and sum(1 for o in conf if o != t and wl[o][0] > SEASON_GAMES - wl[t][1]) >= 10:
                    elim[t] = day
        for r in g.itertuples():
            for t in (r.home, r.away):
                w, l = wl[t]
                info[(r.key, t)] = dict(win_share=w / (w + l) if w + l else 0.5,
                                        out_days=(date.fromisoformat(day) - date.fromisoformat(elim[t])).days if t in elim else 0,
                                        eliminated=float(t in elim), shut=float(state.get((r.key, t)) == "SHUT DOWN"),
                                        safe=float(state.get((r.key, t)) == "SAFE"))
        for r in g.itertuples():
            w, l = (r.home, r.away) if r.margin > 0 else (r.away, r.home)
            wl[w][0] += 1
            wl[l][1] += 1
    for r in d.itertuples():
        sides = []
        for t in (r.home, r.away):
            who = m["who"].get((r.key, t, 60))
            sides.append({**side(who, hist[(r.key, t)]), **info[(r.key, t)]} if who and (r.key, t) in hist else None)
        if None in sides:
            continue
        rows.append(dict(key=r.key, date=r.date, gap=r.gap, margin=r.margin, ours=r.ours, kalshi=r.kalshi_margin,
                         **{k: sides[0][k] - sides[1][k] for k in sides[0]},
                         any_out=sides[0]["eliminated"] + sides[1]["eliminated"]))
    x = pd.DataFrame(rows)
    top = x.reindex(x.gap.abs().sort_values(ascending=False).index).head(TOP)
    causes = {"listed out (minutes, season average)": ["sat_listed"], "came back after missing the last game": ["back"],
              "starters' last five under their season": ["starters_down"], "eliminated, days since": ["eliminated", "out_days"],
              "shut it down / locked in": ["shut", "safe"], "team record": ["win_share"], "newly traded players": ["new_player"],
              "sat without being listed (after)": ["sat_unlisted"], "starters played short tonight (after)": ["after_starters_short"]}
    known = [c for k, cols in causes.items() if "(after)" not in k for c in cols]

    def explained(f, cols):
        a = f[cols].to_numpy(float)
        y = f.gap.to_numpy(float)
        res = y - a @ np.linalg.lstsq(a, y, rcond=None)[0]
        return 1 - float(res @ res) / float(y @ y)

    out = dict(games=len(x), top=len(top), mean_abs_gap_top=round(float(top.gap.abs().mean()), 2),
               months={k: int(v) for k, v in top.date.str[5:7].value_counts().items()},
               all_known_together=round(explained(top, known), 3), causes=[])
    for name, cols in causes.items():
        rest = [c for c in known if c not in cols]
        out["causes"].append(dict(cause=name, alone=round(explained(top, cols), 3),
                                  unique=round(explained(top, known) - explained(top, rest), 3) if "(after)" not in name else None,
                                  weights={c: round(float(v), 3) for c, v in zip(cols, np.linalg.lstsq(top[cols].to_numpy(float), top.gap.to_numpy(float), rcond=None)[0])}))
    out["causes"].sort(key=lambda r: -r["alone"])
    for name, f in (("top", top), ("all", x)):
        e_us, e_k = (f.ours - f.margin) ** 2, (f.kalshi - f.margin) ** 2
        out[f"rmse_{name}"] = dict(ours=round(float(np.sqrt(e_us.mean())), 2), kalshi=round(float(np.sqrt(e_k.mean())), 2))
    T.safe_out(HERE / "CAUSES.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
