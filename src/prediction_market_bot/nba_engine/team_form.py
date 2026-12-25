"""A team rating that moves with the season (W178.1). Shadow only: it returns points to add to the engine, it places nothing.

``shift(home, away, game_date, as_of, inputs)`` rebuilds its state from this season's games each call. Pure Python, no pandas.
The core (``Filter``) is the same code the offline study runs: 12_EXPLORATORY/nba_team_form/. Method: that folder's SPEC.md.
"""
from __future__ import annotations

from collections import defaultdict

DEADLINES = ("2023-02-09", "2024-02-08", "2025-02-06", "2026-02-05", "2027-02-11")  # NBA trade deadlines
SHRINK_ATT = 200.0     # three-point attempts of league average added to a shooter's own record
LEAGUE_PRIOR = 0.36    # league three-point rate before this season has any
LEAGUE_PRIOR_ATT = 1000.0
ROSTER_GAMES = 20      # games a departed or arrived player's minutes are averaged over
TRADE_SHARE = 0.15     # of 240 team minutes


def luck_points(games):
    """games: [(date, gid, team, player, made, attempts)] -> {(gid, team): three-point points above what those shooters usually make}.

    A shooter's rate uses this season's earlier DATES only, shrunk to the league's rate over the same dates."""
    by_date = defaultdict(list)
    for row in games:
        by_date[row[0]].append(row)
    made, att = defaultdict(float), defaultdict(float)
    lm, la = LEAGUE_PRIOR * LEAGUE_PRIOR_ATT, LEAGUE_PRIOR_ATT
    out = defaultdict(float)
    for date in sorted(by_date):
        league = lm / la
        for _, gid, team, who, m, a in by_date[date]:
            rate = (made[who] + SHRINK_ATT * league) / (att[who] + SHRINK_ATT)
            out[(gid, team)] += 3.0 * (m - a * rate)
        for _, _, _, who, m, a in by_date[date]:
            made[who] += m
            att[who] += a
            lm += m
            la += a
    return dict(out)


def trade_jumps(minutes):
    """minutes: [(date, team, player, minutes)] -> {team: [date from which a jump is known]}.

    A player has moved on the date they are first seen playing for another team; the jump is known from the next date. Departed and arrived
    minutes (each a player's average over the old team's last games) accumulate until the larger reaches the share, then reset."""
    by_date = defaultdict(list)
    for row in minutes:
        by_date[row[0]].append(row)
    last_team, hist = {}, defaultdict(list)
    out_min, in_min, jumps = defaultdict(float), defaultdict(float), defaultdict(list)
    for date in sorted(by_date):
        touched = set()
        for _, team, who, mins in by_date[date]:
            old = last_team.get(who)
            if old is not None and old != team:
                recent = hist[(old, who)][-ROSTER_GAMES:]
                mpg = sum(recent) / len(recent)
                out_min[old] += mpg
                in_min[team] += mpg
                touched.update((old, team))
            last_team[who] = team
            hist[(team, who)].append(mins)
        for team in touched:
            if max(out_min[team], in_min[team]) >= TRADE_SHARE * 240.0:
                jumps[team].append(date)
                out_min[team] = in_min[team] = 0.0
    return dict(jumps)


class Filter:
    """One season's state: team -> offence miss ``o`` and defence miss ``d`` (positive = better), with their variances."""

    def __init__(self, p0, q, mult, w, jump, obs_var, deadline, jumps=None):
        self.p0, self.q, self.mult, self.w, self.jump, self.r = p0, q, mult, w, jump, obs_var
        self.deadline, self.jumps = deadline, jumps or {}
        self.state, self.seen_jumps = {}, {}

    def _team(self, t):
        s = self.state.get(t)
        if s is None:
            s = self.state[t] = [0.0, self.p0 ** 2, 0.0, self.p0 ** 2]     # o, var o, d, var d
        return s

    def read(self, team, date):
        """(o, d) as known before ``date``'s games."""
        s = self._team(team)
        return s[0], s[2]

    def _grow(self, team, date):
        s = self._team(team)
        drift = self.q ** 2 * (self.mult if date > self.deadline else 1.0)
        known = sum(1 for d in self.jumps.get(team, ()) if d < date)
        new = known - self.seen_jumps.get(team, 0)
        if new:
            drift += new * self.jump ** 2
            self.seen_jumps[team] = known
        s[1] += drift
        s[3] += drift

    def _side(self, off, dfn, surprise):
        """One side's points: surprise = off.o - dfn.d + noise."""
        a, b = self._team(off), self._team(dfn)
        pa, pb = a[1], b[3]
        s = pa + pb + self.r
        v = surprise - (a[0] - b[2])
        a[0] += pa / s * v
        b[2] -= pb / s * v
        a[1] = pa - pa * pa / s
        b[3] = pb - pb * pb / s

    def update_date(self, date, games):
        """games: [(gid, home, away, home_residual, away_residual, home_luck, away_luck)] for one date."""
        for g in games:
            self._grow(g[1], date)
            self._grow(g[2], date)
        for _, home, away, rh, ra, lh, la in games:
            self._side(home, away, rh - (1.0 - self.w) * lh)
            self._side(away, home, ra - (1.0 - self.w) * la)

    def raw_shift(self, home, away, date):
        """(margin, total) before the training coefficients. A jump known before ``date`` changes uncertainty, not the estimate."""
        oh, dh = self.read(home, date)
        oa, da = self.read(away, date)
        return (oh + dh) - (oa + da), (oh - dh) + (oa - da)


