"""W177.1 (GG-2172): who plays tonight, as the two factor classes ``engine_v3`` already has coefficients for. SPEC:
``12_EXPLORATORY/nba_who_plays/SPEC.md``. Switch ``PM_NBA_WHO_PLAYS``, default OFF. No pandas: the late pass runs on a small box.

  missing minutes   exp_missing = sum of w * (1 - p): the share of the rotation's floor time expected to be absent.
  lineup strength   lineup_net  = sum of w * rating over the WHOLE rotation. Status does not enter it (as the live engine was fitted), so an
                    absence moves the margin by minutes only: a star and a role player with equal minutes count the same.

``w`` is the share of floor time over the team's last ``N_ROT`` completed games this season, shrunk to last season's before game ``N_ROT``.
Stale is not zero: a rotation older than ``STALE_DAYS`` or a team no report covers gives NO factors (the engine's price is unchanged) and
says why.
"""
from __future__ import annotations

import copy
import json
import os
from dataclasses import replace
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, Mapping, Optional, Sequence

from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name as _norm_name
from prediction_market_bot.nba_engine import availability as AV

SWITCH = "PM_NBA_WHO_PLAYS"
VERSION = "who_plays-1"
N_ROT = 10
TRADE_SHRINK = 0.5      # a player's last rating, on a new team (a choice, not tuned)
STALE_DAYS = 14
UNREPORTED = "Unreported"
norm_name = lru_cache(maxsize=4096)(_norm_name)   # a season's box rows repeat the same few hundred names
FACTORS = ("d_exp_missing", "s_exp_missing", "d_lineup_net", "s_lineup_net")
PRIOR_PATH = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "nba_who_plays" / "prior_2026.json"


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


def load_prior(path: Path = PRIOR_PATH) -> dict:
    """{"rotation": {team: {name: w}}, "ratings": {name: [rel_net, team]}, "rates": {status: p}, "family": {name: family}} from last
    season's event store (``build_prior.py``)."""
    return json.loads(Path(path).read_text())  # ledger-read-ok: one small versioned table in git


def shares(games: Sequence[Mapping[str, float]]) -> Dict[str, float]:
    """{name: share of the summed floor time} over ``games`` ({name: minutes or seconds}); a game missed counts as 0."""
    tot: Dict[str, float] = {}
    for g in games:
        for n, v in g.items():
            tot[n] = tot.get(n, 0.0) + float(v)
    s = sum(tot.values())
    return {n: v / s for n, v in tot.items() if v > 0} if s > 0 else {}


def rotation(this_games: Sequence[Mapping[str, float]], prior: Mapping[str, float], gone: Iterable[str] = ()) -> Dict[str, float]:
    """{name: w}, summing to 1. ``this_games``: the team's completed games this season, oldest first. ``prior``: last season's shares.
    ``gone``: players whose latest game was for another team (dropped from both parts)."""
    recent = list(this_games)[-N_ROT:]
    k = min(len(recent), N_ROT) / N_ROT
    gone = set(gone)
    old = {n: w for n, w in prior.items() if n not in gone}
    so = sum(old.values())
    old = {n: w / so for n, w in old.items()} if so > 0 else {}
    new = shares([{n: s for n, s in g.items() if n not in gone} for g in recent])
    if not new:
        return old
    if not old:
        return new
    mixed = {n: k * new.get(n, 0.0) + (1.0 - k) * old.get(n, 0.0) for n in {*new, *old}}
    return {n: w for n, w in mixed.items() if w > 0}


def _code(name: str) -> str:
    """Initial + surname of a normalised name (``j tatum``): the fallback when a feed abbreviates."""
    t = name.split()
    return f"{t[0][0]} {t[-1]}" if len(t) > 1 else name


