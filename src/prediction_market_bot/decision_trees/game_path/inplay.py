"""Bets during a game (block 189.3, SPEC ``12_EXPLORATORY/path_inplay_189/SPEC.md``): the shared saved game played on from the score and clock.

The in-game maths is the frozen one (``quant/inplay_nfl``, ``quant/inplay_nhl``, imported, never edited). Only its STARTING numbers change:
  football  our pre-game margin M*, solved so the kickoff winner price equals the saved game's (re-centred on our margin) winner price
  hockey    goal rates (lam_h, lam_a), solved so the puck-drop price equals the saved game's winner and over 5.5
Solved once a saved game and kept in a small file beside it (``_inplay_start/``), because each in-game pass is a new process. No order reads anything here; every pick is NO_BET.

``ctx``: football gives ``reprice`` (M -> p for this row's market and state, or None); hockey gives ``score_before`` (the score on the
previous pass, or None). ``draws_root`` is for tests and replays.

Football totals are not covered: ``p_total_gt`` takes the pre-game total alone, and nothing in our saved game prices it.

Basketball (block 190.2): the start is the saved game's mean margin and total, and ``nba_engine.rest_of_game.draw_rest`` plays the rest from the score and clock, as many draws as the saved game. Overtime has no price.

``ctx["start"]``, when the facts stage gives one, is used in place of the saved game's own (the game rebuilt after a man went out)."""
from __future__ import annotations

import json
import math
import os
import time
import zlib
from datetime import datetime
from pathlib import Path
from statistics import NormalDist
from typing import Any, Mapping, Optional

import numpy as np

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import price as PR
from prediction_market_bot.board_draws import store
from prediction_market_bot.c3_forecasting import nhl_inplay as NI
from prediction_market_bot.decision_trees import game_path as GP
from prediction_market_bot.decision_trees import line_answers as LA
from prediction_market_bot.nba_engine import rest_of_game as ROG
from prediction_market_bot.pregame_shadow.fees import fee_k007

NFL_CELLS = tuple(f"{m}|{b}" for m in ("nfl_moneyline", "nfl_spread", "nfl_team_total") for b in ("T4NFL-ARITH", "T4NFL-FLOW", "T5"))
NHL_CELLS = tuple(f"{m}|{b}" for m in ("nhl_moneyline", "nhl_puck_line", "nhl_game_total") for b in ("T4NHL-ARITH", "T5"))
NBA_CELLS = tuple(f"{m}|{b}" for m in ("nba_moneyline", "nba_spread", "nba_game_total", "nba_team_total") for b in ("T4-FLOW", "T4-LINEUP", "T4-BOUNDARY"))
COVERS: frozenset = frozenset(NFL_CELLS + NHL_CELLS + NBA_CELLS)
GAME_CLOCK_S = {"nfl": 3600.0, "nhl": 3600.0, "nba": 2880.0}
NFL_SIGMA2_PM = 3.2717          # scripts/run_nfl_inplay_shadow.S2_MARGIN_PM; tests/test_w189_3_path_inplay.py holds the two equal
MAX_QUOTE_GAP_S = 60.0
_N = NormalDist()
_STARTS: dict = {}              # (saved-game file, mtime) -> {"start", "p_home", "model_id", "as_of"} or {"why"}
_REST: list = [None, None]      # the last basketball state drawn: every line of a game asks at one score and clock


def _drop() -> dict:
    return {"minutes_left_reg": 60.0, "strength": "EV", "score_h": 0, "score_a": 0, "period_type": "REG"}


def nhl_total_over(lam_h: float, lam_a: float, state: Mapping[str, Any], line: float) -> Optional[float]:
    """P(final total > half line) as Kalshi counts it: a game decided in overtime or a shootout adds ONE goal. The frozen price is
    regulation goals only, so the two differ only where the tied regulation total is the integer just under the line."""
    st = NI.price_state(lam_h, lam_a, state)
    if st is None:
        return None
    sh, sa = st["score_h"], st["score_a"]
    p = NI.q.p_total_over(sh, sa, st["minutes_left"], lam_h, lam_a, line, st["strength"], NI.STATES)
    need = math.floor(line)                              # a tie at this regulation total is settled at need + 1 > line
    if need % 2 == 0 and need // 2 >= max(sh, sa):
        rh, ra = NI.q._poisson_pmf(st["L_h"]), NI.q._poisson_pmf(st["L_a"])
        i, j = need // 2 - sh, need // 2 - sa
        if i < len(rh) and j < len(ra):
            p += float(rh[i] * ra[j])
    return min(max(p, NI.EPS), 1 - NI.EPS)


