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


def letters(pid):
    """A person id as a word ``norm_name`` leaves alone (it strips digits, so a bare id matches no status)."""
    return "p" + "".join("abcdefghij"[int(c)] for c in pid)


def oracle(g, played, marks=True):
    """{(game_id, tricode): {person_id: expected share of floor time}} and the rotation minutes marked out.

    ``marks=False`` reproduces W182.7's first run: the Out marks were keyed by bare ids, which ``match`` cannot see, so the
    shares carried no injury news. It is kept only so that run can be rebuilt."""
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
                if marks:
                    back = {letters(p): p for gm in games for p in gm}
                    named = [{letters(p): m for p, m in gm.items()} for gm in games]
                    t = tonight_minutes(named, last, {letters(p): v for p, v in official.items()}, None, {"Unreported": .9, "Out": 0.})
                    t = {back[k]: v for k, v in t.items()}
                else:
                    t = tonight_minutes(games, last, official, None, {"Unreported": .9})
                s = sum(v["exp_min"] for v in t.values())
                if s > 0:
                    share[(r.game_id, team)] = {p: v["exp_min"] / s for p, v in t.items() if v["exp_min"] > 0}
                    gone[(r.game_id, team)] = sum(v["season"] for p, v in t.items() if p in official)
            games.append(tonight)
    return share, gone
