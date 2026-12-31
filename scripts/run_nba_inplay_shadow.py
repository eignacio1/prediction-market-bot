#!/usr/bin/env python3
"""W176.1 / W177.5 (B1H / R1, D4): the NBA in-game recorder. One pass: every open winner, spread and total rung (full game, halves,
quarters) of every NBA game being played gets one row (at most one per minute): game state, the five on the floor, who has left, bid,
ask, the in-game price with and without the floor, the frozen W103.3 price, and the feed delay.

Records only. No order, position, fill, stake or kelly. No pre-registration: these rows judge nothing until one is written.
Source: Kalshi public live data (c1_signal_ingestion/kalshi_live.py), no key. OFF unless PM_NBA_INPLAY=1.

Price: nba_engine/rest_of_game.draw_rest from the pre-game margin and total implied by the last Kalshi mids seen BEFORE the start
(p_base); the same draw with nba_engine/floor_path added when a team's usual rotation is known (p_floor); FLOOR_IN_PRICE picks p_yes, from
the 2025-26 judge (RESULT_W177_5.md). p_w103 is the frozen quant/inplay_nba.py price, imported, never edited. Overtime is p_yes = null.
Lineup rows need the Muse switches (PM_MUSE_SNAPSHOT_VENDOR, family nba:lineups); without them the opening five and the listed outs are
unknown. A team's usual rotation is learned from games this recorder has seen finish; under 3 of them the floor adds nothing.
Kalshi calls are time-budgeted: a game whose feed was not refreshed this pass uses its stored five for 120 s; period series take turns.
Every live game is a row or a counted reason. An unreadable feed is BLIND, an old one STALE; neither is IDLE.

  run_nba_inplay_shadow.py             one pass (cron)
  run_nba_inplay_shadow.py --health    last pass, one line; exit 1 unless OK or IDLE
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import subprocess
import sys
import uuid
import zlib
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.decision_trees import game_path  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import kalshi_live as kx  # noqa: E402
from prediction_market_bot.nba_engine import floor_live as L  # noqa: E402
from prediction_market_bot.nba_engine import floor_path as F  # noqa: E402
from prediction_market_bot.nba_engine import floor_state as FS  # noqa: E402
from prediction_market_bot.nba_engine import rest_of_game as R  # noqa: E402
from prediction_market_bot.quant import inplay_nba as q  # noqa: E402

ENABLE_ENV = "PM_NBA_INPLAY"
OUT = ROOT / "data" / "shadow" / "nba_inplay"
PASS_LOG, STATE_FILE = "pass_log.jsonl", "_state.json"
SERIES = {"KXNBAGAME": "moneyline", "KXNBASPREAD": "spread", "KXNBATOTAL": "game_total"}
PERIOD_SERIES = {f"KXNBA{seg}{kind}": (seg, fam) for seg in ("1H", "2H", "1Q", "2Q", "3Q", "4Q")
                 for kind, fam in (("", "moneyline"), ("SPREAD", "spread"), ("TOTAL", "game_total"))}
BOOK = ROOT / "12_EXPLORATORY" / "nba_floor" / "data" / "book_2026-07-01.json.gz"
FLOOR_IN_PRICE = False             # 2025-26 judge (w177_5_nba_inplay/judge.json): floor failed the SPEC.md pass rule; logged beside as p_floor
TOTAL_IF_UNSEEN = 225.0            # winner / spread only, noted on the row; totals are then null
STATS_DEADLINE_S, PERIOD_DEADLINE_S = 9.0, 12.0     # seconds into the pass after which no more of these calls start
FLOOR_KEEP_S = 120.0
N_DRAWS = 20000
SIGMA2_MARGIN_PM = 4.83            # W103.3
PREGAME_AHEAD_H = 4.0
GAME_S = 4 * 3600                  # a game is "possibly being played" for this long after its start
LINE_REFRESH_S = 1800
IN_PLAY = (0.02, 0.98)             # a rung whose mid is outside this is decided and is counted, not written


def enabled(env=os.environ) -> bool:
    return str(env.get(ENABLE_ENV, "")).strip() == "1"


class Io:
    """Everything from outside; tests and replay swap it."""

    def __init__(self, client: Optional[kx.KalshiLive] = None) -> None:
        self.kl = client or kx.KalshiLive()

    def now(self) -> datetime:
        return datetime.now(timezone.utc)

    def games(self, now: datetime) -> list:
        return self.kl.games("NBA", now, back_h=6, ahead_h=PREGAME_AHEAD_H)

    def live_states(self, games: list) -> tuple[dict, dict]:
        return self.kl.live(games)

    def series(self, series: str) -> list[dict]:
        return self.kl.series_markets(series)

    def stats(self, milestone_id: str) -> dict:
        return self.kl.game_stats(milestone_id)

    def lineups(self, date: str) -> Optional[list]:
        """The date's vendored lineup rows; None while the Muse switches are off."""
        return read_lineups(date)