def nhl_price(ticker: str, lam_h: float, lam_a: float, state: Mapping[str, Any]) -> Optional[float]:
    info = NI.parse_ticker(ticker)
    if info is None:
        return None
    if info["series"] == "TOTAL":
        return nhl_total_over(lam_h, lam_a, state, float(info["strike"]))
    got = NI.price_ticker(ticker, lam_h, lam_a, state)
    return None if got is None else got[0]


def _bisect(f, lo: float, hi: float, target: float, n: int = 30) -> float:
    for _ in range(n):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < target else (lo, mid)
    return (lo + hi) / 2


def nhl_start(p_home: float, p_over55: float) -> tuple:
    """(lam_h, lam_a) whose puck-drop price is ``p_home`` to win and ``p_over55`` for a total over 5.5."""
    total, share = 6.0, 0.5
    for _ in range(3):
        total = _bisect(lambda t: nhl_total_over(t * share, t * (1 - share), _drop(), 5.5), 1.0, 14.0, p_over55)
        share = _bisect(lambda s: NI.price_state(total * s, total * (1 - s), _drop())["game_home"], 0.05, 0.95, p_home)
    return total * share, total * (1 - share)


def nfl_start(p_home: float) -> float:
    """The pre-game margin whose kickoff winner price (tie split) is ``p_home``."""
    return _N.inv_cdf(min(max(p_home, 0.001), 0.999)) * math.sqrt(60.0 * NFL_SIGMA2_PM)


def _kept(note: Path, mtime_ns: int) -> Optional[dict]:
    """The numbers an earlier pass solved from this same saved file, or None."""
    try:
        got = json.loads(note.read_text(encoding="utf-8"))  # ledger-read-ok: one game's solved start, a few hundred bytes
        if got.pop("mtime_ns") != mtime_ns:
            return None
        return {**got, "start": tuple(got["start"]) if isinstance(got["start"], list) else got["start"]}
    except (OSError, ValueError, KeyError, AttributeError):
        return None


def _keep(note: Path, mtime_ns: int, got: Mapping[str, Any]) -> None:
    """Write it once and drop notes older than a saved game is kept. A folder that cannot be written costs time only."""
    try:
        note.parent.mkdir(parents=True, exist_ok=True)
        tmp = note.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps({**got, "mtime_ns": mtime_ns}), encoding="utf-8")
        os.replace(tmp, note)
        cut = time.time() - store.RETENTION_DAYS * 86400.0
        for old in note.parent.iterdir():
            if old.stat().st_mtime < cut:
                old.unlink()
    except OSError:
        pass


def start_of(game_key: str, root: Optional[Path] = None) -> dict:
    """The starting numbers from the game's saved draws, solved once per saved file."""
    root = Path(root) if root else LA._default_root(game_key)
    path = Path(store.path_for(str(root), *game_key.split(":", 1)))
    try:
        key = (str(path), path.stat().st_mtime_ns)
    except OSError:
        return {"why": "no saved game"}
    note = root / "_inplay_start" / f"{game_key.replace(':', '_')}.json"
    if key not in _STARTS:
        kept = _kept(note, key[1])
        if kept:
            _STARTS[key] = kept
    if key not in _STARTS:
        d, w, why = LA._game(game_key, root)
        if why:
            _STARTS[key] = {"why": why}
        else:
            w = np.full(d.n, 1.0 / d.n) if w is None else w
            home, away = np.asarray(d.home, int), np.asarray(d.away, int)
            p_home = float(w[home > away].sum() + 0.5 * w[home == away].sum())
            if d.sport == "nba":
                start = (float(w @ (home - away)), float(w @ (home + away)))
            else:
                start = nfl_start(p_home) if d.sport == "nfl" else nhl_start(p_home, float(w[(home + away) >= 6].sum()))
            _STARTS[key] = {"start": start, "p_home": p_home, "model_id": d.model_id, "as_of": str(d.as_of), "n": int(d.n)}
            _keep(note, key[1], _STARTS[key])
        LA._GAMES.clear()                                # only the solved numbers are held: a slate's draws do not fit the box
    return _STARTS[key]