def match(names: Iterable[str], statuses: Mapping[str, str]) -> Dict[str, str]:
    """{rotation name: status}: exact normalised name, else initial + surname when exactly one rotation player and one entry share it."""
    names = list(names)
    st = {norm_name(k): v for k, v in statuses.items()}
    out = {n: st[n] for n in names if n in st}
    left = {k: v for k, v in st.items() if k not in out}
    codes = [_code(n) for n in names]
    for n, c in zip(names, codes):
        hit = [v for k, v in left.items() if _code(k) == c]
        if n not in out and codes.count(c) == 1 and len(hit) == 1:
            out[n] = hit[0]
    return out


def probabilities(weights: Mapping[str, float], official: Optional[Mapping[str, str]], lineup: Optional[Mapping[str, str]],
                  rates: Mapping[str, float]) -> Dict[str, tuple]:
    """{name: (status, p)}. Out from either source is 0; else the lineup feed's status (``availability.RATES``); else the official
    report's label at its fitted rate; else "Unreported" at its fitted rate."""
    off = match(weights, official or {})
    lu = match(weights, lineup or {})
    out = {}
    for n in weights:
        if off.get(n) == "Out" or lu.get(n) == "out":
            out[n] = ("Out", 0.0)
        elif n in lu:
            out[n] = (lu[n], AV.play_probability(lu[n], AV.RATES))
        else:
            label = off.get(n, UNREPORTED)
            out[n] = (label, float(rates.get(label, rates.get(UNREPORTED, 1.0))))
    return out


def rating(name: str, team: str, ratings: Mapping[str, Sequence]) -> tuple:
    """(rel_net, rated?): last rating on file, halved after a change of team; 0.0 for a player with none."""
    got = ratings.get(name)
    if got is None:
        return 0.0, False
    rel, last_team = got
    return float(rel) * (1.0 if last_team == team else TRADE_SHRINK), True


def team_factors(team: str, weights: Mapping[str, float], probs: Mapping[str, tuple], ratings: Mapping[str, Sequence]) -> dict:
    """{"exp_missing", "lineup_net", "cover" (share of rotation minutes a report speaks to), "rated" (share with a rating),
    "who_out": [{name, minutes, status}] for players more likely out than not}."""
    miss = net = cover = rated = 0.0
    who = []
    for n, w in weights.items():
        status, p = probs[n]
        rel, has = rating(n, team, ratings)
        miss += w * (1.0 - p)
        net += w * rel
        cover += w * (status != UNREPORTED)
        rated += w * has
        if p < 0.5:
            who.append(dict(name=n, minutes=round(w * 240.0, 1), status=status))
    who.sort(key=lambda r: (-r["minutes"], r["name"]))
    return dict(exp_missing=miss, lineup_net=net, cover=cover, rated=rated, who_out=who)


def pair(home: Mapping, away: Mapping) -> Dict[str, float]:
    """The four factor values the engine's shifts are keyed on (home - away for the margin, home + away for the total)."""
    return {"d_exp_missing": home["exp_missing"] - away["exp_missing"], "s_exp_missing": home["exp_missing"] + away["exp_missing"],
            "d_lineup_net": home["lineup_net"] - away["lineup_net"], "s_lineup_net": home["lineup_net"] + away["lineup_net"]}


def season_games(player_rows: Mapping, team: str, before: str) -> list:
    """[(date, {name: minutes})] of the team's games dated before ``before`` (ISO), oldest first, from the props box store's
    ``player_rows`` {(team, name): [(date, row)]}."""
    games: Dict[str, Dict[str, float]] = {}
    for (tm, name), rows in player_rows.items():
        if tm != team:
            continue
        for d, r in rows:
            if d < before:
                games.setdefault(d, {})[norm_name(name)] = float(r["min"])
    return sorted(games.items())


def moved_on(player_rows: Mapping, team: str, before: str) -> set:
    """Players whose latest game this season before ``before`` was for another team."""
    last: Dict[str, tuple] = {}
    for (tm, name), rows in player_rows.items():
        for d, _r in rows:
            n = norm_name(name)
            if d < before and (n not in last or d > last[n][0]):
                last[n] = (d, tm)
    return {n for n, (_d, tm) in last.items() if tm != team}


