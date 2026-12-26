"""C1 -- NBA box scores from API-NBA (API-Sports, v2.nba.api-sports.io), free plan (W141.7, SW-10 D5, GG-2036).

Why: ESPN 403s the box (GG-2033), the operator ruled no routing around it (12-03), and chose a permitted source with its own
terms: API-Sports on its free plan (100 requests / day, $0). Key: ``API_SPORTS_KEY`` (env, else the box ``.env``; never logged,
never in a URL, never in git; NFR-05).

Shape of the design
  * ``Budget``  -- per-UTC-day call counter on disk. Every attempt counts. Routine work stops at SOFT_CAP (60), nothing ever
    goes past HARD_CAP (90). The server's own ``x-ratelimit-requests-remaining`` header, when present, overrides the local count.
  * ``Client``  -- GET with the ``x-apisports-key`` header; one retry on a 5xx, none on 4xx/429; no other host.
  * cache       -- ``data/raw/nba_apisports/games.json``: one record per API game, the normalised stat lines and the
    ``retrieved_utc`` of the fetch. Fetched once, then both stores (box.json for the props engine, players_<season>.json for the
    player-points shadow) are derived from it, so the two jobs never pay twice.
  * ``to_espn_summary`` -- API stat lines -> the ESPN ``summary`` shape the two existing parsers already read, so a game from
    either source goes through the same code and means the same thing.
  * explicit id maps -- game: (ET date, home, away) <-> ESPN event id; player: normalised name (+ team) <-> ESPN athlete id,
    else ``ap:<api id>`` (a new id, never a guess).

Append-only: a game already in a store (any source) is never rewritten; arm rows are never touched.
Field names of the API payload follow the v2 documentation as remembered; ``scripts/nba_apisports_equality_proof.py`` is the
check against real responses and the parser raises on a payload missing a field rather than defaulting it.
"""
from __future__ import annotations

import json
import os
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Optional

from prediction_market_bot.atomic_io import atomic_write_text
from prediction_market_bot.c1_signal_ingestion import nba_ingest as N

HOST = "https://v2.nba.api-sports.io"
KEY_ENV = "API_SPORTS_KEY"
SOURCE = "apisports"
SOFT_CAP, HARD_CAP = 60, 90
CACHE_DIR = Path("data/raw/nba_apisports")
ET_OFFSET = timedelta(hours=5)          # the same fixed offset refresh() uses for "today" (ET dates, no DST rule needed in Dec-Feb)

