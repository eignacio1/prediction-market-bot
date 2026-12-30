"""NHL engine -> one ``GameDraws`` per game (W160.4, DEPTH D4 / D6, BREADTH B4).

The NHL engine (``goals`` + ``model`` + ``inputs``) prices a game from two regulation-goal intensities, a shared-factor
dispersion ``k``, the home share of OT/SO tie-breaks and a tie-odds tilt. Until now only ``filter_supply`` / coverage imported it;
every NHL cell is priced by the frozen EXP-036 GLM. This module turns the engine's output into the frozen Wave 160 draw spec
(``COMMON_RULES_W160.md``): ``home`` / ``away`` final goals as Kalshi settles them, ``periods``, ``as_of`` and a point-in-time
``inputs_stamp``. It builds no runner, no switch and no cell; it is a pure function.

Settlement (goals.py docstring, Kalshi KXNHLGAME / SPREAD / TOTAL rules read 2026-10-30): a regulation tie is broken by ONE credited
goal (OT goal or shootout winner). ``home`` / ``away`` carry that credit.

Periods: keys ``1``, ``2``, ``3`` are regulation goals by period; key ``"OT"`` is the one credited tie-break goal (so the period arrays
sum to ``home`` / ``away`` exactly). Regulation goals are split across the three periods multinomially given the regulation count,
with shares ``period_shares``. The split keeps the game-level joint distribution untouched (it is a thinning of the same draws), so a
period price is coherent with the total by construction. The DEFAULT shares are uniform and flagged ``uniform_unmeasured`` in
``inputs_stamp``: the engine has no measured period shares yet. ``fit_period_shares`` measures them from earlier seasons' goals-by-period
counts; supply them and the flag changes. Until then period prices are a shape, not a measured price.

Goalie: the confirmed / expected starter from the vendored Muse snapshot (``archive_intake.snapshots``) when a row for the game exists
with ``snapshot_at_utc <= as_of`` (rows after ``as_of`` are never read). The named starter moves the rate only when the caller also
supplies his goals-saved-above-expected per shot (``gsax_by_goalie``, normalized name -> value, PIT); otherwise the model keeps its
previous-starter proxy (``inputs.GOALIE_STARTER_NOTE``) and ``inputs_stamp["goalie"]`` says which. The name->GSAx table is NOT built here.

Who is playing (W178.5, ``who_plays_nhl``): a per-side goals shift for missing skater value, applied to the rates only with
``PM_NHL_WHO_PLAYS=on`` (default OFF: the draws are identical to before). Its test FAILED the pass rule (RESULT_W178_5.md).

Form and who is out (W179.3, ``team_form_nhl``): one margin and total shift, applied only with ``PM_NHL_TEAM_FORM=on`` (default OFF); it
replaces the W178.5 shift when on. Passed its held-out test on results (RESULT_W179_3.md).

Shape (W181.3, GG-2155): with ``PM_NHL_SHAPE_V2=on`` (default OFF: the draws are identical to before) home and away goals are re-paired to
move slightly against each other (``goals.reshape_away``) and each side's three periods are linked (``goals.split_periods_linked``). Team-goal
and period-goal distributions and the moneyline are held; totals and margins move. The draws then carry ``SHAPE_MODEL_ID``.

End of game (W182.4): with ``PM_NHL_ENDGAME=on`` (default OFF: the draws are identical to before) the regulation score comes from the three-piece
model (``late_game.simulate_endgame``: the last five minutes scored by the current score, empty nets included) with the same expected goals and winner
price, and the periods are linked as above. It replaces the V2 re-pairing when both are on. The draws then carry ``ENDGAME_MODEL_ID``; NHL player
legs price in pairs on them for the measured kinds only (W186.2, ``board_draws.price.refused_together``).

Source stamp (W186.2): with ``PM_NHL_SOURCE_STAMP=on`` (default OFF) each row also names the goalie file it read and its age, and says whether absences
came from an injury file or are unknown. Labels only.

Applies to regular-season games (regulation + one-goal tie-break). Does not apply to playoff overtime (sudden-death periods): a playoff
``game_type`` raises. Does not apply to in-play (``late_game`` serves remaining-time pricing).
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Mapping, Optional, Sequence

import numpy as np
import pandas as pd

from . import goals, late_game, team_form_nhl, who_plays_nhl
from .model import Fitted

MODEL_ID = "nhl_engine_board_draws_v1"
SHAPE_FLAG = "PM_NHL_SHAPE_V2"                    # W181.3, default OFF
SHAPE_MODEL_ID = "nhl_engine_board_draws_shape_v2"
SHAPE_LINK = -0.06397                  # fit 2022-23..2024-25 (12_EXPLORATORY/nhl_181/shape_fit.json)
SHAPE_PERIOD_TILT = (-0.02331, 0.00596, 0.01486)
ENDGAME_FLAG = "PM_NHL_ENDGAME"                   # W182.4, default OFF
ENDGAME_MODEL_ID = "nhl_engine_board_draws_endgame_v1"
SOURCE_FLAG = "PM_NHL_SOURCE_STAMP"              # W186.2, default OFF: every row says which goalie file it read, how old, and where absences came from
SPORT = "nhl"
UNIFORM_SHARES = (1 / 3, 1 / 3, 1 / 3)
PERIOD_KEYS = (1, 2, 3, "OT")

try:  # 160.1's contract (board_draws/contract.py) is the one draw type; code to the frozen spec until it lands on main
    from prediction_market_bot.board_draws.contract import GameDraws  # type: ignore
except ImportError:  # pragma: no cover - exercised until 160.1 merges
    from dataclasses import dataclass, field

    @dataclass(frozen=True)
    class GameDraws:  # type: ignore[no-redef]
        """STAND-IN with exactly the frozen W160 fields. Remove when ``board_draws.contract`` is on main (test_contract_fields pins both)."""
        home: np.ndarray
        away: np.ndarray
        n: int
        seed: int
        model_id: str
        sport: str
        game_id: str
        as_of: datetime
        inputs_stamp: dict
        periods: Optional[dict] = None
        players: Mapping = field(default_factory=dict)


def _utc(x) -> datetime:
    if isinstance(x, datetime):
        return x if x.tzinfo else x.replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(str(x).replace("Z", "+00:00")).astimezone(timezone.utc)


def _iso(x) -> str:
    return _utc(x).strftime("%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------ goalie from the vendored snapshot
def starter_from_snapshot(rows: Optional[Sequence[dict]], snapshot_key: str, as_of) -> dict:
    """The latest snapshot row for ``snapshot_key`` ('HOME-AWAY-YYYY-MM-DD') with ``snapshot_at_utc <= as_of``.

    Returns {'present': bool, 'home': {...}|None, 'away': {...}|None, 'snapshot_at_utc', 'excluded_after_as_of': int}. Rows stamped after
    ``as_of`` are counted and dropped, never read. A row with no timestamp is dropped (cannot be shown point-in-time)."""
    cut = _utc(as_of)
    mine = [r for r in (rows or []) if str(r.get("game_id")) == snapshot_key]
    ok, late = [], 0
    for r in mine:
        ts = r.get("snapshot_at_utc")
        if not ts:
            continue
        if _utc(ts) <= cut:
            ok.append(r)
        else:
            late += 1
    if not ok:
        return {"present": False, "home": None, "away": None, "snapshot_at_utc": None, "excluded_after_as_of": late}
    r = max(ok, key=lambda x: _utc(x["snapshot_at_utc"]))
    said = lambda s: r[f"{s}_confirmed"] if f"{s}_confirmed" in r else str(r.get(f"{s}_status") or "").strip().lower() == "confirmed"  # noqa: E731
    side = lambda s: {"name": r.get(f"{s}_goalie"), "confirmed": bool(said(s))} if r.get(f"{s}_goalie") else None  # noqa: E731
    return {"present": True, "home": side("home"), "away": side("away"),
            "snapshot_at_utc": _iso(r["snapshot_at_utc"]), "excluded_after_as_of": late}


def goalie_gs_override(snap: dict, gsax_by_goalie: Optional[Mapping[str, float]]) -> tuple:
    """({'h': gsax, 'a': gsax} for sides whose named starter has a GSAx value, per-side source labels)."""
    from prediction_market_bot.decision_trees.filters.nhl_depth import norm_name
    table = {norm_name(k): float(v) for k, v in (gsax_by_goalie or {}).items()}
    over, src = {}, {}
    for key, side in (("h", "home"), ("a", "away")):
        s = snap.get(side)
        if not snap.get("present"):
            src[key] = "absent:no_snapshot_row_at_or_before_as_of"
        elif not s:
            src[key] = "absent:no_goalie_named"
        elif norm_name(s["name"]) in table:
            over[key] = table[norm_name(s["name"])]
            src[key] = "snapshot_confirmed" if s["confirmed"] else "snapshot_expected_unconfirmed"
        else:
            src[key] = "named_but_no_gsax:previous_starter_proxy_kept"
    return over, src


# ------------------------------------------------------------------ where the goalie and the absences came from (W186.2)
def source_stamp(snap: dict, snapshot_key: str, as_of, form: Optional[dict], who: Optional[dict]) -> dict:
    """{"goalie": extra keys for the goalie stamp, "absences": {...}}. Labels only: nothing here moves a price.
    Absences are "unknown" unless a day's injury file actually moved the rate (GG-2205)."""
    if snap["present"]:
        goalie = {"file": f"goalies-{str(snapshot_key)[-10:]}.jsonl", "age_hours": round((_utc(as_of) - _utc(snap["snapshot_at_utc"])).total_seconds() / 3600, 1)}
    else:
        goalie = {"file": None, "age_hours": None, "say": "no goalie file row for this game: the previous starter stands in"}
    if form and "absence_margin" in (form.get("parts") or {}):
        absences = {"status": "from_injury_file", "say": form.get("why", "")}
    elif who and who.get("counts"):
        absences = {"status": "from_injury_file", "say": who.get("why", "")}
    else:
        absences = {"status": "unknown", "say": "absences unknown: no permitted injury file for the day (GG-2205)"}
    return {"goalie": goalie, "absences": absences}


