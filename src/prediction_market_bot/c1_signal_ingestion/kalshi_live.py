"""W176.1: one live-state reader for NFL, NBA and NHL on Kalshi's public API (no key). Spec: 12_EXPLORATORY/w176_1_kalshi_live/SPEC.md.

Fails closed: an unknown status, provider or shape is a typed, counted reason (BLIND), never a guessed state. Status comes from LIVE DATA,
never from the milestone's status field, which lags. Parsers are pure; only :class:`KalshiLive` touches the network."""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Optional

BASE = "https://api.elections.kalshi.com/trade-api/v2"
STALE_PLAY_S = 300.0
STALE_FETCH_S = 90.0
CLOCK_MIN_S, CLOCK_MAX_S = 2 * 3600, 5 * 3600
CLOCK_MAX_GAP_S = 2700.0

SPORTS: dict[str, dict[str, Any]] = {
    "NFL": {"milestone": "football_game", "type": "football_game", "league": "NFL", "periods": 4, "period_s": 900,
            "providers": ("statsperform",), "game_series": "KXNFLGAME"},
    "NBA": {"milestone": "basketball_game", "type": "basketball_game", "league": "NBA", "periods": 4, "period_s": 720,
            "providers": ("txodds", "statsperform"), "game_series": "KXNBAGAME"},
    "NHL": {"milestone": "hockey_match", "type": "hockey_match", "league": "NHL", "periods": 3, "period_s": 1200,
            "providers": ("statsperform",), "game_series": "KXNHLGAME"},
}
_STATUS = {"scheduled": "pre", "created": "pre", "not_started": "pre",
           "live": "live", "inprogress": "live", "in_progress": "live",
           "halftime": "break", "intermission": "break",
           "closed": "final", "complete": "final", "final": "final", "finished": "final"}


class LiveError(Exception):
    """kind: http | rate_limited | unreachable | bad_json | unknown_shape | unknown_provider | unknown_status | no_score."""

    def __init__(self, kind: str, detail: str = ""):
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind, self.detail = kind, detail


@dataclass(frozen=True)
class Game:
    sport: str
    milestone_id: str
    event_ticker: str          # the winner-market event, e.g. KXNFLGAME-26DEC21NEKC
    start: datetime
    home_team_id: str
    away_team_id: str
    home: str = ""             # Kalshi ticker codes, filled from the winner markets (:func:`with_codes`)
    away: str = ""


@dataclass(frozen=True)
class LiveState:
    sport: str
    milestone_id: str
    event_ticker: str
    home: str
    away: str
    status: str                        # pre | live | break | final
    period: int
    secs_left_period: float
    secs_left_reg: float               # 0 in overtime
    home_score: int
    away_score: int
    possession: str                    # home | away | ""
    down: int                          # NFL; 0 = none
    distance: int
    yards_to_endzone: Optional[int]
    strength: str                      # NHL
    provider: str
    provider_time: Optional[float]     # epoch s of the newest event, as the source stamped it
    wall_clock_source: Optional[str]
    fetch_time: float                  # epoch s, our clock

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Play:
    period: int
    clock_s: float
    home_score: int
    away_score: int
    play_type: str
    wall_clock: Optional[float]
    wall_clock_source: Optional[str]
    possession_team_id: str
    description: str
    down: int
    distance: int
    play_id: str
    sequence: int


# ------------------------------------------------------------------ pure parsers
def parse_clock(text: Any) -> Optional[float]:
    m = re.fullmatch(r"\s*(?:(\d{1,2}):)?(\d{1,2}(?:\.\d+)?)\s*", str(text if text is not None else ""))
    if not m:
        return None
    return int(m.group(1) or 0) * 60 + float(m.group(2))


def _int(x: Any) -> Optional[int]:
    try:
        return int(x)
    except (TypeError, ValueError):
        return None


