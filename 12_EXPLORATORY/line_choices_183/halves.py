"""W183.2: in how many of the 40 halves sharing beats assuming nothing and learning alone (same seed as learn.py). Reported, not the bar."""
import json

import numpy as np
import pandas as pd

import learn as L
from _fence import safe_out  # noqa: E402 - learn puts 12_EXPLORATORY on the path


def main():
    d = pd.read_csv(L.HERE / "rows.csv.gz", dtype={"game": str})
    d["sport_game"] = d.sport + ":" + d.game
    d["leaf"] = [L.leaf_of(g, lg) for g, lg in zip(d.gap, d.ladder_gap)]
    long = L.longform(d)
    games = np.array(sorted(d.sport_game.unique()))
    rng = np.random.default_rng(183)
    wins = {s: {"beats_zero": 0, "beats_alone": 0} for s in L.MARKETS}
    for _ in range(L.HALVES):
        a = set(rng.choice(games, len(games) // 2, replace=False))
        fit_long = long[long.sport_game.isin(a)]
        m = L.miss_table(L.Fit(fit_long), fit_long, long[~long.sport_game.isin(a)])
        for s in L.MARKETS:
            wins[s]["beats_zero"] += int(m[s, "sharing"] < m[s, "zero"])
            wins[s]["beats_alone"] += int(m[s, "sharing"] < m[s, "alone"])
    out = dict(halves=L.HALVES, wins=wins)
    safe_out(L.HERE / "halves.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))
    n = d[(d.market == "nhl_game_total") & d.gap.isna()]
    print(len(n), n.ticker.str.rsplit("-", n=1).str[1].value_counts().to_dict(), n.game.nunique())


if __name__ == "__main__":
    main()
