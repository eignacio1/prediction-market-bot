"""Muse job N (12-28): every time a top hockey skater missed 3+ straight team games, 2022-23 to 2025-26, plus rows that are false.

Why: RESULT_W179_3 "No past injury report exists": our missing-skater effect was fitted on who did not play, not on what was known.
Played = he is the acting player in at least one play-by-play event. Three straight games with none is an absence; one or two may be a quiet night.
Usage: PYTHONPATH=src python build_rows.py <NHL_EVENTS dir>   writes MUSE_NHL_ROWS.csv (attached by Earl) and key.csv (never shown to Muse)."""
import random
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402


def main(root):
    y = pd.read_csv(HERE.parent / "nhl_who_plays/yardstick.csv.gz")[["game_id", "season", "date", "home", "away"]]
    v = pd.read_csv(HERE.parent / "nhl_who_plays/values.csv.gz").groupby("player_id").agg(name=("name", "last"), pos=("pos", "last")).reset_index()
    rows, fake = [], []
    rng = random.Random(184)
    for s in (2025, 2024, 2023, 2022):
        e = pd.read_parquet(f"{root}/events_{s}.parquet", columns=["game_id", "type", "owner_is_home", "shooter_id", "hitter_id", "player_id", "winner_id"])
        e = e.merge(y[y.season == s], on="game_id")
        e["team"] = e.home.where(e.owner_is_home == True, e.away)  # noqa: E712
        a = pd.concat([e[["game_id", "date", "team", c]].set_axis(["game_id", "date", "team", "pid"], axis=1).dropna() for c in ("shooter_id", "hitter_id", "player_id", "winner_id")])
        a["pid"] = a.pid.astype(int)
        gl = e[e.type == "goal"].groupby("shooter_id").size()
        n = a.groupby("pid").game_id.nunique()
        m = v[v.player_id.isin(n[n >= 20].index)].copy()
        m["g"] = m.player_id.map(gl).fillna(0)
        m["ev"] = m.player_id.map(a.groupby("pid").size()) / m.player_id.map(n)
        top = pd.concat([m[m.pos != "D"].nlargest(170, "g"), m[m.pos == "D"].nlargest(55, "g")])
        games = pd.concat([y[y.season == s].assign(team=lambda d: d[h], opp=lambda d: d[o]) for h, o in (("home", "away"), ("away", "home"))]).sort_values(["date", "game_id"])
        played = a.drop_duplicates(["pid", "game_id"])
        for r in top.itertuples():
            q = played[played.pid == r.player_id].sort_values(["date", "game_id"])
            for i in range(len(q) - 1):
                x, z = q.iloc[i], q.iloc[i + 1]
                if x.team != z.team:
                    continue
                t = games[(games.team == x.team)].reset_index(drop=True)
                k0, k1 = t.index[t.game_id == x.game_id][0], t.index[t.game_id == z.game_id][0]
                if k1 - k0 - 1 >= 3:
                    f = t.iloc[k0 + 1]
                    rows.append((f"{s}-{(s + 1) % 100}", x.team, r.name, r.pos, x.date, f.date, f.opp, k1 - k0 - 1, z.date, "OUT"))
            x = q.iloc[-1]                                          # out for the rest of the regular season: no return
            t = games[games.team == x.team].reset_index(drop=True)
            k0 = t.index[t.game_id == x.game_id][0]
            if len(t) - 1 - k0 >= 3:
                f = t.iloc[k0 + 1]
                rows.append((f"{s}-{(s + 1) % 100}", x.team, r.name, r.pos, x.date, f.date, f.opp, len(t) - 1 - k0, None, "OUT"))
            if len(q) > 40 and rng.random() < .07:
                i = rng.randrange(20, len(q) - 5)
                x, z = q.iloc[i], q.iloc[i + 1]
                t = games[games.game_id == z.game_id]
                if x.team == z.team and len(t[t.team == z.team]):
                    fake.append((f"{s}-{(s + 1) % 100}", z.team, r.name, r.pos, x.date, z.date, t[t.team == z.team].iloc[0].opp, 0, z.date, "PLAYED"))
    k = pd.DataFrame(rows + fake, columns="season team player pos last_played first_missed opponent missed back truth".split())
    k = k.sample(frac=1, random_state=184).sort_values(["season", "player"], ascending=[False, True], kind="stable").reset_index(drop=True)
    k.insert(0, "id", [f"N{i + 1:04d}" for i in range(len(k))])
    a = k[(k.season == "2025-26")].sample(20, random_state=1).id
    k.insert(1, "part", ["A" if i in set(a) else "B" for i in k.id])
    k.to_csv(safe_out(HERE / "key.csv"), index=False)
    k.drop(columns=["missed", "back", "truth"]).rename(columns={"first_missed": "game_claimed_missed"}).to_csv(safe_out(HERE / "MUSE_NHL_ROWS.csv"), index=False)
    print(len(k), k.groupby(["season", "truth"]).size().to_dict(), "players", k.player.nunique(), "| part A false rows", (k[k.part == "A"].truth == "PLAYED").sum())
    print(k.sort_values("missed", ascending=False).head(6).to_string())


main(sys.argv[1])