ROSTER_SWITCH = "PM_NBA_ROSTER_MOVED"   # W178.3 (GG-2181), default OFF: the roster rule on the older props path


def off_roster(player_rows: Mapping, team: str, before: str) -> set:
    """Names a props roster should not list for ``team``: ``moved_on``, plus anyone absent from the team's last N_ROT games
    this season (only once it has played that many). A player coming back after that long is left out until he plays once."""
    games = season_games(player_rows, team, before)
    gone = moved_on(player_rows, team, before)
    if len(games) >= N_ROT:
        recent = {n for _d, g in games[-N_ROT:] for n in g}
        gone |= {n for _d, g in games for n in g if n not in recent}
    return gone


def roster_rule(forecaster):
    """Wrap ``forecaster.roster`` so the dropped names leave before the top-ROTATION cut and the next man moves up.
    Returns the same forecaster; unchanged unless the switch is on."""
    if os.environ.get(ROSTER_SWITCH, "off").lower() != "on":
        return forecaster
    plain = type(forecaster).roster

    def roster(team: str, before: str) -> list:
        gone = off_roster(forecaster.pl, team, before)
        view = copy.copy(forecaster)
        view.pl = {k: v for k, v in forecaster.pl.items() if not (k[0] == team and norm_name(k[1]) in gone)}
        return plain(view, team, before)

    forecaster.roster = roster
    return forecaster


def side_rotation(team: str, game_date: str, player_rows: Mapping, prior: Mapping, season_start: date) -> tuple:
    """((weights, last game date), "ok") from the box store alone, or (None, "stale_box" | "no_rotation")."""
    games = season_games(player_rows, team, game_date)
    through = games[-1][0] if games else None
    since = date.fromisoformat(through) if through else season_start
    if (date.fromisoformat(game_date) - since).days > STALE_DAYS:
        return None, "stale_box"
    w = rotation([g for _d, g in games], prior.get("rotation", {}).get(team, {}), moved_on(player_rows, team, game_date))
    return ((w, through), "ok") if w else (None, "no_rotation")


def from_weights(team: str, weights: Mapping[str, float], prior: Mapping, official: Optional[Mapping[str, str]],
                 lineup: Optional[Mapping[str, str]]) -> tuple:
    """(team_factors with "weights" and "probs", "ok"), or (None, "no_report") when neither feed covers the team."""
    if official is None and not lineup:
        return None, "no_report"
    probs = probabilities(weights, official, lineup, prior["rates"])
    out = team_factors(team, weights, probs, prior["ratings"])
    out.update(weights=dict(weights), probs=probs)
    return out, "ok"


def side_factors(team: str, game_date: str, player_rows: Mapping, prior: Mapping, official: Optional[Mapping[str, str]],
                 lineup: Optional[Mapping[str, str]], season_start: date) -> tuple:
    """(team_factors dict with "weights", "probs", "through", or None; reason). ``game_date`` ISO; ``lineup``: the feed's statuses for
    THIS team (``availability.statuses``), None when it has no row for the game."""
    got, why = side_rotation(team, game_date, player_rows, prior, season_start)
    if got is None:
        return None, why
    out, why = from_weights(team, got[0], prior, official, lineup)
    if out is not None:
        out["through"] = got[1]
    return out, why


def game_factors(home: str, away: str, game_date: str, player_rows: Mapping, prior: Mapping, official: Optional[Mapping[str, str]],
                 lineup: Mapping[str, Optional[Mapping[str, str]]], season_start: date) -> tuple:
    """({factor: value}, meta). ``lineup``: {"home": statuses or None, "away": ...}. No factors unless both teams have them; ``meta``
    then says which side failed and why."""
    sides, why = {}, {}
    for side, team in (("home", home), ("away", away)):
        sides[side], why[side] = side_factors(team, game_date, player_rows, prior, official, lineup.get(side), season_start)
    meta = {"version": VERSION, "reason": why}
    if sides["home"] is None or sides["away"] is None:
        return {}, meta
    meta.update({k: {s: sides[s][k] for s in sides} for k in ("who_out", "cover", "rated", "exp_missing", "through")})
    meta["probs"] = {s: sides[s]["probs"] for s in sides}
    return pair(sides["home"], sides["away"]), meta


