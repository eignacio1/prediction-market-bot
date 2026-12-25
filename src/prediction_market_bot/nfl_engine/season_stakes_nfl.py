"""W178.6: what an NFL team is playing for in the last weeks, and how much its starters are expected to play.

States come from results of games before the date asked about (NFL tiebreakers through strength of schedule; past that UNKNOWN).
Snap factors come from ``12_EXPLORATORY/nfl_season_stakes/snap_table.json`` (fit.py). The draws hook (``apply_weekly``) reads the
weekly file ``stakes_<season>.json`` (tables.py, rerun every Monday) and is OFF unless PM_NFL_SEASON_STAKES is set.
Nothing here touches an order, a stake or a ledger row. SPEC: 12_EXPLORATORY/nfl_season_stakes/SPEC.md.
"""
from __future__ import annotations

import copy
import itertools
import json
import os
import random
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import numpy as np

STAKES_FLAG = "PM_NFL_SEASON_STAKES"
FOLDER = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "nfl_season_stakes"
MAX_TABLE_AGE_DAYS = 8
SEED, SAMPLES, EXHAUSTIVE_UP_TO = 20261224, 4000, 12
USUAL_MIN = {"QB": 0.80, "RB": 0.45, "WR": 0.60, "TE": 0.60}
ALIASES = {"OAK": "LV", "SD": "LAC", "STL": "LA", "JAC": "JAX"}

DIVISIONS = {"AFCE": "BUF MIA NE NYJ", "AFCN": "BAL CIN CLE PIT", "AFCS": "HOU IND JAX TEN", "AFCW": "DEN KC LV LAC",
             "NFCE": "DAL NYG PHI WAS", "NFCN": "CHI DET GB MIN", "NFCS": "ATL CAR NO TB", "NFCW": "ARI LA SF SEA"}
DIV = {t: d for d, ts in DIVISIONS.items() for t in ts.split()}
CONFS = {c: [t for t in DIV if DIV[t].startswith(c)] for c in ("AFC", "NFC")}


def code(team: str) -> str:
    return ALIASES.get(team, team)


# ---------------------------------------------------------------- standings
class _Table:
    """``games`` = [(home, away, home_result)] with home_result 1, 0.5 or 0."""

    def __init__(self, games):
        self.res: dict = {t: [] for t in DIV}                 # team -> [(opponent, points)]
        for h, a, x in games:
            self.res[h].append((a, x))
            self.res[a].append((h, 1.0 - x))
        self.wp = {t: _pct([x for _, x in r]) for t, r in self.res.items()}

    def against(self, t, opps) -> float:
        return _pct([x for o, x in self.res[t] if o in opps])

    def strength(self, t, only_wins: bool) -> float:
        opps = [o for o, x in self.res[t] if x == 1.0 or not only_wins]
        total = n = 0.0
        for o in opps:
            total += sum(x for _, x in self.res[o])
            n += len(self.res[o])
        return total / n if n else 0.0


def _pct(xs) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _top(teams, key):
    vals = {t: round(key(t), 9) for t in teams}
    best = max(vals.values())
    return [t for t in teams if vals[t] == best]


def _best(tb: _Table, teams) -> list:
    """The highest-ranked team of ``teams``; more than one only when strength of schedule does not separate them."""
    tied = _top(teams, lambda t: tb.wp[t])
    if len(tied) == 1:
        return tied
    if len({DIV[t] for t in tied}) == 1:
        return _break(tb, tied, division=True)
    reps: list = []
    for d in sorted({DIV[t] for t in tied}):
        reps += _best(tb, [t for t in tied if DIV[t] == d])
    return _break(tb, reps, division=False)


def _break(tb: _Table, tied, division: bool) -> list:
    if len(tied) == 1:
        return tied
    common = set.intersection(*[{o for o, _ in tb.res[t]} for t in tied]) - set(tied)
    conf = set(CONFS[DIV[tied[0]][:3]])

    def sweep():
        for t in tied:                                        # beat every other one -> it; lost to every other one -> out
            met = {o: [x for op, x in tb.res[t] if op == o] for o in tied if o != t}
            if all(v and min(v) == 1.0 for v in met.values()):
                return [t]
        out = [t for t in tied if all((v := [x for op, x in tb.res[t] if op == o]) and max(v) == 0.0 for o in tied if o != t)]
        return [t for t in tied if t not in out] or tied

    def common_games():
        if not division and min(sum(1 for o, _ in tb.res[t] if o in common) for t in tied) < 4:
            return tied
        return _top(tied, lambda t: tb.against(t, common))

    if division:
        steps = [lambda: _top(tied, lambda t: tb.against(t, set(tied) - {t})), lambda: _top(tied, lambda t: tb.against(t, set(DIVISIONS[DIV[t]].split()))),
                 common_games, lambda: _top(tied, lambda t: tb.against(t, conf))]
    else:
        steps = [sweep, lambda: _top(tied, lambda t: tb.against(t, conf)), common_games]
    steps += [lambda: _top(tied, lambda t: tb.strength(t, True)), lambda: _top(tied, lambda t: tb.strength(t, False))]
    for step in steps:
        keep = step()
        if len(keep) < len(tied):
            return keep if len(keep) == 1 else _best(tb, keep)
    return tied


