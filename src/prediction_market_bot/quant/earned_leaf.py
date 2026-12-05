"""W146.1 (B-185 decay watch, B-186 capacity): what the first LEAF-MAP-FWD leaf that earned its arm gets after its look.

Leaf: ``L|NFL|NFL_SPREAD|T3|4|down`` (NFL spread strikes, band T3, favoured side >= 80c, the YES mid fell >= 0.5c since the ticker's
previous row), arm RIDE (buy the favoured side at the taker touch, held to settlement). First look 2026-12-05T08:50Z:
+0.0750 per contract, 90% game-clustered [+0.0448, +0.1041], p 0.0005, 39 games, 116 rows, BH-rejected.
Pre-registration (committed before the box run): 12_EXPLORATORY/earned_leaf/PREREG_DECAY_WATCH_W146_1.md.

Three pure pieces, no I/O (scripts/earned_leaf_read.py does the streaming):

  watch      a MIRRORED always-valid check that the leaf's net has not faded. evidence/sequential.py's e-process only gathers
             evidence FOR net > 0; fed y' = delta - y it gathers evidence for net < delta, and under H0 (net >= delta) it is a
             non-negative supermartingale (Ville: P(ever >= 1/alpha) <= alpha, any number of looks). Increments are NFL slate weeks cut
             by game start AFTER the look's read time, so no look game is in an increment; the prior is fixed from the look's own
             interval. It never recomputes the frozen look: it only reconciles its baseline against the recorded numbers.
  clv        closing-line value: the side's closing mid minus the price paid, per row (descriptive, never an alarm).
  capacity   dollars per week at the far touch: qualifying games per week x positions per game x far-touch contracts x net per contract,
             a band from the look's lower bound to its mean. Touch size only; deeper ticks are not measurable from shadow rows.

When it applies: a stable weekly slate of qualifying games; rows are paper (1 contract at the taker touch), not fills (GG-527).
When it doesn't: any statement about fills, resting orders, or ticks behind the touch.
"""
from __future__ import annotations

import math
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Dict, Iterable, List, Optional, Tuple

from prediction_market_bot.decision_trees.evidence import model as M
from prediction_market_bot.decision_trees.evidence import sequential as S
from prediction_market_bot.quant import leaf_map_forward as lmf
from prediction_market_bot.quant import retro_route as rr
from prediction_market_bot.timeparse import parse_ts

TEST_ID = "L|NFL|NFL_SPREAD|T3|4|down"
LEAF = TEST_ID[2:]
SPORT, MARKET_TYPE, ARM = "NFL", "NFL_SPREAD", "RIDE"
ALPHA = 0.10                                   # 1/alpha = 10: the alarm level (the same alpha as the look's interval and BH q)
LOOK_CUT = datetime(2026, 12, 5, 8, 50, 0, tzinfo=timezone.utc)   # the look's read time (LOOKS.json scored_at): games before it are the look's
WEEK_ANCHOR = datetime(2026, 12, 2, 12, 0, 0, tzinfo=timezone.utc)  # a Wednesday noon: a slate week runs Wed 12:00Z to the next Wed 12:00Z
MIN_INC_GAMES = 5                              # sequential.py / pipeline.Config.min_inc_games: a shorter increment carries to the next week
VAR_K = 10.0                                   # model.Cluster.var_moderated's prior degrees of freedom (pipeline default)
SEASON_END = datetime(2027, 1, 10, 23, 59, 0, tzinfo=timezone.utc)  # NFL regular season end (scripts/proof_calendar.py, EXP-041 s.4)
Z90 = 1.6449                                   # one-sided 95% = the 90% two-sided interval the look used
WATCHES = {                                    # name -> delta: H0 is net >= delta; the alarm is "net shown below delta"
    "ZERO": 0.0,                               # has the edge reversed?  alarm -> stop rule
    "LOWER_BOUND": 0.0448,                     # has it fallen below the level the size was built on? alarm -> re-size
}
WEEKS_REMAINING_FLOOR = 0.0


class ReconcileError(RuntimeError):
    pass


# ------------------------------------------------------------------ the rows
def leaf_rows(rows: Iterable[dict]) -> List[dict]:
    """Rows (already forward, deduped, with `move`) that sit in the leaf and on which RIDE takes a position."""
    return [r for r in rows if lmf.leaf_id(r) == LEAF and rr.arm_nets(r)[ARM] is not None]


def start(r: dict) -> datetime:
    return parse_ts(r["start_time_utc"])


def ride_net(r: dict) -> float:
    return rr.arm_nets(r)[ARM]


