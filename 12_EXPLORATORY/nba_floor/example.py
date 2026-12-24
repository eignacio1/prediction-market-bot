"""W176.3 worked example, the operator's question: which point guards shoot better from mid-range in the last 2 minutes
with a defensive five, against a top-5 defence that is bottom-10 on the perimeter. Descriptive (whole-season labels, the
end-of-2025-26 floor book), not point in time. Usage: example.py (writes example.json)"""
import json, pickle, sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
from floor import OFF, SEASONS, read  # noqa: E402
from prediction_market_bot.nba_engine.floor_state import load_book  # noqa: E402
from prediction_market_bot.nba_engine.situation_splits import shot_zone, widen  # noqa: E402

PAM = HERE.parents[1] / "qualitative_data/pam_pit/nba/records.jsonl"
CREATOR = {"PRF-1", "PRF-2", "PRF-3"}


def main():
    book = load_book(HERE / "data/book_2026-07-01.json.gz")
    latest = {}
    for line in open(PAM):
        r = json.loads(line)
        if str(r["player_id"]) not in latest or r["effective_from"] > latest[str(r["player_id"])]["effective_from"]:
            latest[str(r["player_id"])] = r
    creators = {p for p, r in latest.items() if max(r["archetypes"], key=lambda a: a["weight"])["id"] in CREATOR}

    shots, defs, pos = [], [], []
    for s in SEASONS:
        sch = read("schedule", s)
        sch = sch[sch.season_type.isin(["regular-season", "playoffs", "play-in", "nba-cup"])]
        sch = sch[["game_id", "game_date", "home_team_id", "away_team_id"]]
        q = read("pbp", s)
        q = q[q.is_field_goal == 1].merge(sch, on="game_id")
        q["season"] = s
        shots.append(q)
        p = read("possessions", s)
        p = p[p.count_as_possession & p.game_id.isin(sch.game_id)]
        defs.append(p.assign(season=s)[["season", "defense_team_id", "points", "fg3a", "fg3m"]])
        b = read("player_box", s)
        pos.append(b[b.position.fillna("").str.strip() != ""][["person_id", "position"]])
    q = pd.concat(shots, ignore_index=True)
    q = q[q.shot_value.isin([2, 3])].dropna(subset=OFF + ["person_id"]).copy()
    q["zone"] = [shot_zone(a, int(v), x) for a, v, x in zip(q.shot_distance, q.shot_value, q.x_legacy)]
    q["make"] = (q.shot_result == "Made").astype(float)
    q["date"] = q.game_date.astype(str).str[:10]
    q["dfn"] = np.where(q.team_id == q.home_team_id, q.away_team_id, q.home_team_id)

    d = pd.concat(defs).groupby(["season", "defense_team_id"]).sum()
    n = pd.concat(defs).groupby(["season", "defense_team_id"]).size()
    d["rtg"] = d.points / n
    d["p3"] = d.fg3m / d.fg3a
    d["def_rank"] = d.groupby(level=0).rtg.rank()          # 1 = fewest points allowed
    d["p3_rank"] = d.groupby(level=0).p3.rank()            # 1 = lowest three percentage allowed
    profile = d[(d.def_rank <= 5) & (d.p3_rank >= 21)]
    prof = set(profile.index)

    mode = pd.concat(pos).groupby("person_id").position.agg(lambda x: x.mode().iloc[0])
    guards = {int(p) for p in creators if mode.get(int(p)) == "G"}
    dv = np.array([p["def"] for p in book["players"].values() if p["poss"] >= 600])
    good = {int(i) for i, p in book["players"].items() if p["poss"] >= 600 and p["def"] <= np.quantile(dv, 1 / 3)}
    others = q[OFF].to_numpy()
    defensive = (np.isin(others, list(good)) & (others != q.person_id.to_numpy()[:, None])).sum(axis=1) >= 2

    mid = q.person_id.isin(guards) & (q.zone == "midrange")
    opp = pd.Series(list(zip(q.season, q.dfn))).isin(prof).to_numpy()
    now, late = q.season == 2026, (q.period >= 4) & (q.seconds_remaining <= 120)
    close = (pd.to_numeric(q.score_home, errors="coerce").ffill() - pd.to_numeric(q.score_away, errors="coerce").ffill()).abs() <= 5
    l5 = (q.period >= 4) & (q.seconds_remaining <= 300) & close
    q4 = q.period >= 4
    base = mid & defensive & opp
    levels = [("asked: 2025-26, last 2 minutes, defensive five, that opponent", base & now & late),
              ("2025-26, last 5 minutes within 5", base & now & l5),
              ("2025-26, fourth quarter and later", base & now & q4),
              ("2025-26, whole game", base & now),
              ("four seasons, whole game", base),
              ("four seasons, defensive five, any opponent", mid & defensive),
              ("four seasons, any five, any opponent", mid),
              ("four seasons, any five, last 2 minutes", mid & late),
              ("four seasons, any zone, any five, any opponent", q.person_id.isin(guards))]
    rows = widen(q, levels)
    names = {int(i): n for n, ids in book["names"].items() for i in ids}
    asked = q[base & now & late]
    leaders = [dict(player=names.get(int(p), str(p)), made=int(g.make.sum()), attempts=int(len(g)))
               for p, g in asked.groupby("person_id")]
    out = dict(guards=len(guards), defensive_players=len(good),
               opponents={str(s): int(sum(1 for k in prof if k[0] == s)) for s in SEASONS},
               levels=rows, asked_every_guard=sorted(leaders, key=lambda x: -x["attempts"]))
    json.dump(out, open(safe_out(HERE / "example.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