def seeds(tb: _Table, conf: str, n_seeds: int) -> tuple:
    """({team: seed, 0 = missed}, {team: set of seeds it could hold when a tie runs past strength of schedule})."""
    order, unsure = [], {}

    def take(pool, limit):
        pool = list(pool)
        while pool and len(order) < limit:
            got = _best(tb, pool)
            if len(got) > 1:
                first = len(order) + 1
                slots = {s if s <= n_seeds else 0 for s in range(first, first + len(got))}
                for t in got:
                    unsure.setdefault(t, set()).update(slots)
            order.append(got[0])
            pool.remove(got[0])

    winners = []
    for d in DIVISIONS:
        if d.startswith(conf):
            got = _best(tb, DIVISIONS[d].split())
            if len(got) > 1:
                for t in got:
                    unsure.setdefault(t, set()).update(range(0, n_seeds + 1))
            winners.append(got[0])
    take(winners, 4)
    take([t for t in CONFS[conf] if t not in winners], n_seeds)
    out = {t: 0 for t in CONFS[conf]}
    out.update({t: i + 1 for i, t in enumerate(order)})
    return out, unsure


# ---------------------------------------------------------------- states
def n_seeds(season: int) -> int:
    return 7 if season >= 2020 else 6


def bye_seeds(season: int) -> set:
    return {1} if season >= 2020 else {1, 2}


def state_from_seeds(got: set, season: int) -> str:
    bye = bye_seeds(season)
    if got == {0}:
        return "OUT"
    if len(got) == 1:
        return "LOCKED_BYE" if got <= bye else "LOCKED"
    return "BYE" if got & bye else "ALIVE"


def states(played, open_games, season: int, samples: int = SAMPLES, seed: int = SEED, clinched: set | None = None) -> dict:
    """{team: state}. ``played`` = [(home, away, home_result)], ``open_games`` = [(home, away)]."""
    if len(open_games) <= EXHAUSTIVE_UP_TO:
        outcomes = itertools.product((0.0, 1.0), repeat=len(open_games))
    else:
        rng = random.Random(seed)
        outcomes = ([float(rng.getrandbits(1)) for _ in open_games] for _ in range(samples))
    sure: dict = {t: set() for t in DIV}
    wide: dict = {t: set() for t in DIV}
    for res in outcomes:
        tb = _Table(list(played) + [(h, a, x) for (h, a), x in zip(open_games, res)])
        for conf in CONFS:
            got, unsure = seeds(tb, conf, n_seeds(season))
            for t, s in got.items():
                if t in unsure:
                    wide[t] |= unsure[t]
                else:
                    sure[t].add(s)
                    wide[t].add(s)
    if clinched is not None:
        clinched.update(t for t in DIV if 0 not in wide[t])          # in the playoffs in every outcome looked at
    return {t: state_from_seeds(wide[t], season) if sure[t] and state_from_seeds(sure[t], season) == state_from_seeds(wide[t], season) else "UNKNOWN"
            for t in DIV}


def split_games(games, before_date: str, week: int) -> tuple:
    """(played, open) for one season's regular-season rows. A result counts only if the game's ``gameday`` is before ``before_date``
    AND it belongs to a week before ``week``; every other game is open."""
    played, open_games = [], []
    for g in games:
        h, a = code(g["home_team"]), code(g["away_team"])
        hs, aws = g.get("home_score"), g.get("away_score")
        known = hs is not None and aws is not None and hs == hs and aws == aws and str(g["gameday"]) < before_date and int(g["week"]) < week
        if known:
            played.append((h, a, 1.0 if hs > aws else 0.0 if hs < aws else 0.5))
        else:
            open_games.append((h, a))
    return played, open_games


