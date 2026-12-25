"""W178.2: what a team is playing for. SPEC: ``12_EXPLORATORY/nba_season_stakes/SPEC.md``. Ships OFF: only ``season_shifts`` calls it, behind PM_NBA_SEASON_SHIFTS. No pandas.

Four states, each computable the morning of the game from results and box rows dated BEFORE it:

  SHUT DOWN   past the trade deadline, out of it, and the best five's share of floor time over the last ten games is 75% or less of what it
              was before the deadline. A bad team that still plays its five is PLAYING.
  SAFE        ten or fewer games left, a top-six seed that cannot slip out and cannot realistically move.
  DESPERATE   25 or fewer games left, within two games of the 6th/7th or 10th/11th line.
  PLAYING     everything else, and every team before its 50th game.

Unknown is not zero stakes: when an input is missing the shift is 0 and ``why`` says so.
"""
from __future__ import annotations

from datetime import date
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name

VERSION = "season_stakes-1"
PLAYING, SHUT, SAFE, DESPERATE = "PLAYING", "SHUT DOWN", "SAFE", "DESPERATE"

SEASON_GAMES = 82
JUDGE_AFTER = 50          # games played before a team can be anything but PLAYING
SHUT_RATIO = 0.75
SHUT_BACK_MIN, SHUT_BACK_SHARE = 4.0, 0.2
SAFE_LEFT, SAFE_SEED, SAFE_REACH = 10, 6, 0.5
DESP_LEFT, DESP_WITHIN = 25, 2.0
LAST_N = 10
FIVE_MIN_GAMES = 15
STALE_DAYS = 14

# season (named by the year it ends) -> (opening night, trade deadline), ET
CALENDAR = {
    2023: ("2022-10-18", "2023-02-09"), 2024: ("2023-10-24", "2024-02-08"), 2025: ("2024-10-22", "2025-02-06"),
    2026: ("2025-10-21", "2026-02-05"), 2027: ("2026-10-20", "2027-02-11"),
}
EAST = frozenset("ATL BKN BOS CHA CHI CLE DET IND MIA MIL NYK ORL PHI TOR WAS".split())
WEST = frozenset("DAL DEN GSW HOU LAC LAL MEM MIN NOP OKC PHX POR SAC SAS UTA".split())
TEAMS = EAST | WEST
NICK = dict(ATL="Atlanta", BKN="Brooklyn", BOS="Boston", CHA="Charlotte", CHI="Chicago", CLE="Cleveland", DAL="Dallas", DEN="Denver",
            DET="Detroit", GSW="Golden State", HOU="Houston", IND="Indiana", LAC="the Clippers", LAL="the Lakers", MEM="Memphis",
            MIA="Miami", MIL="Milwaukee", MIN="Minnesota", NOP="New Orleans", NYK="New York", OKC="Oklahoma City", ORL="Orlando",
            PHI="Philadelphia", PHX="Phoenix", POR="Portland", SAC="Sacramento", SAS="San Antonio", TOR="Toronto", UTA="Utah",
            WAS="Washington")

# Points added to the home margin (home-minus-away indicators) and to the total (home-plus-away), ridge k=42, fitted on
# seasons 2022-23..2024-25 (``12_EXPLORATORY/nba_season_stakes/fit.py``; a test holds these equal to ``weights.json``).
W_MARGIN: Dict[str, float] = {SHUT: -2.8771, SAFE: -4.0933, DESPERATE: 1.1458}
W_TOTAL: Dict[str, float] = {SHUT: -3.494, SAFE: -0.2118, DESPERATE: -2.2128}
# Alone the margin shift failed W178's rule; fitted jointly with form it holds (W179.1, weight .851, interval [.578, 1.162]). The total
# shift made totals worse and keeps weight 0 in ``season_shift_weights.json``. Behind PM_NBA_SEASON_SHIFTS, which is off.
APPLY = True


def season_of(day: str) -> int:
    y, m = int(day[:4]), int(day[5:7])
    return y + 1 if m >= 8 else y


def _days(a: str, b: str) -> int:
    return (date.fromisoformat(b[:10]) - date.fromisoformat(a[:10])).days


