"""Muse job H (12-29): job W's rows for older seasons, 2013 to 2020. Same rule as muse_long_185/build_rows.py (starters who missed 4+ straight team games,
plus a small set of rows that are false on purpose). W's score on its key: 570 of 928 true absences confirmed, 2 of 54 false rows confirmed, none dated.
Usage: python build_rows.py <dir with snap20YY.parquet>   writes MUSE_NFL_OLD_ROWS.csv and key.csv (never committed)."""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

s = pd.concat([pd.read_parquet(f"{sys.argv[1]}/snap{y}.parquet") for y in range(2013, 2021)])
s = s[s.game_type == "REG"].copy()
s["pct"] = s[["offense_pct", "defense_pct"]].max(axis=1)
rows = []
for (y, t), d in s.groupby(["season", "team"]):
    weeks, opp = sorted(d.week.unique()), d.drop_duplicates("week").set_index("week").opponent
    for (_, p, pos), q in d[~d.position.isin(["K", "P", "LS", "QB"])].groupby(["pfr_player_id", "player", "position"]):
        q = q[q.pct > 0].sort_values("week")
        if (q.pct >= .6).sum() < 3:
            continue
        w = q.week.tolist()
        for i, x in enumerate(w):
            miss = [z for z in weeks if x < z < (w[i + 1] if i + 1 < len(w) else 99)]
            if len(miss) >= 4 and q.pct.iloc[max(0, i - 2):i + 1].mean() >= .5:
                rows.append((y, t, p, pos, x, miss[0], opp[miss[0]], len(miss), "OUT"))
        if len(w) >= 12 and w[8] == w[7] + 1 and sum(map(ord, p)) % 97 == y % 97:          # a fixed, small set of false rows
            rows.append((y, t, p, pos, w[7], w[8], opp[w[8]], 0, "PLAYED"))
f = pd.DataFrame(rows, columns="season team player pos last_week_played week_claimed_missed opponent missed truth".split())
f = f.sample(frac=1, random_state=186).sort_values("season", ascending=False, kind="stable").reset_index(drop=True)
f.insert(0, "id", [f"H{i + 1:04d}" for i in range(len(f))])
f.drop(columns=["missed", "truth"]).to_csv(safe_out(HERE / "MUSE_NFL_OLD_ROWS.csv"), index=False)
f.to_csv(safe_out(HERE / "key.csv"), index=False)
print(len(f), f.player.nunique(), f.groupby("season").truth.value_counts().unstack().to_string())