# ---------------------------------------------------------------- starters and snaps
def starters(team_rows, cutoff_week: int) -> list:
    """``team_rows`` = one team's regular-season snap rows (dicts: week, player, pfr_player_id, position, offense_pct, offense_snaps).
    Only weeks before ``cutoff_week`` are read. One QB (most snaps)."""
    rows = [r for r in team_rows if int(r["week"]) < cutoff_week]
    recent = sorted({int(r["week"]) for r in rows})[-4:]
    by_player: dict = {}
    for r in rows:
        if r["position"] in USUAL_MIN and float(r["offense_pct"]) > 0:
            by_player.setdefault(r["pfr_player_id"], []).append(r)
    out, qbs = [], []
    for pid, rs in by_player.items():
        rs.sort(key=lambda r: int(r["week"]))
        pos, usual = rs[-1]["position"], sum(float(r["offense_pct"]) for r in rs) / len(rs)
        if usual < USUAL_MIN[pos] or sum(1 for r in rs if int(r["week"]) in recent) < 2:
            continue
        rec = {"pid": pid, "name": rs[-1]["player"], "pos": pos, "usual": usual}
        if pos == "QB":
            qbs.append((sum(float(r["offense_snaps"]) for r in rs), rec))
        else:
            out.append(rec)
    if qbs:
        out.append(max(qbs, key=lambda x: x[0])[1])
    return out


def load_snap_table(path: Path = FOLDER / "snap_table.json") -> dict:
    return json.loads(path.read_text())  # ledger-read-ok: small table committed to git, changes only through a PR


def snap_factor(table: dict, slot: str, state: str, pos: str) -> tuple:
    """(chance the starter sits, share when he plays / usual share). ``slot`` = 'last' or 'penultimate'. UNKNOWN = the all-state rate."""
    cell = table["cells"][slot].get(state) or table["cells"][slot]["ALL"]
    c = cell[pos]
    return c["p_sit"], c["ratio"]


def mix_factors(table: dict, slot: str, state_probs: dict, pos: str) -> tuple:
    """(expected share / usual, share / usual given he plays) over a distribution of states."""
    plays = expected = 0.0
    for state, p in state_probs.items():
        sit, ratio = snap_factor(table, slot, state, pos)
        plays += p * (1.0 - sit)
        expected += p * (1.0 - sit) * ratio
    return expected, (expected / plays if plays else 0.0)


WORDS = {"LOCKED_BYE": "has the bye locked up", "LOCKED": "has its playoff seed locked", "BYE": "is playing for the bye",
         "ALIVE": "still has a playoff place or seed to play for", "OUT": "is eliminated", "UNKNOWN": "has a tiebreak this module does not resolve"}


def sentence(team: str, state_probs: dict, factors: dict) -> str:
    state, p = max(state_probs.items(), key=lambda kv: kv[1])
    lead = f"{team} {WORDS[state]}" if p > 0.999 else f"{team} most likely {WORDS[state]} ({p:.0%})"
    return f"{lead}; starting QB expected at {factors['QB'][0]:.0%} of usual snaps, RB {factors['RB'][0]:.0%}, WR {factors['WR'][0]:.0%}, TE {factors['TE'][0]:.0%}."


def stakes(team: str, date: str, games, table: dict | None = None) -> dict:
    """(team, date, results so far) -> state, starters' expected share and one sentence, for the team's next game on or after ``date``.
    ``games`` = one season's regular-season rows (season, week, gameday, home_team, away_team, home_score, away_score). Never raises."""
    try:
        table = table or load_snap_table()
        team = code(team)
        nxt = min((g for g in games if team in (code(g["home_team"]), code(g["away_team"])) and str(g["gameday"]) >= date), key=lambda g: str(g["gameday"]))
        week, last = int(nxt["week"]), max(int(g["week"]) for g in games)
        if week < last - 1:
            return {"state": None, "factors": None, "why": f"week {week}: only the last two weeks are measured"}
        state = states(*split_games(games, date, week), int(nxt["season"]))[team]
        slot = "last" if week == last else "penultimate"
        factors = {pos: mix_factors(table, slot, {state: 1.0}, pos) for pos in USUAL_MIN}
        return {"state": state, "week": week, "factors": factors, "why": sentence(team, {state: 1.0}, factors)}
    except (KeyError, ValueError, OSError) as e:
        return {"state": None, "factors": None, "why": f"not computed: {type(e).__name__}: {e}"}