def _epoch(x: Any) -> Optional[float]:
    try:
        return datetime.fromisoformat(str(x).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def quote_age_problem(row: Mapping[str, Any], score_before: Any = None) -> Optional[str]:
    """Why this quote may not carry a lean, or None. A quote older than the last score change is no quote."""
    quoted, seen = _epoch(row.get("quote_fetched_at_utc")), _epoch(row.get("state_fetched_at_utc"))
    if quoted is None or seen is None:
        return "no quote or state time"
    if abs(quoted - seen) > MAX_QUOTE_GAP_S:
        return "quote and score more than 60 s apart"
    played = _epoch(row.get("play_wallclock_utc"))
    if played is not None and quoted < played:
        return "quote is older than the last play"
    if played is None and quoted < seen:                 # quote first: safe only if the score did not move since the last pass
        if score_before is None or tuple(score_before) != (row.get("score_h"), row.get("score_a")):
            return "quote is older than a score that may have changed"
    return None


def nba_price(leg: L.Leg, got: Mapping[str, Any], row: Mapping[str, Any]) -> Optional[float]:
    """Regulation only: from the score and clock, the rest of the game drawn from our saved game's margin and total."""
    h, a, left = row.get("score_h"), row.get("score_a"), row.get("secs_left_reg")
    if h is None or a is None or left is None or not 0 <= float(left) <= GAME_CLOCK_S["nba"] or int(row.get("period") or 1) > 4:
        return None
    state = (leg.game_key, tuple(got["start"]), int(h), int(a), float(left), int(got.get("n") or 20000))
    if _REST[0] != state:
        _REST[1] = ROG.draw_rest(ROG.load_table(), *got["start"], int(h), int(a), float(left), n=state[5], seed=zlib.crc32(leg.game_key.encode()),
                                 game_id=leg.game_key.split(":", 1)[1], as_of=str(got.get("as_of") or ""))
        _REST[0] = state
    return PR.price_leg(_REST[1], leg)["p"]


def made_after_start(row: Mapping[str, Any], as_of: str, game_s: float = 3600.0) -> bool:
    """True when the saved game is later than the latest the game can have started (now less the game clock played)."""
    made, seen = _epoch(as_of), _epoch(row.get("state_fetched_at_utc"))
    left = row.get("secs_left_reg")
    if left is None and row.get("minutes_left_reg") is not None:
        left = 60.0 * float(row["minutes_left_reg"])
    return made is not None and seen is not None and left is not None and made > seen - (game_s - float(left))


def decide(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> Optional[dict]:
    ticker = str(row.get("market_ticker") or "")
    leg = L.parse_ticker(ticker)
    got = {"why": "not a game line"} if not leg.game_key else ctx.get("start") or start_of(leg.game_key, ctx.get("draws_root"))
    p, why = None, got.get("why")
    if not why and made_after_start(row, got["as_of"], GAME_CLOCK_S.get(leg.sport, 3600.0)):
        why = "saved game was made after the game started"
    if not why:
        if leg.sport == "nfl":
            reprice = ctx.get("reprice")
            p = None if reprice is None else reprice(got["start"])
        elif leg.sport == "nba":
            p = nba_price(leg, got, row)
        else:
            state = {k: row.get(k) for k in ("minutes_left_reg", "strength", "score_h", "score_a")}
            p = nhl_price(ticker, *got["start"], {**state, "period_type": "REG"})
        why = None if p is not None else "the in-game maths does not price this market here"
    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    old = None if p is None else quote_age_problem(row, ctx.get("score_before"))
    if old:
        bid = ask = None
    fees = [float(fee_k007(x)) if x is not None and 0 < x < 1 else 0.0 for x in (ask, None if bid is None else 1 - bid)]
    answers: dict = {}
    if p is not None:
        answers = {"start": [round(x, 3) for x in np.atleast_1d(got["start"]).tolist()], "pregame_p_home": round(got["p_home"], 4),
                   "quote": old or "ok", "gap": None if row.get("mid") is None else round(p - float(row["mid"]), 4)}
    return {"pick": "NO_BET", "lean": GP.lean(p, bid, ask, *fees), "our_p": None if p is None else round(float(p), 4),
            "no_price": why, "answers": answers, "price_model": got.get("model_id"), "price_as_of": got.get("as_of"), "orders": "off"}