# ---------------------------------------------------------------- one game, rebuilt from its saved inputs and tonight's news

def latest_report(snaps, tip: datetime, now: datetime) -> tuple:
    """(official {name: label}, slot time) of the newest report slot at or before ``now`` on the game's ET date, else (None, None).
    ``InjurySnapshots.snapshot`` stops 4 h before tip, which hides the late news this block is for; the study read at tip - 60 min."""
    from prediction_market_bot.c1_signal_ingestion import nba_injury_reports as IR
    d = IR.et_date(tip)
    base = IR.et_midnight_utc(d)
    cands = []
    for h, ap in IR.SLOTS:
        hh, mm = IR.slot_key(h, ap).split(":")
        t = base + timedelta(hours=int(hh), minutes=int(mm))
        if t <= min(now, tip):
            cands.append((t, h, ap))
    for t, h, ap in sorted(cands, reverse=True):
        snap = snaps._slot(d, h, ap)
        if snap is not None:
            return snap, t
    return None, None


def news(game: Mapping, snaps, now: datetime) -> dict:
    """Tonight's two feeds for one saved game, each with the time it was observed: {"official", "official_at", "lineup", "lineup_at"}."""
    tip = datetime.fromisoformat(game["tip"])
    official, official_at = latest_report(snaps, tip, now)
    lineup, lineup_at = {"home": None, "away": None}, None
    rows = AV.lineup_rows(game["date"])
    snap = AV.game_snapshot(rows, game["away"], game["home"], game["date"], now) if rows else None
    if snap is not None:
        lineup = {s: AV.statuses(snap, s, now) or None for s in ("home", "away")}
        lineup_at = datetime.fromisoformat(str(snap["snapshot_at_utc"]).replace("Z", "+00:00"))
    return {"official": official, "official_at": official_at, "lineup": lineup, "lineup_at": lineup_at}


def idle(names: Sequence[str], weights: Mapping[str, float], official: Optional[Mapping[str, str]], lineup: Optional[Mapping[str, str]]) -> set:
    """Roster names with no rotation minutes who are on neither feed tonight: long gone (traded and not yet played, shut down, waived).
    The forecaster's roster keeps them, so the player layer would hand them points."""
    named = match([norm_name(n) for n in names], {**(official or {}), **(lineup or {})})
    return {n for n in names if norm_name(n) not in weights and norm_name(n) not in named}


NO_REPORT_SWITCH = "PM_NBA_NO_REPORT_PRICE"   # W181.1, default OFF
NO_REPORT = "NO_REPORT_YET"


def without_report(tonight: Mapping) -> tuple:
    """(tonight, blind). Switch on and a side with neither an official report nor a lineup: the report is read as empty, so
    every rotation player is "Unreported" at its fitted rate and nobody is ruled out. Otherwise ``tonight`` comes back as it is."""
    on = os.environ.get(NO_REPORT_SWITCH, "").strip().lower() in ("on", "1", "true", "yes")
    if not on or tonight["official"] is not None or all(tonight["lineup"].get(s) for s in ("home", "away")):
        return tonight, False
    return {**tonight, "official": {}}, True


