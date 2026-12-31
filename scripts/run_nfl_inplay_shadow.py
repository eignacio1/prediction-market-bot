#!/usr/bin/env python3
"""W130.1 -- NFL in-play SHADOW logger for the T4NFL-ARITH / T4NFL-FLOW cells. Evaluate-and-log only: imports no order code.

One pass per invocation (cron runs it every 2 minutes in the game window; it exits after one request when no game is live):
  ESPN scoreboard -> live games -> ESPN plays (measured feed lag = fetch - play wallclock) -> staleness gate
  -> pre-game line (ESPN pickcenter, cached before kickoff) -> in-play price per open Kalshi market of that game
  -> one JSONL row per market and band in data/shadow/nfl_inplay/<MARKET_TYPE>_<BAND>.jsonl.

Pricer: ``quant/inplay_nfl`` exactly as pre-registered in EXP-NFLINPLAY-001 (s2 FROZEN below, fitted on 2026 weeks 1-6 only,
v2 estimator). T4NFL-FLOW logs the same price with mode="flow_identity" (flow_adjustment is the identity). The team-total price is a
NEW extension with no replay (see the W130.1 addendum): mode="team_total_ext_unvalidated".

OFF unless PM_NFL_INPLAY is 1/on/true. No orders, kelly 0, no kelly import. No User-Agent is sent (GG-163, handled in the feed).

W142.6: PM_NFL_INPLAY_SOURCE=apisports swaps the ESPN scoreboard (403 on the box, GG-2037) for API-Sports' live scoreboard + the nflverse
schedule line, and writes the T5 (last quarter) cells only. Unset / "espn" is the ESPN path above, unchanged. See run_pass_apisports.

W149.4 (EXP-NFLINPLAY-003): PM_NFL_INPLAY_ARITH_SOURCE=apisports (default OFF; only read on the apisports path) also writes the four
T4NFL-ARITH cells from the same one `live=all` call, Q1-Q4 (Q4 rows tagged, reported apart from T5), drive term off, and polls every
6 minutes across [kickoff, kickoff + 4.25 h]. HT and OT write no row (counted). FLOW is not written on this path. No new feed-lag gate.

W176.1 (EXP-NFLINPLAY-004, draft): PM_NFL_INPLAY_SOURCE=kalshi reads state from Kalshi's own live data (c1 ``kalshi_live``):
ARITH and FLOW in Q1-Q4 with the drive term ON, T5 rows in Q4, pre-game line = Kalshi's last pre-kickoff mids. See run_pass_kalshi.

  --health   one line OK|IDLE|BLIND|FAIL for logs/health.log: FAIL = a live game with a priceable market and no row for 10 minutes;
             BLIND = the latest pass could not read the scoreboard, so it does not know whether a game is live (W140.1).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone
from dataclasses import replace
from pathlib import Path
from typing import Any, Callable, Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.c1_signal_ingestion import nfl_live_feed as feed  # noqa: E402
from prediction_market_bot.quant import inplay_nfl as q  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nfl_apisports as ap  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import kalshi_live as kx  # noqa: E402
from prediction_market_bot.decision_trees import game_path  # noqa: E402

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary"
SERIES = {"KXNFLGAME": "nfl_moneyline", "KXNFLSPREAD": "nfl_spread", "KXNFLTOTAL": "nfl_game_total",
          "KXNFLTEAMTOTAL": "nfl_team_total"}
BANDS = ("T4NFL-ARITH", "T4NFL-FLOW")
# FROZEN: pooled variance per minute, EXP-NFLINPLAY-001 v2 estimator (sum r^2 / sum tau), 93 FINAL games, ESPN weeks 1-6 of 2026.
S2_MARGIN_PM = 3.2717
S2_TOTAL_PM = 3.2161
# ESPN abbreviation -> Kalshi event code (the replay's alias map)
KALSHI_CODE = {"ARI": "ARI", "WSH": "WAS", "LAR": "LA", "JAC": "JAX", "ARZ": "ARI"}
SHADOW_DIR = Path("data/shadow/nfl_inplay")
PASS_LOG = "pass_log.jsonl"
STATE_FILE = "_last_state.json"
ENV_FLAG = "PM_NFL_INPLAY"
SOURCE_ENV = "PM_NFL_INPLAY_SOURCE"      # W142.6: unset / "espn" = the ESPN path; "apisports" = API-Sports scoreboard, T5 cells
T5_BAND = "T5"
ARITH_ENV = "PM_NFL_INPLAY_ARITH_SOURCE"   # W149.4: unset = OFF; "apisports" = ARITH cells from the API-Sports scoreboard (EXP-NFLINPLAY-003)
ARITH_BAND = "T4NFL-ARITH"
ARITH_EXP = "EXP-NFLINPLAY-003"
IN_PLAY_QUARTERS = ("Q1", "Q2", "Q3", "Q4")
AP_STATE_FILE = "_apisports_state.json"
AP_CAPTURE = "apisports_capture.jsonl"
WRITE_RECENCY_S = 600.0
PREGAME_AHEAD_H = 4          # cache pre-game lines for games starting within this many hours
_MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
_SUF = re.compile(r"^([A-Z]*)(\d*)$")


def enabled(env=os.environ) -> bool:
    return str(env.get(ENV_FLAG, "")).strip().lower() in ("1", "on", "true", "yes")


def source(env=os.environ) -> str:
    return str(env.get(SOURCE_ENV, "")).strip().lower() or "espn"


def arith_on(env=os.environ) -> bool:
    return str(env.get(ARITH_ENV, "")).strip().lower() == "apisports"


def kcode(abbr: str) -> str:
    return KALSHI_CODE.get(abbr, abbr)


def quote(m: dict) -> Optional[tuple[float, float]]:
    try:
        b, a = float(m["yes_bid_dollars"]), float(m["yes_ask_dollars"])
    except (KeyError, TypeError, ValueError):
        return None
    return (b, a) if 0.0 < b < a < 1.0 else None


# ---------------------------------------------------------------- I/O (every network call goes through here; tests swap it)
class Io:
    def scoreboard(self) -> tuple[list[dict], Optional[str]]:
        js, err = feed._get(feed._SCOREBOARD, None)
        if js is None:
            return [], err
        out = []
        for e in js.get("events", []):
            try:
                c = e["competitions"][0]
                h = [x for x in c["competitors"] if x["homeAway"] == "home"][0]
                a = [x for x in c["competitors"] if x["homeAway"] == "away"][0]
                out.append({"id": e["id"], "status": e["status"]["type"]["name"], "date": e["date"],
                            "home_id": h["team"]["id"], "home": h["team"]["abbreviation"], "away": a["team"]["abbreviation"]})
            except (KeyError, IndexError):
                continue
        return out, None

    def plays(self, eid: str) -> tuple[list[dict], Optional[str], str]:
        return feed.fetch_plays(eid)

    def pickcenter(self, eid: str) -> tuple[Optional[float], Optional[float]]:
        js, _ = feed._get(SUMMARY, {"event": eid}, delays=(2,))
        pc = ((js or {}).get("pickcenter") or [{}])[0]
        return pc.get("spread"), pc.get("overUnder")

    def markets(self, event_ticker: str) -> list[dict]:
        js, _ = feed._get(f"{KALSHI}/markets", {"event_ticker": event_ticker, "status": "open", "limit": 200}, delays=(2,))
        time.sleep(0.25)
        return (js or {}).get("markets", [])

    def now(self) -> datetime:
        return datetime.now(timezone.utc)


# ---------------------------------------------------------------- tickers and pricing
def event_ticker(series: str, ev: dict) -> str:
    from zoneinfo import ZoneInfo
    d = datetime.fromisoformat(ev["date"].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    return f"{series}-{d:%y}{_MON[d.month - 1]}{d:%d}{kcode(ev['away'])}{kcode(ev['home'])}"


def parse_market(m: dict) -> Optional[dict]:
    """{'team': code or '', 'strike': float or None} from the market ticker suffix and floor_strike."""
    suf = m["ticker"].rpartition("-")[2]
    mm = _SUF.match(suf)
    if not mm:
        return None
    strike = m.get("floor_strike")
    if strike is None and mm.group(2):
        strike = int(mm.group(2)) - 0.5
    return {"team": mm.group(1), "strike": None if strike is None else float(strike)}


def price_market(series: str, info: dict, st: Any, ev: dict, M: float, T: float) -> Optional[tuple[float, str]]:
    """(p_yes, mode) for one market from the pricer, or None if not priceable."""
    mg = st.home_score - st.away_score
    tot = st.home_score + st.away_score
    sl, yg, dn = st.secs_left_reg, st.yards_to_endzone, st.down
    home = kcode(ev["home"])
    away = kcode(ev["away"])
    if series == "KXNFLGAME":
        if info["team"] not in (home, away):
            return None
        p = q.p_home_win(mg, sl, M, S2_MARGIN_PM, st.possession, yg, dn)
        return (p if info["team"] == home else 1.0 - p), "arith"
    if info["strike"] is None:
        return None
    k = info["strike"]
    if series == "KXNFLSPREAD":
        if info["team"] == home:
            return q.p_margin_gt(mg, sl, M, S2_MARGIN_PM, k, st.possession, yg, dn), "arith"
        if info["team"] == away:
            return 1.0 - q.p_margin_gt(mg, sl, M, S2_MARGIN_PM, -k, st.possession, yg, dn), "arith"
        return None
    if series == "KXNFLTOTAL":
        return q.p_total_gt(tot, sl, T, S2_TOTAL_PM, k, yg, dn), "arith"
    if series == "KXNFLTEAMTOTAL":
        if info["team"] not in (home, away):
            return None
        return _p_team_total(info["team"] == home, st, M, T, k), "team_total_ext_unvalidated"
    return None


def _p_team_total(is_home: bool, st: Any, M: float, T: float, k: float) -> float:
    """NEW, unvalidated: team points ~ Normal(points so far + team drift*tau + own-drive EP, (s2m + s2t)/4 * tau).
    Team expected total = (T +/- M)/2 (home +); margin and total residuals taken as uncorrelated. See the W130.1 addendum."""
    import math
    tau = st.secs_left_reg / 60.0
    mine = st.home_score if is_home else st.away_score
    side = 1 if is_home else -1
    drift = ((T + side * M) / 2.0) * (tau / q.REG_MINUTES)
    has_ball = (st.possession == "home") == is_home and st.possession in ("home", "away")
    mu = mine + drift + (q.drive_ep(st.yards_to_endzone, st.down) if has_ball and tau > 0 else 0.0)
    var = (S2_MARGIN_PM + S2_TOTAL_PM) / 4.0 * tau
    if var <= 1e-12:
        return 1.0 if mine > k else 0.0
    return 1.0 - q._phi((k - mu) / math.sqrt(var))


def make_rows(market: dict, series: str, p_yes: float, mode: str, st: Any, ev: dict, M: float, T: float, line_info: dict,
              run_id: str, quote_ts: datetime, now: datetime, code_sha: str, bands: tuple = BANDS,
              extra: Optional[dict] = None) -> list[dict]:
    qt = quote(market)
    if qt is None:
        return []
    bid, ask = qt
    fetched = datetime.strptime(st.fetch_time_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    rows = []
    info = parse_market(market)

    def from_start(start: float) -> Optional[float]:    # block 189.3: the same pricer, started from OUR pre-game margin
        got = None if info is None else price_market(series, info, st, ev, start, T)
        return None if got is None else q.flow_adjustment(got[0])

    for band in bands:
        rows.append({
            "run_id": run_id, "ts_utc": now.isoformat(), "sport": "NFL", "market_type": SERIES[series], "band": band,
            "mode": "flow_identity" if (band == "T4NFL-FLOW" and mode == "arith") else mode,
            "event_ticker": market["event_ticker"], "market_ticker": market["ticker"], "p_yes": q.flow_adjustment(p_yes),
            "yes_bid": bid, "yes_ask": ask, "mid": (bid + ask) / 2.0, "half_spread": (ask - bid) / 2.0,
            "espn_event_id": ev["id"], "home": ev["home"], "away": ev["away"], "score_h": st.home_score, "score_a": st.away_score,
            "period": st.period, "secs_left_reg": st.secs_left_reg, "down": st.down, "distance": st.distance,
            "yards_to_endzone": st.yards_to_endzone, "possession": st.possession, "last_play_id": st.play_id,
            "pregame_margin": M, "pregame_total": T, **line_info, "s2_margin_pm": S2_MARGIN_PM, "s2_total_pm": S2_TOTAL_PM,
            "play_wallclock_utc": st.wallclock_utc, "state_fetched_at_utc": st.fetch_time_utc, "feed_lag_s": st.feed_lag_s,
            "quote_fetched_at_utc": quote_ts.isoformat(), "state_to_quote_s": round((quote_ts - fetched).total_seconds(), 3),
            "code_sha": code_sha, **(extra or {}),
        })
        rows[-1].update(game_path.decide(rows[-1], {"reprice": from_start}))   # {} unless PM_GAME_PATH names inplay
    return rows


def append_rows(rows: list[dict], root: Path) -> int:
    root.mkdir(parents=True, exist_ok=True)
    for r in rows:
        with (root / f"{r['market_type']}_{r['band']}.jsonl").open("a") as f:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    return len(rows)


def _git_sha() -> str:
    import subprocess
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except Exception:
        return "unknown"


def load_prev(root: Path) -> dict:
    p = root / STATE_FILE
    try:
        return json.loads(p.read_text()) if p.exists() else {}
    except Exception:
        return {}


def write_recency(live_ids: list, last_row_utc: Optional[datetime], now: datetime,
                  max_age_s: float = WRITE_RECENCY_S) -> tuple[str, str]:
    if not live_ids:
        return "IDLE", "no live games"
    if last_row_utc is None:
        return "FAIL", f"{len(live_ids)} live game(s), no row ever written"
    age = (now - last_row_utc).total_seconds()
    if age > max_age_s:
        return "FAIL", f"{len(live_ids)} live game(s), last row {age:.0f}s ago (> {max_age_s:.0f}s)"
    return "OK", f"{len(live_ids)} live game(s), last row {age:.0f}s ago"


# ---------------------------------------------------------------- one pass
def run_pass(root: Path, io: Io, run_id: Optional[str] = None) -> dict:
    now = io.now()
    run_id = run_id or f"NFLIP-{now:%Y%m%dT%H%M}-{uuid.uuid4().hex[:4]}"
    events, err = io.scoreboard()
    if err is not None:
        # W140.1 (GG-2037): a scoreboard that cannot be read is NOT "no live games". Logging live_games 0 / IDLE for a game
        # being played hid the 12-04 ESPN 403 for a whole kickoff window. State (cached pre-game lines) is left untouched.
        blind = {"run_id": run_id, "ts_utc": now.isoformat(), "live_games": None, "rows": 0, "skips": {},
                 "scoreboard_error": err, "recency": "BLIND", "priceable_markets": 0,
                 "recency_detail": f"scoreboard unreadable, live games unknown: {err}"}
        root.mkdir(parents=True, exist_ok=True)
        with (root / PASS_LOG).open("a") as f:
            f.write(json.dumps(blind, sort_keys=True) + "\n")
        return blind
    live = [e for e in events if e["status"] == "STATUS_IN_PROGRESS"]
    summary: dict = {"run_id": run_id, "ts_utc": now.isoformat(), "live_games": len(live), "rows": 0, "skips": {},
                     "scoreboard_error": err}

    def skip(k: str) -> None:
        summary["skips"][k] = summary["skips"].get(k, 0) + 1

    prev = load_prev(root)
    lines: dict = dict(prev.get("_lines", {}))
    # cache the pre-game line BEFORE kickoff (in-game the pickcenter may move to a live line)
    for e in events:
        if e["id"] in lines or e["status"] != "STATUS_SCHEDULED":
            continue
        start = datetime.fromisoformat(e["date"].replace("Z", "+00:00"))
        if timedelta(0) <= start - now <= timedelta(hours=PREGAME_AHEAD_H):
            sp, ou = io.pickcenter(e["id"])
            if sp is not None and ou is not None:
                lines[e["id"]] = {"spread": float(sp), "total": float(ou), "first_seen_utc": now.isoformat(), "pre_kickoff": True}
    last_row = prev.get("_last_row_utc")
    last_row_dt = datetime.fromisoformat(last_row) if last_row else None
    priceable = 0
    sha = _git_sha()
    rows: list[dict] = []
    for ev in live:
        raw, perr, ft = io.plays(ev["id"])
        if perr or not raw:
            skip("feed_error" if perr else "no_plays")
            continue
        states = feed.states_from_plays([feed.normalise(p) for p in raw], ev["id"], ev["home_id"], ev["home"], ev["away"], ft)
        why = feed.is_stale(states, now, True)
        if why:
            skip(why)
            continue
        st = states[-1]
        if st.period > 4:
            skip("overtime_abstain")
            continue
        if st.secs_left_reg <= 0:
            skip("regulation_over")
            continue
        ln = lines.get(ev["id"])
        if ln is None:
            sp, ou = io.pickcenter(ev["id"])
            if sp is None or ou is None:
                skip("no_pregame_line")
                continue
            ln = lines[ev["id"]] = {"spread": float(sp), "total": float(ou), "first_seen_utc": now.isoformat(),
                                    "pre_kickoff": False}
        M, T = -float(ln["spread"]), float(ln["total"])
        line_info = {"line_first_seen_utc": ln["first_seen_utc"], "line_pre_kickoff": ln["pre_kickoff"]}
        n_mk = 0
        for series in SERIES:
            mks = io.markets(event_ticker(series, ev))
            quote_ts = io.now()
            for m in mks:
                info = parse_market(m)
                priced = price_market(series, info, st, ev, M, T) if info else None
                if priced is None:
                    skip("not_priced")
                    continue
                n_mk += 1
                priceable += 1
                made = make_rows(m, series, priced[0], priced[1], st, ev, M, T, line_info, run_id, quote_ts, now, sha)
                if not made:
                    skip("one_sided_book")
                    continue
                rows.extend(made)
        if n_mk == 0:
            skip("no_open_market_for_game")
    summary["rows"] = append_rows(rows, root)
    if summary["rows"]:
        last_row_dt = now
    root.mkdir(parents=True, exist_ok=True)
    keep = {k: v for k, v in prev.items() if not k.startswith("_")}
    (root / STATE_FILE).write_text(json.dumps({**keep, "_lines": lines,
                                               "_last_row_utc": last_row_dt.isoformat() if last_row_dt else None}, sort_keys=True))
    status, detail = write_recency([e["id"] for e in live] if priceable else [], last_row_dt, now)
    summary["recency"], summary["recency_detail"], summary["priceable_markets"] = status, detail, priceable
    with (root / PASS_LOG).open("a") as f:
        f.write(json.dumps(summary, sort_keys=True) + "\n")
    return summary


# ---------------------------------------------------------------- W142.6: API-Sports scoreboard path (T5 cells)
class ScoreState:
    """State from a scoreboard only: score, quarter, a minute-resolution clock. No down / distance / yard line / possession, so the
    pricer's drive term is 0 (possession "", yards None, down 0). Duck-types the PlayState fields make_rows reads."""

    def __init__(self, g: "ap.Game", secs_left: float, fetched: datetime):
        self.home_score, self.away_score = int(g.home_total or 0), int(g.away_total or 0)
        # W149.4: the quarter the scoreboard says (T5 is Q4 only, so 4 exactly as before; the ARITH switch also prices Q1-Q3)
        self.secs_left_reg, self.period = secs_left, (int(g.status[1]) if g.status in IN_PLAY_QUARTERS else 4)
        self.yards_to_endzone, self.down, self.distance, self.possession = None, 0, None, ""
        self.play_id, self.wallclock_utc, self.feed_lag_s = None, None, None
        self.fetch_time_utc = fetched.strftime("%Y-%m-%dT%H:%M:%SZ")


