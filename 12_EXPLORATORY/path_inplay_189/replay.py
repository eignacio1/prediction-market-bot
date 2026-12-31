"""W189.3 replays of past games through the in-game part. No network, no live row, no order.

  prepare  (any python with pyarrow)  event stores -> pickles in --data
  start    20 games a sport: first-minute gap by line, last-minute truth, cells answering, leans moved
  judge    100 games a sport: log loss at five checkpoints, our start against the market-line start
  game     one game a sport, minute by minute
  speed    time and memory one pass adds

Saved games are built here with the box producers' own maths and written under --data (inside 12_EXPLORATORY/, e.g.
path_inplay_189/_data, ignored by git), not the live draws folder."""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import resource
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
for p in ("src", "scripts", "12_EXPLORATORY/nhl_who_plays", "12_EXPLORATORY"):
    sys.path.insert(0, str(ROOT / p))

from _fence import safe_out  # noqa: E402

JUDGE_NFL = ROOT / "12_EXPLORATORY/nfl_rating_180/judge_games.csv"
YARD_NHL = ROOT / "12_EXPLORATORY/nhl_who_plays/yardstick.csv.gz"
BOOK_NHL = ROOT / "12_EXPLORATORY/archive_nhl_xg/priced_games_2025_26.csv.gz"
NHL_CODE = {"NJD": "NJ", "LAK": "LA", "SJS": "SJ", "TBL": "TB"}
MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
PBP_COLS = ["game_id", "play_id", "order_sequence", "qtr", "game_seconds_remaining", "total_home_score", "total_away_score",
            "posteam", "home_team", "down", "ydstogo", "yardline_100"]
EV_COLS = ["game_id", "sort_order", "period", "period_type", "time_in_period_s", "type", "owner_is_home", "home_skaters",
           "away_skaters", "home_goalie", "away_goalie"]
NFL_SPREADS = (2.5, 3.5, 6.5, 7.5, 10.5)
NFL_TEAM_TOTALS = (17.5, 20.5, 23.5, 27.5)
NHL_TOTALS = (4.5, 5.5, 6.5, 7.5)


def prepare(a):
    out = safe_out(a.data)
    out.mkdir(parents=True, exist_ok=True)
    for y in (2024, 2025):
        pd.read_parquet(Path(a.nfl_store) / f"pbp_{y}.parquet", columns=PBP_COLS).to_pickle(safe_out(out / f"nfl_pbp_{y}.pkl"), protocol=4)
        pd.read_parquet(Path(a.nhl_store) / f"events_{y}.parquet", columns=EV_COLS).to_pickle(safe_out(out / f"nhl_events_{y}.pkl"), protocol=4)


# ------------------------------------------------------------------ past games -> states
def nfl_games(season: int, n: int) -> list:
    g = pd.read_csv(JUDGE_NFL)
    g = g[g.season == season].dropna(subset=["margin", "close_margin", "close_total", "y_margin", "y_total"])
    rows = list(g.itertuples())
    return random.Random(189).sample(rows, min(n, len(rows)))


def nhl_games(season: int, n: int) -> list:
    y = pd.read_csv(YARD_NHL)
    rows = list(y[y.season == season].itertuples())
    return random.Random(189).sample(rows, min(n, len(rows)))


