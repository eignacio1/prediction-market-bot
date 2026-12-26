"""Vendored NBA regular-season tip times (W139.1 / GG-2033): the fallback for ``tips.json`` while ESPN 403s the box.

The 2026-27 schedule is fixed in advance, so tip times for upcoming games are a file in the repo, not a live fetch. The file
``data/reference/nba_schedule_2026_27.json`` is built once, by hand, by ``scripts/vendor_nba_schedule.py`` from the
sportsdataverse-data GitHub release (MIT; the same release feed ``nba_current_season`` already reads on the box). Nothing here
touches the network and no ESPN host is called.

Point in time: every entry carries the moment it became known. The base schedule is known from ``snapshot_utc``; a later
reschedule goes into ``amendments`` with its own ``known_at`` and applies only from that moment. ``tips_for(now)`` never
returns a tip, or a tip change, that was not yet known at ``now``.

W140.2 / GG-2040 refresh: ``refresh_amendments`` (called from ``run_nba_engine_props_shadow.refresh``, so inside an existing
cron, no new job) re-reads the same GitHub release file at most every ``MIN_CHECK_H`` hours and writes what changed (a moved
tip, a game added such as a Cup knockout slot filled in or a play-in game, a postponed or removed game) as amendments in
``data/raw/nba_props/schedule_amendments.json``, each stamped ``known_at`` = the moment this run retrieved it. The repo file is
never rewritten; ``tips_for`` applies a runtime amendment only from its ``known_at``. The source is the one the operator
accepted on 12-03 (SW-10 D1); no ESPN or NBA host is called.

Keys match ``tips.json``: ``"<ET date>|<code>|<code>"`` with the two Kalshi team codes sorted.
"""
from __future__ import annotations

import hashlib
import io
import json
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code

SOURCE_LABEL = "static_schedule_snapshot"
SOURCE_URL = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_nba_schedules/nba_schedule_2027.parquet"
MIN_CHECK_H = 6                                  # one GitHub download per 6 h at most, however many crons call refresh()
KEEP_SEASON_TYPES = (2, 3, 5)                    # regular season (incl. Cup rows), playoffs, play-in; never preseason (1)
DROP_STATUS = ("STATUS_POSTPONED", "STATUS_CANCELED")
HEALTHY_SHARE = 0.9                              # an upstream with fewer games than this share of the vendored file records no removals
DEFAULT_PATH = Path(__file__).resolve().parents[3] / "data" / "reference" / "nba_schedule_2026_27.json"


RUNTIME_PATH = Path(__file__).resolve().parents[3] / "data" / "raw" / "nba_props" / "schedule_amendments.json"


def _utc(s: str) -> datetime:
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def game_key(date_et: str, home: str, away: str) -> str:
    """``tips.json`` key from ESPN-style team abbreviations (mapped to Kalshi codes, sorted)."""
    return date_et + "|" + "|".join(sorted((kalshi_code(home), kalshi_code(away))))


def load(path: Optional[Path] = None) -> dict:
    return json.loads(Path(path or DEFAULT_PATH).read_text())  # ledger-read-ok: vendored schedule data/reference/nba_schedule_2026_27.json, committed to git (58 kB)


def load_runtime_amendments(path: Optional[Path] = None) -> list:
    """Amendments the refresh wrote at runtime (each with its own ``known_at``); [] if none / unreadable."""
    try:
        return list(json.loads(Path(path or RUNTIME_PATH).read_text()).get("amendments", []))
    except (OSError, ValueError, AttributeError):
        return []


def _view(now: datetime, d: dict, extra: Optional[list] = None) -> dict:
    """{tips.json key: (date_et, home, away, tip datetime, tip iso)} as known at ``now`` (base snapshot, then amendments by known_at)."""
    out: dict[str, tuple] = {}
    if _utc(d["snapshot_utc"]) <= now:
        for date_et, home, away, tip in d["games"]:
            out[game_key(date_et, home, away)] = (date_et, home, away, _utc(tip), tip)
    # amendments: newest known_at (<= now) wins per game; one that moves a game to another ET day also needs the old key dropped
    for a in sorted(list(d.get("amendments", [])) + list(extra or []), key=lambda r: r["known_at"]):
        if _utc(a["known_at"]) > now:
            continue
        out.pop(game_key(a["old_date_et"] if a.get("old_date_et") else a["date_et"], a["home"], a["away"]), None)
        if a.get("tip_utc"):
            out[game_key(a["date_et"], a["home"], a["away"])] = (a["date_et"], a["home"], a["away"], _utc(a["tip_utc"]), a["tip_utc"])
    return out