# ---------------------------------------------------------------- the draws hook
def scale_roster(roster, factors: dict):
    """New roster with the listed players' per-game rates multiplied. ``factors`` = {(nflverse team, name key): factor}. A player with
    factor 1.0 or not listed is untouched; ``roster`` is not modified."""
    from prediction_market_bot.nfl_engine.player_layer import _name_key
    new = copy.copy(roster)
    new.by_key = {}
    for (team, c), recs in roster.by_key.items():
        out = []
        for r in recs:
            f = factors.get((team, _name_key(r["name"])), 1.0)
            out.append(r if f == 1.0 else dict(r, rates={k: v * f for k, v in r["rates"].items()}))
        new.by_key[(team, c)] = out
    return new


def apply_weekly(roster, as_of: datetime, home: str, away: str, folder: Path = FOLDER) -> tuple:
    """(roster, stamps) for one game: each starter's rates carry the share he takes IF HE PLAYS. A player who does not play settles at
    fair value, not zero (nfl_props_live SPEC), so the chance he sits is not put into the price. Missing or old table = unchanged,
    and the stamp says so."""
    if os.environ.get(STAKES_FLAG, "").strip().lower() not in ("1", "true", "on", "yes") or roster is None:
        return roster, {}
    from prediction_market_bot.nfl_engine.player_layer import _name_key
    try:
        season = as_of.year if as_of.month >= 3 else as_of.year - 1
        doc = json.loads((folder / f"stakes_{season}.json").read_text())  # ledger-read-ok: weekly table committed to git, under 200 kB
        day = as_of.date().isoformat()
        age = (as_of.date() - datetime.fromisoformat(doc["results_before"]).date()).days
        week = next((w for w, d in sorted(doc["weeks"].items()) if d["first_day"] <= day <= d["last_day"]), None)
        if week is None:
            return roster, {}
        if age > MAX_TABLE_AGE_DAYS:
            return roster, {"season_stakes": f"not_applied:table_{age}d_old"}
        factors, said, passers = {}, [], []
        for side, team in (("home", code(home)), ("away", code(away))):
            t = doc["weeks"][week]["teams"][team]
            said.append(f"{team}:{max(t['state_probs'], key=t['state_probs'].get)}")
            for p in t["players"]:
                key = (team, _name_key(p["name"]))
                factors[key] = p["if_plays"]
                if p["pos"] == "QB" and p["if_plays"] < 1.0:
                    passers += [f"{side}:{r['pid']}={p['if_plays']}" for (tm, _), recs in roster.by_key.items() if tm == team
                                for r in recs if _name_key(r["name"]) == key[1]]
        stamps = {"season_stakes": f"w{week};{';'.join(said)}"}
        if passers:
            stamps["season_stakes_qb"] = ";".join(passers)
        return scale_roster(roster, factors), stamps
    except (OSError, ValueError, KeyError) as e:
        return roster, {"season_stakes": f"not_applied:{type(e).__name__}"}


def scale_passing(draws):
    """The second half of the hook. The draws credit the QB with the TEAM's passing, so scaling the QB's rates leaves PASS* unchanged; here
    the QB's passing arrays are thinned to the share taken if the QB plays. Reads ``season_stakes_qb`` from ``inputs_stamp`` (written by
    ``apply_weekly``, "side:player_id=share;..."), before the board re-keys players. No stamp = ``draws`` returned as is."""
    said = str(draws.inputs_stamp.get("season_stakes_qb", ""))
    if not said:
        return draws
    players = dict(draws.players)
    rng = np.random.default_rng(SEED)
    for item in said.split(";"):
        who, share = item.rsplit("=", 1)
        side, pid = who.split(":", 1)
        f = float(share)
        if (side, pid, "PASSCOMP") not in players:
            continue
        att, cmp_ = (np.asarray(players[(side, pid, s)]) for s in ("PASSATT", "PASSCOMP"))
        kept = rng.binomial(cmp_, f)
        players[(side, pid, "PASSCOMP")] = kept.astype(cmp_.dtype)
        players[(side, pid, "PASSATT")] = (kept + rng.binomial(np.maximum(att - cmp_, 0), f)).astype(att.dtype)
        yds = np.asarray(players[(side, pid, "PASSYDS")])
        players[(side, pid, "PASSYDS")] = np.rint(yds * kept / np.maximum(cmp_, 1)).astype(yds.dtype)
        for s in ("PASSTDS", "PASSINT"):
            x = np.asarray(players[(side, pid, s)])
            players[(side, pid, s)] = rng.binomial(x, f).astype(x.dtype)
    return replace(draws, players=players)
