"""W141.4 (EXP-NFLD1-001 section 8): NFL engine v3 CHALLENGER shadow. EVALUATE-AND-LOG ONLY.

One row per (market, T1 run) on the four NFL game families, written to its OWN ledger dir (exp_output/PREGAME_SHADOW_NFLV3, sport
label NFLV3 -- the NFLQB convention). The row's ``p_yes`` is board_v3 CONDITIONED on forecast weather and matchup; the same row carries
``p_yes_v3_neutral`` (same simulation, same draws, weather and matchup zeroed: the pre-registered primary comparator) and
``p_yes_board_v2`` (board_v2 at the same market lines: the secondary comparator). All three come off their boards through ONE function
(``combo_price.parse_leg`` + ``_holds``), so a gap between them is the engine, never a strike convention.

Inputs, all point in time and stamped on the row: the market's main spread and total (read off the Kalshi ladder at row time), the
Open-Meteo forecast capture used (issued_utc, lead_h), matchup crosses from ``MatchupBook`` (earlier games only) with the snapshot's
data_through and the weeks it is missing, the board_v2 library (the frozen committed snapshot ``filter_data/nfl_board_library.csv``, seasons
strictly before the game's season, snapshot sha stamped), seed and parameter sha.

Opens no position, submits no order, creates no paper fill, touches no sizing. The flag (PM_NFL_ENGINE_V3, default OFF) is read by the
caller; the existing NFL rows, router fields and arm orders are never read for writing or altered. Shadow only.
"""
from __future__ import annotations

import hashlib
import json
import resource
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

import numpy as np
import pandas as pd

from prediction_market_bot.nfl_engine import board_v3 as b3
from prediction_market_bot.nfl_engine.board_v2 import Board, Library, build_library, price_board
from prediction_market_bot.nfl_engine.combo_price import _holds, parse_leg
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
from prediction_market_bot.pregame_shadow.bands import band_for_horizon
from prediction_market_bot.pregame_shadow.contract import PregameForecast
from prediction_market_bot.pregame_shadow.nfl_forecaster import (
    KALSHI_TO_NFLVERSE, parse_event_ticker, parse_market_ticker)

LIBRARY_CSV = Path(__file__).resolve().parents[1] / "decision_trees" / "filter_data" / "nfl_board_library.csv"
SPORT = "NFLV3"
LEDGER_DIRNAME = "PREGAME_SHADOW_NFLV3"
ATTEMPTS_FILE = "_attempts.jsonl"       # one line per stage run; never matches the NFLV3_*.jsonl cell-file glob
N_DRAWS = 20000
SEED = 20261201                         # board_v3's default: same stream every run, so re-runs differ only by input
MAX_HALF_SPREAD = 0.05                  # a ladder point is used only when its book is at most this wide (half-spread, dollars)
MAX_GAP = 3.0                           # interpolating the median across more than this many points is refused
BUDGET_S = 1500.0                       # wall-clock cap on the whole pricing pass; the rest are skipped and counted
_TO_KALSHI = {v: k for k, v in KALSHI_TO_NFLVERSE.items()}
_PRICED_TYPES = ("NFL_MONEYLINE", "NFL_SPREAD", "NFL_GAME_TOTAL", "NFL_TEAM_TOTAL")


def _f(x) -> Optional[float]:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if np.isfinite(v) else None


def _sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


def params_sha256() -> str:
    return hashlib.sha256(b3.PARAMS_PATH.read_bytes()).hexdigest()


def load_library_frame() -> tuple:
    """(frame, sha256) of the frozen board_v2 library snapshot. The T1 cron's schedule cache has no closing lines and the NFL_EVENTS store is
    not on the box, so the comparator reads this committed file (built by scripts/nfl_build_board_library.py)."""
    raw = LIBRARY_CSV.read_bytes()  # ledger-read-ok: committed 140 kB snapshot, not a ledger
    return pd.read_csv(LIBRARY_CSV), hashlib.sha256(raw).hexdigest()  # ledger-read-ok: committed 140 kB snapshot, not a ledger