def parse_games(payload: dict, sport: str) -> list[Game]:
    """Milestones of one league. A row without an event ticker or team ids is skipped (it cannot be matched to a market)."""
    if not isinstance(payload, dict) or not isinstance(payload.get("milestones"), list):
        raise LiveError("unknown_shape", "milestones")
    spec, out = SPORTS[sport], []
    for m in payload["milestones"]:
        d = m.get("details") or {}
        tickers = [d.get("main_game_event_ticker"), *(m.get("primary_event_tickers") or []), *(m.get("related_event_tickers") or [])]
        ev = next((t for t in tickers if t and t.startswith(spec["game_series"] + "-")), "")   # older milestones carry only the lists
        if d.get("league") != spec["league"] or not ev:
            continue
        if not (d.get("home_team_id") and d.get("away_team_id") and m.get("start_date")):
            continue
        out.append(Game(sport, m["id"], ev, datetime.fromisoformat(m["start_date"].replace("Z", "+00:00")),
                        d["home_team_id"], d["away_team_id"]))
    return out


def with_codes(game: Game, winner_tickers: list[str]) -> Optional[Game]:
    """Home/away codes from the winner-market suffixes: the event body is <date><AWAY><HOME>."""
    body = game.event_ticker.split("-", 1)[1]
    codes = [t.rpartition("-")[2] for t in winner_tickers if t.startswith(game.event_ticker + "-")]
    for h in codes:
        for a in codes:
            if h != a and body.endswith(a + h):
                return replace(game, home=h, away=a)
    return None


def parse_live(payload: dict, game: Game, fetch_time: float) -> LiveState:
    """One live_data object (the item under "live_data", or one item of "live_datas")."""
    spec = SPORTS[game.sport]
    d = (payload or {}).get("details")
    if not isinstance(d, dict) or payload.get("type") != spec["type"]:
        raise LiveError("unknown_shape", f"type={(payload or {}).get('type')}")
    provider = d.get("provider") or ""
    status = _STATUS.get(str(d.get("status", "")).strip().lower())
    if status is None:
        raise LiveError("unknown_status", str(d.get("status")))
    # A game not yet started may name no provider. Some finished games of early September 2026 name none either: accepted for replay
    # only (same shape). Live NFL games name none (seen live 2026-12-25 01:46Z, HOU at PHI): accepted when quarter, clock and situation are
    # there. Any other sport's LIVE game, and any NAMED provider we have not seen, is still refused.
    unnamed_live_nfl = (provider == "" and game.sport == "NFL" and status in ("live", "break") and _int(d.get("quarter")) is not None
                        and "clock" in d and isinstance(d.get("situation"), dict))
    if provider not in spec["providers"] and not (provider == "" and status in ("pre", "final")) and not unnamed_live_nfl:
        raise LiveError("unknown_provider", provider)
    home_score, away_score = _int(d.get("home_points")), _int(d.get("away_points"))
    if home_score is None or away_score is None:
        raise LiveError("no_score")
    football = game.sport == "NFL"
    period = _int(d.get("quarter" if football else "period"))
    clock = parse_clock(d.get("clock" if football else "period_remaining_time"))
    if status == "pre":
        period, clock = period or 1, spec["period_s"] if clock is None else clock
    if status in ("final", "break") and clock is None and not d.get("clock" if football else "period_remaining_time"):
        clock = 0.0                                        # a finished game may report an empty clock
    if period is None or clock is None:
        raise LiveError("unknown_shape", "period or clock missing")
    n, per = spec["periods"], spec["period_s"]
    secs_reg = 0.0 if period > n else (n - period) * per + clock
    if status == "live" and clock <= 0:
        status = "break"                                   # a period has ended and the next has not started

    possession, down, distance, yte, strength = "", 0, 0, None, ""
    provider_time, wc_source = None, None
    if football:
        sit = d.get("situation") or {}
        poss_id = sit.get("possession_team_id")
        possession = "home" if poss_id == game.home_team_id else "away" if poss_id == game.away_team_id else ""
        down, distance = _int(sit.get("down")) or 0, _int(sit.get("yfd")) or 0
        line, side = _int(sit.get("yardline")), sit.get("side_team_id")
        if line is not None and possession:
            if line == 50:
                yte = 50
            elif side:                                     # own half: far from the end zone
                yte = 100 - line if side == poss_id else line
        lp = d.get("last_play") or {}
        provider_time, wc_source = lp.get("occurence_ts"), lp.get("occurence_ts_source")
    elif game.sport == "NBA":
        possession = d.get("possession") if d.get("possession") in ("home", "away") else ""
        provider_time = d.get("last_event_created_ts")
        wc_source = "last_event_created" if provider_time else None
    else:
        strength = str(d.get("play_strength") or "")
    if not provider_time:
        provider_time, wc_source = None, None
    return LiveState(game.sport, game.milestone_id, game.event_ticker, game.home, game.away, status, period, clock, secs_reg,
                     home_score, away_score, possession, down, distance, yte, strength, provider,
                     None if provider_time is None else float(provider_time), wc_source, fetch_time)