class Season:
    """One season's results and floor time. ``results``: (date, home, away, home_pts, away_pts). ``floor``: {team: [(date, {name:
    minutes})]}. ``prev``: {name: (total_minutes, games)} from the season before. Every question takes the game's date and reads only
    rows dated strictly before it."""

    def __init__(self, season: int, results: Sequence[Tuple[str, str, str, float, float]],
                 floor: Mapping[str, Sequence[Tuple[str, Mapping[str, float]]]],
                 prev: Mapping[str, Tuple[float, float]]) -> None:
        self.season = season
        self.opening, self.deadline = CALENDAR[season]
        self.results = sorted(r for r in results if r[0] >= self.opening and r[1] in TEAMS and r[2] in TEAMS)
        self.floor = {t: sorted((g for g in v if g[0] >= self.opening), key=lambda g: g[0]) for t, v in floor.items()}
        self.prev = prev

    def record(self, day: str) -> Dict[str, List[int]]:
        rec = {t: [0, 0] for t in TEAMS}
        for d, h, a, hp, ap in self.results:
            if d >= day:
                break
            w, l = (h, a) if hp > ap else (a, h)
            rec[w][0] += 1
            rec[l][1] += 1
        return rec

    def five(self, team: str, day: str) -> List[str]:
        """Top five by minutes per game (last season plus this one before the deadline, at least 15 games) among players whose latest
        game before min(deadline, day) was for ``team``."""
        cut = min(self.deadline, day)
        latest: Dict[str, Tuple[str, str]] = {}
        mins: Dict[str, List[float]] = {}
        for t, games in self.floor.items():
            for d, g in games:
                if d >= cut:
                    break
                for n, m in g.items():
                    if n not in latest or d >= latest[n][0]:
                        latest[n] = (d, t)
                    tot = mins.setdefault(n, [0.0, 0.0])
                    tot[0] += m
                    tot[1] += 1
        per = []
        for n, (_, t) in latest.items():
            if t != team:
                continue
            pm, pg = self.prev.get(n, (0.0, 0.0))
            m, g = mins[n][0] + pm, mins[n][1] + pg
            if g >= FIVE_MIN_GAMES:
                per.append((-m / g, n))
        return [n for _, n in sorted(per)[:5]]

    def shares(self, team: str, day: str) -> Optional[Tuple[float, float, List[str]]]:
        """(best-five share over the last ten games, the same five's share before the deadline, the five); None when unknowable."""
        five = self.five(team, day)
        games = [(d, g) for d, g in self.floor.get(team, ()) if d < day]
        base = [g for d, g in games if d < self.deadline]
        last = [g for _, g in games[-LAST_N:]]
        if len(five) < 5 or len(base) < LAST_N or len(last) < LAST_N:
            return None

        def share(gs):
            total = sum(sum(g.values()) for g in gs)
            return sum(g.get(n, 0.0) for g in gs for n in five) / total if total > 0 else 0.0

        b = share(base)
        return (share(last), b, five) if b > 0 else None

    def state(self, team: str, day: str) -> dict:
        rec = self.record(day)
        w, l = rec[team]
        played, left = w + l, max(SEASON_GAMES - w - l, 0)
        out = {"team": team, "state": PLAYING, "w": w, "l": l, "left": left, "back": None, "seed": None, "share": None, "base": None}
        if played < JUDGE_AFTER:
            return out
        conf = EAST if team in EAST else WEST
        order = sorted(conf, key=lambda t: (-(rec[t][0] - rec[t][1]), -rec[t][0], t))
        seed = order.index(team) + 1

        def behind(a: str, b: str) -> float:      # games a trails b (negative when ahead)
            return ((rec[b][0] - rec[a][0]) + (rec[a][1] - rec[b][1])) / 2.0

        def max_wins(t: str) -> int:
            return SEASON_GAMES - rec[t][1]

        back = behind(team, order[9])
        out.update(seed=seed, back=back)
        eliminated = sum(1 for t in conf if t != team and rec[t][0] > max_wins(team)) >= 10
        if day > self.deadline:
            sh = self.shares(team, day)
            if sh is not None:
                out.update(share=sh[0], base=sh[1], five=sh[2])
            out_of_it = eliminated or back >= max(SHUT_BACK_MIN, SHUT_BACK_SHARE * left)
            if out_of_it and sh is not None and sh[0] / sh[1] <= SHUT_RATIO:
                out["state"] = SHUT
                return out
        if left <= SAFE_LEFT and seed <= SAFE_SEED:
            can_pass = sum(1 for t in conf if t != team and max_wins(t) >= w)
            reach = SAFE_REACH * left
            above = seed == 1 or behind(team, order[seed - 2]) >= reach
            below = behind(order[seed], team) >= reach
            if can_pass < SAFE_SEED and above and below:
                out["state"] = SAFE
                return out
        if left <= DESP_LEFT and not eliminated:
            six = behind(team, order[5 if seed > 6 else 6])
            ten = behind(team, order[9 if seed > 10 else 10])
            if abs(six) <= DESP_WITHIN or abs(ten) <= DESP_WITHIN:
                out["state"] = DESPERATE
        return out