def compose(game: Mapping, prior: Mapping, tonight: Mapping, as_of: datetime, table: Mapping) -> tuple:
    """(GameInputs, MeansModel, meta) for one saved game under ``tonight``'s news, or (None, None, meta) when a side cannot be read.
    ``game`` is the JSON-able record the producer saves beside the draws; the morning build and the late pass both price through here,
    so a late price is the price a full rebuild would give on the same news and seed."""
    from prediction_market_bot.nba_engine import board_draws_nba as B, joint as J
    from prediction_market_bot.nba_engine.engine_v2 import V2Params
    from prediction_market_bot.nba_engine.engine_v3 import Centers
    sides, why = {}, {}
    for side in ("home", "away"):
        if game["weights"].get(side) is None:
            sides[side], why[side] = None, game["why"][side]
            continue
        sides[side], why[side] = from_weights(game[side], game["weights"][side], prior, tonight["official"], tonight["lineup"].get(side))
    meta = {"version": VERSION, "reason": why}
    if sides["home"] is None or sides["away"] is None:
        return None, None, meta
    row = {**game["row"], **pair(sides["home"], sides["away"])}
    rosters, names, who, held = {}, {}, {}, {}
    for side in ("home", "away"):
        base = game["base"][side]
        gone = ruled_out(base["players"], sides[side]["who_out"], tonight["official"], tonight["lineup"].get(side))
        gone |= idle(base["players"], game["weights"][side], tonight["official"], tonight["lineup"].get(side))
        nm, mpg, mu = apply_absences(base["players"], base["mpg"], base["mu"], gone, game["redistribute"][side], game["star"][side],
                                     prior.get("family", {}), table)
        rule = game.get("team_minutes")                # W189.4 PM_NBA_TEAM_MINUTES, late pass included
        if rule and (rule.get("blind") or tonight["official"] or tonight["lineup"].get(side)):     # tonight's list names who is out
            mpg, mu, held[side] = team_minutes(base, nm, mpg, rule)
        rosters[side] = J.JointRoster(nm, mpg, mu, 0.0)
        names[side] = nm
        who[side] = sides[side]["who_out"]
    meta.update(who_out=who, p={s: {n: v[1] for n, v in sides[s]["probs"].items()} for s in sides},
                cover={s: round(sides[s]["cover"], 3) for s in sides}, rated={s: round(sides[s]["rated"], 3) for s in sides},
                exp_missing={s: round(sides[s]["exp_missing"], 4) for s in sides})
    times = [t for t in (tonight["official_at"], tonight["lineup_at"]) if t is not None]
    report_at = max(times) if times else as_of
    stamps = {k: (v[0], datetime.fromisoformat(v[1])) for k, v in game["stamps"].items()}
    body = {"out": {game[s]: [[w["name"], w["minutes"], w["status"]] for w in who[s]] for s in ("home", "away")},
            "covered": {game[s]: meta["cover"][s] for s in ("home", "away")}}
    stamps["who_out"] = (json.dumps(body, sort_keys=True, separators=(",", ":")), report_at)
    if held:                                           # [counted men's minutes, everyone else's, listed men not counted]
        stamps["team_minutes"] = (json.dumps(held, sort_keys=True, separators=(",", ":")), as_of)
    stamps["who_plays_rotation"] = (f"{VERSION} box through {min(game['through'].values())}", stamps["rosters"][1])
    tip = datetime.fromisoformat(game["tip"])
    inp = B.GameInputs(game["game_key"], tip, as_of, B.MeansInput(row, {}, "no_pam_artifact"), rosters["home"], rosters["away"],
                       names["home"], names["away"], stamps, game.get("seed"))
    model = B.MeansModel(V2Params(**game["params"]), Centers(game["centers"]), None)
    if game.get("n"):
        model = replace(model, n_draws=game["n"])
    if game.get("one_minutes"):                        # W186.3 PM_NBA_SETTLED_FORM, W187.1 PM_NBA_TRIM_CENTRE
        model = replace(model, joint=replace(model.joint, blow_center=True))
    if game.get("three_floor"):                        # W187.1 PM_NBA_THREE_FLOOR
        model = replace(model, joint=replace(model.joint, three_floor=True))
    if game.get("solve_points"):                       # W188.4 PM_NBA_SOLVE_POINTS
        model = replace(model, joint=replace(model.joint, solve_points=True))
    return inp, model, meta