def stale_reason(state: LiveState, now: float) -> Optional[str]:
    if now - state.fetch_time > STALE_FETCH_S:
        return "fetch_old"
    if state.status == "live" and state.provider_time is not None and state.fetch_time - state.provider_time > STALE_PLAY_S:
        return "newest_play_old"
    return None


def _periods(payload: dict) -> list[dict]:
    p = ((payload or {}).get("pbp") or {}).get("periods")
    if not isinstance(p, list):
        raise LiveError("unknown_shape", "pbp.periods")
    return p


def parse_plays(payload: dict, sport: str, skipped: Optional[list] = None) -> list[Play]:
    """Every play, oldest first. NFL plays sit inside drives. A blank row (no clock, stamp or description) is skipped and
    added to `skipped`; any other play with no period or clock is an unknown shape."""
    want = {"NFL": "football_play", "NBA": "basketball_play", "NHL": "hockey_play"}[sport]
    out: list[Play] = []
    for per in _periods(payload):
        number = _int(per.get("period_number"))
        regulation = SPORTS[sport]["periods"]
        if per.get("period_type") == "overtime" and number is not None and number <= regulation:
            number += regulation  # some providers number overtime from 1
        events = per.get("events") or []
        if sport == "NFL":
            flat = []
            for e in events:
                flat.extend(e.get("plays") or [] if e.get("type") == "football_drive" else [e])
            events = flat
        # Rows arrive newest first, and 2025 NBA rows carry no sequence number, so put them in game order here.
        first, last = (parse_clock(events[0].get("clock")), parse_clock(events[-1].get("clock"))) if events else (None, None)
        if first is not None and last is not None and first < last:
            events = list(reversed(events))
        for e in events:
            if e.get("type") != want:
                raise LiveError("unknown_shape", f"event type {e.get('type')}")
            clock = parse_clock(e.get("clock"))
            if clock is None and not e.get("description") and not e.get("wall_clock"):
                if skipped is not None:
                    skipped.append(e.get("play_id") or "")
                continue
            if number is None or clock is None:
                raise LiveError("unknown_shape", "play without period or clock")
            wc = e.get("wall_clock")
            ptype = e.get("play_type") or e.get("event_type") or ("goal" if e.get("is_goal") else "")
            out.append(Play(number, clock, _int(e.get("home_points")) or 0, _int(e.get("away_points")) or 0, ptype,
                            float(wc) if wc else None, e.get("wall_clock_source") if wc else None,
                            e.get("possession") or e.get("attribution") or "", e.get("description") or "",
                            _int(e.get("down")) or 0, _int(e.get("yfd")) or 0, e.get("play_id") or "", _int(e.get("sequence")) or 0))
    out.sort(key=lambda x: (x.period, x.sequence))
    return out


def period_scores(plays: list[Play]) -> list[tuple[int, int]]:
    """Points (home, away) scored IN each period, from the running score on the plays (the highest seen by period end)."""
    out, ph, pa = [], 0, 0
    for n in range(1, max((p.period for p in plays), default=0) + 1):
        inp = [p for p in plays if p.period == n]
        h = max([p.home_score for p in inp] + [ph])
        a = max([p.away_score for p in inp] + [pa])
        out.append((h - ph, a - pa))
        ph, pa = h, a
    return out


def clock_usable(plays: list[Play]) -> bool:
    """A game's wall clock is usable only if first-to-last play is 2 to 5 hours, it never runs backwards and no two
    consecutive plays are more than CLOCK_MAX_GAP_S apart (finished games stamped `first_seen` pack most plays into under an
    hour and jump hours to the last ones, which passes a span-only test)."""
    ts = [p.wall_clock for p in plays if p.wall_clock is not None]
    if len(ts) < 2 or len(ts) < 0.9 * len(plays):
        return False
    return CLOCK_MIN_S <= ts[-1] - ts[0] <= CLOCK_MAX_S and all(0 <= b - a <= CLOCK_MAX_GAP_S for a, b in zip(ts, ts[1:]))