def sentence(s: Mapping[str, object]) -> Optional[str]:
    """One plain clause for a team that is not PLAYING; None otherwise."""
    name, state = NICK[s["team"]], s["state"]
    if state == SHUT:
        return (f"{name} have shut down: best five down to {100 * s['share']:.0f}% of the minutes from {100 * s['base']:.0f}%, "
                f"{s['back']:g} games back of tenth with {s['left']} left")
    if state == SAFE:
        return f"{name} are safe in seed {s['seed']} with {s['left']} games left"
    if state == DESPERATE:
        return f"{name} are desperate: seed {s['seed']}, on a play-in line with {s['left']} games left"
    return None


def shift_from_states(home_state: str, away_state: str, w_margin: Mapping[str, float] = None,
                      w_total: Mapping[str, float] = None) -> Tuple[float, float]:
    wm = W_MARGIN if w_margin is None else w_margin
    wt = W_TOTAL if w_total is None else w_total
    return (wm.get(home_state, 0.0) - wm.get(away_state, 0.0), wt.get(home_state, 0.0) + wt.get(away_state, 0.0))


def from_inputs(inputs: Mapping[str, object], game_date: str) -> Season:
    """The ``Season`` behind the live call: ``games`` and ``player_rows`` from ``parse_box``, ``residuals`` (this season's scores),
    ``prev_season`` (the frozen last-season table)."""
    season = season_of(game_date)
    seen: Dict[Tuple[str, str, str], Tuple[float, float]] = {}
    for r in inputs.get("residuals") or ():
        margin, total = float(r["margin"]), float(r["total"])
        seen[(str(r["date"])[:10], r["home"], r["away"])] = ((total + margin) / 2.0, (total - margin) / 2.0)
    for g in (inputs.get("games") or {}).values():
        seen[(str(g["date"])[:10], g["home"], g["away"])] = (g["pts"][g["home"]], g["pts"][g["away"]])
    floor: Dict[str, Dict[str, Dict[str, float]]] = {}
    for (team, name), rows in (inputs.get("player_rows") or {}).items():
        n = norm_name(name)
        for d, row in rows:
            floor.setdefault(team, {}).setdefault(str(d)[:10], {})[n] = float(row["min"])
    prev_raw = inputs.get("prev_season") or {}
    prev_raw = prev_raw.get("players", prev_raw)
    prev = {norm_name(n): (float(v["min"]), float(v["games"])) for n, v in prev_raw.items()}
    return Season(season, [(k[0], k[1], k[2], v[0], v[1]) for k, v in seen.items()],
                  {t: list(v.items()) for t, v in floor.items()}, prev)


def shift(home: str, away: str, game_date: str, as_of: object, inputs: Mapping[str, object]) -> dict:
    """{"margin": points to add to the home margin, "total": points to add to the total, "why": one plain sentence}. Never raises.
    ``as_of`` is not read: only rows dated before ``game_date`` are used, which is earlier than any same-day ``as_of``."""
    def zero(why: str) -> dict:
        return {"margin": 0.0, "total": 0.0, "why": why}

    try:
        day = str(game_date)[:10]
        if home not in TEAMS or away not in TEAMS:
            return zero(f"no season stakes: unknown team code {home!r} or {away!r}")
        if season_of(day) not in CALENDAR:
            return zero(f"no season stakes: no calendar for the season of {day}")
        for key in ("games", "player_rows", "prev_season"):
            if not inputs.get(key):
                return zero(f"no season stakes: input {key} is missing")
        s = from_inputs(inputs, day)
        hs, as_ = s.state(home, day), s.state(away, day)
        for t in (hs, as_):
            played = t["w"] + t["l"]
            if played < JUDGE_AFTER:
                continue
            boxed = [d for d, _ in s.floor.get(t["team"], ()) if d < day]
            if not boxed or _days(boxed[-1], day) > STALE_DAYS:
                return zero(f"no season stakes: {NICK[t['team']]} has no box score in the last {STALE_DAYS} days")
            if day > s.deadline and t["share"] is None:
                return zero(f"no season stakes: not enough box rows to read {NICK[t['team']]}'s best five")
        margin, total = shift_from_states(hs["state"], as_["state"])
        notes = [x for x in (sentence(hs), sentence(as_)) if x]
        why = "; ".join(notes) if notes else "both teams are playing it out as usual"
        if notes and not APPLY:
            why += "; no points added, this shift has not passed its test"
            margin, total = 0.0, 0.0
        return {"margin": round(margin, 3), "total": round(total, 3), "why": why + "."}
    except Exception as exc:  # the contract: a broken input is a zero with a reason, never a dead pricing pass
        return zero(f"no season stakes: {type(exc).__name__}: {exc}")