def rss_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss      # bytes on macOS, KiB on Linux
    return r / 1e6 if sys.platform == "darwin" else r / 1024.0


# ---------------------------------------------------------------- the market's own lines, from the ladder
def _mid(m: dict) -> Optional[float]:
    bid, ask = _f(m.get("yes_bid_dollars")), _f(m.get("yes_ask_dollars"))
    if bid is None or ask is None or bid <= 0 or ask >= 1 or ask < bid or (ask - bid) / 2.0 > MAX_HALF_SPREAD:
        return None
    return (bid + ask) / 2.0


def ladder_median(points: list) -> tuple[Optional[float], dict]:
    """points = [(x, G)], G = P(X > x) at half-integer x, G falling in x. -> (x where the interpolated G crosses 0.5, meta).

    Same reading as ``board_v2._median_gap`` (G linear between half-integers). None, with a reason in meta, when no pair of
    points straddles 0.5 or the straddling pair is more than MAX_GAP apart. Never extrapolates."""
    d: dict = {}
    for x, g in points:
        d.setdefault(round(float(x), 6), []).append(float(g))
    xs = sorted(d)
    gs = [float(np.mean(d[x])) for x in xs]
    meta = {"n_points": len(xs), "x_min": xs[0] if xs else None, "x_max": xs[-1] if xs else None,
            "nonmonotone": any(gs[i + 1] > gs[i] + 1e-9 for i in range(len(gs) - 1))}
    for i in range(len(xs) - 1):
        g0, g1 = gs[i], gs[i + 1]
        if g0 >= 0.5 >= g1 and g0 > g1:
            if xs[i + 1] - xs[i] > MAX_GAP:
                return None, {**meta, "reason": "ladder_gap"}
            return xs[i] + (g0 - 0.5) / (g0 - g1) * (xs[i + 1] - xs[i]), meta
    return None, {**meta, "reason": "no_straddle"}


def game_ladders(markets_by_series: dict) -> dict:
    """{(game_date, away, home): {'spread': [(x, P(home margin > x))], 'total': [(x, P(total > x))]}} from raw Kalshi market dicts."""
    out: dict = {}
    for series in ("KXNFLSPREAD", "KXNFLTOTAL"):
        for m in markets_by_series.get(series) or []:
            pm = parse_market_ticker(m.get("ticker", ""))
            if pm is None or pm["strike"] is None:
                continue
            fs = _f(m.get("floor_strike"))
            if fs is None or abs(fs - pm["strike"]) > 1e-9:
                continue
            mid = _mid(m)
            if mid is None:
                continue
            g = out.setdefault((pm["game_date"], pm["away"], pm["home"]), {"spread": [], "total": []})
            if pm["market_type"] == "NFL_SPREAD":
                # YES = subject team wins by more than strike.  Home: P(M > s) = mid.  Away: P(M < -s) = mid  =>  P(M > -s) = 1 - mid.
                g["spread"].append((pm["strike"], mid) if pm["subject"] == pm["home"] else (-pm["strike"], 1.0 - mid))
            elif pm["market_type"] == "NFL_GAME_TOTAL":
                g["total"].append((pm["strike"], mid))
    return out


def leg_p(board: Board, ticker: str, kalshi_home: str, kalshi_away: str) -> Optional[float]:
    """P(YES) of one Kalshi game-market ticker on one board (strike N = margin / total / team points >= N)."""
    v = _holds(board, parse_leg(ticker, "yes"), kalshi_home, kalshi_away)
    return None if v is None else float(board.p @ v.astype(float))


# ---------------------------------------------------------------- per-game inputs and prices
@dataclass
class GameState:
    cond: object
    res: object                 # board_v3.V3Result
    board_v2: Board
    inputs: dict                # everything stamped on the row for this game
    inputs_sha: str


