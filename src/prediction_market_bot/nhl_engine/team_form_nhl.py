"""NHL current form and who is out, in one shift of the engine's expected goals (W179.3). Challenger, default OFF (``PM_NHL_TEAM_FORM=on``).

Study: 12_EXPLORATORY/nhl_price_179 (SPEC.md, FORM.md, JOIN.md, RESULT in 12_EXPLORATORY/nhl_price_179/RESULT_W179_3.md).

FORM = per team, the sum of (margin - engine margin - (1 - w) x luck) over its last ``last`` games this season, over (n + ``shrink``);
luck = regulation (goals - xG) on shots at a goalie, home minus away. ABSENCES = ``who_plays_nhl``'s missing skater value above the team's
usual, one skater capped at ``skater_cap`` goals. The shift is {"margin", "total"} in goals, home minus away / home plus away. With the switch
on it replaces the older ``PM_NHL_WHO_PLAYS`` shift (both would count absences twice). Kalshi's price is not an input.

Only games dated before min(game_date, as_of date) count. ``shift`` never raises: it returns zeros with the reason in ``why``.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from math import lgamma
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from . import frozen as F
from . import inputs as I
from . import who_plays_nhl as W

SWITCH = "PM_NHL_TEAM_FORM"
# fitted on 2022-23..2025-26 results, all four seasons together (the judged numbers are the leave-one-season-out ones in JOIN.md)
LIVE = dict(w=0.25, form=1.115, abs_margin=1.645, abs_total=2.133, skater_cap=0.19 / 1.8, last=25, shrink=25)
N = 21                      # regulation goals grid 0..20 per side


def enabled() -> bool:
    return os.environ.get(SWITCH, "off").strip().lower() == "on"


def expected_margin(lh: float, la: float, k: float, p_ot: float, tie_odds: float) -> float:
    """Expected final margin of ``goals.simulate``'s score distribution, exactly (a regulation tie adds one goal)."""
    h = np.arange(N)[:, None]
    a = np.arange(N)[None, :]
    lg = np.array([lgamma(i + 1) for i in range(N)])
    if np.isfinite(k):
        lgk = np.array([lgamma(k + i) for i in range(2 * N)])
        p = np.exp(lgk[h + a] - lgamma(k) - lg[h] - lg[a] + k * np.log(k) + h * np.log(lh) + a * np.log(la) - (k + h + a) * np.log(k + lh + la))
    else:
        p = np.exp(-lh - la + h * np.log(lh) + a * np.log(la) - lg[h] - lg[a])
    p = p * np.where(h == a, tie_odds, 1.0)
    p = p / p.sum()
    return float((p * (h - a)).sum() + np.trace(p) * (2 * p_ot - 1))


def season_results(rows: "F.UpcomingRows", season: int, as_of: datetime) -> list:
    """This season's finished regular-season games as [{game_id, date, home, away, res, luck}] from the event store. ``res`` = actual margin
    minus the frozen engine's expected margin, built only from games before each one (``inputs.game_features``). Final scores here are INPUTS
    to a live price, never a test of anything."""
    fin = F.finished(rows.schedule, as_of)
    gs = fin[(fin["season"] == season) & (fin["game_type"] == 2)]
    ev_path = rows.root / f"events_{season}.parquet"
    if not len(gs) or not ev_path.exists():
        return []
    keep = fin["game_id"]
    feats = I.game_features(rows._tg[rows._tg["game_id"].isin(keep)],
                            I.previous_starter_gsax(fin, rows._bx, rows._faced[rows._faced["game_id"].isin(keep)]))
    feats = feats[feats["game_id"].isin(gs["game_id"])].reset_index(drop=True)
    fit = rows.frozen.fit
    lh, la = fit.rates(feats)
    margin = {int(g): expected_margin(float(x), float(y), fit.k, fit.p_home_ot, fit.tie_odds)
              for g, x, y in zip(feats["game_id"], lh, la)}
    luck: dict = {}
    for ev in F._event_chunks(ev_path, set(gs["game_id"].tolist())):
        sx = F.xg_apply(I.shots(ev), rows.frozen.xg)
        sx = sx[sx["period_type"] == "REG"]
        v = (sx["goal"] - sx["xg"]) * np.where(sx["owner_is_home"].astype(bool), 1.0, -1.0)
        luck.update({int(g): float(s) for g, s in v.groupby(sx["game_id"].astype("int64")).sum().items()})
    out = []
    for r in gs.itertuples():
        g = int(r.game_id)
        if g in margin and g in luck:
            out.append(dict(game_id=g, date=str(r.game_date_et)[:10], home=r.home, away=r.away,
                            res=float(r.home_score - r.away_score) - margin[g], luck=luck[g]))
    return sorted(out, key=lambda x: (x["date"], x["game_id"]))