# ------------------------------------------------------------------ periods
def fit_period_shares(goals_by_period: Sequence[Sequence[float]]) -> tuple:
    """Regulation goal share by period from EARLIER seasons: rows of (p1, p2, p3) goal totals (or per-game counts). Returns 3 shares summing to 1."""
    a = np.asarray(goals_by_period, float).reshape(-1, 3).sum(axis=0)
    if a.sum() <= 0:
        raise ValueError("no goals to measure period shares from")
    return tuple(float(x) for x in a / a.sum())


def split_periods(reg_h: np.ndarray, reg_a: np.ndarray, tie_h: np.ndarray, tie_a: np.ndarray, shares: Sequence[float], seed: int) -> dict:
    """Multinomial thinning of each draw's regulation goals over periods 1..3, plus the credited tie-break goal under ``"OT"``."""
    p = np.asarray(shares, float)
    if p.shape != (3,) or np.any(p < 0) or not np.isclose(p.sum(), 1.0):
        raise ValueError("period shares: three non-negative numbers summing to 1")
    rng = np.random.default_rng(seed)
    out = {}
    h = rng.multinomial(reg_h.astype(np.int64), p)    # (n, 3)
    a = rng.multinomial(reg_a.astype(np.int64), p)
    for i in range(3):
        out[i + 1] = (h[:, i], a[:, i])
    out["OT"] = (tie_h, tie_a)
    return out


