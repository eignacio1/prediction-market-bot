"""The time each horizon has, the depth that fits in it and the oldest facts it accepts (block W190.3; SPEC and measurements in
12_EXPLORATORY/board_clock_190/). ``plan(row, ctx)`` is asked before the game is. It drops no string: a short budget lowers the depth, and the
age limit retires only our game's answer (the frame does that), never the line or its other arms.

Every number below is measured and names its file, except ``act_in_s`` of the short bands, which is the declared ``execution_sla_s``."""
from __future__ import annotations

from bisect import bisect_right
from datetime import datetime, timezone
from typing import Any, Mapping, Optional

from prediction_market_bot.execution_bands import BAND_CONFIGS

# Pre-game: the closest to the start each band reaches (pregame_shadow/bands.py: T1 12-48h, T2 4-8h, T3 0.25-1h).
ACT_IN_S = {"T1": 43200, "T2": 14400, "T3": 900}

# Part 1 to 2, news to our file, seconds at the slow tenth (chain.json, 12-30): NBA report slot to capture (n 154), NFL inactives (n 58) and NHL
# goalie confirmed (n 408) to our first Muse snapshot, which includes how often Muse is run. In game: NFL play to state fetched (n 158590) plus
# state to quote 11.8; NHL plays carry no time of their own.
REACH_P90_S = {("nba", False): 37092.0, ("nfl", False): 26931.0, ("nhl", False): 28469.0, ("nfl", True): 144.4}
# Part 3, waiting for the job that makes the game again (RUNTIME_REGISTRY.toml, 12-30): run_board_engines 07:05, 11:00, 14:30Z, longest gap
# 16h35m; the NBA late re-price is every 15 min 17:00-03:59Z. The NHL one is not installed. In game: the in-play jobs run every 2 min.
GAP_S = {("nba", False): 59700.0, ("nfl", False): 59700.0, ("nhl", False): 59700.0, ("nfl", True): 120.0, ("nhl", True): 120.0}
NBA_LATE_GAP_S = 900.0                                   # NBA T2 and T3 fall inside the late re-price's hours
# Parts 3 and 4, our own compute on a Mac, seconds at the slow tenth, the worse of two passes (make_time.json; answer_time.json: ``first`` loads
# the saved game, ``row`` is a later line). NFL "make" is one made-up game.
MAKE_S = {"nba": 0.048, "nfl": 4.5, "nhl": 0.020}
FIRST_S = {"nba": 0.022, "nfl": 0.170, "nhl": 0.0052}
ROW_S = {"nba": 0.00064, "nfl": 0.00115, "nhl": 0.00079}
# Part 5, pre-game answer to demo order logged, slow tenth (chain.json: orders before 12-17 only; NFL n 14).
ORDER_P90_S = {"nba": 6867.0, "nfl": 375.0, "nhl": 47217.0}

# Hours a price stays good, "sport|market|band" (quotes.json through limits.py, Kalshi game lines Dec 20-29): the longest measured age with
# under 25% of lines moved 3c or more at every age up to it. 24 is the longest age measured. "all" = the sport's game lines together.
# NFL T3 has no days in that window: it keeps 189.1's 12 h (worst sport, path_lines_189/age.py).
AGE_H = {
    "nba|all": (9, 12, 12), "nba|moneyline": (6, 9, 6), "nba|spread": (9, 12, 12), "nba|game_total": (12, 12, 9), "nba|team_total": (9, 18, 12),
    "nfl|all": (24, 24, 12), "nfl|moneyline": (24, None, None), "nfl|spread": (24, 24, None), "nfl|game_total": (24, 24, None),
    "nfl|team_total": (24, 24, None),
    "nhl|all": (24, 24, 24), "nhl|moneyline": (24, 24, 24), "nhl|spread": (24, 24, 24), "nhl|game_total": (24, 24, 24), "nhl|team_total": (18, 24, 24),
}
# Waiting: (median hours until the other side came to a resting bid, among those reached within 6h; share reached within 1h). A quote
# reaching the bid is not a fill, so both are the kind end (quotes.json). Per sport's game lines.
WAIT = {"nba": ((3, 0.033), (3, 0.084), (2, 0.105)), "nfl": ((3, 0.011), (None, 0.0), (None, None)), "nhl": ((3, 0.004), (3, 0.037), (3, 0.038))}
PREPARED = {("nfl", "moneyline"), ("nhl", "game_total")}   # in-game markets with a table made ahead (``Table`` below); no job fills or reads it yet
_BAND = {"T1": 0, "T2": 1, "T3": 2}