class ApiSportsIo(Io):
    """Network for the API-Sports path. Everything the pass needs from outside goes through here; tests swap it."""

    def __init__(self, budget_path: Optional[Path] = None) -> None:
        self._budget_path = budget_path or ap.CACHE_DIR / "budget.json"

    def live(self) -> dict:
        client = ap.NflClient(ap.load_key(), ap.NflBudget(self._budget_path))
        return client.get("/games", {"live": "all"})

    def schedule_text(self) -> str:
        import requests
        r = requests.get(ap.SCHEDULE_URL, timeout=30)
        r.raise_for_status()
        return r.text


def _ap_schedule(root: Path, io: Io, now: datetime, st: dict) -> tuple[list[dict], Optional[str]]:
    """The slate around now, from the cached nflverse schedule (refreshed at most hourly). (slate, error): on a failed refresh the
    cache is used and the error is still returned; no cache and no fetch -> ([], error)."""
    sch = st.get("_schedule") or {}
    fresh = sch.get("fetched_utc") and (now - datetime.fromisoformat(sch["fetched_utc"])).total_seconds() < ap.SCHEDULE_TTL_S
    err = None
    if not fresh:
        try:
            games = ap.slate_around(ap.parse_schedule(io.schedule_text()), now, days=4.0)
            sch = {"fetched_utc": now.isoformat(), "slate": games}
            st["_schedule"] = sch
        except Exception as exc:    # noqa: BLE001 - reported
            err = f"schedule: {type(exc).__name__}: {str(exc)[:120]}"
    return ap.slate_around(sch.get("slate", []), now, days=2.0), err