def ride_side(r: dict) -> str:
    return rr.fav_side(r)


def entry_price(r: dict) -> float:
    """What RIDE pays at the taker touch: YES at the ask, NO at 1 - the YES bid."""
    return float(r["yes_ask"]) if ride_side(r) == "YES" else 1.0 - float(r["yes_bid"])


def split_baseline(rows: List[dict], cut: datetime = LOOK_CUT) -> Tuple[List[dict], List[dict]]:
    """(rows of games that started before the look's read time, the rest). The first set is the look's population."""
    base, post = [], []
    for r in rows:
        (base if start(r) < cut else post).append(r)
    return base, post


def baseline_check(base: List[dict], look: dict) -> dict:
    """Does the baseline reproduce the recorded look? Reported, never used to change anything (the look is frozen)."""
    by: Dict[str, List[float]] = defaultdict(list)
    for r in base:
        by[rr.game_id(r)].append(ride_net(r))
    n_rows = sum(len(v) for v in by.values())
    mean = sum(sum(v) for v in by.values()) / n_rows if n_rows else None
    rec = {"games": look.get("games_with_position"), "rows": look.get("rows"), "mean": look.get("mean")}
    got = {"games": len(by), "rows": n_rows, "mean": None if mean is None else round(mean, 4)}
    return {"recorded": rec, "recomputed": got,
            "reconciles": bool(got["games"] == rec["games"] and got["rows"] == rec["rows"] and got["mean"] is not None
                               and abs(got["mean"] - rec["mean"]) <= 0.00015),
            "note": "reported only: the recorded look stands whatever this says (a later look needs a new pre-registration)"}


# ------------------------------------------------------------------ the mirrored e-process
def look_se(look: dict) -> float:
    """Standard error of the look's mean from its 90% interval: (hi - lo) / (2 * 1.6449)."""
    return (float(look["hi90"]) - float(look["lo90"])) / (2.0 * Z90)


def prior(look: dict, delta: float) -> Tuple[float, float]:
    """Prior on theta' = delta - net, N(0, sigma^2) truncated to theta' > 0 (sequential.log_e_increment truncates). sigma is the
    distance the look's mean sits above delta (a fall to delta is one sigma), floored at the look's own standard error. Fixed from
    the look entry only: no later row touches it."""
    sigma = max(float(look["mean"]) - delta, look_se(look))
    return 0.0, sigma * sigma


def week_index(t: datetime) -> int:
    return int(math.floor((t - WEEK_ANCHOR).total_seconds() / (7 * 86400.0)))


def baseline_omega2(base: List[dict]) -> Optional[float]:
    c = M.Cluster.empty()
    for r in base:
        c.add(rr.game_id(r), ride_net(r))
    return M.pooled_omega2([c])


def increments(post: List[dict], omega2: Optional[float], min_games: int = MIN_INC_GAMES) -> Tuple[List[dict], dict]:
    """Slate-week increments of post-cut rows. A week with fewer than `min_games` games carries into the next one (its rows join
    the next increment); a trailing short increment is pending and scores nothing. -> (scored increments, pending summary).
    Each: {weeks, games, rows, mean, var} with var the moderated game-clustered variance of the row-pooled mean."""
    by_week: Dict[int, List[dict]] = defaultdict(list)
    for r in post:
        by_week[week_index(start(r))].append(r)
    out, carry, label = [], M.Cluster.empty(), []
    for w in sorted(by_week):
        for r in by_week[w]:
            carry.add(rr.game_id(r), ride_net(r))
        label.append(w)
        if carry.games >= min_games:
            v = carry.var_moderated(omega2, VAR_K)
            if v is not None and v > 0:
                out.append({"weeks": [label[0], label[-1]], "games": carry.games, "rows": carry.rows, "mean": carry.mean, "var": v})
                carry, label = M.Cluster.empty(), []
    pending = {"games": carry.games, "rows": carry.rows, "weeks": [label[0], label[-1]] if label else None}
    return out, pending


def mirrored_log_e(ybar: float, var: float, delta: float, pri: Tuple[float, float]) -> float:
    """log E for one increment testing H0 net >= delta against net < delta: sequential.log_e_increment on y' = delta - y."""
    return S.log_e_increment(delta - ybar, var, pri[0], pri[1])