def form_values(results: list, before: str, params: dict = LIVE) -> dict:
    """{team: form} from the games dated strictly before ``before`` (YYYY-MM-DD)."""
    hist: dict = {}
    for r in sorted(results, key=lambda x: (x["date"], x["game_id"])):
        if r["date"] >= before:
            continue
        v = r["res"] - (1 - params["w"]) * r["luck"]
        hist.setdefault(r["home"], []).append(v)
        hist.setdefault(r["away"], []).append(-v)
    last = params["last"]
    return {t: sum(h[-last:]) / (len(h[-last:]) + params["shrink"]) for t, h in hist.items()}


def shift(home: str, away: str, game_date: str, as_of: datetime, inputs: dict, params: Optional[dict] = None) -> dict:
    """{"margin": goals home minus away, "total": goals, "why": str, "parts": {...}} to add to the engine's expectation.

    ``inputs``: "results" (``season_results``); for absences also "injuries" (Muse rows of the day), "teams", "last_team" (from
    ``who_plays_nhl.state_from_store`` with ``skater_cap``), "names", "values". A missing part counts as zero and is named in ``why``."""
    p = params or LIVE
    try:
        as_of = as_of if as_of.tzinfo else as_of.replace(tzinfo=timezone.utc)
        before = min(str(game_date)[:10], as_of.astimezone(timezone.utc).date().isoformat())
        why, parts = [], {}
        f = form_values(inputs.get("results") or [], before, p)
        if home in f and away in f:
            margin = p["form"] * (f[home] - f[away])
        else:
            margin = 0.0
            why.append("form: no games for " + ",".join(t for t in (home, away) if t not in f))
        parts["form_margin"] = margin
        total = 0.0
        if inputs.get("injuries") and inputs.get("teams"):
            wp = W.who_plays(home, away, as_of=as_of, rows=inputs["injuries"], teams=inputs["teams"], last_team=inputs["last_team"],
                             names=inputs["names"], values=inputs["values"], cap_skater=p["skater_cap"])
            (oh, dh), (oa, da) = wp["x"][home], wp["x"][away]
            am, at = (-oh + da) - (-oa + dh), (-oh + da) + (-oa + dh)
            h = float(np.clip((p["abs_margin"] * am + p["abs_total"] * at) / 2, -W.CAP, W.CAP))
            a = float(np.clip((p["abs_total"] * at - p["abs_margin"] * am) / 2, -W.CAP, W.CAP))
            margin, total = margin + h - a, h + a
            parts.update(absence_margin=h - a, absence_total=h + a, out=wp["out"])
            if wp["why"] != "ok":
                why.append("absences " + wp["why"])
        else:
            why.append("absences: no injury rows or no team state")
        return {"margin": float(margin), "total": float(total), "why": "; ".join(why) or "ok", "parts": parts}
    except Exception as e:  # noqa: BLE001  (a live price never fails on its adjustment)
        return {"margin": 0.0, "total": 0.0, "why": f"input error: {type(e).__name__}: {e}"[:200], "parts": {}}


_SEASON_CACHE: dict = {}


def for_game(rows: "F.UpcomingRows", season: int, home: str, away: str, date_et: str, as_of: datetime,
             injuries_dir: Optional[Path] = None) -> Optional[dict]:
    """The box hook: None while the switch is off (nothing is read); otherwise ``shift`` from the event store and the day's Muse injury file.
    Season results are built once per (store, season, as_of)."""
    if not enabled():
        return None
    try:
        key = (str(rows.root), int(season), as_of)
        if key not in _SEASON_CACHE:
            _SEASON_CACHE.clear()
            values = W.load_values(season)
            teams, last = W.state_from_store(rows.root, season, as_of, values, cap_skater=LIVE["skater_cap"])
            _SEASON_CACHE[key] = dict(results=season_results(rows, season, as_of), values=values, teams=teams, last_team=last,
                                      names=W.roster_names(rows.root, season))
        inputs = dict(_SEASON_CACHE[key], injuries=W.injury_rows(date_et, injuries_dir))
    except Exception as e:  # noqa: BLE001
        return {"margin": 0.0, "total": 0.0, "why": f"input missing: {type(e).__name__}: {e}"[:200], "parts": {}}
    return shift(home, away, date_et, as_of, inputs)