class NFLV3Challenger:
    sport = SPORT

    def __init__(self, library_frame, providers, markets_by_series: dict, *, library_id: str = "injected", n_draws: int = N_DRAWS,
                 seed: int = SEED, budget_s: float = BUDGET_S, clock: Callable[[], float] = time.monotonic) -> None:
        self.frame, self.library_id, self.prov = library_frame, library_id, providers
        self.ladders = game_ladders(markets_by_series)
        self.n, self.seed, self.budget_s, self.clock = n_draws, seed, budget_s, clock
        self._t0 = clock()
        self._libs: dict = {}
        self._games: dict = {}          # key -> GameState | reason str
        self._extra: dict = {}          # market_ticker -> row fields
        self._shift: dict = {}          # market_ticker -> clamp(p_yes) - clamp(p_yes_v3_neutral); NOT on the row (W148.3 carry file only)
        self.skips: Counter = Counter()
        self.sha = params_sha256()
        self.model_id = f"nfl_board_v3@{self.sha[:12]}"

    # -- helpers
    def _lib(self, season: int) -> Library:
        if season not in self._libs:
            self._libs[season] = build_library(self.frame, before_season=season)
        return self._libs[season]

    def _weather(self, row: dict) -> tuple[WeatherContext, Optional[str], dict]:
        """(context, issued_utc, status). A missing or refused forecast runs weather-neutral and says so."""
        try:
            ctx, issued = self.prov.weather(row)
        except Exception as e:  # noqa: BLE001 - weather is one input; the row records why it was not used
            return WeatherContext("none"), None, {"used": False, "status": f"error:{type(e).__name__}"}
        if ctx.source == "none":
            return ctx, issued, {"used": False, "status": "no_forecast"}
        try:
            b3.exposures(ctx, b3.params()["kappa"])
        except ValueError as e:
            return WeatherContext("none", ctx.roof), issued, {"used": False, "status": f"refused:{e}"}
        return ctx, issued, {"used": True, "status": "forecast"}

    def warm(self, event_tickers, now: datetime) -> int:
        """Capture the weather forecast for each game BEFORE the row timestamp is taken, so no input post-dates its row."""
        seen, n = set(), 0
        for ev in event_tickers:
            pe = parse_event_ticker(ev)
            if pe is None or pe[1:] in seen:
                continue
            seen.add(pe[1:])
            try:
                self.prov.weather({"event_ticker": ev, "ts_utc": now.isoformat()})
                n += 1
            except Exception:  # noqa: BLE001 - the pricing pass records the same failure per game
                pass
        return n

    def _build(self, key: tuple, p: dict, as_of: datetime):
        lad = self.ladders.get(key)
        if lad is None:
            return "no_ladder"
        line, mspread = ladder_median(lad["spread"])
        total, mtotal = ladder_median(lad["total"])
        if line is None:
            return f"spread_{mspread.get('reason', 'no_line')}"
        if total is None:
            return f"total_{mtotal.get('reason', 'no_line')}"
        row = {"event_ticker": p["event_ticker"], "ts_utc": as_of.isoformat()}
        try:
            g = self.prov.game(row)
        except ValueError:
            return "game_not_in_snapshot"
        season, week = int(g["season"]), int(g["week"])
        try:
            lib = self._lib(season)
        except Exception:  # noqa: BLE001
            return "library_unavailable"
        if len(lib) < 200:
            return "library_too_small"
        ctx, issued, wstat = self._weather(row)
        h, a = p["home"], p["away"]
        book = self.prov.book
        cross = lambda off, dfn: b3.SideCross(*(float(book.cross(season, week, off, dfn, m)) for m in ("pass", "rush", "pressure")))  # noqa: E731
        ch, ca = cross(h, a), cross(a, h)
        _, _, through = self.prov.terms(row)
        tg = self.prov.tg
        in_season = tg[(tg.season == season) & (tg.week < week)]
        last_wk = int(in_season.week.max()) if len(in_season) else 0
        cond = b3.GameConditions(ctx, ch, ca)
        board2 = price_board(lib, line, total)
        res = b3.price_board_v3(cond, line, total, n=self.n, seed=self.seed)
        wex = b3.exposures(ctx, b3.params()["kappa"], cond.min_lead_h)
        sl, st = self.prov.lines(row)
        inputs = {
            "main_spread_home": round(line, 4), "main_total": round(total, 4), "line_source": "kalshi_ladder_mid_interp",
            "ladder": {"spread": mspread, "total": mtotal}, "schedule_spread_line": sl, "schedule_total_line": st,
            "weather": {**wstat, "source": ctx.source, "roof": ctx.roof, "issued_utc": issued, "lead_h": ctx.lead_h,
                        "temp_f": ctx.temp_f, "wind_mph": ctx.wind_mph, "precip_mm": ctx.precip_mm,
                        "exposure_wind": round(wex[0], 4), "exposure_cold": round(wex[1], 4), "exposure_precip": round(wex[2], 4)},
            "matchup": {"home_off": asdict(ch), "away_off": asdict(ca),
                        "data_through_utc": through, "game_week": week, "last_week_in_book": last_wk,
                        "book_id": getattr(self.prov, "book_id", "live_snapshot"),
                        "weeks_missing": max(week - 1 - last_wk, 0)},
            "sim": {"n_draws": self.n, "seed": self.seed, "d_total": round(res.d_total, 4), "d_margin": round(res.d_margin, 4),
                    "anchor_a": round(res.a, 6), "anchor_b": round(res.b, 6), "ess_v2": round(float(board2.ess), 2)},
            "library": {"before_season": season, "n_games": len(lib), "snapshot_sha256": self.library_id},
            "params_sha256": self.sha, "kappa": b3.params()["kappa"],
        }
        return GameState(cond, res, board2, inputs, _sha(inputs))

    def _game(self, key: tuple, p: dict, as_of: datetime):
        if key in self._games:
            return self._games[key]
        if self.clock() - self._t0 > self.budget_s:
            return "time_budget"            # not cached: a slower game may still be counted once, the rest stay skipped
        try:
            gs = self._build(key, p, as_of)
        except Exception as e:  # noqa: BLE001 - one bad game never stops the slate
            gs = f"error:{type(e).__name__}"
        self._games[key] = gs
        return gs

    def _skip(self, reason: str):
        self.skips[reason] += 1
        return None

    # -- the PregameForecaster surface
    def forecast(self, market_ticker: str, as_of_utc: datetime) -> Optional[PregameForecast]:
        p = parse_market_ticker(market_ticker)
        if p is None or p["market_type"] not in _PRICED_TYPES:
            return self._skip("unparsed_ticker")
        key = (p["game_date"], p["away"], p["home"])
        gs = self._game(key, p, as_of_utc)
        if isinstance(gs, str):
            return self._skip(gs)
        kh, ka = _TO_KALSHI.get(p["home"], p["home"]), _TO_KALSHI.get(p["away"], p["away"])
        pc = leg_p(gs.res.board, market_ticker, kh, ka)
        pn = leg_p(gs.res.neutral_board, market_ticker, kh, ka)
        p2 = leg_p(gs.board_v2, market_ticker, kh, ka)
        if pc is None or pn is None or p2 is None:
            return self._skip("leg_unpriced")
        clamp = lambda x: min(max(x, 1e-4), 1 - 1e-4)  # noqa: E731
        self._shift[market_ticker] = clamp(pc) - clamp(pn)
        self._extra[market_ticker] = {
            "p_yes_v3_neutral": clamp(pn), "p_yes_board_v2": clamp(p2), "v3_inputs": gs.inputs,
            "ml_tie_rule_unverified": p["market_type"] == "NFL_MONEYLINE"}
        return PregameForecast(SPORT, p["market_type"], p["event_ticker"], market_ticker, clamp(pc), as_of_utc,
                               self.model_id, self.sha, gs.inputs_sha)

    def row_extra_for(self, market_ticker: str) -> dict:
        return self._extra.get(market_ticker, {})


