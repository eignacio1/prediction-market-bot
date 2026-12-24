"""EXP-047-C2 (W126.2): EXP-047 with a STAT-SPECIFIC absorption of the players listed Out at the pre-tip cutoff.
Points: C1's full absorption (the team total is the simulated score, so a fraction cannot change the shares). Rebounds and assists:
own-stat means, an absorption fraction fitted on the fit season. Threes: the vacated three-point ATTEMPTS are absorbed at a fitted fraction
and each active player converts them at his own make rate. The fractions are frozen in ``LAMBDA`` (12_EXPLORATORY/nba_props_role/FIT_C2.json)
and hashed into ``model_sha256``. Same inputs, same seeds, same draws as EXP-047; nobody Out -> prices exactly as EXP-047 (test).
EVALUATE-AND-LOG only; see PREREG_C2.md.

W177.6, switch ``PM_NBA_SHOT_MATCHUP`` (default OFF): each mean also moves by where the player shoots against how tonight's opponent guards
those spots (``nba_engine/shot_matchup.py``), under a new model id with the reason on the row. OFF: unchanged."""
from __future__ import annotations

import collections
import dataclasses
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Collection, Mapping, Optional

import numpy as np

from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
from prediction_market_bot.nba_engine import shot_matchup as SHOT
from prediction_market_bot.nba_engine.player_means import c2_means
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
from prediction_market_bot.pregame_shadow.contract import PregameForecast

MODEL_ID = "nba_engine_v2_props_c2_w126_2"
LAMBDA = {"rebounds": 0.26, "assists": 0.31, "threes": 0.27}   # frozen from FIT_C2.json (fit season 2022-23 only) before 2023-24 was scored
_C2 = dict(base=F._CONSTANTS, points_rest=F.POINTS_REST, rule="stat_specific_absorption", lam=LAMBDA, points="full", out_p=0.0, other_p=1.0)
MODEL_SHA256 = hashlib.sha256(json.dumps(_C2, sort_keys=True).encode()).hexdigest()


SHOT_MODEL_ID = MODEL_ID + "_shotm_w177_6"
SHOT_TABLE = Path(__file__).resolve().parents[3] / "data" / "reference" / "nba_shot_matchup_2025_26.json"


def shot_matchup_on() -> bool:
    return os.environ.get(SHOT.SWITCH, "").strip().lower() in ("1", "true", "on", "yes")


def shot_table() -> tuple:
    """(table, sha256 of the file). Read on each new forecaster, only when the switch is on."""
    raw = SHOT_TABLE.read_bytes()   # ledger-read-ok: a committed table of about 150 KB, rebuilt once a season
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def means_sha256() -> str:
    """The version of ``team_means``: ``MODEL_SHA256`` with the switch off, a different one with it on."""
    if not shot_matchup_on():
        return MODEL_SHA256
    return hashlib.sha256((MODEL_SHA256 + "|" + SHOT.SWITCH + "|" + shot_table()[1]).encode()).hexdigest()


class Attempts(collections.defaultdict):
    """3PA per (team, name), and in ``fg`` the (2PA, 3PA) rows the shot matchup reads."""

    def __init__(self) -> None:
        super().__init__(list)
        self.fg: dict = {}


def parse_attempts(raw: Mapping[str, Any]) -> dict:
    """ESPN raw store -> {(team code, name): [(date, three-point attempts)]}, the same players and dates ``F.parse_box`` keeps."""
    att = Attempts()
    att.fg = SHOT.parse_fg_attempts(raw, kalshi_code)
    for g in raw.values():
        for t in g["box"]["players"]:
            code = kalshi_code(t["team"]["abbreviation"])
            ix = {k: i for i, k in enumerate(t["statistics"][0]["keys"])}
            for a in t["statistics"][0]["athletes"]:
                st = a.get("stats") or []
                if not st or a.get("didNotPlay"):
                    continue
                try:
                    if float(st[ix["minutes"]]) <= 0:
                        continue
                    att[(code, a["athlete"]["displayName"])].append(
                        (g["date"], float(st[ix["threePointFieldGoalsMade-threePointFieldGoalsAttempted"]].split("-")[1])))
                except (ValueError, IndexError, KeyError):
                    continue
    return att