def _ap_line_for(g: "ap.Game", slate: list[dict], lines: dict, now: datetime) -> Optional[dict]:
    key = f"{g.home}|{g.away}|{g.kickoff_utc:%Y-%m-%d}"
    if key in lines:
        return lines[key]
    for s_ in slate:
        if s_["home"] == g.home and s_["away"] == g.away and abs((datetime.fromisoformat(s_["kickoff_utc"]) - g.kickoff_utc).total_seconds()) < 6 * 3600:
            lines[key] = {"spread": s_["spread_line"], "total": s_["total_line"], "first_seen_utc": now.isoformat(),
                          "pre_kickoff": now < g.kickoff_utc, "source": "nflverse_schedule"}
            return lines[key]
    return None


def run_pass_apisports(root: Path, io: Io, run_id: Optional[str] = None, env=os.environ) -> dict:
    """One cron tick on the API-Sports path. Spends at most one API call, and only when ``ap.poll_due`` says so; a tick that is not
    due writes nothing but the state file (pre-kickoff line caching is free: it reads the nflverse schedule, not the API)."""
    now = io.now()
    run_id = run_id or f"NFLAP-{now:%Y%m%dT%H%M}-{uuid.uuid4().hex[:4]}"
    root.mkdir(parents=True, exist_ok=True)
    stp = root / AP_STATE_FILE
    try:
        st = json.loads(stp.read_text()) if stp.exists() else {}   # ledger-read-ok: one small JSON state document, not a ledger
    except Exception:
        st = {}
    lines: dict = dict(st.get("_lines", {}))
    slate, serr = _ap_schedule(root, io, now, st)
    for s_ in slate:      # cache the nflverse line BEFORE kickoff, stamped with our clock (in-game it may be amended)
        ko = datetime.fromisoformat(s_["kickoff_utc"])
        key = f"{s_['home']}|{s_['away']}|{ko:%Y-%m-%d}"
        if key not in lines and timedelta(0) <= ko - now <= timedelta(hours=PREGAME_AHEAD_H):
            lines[key] = {"spread": s_["spread_line"], "total": s_["total_line"], "first_seen_utc": now.isoformat(),
                          "pre_kickoff": True, "source": "nflverse_schedule"}
    st["_lines"] = lines

    def save() -> None:
        ap.store_json(stp, st)

    last = datetime.fromisoformat(st["_last_call_utc"]) if st.get("_last_call_utc") else None
    arith = arith_on(env)
    due, why, gap = ap.poll_due(now, slate, last, st.get("_last_games", []), arith=True) if arith else \
        ap.poll_due(now, slate, last, st.get("_last_games", []))
    summary: dict = {"run_id": run_id, "ts_utc": now.isoformat(), "source": "apisports", "live_games": None, "rows": 0, "skips": {},
                     "poll_reason": why, "gap_s": gap}
    if arith:
        summary["arith_switch"] = "on"
    if not due:
        if serr and not slate:
            summary.update(recency="BLIND", recency_detail=f"no schedule, cannot place a game window: {serr}", priceable_markets=0)
            save()
            with (root / PASS_LOG).open("a") as f:
                f.write(json.dumps(summary, sort_keys=True) + "\n")
            return summary
        save()
        summary["not_due"] = True
        return summary

    def blind(detail: str) -> dict:
        summary.update(recency="BLIND", recency_detail=detail, priceable_markets=0, scoreboard_error=detail)
        save()
        with (root / PASS_LOG).open("a") as f:
            f.write(json.dumps(summary, sort_keys=True) + "\n")
        return summary

    st["_last_call_utc"] = now.isoformat()          # an attempt counts even when it fails: no retry storm inside the gap
    try:
        payload = io.live()
        games, unmapped = ap.parse_games(payload)
    except ap.BudgetExhausted as exc:
        return blind(f"budget: {exc}")
    except ap.ApiSportsError as exc:
        return blind(f"api-sports: {exc}")
    live = [g for g in games if g.live]
    st["_last_games"] = [{"api_id": g.api_id, "status": g.status} for g in live]
    summary["live_games"] = len(live)
    if unmapped:
        summary["skips"]["unmapped_team"] = len(unmapped)

    def skip(k: str) -> None:
        summary["skips"][k] = summary["skips"].get(k, 0) + 1

    # capture: every live game at every poll (the timer's unit and the feed's lag are read from this, not assumed)
    with (root / AP_CAPTURE).open("a") as f:
        for g in live:
            f.write(json.dumps({"ts_utc": now.isoformat(), "run_id": run_id, "api_id": g.api_id, "home": g.home, "away": g.away,
                                "status": g.status, "timer_raw": g.timer, "home_total": g.home_total, "away_total": g.away_total,
                                "q_home": list(g.quarters_home), "q_away": list(g.quarters_away),
                                "scoreboard_update_utc": None}, sort_keys=True) + "\n")
    sem = str(env.get(ap.TIMER_ENV, "")).strip().lower() or None
    sha, rows, priceable, clock_unverified = _git_sha(), [], 0, False
    for g in live:
        if arith:       # W149.4: Q1-Q4 priced; halftime and overtime write no row and are counted
            if g.status == "HT":
                skip("halftime_abstain")
                continue
            if g.status not in IN_PLAY_QUARTERS:
                skip("overtime_abstain" if g.status == "OT" else "not_in_play_quarter")
                continue
            left = ap.secs_left_regulation(g.status, g.timer, sem)
        else:
            if g.status != "Q4":
                skip("not_q4" if g.status != "OT" else "overtime_abstain")
                continue
            left = ap.secs_left_q4(g.status, g.timer, sem)
        if left is None:
            clock_unverified = clock_unverified or sem is None
            skip("clock_unverified" if sem is None else "clock_unparseable")
            continue
        if left <= 0:
            skip("regulation_over")
            continue
        ln = _ap_line_for(g, slate, lines, now)
        if ln is None:
            skip("no_pregame_line")
            continue
        M, T = float(ln["spread"]), float(ln["total"])          # nflverse: spread_line > 0 = home favoured, so M = spread_line
        ev = {"id": f"apisports:{g.api_id}", "date": g.kickoff_utc.isoformat(), "home": g.home, "away": g.away}
        state = ScoreState(g, left, now)
        line_info = {"line_first_seen_utc": ln["first_seen_utc"], "line_pre_kickoff": ln["pre_kickoff"]}
        extra = {"source": "apisports", "line_source": ln.get("source"), "api_game_id": g.api_id, "api_status": g.status,
                 "api_timer_raw": g.timer, "timer_semantics": sem, "clock_resolution_s": 60, "drive_term": "off",
                 "state_received_utc": now.isoformat(), "scoreboard_update_utc": None}
        n_mk = 0
        for series in SERIES:
            mks = io.markets(event_ticker(series, ev))
            quote_ts = io.now()
            for m in mks:
                info = parse_market(m)
                priced = price_market(series, info, state, ev, M, T) if info else None
                if priced is None:
                    skip("not_priced")
                    continue
                n_mk += 1
                priceable += 1
                made = []
                if g.status == "Q4":       # T5 (EXP-NFLINPLAY-002) is the last quarter only, exactly as with the switch OFF
                    made = make_rows(m, series, priced[0], priced[1] + "_no_drive",
                                     state, ev, M, T, line_info, run_id, quote_ts, now, sha, bands=(T5_BAND,), extra=extra)
                if arith:
                    # ARITH row: same state and price, own band; quarter-tagged, Q4 flagged as the population T5 also prices
                    made += make_rows(m, series, priced[0], priced[1] + "_no_drive", state, ev, M, T, line_info, run_id, quote_ts, now,
                                      sha, bands=(ARITH_BAND,),
                                      extra={**extra, "experiment": ARITH_EXP, "quarter": g.status, "q4_overlaps_t5": g.status == "Q4"})
                if not made:
                    skip("one_sided_book")
                    continue
                rows.extend(made)
        if n_mk == 0:
            skip("no_open_market_for_game")
    summary["rows"] = append_rows(rows, root)
    last_row = datetime.fromisoformat(st["_last_row_utc"]) if st.get("_last_row_utc") else None
    if summary["rows"]:
        last_row = now
        st["_last_row_utc"] = now.isoformat()
    q4 = [g.api_id for g in live if (g.status in IN_PLAY_QUARTERS if arith else g.status == "Q4")]
    status, detail = write_recency(q4 if priceable else [], last_row, now)
    if clock_unverified and not priceable:
        status, detail = "CLOCK_UNVERIFIED", f"Q4 game(s) seen, {ap.TIMER_ENV} unset: timer unit unverified, no T5 price made"
    summary["recency"], summary["recency_detail"], summary["priceable_markets"] = status, detail, priceable
    save()
    with (root / PASS_LOG).open("a") as f:
        f.write(json.dumps(summary, sort_keys=True) + "\n")
    return summary