# ---------------------------------------------------------------- the stage the T1 run calls
def append_attempt(ledger_dir: Path, rec: dict) -> None:
    """One line per stage run. Creating the directory here is what arms the silent-arm probe's ledger glob."""
    d = Path(ledger_dir)
    d.mkdir(parents=True, exist_ok=True)
    with (d / ATTEMPTS_FILE).open("a") as fh:
        fh.write(json.dumps(rec, sort_keys=True, default=str) + "\n")


def run_stage(*, list_markets, cells: list, kickoff_for, providers, ledger_dir: Path, run_id: str, code_sha: str,
              raw_filter=None, now_fn: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
              n_draws: int = N_DRAWS, budget_s: float = BUDGET_S, run_once=None, library=None) -> dict:
    """T1 only. Fresh list reads (so quotes are as old as this stage, not the frozen run), the ladders, weather warmed before the
    row timestamp, then one ``run_once`` into the challenger's own ledger dir. Returns the attempt record it also appends."""
    if run_once is None:
        from prediction_market_bot.pregame_shadow.runner import run_once as _ro
        run_once = _ro
    t0 = time.monotonic()
    ledger_dir = Path(ledger_dir)
    ledger_dir.mkdir(parents=True, exist_ok=True)
    lists, list_failed = {}, []
    for series in dict.fromkeys(s for _, s in cells):
        ok, raw = list_markets(series)
        lists[series] = raw if ok else []
        if not ok:
            list_failed.append(series)
    frame, lib_id = library if library is not None else load_library_frame()
    fc = NFLV3Challenger(frame, providers, lists, library_id=lib_id, n_draws=n_draws, budget_s=budget_s)
    now0 = now_fn()
    in_window = []
    for raw in lists.values():
        for m in raw:
            ev = m.get("event_ticker", "")
            ko = kickoff_for(ev) if ev else None
            if ko is not None and band_for_horizon((ko[0] - now0).total_seconds() / 3600.0) == "T1":
                in_window.append(ev)
    warmed = fc.warm(in_window, now0)
    now_v3 = now_fn()                       # after the captures: every input is older than the row timestamp
    res = run_once(forecaster=fc, cells=cells, list_markets=lambda s: (True, lists.get(s, [])), kickoff_for=kickoff_for,
                   ledger_dir=ledger_dir, run_id=run_id, now_utc=now_v3, code_sha=code_sha, raw_filter=raw_filter,
                   only_bands={"T1"}, row_extra_for=fc.row_extra_for)
    rec = {"run_id": run_id, "ts_utc": now_v3.isoformat(), "flag": "on", "games_in_window": len({parse_event_ticker(e)[1:] for e in in_window if parse_event_ticker(e)}),
           "weather_warmed": warmed, "games_priced": sum(1 for g in fc._games.values() if isinstance(g, GameState)),
           "written": res["written"], "skipped": res["skipped"], "challenger_skips": dict(fc.skips), "list_failed": list_failed,
           "n_draws": n_draws, "elapsed_s": round(time.monotonic() - t0, 1), "peak_rss_mb": round(rss_mb(), 1),
           "params_sha256": fc.sha, "error": None}
    from prediction_market_bot.decision_trees import nfl_v3_splits as v3s
    if v3s.v3_splits_on():                  # W148.3: PM_NFL_V3_SPLITS (OFF): the carry file the router row reads; never touches the ledger rows
        rec["carry"] = v3s.write_carry(ledger_dir, {v3s.game_key(*k): g.inputs for k, g in fc._games.items() if isinstance(g, GameState)},
                                       fc._shift, now_v3)
    append_attempt(ledger_dir, rec)
    return rec