# ------------------------------------------------------------------ the emitter
def emit_game_draws(m: Fitted, row: pd.DataFrame, *, game_id: str, as_of, features_as_of, n: int = 20000, seed: int = 0,
                    snapshot_rows: Optional[Sequence[dict]] = None, snapshot_key: Optional[str] = None,
                    gsax_by_goalie: Optional[Mapping[str, float]] = None, period_shares: Optional[Sequence[float]] = None,
                    period_shares_source: Optional[str] = None, rates: Optional[tuple] = None, game_type: str = "regular",
                    fit_id: str = "unnamed_fit", who_out: Optional[dict] = None,
                    team_form: Optional[dict] = None) -> GameDraws:
    """One ``GameDraws`` for the single game in ``row`` (a one-row ``inputs.game_features`` frame).

    ``features_as_of`` is the UTC time the last result folded into ``row`` was final; it must not be after ``as_of`` (the PIT assertion).
    ``rates=(lam_h, lam_a)`` overrides the fitted rates (e.g. ``decision_tree.route`` output at a horizon depth, or ``level_adjust``).
    ``who_out`` is ``who_plays_nhl.who_plays``'s result; it is used only while ``PM_NHL_WHO_PLAYS`` is on. Same ``seed`` and inputs give the same draws."""
    if len(row) != 1:
        raise ValueError("emit_game_draws prices one game: pass a one-row frame")
    if str(game_type).lower() not in ("regular", "regular_season", "r", "2"):
        raise ValueError("playoff overtime is sudden-death; the one-credited-goal settlement does not apply (goals.py)")
    if _utc(features_as_of) > _utc(as_of):
        raise ValueError(f"features_as_of {_iso(features_as_of)} is after as_of {_iso(as_of)}: not point-in-time")

    snap = starter_from_snapshot(snapshot_rows, snapshot_key or str(game_id), as_of)
    over, gsrc = goalie_gs_override(snap, gsax_by_goalie)
    fr = row.copy()
    for side, v in over.items():
        fr[f"gs_{side}"] = v
    if rates is None:
        lh, la = m.rates(fr)
        lam_h, lam_a = float(lh[0]), float(la[0])
    else:
        lam_h, lam_a = float(rates[0]), float(rates[1])

    form = team_form if team_form_nhl.enabled() else None
    if form:                                    # W179.3: form and who is out, one shift; it replaces the older who-is-out shift
        m_, t_ = float(form["margin"]), float(form["total"])
        lam_h = max(lam_h + (m_ + t_) / 2, min(lam_h, who_plays_nhl.FLOOR))
        lam_a = max(lam_a + (t_ - m_) / 2, min(lam_a, who_plays_nhl.FLOOR))

    who = who_out if who_plays_nhl.enabled() and not team_form_nhl.enabled() else None
    if who:
        lam_h = max(lam_h + float(who["home"]), min(lam_h, who_plays_nhl.FLOOR))
        lam_a = max(lam_a + float(who["away"]), min(lam_a, who_plays_nhl.FLOOR))

    shape = os.environ.get(SHAPE_FLAG) == "on"
    endgame = os.environ.get(ENDGAME_FLAG) == "on"
    if endgame:
        s = late_game.simulate_endgame(lam_h, lam_a, m.k, m.p_home_ot, n, seed, m.tie_odds)
    else:
        s = goals.simulate(lam_h, lam_a, m.k, m.p_home_ot, n, seed, m.tie_odds, link=SHAPE_LINK if shape else 0.0)
    model_id = ENDGAME_MODEL_ID if endgame else SHAPE_MODEL_ID if shape else MODEL_ID
    tie = s.reg_home == s.reg_away
    tie_h = (tie & (s.home > s.reg_home)).astype(np.int64)      # the credited tie-break goal
    tie_a = (tie & (s.away > s.reg_away)).astype(np.int64)
    shares = tuple(period_shares) if period_shares is not None else UNIFORM_SHARES
    psrc = period_shares_source or ("uniform_unmeasured" if period_shares is None else "supplied_unlabelled")
    if shape or endgame:
        h = goals.split_periods_linked(s.reg_home, shares, SHAPE_PERIOD_TILT, seed + 1_000_003)
        a = goals.split_periods_linked(s.reg_away, shares, SHAPE_PERIOD_TILT, seed + 1_000_004)
        periods = {**{i + 1: (h[:, i], a[:, i]) for i in range(3)}, "OT": (tie_h, tie_a)}
    else:
        periods = split_periods(s.reg_home, s.reg_away, tie_h, tie_a, shares, seed + 1_000_003)

    asof = _iso(as_of)
    stamp = {
        "game_features": {"source": f"nhl_engine.inputs.game_features + model.Fitted[{fit_id}]", "timestamp": _iso(features_as_of)},
        "rates": {"source": "override" if rates is not None else "Fitted.rates", "lam_h": round(lam_h, 6), "lam_a": round(lam_a, 6),
                  "k": None if not np.isfinite(m.k) else float(m.k), "p_home_ot": float(m.p_home_ot), "tie_odds": float(m.tie_odds)},
        "goalie": {"source": "archive_intake.snapshots (Muse goalies, vendored)" if snap["present"] else "none",
                   "snapshot_at_utc": snap["snapshot_at_utc"], "excluded_after_as_of": snap["excluded_after_as_of"],
                   "home": snap["home"], "away": snap["away"], "rate_source": gsrc,
                   "note": "named starter moves the rate only where rate_source is snapshot_*; otherwise the previous-starter proxy (GG-1010)"},
        "period_shares": {"source": psrc, "shares": [round(x, 6) for x in shares]},
        "settlement": {"source": "goals.py / Kalshi KXNHLGAME rules read 2026-10-30", "tie_break": "one credited goal"},
    }
    if who:
        stamp["who_plays"] = {"source": "who_plays_nhl (Muse nhl:injuries)", "shift_h": round(float(who["home"]), 4), "shift_a": round(float(who["away"]), 4),
                              "out": who.get("out", {}), "counts": who.get("counts", {}), "why": who.get("why", "")}
    if form:
        stamp["team_form"] = {"source": "team_form_nhl (event store + Muse nhl:injuries)", "margin": round(float(form["margin"]), 4),
                              "total": round(float(form["total"]), 4), "why": form.get("why", ""), "parts": form.get("parts", {})}
    if shape and not endgame:
        stamp["shape"] = {"source": SHAPE_MODEL_ID, "link": SHAPE_LINK, "period_tilt": list(SHAPE_PERIOD_TILT)}
    if endgame:
        stamp["endgame"] = {"source": "late_game.simulate_endgame (W182.4)", "params": "late_game.ENDGAME_PARAMS", "period_tilt": list(SHAPE_PERIOD_TILT)}
    if os.environ.get(SOURCE_FLAG) == "on":
        src = source_stamp(snap, snapshot_key or str(game_id), as_of, form, who)
        stamp["goalie"].update(src["goalie"])
        stamp["absences"] = src["absences"]
        if form:
            stamp["team_form"]["source"] = "team_form_nhl (event store; absences: " + src["absences"]["status"] + ")"
    return GameDraws(home=s.home, away=s.away, periods=periods, players={}, n=int(n), seed=int(seed), model_id=model_id,
                     sport=SPORT, game_id=str(game_id), as_of=_utc(as_of), inputs_stamp=stamp)