def _names(row: Mapping, ctx: Mapping) -> tuple:
    kind = str(row.get("market_type") or "").lower()
    sport = str(ctx.get("sport") or row.get("sport") or kind.split("_")[0]).lower()
    market = kind.split("_", 1)[1] if kind.startswith(sport + "_") else kind
    return sport, {"puck_line": "spread", "run_line": "spread"}.get(market, market)


def base_limit_h(sport: str, market: str, band: str) -> Optional[float]:
    """The price's own age limit. A market never measured (every player prop) takes its sport's game lines'. None = not measured."""
    i = _BAND.get(band)
    if i is None:
        return None
    got = AGE_H.get(f"{sport}|{market}", (None,) * 3)[i]
    return got if got is not None else AGE_H.get(f"{sport}|all", (None,) * 3)[i]


def _time(x: Any) -> Optional[datetime]:
    try:
        t = datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def age_limit_h(sport: str, market: str, band: str, row: Mapping, ctx: Mapping) -> Optional[float]:
    """The horizon's limit, cut short by the newest dated news about this game (``ctx["news"]``: the facts stage's items, ``at`` or ``as_of``
    or ``ts``): a game made before that news is older than the news is, so it is refused."""
    limit = base_limit_h(sport, market, band)
    now = _time(row.get("ts_utc") or ctx.get("now"))
    if now is None:
        return limit
    news = [t for n in ctx.get("news") or () if isinstance(n, Mapping)
            for t in [_time(n.get("at") or n.get("as_of") or n.get("ts"))] if t is not None and t <= now]
    if not news:
        return limit
    since = (now - max(news)).total_seconds() / 3600
    return since if limit is None else min(limit, since)