def read_lineups(date: str, root: Optional[Path] = None) -> Optional[list]:
    """``availability.lineup_rows``, with the player rows' full team names turned into codes first: the shared reader looks the team up as an
    abbreviation and drops every row of Muse's 2026-12-23 file (GG-2176). Rows already in codes pass through, so a fix there changes nothing here."""
    from prediction_market_bot.archive_intake import snapshots as S
    from prediction_market_bot.archive_intake.nba_refs import TEAM_CODE
    from prediction_market_bot.nba_engine.availability import games_from_player_rows
    d = S.vendored_dir("nba", root=root, kind="lineups")
    if d is None:
        return None
    f = d / f"lineups-{date}.jsonl"
    if not f.is_file():
        return []
    with open(f) as fh:
        rows = [json.loads(x) for x in fh if x.strip()]
    return games_from_player_rows([{**r, "team": TEAM_CODE[r["team"]]} if r.get("team") in TEAM_CODE else r for r in rows], date)


def price(series: str, team: str, strike: Optional[float], s: Any, M: float) -> tuple[Optional[float], str]:
    """(p_yes, note) of one rung from the live state and the pre-game home margin M."""
    if series == "KXNBATOTAL":
        return None, "no_frozen_total_variance"
    if s.period > 4:
        return None, "overtime_unpriced"
    if team not in (s.home, s.away):
        return None, "unknown_team"
    x, t, home = s.home_score - s.away_score, s.secs_left_reg / 60.0, team == s.home
    if series == "KXNBAGAME":
        p = q.p_home_win(x, t, M, SIGMA2_MARGIN_PM)
        return (p if home else 1.0 - p), "w103_3"
    if strike is None:
        return None, "no_strike"
    if home:
        return q.p_margin_gt(x, t, M, SIGMA2_MARGIN_PM, strike), "w103_3"
    return 1.0 - q.p_margin_gt(x, t, M, SIGMA2_MARGIN_PM, -strike), "w103_3"


def price_draws(series_segment: str, family: str, team: str, strike: Optional[float], s: Any, d: Any) -> tuple[Optional[float], str]:
    """(p_yes, note) of one rung from drawn scores. Halves and quarters are points in that period; the second half includes overtime."""
    if series_segment == "full":
        h, a = d.home, d.away
    elif series_segment == "2H":
        if "2H" not in d.periods or "1H" not in d.periods:
            return None, "period_in_progress_or_over"
        h, a = d.home - d.periods["1H"][0], d.away - d.periods["1H"][1]
    elif series_segment in d.periods:
        h, a = d.periods[series_segment]
    else:
        return None, "period_in_progress_or_over"
    if family == "game_total":
        return (None, "no_strike") if strike is None else (float(((h + a) > strike).mean()), "rest_of_game")
    if family == "moneyline" and team == "TIE":
        return float((h == a).mean()), "rest_of_game"
    if team not in (s.home, s.away):
        return None, "unknown_team"
    diff = h - a if team == s.home else a - h
    if family == "moneyline":
        return float((diff > 0).mean()), "rest_of_game"
    return (None, "no_strike") if strike is None else (float((diff > strike).mean()), "rest_of_game")


def _digest(payload: dict, g: Any, elapsed: float, now: datetime) -> dict:
    """What a game's feed says about its floor, small enough to keep in the state file."""
    hist, names = L.history(payload, g.home_team_id, g.away_team_id)
    counted, unmatched = L.fouls(payload, set(names))
    return {"at": now.isoformat(), "elapsed": elapsed, "names": names, "fouls": counted, "unmatched": unmatched,
            "hist": {side: [[t, p, sorted(five)] for t, p, five in rows] for side, rows in hist.items()}}