# ---------------------------------------------------------------- W176.1: Kalshi live-data path (EXP-NFLINPLAY-004)
KX_STATE_FILE = "_kalshi_state.json"
KX_EXP = "EXP-NFLINPLAY-004"
KX_REFRESH_LINE_S = 1800        # inside this many seconds of the start the pre-game mids are re-read every pass
KX_REREAD_S = 10.0              # a state older than this is read again (one batch call) before its game is priced
KX_GAME_S = 5 * 3600            # a game is "possibly being played" for this long after its start


class KalshiIo(Io):
    """Network for the Kalshi path. Everything the pass needs from outside goes through here; tests swap it."""

    def __init__(self, client: Optional[kx.KalshiLive] = None) -> None:
        self.kl = client or kx.KalshiLive()

    def games(self, now: datetime) -> list:
        return self.kl.games("NFL", now, back_h=8, ahead_h=PREGAME_AHEAD_H)

    def live_states(self, games: list) -> tuple[dict, dict]:
        return self.kl.live(games)

    def markets(self, event_ticker: str) -> list[dict]:
        return self.kl.markets(event_ticker)

    def stats(self, milestone_id: str) -> dict:
        return self.kl.game_stats(milestone_id)


class KalshiState:
    """Duck-types the PlayState fields price_market and make_rows read, from one kalshi_live.LiveState."""

    def __init__(self, s: "kx.LiveState"):
        self.home_score, self.away_score = s.home_score, s.away_score
        self.period, self.secs_left_reg = s.period, s.secs_left_reg
        self.down, self.distance = s.down, s.distance or None
        self.yards_to_endzone, self.possession, self.play_id = s.yards_to_endzone, s.possession, None

        def iso(t: float) -> str:
            return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        self.fetch_time_utc = iso(s.fetch_time)
        self.wallclock_utc = None if s.provider_time is None else iso(s.provider_time)
        self.feed_lag_s = None if s.provider_time is None else round(s.fetch_time - s.provider_time, 1)


