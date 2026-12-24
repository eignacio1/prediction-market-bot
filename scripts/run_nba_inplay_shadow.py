#!/usr/bin/env python3
"""W176.1 (B1H / R1): the NBA in-game recorder. One pass: every open winner, spread and total rung of every NBA game being played gets
one row (at most one per minute): game state, the five on the floor, bid, ask, the frozen W103.3 in-game price, and the feed delay.

Records only. No order, position, fill, stake or kelly. No pre-registration: these rows judge nothing until one is written.
Source: Kalshi public live data (c1_signal_ingestion/kalshi_live.py), no key. OFF unless PM_NBA_INPLAY=1.

Price: quant/inplay_nba.py, imported, never edited. Margin variance 4.83 per minute (W103.3). The pre-game margin is the one implied by the
last Kalshi spread mids seen BEFORE the start. Totals carry p_yes = null (no frozen total variance); overtime carries p_yes = null.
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
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.c1_signal_ingestion import kalshi_live as kx  # noqa: E402
from prediction_market_bot.quant import inplay_nba as q  # noqa: E402

ENABLE_ENV = "PM_NBA_INPLAY"
OUT = ROOT / "data" / "shadow" / "nba_inplay"
PASS_LOG, STATE_FILE = "pass_log.jsonl", "_state.json"
SERIES = {"KXNBAGAME": "moneyline", "KXNBASPREAD": "spread", "KXNBATOTAL": "game_total"}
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
    summary: dict = {"run_id": run_id, "ts_utc": now.isoformat(), "live_games": None, "rows": 0, "skips": {}}

    def skip(k: str, n: int = 1) -> None:
        summary["skips"][k] = summary["skips"].get(k, 0) + n

    def finish(status: str, detail: str) -> dict:
        summary.update(recency=status, recency_detail=detail, peak_rss_mb=peak_mb())
        tmp = stp.with_suffix(".tmp")
        tmp.write_text(json.dumps({**st, "lines": lines, "codes": codes, "minutes": minutes}, sort_keys=True))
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

    live, sha, rows, stale = [], _sha(), [], 0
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
        minute = now.strftime("%Y%m%dT%H%M")
        if minutes.get(g.milestone_id) == minute:
            skip("already_this_minute")
            continue
        five = None
        try:
            five = kx.on_floor(io.stats(g.milestone_id))
        except kx.LiveError as e:
            skip(f"no_floor_{e.kind}")
        ln = lines.get(g.milestone_id)
        base = {"run_id": run_id, "ts_utc": now.isoformat(), "sport": "NBA", "source": "kalshi", "milestone_id": g.milestone_id,
                "home": s.home, "away": s.away, "status": s.status, "period": s.period, "secs_left_period": s.secs_left_period,
                "secs_left_reg": s.secs_left_reg, "score_h": s.home_score, "score_a": s.away_score, "possession": s.possession,
                "floor_home": None if five is None else five[0], "floor_away": None if five is None else five[1],
                "provider": s.provider, "wall_clock_source": s.wall_clock_source, "play_wallclock_utc": _iso(s.provider_time),
                "state_fetched_at_utc": _iso(s.fetch_time), "quote_fetched_at_utc": quote_ts.isoformat(),
                "feed_lag_s": None if s.provider_time is None else round(s.fetch_time - s.provider_time, 1),
                "pregame_margin": None if ln is None else ln["margin"], "pregame_total": None if ln is None else ln["total"],
                "code_sha": sha}
        n = 0
        for series, family in SERIES.items():
            mks = of(series, g)
            if not mks:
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
                p, note = (None, "no_pregame_line") if ln is None else price(series, team, strike, s, ln["margin"])
                rows.append({**base, "market_type": family, "event_ticker": m["event_ticker"], "market_ticker": m["ticker"],
                             "team": team, "strike": strike, "yes_bid": qt[0], "yes_ask": qt[1],
                             "p_yes": None if p is None else round(p, 4), "p_note": note})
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