def l25(residuals_by_team, home, away, n=25):
    """The pilot's version: each team's last n margin residuals summed over (count + n)."""
    def f(t):
        x = residuals_by_team.get(t, [])[-n:]
        return sum(x) / (len(x) + n)
    return f(home) - f(away)


def sides(eng_margin, eng_total, margin, total):
    """(home residual, away residual) in points."""
    dm, dtot = margin - eng_margin, total - eng_total
    return (dtot + dm) / 2.0, (dtot - dm) / 2.0


def deadline_for(date):
    year = int(date[:4]) + (1 if int(date[5:7]) >= 9 else 0)
    return next((d for d in DEADLINES if d.startswith(str(year))), "%d-02-08" % year)


def _zero(why):
    return {"margin": 0.0, "total": 0.0, "why": why}


def _match(residuals, player_rows, attempts):
    """Join ESPN player rows to the residual games by (team, date); both carry the US game date. -> (threes rows, minutes rows)."""
    index = {(team, str(g["date"])[:10]): g["game_id"] for g in residuals for team in (g["home"], g["away"])}
    att = {(k, str(d)[:10]): a for k, rows in (attempts or {}).items() for d, a in rows}
    threes, minutes = [], []
    for (team, name), rows in (player_rows or {}).items():
        for d, row in rows:
            day = str(d)[:10]
            gid = index.get((team, day))
            if gid is None:
                continue
            minutes.append((day, team, name, float(row["min"])))
            a = att.get(((team, name), day))
            if a is not None:
                threes.append((day, gid, team, name, float(row["threes"]), float(a)))
    return threes, minutes


# Fitted on the 2022-23, 2023-24 and 2024-25 seasons (12_EXPLORATORY/nba_team_form/run.py writes them; a test checks they match).
LIVE = {"ships": "F-all", "obs_var": 135.551, "settings": {"p0": 4.0, "q": 0.6, "mult": 4.0, "w": 0.0, "jump": 4.0},
        "beta_margin": 0.4452, "beta_total": 0.6892, "beta_l25": 0.5515}


def shift(home, away, game_date, as_of, inputs, params=None):
    """Points to add to the engine's home margin and total. Never raises; zeros with a reason when an input is missing.

    Only games dated before both ``game_date`` and ``as_of``'s date are used."""
    try:
        p = params or LIVE
        if not p:
            return _zero("team form has no fitted settings")
        day = str(game_date)[:10]
        cut = min(day, str(as_of)[:10]) if as_of else day
        residuals = [g for g in (inputs.get("residuals") or []) if str(g["date"])[:10] < cut]
        if not residuals:
            return _zero("no game this season before this date, so no team form yet")
        if p["ships"] == "l25":
            hist = defaultdict(list)
            for g in sorted(residuals, key=lambda g: (str(g["date"]), str(g["game_id"]))):
                r = float(g["margin"]) - float(g["eng_margin"])
                hist[g["home"]].append(r)
                hist[g["away"]].append(-r)
            m = p["beta_l25"] * l25(hist, home, away)
            return {"margin": m, "total": 0.0, "why": "last 25 games against the engine: %+.1f points for %s" % (m, home)}
        threes, minutes = _match(residuals, inputs.get("player_rows"), inputs.get("attempts"))
        note = ""
        if not minutes:
            note = " (no player rows: luck and trades not applied)"
        luck = luck_points(threes)
        s = p["settings"]
        f = Filter(s["p0"], s["q"], s["mult"], s["w"], s["jump"], p["obs_var"], deadline_for(day), trade_jumps(minutes))
        by_date = defaultdict(list)
        for g in residuals:
            date, gid = str(g["date"])[:10], g["game_id"]
            rh, ra = sides(float(g["eng_margin"]), float(g["eng_total"]), float(g["margin"]), float(g["total"]))
            by_date[date].append((gid, g["home"], g["away"], rh, ra, luck.get((gid, g["home"]), 0.0), luck.get((gid, g["away"]), 0.0)))
        for date in sorted(by_date):
            f.update_date(date, sorted(by_date[date], key=lambda x: str(x[0])))
        rm, rt = f.raw_shift(home, away, day)
        m, t = p["beta_margin"] * rm, p["beta_total"] * rt
        return {"margin": m, "total": t,
                "why": "recent form beyond the engine moves %s %+.1f points against %s%s" % (home, m, away, note)}
    except Exception as exc:  # the caller prices a board; a bad input must cost the shift, not the board
        return _zero("team form unavailable: %s" % type(exc).__name__)
