"""Muse jobs W and L (12-29): only LONG absences, because Wikipedia pages do not mention short ones (job N: 1 of 20, job P: 3 of 20).

W: football starters (half the snaps in their last three games) who then missed 4+ straight team games, 2021 to now, from nflverse snap counts.
L: hockey absences of 15+ team games, from the keys of jobs N, P and Q. Both carry rows that are false on purpose.
Usage: python build_rows.py <dir with snap20YY.parquet>   writes MUSE_NFL_LONG_ROWS.csv, MUSE_NHL_LONG_ROWS.csv and key.csv (never committed)."""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

s = pd.concat([pd.read_parquet(f"{sys.argv[1]}/snap{y}.parquet") for y in range(2021, 2027)])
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
f = f.sample(frac=1, random_state=185).sort_values("season", ascending=False, kind="stable").reset_index(drop=True)
f.insert(0, "id", [f"W{i + 1:04d}" for i in range(len(f))])
N = HERE.parent / "muse_nhl_184"
h = pd.concat([pd.read_csv(N / "key.csv").rename(columns={"first_missed": "game_claimed_missed"}), pd.read_csv(N / "key_api.csv")])
h = pd.concat([h[h.missed >= 15], h[h.truth == "PLAYED"].sample(12, random_state=5)])
h = h.sample(frac=1, random_state=185).sort_values("season", ascending=False, kind="stable").reset_index(drop=True)
h["id"] = [f"L{i + 1:04d}" for i in range(len(h))]
h = h["id season team player pos last_played game_claimed_missed opponent missed truth".split()]
f.drop(columns=["missed", "truth"]).to_csv(safe_out(HERE / "MUSE_NFL_LONG_ROWS.csv"), index=False)
h.drop(columns=["missed", "truth"]).to_csv(safe_out(HERE / "MUSE_NHL_LONG_ROWS.csv"), index=False)
pd.concat([f, h]).to_csv(safe_out(HERE / "key.csv"), index=False)
print(f.groupby("season").truth.value_counts().to_string(), "\n", h.truth.value_counts().to_dict(), f.player.nunique(), h.player.nunique())
