"""Tonight's expected minutes, per team-game, from the repo's one minutes function (``player_credit.tonight_minutes``).

Fitting seasons have no injury report, so a rotation player who did not play is marked Out (an oracle, stated in the SPEC).
Judged seasons use the report four hours before the tip, from the W181.1 cache (read only)."""
import numpy as np

from data import mins, rd
from prediction_market_bot.nba_engine.player_credit import tonight_minutes

N_ROT = 10


def players(root):
    """{(game_id, team tricode): {person_id: minutes}} of who played."""
    pb = rd(root, "player_box", ["game_id", "team_tricode", "person_id", "minutes"])
    pb["game_id"] = pb.game_id.astype(str).str.zfill(10)
    pb["m"] = pb.minutes.fillna("0").map(lambda v: mins(v) if str(v) not in ("", "nan", "None") else 0.0)
    pb = pb[pb.m > 0]
    out = {}
    for gid, team, pid, m in zip(pb.game_id, pb.team_tricode, pb.person_id, pb.m):
        out.setdefault((gid, team), {})[str(pid)] = float(m)
    return out


def oracle(g, played):
    """{(game_id, tricode): {person_id: expected share of floor time}} and the rotation minutes marked out."""
    share, gone = {}, {}
    for (season, team), rows in g.groupby(["season", "team_tricode"], sort=False):
        games, last = [], {}
        for r in rows.itertuples():
            tonight = played.get((r.game_id, team))
            if tonight is None:
                continue
            if games:
                recent = games[-N_ROT:]
                rot = {p for gm in recent for p in gm}
                official = {p: "Out" for p in rot if p not in tonight}
                t = tonight_minutes(games, last, official, None, {"Unreported": .9})
                s = sum(v["exp_min"] for v in t.values())
                if s > 0:
                    share[(r.game_id, team)] = {p: v["exp_min"] / s for p, v in t.items() if v["exp_min"] > 0}
                    gone[(r.game_id, team)] = sum(v["season"] for p, v in t.items() if p in official)
            games.append(tonight)
    return share, gone