def on_floor(payload: dict) -> Optional[tuple[list[str], list[str]]]:
    """(home five, away five) from the newest NBA rotation entry, or None when the source states none. Rotations are newest first."""
    for per in sorted(_periods(payload), key=lambda p: -(_int(p.get("period_number")) or 0)):
        rot = per.get("rotations") or []
        if rot:
            home, away = rot[0].get("home") or [], rot[0].get("away") or []
            return (list(home), list(away)) if len(home) == 5 and len(away) == 5 else None
    return None


SCRIMMAGE = ("rush", "pass", "sack")


def flow_input(plays: list[Play], period: int, secs_left_period: float, home_id: str, away_id: str,
               window_s: float = 300.0) -> dict[str, Any]:
    """NFL flow input, in words: points and scrimmage plays (rush, pass, sack) by each side in the last `window_s` seconds of
    game clock, read from the play list. A logged input only: no price uses it."""
    def elapsed(n: int, clock: float) -> float:
        return (n - 1) * 900.0 + (900.0 - clock)

    now_s = elapsed(period, secs_left_period)
    past = [p for p in plays if elapsed(p.period, p.clock_s) <= now_s]
    before = [p for p in past if elapsed(p.period, p.clock_s) < now_s - window_s]
    inside = past[len(before):]
    base_h, base_a = max([p.home_score for p in before] + [0]), max([p.away_score for p in before] + [0])
    snaps = [p.possession_team_id for p in inside if p.play_type in SCRIMMAGE]
    return {"flow_window_s": window_s,
            "flow_pts_home": max([p.home_score for p in past] + [0]) - base_h,
            "flow_pts_away": max([p.away_score for p in past] + [0]) - base_a,
            "flow_plays_home": snaps.count(home_id), "flow_plays_away": snaps.count(away_id)}


# ------------------------------------------------------------------ quotes and the pre-game line
def quote(m: dict) -> Optional[tuple[float, float]]:
    """(yes_bid, yes_ask) of a two-sided book, else None."""
    try:
        b, a = float(m.get("yes_bid_dollars")), float(m.get("yes_ask_dollars"))
    except (TypeError, ValueError):
        return None
    return (b, a) if 0 < b < a < 1 else None


def market_info(m: dict) -> tuple[str, Optional[float]]:
    """(team code or "", strike) from the ticker suffix and floor_strike."""
    mm = re.match(r"^([A-Z]*)(\d*)$", m["ticker"].rpartition("-")[2])
    if not mm:
        return "", None
    k = m.get("floor_strike")
    if k is None and mm.group(2):
        k = int(mm.group(2)) - 0.5
    return mm.group(1), None if k is None else float(k)


def _crossing(points: list[tuple[float, float]]) -> Optional[float]:
    pts = sorted(points)
    for (k0, p0), (k1, p1) in zip(pts, pts[1:]):
        if p0 >= 0.5 >= p1 and p0 != p1:
            return k0 + (p0 - 0.5) / (p0 - p1) * (k1 - k0)
    return None


def implied_margin(spread_markets: list[dict], home: str, away: str) -> Optional[float]:
    """Home expected margin: the strike at which P(home margin > k) = 0.5 on the two-sided ladder. None if the ladder never crosses."""
    pts = []
    for m in spread_markets:
        q, (team, k) = quote(m), market_info(m)
        if q is None or k is None or team not in (home, away):
            continue
        mid = (q[0] + q[1]) / 2
        pts.append((k, mid) if team == home else (-k, 1 - mid))
    return _crossing(pts)


def implied_total(total_markets: list[dict]) -> Optional[float]:
    pts = []
    for m in total_markets:
        q, (_, k) = quote(m), market_info(m)
        if q is not None and k is not None:
            pts.append((k, (q[0] + q[1]) / 2))
    return _crossing(pts)


