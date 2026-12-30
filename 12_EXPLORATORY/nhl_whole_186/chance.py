"""W186.2: the chance a known skater dresses, from earlier box scores only. Failed its bar (RESULT_W186_2.md), so it is kept here and no live
module reads it."""
from prediction_market_bot.nhl_engine import who_plays_nhl as W

STATES = ("played", "one", "two", "new")
RENAMED = {"ARI": "UTA"}


def season_end(teams: dict, last_team: dict) -> dict:
    """{team: {skater: recent toi}} each team still knew when its season ended (carried into the next season's first ``W.LOOKBACK`` games)."""
    return {RENAMED.get(t, t): st.known(last_team, t) for t, st in teams.items()}


def known_states(st: W.TeamState, last_team: dict, team, carry: dict = None) -> dict:
    """{skater: (state, recent toi)} from games already played: ``played`` the last one, missed ``one``, missed ``two`` or more, or ``new``
    (known from last season, not yet dressed for anyone this season). A skater who has dressed elsewhere since is not this team's."""
    g = st.games
    out = {p: ("played" if p in g[-1] else "one" if len(g) > 1 and p in g[-2] else "two", t) for p, t in st.known(last_team, team).items()}
    if len(g) < W.LOOKBACK:
        out.update({p: ("new", t) for p, t in (carry or {}).get(team, {}).items() if p not in last_team})
    return out


def men_at_risk(st: W.TeamState, last_team: dict, team, carry: dict, values: dict, cap_skater: float = None) -> list:
    """[(skater, state, offence, defence)] of the known skaters with positive value."""
    out = []
    for p, (state, toi) in known_states(st, last_team, team, carry).items():
        o, d, who = W.missing_value({p: toi}, values, cap_skater)
        if who:
            out.append((p, state, o, d))
    return out


def state_walk(games, values: dict, cap_skater: float = None, carry: dict = None):
    """``walk`` for the chance: {(game_id, team): {"men": [(skater, state, off, def, dressed)], "base": (off, def) | None}}, teams, last_team.
    The base is the decayed mean of the value that was ACTUALLY absent in the team's earlier games."""
    teams: dict = {}
    last: dict = {}
    rows = {}
    for gid, team, dressed in games:
        st = teams.setdefault(team, W.TeamState())
        men = [(p, s, o, d, p in dressed) for p, s, o, d in men_at_risk(st, last, team, carry, values, cap_skater)]
        rows[(gid, team)] = dict(men=men, base=st.base())
        st.fold(dressed, last, team, (sum(m[2] for m in men if not m[4]), sum(m[3] for m in men if not m[4])))
    return rows, teams, last