def _starters(snap: Optional[dict], side: str) -> tuple[list, list]:
    if snap is None:
        return [], []
    return ([L.norm_name(n) for n in snap.get(f"{side}_starters", [])],
            [L.norm_name(n) for n in (snap.get("out_list") or {}).get(side, [])])


def floor_of(lineups: dict, book: dict, values: dict, s: Any, feed: Optional[dict], snap: Optional[dict], usual_games: dict,
             total: float, now: datetime) -> tuple[Optional[F.FloorPath], dict]:
    """(the floor's path over the time left, or None when neither team's usual rotation is known; what the row says about the floor)."""
    elapsed = 2880.0 - s.secs_left_reg
    age = None if feed is None else (now - datetime.fromisoformat(feed["at"])).total_seconds()
    fresh = age is not None and age <= FLOOR_KEEP_S
    feed = feed or {"hist": {"home": [], "away": []}, "names": {}, "fouls": {}, "unmatched": 0, "elapsed": elapsed}
    sides, row = {}, {"floor_age_s": None if age is None else round(age, 1), "fouls_unmatched": feed["unmatched"],
                      "floor_book": book["asof"], "lineup_snapshot_utc": None if snap is None else snap["snapshot_at_utc"]}
    for side, team in (("home", s.home), ("away", s.away)):
        opening, listed = _starters(snap, side)
        games = usual_games.get(team, [])
        st = L.side_state(lineups, book, values, team, [(t, p, frozenset(k)) for t, p, k in feed["hist"][side]], L.usual(games),
                          len(games), opening, listed, feed["fouls"], elapsed if fresh else feed["elapsed"], s.period, s.status, fresh)
        sides[side] = st
        row.update({f"floor_{side}": None if st["five"] is None else sorted(feed["names"].get(k, k) for k in st["five"]),
                    f"five_how_{side}": st["how"], f"gone_{side}": st["gone"], f"cut_{side}": st["cut"],
                    f"unknown_{side}": len(st["unknown"]), f"usual_games_{side}": st["games_seen"]})
    row["five_stale"] = any(sides[x]["five"] is None for x in sides)
    if not any(sides[x]["games_seen"] >= L.MIN_GAMES for x in sides):
        return None, row
    path = F.FloorPath(lineups, book["intercept"], total, s.secs_left_reg, s.home_score - s.away_score, sides["home"], sides["away"])
    m, t = path.add(s.secs_left_reg, 0.0)
    row.update(floor_margin_pts=round(m, 3), floor_total_pts=round(t, 3))
    return path, row


def _sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return "unknown"


def _iso(t: Optional[float]) -> Optional[str]:
    return None if t is None else datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def peak_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)


def shared_game(row: dict, s: Any, man_changed: bool) -> dict:
    """The row's sub-band and its decision from the SHARED saved game (block 190.2). A man changed on the floor is T4-LINEUP."""
    band = "T4-BOUNDARY" if s.status == "break" else "T4-LINEUP" if man_changed else "T4-FLOW"
    got = game_path.decide({**row, "market_type": f"nba_{row['market_type']}", "band": band}, {})
    return {"band": band, **got}