def run_pass_kalshi(root: Path, io: Io, run_id: Optional[str] = None) -> dict:
    """One cron tick on Kalshi live data. Every tracked game is a row or a counted reason; an unreadable feed is BLIND, never IDLE."""
    now = io.now()
    run_id = run_id or f"NFLKX-{now:%Y%m%dT%H%M}-{uuid.uuid4().hex[:4]}"
    root.mkdir(parents=True, exist_ok=True)
    stp = root / KX_STATE_FILE
    try:
        st = json.loads(stp.read_text()) if stp.exists() else {}   # ledger-read-ok: one small JSON state document, not a ledger
    except Exception:
        st = {}
    summary: dict = {"run_id": run_id, "ts_utc": now.isoformat(), "source": "kalshi", "live_games": None, "rows": 0, "skips": {}}
    lines: dict = dict(st.get("_lines", {}))
    codes: dict = dict(st.get("_codes", {}))

    def skip(k: str) -> None:
        summary["skips"][k] = summary["skips"].get(k, 0) + 1

    def finish(status: str, detail: str, priceable: int = 0) -> dict:
        summary.update(recency=status, recency_detail=detail, priceable_markets=priceable)
        if status == "BLIND":
            summary["scoreboard_error"] = detail
        ap.store_json(stp, {**st, "_lines": lines, "_codes": codes})
        with (root / PASS_LOG).open("a") as f:
            f.write(json.dumps(summary, sort_keys=True) + "\n")
        return summary

    try:
        found = io.games(now)
    except kx.LiveError as e:
        return finish("BLIND", f"milestones: {e}")
    games = []
    for g in found:
        hc = codes.get(g.milestone_id)
        if hc is None:
            try:
                coded = kx.with_codes(g, [m["ticker"] for m in io.markets(g.event_ticker)])
            except kx.LiveError as e:
                skip(f"markets_{e.kind}")
                continue
            if coded is None:
                skip("no_open_winner_market")
                continue
            hc = codes[g.milestone_id] = [coded.home, coded.away]
        games.append(replace(g, home=hc[0], away=hc[1]))

    def body(g: Any) -> str:
        return g.event_ticker.split("-", 1)[1]

    def due(g: Any) -> bool:
        return g.start - timedelta(hours=PREGAME_AHEAD_H) <= now <= g.start + timedelta(seconds=KX_GAME_S)

    games = [g for g in games if due(g)]
    states, blind = io.live_states(games) if games else ({}, {})

    # the pre-game line: the LAST mids seen before kickoff, never an in-game quote
    for g in games:
        s = states.get(g.milestone_id)
        if s is None or s.status != "pre" or now >= g.start:
            continue
        if g.milestone_id in lines and (g.start - now).total_seconds() > KX_REFRESH_LINE_S:
            continue
        try:
            M = kx.implied_margin(io.markets(f"KXNFLSPREAD-{body(g)}"), g.home, g.away)
            T = kx.implied_total(io.markets(f"KXNFLTOTAL-{body(g)}"))
        except kx.LiveError as e:
            skip(f"line_{e.kind}")
            continue
        if M is None or T is None:
            skip("line_ladder_incomplete")
            continue
        first = lines.get(g.milestone_id, {}).get("first_seen_utc", now.isoformat())
        lines[g.milestone_id] = {"margin": round(M, 3), "total": round(T, 3), "first_seen_utc": first,
                                 "last_seen_utc": now.isoformat(), "pre_kickoff": True}

    live = [g for g in games if (s := states.get(g.milestone_id)) is not None and s.status in ("live", "break")]
    for g in games:
        if g.milestone_id in blind:
            skip(f"blind_{blind[g.milestone_id]}")
    summary["live_games"] = len(live)
    sha, rows, priceable, stale = _git_sha(), [], 0, 0
    for i, g in enumerate(live):
        s = states[g.milestone_id]
        if io.now().timestamp() - s.fetch_time > KX_REREAD_S:
            again, lost = io.live_states(live[i:])
            states.update(again)
            if g.milestone_id in lost:
                skip(f"blind_{lost[g.milestone_id]}")
                continue
            s = states[g.milestone_id]
        with (root / "kalshi_capture.jsonl").open("a") as f:      # every live state, priced or not: delay is read from this
            f.write(json.dumps({"ts_utc": io.now().isoformat(), "run_id": run_id, **s.as_dict()}, sort_keys=True) + "\n")
        why = kx.stale_reason(s, io.now().timestamp())
        if why:
            stale += 1
            skip(f"stale_{why}")
            continue
        if s.period > 4:
            skip("overtime_abstain")
            continue
        if s.status != "live":
            skip("break_abstain")
            continue
        if s.secs_left_reg <= 0:
            skip("regulation_over")
            continue
        ln = lines.get(g.milestone_id)
        if ln is None:
            skip("no_pregame_line")
            continue
        M, T = ln["margin"], ln["total"]
        flow = None
        try:
            flow = kx.flow_input(kx.parse_plays(io.stats(g.milestone_id), "NFL"), s.period, s.secs_left_period,
                                 g.home_team_id, g.away_team_id)
        except kx.LiveError as e:
            skip(f"flow_no_plays_{e.kind}")
        ev = {"id": f"kalshi:{g.milestone_id}", "home": g.home, "away": g.away}
        state = KalshiState(s)
        quarter = f"Q{s.period}"
        line_info = {"line_first_seen_utc": ln["first_seen_utc"], "line_last_seen_utc": ln["last_seen_utc"],
                     "line_pre_kickoff": ln["pre_kickoff"]}
        extra = {"source": "kalshi", "experiment": KX_EXP, "line_source": "kalshi_mid", "quarter": quarter, "provider": s.provider,
                 "wall_clock_source": s.wall_clock_source, "clock_resolution_s": 1,
                 "drive_term": "on" if s.possession and s.down >= 1 and s.yards_to_endzone is not None else "no_live_down"}
        n_mk = 0
        for series in SERIES:
            try:
                mks = io.markets(f"{series}-{body(g)}")
            except kx.LiveError as e:
                skip(f"markets_{e.kind}")
                continue
            quote_ts = io.now()
            for m in mks:
                info = parse_market(m)
                if info:     # price_market compares through kcode: give it the market's code mapped the same way
                    info = {**info, "team": kcode(info["team"])}
                priced = price_market(series, info, state, ev, M, T) if info else None
                if priced is None:
                    skip("not_priced")
                    continue
                n_mk += 1
                priceable += 1
                args = (priced[0], priced[1], state, ev, M, T, line_info, run_id, quote_ts, now, sha)
                made = make_rows(m, series, *args, bands=(ARITH_BAND,), extra=extra)
                if flow is not None:
                    more = make_rows(m, series, *args, bands=("T4NFL-FLOW",), extra={**extra, **flow})
                    for r in more:
                        r["mode"] = "flow_input_logged" if priced[1] == "arith" else priced[1]
                    made += more
                if quarter == "Q4":
                    made += make_rows(m, series, *args, bands=(T5_BAND,), extra=extra)
                if not made:
                    skip("one_sided_book")
                    continue
                rows.extend(made)
        if n_mk == 0:
            skip("no_open_market_for_game")
    summary["rows"] = append_rows(rows, root)
    last_row = datetime.fromisoformat(st["_last_row_utc"]) if st.get("_last_row_utc") else None
    if summary["rows"]:
        last_row = now
        st["_last_row_utc"] = now.isoformat()
    started = [g for g in games if g.start <= now and g.milestone_id in blind]
    if blind and (started or len(blind) == len(games)) and not live:
        return finish("BLIND", f"live data unreadable for {len(blind)} of {len(games)} game(s): {sorted(set(blind.values()))}")
    if stale and not priceable:
        return finish("STALE", f"{stale} live game(s), newest play or fetch too old: no price made")
    status, detail = write_recency([g.milestone_id for g in live] if priceable else [], last_row, now)
    return finish(status, detail, priceable)