def watch(post: List[dict], base: List[dict], look: dict, name: str) -> dict:
    """One decay watch (WATCHES[name]) over the post-cut rows. Alarms when the running E reaches 1/ALPHA at any increment."""
    delta = WATCHES[name]
    pri = prior(look, delta)
    incs, pending = increments(post, baseline_omega2(base))
    tot, path = 0.0, []
    for i in incs:
        tot += mirrored_log_e(i["mean"], i["var"], delta, pri)
        path.append({"weeks": i["weeks"], "games": i["games"], "rows": i["rows"], "mean": round(i["mean"], 4), "se": round(math.sqrt(i["var"]), 4),
                     "log_e": round(tot, 4), "E": round(math.exp(min(tot, 50.0)), 4)})
    need = math.log(1.0 / ALPHA)
    alarmed = bool(path) and max(p["log_e"] for p in path) >= need
    return {"name": name, "delta": delta, "prior_sd": round(math.sqrt(pri[1]), 4), "alarm_at_E": 1.0 / ALPHA, "alarmed": alarmed,
            "increments": path, "pending": pending, "log_e": round(tot, 4), "E": round(math.exp(min(tot, 50.0)), 4),
            "reading": ("ALARM: net shown below %+.4f (always-valid, alpha %.2f)" % (delta, ALPHA)) if alarmed else
                       "no alarm (E below %d): this is 'not shown to have faded', never 'confirmed'" % round(1.0 / ALPHA)}


def power(look: dict, name: str, games_per_week: float, weeks: int, true_net: float) -> Optional[int]:
    """Weeks until the watch's expected path crosses 1/ALPHA if every week's mean equals `true_net` and carries `games_per_week`
    games at the per-game variance implied by the look (se_look^2 x 39 games / rows-per-game). A deterministic what-if (power
    calendar style), not a forecast. None when it never crosses inside `weeks`."""
    delta = WATCHES[name]
    pri = prior(look, delta)
    games = float(look["games_with_position"])
    var_game = look_se(look) ** 2 * games       # variance of one game's mean
    tot, pend = 0.0, 0.0
    need = math.log(1.0 / ALPHA)
    for w in range(1, weeks + 1):
        pend += games_per_week
        if pend < MIN_INC_GAMES:
            continue
        tot += mirrored_log_e(true_net, var_game / pend, delta, pri)
        pend = 0.0
        if tot >= need:
            return w
    return None


Z_POWER80 = 0.8416


def judged_games(look: dict, net: Optional[float] = None) -> int:
    """Games with a fill needed for the 90% game-clustered lower bound to clear 0 with 80% power when the true net per contract is
    `net` (default: the look's own lower bound): n = ((1.6449 + 0.8416) x sd_game / net)^2, sd_game = se_look x sqrt(look games).
    Variance from the look; the qualification draft re-derives it from the realised sd of its first 15 games (never from a mean)."""
    net = float(look["lo90"]) if net is None else float(net)
    sd_game = look_se(look) * math.sqrt(float(look["games_with_position"]))
    return int(math.ceil(((Z90 + Z_POWER80) * sd_game / net) ** 2))


# ------------------------------------------------------------------ closing-line value
def closing_map(rows: Iterable[dict]) -> Dict[str, Tuple[str, float]]:
    """ticker -> (ts_utc, mid) of its LAST shadow row. `rows` = every forward row of the family (any leaf): the close is the ticker's last."""
    last: Dict[str, Tuple[str, float]] = {}
    for r in rows:
        k = r["market_ticker"]
        if k not in last or r["ts_utc"] > last[k][0]:
            last[k] = (r["ts_utc"], float(r["mid"]))
    return last


def clv_rows(closing: Dict[str, Tuple[str, float]], leaf: List[dict]) -> Tuple[List[dict], int]:
    """Per leaf row with a later pre-start row on the same ticker: closing side mid minus the taker price paid (clv_ask) and minus the
    side's mid at entry (clv_mid). -> (rows with game, clv_ask, clv_mid; count of leaf rows that are their ticker's last row, which score
    nothing). The close is the last row the shadow runner logged, so it is as late as the runner's last poll before the start."""
    out, none = [], 0
    for r in leaf:
        c = closing.get(r["market_ticker"])
        if c is None or c[0] <= r["ts_utc"]:
            none += 1
            continue
        yes = ride_side(r) == "YES"
        close_side = c[1] if yes else 1.0 - c[1]
        enter_mid = float(r["mid"]) if yes else 1.0 - float(r["mid"])
        out.append({"game": rr.game_id(r), "clv_ask": close_side - entry_price(r), "clv_mid": close_side - enter_mid})
    return out, none