class NBAEnginePropsC2(F.NBAEngineProps):
    """``out_lookup(parsed_ticker, as_of_utc) -> names listed Out`` (injected); ``att_rows`` from ``parse_attempts``."""

    def __init__(self, games: dict, player_rows: dict, tips, out_lookup: Callable[[dict, datetime], Collection[str]],
                 att_rows: Optional[dict] = None, lam: Optional[Mapping[str, float]] = None) -> None:
        super().__init__(games, player_rows, tips)
        self.out_lookup, self.att_rows = out_lookup, att_rows or {}
        self.lam = dict(LAMBDA if lam is None else lam)
        self.fg_rows = getattr(att_rows, "fg", {})
        self._shot: Optional[tuple] = None             # (table, sha), loaded on first use
        self._why: dict = {}                           # (game_date, team) -> {name: reason}
        self._out: frozenset = frozenset()

    def _prior_att(self, team: str, name: str, before: str) -> Optional[float]:
        v = [a for d, a in self.att_rows.get((team, name), ()) if d < before]
        return float(np.mean(v)) if v else None

    def _mu(self, ros: list, p: dict) -> dict:
        raw = super()._mu(ros, p)
        mu = self._usage_mu(raw, ros, p)
        return self._shot_mu(mu, raw, ros, p) if shot_matchup_on() else mu

    def _shot_mu(self, mu: dict, raw: dict, ros: list, p: dict) -> dict:
        team, date, home, away = p.get("team"), p.get("game_date"), p.get("home"), p.get("away")
        opp = away if team == home else home
        names = [n for _, n, _ in ros]
        att = [SHOT.prior_attempts(self.fg_rows, team, n, date or "9999") for n in names]
        if opp is None or not any(att):
            return mu
        if self._shot is None:
            self._shot = shot_table()
        out, why = SHOT.apply(self._shot[0], mu, names, opp, att, base_points=raw["points"])
        if why:
            self._why[(date, team)] = why
        return out

    def _usage_mu(self, base: dict, ros: list, p: dict) -> dict:
        pp = [0.0 if norm_name(n) in self._out else 1.0 for _, n, _ in ros]
        if all(x == 1.0 for x in pp):
            return base
        att = [self._prior_att(p.get("team"), n, p.get("game_date", "9999")) for _, n, _ in ros]
        return c2_means(base, pp, att, self.lam)

    def team_means(self, team: str, game_date: str, parsed: dict, as_of_utc: datetime):
        """W128.2: (rotation, means) for one team-game, the same numbers ``forecast`` prices from (props, combo legs, the joint draw).
        ``parsed`` carries game_date / home / away (the ``out_lookup`` and tip lookups read them)."""
        ros = self.roster(team, game_date)
        self._out = frozenset(norm_name(x) for x in (self.out_lookup({**parsed, "team": team}, as_of_utc) or ()))
        return ros, self._mu(ros, {"team": team, "game_date": game_date, "home": parsed.get("home"), "away": parsed.get("away")})

    def forecast(self, market_ticker: str, as_of_utc: datetime) -> Optional[PregameForecast]:
        p = F.parse_market_ticker(market_ticker)
        if p is None:
            return None
        self._out = frozenset(norm_name(x) for x in (self.out_lookup(p, as_of_utc) or ()))
        key_out = tuple(sorted(self._out))
        self._tag = key_out            # the split cache is per (game, team, stat, Out set)
        fc = super().forecast(market_ticker, as_of_utc)
        if fc is None:
            return None
        row = hashlib.sha256((fc.feature_row_sha256 + "|" + ",".join(key_out)).encode()).hexdigest()
        why = self._why.get((p["game_date"], p["team"]))
        if not (why and shot_matchup_on()):
            return dataclasses.replace(fc, model_id=MODEL_ID, model_sha256=MODEL_SHA256, feature_row_sha256=row)
        name = next((n for _, n, _ in self.roster(p["team"], p["game_date"])
                     if F._initial(n) == p["initial"] and F._norm_surname(n) == p["surname"]), None)
        return dataclasses.replace(fc, model_id=SHOT_MODEL_ID, model_sha256=means_sha256(),
                                   feature_row_sha256=hashlib.sha256((row + "|" + self._shot[1]).encode()).hexdigest(),
                                   reasons=(why[name],) if name in why else None)