def tips_for(now: datetime, since_et: str, until_et: str, path: Optional[Path] = None, data: Optional[dict] = None,
             extra: Optional[list] = None) -> dict:
    """{tips.json key: ISO UTC tip} for games whose ET date is in [since_et, until_et], as known at ``now``.

    ``extra``: runtime amendments (``load_runtime_amendments``), applied like the file's own, each only from its ``known_at``.
    A missing file returns {} (the caller logs it): a fallback that is not there must not break the primary path."""
    try:
        d = data if data is not None else load(path)
    except (OSError, ValueError):
        return {}
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return {k: v[4] for k, v in _view(now, d, extra).items() if since_et <= v[0] <= until_et}


def normalize(rows: list[dict]) -> tuple[list, dict]:
    """Upstream schedule rows -> ([ET date, home, away, tip UTC] sorted, counts). Rows: date, home_abbreviation, away_abbreviation and
    optionally season_type / status_type_name. A TBD slot, a preseason row and a postponed / cancelled row are not games; two rows
    with the same (ET day, pair) are ambiguous and both dropped."""
    games, seen, c = [], {}, {"skipped_tbd": 0, "skipped_other": 0, "dropped_ambiguous": 0}
    for r in rows:
        if "TBD" in (r["home_abbreviation"], r["away_abbreviation"]):
            c["skipped_tbd"] += 1
            continue
        if "season_type" in r and int(r["season_type"]) not in KEEP_SEASON_TYPES or r.get("status_type_name") in DROP_STATUS:
            c["skipped_other"] += 1
            continue
        try:
            tip = _utc(str(r["date"]))
            d = et_date_of(tip)
            k = game_key(d, r["home_abbreviation"], r["away_abbreviation"])
        except (ValueError, KeyError):                 # an unparseable date or a team code the Kalshi map lacks: not a usable game
            c["skipped_other"] += 1
            continue
        seen[k] = seen.get(k, 0) + 1
        games.append([d, r["home_abbreviation"], r["away_abbreviation"], tip.strftime("%Y-%m-%dT%H:%MZ")])
    keep = sorted(g for g in games if seen[game_key(*g[:3])] == 1)
    c["dropped_ambiguous"] = len(games) - len(keep)
    return keep, c


def diff_amendments(known: dict, upstream: list, known_at: str, today_et: str, healthy: bool) -> list:
    """What upstream says that the schedule as known does not, for games on or after ``today_et``: added, retimed, removed.
    ``known`` is ``_view`` output. Removals are recorded only when ``healthy`` (a truncated upstream must not delete games)."""
    up = {game_key(d, h, a): (d, h, a, t) for d, h, a, t in upstream if d >= today_et}
    out = []
    for k, (d, h, a, t) in sorted(up.items()):
        old = known.get(k)
        if old is None:
            out.append({"kind": "added", "date_et": d, "home": h, "away": a, "tip_utc": t, "known_at": known_at})
        elif old[4] != t:
            out.append({"kind": "retimed", "date_et": d, "home": h, "away": a, "tip_utc": t, "old_tip_utc": old[4], "known_at": known_at})
    if healthy:
        for k, (d, h, a, _, t) in sorted(known.items()):
            if d >= today_et and k not in up:
                out.append({"kind": "removed", "date_et": d, "home": h, "away": a, "tip_utc": None, "old_tip_utc": t, "known_at": known_at})
    return out


def fetch_upstream(last_modified: Optional[str] = None, timeout: int = 40) -> tuple[Optional[bytes], Optional[str], str]:
    """(bytes | None, Last-Modified, status). 'not_modified' / 'ok' / 'error: ...'. One GET to a GitHub release asset; no retry."""
    req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "prediction-market-bot schedule-refresh"})
    if last_modified:
        req.add_header("If-Modified-Since", last_modified)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(), r.headers.get("Last-Modified"), "ok"
    except urllib.error.HTTPError as e:
        return None, last_modified, "not_modified" if e.code == 304 else f"error: HTTP {e.code}"
    except Exception as e:  # noqa: BLE001 - the fallback must never break the primary path
        return None, last_modified, f"error: {type(e).__name__}"