# ------------------------------------------------------------------ pricing a GameDraws (market definitions as Kalshi settles them)
def price_draws(d: GameDraws, spreads=(1.5, 2.5), totals=(4.5, 5.5, 6.5), team_totals=(1.5, 2.5, 3.5),
                period_totals=(0.5, 1.5)) -> dict:
    """Frequencies from the draws. Moneyline includes OT/SO; 'wins by over x' and 'total over x' are on the credited-goal score."""
    h, a = np.asarray(d.home), np.asarray(d.away)
    out = {"moneyline_home": float(np.mean(h > a)),
           "home_wins_by_over": {x: float(np.mean((h - a) > x)) for x in spreads},
           "away_wins_by_over": {x: float(np.mean((a - h) > x)) for x in spreads},
           "total_over": {x: float(np.mean((h + a) > x)) for x in totals},
           "home_goals_over": {x: float(np.mean(h > x)) for x in team_totals},
           "away_goals_over": {x: float(np.mean(a > x)) for x in team_totals}}
    if d.periods:
        out["period_total_over"] = {p: {x: float(np.mean((d.periods[p][0] + d.periods[p][1]) > x)) for x in period_totals} for p in (1, 2, 3)}
        out["period_home_win"] = {p: float(np.mean(d.periods[p][0] > d.periods[p][1])) for p in (1, 2, 3)}
    return out