def plan(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> dict:
    sport, market = _names(row, ctx)
    band = str(row.get("band"))
    in_game = band not in ACT_IN_S
    config = next((c for b, c in BAND_CONFIGS.items() if b.value == band), None)
    act = ACT_IN_S.get(band) if not in_game else (config.execution_sla_s if config else None)
    limit = age_limit_h(sport, market, band, row, ctx)
    reach = REACH_P90_S.get((sport, in_game))
    gap = NBA_LATE_GAP_S if sport == "nba" and band in ("T2", "T3") else GAP_S.get((sport, in_game))
    make, answer = (0.0 if in_game else MAKE_S.get(sport)), ROW_S.get(sport)
    parts = {"reaches_us": reach, "job_gap": gap, "game_made": make, "tree_answers": answer, "order": None if in_game else ORDER_P90_S.get(sport)}
    known = {k: v for k, v in parts.items() if v is not None}
    missing = [k for k in ("reaches_us", "job_gap", "game_made", "tree_answers") if parts[k] is None]
    chain = sum(known.values())
    served = act is not None and not missing and chain <= act
    why = None
    if not served:
        if act is None:
            why = f"band {band} has no declared time to act"
        elif missing:
            why = (f"{sport} {'in game' if in_game else 'pre-game'}: {', '.join(missing)} not measured"
                   + (f"; the job's {gap:g} s rhythm alone exceeds {act} s" if gap is not None and gap > act else ""))
        else:
            worst = max(known, key=known.get)
            why = f"slow tenth takes {chain / act:.1f}x the {act} s the band has; longest part {worst} {known[worst]:g} s"
    # What is left for our own compute, and the deepest answer that fits in it.
    left = None if act is None else act - sum(v for k, v in known.items() if k not in ("game_made", "tree_answers"))
    if answer is None:
        depth = "market"                                                 # no game answer to give: the string's other arms still stand
    elif left is not None and not in_game and left >= make + FIRST_S.get(sport, answer):
        depth = "full"
    elif in_game and (sport, market) in PREPARED:
        depth = "table"
    else:
        depth = "saved"
    i = _BAND.get(band)
    median_h, hour = WAIT.get(sport, ((None, None),) * 3)[i] if i is not None else (None, None)
    rest = {"needs_h": median_h, "reached_within_1h": hour,
            "fits": None if median_h is None or act is None else median_h * 3600 <= act,
            "outlives_facts": None if median_h is None or limit is None else median_h > limit}
    return {"band": band, "act_in_s": act, "act_in_from": "declared execution_sla_s" if in_game else "pre-game band window",
            "chain_p90_s": round(chain, 4), "parts_p90_s": parts, "served": served, "why_not_served": why,
            "budget_ms": None if left is None else round(max(left, 0.0) * 1000, 1), "depth": depth, "max_age_h": limit,
            "ways": {"take": {"needs_p90_s": None if in_game or parts["order"] is None else round((answer or 0) + parts["order"], 1)}, "rest": rest}}


class Table:
    """Our chance made before it is needed: ``grids[key][i][j]`` at ``xs[i]``, ``ys[j]``, read by straight lines between the knots. Off the
    grid or an unmade key answers None, and the caller takes the full answer."""

    def __init__(self, price, keys, xs, ys=(0.0,)):
        self.xs, self.ys = list(xs), list(ys)
        self.grids = {k: [[price(k, x, y) for y in self.ys] for x in self.xs] for k in keys}

    @staticmethod
    def _spot(knots, v):
        if len(knots) == 1:
            return 0, 0, 0.0
        if v < knots[0] or v > knots[-1]:
            return None
        i = min(bisect_right(knots, v), len(knots) - 1) - 1
        return i, i + 1, (v - knots[i]) / (knots[i + 1] - knots[i])

    def get(self, key, x, y=0.0) -> Optional[float]:
        g, a, b = self.grids.get(key), self._spot(self.xs, x), self._spot(self.ys, y)
        if g is None or a is None or b is None:
            return None
        (i, k, u), (j, m, v) = a, b
        low = g[i][j] + (g[i][m] - g[i][j]) * v
        return low + (g[k][j] + (g[k][m] - g[k][j]) * v - low) * u


# Football: seconds left, close knots where the chance turns fastest.
NFL_SECS = [*range(0, 120, 5), *range(120, 600, 15), *range(600, 3601, 60)]


def nfl_table(pregame_margin: float, sigma2_pm: float) -> Table:
    """The winner of one game. The ball's worth is in points, so it is added to the margin before the lookup (``nfl_x``)."""
    from prediction_market_bot.quant import inplay_nfl as q

    return Table(lambda _, x, secs: q.p_home_win(x, secs, pregame_margin, sigma2_pm), ("moneyline",),
                 [i / 2 for i in range(-80, 81)], NFL_SECS)


def nfl_x(margin: float, secs_left: float, possession: str = "", yards_to_goal: Optional[float] = None, down: int = 0) -> float:
    from prediction_market_bot.quant import inplay_nfl as q

    return margin if secs_left <= 0 else margin + q._poss_sign(possession) * q.drive_ep(yards_to_goal, down)


def nhl_table(lam_h: float, lam_a: float, lines, strengths, goals: int = 8) -> Table:
    """The game total over each line, keyed (line, home goals, away goals, strength) on a half-minute clock."""
    from prediction_market_bot.decision_trees.game_path import inplay

    def price(key, minutes, _):
        line, sh, sa, strength = key
        return inplay.nhl_total_over(lam_h, lam_a, {"minutes_left_reg": minutes, "strength": strength, "score_h": sh, "score_a": sa,
                                                    "period_type": "REG"}, line)

    keys = [(ln, h, a, s) for ln in lines for h in range(goals) for a in range(goals) for s in strengths]
    return Table(price, keys, [i / 2 for i in range(121)])