def clv_summary(items: List[dict], key: str) -> dict:
    by: Dict[str, List[float]] = defaultdict(list)
    for i in items:
        by[i["game"]].append(i[key])
    if not by:
        return {"rows": 0, "games": 0}
    mean, lo, hi, _ = rr.boot_ci(by, n=lmf.BOOT_N, seed=lmf.BOOT_SEED, alpha=lmf.ALPHA)
    vals = [x for v in by.values() for x in v]
    return {"rows": len(vals), "games": len(by), "mean": round(mean, 4), "lo90": round(lo, 4), "hi90": round(hi, 4),
            "share_positive": round(sum(1 for x in vals if x > 0) / len(vals), 3)}


# ------------------------------------------------------------------ capacity
def far_touch_size(r: dict) -> Optional[float]:
    """Contracts a taker meets at the far touch: buying YES lifts the YES ask (its size); buying NO hits the YES bid (its size)."""
    v = r.get("book_yes_ask_size") if ride_side(r) == "YES" else r.get("book_yes_bid_size")
    try:
        return None if v is None else float(v)
    except (TypeError, ValueError):
        return None


def positions(rows: List[dict]) -> List[dict]:
    """One position per ticker (the first qualifying row by time): the position gate takes one per market."""
    first: Dict[str, dict] = {}
    for r in sorted(rows, key=lambda r: r["ts_utc"]):
        first.setdefault(r["market_ticker"], r)
    return list(first.values())


def pct(v: List[float], q: float) -> Optional[float]:
    if not v:
        return None
    s = sorted(v)
    i = (len(s) - 1) * q
    lo = int(i)
    hi = min(lo + 1, len(s) - 1)
    return round(s[lo] + (s[hi] - s[lo]) * (i - lo), 2)


def capacity(rows: List[dict], look: dict, now: datetime, season_end: datetime = SEASON_END) -> dict:
    """Dollars per week at the far touch, as a band from the look's lower bound to its mean.
         $/week = games_per_week x positions_per_game x contracts_per_position x net_per_contract
    games_per_week: qualifying games (>= 1 leaf row) over the span first to last qualifying start, at least one week.
    contracts_per_position: the far-touch size on each position's first row (median; p25 beside it as the careful number).
    weeks_remaining: now to the regular season's end. Positions in one game are one exposure (same-game correlation is not modelled)."""
    pos = positions(rows)
    games = {rr.game_id(r) for r in rows}
    if not rows or not games:
        return {"applies": False, "why": "no leaf rows"}
    starts = sorted(start(r) for r in rows)
    weeks_span = max((starts[-1] - starts[0]).total_seconds() / (7 * 86400.0), 1.0)
    gpw = len(games) / weeks_span
    ppg = len(pos) / len(games)
    sizes = [s for s in (far_touch_size(r) for r in pos) if s is not None]
    n_lo, n_hi = float(look["lo90"]), float(look["mean"])
    weeks_left = max((season_end - now).total_seconds() / (7 * 86400.0), 0.0)
    out = {"applies": True, "formula": "$/week = games_per_week x positions_per_game x contracts_per_position x net_per_contract",
           "games": len(games), "positions": len(pos), "weeks_span": round(weeks_span, 2), "games_per_week": round(gpw, 2),
           "positions_per_game": round(ppg, 2), "weeks_remaining_regular_season": round(weeks_left, 2),
           "far_touch_contracts": {"positions_with_size": len(sizes), "p25": pct(sizes, .25), "median": pct(sizes, .5), "p75": pct(sizes, .75)},
           "net_per_contract": {"lower_bound": n_lo, "mean": n_hi, "source": "LEAF_MAP_FORWARD_LOOKS.json (the frozen look, a taker paper number)"}}
    for label, size in (("median_size", pct(sizes, .5)), ("p25_size", pct(sizes, .25))):
        if size is None:
            out[label] = None
            continue
        per_week_c = gpw * ppg * size                     # contracts per week
        out[label] = {"contracts_per_week": round(per_week_c, 1),
                      "usd_per_week": [round(per_week_c * n_lo, 2), round(per_week_c * n_hi, 2)],
                      "usd_regular_season_remaining": [round(per_week_c * n_lo * weeks_left, 2), round(per_week_c * n_hi * weeks_left, 2)]}
    out["limits"] = ["touch size only: ticks behind the touch are not in shadow rows and would be paid for with a worse price",
                     "paper, taker price: resting (RIDE never crosses today) fills a fraction of this and is adversely selected",
                     "regular season only: the playoffs add a few games and are not counted",
                     "one slate rate for the remaining weeks (the late season has no byes, so this is on the careful side)"]
    return out