def refresh_amendments(now: datetime, path: Optional[Path] = None, fetch=None, data: Optional[dict] = None) -> dict:
    """Check upstream (at most every ``MIN_CHECK_H`` h) and append what changed to the runtime amendments file. Never raises.
    Returns a small status dict, also stored in the file (``last``), so the log line and the inventory can print it."""
    from prediction_market_bot.atomic_io import atomic_write_text
    p = Path(path or RUNTIME_PATH)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        st = json.loads(p.read_text()) if p.exists() else {}
    except (OSError, ValueError):
        st = {}
    st.setdefault("amendments", [])
    if st.get("checked_at") and now - _utc(st["checked_at"]) < timedelta(hours=MIN_CHECK_H):
        return {"checked": False, "reason": "interval", "amendments": len(st["amendments"])}
    try:
        d = data if data is not None else load()
        raw, lm, status = (fetch or fetch_upstream)(st.get("upstream_last_modified"))
        res = {"checked": True, "status": status, "new": 0, "amendments": len(st["amendments"])}
        if raw is not None:
            sha = hashlib.sha256(raw).hexdigest()
            if sha != st.get("source_sha256"):
                import pandas as pd
                df = pd.read_parquet(io.BytesIO(raw))
                cols = [c for c in ("date", "home_abbreviation", "away_abbreviation", "season_type", "status_type_name") if c in df.columns]
                up, counts = normalize(df[cols].astype(str).to_dict("records"))
                today_et = et_date_of(now)
                new = diff_amendments(_view(now, d, st["amendments"]), up, stamp, today_et, healthy=len(up) >= HEALTHY_SHARE * len(d["games"]))
                for a in new:
                    a["upstream_last_modified"] = lm
                st["amendments"] += new
                st.update(source_sha256=sha, upstream_games=len(up), upstream_counts=counts)
                res.update(new=len(new), kinds=sorted({a["kind"] for a in new}), amendments=len(st["amendments"]), upstream_games=len(up))
            else:
                res["status"] = "unchanged"
            st["upstream_last_modified"] = lm
        if not status.startswith("error"):            # an error is retried on the next run, not after 6 h
            st["checked_at"] = stamp
        st["last"] = res
        p.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(p, json.dumps(st))
        return res
    except Exception as e:  # noqa: BLE001
        return {"checked": False, "reason": f"error: {type(e).__name__}: {e}"[:200]}


def coverage(path: Optional[Path] = None) -> dict:
    """What the file holds: snapshot time, first / last ET date, game count, amendment count (for the inventory read)."""
    try:
        d = load(path)
    except (OSError, ValueError):
        return {"present": False}
    dates = [g[0] for g in d["games"]]
    return {"present": True, "snapshot_utc": d["snapshot_utc"], "games": len(dates), "first": min(dates), "last": max(dates),
            "amendments": len(d.get("amendments", [])), "runtime_amendments": len(load_runtime_amendments())}


def et_date_of(tip_utc: datetime) -> str:
    """ET calendar date of an instant (the date ESPN and the Kalshi event ticker use). Fixed-offset free: uses zoneinfo."""
    from zoneinfo import ZoneInfo
    return tip_utc.astimezone(ZoneInfo("America/New_York")).date().isoformat()


def window(now: datetime, days_ahead: int = 2) -> tuple[str, str]:
    """(today ET, today ET + days_ahead) as ET date strings; the same window ``refresh`` writes tips for."""
    t = (now - timedelta(hours=5)).date()          # ``refresh``'s own "today" (UTC-5), kept identical on purpose
    return t.isoformat(), (t + timedelta(days=days_ahead)).isoformat()


def fill_missing(games: list, now: datetime, season: int, path: Optional[Path] = None, extra: Optional[list] = None) -> list:
    """GG-2194: ``games`` (rows of the ESPN scoreboard store) plus every scheduled game of ``season`` that store lacks.

    ESPN has refused the box since 12-02. The store kept the 21 days it had fetched ahead, so the 15 cells that read it went silent after the
    12-24 slate, and the alarm, reading the same store, called it "no games". A game already in the store (same ET day and pair) is kept
    as it is; an added row is a scheduled game with no score and never enters a feature's history."""
    def key(g: dict) -> Optional[str]:                 # a torn row must not blind the alarms that load this
        ok = g.get("start_time_utc") and g.get("home") and g.get("away")
        return game_key_kalshi(et_date_of(_utc(g["start_time_utc"])), g["home"], g["away"]) if ok else None

    # GG-2195: since 12-03 a finished game sits in the store twice (ESPN's row that never completed + API-NBA's final), and the features counted
    # the same game as two, so "third game in four nights" was set for almost every team. The finished row stands for the game.
    final = {key(g) for g in games if g.get("completed")} - {None}
    games = [g for g in games if g.get("completed") or key(g) not in final]
    have = {key(g) for g in games}
    try:
        view = _view(now if now.tzinfo else now.replace(tzinfo=timezone.utc), load(path), load_runtime_amendments() if extra is None else extra)
    except (OSError, ValueError):
        return games
    add = [{"game_id": f"{SOURCE_LABEL}:{k}", "start_time_utc": tip, "season": season, "season_type": 2, "state": "STATUS_SCHEDULED", "completed": False,
            "neutral_site": False, "home": kalshi_code(h), "away": kalshi_code(a), "home_score": None, "away_score": None, "source": SOURCE_LABEL}
           for k, (_d, h, a, _t, tip) in sorted(view.items()) if k not in have]
    return list(games) + add


def game_key_kalshi(date_et: str, home: str, away: str) -> str:
    """``game_key`` for teams already in Kalshi codes (the scoreboard store's own)."""
    return date_et + "|" + "|".join(sorted((home, away)))