class Plays:
    def __init__(self, data: str, season: int):
        d = pd.read_pickle(Path(data) / f"nfl_pbp_{season}.pkl")
        d = d[(d.qtr <= 4)].dropna(subset=["game_seconds_remaining"]).sort_values(["game_id", "order_sequence"])
        self.by = dict(tuple(d.groupby("game_id")))

    def state(self, game_id: str, left: float) -> SimpleNamespace:
        d = self.by[game_id]
        done = d[d.game_seconds_remaining > left] if left > 0 else d
        hs, as_ = (0, 0) if not len(done) else (int(done.total_home_score.iloc[-1]), int(done.total_away_score.iloc[-1]))
        nxt = d[(d.game_seconds_remaining <= left) & d.posteam.notna() & d.down.notna()]
        ball = None if not len(nxt) or left <= 0 or left >= 3600 else nxt.iloc[0]
        return SimpleNamespace(
            home_score=hs, away_score=as_, secs_left_reg=float(left),
            yards_to_endzone=None if ball is None or pd.isna(ball.yardline_100) else int(ball.yardline_100),
            down=0 if ball is None else int(ball.down), distance=0 if ball is None else int(ball.ydstogo or 0),
            possession="" if ball is None else ("home" if ball.posteam == ball.home_team else "away"),
            period=min(4, 1 + int((3600 - left) // 900)), play_id="replay", feed_lag_s=0.0)


class Ice:
    def __init__(self, data: str, season: int):
        from prediction_market_bot.quant import inplay_nhl as q
        self.q = q
        d = pd.read_pickle(Path(data) / f"nhl_events_{season}.pkl")
        d = d[d.period <= 3].sort_values(["game_id", "sort_order"]).copy()
        d["elapsed"] = (d.period - 1) * 1200 + d.time_in_period_s
        self.by = dict(tuple(d.groupby("game_id")))

    def state(self, game_id, left: float) -> dict:
        d = self.by[game_id]
        done = d[d.elapsed <= 3600 - left] if left < 3600 else d[:0]
        goals = done[done["type"] == "goal"]
        sh = int(goals.owner_is_home.astype(bool).sum())
        strength = "EV"
        if len(done) and left > 0:
            last = done.iloc[-1]
            vals = [last.home_skaters, last.away_skaters, last.home_goalie, last.away_goalie]
            if not any(pd.isna(v) for v in vals):
                strength = self.q.classify_state(*(int(v) for v in vals))
        return {"minutes_left_reg": left / 60.0, "strength": strength, "score_h": sh, "score_a": len(goals) - sh}


# ------------------------------------------------------------------ saved games and markets
def kickoff(gameday: str) -> datetime:
    return datetime.fromisoformat(str(gameday) + "T18:00:00+00:00")


def suffix(day: str, away: str, home: str) -> str:
    d = datetime.fromisoformat(str(day))
    return f"{d:%y}{MON[d.month - 1]}{d:%d}{away}{home}"


def nfl_key(r) -> str:
    import run_nfl_inplay_shadow as NFL
    return "nfl:" + suffix(r.gameday, NFL.kcode(r.away_team), NFL.kcode(r.home_team))


def nhl_key(r) -> str:
    return "nhl:" + suffix(r.date, NHL_CODE.get(r.away, r.away), NHL_CODE.get(r.home, r.home))


def save_nfl(r, root: Path, shift: float = 0.0):
    from prediction_market_bot.board_draws import store
    from prediction_market_bot.nfl_engine import board_v3 as B3
    from prediction_market_bot.nfl_engine.draws_adapter import nfl_game_draws
    from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
    key = nfl_key(r)
    d = nfl_game_draws(B3.GameConditions(weather=WeatherContext(source="none")), float(r.close_margin), float(r.close_total),
                       r.home_team, r.away_team, None, key.split(":")[1], kickoff(r.gameday) - timedelta(hours=11),
                       stamps={"game_rating_margin": str(float(r.margin) + shift)})
    store.save(str(root), d)


def save_nhl(r, root: Path, shift: float = 0.0):
    from yardstick import joint
    from prediction_market_bot.board_draws import store
    from prediction_market_bot.board_draws.contract import GameDraws
    key = nhl_key(r)
    p = joint(float(r.lam_h) + shift, float(r.lam_a), float(r.k), float(r.tie_odds))
    g = np.random.default_rng(189)
    cell = g.choice(p.size, 20000, p=p.ravel())
    h, a = np.divmod(cell, p.shape[1])
    tie, ot = h == a, g.random(20000) < float(r.p_ot)
    store.save(str(root), GameDraws(home=h + (tie & ot), away=a + (tie & ~ot), players={}, sport="nhl", game_id=key.split(":")[1],
                                    model_id="nhl_yardstick_replay", as_of=(kickoff(r.date) - timedelta(hours=11)).isoformat(),
                                    inputs_stamp={}, seed=189))


def stamp(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def at(day: str, left: float) -> datetime:
    """A fetch time consistent with the game clock: kickoff plus the clock played."""
    return kickoff(day) + timedelta(seconds=3600 - left + 30)


def quote_around(p: float) -> tuple:
    p = min(max(p, 0.02), 0.98)
    return round(p - 0.01, 4), round(p + 0.01, 4)


def nfl_markets(r):
    """(series, ticker, floor_strike)"""
    import run_nfl_inplay_shadow as NFL
    sfx = nfl_key(r).split(":")[1]
    home, away = NFL.kcode(r.home_team), NFL.kcode(r.away_team)
    for team in (home, away):
        yield "KXNFLGAME", f"KXNFLGAME-{sfx}-{team}", None
        for k in NFL_SPREADS:
            yield "KXNFLSPREAD", f"KXNFLSPREAD-{sfx}-{team}{math.ceil(k)}", k
        for k in NFL_TEAM_TOTALS:
            yield "KXNFLTEAMTOTAL", f"KXNFLTEAMTOTAL-{sfx}-{team}{math.ceil(k)}", k


def nhl_markets(r):
    sfx = nhl_key(r).split(":")[1]
    home, away = NHL_CODE.get(r.home, r.home), NHL_CODE.get(r.away, r.away)
    for team in (home, away):
        yield f"KXNHLGAME-{sfx}-{team}"
        yield f"KXNHLSPREAD-{sfx}-{team}2"
    for k in NHL_TOTALS:
        yield f"KXNHLTOTAL-{sfx}-{math.ceil(k)}"


def nfl_rows(r, st, M_old: float):
    """Rows exactly as the script writes them, plus the pre-game line's (ticker -> series, strike)."""
    import run_nfl_inplay_shadow as NFL
    now = at(r.gameday, st.secs_left_reg)
    st.fetch_time_utc, st.wallclock_utc = stamp(now), stamp(now - timedelta(seconds=1))
    ev = {"id": "replay", "home": r.home_team, "away": r.away_team, "date": kickoff(r.gameday).isoformat()}
    out = []
    for series, ticker, k in nfl_markets(r):
        m = {"ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0], **({} if k is None else {"floor_strike": k})}
        got = NFL.price_market(series, NFL.parse_market(m), st, ev, M_old, float(r.close_total))
        if got is None:
            continue
        bid, ask = quote_around(got[0])
        m["yes_bid_dollars"], m["yes_ask_dollars"] = str(bid), str(ask)
        out += NFL.make_rows(m, series, got[0], got[1], st, ev, M_old, float(r.close_total), {}, "REPLAY",
                             now + timedelta(seconds=2), now, "replay", bands=tuple(NFL.BANDS) + (NFL.T5_BAND,))
    return out


def nhl_rows(r, state: dict, old: tuple):
    import nhl_inplay_shadow as NHL
    from prediction_market_bot.decision_trees.game_path import inplay as IP
    left = state["minutes_left_reg"] * 60
    now = at(r.date, left)
    rows = []
    for ticker in nhl_markets(r):
        info = IP.NI.parse_ticker(ticker)
        price = IP.nhl_price(ticker, *old, {**state, "period_type": "REG"})
        if price is None:
            continue
        bid, ask = quote_around(price)
        rows.append({"market_type": info["market_type"], "band": "T4NHL-ARITH", "market_ticker": ticker, "game_id": str(r.game_id),
                     "period": min(3, 1 + int((3600 - left) // 1200)), "p_yes": price, "yes_bid": bid, "yes_ask": ask, "mid": (bid + ask) / 2,
                     "state_fetched_at_utc": stamp(now), "quote_fetched_at_utc": (now + timedelta(seconds=2)).isoformat(), **state})
    t5 = [NHL.t5_row(x) for x in rows if NHL.in_t5_window(x)]
    prev = {str(r.game_id): {"score_h": state["score_h"], "score_a": state["score_a"]}}
    return NHL.with_ours(rows, prev) + NHL.with_ours(t5, prev)


def nfl_old(r, st, ticker_series, k, ev_home, ev_away, M):
    import run_nfl_inplay_shadow as NFL
    ticker, series = ticker_series
    m = {"ticker": ticker, **({} if k is None else {"floor_strike": k})}
    got = NFL.price_market(series, NFL.parse_market(m), st, {"home": ev_home, "away": ev_away}, M, float(r.close_total))
    return None if got is None else got[0]


def nhl_market_start(r) -> tuple:
    """(lam_h, lam_a) from the sportsbook close: winner, and over / under at its total (pushes set aside)."""
    from prediction_market_bot.decision_trees.game_path import inplay as IP
    line, p_over, p_home = float(r.close_total), float(r.close_over_prob), float(r.close_home_win_prob)

    def over(lh, la):
        up = IP.nhl_total_over(lh, la, IP._drop(), math.floor(line) + 0.5)
        down = 1 - IP.nhl_total_over(lh, la, IP._drop(), math.ceil(line) - 0.5)
        return up / (up + down)

    total, share = 6.0, 0.5
    for _ in range(3):
        total = IP._bisect(lambda t: over(t * share, t * (1 - share)), 1.0, 14.0, p_over)
        share = IP._bisect(lambda s: IP.NI.price_state(total * s, total * (1 - s), IP._drop())["game_home"], 0.05, 0.95, p_home)
    return total * share, total * (1 - share)


# ------------------------------------------------------------------ 20-game check
def pregame(key: str, ticker: str, root: Path) -> float:
    """The saved game's own price for this market (what the pre-game cells read)."""
    from prediction_market_bot.board_draws import legs as L
    from prediction_market_bot.decision_trees import line_answers as LA
    d, w, why = LA._game(key, root)
    assert not why, why
    w = np.full(d.n, 1 / d.n) if w is None else w
    h, a = np.asarray(d.home, int), np.asarray(d.away, int)
    series, sfx = ticker.split("-")[0], ticker.split("-")[2]
    home_side = key.endswith(sfx.rstrip("0123456789"))
    num = sfx.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    margin = (h - a) if home_side else (a - h)
    if series.endswith("GAME"):
        return float(w[margin > 0].sum() + 0.5 * w[margin == 0].sum())
    if series.endswith("SPREAD"):
        k = 1.5 if series.startswith("KXNHL") else float(num) - 0.5
        return float(w[margin > k].sum())
    if series == "KXNHLTOTAL":
        return float(w[(h + a) > float(num) - 0.5].sum())
    return float(w[(h if home_side else a) > float(num) - 0.5].sum())


def truth(ticker: str, home_is: str, hs: int, as_: int) -> float:
    series, sfx = ticker.split("-")[0], ticker.split("-")[2]
    home_side = home_is.endswith(sfx.rstrip("0123456789"))
    num = sfx.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    mg = hs - as_ if home_side else as_ - hs
    if series.endswith("GAME"):
        return 0.5 if mg == 0 else float(mg > 0)
    if series.endswith("SPREAD"):
        return float(mg > (1.5 if series.startswith("KXNHL") else float(num) - 0.5))
    if series == "KXNHLTOTAL":
        tie = hs == as_
        return float(hs + as_ + tie > float(num) - 0.5)
    return float((hs if home_side else as_) > float(num) - 0.5)


def cell(row) -> str:
    return f"{row['market_type'].lower()}|{row['band']}"


def start_check(a):
    import run_nfl_inplay_shadow as NFL
    from prediction_market_bot.decision_trees import game_path as GP
    from prediction_market_bot.decision_trees import line_answers as LA
    from prediction_market_bot.decision_trees.game_path import inplay as IP
    from prediction_market_bot.pregame_shadow.fees import fee_k007
    fee = lambda x: float(fee_k007(x)) if 0 < x < 1 else 0.0
    out = {}
    for sport in a.sport:
        root = Path(a.data) / "draws" / sport
        LA.DRAWS = root
        IP._STARTS.clear()
        games = (nfl_games if sport == "nfl" else nhl_games)(2024, a.n or 20)
        states = (Plays if sport == "nfl" else Ice)(a.data, 2024)
        by_line = {}
        first, last, cells, why, lean = {}, {}, {}, {}, {"rows": 0, "price_3c": 0, "pushed": 0, "with_side": 0}
        for r in games:
            save = save_nfl if sport == "nfl" else save_nhl
            save(r, root)
            key = nfl_key(r) if sport == "nfl" else nhl_key(r)
            for left in (3600, 1800, 180, 0):
                if sport == "nfl":
                    rows = nfl_rows(r, states.state(r.game_id, left), float(r.close_margin))
                else:
                    rows = nhl_rows(r, states.state(r.game_id, left), (3.15, 2.95))
                for row in rows:
                    d = row.get(GP.KEY)
                    if d is None:
                        continue
                    c = cell(row)
                    n = cells.setdefault(c, [0, 0])
                    n[0] += 1
                    if d["our_p"] is None:
                        why[d["no_price"]] = why.get(d["no_price"], 0) + 1
                        continue
                    n[1] += 1
                    series = row["market_ticker"].split("-")[0]
                    if left == 3600:
                        gap = abs(d["our_p"] - pregame(key, row["market_ticker"], root))
                        first.setdefault(series, []).append(gap)
                        num = row["market_ticker"].split("-")[2].lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
                        if row["band"] != "T5" and num:
                            by_line.setdefault(f"{series} {int(num) - 0.5}", []).append(gap)
                    if left == 0:
                        hs, as_ = row["score_h"], row["score_a"]
                        if hs == as_ and series.endswith("GAME"):
                            continue                                    # overtime decides it; the in-game maths stops at 60:00
                        last.setdefault(series, []).append(abs(d["our_p"] - truth(row["market_ticker"], key, hs, as_)))
                    if left in (3600, 1800):
                        bid, ask = row["yes_bid"], row["yes_ask"]
                        fees = (fee(ask), fee(1 - bid))
                        base = d["lean"]["side"]
                        lean["rows"] += 1
                        lean["with_side"] += base is not None
                        lean["price_3c"] += any(GP.lean(min(max(d["our_p"] + s, 0), 1), bid, ask, *fees)["side"] != base
                                                for s in (0.03, -0.03))
            # the game pushed: our margin +3 points (home goals +0.3), same state and quote at half time
            if sport == "nfl":
                st = states.state(r.game_id, 1800)
                before = nfl_rows(r, st, float(r.close_margin))
                save(r, root, shift=3.0)
                after = nfl_rows(r, st, float(r.close_margin))
            else:
                st = states.state(r.game_id, 1800)
                before = nhl_rows(r, st, (3.15, 2.95))
                save(r, root, shift=0.3)
                after = nhl_rows(r, st, (3.15, 2.95))
            save(r, root)
            for x, y in zip(before, after):
                if x.get(GP.KEY) and x[GP.KEY]["our_p"] is not None:
                    lean["pushed_rows"] = lean.get("pushed_rows", 0) + 1
                    lean["pushed"] += x[GP.KEY]["lean"]["side"] != y[GP.KEY]["lean"]["side"]
        bar = lambda s: 0.01 if s.endswith("GAME") else 0.03
        out[sport] = {
            "games": len(games),
            "first_minute_gap": {s: {"n": len(v), "mean": round(float(np.mean(v)), 4), "max": round(float(np.max(v)), 4),
                                     "over_bar": int(sum(x > bar(s) for x in v))} for s, v in sorted(first.items())},
            "first_minute_by_line": {s: [round(float(np.mean(v)), 4), round(float(np.max(v)), 4)] for s, v in sorted(by_line.items())},
            "final": {s: {"n": len(v), "max_gap_to_result": round(float(np.max(v)), 4), "off_by_over_1c": int(sum(x > 0.01 for x in v))}
                      for s, v in sorted(last.items())},
            "cells_rows_priced": {c: v for c, v in sorted(cells.items())},
            "no_price": why, "leans": lean,
        }
    print(json.dumps(out, indent=1))


# ------------------------------------------------------------------ 100-game judge
CHECKS = {"nfl": (("kickoff", 3600), ("end Q1", 2700), ("half", 1800), ("end Q3", 900), ("5:00", 300)),
          "nhl": (("puck drop", 3600), ("end P1", 2400), ("end P2", 1200), ("10:00", 600), ("2:00", 120))}


def ll(p: float, y: int) -> float:
    p = min(max(p, 0.001), 0.999)
    return -math.log(p if y else 1 - p)


def judge(a):
    from prediction_market_bot.decision_trees import line_answers as LA
    from prediction_market_bot.decision_trees.game_path import inplay as IP
    from prediction_market_bot.quant.inference import cluster_bootstrap
    import run_nfl_inplay_shadow as NFL
    q = NFL.q
    for sport in a.sport:
        root = Path(a.data) / "draws" / f"judge_{sport}"
        LA.DRAWS = root
        IP._STARTS.clear()
        games = (nfl_games if sport == "nfl" else nhl_games)(2025, a.n or 100)
        states = (Plays if sport == "nfl" else Ice)(a.data, 2025)
        if sport == "nhl":
            book = pd.read_csv(BOOK_NHL).dropna(subset=["close_home_win_prob", "close_total", "close_over_prob"])
            book = {(x.date_et, x.home, x.away): x for x in book.itertuples()}
            y = pd.read_csv(YARD_NHL)
            pool = [x for x in y[y.season == 2025].itertuples() if (x.date, x.home, x.away) in book]
            games = random.Random(189).sample(pool, min(a.n or 100, len(pool)))
        res: dict = {}
        for r in games:
            (save_nfl if sport == "nfl" else save_nhl)(r, root)
            key = nfl_key(r) if sport == "nfl" else nhl_key(r)
            ours = IP.start_of(key, root)["start"]
            if sport == "nfl":
                mkt = float(r.close_margin)
                line = float(r.close_margin)                       # the closing spread, home-favoured positive
                y_win = None if r.y_margin == 0 else int(r.y_margin > 0)
                y_spread = None if r.y_margin == line else int(r.y_margin > line)
            else:
                b = book[(r.date, r.home, r.away)]
                mkt = nhl_market_start(b)
                line = float(b.close_total)
                tot = r.final_h + r.final_a
                y_win, y_spread = int(r.final_h > r.final_a), None if tot == line else int(tot > line)
            for name, left in CHECKS[sport]:
                st = states.state(r.game_id, left)
                for start, tag in ((ours, "ours"), (mkt, "market")):
                    if sport == "nfl":
                        pw = q.p_home_win(st.home_score - st.away_score, left, start, NFL.S2_MARGIN_PM, st.possession,
                                          st.yards_to_endzone, st.down)
                        ps = q.p_margin_gt(st.home_score - st.away_score, left, start, NFL.S2_MARGIN_PM, line, st.possession,
                                           st.yards_to_endzone, st.down)
                    else:
                        s = {**st, "period_type": "REG"}
                        pw = IP.NI.price_state(*start, s)["game_home"]
                        ps = IP.nhl_total_over(*start, s, math.floor(line) + 0.5)
                    for market, p, y_ in (("winner", pw, y_win), ("spread" if sport == "nfl" else "total", ps, y_spread)):
                        if y_ is not None:
                            res.setdefault((name, market), {}).setdefault(r.game_id, {})[tag] = ll(p, y_)
        print(f"== {sport}: {len(games)} games of 2025; log loss, ours - market-line start (negative = ours better)")
        for name, _ in CHECKS[sport]:
            for market in ("winner", "spread" if sport == "nfl" else "total"):
                g = res[(name, market)]
                o = np.array([v["ours"] for v in g.values()])
                m = np.array([v["market"] for v in g.values()])
                mean, lo, hi = cluster_bootstrap({k: [v["ours"] - v["market"]] for k, v in g.items()}, b=4000, seed=189, alpha=0.10)
                print(f"{name:10s} {market:7s} n={len(g):3d} ours={o.mean():.4f} market={m.mean():.4f} diff={mean:+.4f} 90% [{lo:+.4f}, {hi:+.4f}]")


# ------------------------------------------------------------------ one game, minute by minute
def one_game(a):
    from prediction_market_bot.decision_trees import line_answers as LA
    from prediction_market_bot.decision_trees import game_path as GP
    from prediction_market_bot.decision_trees.game_path import inplay as IP
    for sport in ("nfl", "nhl"):
        root = Path(a.data) / "draws" / f"game_{sport}"
        LA.DRAWS = root
        states = (Plays if sport == "nfl" else Ice)(a.data, 2025)
        if sport == "nfl":
            pool = nfl_games(2025, 100)
            r = max(pool, key=lambda x: abs(x.margin - x.close_margin))
            save, key = save_nfl, nfl_key(r)
            ticker = f"KXNFLGAME-{key[4:]}-" + key.split(":")[1][-len(_nfl_home(r)):]
            better = 3.0 if r.y_margin > r.margin else -3.0
        else:
            book = pd.read_csv(BOOK_NHL).dropna(subset=["close_home_win_prob", "close_total", "close_over_prob"])
            book = {(x.date_et, x.home, x.away): x for x in book.itertuples()}
            y = pd.read_csv(YARD_NHL)
            pool = [x for x in y[y.season == 2025].itertuples() if (x.date, x.home, x.away) in book]
            r = max(random.Random(189).sample(pool, 100), key=lambda x: abs(IP.nhl_total_over(x.lam_h, x.lam_a, IP._drop(), 5.5)
                                                                             - book[(x.date, x.home, x.away)].close_over_prob))
            save, key = save_nhl, nhl_key(r)
            ticker = f"KXNHLGAME-{key[4:]}-{NHL_CODE.get(r.home, r.home)}"
            better = 0.3 if r.final_h > r.final_a else -0.3
        lines = {}
        for tag, shift in (("new", 0.0), ("better", better)):
            IP._STARTS.clear()
            save(r, root, shift=shift)
            old_start = float(r.close_margin) if sport == "nfl" else nhl_market_start(book[(r.date, r.home, r.away)])
            for left in range(3600, -1, -300):
                st = states.state(r.game_id, left)
                rows = nfl_rows(r, st, old_start) if sport == "nfl" else nhl_rows(r, st, old_start)
                row = next(x for x in rows if x["market_ticker"] == ticker and x["band"] != "T5")
                d = row[GP.KEY]
                score = f"{row['score_h']}-{row['score_a']}"
                lines.setdefault(left, {"score": score, "old": row.get("p_yes", row.get("mid")), "start": d["answers"]["start"]})
                lines[left][tag] = (d["our_p"], d["lean"]["side"])
        res = f"home margin {r.y_margin:+.0f}" if sport == "nfl" else f"final {r.final_h}-{r.final_a}"
        print(f"== {sport} {ticker} ({res}); 'better' = our pre-game moved {better:+} toward the result")
        print("minutes left | score h-a | frozen price | ours, lean | with a better pre-game")
        for left, v in lines.items():
            print(f"{left // 60:4d} | {v['score']:5s} | {v['old']:.3f} | {v['new'][0]:.3f} {v['new'][1] or '-':3s} | "
                  f"{v['better'][0]:.3f} {v['better'][1] or '-'}")


def _nfl_home(r) -> str:
    import run_nfl_inplay_shadow as NFL
    return NFL.kcode(r.home_team)


# ------------------------------------------------------------------ cost of a pass
def speed(a):
    from prediction_market_bot.decision_trees import game_path as GP
    from prediction_market_bot.decision_trees import line_answers as LA
    from prediction_market_bot.decision_trees.game_path import inplay as IP
    for sport, n_games in (("nfl", 14), ("nhl", 14)):
        root = Path(a.data) / "draws" / f"speed_{sport}"
        LA.DRAWS = root
        games = (nfl_games if sport == "nfl" else nhl_games)(2024, n_games)
        states = (Plays if sport == "nfl" else Ice)(a.data, 2024)
        for r in games:
            (save_nfl if sport == "nfl" else save_nhl)(r, root)
        sts = [states.state(r.game_id, 1800) for r in games]
        took = {}
        for tag, switch in (("off", "off"), ("first pass", "inplay"), ("later pass", "inplay")):
            os.environ[GP.SWITCH] = switch
            IP._STARTS.clear()                  # each cron pass is a new process
            if tag != "later pass":
                shutil.rmtree(safe_out(root / "_inplay_start"), ignore_errors=True)
            t0, n = time.perf_counter(), 0
            for r, st in zip(games, sts):
                n += len(nfl_rows(r, st, float(r.close_margin)) if sport == "nfl" else nhl_rows(r, st, (3.15, 2.95)))
            took[tag] = time.perf_counter() - t0
        print(f"{sport}: {n_games} live games, {n} rows: " + ", ".join(f"{k} {v:.2f} s" for k, v in took.items()))


def speed_memory(a):
    """Peak resident memory of one process doing one pass, switch off or on (run once each)."""
    from prediction_market_bot.decision_trees import line_answers as LA
    for sport in ("nfl", "nhl"):
        LA.DRAWS = Path(a.data) / "draws" / f"speed_{sport}"
        games = (nfl_games if sport == "nfl" else nhl_games)(2024, 14)
        states = (Plays if sport == "nfl" else Ice)(a.data, 2024)
        for r in games:
            st = states.state(r.game_id, 1800)
            nfl_rows(r, st, float(r.close_margin)) if sport == "nfl" else nhl_rows(r, st, (3.15, 2.95))
    print(f"switch {os.environ.get('PM_GAME_PATH')}: peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20:.1f} MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["prepare", "start", "judge", "game", "speed", "memory"])
    ap.add_argument("--data", required=True)
    ap.add_argument("--nfl-store", default="")
    ap.add_argument("--nhl-store", default="")
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--sport", nargs="+", default=["nfl", "nhl"])
    a = ap.parse_args()
    a.data = str(safe_out(a.data))          # everything written stays under 12_EXPLORATORY/ (CHARTER rule 3)
    if a.what == "prepare":
        return prepare(a)
    if a.what != "memory":
        os.environ["PM_GAME_PATH"] = "inplay"
    {"start": start_check, "judge": judge, "game": one_game, "speed": speed, "memory": speed_memory}[a.what](a)


if __name__ == "__main__":
    main()