# API-NBA tricodes -> Kalshi codes. Identity where they agree; an unmapped code raises (never drops).
API_TO_KALSHI = {c: c for c in N.KALSHI_TEAMS}
API_TO_KALSHI.update({"PHO": "PHX", "GS": "GSW", "NY": "NYK", "NO": "NOP", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS", "BRK": "BKN", "CHO": "CHA"})
# Known spelling differences ESPN displayName <-> API "first last" that normalisation does not remove. Filled from the equality proof.
# Read 12-04 from the 14 missed games vs the 311-game ESPN roster (same team, same surname; API-NBA's own spelling differs):
NAME_ALIASES: dict[str, str] = {"jamie jaquez": "jaime jaquez", "ron holland": "ronald holland", "ej harkless": "elijah harkless"}
_SUFFIX = {"jr", "sr", "ii", "iii", "iv", "v"}


class BudgetExhausted(RuntimeError):
    pass


class ApiSportsError(RuntimeError):
    pass


class NoKey(ApiSportsError):
    pass


# ---------------------------------------------------------------- key + budget
def load_key(env_file: Path = Path("/opt/prediction-market-bot/.env"), environ: Mapping[str, str] = os.environ) -> str:
    """The key from the environment, else from the one ``API_SPORTS_KEY=`` line of the box ``.env``. Never printed."""
    k = environ.get(KEY_ENV, "").strip()
    if not k and env_file.exists():
        for line in env_file.read_text().splitlines():   # ledger-read-ok: bounded JSON document / env file, not a ledger
            if line.startswith(KEY_ENV + "="):
                k = line.split("=", 1)[1].strip().strip("'\"")
    if not k:
        raise NoKey(f"{KEY_ENV} is not set")
    return k


class Budget:
    """Calls made today (UTC day; API-Sports resets at 00:00 UTC). One small JSON file, atomic writes."""

    soft_cap, hard_cap = SOFT_CAP, HARD_CAP     # W142.6: class attributes so the NFL budget (own file, own caps) subclasses this

    def __init__(self, path: Path, now: Callable[[], datetime] = lambda: datetime.now(timezone.utc)) -> None:
        self.path, self._now = path, now

    def _load(self) -> dict:
        today = self._now().date().isoformat()
        try:
            d = json.loads(self.path.read_text())   # ledger-read-ok: bounded JSON document / env file, not a ledger
        except (OSError, ValueError):
            d = {}
        return d if d.get("day_utc") == today else {"day_utc": today, "used": 0, "log": []}

    def used(self) -> int:
        return int(self._load()["used"])

    def spend(self, what: str, routine: bool = True) -> int:
        d = self._load()
        cap = self.soft_cap if routine else self.hard_cap
        if d["used"] >= cap:
            raise BudgetExhausted(f"{d['used']} calls used today (UTC {d['day_utc']}); {'soft' if routine else 'hard'} cap {cap}")
        d["used"] += 1
        d["log"] = (d["log"] + [what])[-self.hard_cap:]
        self.path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self.path, json.dumps(d, sort_keys=True))
        return d["used"]

    def sync_remaining(self, remaining: int, limit: int = 100) -> None:
        """The server's count wins when it is higher than ours (another job, a manual call)."""
        d = self._load()
        server_used = max(0, limit - remaining)
        if server_used > d["used"]:
            d["used"] = server_used
            self.path.parent.mkdir(parents=True, exist_ok=True)
            atomic_write_text(self.path, json.dumps(d, sort_keys=True))


class Client:
    HOST = HOST              # W142.6: the NFL client subclasses this with its own host (same key, own 100 / day)
    MIN_GAP_S = 6.5          # free plan: 10 requests / minute (read 12-04); 6.5 s keeps a margin

    def __init__(self, key: str, budget: Budget, opener: Callable = urllib.request.urlopen, sleep: Callable = time.sleep,
                 min_gap_s: Optional[float] = None, clock: Callable = time.monotonic) -> None:
        self._key, self.budget, self._open, self._sleep = key, budget, opener, sleep
        self._gap, self._clock, self._last = (self.MIN_GAP_S if min_gap_s is None else min_gap_s), clock, None

    def _pace(self) -> None:
        if self._last is not None and self._gap:
            wait = self._gap - (self._clock() - self._last)
            if wait > 0:
                self._sleep(wait)
        self._last = self._clock()

    def get(self, path: str, params: Optional[Mapping[str, Any]] = None, routine: bool = True) -> dict:
        qs = ("?" + urllib.parse.urlencode(params)) if params else ""
        url = f"{self.HOST}{path}{qs}"
        for attempt in range(3):
            self._pace()
            self.budget.spend(f"{path}{qs}", routine)
            req = urllib.request.Request(url, headers={"x-apisports-key": self._key, "Accept": "application/json"})
            try:
                with self._open(req, timeout=30) as r:
                    rem = r.headers.get("x-ratelimit-requests-remaining") if getattr(r, "headers", None) else None
                    body = json.loads(r.read())
            except urllib.error.HTTPError as e:
                if e.code >= 500 and attempt == 0:
                    self._sleep(2)
                    continue
                raise ApiSportsError(f"HTTP {e.code} on {path}") from None      # never echo the URL/headers (key)
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                if attempt == 0:
                    self._sleep(2)
                    continue
                raise ApiSportsError(f"network error on {path}: {type(e).__name__}") from None
            if rem is not None and str(rem).isdigit():
                self.budget.sync_remaining(int(rem))
            errs = body.get("errors")
            if errs and "rateLimit" in json.dumps(errs) and attempt < 2:
                self._sleep(62)                         # per-minute limit: wait the minute out, retry (the attempt is counted)
                continue
            if errs:                                    # API-Sports reports quota / key problems in the body with HTTP 200
                raise ApiSportsError(f"API errors on {path}: {json.dumps(errs)[:200]}")
            return body
        raise ApiSportsError(f"no response on {path}")

    def status(self) -> dict:
        """Plan and requests used today, nothing else (the account block carries a name and e-mail: dropped here)."""
        r = self.get("/status", routine=False).get("response") or {}
        r = r[0] if isinstance(r, list) and r else r
        sub, req = (r.get("subscription") or {}), (r.get("requests") or {})
        return {"plan": sub.get("plan"), "active": sub.get("active"), "requests_today": req.get("current"), "limit_day": req.get("limit_day")}


# ---------------------------------------------------------------- normalisation + maps
def norm_name(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower().replace("-", " ")
    s = re.sub(r"[^a-z0-9 ]", "", s)
    toks = [t for i, t in enumerate(s.split()) if i == 0 or t not in _SUFFIX]      # a suffix is never the first token ("V. Edgecombe")
    k = " ".join(toks)
    return NAME_ALIASES.get(k, k)


def api_code(c: str) -> str:
    try:
        return API_TO_KALSHI[c]
    except KeyError:
        raise ApiSportsError(f"unmapped API-NBA team code {c!r}") from None


def et_date(start_utc: str) -> str:
    return (datetime.fromisoformat(start_utc.replace("Z", "+00:00")) - ET_OFFSET).date().isoformat()


def _minutes(v: Any) -> float:
    if v in (None, "", "-", "--"):     # "-" killed two refreshes on the box (GG-2194)
        return 0.0
    s = str(v)
    if ":" in s:
        m, sec = s.split(":")[:2]
        return float(m) + float(sec) / 60
    return float(s)


def _need(d: Mapping, k: str, ctx: str) -> Any:
    if k not in d:
        raise ApiSportsError(f"{ctx}: field {k!r} missing from payload")
    return d[k]


def parse_game(g: Mapping[str, Any]) -> Optional[dict]:
    """One /games item -> {api_id, start_utc, et_date, home, away, home_pts, away_pts, final}. None for a non-NBA pairing."""
    t = g["teams"]
    hc, ac = (t["home"] or {}).get("code"), (t["visitors"] or {}).get("code")
    if hc not in API_TO_KALSHI or ac not in API_TO_KALSHI:
        return None                                     # exhibition / all-star / non-NBA club
    st = g.get("status") or {}
    final = str(st.get("long", "")).lower() == "finished" or st.get("short") == 3
    sc = g.get("scores") or {}
    start = (g.get("date") or {}).get("start")
    if not start:
        raise ApiSportsError(f"game {g.get('id')}: no start time")
    return {"api_id": int(g["id"]), "start_utc": start, "et_date": et_date(start), "home": api_code(hc), "away": api_code(ac),
            "home_pts": (sc.get("home") or {}).get("points"), "away_pts": (sc.get("visitors") or {}).get("points"), "final": bool(final),
            "stage": g.get("stage"), "league": g.get("league")}


def parse_stat_lines(resp: list[Mapping[str, Any]]) -> list[dict]:
    out = []
    for i, r in enumerate(resp):
        ctx = f"stat line {i}"
        p, t = _need(r, "player", ctx), _need(r, "team", ctx)
        out.append({"api_player_id": int(p["id"]), "name": f"{p.get('firstname', '')} {p.get('lastname', '')}".strip(), "team": api_code(t["code"]),
                    "min": _minutes(r.get("min")), "points": float(_need(r, "points", ctx) or 0), "rebounds": float(_need(r, "totReb", ctx) or 0),
                    "assists": float(_need(r, "assists", ctx) or 0), "tpm": float(_need(r, "tpm", ctx) or 0), "tpa": float(r.get("tpa") or 0),
                    "fgm": float(r.get("fgm") or 0), "fga": float(_need(r, "fga", ctx) or 0)})
    return out


class NameIndex:
    """normalised name -> ESPN displayName / athlete id, built from what is already stored (never invented).

    API-NBA spells some players differently from ESPN ("B. Burries", "Hezonja Mario"). ``resolve`` maps an API name to the ESPN
    displayName of the same team, by three explicit rules in order: (1) exact normalised name; (2) the same set of name tokens in any
    order; (3) first initial + the rest equal, accepted only when exactly one player on that team fits. No fit: the API's own spelling
    is kept (a new player), never a guess."""

    def __init__(self) -> None:
        self.display: dict[tuple[str, str], str] = {}       # (team, norm) -> ESPN displayName
        self.ids: dict[str, set] = {}                        # norm -> {ESPN athlete id}
        self._by_team: dict[str, list] = {}

    def add_display(self, team: str, name: str) -> None:
        k = (team, norm_name(name))
        if k not in self.display:
            self.display[k] = name
            self._by_team.setdefault(team, []).append((norm_name(name), name))

    def add_id(self, name: str, pid: str) -> None:
        if not str(pid).startswith("ap:"):
            self.ids.setdefault(norm_name(name), set()).add(str(pid))

    def resolve(self, team: str, api_name: str) -> Optional[str]:
        n = norm_name(api_name)
        if (team, n) in self.display:
            return self.display[(team, n)]
        toks = sorted(n.split())
        same = [d for k, d in self._by_team.get(team, []) if sorted(k.split()) == toks]
        if len(same) == 1:
            return same[0]
        compact = n.replace(" ", "")                           # API drops hyphens: "Jackson-Davis" -> "JacksonDavis"
        same = [d for k, d in self._by_team.get(team, []) if k.replace(" ", "") == compact]
        if len(same) == 1:
            return same[0]
        t = n.split()
        if t and len(t[0]) == 1:                             # "b burries": initial + rest
            fits = [d for k, d in self._by_team.get(team, []) if k.split()[0][:1] == t[0] and k.split()[1:] == t[1:]]
            if len(fits) == 1:
                return fits[0]
        return None

    def display_for(self, team: str, api_name: str) -> str:
        return self.resolve(team, api_name) or api_name

    def id_for(self, api_name: str, api_id: int, team: Optional[str] = None) -> str:
        r = self.resolve(team, api_name) if team else None
        c = self.ids.get(norm_name(r or api_name), set())
        return next(iter(c)) if len(c) == 1 else f"ap:{api_id}"


def index_from_box(box: Mapping[str, Any], idx: Optional[NameIndex] = None) -> NameIndex:
    idx = idx or NameIndex()
    for g in box.values():
        for t in (g.get("box") or {}).get("players", []):
            code = N.kalshi_code(t["team"]["abbreviation"])
            for blk in t.get("statistics", []):
                for a in blk.get("athletes", []):
                    ath = a.get("athlete") or {}
                    if ath.get("displayName"):
                        idx.add_display(code, ath["displayName"])
                        if ath.get("id"):
                            idx.add_id(ath["displayName"], ath["id"])
    return idx


def index_from_players(store: Mapping[str, Any], idx: Optional[NameIndex] = None) -> NameIndex:
    idx = idx or NameIndex()
    for g in store.get("games", {}).values():
        for r in g.get("rows", []):
            idx.add_display(r["team"], r["name"])
            idx.add_id(r["name"], r["player_id"])
    return idx


KEYS = ["minutes", "fieldGoalsMade-fieldGoalsAttempted", "points", "rebounds", "assists", "threePointFieldGoalsMade-threePointFieldGoalsAttempted"]


def _fmt(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else str(x)


def to_espn_summary(game: Mapping[str, Any], lines: list[Mapping[str, Any]], idx: NameIndex, home_code: Optional[str] = None) -> dict:
    """API game + stat lines -> ``{"boxscore": {"players": [...]}}`` in ESPN's summary shape. DNP players (0 minutes) are kept with
    ``didNotPlay`` so the parsers decide what counts, exactly as for ESPN."""
    by_team: dict[str, list] = {}
    for ln in lines:
        by_team.setdefault(ln["team"], []).append(ln)
    players = []
    for code in (game["away"], game["home"]):
        ath = []
        for ln in by_team.get(code, []):
            dnp = ln["min"] <= 0
            ath.append({"athlete": {"id": idx.id_for(ln["name"], ln["api_player_id"], code), "displayName": idx.display_for(code, ln["name"]), "jersey": ""},
                        "didNotPlay": dnp,
                        "stats": [] if dnp else [_fmt(int(ln["min"] + 0.5)), f"{_fmt(ln['fgm'])}-{_fmt(ln['fga'])}", _fmt(ln["points"]), _fmt(ln["rebounds"]),
                                                 _fmt(ln["assists"]), f"{_fmt(ln['tpm'])}-{_fmt(ln['tpa'])}"]})
        players.append({"team": {"abbreviation": code}, "statistics": [{"keys": KEYS, "athletes": ath}]})
    return {"boxscore": {"players": players}}


def box_entry(game: Mapping[str, Any], summary: Mapping[str, Any], retrieved_utc: str) -> dict:
    """The ``box.json`` record (same keys the props forecaster's ``parse_box`` reads) plus source and retrieved_utc."""
    return {"date": game["et_date"], "box": summary["boxscore"], "source": SOURCE, "retrieved_utc": retrieved_utc, "api_game_id": game["api_id"],
            "hdr": [f"{game['home']}:home:{game['home_pts']}", f"{game['away']}:away:{game['away_pts']}"]}


# ---------------------------------------------------------------- cache
def cache_path(root: Path = CACHE_DIR) -> Path:
    return root / "games.json"


def load_cache(root: Path = CACHE_DIR) -> dict:
    try:
        return json.loads(cache_path(root).read_text())   # ledger-read-ok: bounded JSON document / env file, not a ledger
    except (OSError, ValueError):
        return {"games": {}, "dates_listed": {}}


def save_cache(c: dict, root: Path = CACHE_DIR) -> None:
    root.mkdir(parents=True, exist_ok=True)
    atomic_write_text(cache_path(root), json.dumps(c, sort_keys=True))


def utc_dates_for(et_from: date, et_to: date) -> list[str]:
    """UTC calendar dates that can hold a game of an ET date in [et_from, et_to]: an evening ET game starts the next UTC day."""
    d, out = et_from, []
    while d <= et_to + timedelta(days=1):
        out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def sync_cache(client: Client, now: datetime, et_from: date, et_to: date, skip: Callable[[dict], bool] = lambda g: False,
               root: Path = CACHE_DIR, max_games: int = 40) -> dict:
    """List games for the UTC dates that cover [et_from, et_to] and fetch the stat lines of every finished game that is not cached and
    that ``skip`` (already in the store) does not exclude. Saves after every game. Stops cleanly at the soft cap. Returns a report."""
    cache = load_cache(root)
    rep = {"listed_dates": 0, "fetched_games": 0, "skipped_in_store": 0, "stopped": None, "calls_used": None}
    try:
        for d in utc_dates_for(et_from, et_to):
            done = cache["dates_listed"].get(d)
            if done and done.get("all_final") and done.get("retrieved_utc", "") > f"{d}T23:59:59":     # listed after the day ended: settled
                continue
            try:
                resp = client.get("/games", {"date": d}).get("response") or []
            except ApiSportsError as e:
                # Free plan serves only a rolling ~3-day date window (read 12-04: "try from 2026-12-03 to 2026-12-05"). A date outside it
                # is a plan limit, not a failure: record it, keep the dates inside the window.
                if "do not have access to this date" in str(e):
                    rep.setdefault("plan_blocked_dates", []).append(d)
                    continue
                raise
            parsed = [p for p in (parse_game(g) for g in resp) if p]
            rep["listed_dates"] += 1
            cache["dates_listed"][d] = {"retrieved_utc": now.isoformat(), "all_final": all(p["final"] for p in parsed), "n": len(parsed)}
            for p in parsed:
                rec = cache["games"].get(str(p["api_id"]))
                if rec is None:
                    cache["games"][str(p["api_id"])] = {**p, "lines": None, "retrieved_utc": None}
                else:
                    rec.update({k: v for k, v in p.items()})
            save_cache(cache, root)
        for gid, rec in sorted(cache["games"].items(), key=lambda kv: kv[1]["start_utc"]):
            if not rec["final"] or rec.get("lines") is not None or not (et_from.isoformat() <= rec["et_date"] <= et_to.isoformat()):
                continue
            if skip(rec):
                rep["skipped_in_store"] += 1
                continue
            if rep["fetched_games"] >= max_games:
                rep["stopped"] = "max_games"
                break
            resp = client.get("/players/statistics", {"game": rec["api_id"]}).get("response")
            if resp is None:
                raise ApiSportsError(f"game {rec['api_id']}: no response block")
            rec["lines"] = parse_stat_lines(resp)
            rec["retrieved_utc"] = datetime.now(timezone.utc).isoformat()
            rep["fetched_games"] += 1
            save_cache(cache, root)
    except BudgetExhausted as e:
        rep["stopped"] = f"budget: {e}"
    rep["calls_used"] = client.budget.used()
    return rep


# ---------------------------------------------------------------- store appenders (append-only)
def append_box(store_path: Path, cache: Mapping[str, Any]) -> dict:
    """Add cached finished games that ``box.json`` does not hold (matched by ET date + pair, any source). Existing entries untouched."""
    box = json.loads(store_path.read_text()) if store_path.exists() else {}   # ledger-read-ok: bounded JSON document / env file, not a ledger
    have = set()
    for g in box.values():
        try:
            h = {x.split(":")[1]: N.kalshi_code(x.split(":")[0]) for x in g["hdr"]}
            have.add((g["date"], h["home"], h["away"]))
        except (KeyError, IndexError):
            continue
    idx = index_from_box(box)
    added = []
    for rec in sorted(cache["games"].values(), key=lambda r: r["start_utc"]):
        if rec.get("lines") is None or (rec["et_date"], rec["home"], rec["away"]) in have:
            continue
        key = f"{SOURCE}:{rec['api_id']}"
        if key in box:
            continue
        box[key] = box_entry(rec, to_espn_summary(rec, rec["lines"], idx), rec["retrieved_utc"])
        added.append(key)
    if added:
        atomic_write_text(store_path, json.dumps(box))
    return {"added": added, "box_games": len(box)}


def append_players(season: int, cache: Mapping[str, Any], root: Path = N.RAW_DIR) -> dict:
    """Add cached finished games to ``players_<season>.json`` and the scoreboard store ``games_<season>.json`` (which the player-points
    shadow joins on; a synthetic record marked ``source``). Existing games untouched."""
    from prediction_market_bot.c1_signal_ingestion import nba_player_ingest as P
    store, sb = P.load_players(season, root), N.load_season(season, root)
    # "have" = a game the players store already holds rows for. A scoreboard entry that never completed (ESPN blocked since 12-02, so
    # those games sit as scheduled) is not a stored game.
    have = {(et_date(g["start_time_utc"]), g["home"], g["away"]) for gid, g in sb["games"].items() if gid in store["games"]}
    idx = index_from_players(store)
    added = []
    for rec in sorted(cache["games"].values(), key=lambda r: r["start_utc"]):
        if rec.get("lines") is None or (rec["et_date"], rec["home"], rec["away"]) in have:
            continue
        if not (rec["stage"] in (None, 2) or str(rec.get("stage")) == "2"):
            continue                                    # regular season only, as the ESPN path (N.REGULAR)
        key = f"{SOURCE}:{rec['api_id']}"
        rows = P.parse_summary(to_espn_summary(rec, rec["lines"], idx), rec["home"], rec["away"])
        for r in rows:
            r["source"], r["retrieved_utc"] = SOURCE, rec["retrieved_utc"]
        store["games"][key] = {"fetched_at_utc": rec["retrieved_utc"], "retrieved_utc": rec["retrieved_utc"], "source": SOURCE,
                               "start_time_utc": rec["start_utc"], "rows": rows}
        sb["games"][key] = {"game_id": key, "start_time_utc": rec["start_utc"], "season": season, "season_type": N.REGULAR, "state": "STATUS_FINAL",
                            "completed": True, "neutral_site": False, "home": rec["home"], "away": rec["away"], "home_score": rec["home_pts"],
                            "away_score": rec["away_pts"], "source": SOURCE, "retrieved_utc": rec["retrieved_utc"]}
        added.append(key)
    if added:
        P.save_players(store, root)
        N.save_season(sb, root)
    return {"added": added, "players_games": len(store["games"])}


def source_selected(environ: Mapping[str, str] = os.environ) -> bool:
    """PM_NBA_BOX_SOURCE: ``espn`` (default; nothing changes) or ``apisports``."""
    v = environ.get("PM_NBA_BOX_SOURCE", "espn").strip().lower()
    if v not in ("espn", SOURCE):
        raise ApiSportsError(f"PM_NBA_BOX_SOURCE={v!r}: expected 'espn' or 'apisports'")
    return v == SOURCE


def missing_since(box_path: Path, default_from: date) -> date:
    """ET date to start from: the day after the newest game already in ``box.json`` minus one (a late finish), floored at ``default_from``."""
    try:
        box = json.loads(box_path.read_text())   # ledger-read-ok: bounded JSON document / env file, not a ledger
        last = max(date.fromisoformat(g["date"]) for g in box.values())
    except (OSError, ValueError):
        return default_from
    return max(default_from, last - timedelta(days=1))


def _have_box(box_path: Path) -> set:
    have: set = set()
    if box_path and box_path.exists():
        for g in json.loads(box_path.read_text()).values():   # ledger-read-ok: bounded JSON document / env file, not a ledger
            try:
                h = {x.split(":")[1]: N.kalshi_code(x.split(":")[0]) for x in g["hdr"]}
                have.add((g["date"], h["home"], h["away"]))
            except (KeyError, IndexError):
                pass
    return have


def _have_players(season: int, raw: Path) -> set:
    from prediction_market_bot.c1_signal_ingestion import nba_player_ingest as P
    sb, store = N.load_season(season, raw)["games"], P.load_players(season, raw)["games"]
    return {(et_date(g["start_time_utc"]), g["home"], g["away"]) for gid, g in sb.items() if gid in store}


def players_missing_since(season: int, raw: Path, default_from: date) -> date:
    from prediction_market_bot.c1_signal_ingestion import nba_player_ingest as P
    sb, store = N.load_season(season, raw)["games"], P.load_players(season, raw)["games"]
    ds = [date.fromisoformat(et_date(g["start_time_utc"])) for gid, g in sb.items() if gid in store]
    return max(default_from, max(ds) - timedelta(days=1)) if ds else default_from


def run_sync(now: datetime, box_path: Optional[Path] = None, season: Optional[int] = None, raw: Path = N.RAW_DIR, cache_root: Path = CACHE_DIR,
             client: Optional[Client] = None, since: Optional[date] = None, season_start: date = date(2026, 10, 21)) -> dict:
    """The one entry point both existing jobs call when PM_NBA_BOX_SOURCE=apisports (the props refresh passes ``box_path``, the player
    backfill passes ``season``). Fetch what the asked-for stores lack, append to them. Never raises on a budget stop or an API error:
    it reports and leaves the stores as they were."""
    et_to = (now - ET_OFFSET).date()
    if since is None:
        since = missing_since(box_path, season_start) if box_path else (players_missing_since(season, raw, season_start) if season is not None else et_to - timedelta(days=3))
    rep: dict[str, Any] = {"source": SOURCE, "et_from": since.isoformat(), "et_to": et_to.isoformat()}
    try:
        client = client or Client(load_key(), Budget(cache_root / "budget.json"))
        have = (_have_box(box_path) if box_path else set()) if season is None else _have_players(season, raw)
        rep["sync"] = sync_cache(client, now, since, et_to, skip=lambda r: (r["et_date"], r["home"], r["away"]) in have, root=cache_root)
        cache = load_cache(cache_root)
        if box_path:
            rep["box"] = append_box(box_path, cache)
        if season is not None:
            rep["players"] = append_players(season, cache, raw)
    except (ApiSportsError, BudgetExhausted) as e:
        rep["error"] = str(e)
    return rep
