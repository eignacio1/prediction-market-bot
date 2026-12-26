"""Muse's big job (12-25): every NFL start by a different quarterback than the team's last game, 2016 to 2026, plus a few rows that are false.

Input: nflverse games.csv (public). Output: MUSE_QB_ROWS.csv, the list Earl attaches. The answer is never in the list: grade.py works it out from games.csv.
The public list names the wrong starter in about 60 games (GG-2191), so every start is checked on play-by-play first: the man who took the first
dropback and most of them. Games where that is unclear are left out, and so is the game after them.
Usage: python build_rows.py games.csv true_starters.csv"""
import random
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

HERE = Path(__file__).resolve().parent
LAST_DAY = "2026-12-21"


ALIAS = {"Mitch Trubisky": "Mitchell Trubisky", "Phillip Walker": "P. J. Walker", "Gardner Minshew II": "Gardner Minshew", "Robert Griffin": "Robert Griffin III",
         "Taysom Kyler Murray": "Kyler Murray", "Justin Herbery": "Justin Herbert"}


def starts(path, true) -> pd.DataFrame:
    g = pd.read_csv(path, low_memory=False)
    g = g[g.season.between(2016, 2026) & (g.game_type == "REG") & (g.gameday <= LAST_DAY)]
    a = pd.concat([g.assign(team=g[s + "_team"], opponent=g[o + "_team"], qb=g[s + "_qb_name"], qid=g[s + "_qb_id"], coach=g[s + "_coach"])
                   for s, o in (("home", "away"), ("away", "home"))]).dropna(subset=["qid"])
    t = pd.read_csv(true)[["game_id", "team", "id_true", "name_true"]]
    a = a.merge(t, on=["game_id", "team"], how="left").sort_values(["season", "team", "week"])
    a["qid"], a["qb"] = a.id_true, a.name_true.map(lambda x: ALIAS.get(x, x))
    k = a.groupby(["season", "team"])
    return a.assign(before=k.qb.shift(), before_id=k.qid.shift(), last_day=k.gameday.shift(), coach_before=k.coach.shift()).reset_index(drop=True)


def main(path, true):
    a = starts(path, true)
    a = a[a.season.notna()]
    real = a[a.before_id.notna() & a.qid.notna() & (a.qid != a.before_id) & (a.qb != a.before)].copy()
    real["claimed"] = real.qb
    rng, false = random.Random(182), []
    for s, x in a[a.before_id.notna() & (a.qid == a.before_id)].groupby("season"):
        cand = []
        for i, r in x.iterrows():                                   # the claimed man really did start for that team in another week
            others = sorted(set(a[(a.season == s) & (a.team == r.team)].qb.dropna()) - {r.qb})
            if others:
                cand.append((i, others))
        for i, others in rng.sample(cand, max(4, round(.1 * (real.season == s).sum()))):
            false.append({**a.loc[i].to_dict(), "claimed": rng.choice(others)})
    d = pd.concat([real, pd.DataFrame(false)]).sort_values(["season", "team", "week"], ascending=[False, True, True])
    d["id"] = [f"Q{n:03d}" for n in range(1, len(d) + 1)]
    out = d[["id", "season", "week", "gameday", "gametime", "team", "opponent", "last_day", "before", "claimed"]]
    out.columns = ["id", "season", "week", "game_date", "kickoff_et", "team", "opponent", "team_last_game_date", "qb_before", "qb_claimed"]
    proof = pd.concat([out[out.season == s].sample(5, random_state=5) for s in (2025, 2022, 2019, 2016)])
    out.insert(1, "part", ["A" if i in set(proof.id) else "B" if s >= 2022 else "C" for i, s in zip(out.id, out.season)])
    out.to_csv(safe_out(HERE / "MUSE_QB_ROWS.csv"), index=False)
    print(len(real), "real,", len(false), "false;", out.groupby("part").size().to_dict(), "players", len(set(out.qb_before) | set(out.qb_claimed)))
    print("by season", out.groupby("season").size().to_dict(), "players in B", len(set(out[out.part != "C"].qb_claimed) | set(out[out.part != "C"].qb_before)))
    f = {(x["season"], x["team"], x["week"]) for x in false}
    print("false rows in the proof:", sum((r.season, r.team, r.week) in f for r in out[out.part == "A"].itertuples()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