# ------------------------------------------------------------------ network
class KalshiLive:
    """Paced (at most one request per ``min_gap_s``), one retry, typed failures. No custom User-Agent, no key."""

    def __init__(self, opener: Callable[..., Any] = urllib.request.urlopen, sleep: Callable[[float], None] = time.sleep,
                 monotonic: Callable[[], float] = time.monotonic, wall: Callable[[], float] = time.time, min_gap_s: float = 0.9):
        self._open, self._sleep, self._mono, self.wall, self._gap = opener, sleep, monotonic, wall, min_gap_s
        self._last: Optional[float] = None

    def get(self, path: str, params: Optional[list[tuple[str, Any]]] = None) -> dict:
        url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
        err: Optional[LiveError] = None
        for attempt in range(2):
            if attempt:
                self._sleep(2.0)
            if self._last is not None:
                wait = self._gap - (self._mono() - self._last)
                if wait > 0:
                    self._sleep(wait)
            self._last = self._mono()
            try:
                with self._open(url, timeout=15) as r:
                    return json.loads(r.read())
            except urllib.error.HTTPError as e:
                err = LiveError("rate_limited" if e.code == 429 else "http", f"{e.code} {path}")
                if e.code != 429 and e.code < 500:
                    break
            except ValueError:
                err = LiveError("bad_json", path)
            except (OSError, urllib.error.URLError) as e:
                err = LiveError("unreachable", f"{type(e).__name__} {path}")
        assert err is not None
        raise err

    def games(self, sport: str, now: datetime, back_h: float = 8.0, ahead_h: float = 24.0) -> list[Game]:
        """Games of one league that start within [now - back_h, now + ahead_h]; follows the cursor."""
        out: list[Game] = []
        cursor = ""
        start = (now - timedelta(hours=back_h)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        for _ in range(8):
            params = [("type", SPORTS[sport]["milestone"]), ("minimum_start_date", start), ("limit", 500)]
            js = self.get("/milestones", params + ([("cursor", cursor)] if cursor else []))
            out.extend(parse_games(js, sport))
            cursor = js.get("cursor") or ""
            starts = [m.get("start_date", "") for m in js.get("milestones", [])]
            if not cursor or not starts or min(starts) > (now + timedelta(hours=ahead_h)).strftime("%Y-%m-%dT%H:%M:%SZ"):
                break
        return [g for g in out if g.start <= now + timedelta(hours=ahead_h)]

    def live(self, games: list[Game]) -> tuple[dict[str, LiveState], dict[str, str]]:
        """All games in one batch call. Returns (states, blind reasons), both keyed by milestone id: every game is in exactly one."""
        states: dict[str, LiveState] = {}
        blind: dict[str, str] = {}
        for i in range(0, len(games), 50):
            chunk = games[i:i + 50]
            try:
                js = self.get("/live_data/batch", [("milestone_ids", g.milestone_id) for g in chunk])
                items = js.get("live_datas")
                if not isinstance(items, list):
                    raise LiveError("unknown_shape", "live_datas")
            except LiveError as e:
                blind.update({g.milestone_id: e.kind for g in chunk})
                continue
            by_id = {x.get("milestone_id"): x for x in items}
            fetched = self.wall()
            for g in chunk:
                if g.milestone_id not in by_id:
                    blind[g.milestone_id] = "not_in_batch"
                    continue
                try:
                    states[g.milestone_id] = parse_live(by_id[g.milestone_id], g, fetched)
                except LiveError as e:
                    blind[g.milestone_id] = e.kind
        return states, blind

    def game_stats(self, milestone_id: str) -> dict:
        return self.get(f"/live_data/milestone/{milestone_id}/game_stats")

    def markets(self, event_ticker: str) -> list[dict]:
        return self.get("/markets", [("event_ticker", event_ticker), ("status", "open"), ("limit", 200)]).get("markets", [])

    def series_markets(self, series: str, max_pages: int = 6) -> list[dict]:
        """Every open market of one series (all games), following the cursor."""
        out: list[dict] = []
        cursor = ""
        for _ in range(max_pages):
            params = [("series_ticker", series), ("status", "open"), ("limit", 1000)]
            js = self.get("/markets", params + ([("cursor", cursor)] if cursor else []))
            out.extend(js.get("markets", []))
            cursor = js.get("cursor") or ""
            if not cursor:
                return out
        raise LiveError("too_many_pages", series)