# ---------------------------------------------------------------- W189.4: a team's expected minutes add to 240

MINUTES_SWITCH = "PM_NBA_TEAM_MINUTES"   # default OFF
TEAM_MINUTES = 240.0
MINUTES_PATH = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "nba_minutes_189" / "RULE.json"


def team_minutes_on() -> bool:
    return os.environ.get(MINUTES_SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


def load_minutes_rule(path: Path = MINUTES_PATH) -> dict:
    """{"named": {men counted: minutes they play}, "give": {role: [adding, removing]} or null for one scale factor,
    "idle_out": men who sat the last games are not counted, "blind": also applied to a list that names nobody out}."""
    return json.loads(Path(path).read_text())  # ledger-read-ok: one small versioned table in git


def play_share(player_rows: Mapping, team: str, before: str, names: Sequence[str]) -> list:
    """For each name, how many of the team's last ``RECENT`` games before ``before`` he played, scaled to RECENT (all, early on)."""
    last = sorted({d for (t, _), rows in player_rows.items() if t == team for d, _r in rows if d < before})[-RECENT:]
    if not last:
        return [RECENT] * len(names)
    return [round(RECENT * sum(d in last for d, _r in player_rows.get((team, n), ())) / len(last)) for n in names]


def share_minutes(mpg: Sequence[float], target: float, give: Optional[Mapping] = None) -> list:
    """``mpg`` moved until it adds to ``target``, nobody above ``MIN_CAP`` (a man already over keeps his) or below 0. The gap is
    shared in proportion to minutes x give[role], so ``give`` None is one scale factor. A list too short to reach the target stops
    at the cap."""
    new = [float(m) for m in mpg]
    top = [max(MIN_CAP, m) for m in new]
    for _ in range(20):
        gap = target - sum(new)
        if abs(gap) < 0.01:
            break
        side = 0 if gap > 0 else 1
        room = [i for i, m in enumerate(new) if (m < top[i] if gap > 0 else m > 0)]
        w = {i: new[i] * (give[_role(float(mpg[i]))][side] if give else 1.0) for i in room}
        if not sum(w.values()) > 0:
            w = {i: new[i] for i in room}
        total = sum(w.values())
        if not total > 0:
            break
        for i in room:
            new[i] = min(max(new[i] + gap * w[i] / total, 0.0), top[i])
    return new


def hold_240(mpg: Sequence[float], mu: Mapping[str, Sequence[float]], rule: Mapping, share: Optional[Sequence[int]] = None) -> tuple:
    """(mpg, mu, unlisted): the counted men's expected minutes plus the minutes everyone else plays add to 240, and each mean moves
    with its man's minutes at his rate a minute. Apply once, after ``apply_absences``. ``share``: ``play_share`` per man; with
    rule["idle_out"] a man who sat all of the team's last ``RECENT`` games keeps his own numbers and is not counted."""
    idx = [i for i in range(len(mpg)) if not (rule.get("idle_out") and share is not None and share[i] == 0)]
    if not idx:
        return list(mpg), {s: list(v) for s, v in mu.items()}, TEAM_MINUTES
    sizes = {int(k): float(v) for k, v in rule["named"].items()}
    target = sizes[min(sizes, key=lambda n: (abs(n - len(idx)), n))]     # the nearest list size the table has
    new = [float(m) for m in mpg]
    for i, m in zip(idx, share_minutes([mpg[i] for i in idx], target, rule.get("give"))):
        new[i] = m
    ratio = [b / a if a > 0 else 1.0 for a, b in zip(mpg, new)]
    return new, {s: [float(x) * r for x, r in zip(v, ratio)] for s, v in mu.items()}, TEAM_MINUTES - target


def team_minutes(base: Mapping, names: Sequence[str], mpg: Sequence[float], rule: Mapping) -> tuple:
    """(mpg, mu, held) for one side after ``apply_absences`` left ``names`` at ``mpg``. ``base``: {"players", "mpg", "mu", "share"}
    before it. Each mean is his own rate a minute times the new minutes, so ``apply_absences``' stat bump is not counted twice.
    ``held``: [counted men's minutes, minutes of everyone else, listed men not counted]."""
    at = {n: i for i, n in enumerate(base["players"])}
    share = [base["share"][at[n]] for n in names]
    rate = {s: [float(v[at[n]]) * (m / base["mpg"][at[n]] if base["mpg"][at[n]] > 0 else 1.0) for n, m in zip(names, mpg)]
            for s, v in base["mu"].items()}
    new, mu, unlisted = hold_240(mpg, rate, rule, share)
    out = [m for m, k in zip(new, share) if rule.get("idle_out") and k == 0]
    return new, mu, [round(sum(new) - sum(out), 1), round(unlisted, 1), len(out)]


# ---------------------------------------------------------------- the player layer: who takes an absent player's stats

SHARE_PATH = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "nba_props_path" / "SHARE_TABLE.json"   # 176.4, read only
TRAIL, MIN_TRAIL, RECENT = 10, 5, 5     # 176.4's windows
MIN_CAP = 42.0
_SHOTS, _FREES = "fieldGoalsMade-fieldGoalsAttempted", "freeThrowsMade-freeThrowsAttempted"


def load_share_table(path: Path = SHARE_PATH) -> dict:
    return json.loads(Path(path).read_text())  # ledger-read-ok: one small versioned table in git


def _att(v) -> Optional[float]:
    try:
        return float(str(v).split("-")[1])
    except (IndexError, ValueError):
        return None


def usage(raw: Mapping, team: str, before: str, code) -> Dict[str, tuple]:
    """{name: (usage rate, minutes)} over each player's last ``TRAIL`` games for ``team`` before ``before``, from the ESPN-shaped box
    store. ``code`` maps the store's team abbreviation to ours. 176.4's rate (FGA + 0.44 FTA + TOV); FGA alone when a game in the
    window keeps no free throws or turnovers (the box's own feed). Under ``MIN_TRAIL`` games a player is left out."""
    hist: Dict[str, list] = {}
    for g in sorted(raw.values(), key=lambda g: g["date"]):
        if g["date"] >= before:
            continue
        for t in g["box"]["players"]:
            if code(t["team"]["abbreviation"]) != team:
                continue
            st = t["statistics"][0]
            ix = {k: i for i, k in enumerate(st["keys"])}
            rows = []
            for a in st["athletes"]:
                v = a.get("stats") or []
                if not v or a.get("didNotPlay"):
                    continue
                try:
                    mins, fga = float(v[ix["minutes"]]), _att(v[ix[_SHOTS]])
                except (ValueError, IndexError, KeyError):
                    continue
                if mins <= 0 or fga is None:
                    continue
                fta = _att(v[ix[_FREES]]) if _FREES in ix else None
                try:
                    tov = float(v[ix["turnovers"]])
                except (ValueError, IndexError, KeyError):
                    tov = None
                rows.append((a["athlete"]["displayName"], mins, fga, None if fta is None or tov is None else fga + 0.44 * fta + tov))
            tm, tf = sum(r[1] for r in rows), sum(r[2] for r in rows)
            tu = None if any(r[3] is None for r in rows) else sum(r[3] for r in rows)
            for n, mins, fga, use in rows:
                hist.setdefault(norm_name(n), []).append((mins, fga, use, tm, tf, tu))
    out = {}
    for n, h in hist.items():
        h = h[-TRAIL:]
        if len(h) < MIN_TRAIL:
            continue
        full = all(r[2] is not None and r[5] is not None for r in h)
        use, team_use = sum(r[2 if full else 1] for r in h), sum(r[5 if full else 4] for r in h)
        mins = sum(r[0] for r in h)
        out[n] = (100 * use * (sum(r[3] for r in h) / 5) / max(mins * team_use, 1e-9), mins / len(h))
    return out


def stars(absent: Iterable[str], used: Mapping[str, tuple], table: Mapping) -> set:
    """The absent players 176.4 was fit on: usage and minutes both at or above its bar."""
    return {n for n in absent for u in (used.get(norm_name(n)),) if u and u[0] >= table["star_usg"] and u[1] >= table["star_min"]}


def _role(mins: float) -> str:
    return "starter" if mins >= 28 else "rotation" if mins >= 18 else "bench"


def apply_absences(names: Sequence[str], mpg: Sequence[float], mu: Mapping[str, Sequence[float]], absent: Iterable[str],
                   redistribute: Iterable[str], star: Iterable[str], families: Mapping[str, str], table: Mapping) -> tuple:
    """(names, mpg, mu) with ``absent`` removed and their per-game means shared out among the rest. ``names`` / ``mpg`` / ``mu`` must be
    the NO-ABSENCE means. ``redistribute`` = the absent players who were still playing recently (a long absence is already in the
    team-mates' trailing means). A star's stats move by 176.4's cell (family | role): drift + k * share * missing. Anyone else's move
    by ``availability.LAMBDA``: lambda * share * missing. Each absent player is counted in exactly one of the two."""
    absent, redistribute, star = ({norm_name(n) for n in x} for x in (absent, redistribute, star))
    keys = [norm_name(n) for n in names]
    keep = [i for i, n in enumerate(keys) if n not in absent]
    gone = [i for i, n in enumerate(keys) if n in absent and n in redistribute]
    out_mpg = [float(mpg[i]) for i in keep]
    out_mu = {s: [float(mu[s][i]) for i in keep] for s in mu}
    if not gone or not keep:
        return tuple(names[i] for i in keep), out_mpg, out_mu
    active_min = sum(out_mpg) or 1.0
    missing_min = sum(float(mpg[i]) for i in gone)
    any_star = any(keys[i] in star for i in gone)
    for s, vals in out_mu.items():
        total = sum(vals) or 1.0
        star_miss = sum(float(mu[s][i]) for i in gone if keys[i] in star)
        other_miss = sum(float(mu[s][i]) for i in gone if keys[i] not in star)
        st = table["stats"][s]
        for j, i in enumerate(keep):
            share = vals[j] / total
            new = vals[j] + AV.LAMBDA[s] * share * other_miss
            if any_star:
                key = f"{families.get(keys[i], 'unknown')}|{_role(float(mpg[i]))}"
                cell = st["cells"].get(key, st)
                new += cell["drift"] + cell["k"] * share * star_miss
            vals[j] = max(new, 0.0)
    out_mpg = [min(m + AV.LAMBDA["min"] * (m / active_min) * missing_min, max(MIN_CAP, m)) for m in out_mpg]
    return tuple(names[i] for i in keep), out_mpg, out_mu


def recently_played(player_rows: Mapping, team: str, before: str) -> set:
    """Names that played in one of the team's last ``RECENT`` games before ``before``."""
    dates = sorted({d for (t, _), rows in player_rows.items() if t == team for d, _r in rows if d < before})[-RECENT:]
    return {norm_name(n) for (t, n), rows in player_rows.items() if t == team and any(d in dates for d, _r in rows)}


def ruled_out(names: Sequence[str], who_out: Sequence[Mapping], official: Optional[Mapping[str, str]],
              lineup: Optional[Mapping[str, str]]) -> set:
    """The names on a player-layer roster that do not play: everyone in ``who_out``, plus anyone either source lists out."""
    norm = {norm_name(n): n for n in names}
    listed = {w["name"] for w in who_out} & set(norm)
    off, lu = match(norm, official or {}), match(norm, lineup or {})
    listed |= {n for n, st in off.items() if st == "Out"} | {n for n, st in lu.items() if st == "out"}
    return {norm[n] for n in listed}