def health(root: Path, now: datetime) -> tuple[str, str]:
    p = root / PASS_LOG
    if not p.exists():
        return "IDLE", "no in-play pass logged yet"
    cut = now - timedelta(hours=24)
    from prediction_market_bot.io_jsonl import iter_lines   # W138.5: stream; only the last 24 h of passes is kept
    recent = []
    for l in iter_lines(p):
        if l.strip():
            x = json.loads(l)
            if datetime.fromisoformat(x["ts_utc"]) >= cut:
                recent.append(x)
    bad = [x for x in recent if x.get("recency") == "FAIL"]
    if bad:
        return "FAIL", f"{len(bad)} pass(es) in 24h with a live game and no row: last {bad[-1]['ts_utc']} ({bad[-1]['recency_detail']})"
    blind = [x for x in recent if x.get("recency") == "BLIND"]
    if recent and recent[-1].get("recency") == "CLOCK_UNVERIFIED":   # W142.6: a Q4 game was seen, no price made (timer unit not declared)
        return "BLIND", f"latest poll {recent[-1]['ts_utc']} saw a Q4 game but {ap.TIMER_ENV} is unset: clock unit unverified, no T5 row"
    if recent and recent[-1].get("recency") == "STALE":     # W176.1: the feed answers but the newest play is old
        return "BLIND", f"latest pass {recent[-1]['ts_utc']}: STALE feed ({recent[-1]['recency_detail']})"
    if recent and recent[-1].get("recency") == "BLIND":     # W140.1: the latest pass could not see the scoreboard at all
        return "BLIND", (f"{len(blind)} of {len(recent)} passes in 24h could not read the scoreboard; "
                         f"last {recent[-1]['ts_utc']} ({recent[-1].get('scoreboard_error')})")
    live = [x for x in recent if x.get("live_games")]
    rows = sum(x.get("rows", 0) for x in recent)
    tail = f"; {len(blind)} BLIND pass(es) in 24h" if blind else ""
    return ("OK", f"{len(recent)} passes, {len(live)} with live games, {rows} rows in 24h{tail}") if live else \
           ("IDLE", f"{len(recent)} passes in 24h, no live games{tail}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(SHADOW_DIR))
    ap.add_argument("--health", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root)
    if a.health:
        st, detail = health(root, datetime.now(timezone.utc))
        print(f"{st}: nfl_inplay {detail}")
        return 0
    if not enabled():
        print(f"{ENV_FLAG} is off: nothing fetched, nothing written")
        return 0
    src = source()
    if src == "apisports":
        print(json.dumps(run_pass_apisports(root, ApiSportsIo()), sort_keys=True))
    elif src == "kalshi":
        print(json.dumps(run_pass_kalshi(root, KalshiIo()), sort_keys=True))
    elif src == "espn":
        print(json.dumps(run_pass(root, Io()), sort_keys=True))
    else:
        print(f"{SOURCE_ENV}={src!r} is not a known source (espn | apisports | kalshi): nothing fetched, nothing written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