def run_pass(root: Path, io: Io, run_id: Optional[str] = None) -> dict:
    now = io.now()
    run_id = run_id or f"NBAIP-{now:%Y%m%dT%H%M}-{uuid.uuid4().hex[:4]}"
    root.mkdir(parents=True, exist_ok=True)
    stp = root / STATE_FILE
    try:
        st = json.loads(stp.read_text()) if stp.exists() else {}   # ledger-read-ok: one small JSON state document, not a ledger
    except Exception:
        st = {}
    lines, codes, minutes = dict(st.get("lines", {})), dict(st.get("codes", {})), dict(st.get("minutes", {}))
    feeds, usual_games, learned = dict(st.get("feeds", {})), dict(st.get("usual", {})), list(st.get("learned", []))
    fives = dict(st.get("fives", {}))
    summary: dict = {"run_id": run_id, "ts_utc": now.isoformat(), "live_games": None, "rows": 0, "skips": {}}

    def skip(k: str, n: int = 1) -> None:
        summary["skips"][k] = summary["skips"].get(k, 0) + n

    def finish(status: str, detail: str) -> dict:
        summary.update(recency=status, recency_detail=detail, peak_rss_mb=peak_mb())
        tmp = stp.with_suffix(".tmp")
        tmp.write_text(json.dumps({**st, "lines": lines, "codes": codes, "minutes": minutes, "feeds": feeds, "usual": usual_games,
                                   "learned": learned[-200:], **({"fives": fives} if "inplay" in game_path.parts_on() else {})}, sort_keys=True))
        os.replace(tmp, stp)
        with (root / PASS_LOG).open("a") as f:
            f.write(json.dumps(summary, sort_keys=True) + "\n")
        return summary

    try:
        found = io.games(now)
    except kx.LiveError as e:
        return finish("BLIND", f"milestones: {e}")
    games = [g for g in found if g.start - timedelta(hours=PREGAME_AHEAD_H) <= now <= g.start + timedelta(seconds=GAME_S)]
    if not games:
        summary["live_games"] = 0
        return finish("IDLE", "no game near")
    states, blind = io.live_states(games)
    markets: dict[str, dict[str, list]] = {}
    for series in SERIES:
        try:
            for m in io.series(series):
                markets.setdefault(series, {}).setdefault(m["event_ticker"], []).append(m)
        except kx.LiveError as e:
            skip(f"markets_{series}_{e.kind}")
    quote_ts = io.now()

    def body(g: Any) -> str:
        return g.event_ticker.split("-", 1)[1]

    def of(series: str, g: Any) -> list:
        return markets.get(series, {}).get(f"{series}-{body(g)}", [])

    def spent() -> float:
        return (io.now() - now).total_seconds()

    lineup_days: dict[str, Optional[list]] = {}

    def snapshot(g: Any, s: Any) -> Optional[dict]:
        try:
            date = datetime.strptime(body(g)[:7], "%y%b%d").strftime("%Y-%m-%d")
            if date not in lineup_days:
                lineup_days[date] = io.lineups(date)
            if lineup_days[date] is None:
                skip("lineups_off")
                return None
            from prediction_market_bot.nba_engine.availability import game_snapshot
            return game_snapshot(lineup_days[date], s.away, s.home, date, now)
        except Exception as e:                      # a bad lineup file costs the starters, never the price
            skip(f"lineups_error_{type(e).__name__}")
            return None

    live, finals, due, sha, rows, stale = [], [], [], _sha(), [], 0
    for g in games:
        if g.milestone_id in blind:
            skip(f"blind_{blind[g.milestone_id]}")
            continue
        s = states.get(g.milestone_id)
        if s is None:
            continue
        hc = codes.get(g.milestone_id)
        if hc is None:
            coded = kx.with_codes(g, [m["ticker"] for m in of("KXNBAGAME", g)])
            if coded is not None:
                hc = codes[g.milestone_id] = [coded.home, coded.away]
        if hc is not None:
            s = replace(s, home=hc[0], away=hc[1])
        # the pre-game line: mids seen BEFORE the start only
        if s.status == "pre" and now < g.start and hc is not None:
            if g.milestone_id not in lines or (g.start - now).total_seconds() <= LINE_REFRESH_S:
                M = kx.implied_margin(of("KXNBASPREAD", g), hc[0], hc[1])
                T = kx.implied_total(of("KXNBATOTAL", g))
                if M is None:
                    skip("line_ladder_incomplete")
                else:
                    lines[g.milestone_id] = {"margin": round(M, 3), "total": None if T is None else round(T, 3),
                                             "seen_utc": now.isoformat()}
        if s.status == "final" and hc is not None and g.milestone_id not in learned:
            finals.append((g, s))
        if s.status not in ("live", "break"):
            continue
        live.append(g)
        if hc is None:
            skip("no_open_winner_market")
            continue
        why = kx.stale_reason(s, io.now().timestamp())
        if why:
            stale += 1
            skip(f"stale_{why}")
            continue
        if minutes.get(g.milestone_id) == now.strftime("%Y%m%dT%H%M"):
            skip("already_this_minute")
            continue
        due.append((g, s))

    # feeds, longest unread first; at least one a pass
    fetched = 0
    for g, s in sorted(due, key=lambda x: (feeds.get(x[0].milestone_id) or {}).get("at", "")):
        if fetched and spent() > STATS_DEADLINE_S:
            skip("stats_over_budget")
            continue
        fetched += 1
        try:
            feeds[g.milestone_id] = _digest(io.stats(g.milestone_id), g, 2880.0 - s.secs_left_reg, io.now())
        except kx.LiveError as e:
            skip(f"no_floor_{e.kind}")
    for g, s in finals:                              # learn each team's usual rotation
        if spent() > STATS_DEADLINE_S:
            skip("learn_over_budget")
            break
        try:
            hist, _ = L.history(io.stats(g.milestone_id), g.home_team_id, g.away_team_id)
        except kx.LiveError as e:
            skip(f"learn_{e.kind}")
            continue
        snap = snapshot(g, s)
        for side, team in (("home", s.home), ("away", s.away)):
            sh = L.shares(hist[side], _starters(snap, side)[0])
            if sh is None:
                skip("learn_too_few_rotations")
                continue
            usual_games[team] = (usual_games.get(team, []) + [{"gid": g.milestone_id, "shares": sh}])[-L.KEEP_GAMES:]
        learned.append(g.milestone_id)
        feeds.pop(g.milestone_id, None)

    # half and quarter ladders take turns in what is left of the pass
    if due:
        names, nxt, got = list(PERIOD_SERIES), int(st.get("period_next", 0)), 0
        while got < len(names) and (not got or spent() < PERIOD_DEADLINE_S):
            series = names[(nxt + got) % len(names)]
            got += 1
            try:
                for m in io.series(series):
                    markets.setdefault(series, {}).setdefault(m["event_ticker"], []).append(m)
            except kx.LiveError as e:
                skip(f"markets_{series}_{e.kind}")
        st["period_next"] = (nxt + got) % len(names)
        if got < len(names):
            skip("period_series_not_fetched", len(names) - got)

    if due:
        table, lineups, book = R.load_table(), F.load_lineups(), FS.load_book(BOOK)
        values = F.player_values(book)
    for g, s in due:
        ln, minute = lines.get(g.milestone_id), now.strftime("%Y%m%dT%H%M")
        total = None if ln is None else ln["total"]
        base_d = floor_d = path = None
        floor_row: dict = {"floor_home": None, "floor_away": None}
        try:
            path, floor_row = floor_of(lineups, book, values, s, feeds.get(g.milestone_id), snapshot(g, s), usual_games,
                                       total or TOTAL_IF_UNSEEN, io.now())
        except Exception as e:                      # the floor failing costs the floor, never the row
            skip(f"floor_error_{type(e).__name__}")
        if ln is not None and s.period <= 4:
            kw = {"n": N_DRAWS, "seed": zlib.crc32(f"{g.milestone_id}:{minute}".encode())}
            a_ = (table, ln["margin"], total or TOTAL_IF_UNSEEN, s.home_score, s.away_score, s.secs_left_reg)
            base_d = R.draw_rest(*a_, **kw)
            if path is not None:
                floor_d = R.draw_rest(*a_, path=path, **kw)
        five = [floor_row.get("floor_home"), floor_row.get("floor_away")]
        man_changed = g.milestone_id in fives and None not in five and fives[g.milestone_id] != five
        if None not in five:
            fives[g.milestone_id] = five
        base = {"run_id": run_id, "ts_utc": now.isoformat(), "sport": "NBA", "source": "kalshi", "milestone_id": g.milestone_id,
                "home": s.home, "away": s.away, "status": s.status, "period": s.period, "secs_left_period": s.secs_left_period,
                "secs_left_reg": s.secs_left_reg, "score_h": s.home_score, "score_a": s.away_score, "possession": s.possession,
                "provider": s.provider, "wall_clock_source": s.wall_clock_source, "play_wallclock_utc": _iso(s.provider_time),
                "state_fetched_at_utc": _iso(s.fetch_time), "quote_fetched_at_utc": quote_ts.isoformat(),
                "feed_lag_s": None if s.provider_time is None else round(s.fetch_time - s.provider_time, 1),
                "pregame_margin": None if ln is None else ln["margin"], "pregame_total": total, "code_sha": sha, **floor_row}
        n = 0
        ladders = [(series, "full", family) for series, family in SERIES.items()]
        ladders += [(series, seg, family) for series, (seg, family) in PERIOD_SERIES.items() if series in markets]
        for series, segment, family in ladders:
            mks = of(series, g)
            if not mks and segment == "full":
                skip(f"no_open_{family}_market")
            for m in mks:
                qt = kx.quote(m)
                if qt is None:
                    skip("one_sided_book")
                    continue
                if not IN_PLAY[0] <= (qt[0] + qt[1]) / 2 <= IN_PLAY[1]:
                    skip("rung_decided")
                    continue
                team, strike = kx.market_info(m)
                p_base = p_floor = p_w103 = None
                if ln is None:
                    note = "no_pregame_line"
                elif s.period > 4:
                    note = "overtime_unpriced"
                elif family == "game_total" and total is None:
                    note = "no_pregame_total"
                else:
                    p_base, note = price_draws(segment, family, team, strike, s, base_d)
                    if floor_d is not None:
                        p_floor, _ = price_draws(segment, family, team, strike, s, floor_d)
                    if p_base is not None and total is None:
                        note = "total_assumed"
                if ln is not None and segment == "full":
                    p_w103, _ = price(series, team, strike, s, ln["margin"])
                p = p_floor if FLOOR_IN_PRICE and p_floor is not None else p_base
                r4 = lambda v: None if v is None else round(v, 4)  # noqa: E731
                rows.append({**base, "market_type": family, "segment": segment, "event_ticker": m["event_ticker"],
                             "market_ticker": m["ticker"], "team": team, "strike": strike, "yes_bid": qt[0], "yes_ask": qt[1],
                             "p_yes": r4(p), "p_base": r4(p_base), "p_floor": r4(p_floor), "p_w103": r4(p_w103), "p_note": note})
                if segment == "full" and "inplay" in game_path.parts_on():
                    rows[-1].update(shared_game(rows[-1], s, man_changed))   # nothing with PM_GAME_PATH off: the row is today's
                n += 1
        if n:
            minutes[g.milestone_id] = minute
        else:
            skip("no_rung_in_play")
    summary["live_games"] = len(live)
    if rows:
        with (root / f"rows_{now:%Y%m%d}.jsonl").open("a") as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")
        st["last_row_utc"] = now.isoformat()
    summary["rows"] = len(rows)
    if blind and not live:
        return finish("BLIND", f"live data unreadable for {len(blind)} of {len(games)} game(s): {sorted(set(blind.values()))}")
    if stale and not rows:
        return finish("STALE", f"{stale} live game(s), newest play or fetch too old: no row written")
    if not live:
        return finish("IDLE", "no live games")
    last = st.get("last_row_utc")
    age = None if last is None else (now - datetime.fromisoformat(last)).total_seconds()
    if age is None or age > 300:
        return finish("FAIL", f"{len(live)} live game(s), " + ("no row ever written" if age is None else f"last row {age:.0f}s ago"))
    return finish("OK", f"{len(live)} live game(s), {len(rows)} row(s) this pass")


def health(root: Path, now: datetime) -> tuple[str, str]:
    p = root / PASS_LOG
    if not p.exists():
        return "BLIND", "no pass log"
    with p.open("rb") as f:
        f.seek(max(0, p.stat().st_size - 4096))
        tail = f.read().splitlines()
    try:
        last = json.loads(tail[-1])
        age = (now - datetime.fromisoformat(last["ts_utc"])).total_seconds()
    except Exception:
        return "BLIND", "unreadable pass log"
    if age > 1800:
        return "OK" if 8 <= now.hour < 17 else "FAIL", f"last pass {age:.0f}s ago"
    return last.get("recency", "BLIND"), last.get("recency_detail", "")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--health", action="store_true")
    ap.add_argument("--root", type=Path, default=OUT)
    a = ap.parse_args()
    if a.health:
        status, detail = health(a.root, datetime.now(timezone.utc))
        print(f"{status}: {detail}")
        return 0 if status in ("OK", "IDLE") else 1
    if not enabled():
        print(f"nba_inplay_shadow: OFF ({ENABLE_ENV} is not 1)")
        return 0
    print(json.dumps(run_pass(a.root, Io()), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
