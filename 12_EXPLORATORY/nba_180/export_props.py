"""W180.1 step 7: write what the live v2 prop price reads from 2025-26 and from the fits (PROPS.json, 179.2 FIT.json).
Previous-season player totals and each team's defence counters (score.build's, over 2025-26), so live needs only box.json.
Run from the repo root after props.py: export_props.py <NBA_EVENTS>. Writes to cache/; copy to data/reference/."""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE))
import props as PR  # noqa: E402  (puts src, 179.2 and 176.4 on the path)
from prediction_market_bot.c1_signal_ingestion.nba_ingest import ESPN_TO_KALSHI  # noqa: E402

SC, V, R, norm_name = PR.SC, PR.V, PR.R, PR.norm_name


def main(store: Path, last: int = PR.JUDGE, path: Path = HERE / "cache" / "nba_props_v2_2025_26.json") -> None:
    shots, box, sch, _codes = R.load(store)
    home, away = dict(zip(sch.game_id, sch.home_team_id)), dict(zip(sch.game_id, sch.away_team_id))
    cur = PR.read_box(store)
    cur = cur[cur.season == last]
    code = {t: ESPN_TO_KALSHI.get(c, c) for t, c in zip(cur.team_id, cur.team_tricode)}
    by_game = collections.defaultdict(list)
    for r in shots[["game_id", "team_id", "zone", "make"]].itertuples(index=False):
        by_game[r.game_id].append(r)
    defence = collections.defaultdict(collections.Counter)
    for gid, g in box[box.season == last].groupby("game_id", sort=True):
        sh = by_game.get(gid, [])
        for t in (home[gid], away[gid]):
            if t not in code:
                continue
            theirs = [s for s in sh if s.team_id != t]
            three = [s for s in theirs if s.zone in ("corner3", "above_break3")]
            c = defence[code[t]]
            c["games"] += 1
            c["fga"] += len(theirs)
            c["fgm"] += int(sum(s.make for s in theirs))
            c["xpts"] += int(sum(s.make * (3 if s.zone in ("corner3", "above_break3") else 2) for s in theirs))
            c["tpa"] += len(three)
            c["miss"] += int(sum(1 - s.make for s in sh))
            c["ast"] += int(g.assists[g.team_id != t].sum())

    cur = cur.assign(n=[norm_name(f"{a} {b}") for a, b in zip(cur.first_name, cur.family_name)])
    stats = box[box.season == last]
    stats = stats.assign(n=stats.person_id.map(dict(zip(cur.person_id, cur.n))))
    prev = stats.groupby("n").agg(min=("min", "sum"), games=("game_id", "size"), points=("points", "sum"),
                                  rebounds=("rebounds_total", "sum"), assists=("assists", "sum"),
                                  threes=("three_pointers_made", "sum"))
    prev = {n: {k: round(float(v), 2) for k, v in row.items()} for n, row in prev.to_dict("index").items()}
    fams = PR.families(store)
    ids = stats.dropna(subset=["n"]).drop_duplicates("n", keep="last")
    family = {n: fams(last, pid, f"{last}-07-01") for n, pid in zip(ids.n, ids.person_id)}

    fit = json.loads((HERE / "PROPS.json").read_text())
    b = json.loads((HERE.parent / "nba_props_179" / "FIT.json").read_text())
    out = dict(version=V.VERSION, seasons_fit=list(PR.FIT), sd_coef=fit["sd_coef"],
               r={s: fit["r"][s]["v2"] for s in V.STATS}, b_b={s: b[s]["b_b"] for s in V.STATS},
               lines={s: list(SC.LINES[s]) for s in V.STATS}, shot_k=SC.SHOT_K, team_k=SC.TEAM_K,
               prev=prev, defence={t: dict(c) for t, c in defence.items()}, family=family)
    safe_out(path).write_text(json.dumps(out, sort_keys=True) + "\n")
    print("\nplayers", len(prev), "teams", len(out["defence"]), "families",
          dict(collections.Counter(family.values())), "bytes", path.stat().st_size)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
