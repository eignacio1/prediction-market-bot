"""W181.5: the second and third look at the board, near the start. CHALLENGER ONLY (no orders, Kelly 0). Installed by nothing.

The morning run (``run_board_engines.py``) simulates each game and saves its draws. This runner simulates nothing (NBA news aside): it asks
whether a game has entered a band with no row yet, and only then pulls that sport's quotes once and prices the SAVED draws, one game at a
time, through the existing ``run_board_challenger.py``. T2 is due 420 to 240 minutes before the start, T3 45 to 15 minutes before it.

Each row gets one extra key, ``near``: {band, minutes_to_start, draws_age_min, news, news_detail, move, move_since_first}. ``news`` is what changed since the
draws were simulated: NONE_SINCE_DRAWS (a source was read and says nothing newer), REPRICED (NBA: the existing late reprice re-simulated),
STALE_NEWS (news changed and these draws have not seen it) or NEWS_UNKNOWN (nothing recent was read). ``move`` = the mid since the game's
last look (``move``) and since the first quote kept, normally the morning's (``move_since_first``), over how many
minutes, at what spread; None when there is no earlier quote.

No run starts in the 15 minutes before a morning run, and no new game after 8 minutes, so the shared lock never costs the morning its
run. A band that closes with no row is written to the game's state file with its reason. Memory: this process imports the standard library only;
every step is its own process under ``run_board_engines``' lock and memory cap, and none starts under ``GATE_MB`` free. The schedule line
holds ``/tmp/board_engines.lock`` so it never runs beside the morning run. ``--now`` is for a replay.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import run_board_engines as E  # noqa: E402  (stdlib only)
from prediction_market_bot import io_jsonl as J  # noqa: E402  (stdlib only)
from prediction_market_bot.atomic_io import atomic_write_text  # noqa: E402  (stdlib only)
from prediction_market_bot.board_draws import legs as L  # noqa: E402  (stdlib only)

BANDS = {"T2": (240, 420), "T3": (15, 45)}      # minutes before the start a band's row is due: (last chance, first chance)
GATE_MB = 280                                   # the box's memory gate: no step starts under this much MemAvailable
RECENT_NEWS_S = 3 * 3600                        # an older capture cannot say "nothing has changed"
FORGET_AFTER = timedelta(days=3)                # the draws store's retention
SCRATCH = "board_near_"
MORNING_UTC = ((7, 5), (14, 30))                # the two installed morning runs (deploy/cron.board_engines); they skip if the lock is held
QUIET_MIN = 15                                  # no new run starts this close before one of them
MAX_RUN_S = 480                                 # no new game after this: the lock is free again before the next firing
CODE_ALIASES = {"nfl": {"JAX": "JAC", "LAR": "LA", "WSH": "WAS"}, "nhl": {"NJD": "NJ", "LAK": "LA", "SJS": "SJ", "TBL": "TB"}}
NEWS_KEYS = {"nfl": ("home_inactives", "away_inactives"), "nhl": ("home_goalie", "away_goalie", "home_status", "away_status")}


def stamp(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_ts(s) -> datetime:
    d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def draws_meta(path) -> dict:
    """The ``__meta__`` of one saved draws file, without numpy (a 0-d unicode array inside the zip)."""
    with zipfile.ZipFile(path) as z, z.open("__meta__.npy") as f:
        head = f.read(8)
        size = f.read(2 if head[6] == 1 else 4)
        f.read(int.from_bytes(size, "little"))
        return json.loads(f.read().decode("utf-32-le").rstrip("\0"))


# ---- the per-game state file: latest quotes, rows done, bands missed. The runner reads this, never the ledger. ----------------------------
def state_path(state_root, sport: str, event: str) -> Path:
    return Path(state_root) / sport / f"{event}.json"


def load_state(state_root, sport: str, event: str) -> dict:
    try:
        s = json.loads(state_path(state_root, sport, event).read_text())  # ledger-read-ok: one game's state (tickers of one game)
    except (OSError, ValueError):
        s = {}
    for k in ("quotes", "first", "done", "missed", "last_fail"):
        s.setdefault(k, {})
    return s


def save_state(state_root, sport: str, event: str, s: dict) -> None:
    p = state_path(state_root, sport, event)
    p.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(p, json.dumps(s, sort_keys=True))


def quote_of(row: dict, at: str):
    b, a = row.get("yes_bid"), row.get("yes_ask")
    if b is None or a is None or a <= b:
        return None
    return {"mid": round((a + b) / 2, 4), "spread": round(a - b, 4), "at": at}


def move_between(was, now_q):
    if not (was and now_q):
        return None
    return {"from": was["mid"], "to": now_q["mid"], "minutes": round((parse_ts(now_q["at"]) - parse_ts(was["at"])).total_seconds() / 60),
            "spread": now_q["spread"], "from_spread": was["spread"]}


def save_quotes(ledger: str, offset: int, state_root) -> int:
    """The morning run's half (``PM_BOARD_GAME_QUOTES=on``): the quotes of the rows appended after byte ``offset``, one state file per game.
    -> games written."""
    games: dict = {}
    with open(ledger) as fh:  # ledger-read-ok: from the offset this run started at
        fh.seek(offset)
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            sport, _, event = str(r.get("game_key") or "").partition(":")
            q = quote_of(r, r.get("ts"))
            if not event:
                continue
            g = games.setdefault((sport, event), {"quotes": {}, "tip": None})
            g["tip"] = g["tip"] or ((r.get("draws") or {}).get("inputs_stamp") or {}).get("tip_utc")
            if q:
                g["quotes"][r["ticker"]] = q
    for (sport, event), g in games.items():
        s = load_state(state_root, sport, event)
        s["quotes"].update(g["quotes"])
        for ticker, q in g["quotes"].items():
            s["first"].setdefault(ticker, q)
        if g["tip"]:
            s["tip_utc"] = g["tip"]
        save_state(state_root, sport, event, s)
    return len(games)


# ---- what is due ----------------------------------------------------------------------------------------------------------------------------
def look(sport: str, draws_root, state_root, now: datetime) -> tuple:
    """({event: {"band", "minutes", "meta"}}, [notes]). Writes the reason of any band that closed with no row; drops old state."""
    have = {p.name[:-4]: p for p in Path(draws_root, sport).glob("*.npz") if not p.name.endswith(".tmp.npz")}
    events = set(have) | {p.stem for p in Path(state_root, sport).glob("*.json")}
    due, notes = {}, []
    for event in sorted(events):
        s, meta, bad = load_state(state_root, sport, event), None, None
        if event in have:
            try:
                meta = draws_meta(have[event])
            except Exception as e:  # noqa: BLE001  (a torn file is one game's problem, and a written one)
                bad = f"draws_unreadable:{type(e).__name__}"
        else:
            bad = "draws_missing"
        tip = ((meta or {}).get("inputs_stamp") or {}).get("tip_utc") or s.get("tip_utc")
        if not tip:
            notes.append({"sport": sport, "event": event, "reason": bad or "no_start_time"})
            continue
        minutes = (parse_ts(tip) - now).total_seconds() / 60
        if now - parse_ts(tip) > FORGET_AFTER:
            state_path(state_root, sport, event).unlink(missing_ok=True)
            continue
        changed = s.get("tip_utc") != tip
        s["tip_utc"] = tip
        for band, (lo, hi) in BANDS.items():
            if band in s["done"] or band in s["missed"]:
                continue
            if minutes < lo:
                if minutes > -720:
                    s["missed"][band] = s["last_fail"].get(band) or "no_check_in_window"
                    notes.append({"sport": sport, "event": event, "band": band, "reason": s["missed"][band], "closed": True})
                    changed = True
            elif minutes <= hi:
                if bad:
                    changed |= s["last_fail"].get(band) != bad
                    s["last_fail"][band] = bad
                    notes.append({"sport": sport, "event": event, "band": band, "reason": bad})
                else:
                    due[event] = {"band": band, "minutes": minutes, "meta": meta}
        if changed:
            save_state(state_root, sport, event, s)
    return due, notes


# ---- news since the simulation -------------------------------------------------------------------------------------------------------------
def teams_of(sport: str, row: dict):
    """(home, away) codes as Kalshi writes them, from the news row's ``game_id`` ("AWAY@HOME date time" NFL; "HOME-AWAY-date" NHL)."""
    gid = str(row.get("game_id") or "")
    if sport == "nfl":
        away, _, home = gid.split(" ")[0].partition("@")
    else:
        parts = gid.split("-")
        home, away = (parts[0], parts[1]) if len(parts) >= 2 else ("", "")
    al = CODE_ALIASES[sport]
    return al.get(home, home), al.get(away, away)


def news_rows(sport: str, directory, event: str) -> list:
    """This game's captures, oldest first. A MISSED slot is not a capture."""
    day = datetime.strptime(event[:7], "%y%b%d").date().isoformat()
    kind = {"nfl": "inactives", "nhl": "goalies"}[sport]
    pattern = f"{kind}-{day}*.jsonl"
    out = []
    for f in sorted(glob.glob(str(Path(directory) / pattern))):
        with open(f) as fh:  # ledger-read-ok: one day's snapshot file, capped at 1 MB
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                home, away = teams_of(sport, r)
                if home and r.get("status") != "MISSED" and r.get("snapshot_at_utc") and event.endswith(away + home):
                    out.append(r)
    return sorted(out, key=lambda r: r["snapshot_at_utc"])


def news_since(sport: str, event: str, as_of: str, now: datetime, directory) -> tuple:
    """(status, detail) for NFL inactives and NHL goalies."""
    if directory is None:
        return "NEWS_UNKNOWN", "feed_off"
    rows = [r for r in news_rows(sport, directory, event) if parse_ts(r["snapshot_at_utc"]) <= now]
    if not rows:
        return "NEWS_UNKNOWN", "no_capture_for_game"
    sim = parse_ts(as_of)
    content = lambda r: [r.get(k) for k in NEWS_KEYS[sport]]  # noqa: E731
    what = {"nfl": "inactives", "nhl": "goalie"}[sport]
    last = rows[-1]
    at = parse_ts(last["snapshot_at_utc"])
    if at > sim:
        before = [r for r in rows if parse_ts(r["snapshot_at_utc"]) <= sim]
        if not before or content(before[-1]) != content(last):
            return "STALE_NEWS", f"{what}@{last['snapshot_at_utc']}"
    if at >= sim and (now - at).total_seconds() <= RECENT_NEWS_S:
        return "NONE_SINCE_DRAWS", f"{what}@{last['snapshot_at_utc']}"
    return "NEWS_UNKNOWN", f"no_recent_capture_since_draws:{what}@{last['snapshot_at_utc']}"


def news_directory(sport: str, env: dict):
    """The vendored news folder, or None while its switch is off. Read under the run's own environment."""
    from prediction_market_bot.archive_intake import snapshots as S  # stdlib only
    kind = {"nfl": "inactives", "nhl": "goalies"}.get(sport)
    if kind is None:
        return None
    keys = (S.KEY, S.FAMILIES_KEY)
    old = {k: os.environ.get(k) for k in keys}
    try:
        for k in keys:
            if env.get(k) is not None:
                os.environ[k] = env[k]
        return S.vendored_dir(sport, kind=kind)
    finally:
        for k, v in old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


def nba_news(due: dict, a, env: dict, emit, runner) -> dict:
    """{event: (status, detail)} from the existing late reprice (it re-simulates the games whose report moved)."""
    if env.get("PM_NBA_WHO_PLAYS", "").strip().lower() != "on":
        return {e: ("NEWS_UNKNOWN", "late_reprice_off") for e in due}
    if not any(Path(a.draws_root, "nba").glob("*.inputs.json")):
        return {e: ("NEWS_UNKNOWN", "no_inputs_record") for e in due}
    # The installed late re-price line reads Muse's lineup rows (the NBA's site refuses the server). Set on this child only: on our whole line it
    # would narrow the NFL and NHL news folders.
    child = dict(env, PM_MUSE_SNAPSHOT_VENDOR="on", PM_MUSE_SNAPSHOT_FAMILIES="nba:lineups")
    rec = E.run_step("nba", "produce", str(ROOT / "scripts" / "run_nba_late_reprice.py"), ["--reprice", "--draws-root", a.draws_root], child, runner)
    emit(dict(rec, step="reprice"))
    by = {str(g.get("game", "")).partition(":")[2]: g for g in ((rec.get("out") or {}).get("games") or [])}
    out = {}
    for event in due:
        g = by.get(event)
        status = (g or {}).get("status")
        if rec["status"] != "ok" or g is None:
            out[event] = ("NEWS_UNKNOWN", f"late_reprice:{rec['status'] if rec['status'] != 'ok' else 'game_not_read'}")
        elif status == "repriced":
            out[event] = ("REPRICED", "report")
        elif status == "no_change":
            out[event] = ("NONE_SINCE_DRAWS", "report")
        else:
            out[event] = ("NEWS_UNKNOWN", f"late_reprice:{status}")
    return out


# ---- the look ------------------------------------------------------------------------------------------------------------------------------
def slate_quotes(path: str, events: set, into: Path) -> dict:
    """From the pass's file, keep only the due games: the same rows into ``into`` (what the anchor reads) and {event: [markets]}."""
    markets: dict = {e: {} for e in events}
    into.mkdir(parents=True, exist_ok=True)
    num = lambda v: float(v) if v not in (None, "") else None  # noqa: E731
    for f in J.glob_files(str(Path(path) / "prices_*.jsonl")):
        with J.open_jsonl(f) as src, open(into / Path(f).name, "a") as dst:  # ledger-read-ok: this pass's own file, streamed
            for line in src:
                try:
                    r = json.loads(line)
                    event = L.parse_ticker(r["ticker"]).game_key.partition(":")[2]
                except (ValueError, KeyError, AttributeError):
                    continue
                if event in markets:
                    dst.write(line)
                    markets[event][r["ticker"]] = {"ticker": r["ticker"], "event_ticker": r.get("event_ticker"),
                                                  "yes_bid": num(r.get("yes_bid")), "yes_ask": num(r.get("yes_ask"))}
    return {e: list(m.values()) for e, m in markets.items()}


def price_game(sport: str, event: str, info: dict, markets: list, news: tuple, state: dict, quote_root: str, work: Path, a, env: dict,
               emit, runner) -> tuple:
    """(rows written, reason when none). The existing challenger, on one game's saved draws."""
    view = work / f"view_{event}"
    (view / sport).mkdir(parents=True)
    os.symlink(Path(a.draws_root, sport, f"{event}.npz").resolve(), view / sport / f"{event}.npz")
    mk, out = work / f"{event}.markets.json", work / f"{event}.rows.jsonl"
    mk.write_text(json.dumps(markets))
    with open(out, "w") as fh:                       # the earlier mids, where the challenger's ``previous_mids`` looks for them
        for ticker, q in sorted(state["quotes"].items()):
            fh.write(json.dumps({"ticker": ticker, "mid": q["mid"]}) + "\n")
    seeded = out.stat().st_size
    args = ["--board", "--sport", sport, "--draws-root", str(view), "--quote-root", quote_root, "--markets", str(mk), "--out", str(out)]
    rec = E.run_step(sport, "challenge", str(ROOT / "scripts" / "run_board_challenger.py"), args + (["--now", a.now] if a.now else []),
                     env, runner)
    emit(dict(rec, event_key=event, band=info["band"]))
    if rec["status"] != "ok":
        return 0, f"challenge_{rec['status']}"
    with open(out) as fh:  # ledger-read-ok: one game's rows
        fh.seek(seeded)
        rows = [json.loads(x) for x in fh if x.strip()]
    if not rows:
        return 0, "no_rows"
    as_of = parse_ts(info["meta"]["as_of"])
    lines, quotes = [], {}
    for r in rows:
        ticker = r.get("ticker")
        now_q = quote_of(r, r.get("ts"))
        move = move_between(state["quotes"].get(ticker), now_q)            # since the last look
        r["near"] = {"band": info["band"], "minutes_to_start": round(info["minutes"]), "news": news[0], "news_detail": news[1], "move": move,
                     "move_since_first": move_between(state["first"].get(ticker), now_q),
                     "draws_age_min": round((a.clock() - as_of).total_seconds() / 60)}
        lines.append(json.dumps(r, sort_keys=True, default=str) + "\n")
        if now_q:
            quotes[ticker] = now_q
    os.makedirs(os.path.dirname(os.path.abspath(a.ledger)), exist_ok=True)
    with open(a.ledger, "a") as fh:
        fh.write("".join(lines))
    state["quotes"].update(quotes)
    for ticker, q in quotes.items():
        state["first"].setdefault(ticker, q)
    state["done"][info["band"]] = {"at": stamp(a.clock()), "rows": len(rows), "news": news[0]}
    return len(rows), None


def fail(state_root, sport: str, events: dict, reason: str) -> None:
    for event, info in events.items():
        s = load_state(state_root, sport, event)
        if info["band"] not in s["done"]:
            s["last_fail"][info["band"]] = reason
            save_state(state_root, sport, event, s)


def before_morning_run(now: datetime) -> bool:
    """True in the QUIET_MIN minutes up to and including the minute a morning run starts."""
    m = now.hour * 60 + now.minute
    return any(0 <= h * 60 + mm - m <= QUIET_MIN for h, mm in MORNING_UTC)


def has_room(available) -> bool:
    free = available()
    return free is None or free >= GATE_MB


def run_sport(sport: str, due: dict, work: Path, a, env: dict, emit, runner, available) -> str:
    if not has_room(available):
        fail(a.state_root, sport, due, "no_memory_room")
        emit({"sport": sport, "step": "gate", "status": "failed:no_memory_room", "gate_mb": GATE_MB, "games": sorted(due)})
        return "no_room"
    if sport == "nba":
        news = nba_news(due, a, env, emit, runner)
        for event, info in due.items():                      # the reprice may have re-simulated: read the stamp again
            info["meta"] = draws_meta(Path(a.draws_root, sport, f"{event}.npz"))
    else:
        directory = news_directory(sport, env)
        news = {}
        for event, info in due.items():
            try:
                news[event] = news_since(sport, event, info["meta"]["as_of"], a.clock(), directory)
            except Exception as e:  # noqa: BLE001  (news that cannot be read is unknown, never "none")
                news[event] = ("NEWS_UNKNOWN", f"read_failed:{type(e).__name__}")
    pulled = work / sport / "pass"
    rec = E.run_step(sport, "quotes", str(ROOT / "scripts" / "archive_market_prices.py"),
                     ["--series", *E.board_series(sport), "--out", str(pulled), "--depth-sample-per-family", "0"], env, runner)
    emit(rec)
    if rec["status"] != "ok":
        fail(a.state_root, sport, due, f"quotes_{rec['status']}")          # no price is better than the morning's shown as this hour's
        return "failed"
    quote_root = work / sport / "due"
    markets = slate_quotes(str(pulled), set(due), quote_root)
    shutil.rmtree(pulled, ignore_errors=True)
    result, keys = "ok", []
    for event, info in sorted(due.items(), key=lambda kv: (kv[1]["minutes"], kv[0])):      # the nearest start first
        stop = "no_memory_room" if not has_room(available) else "out_of_time" if time.monotonic() > a.deadline else ""
        if stop:
            left = {e: i for e, i in due.items() if i["band"] not in load_state(a.state_root, sport, e)["done"]}
            fail(a.state_root, sport, left, stop)
            emit({"sport": sport, "step": "gate", "status": f"failed:{stop}", "gate_mb": GATE_MB, "games": sorted(left)})
            return "no_room" if stop == "no_memory_room" else "out_of_time"
        state = load_state(a.state_root, sport, event)
        if not markets.get(event):
            n, reason = 0, "no_open_markets"
        else:
            try:
                n, reason = price_game(sport, event, info, markets[event], news[event], state, str(quote_root), work / sport, a, env, emit, runner)
            except Exception as e:  # noqa: BLE001  (one game never stops the next)
                n, reason = 0, f"error:{type(e).__name__}"
        if reason:
            state["last_fail"][info["band"]] = reason
            emit({"sport": sport, "step": "game", "status": f"failed:{reason}", "event_key": event, "band": info["band"]})
            result = "failed"
        elif news[event][0] == "REPRICED":
            keys.append(f"nba:{event}")
        save_state(a.state_root, sport, event, state)
    if keys:
        import run_nba_late_reprice as R  # noqa: E402  (stdlib only at import)
        R.rows_written(a.draws_root, keys)
    return result


def sweep_scratch(max_age_s: float = 3600) -> None:
    """A killed run cannot clean up after itself; the next one does."""
    for p in glob.glob(os.path.join(tempfile.gettempdir(), SCRATCH + "*")):
        try:
            if time.time() - os.path.getmtime(p) > max_age_s:
                shutil.rmtree(p, ignore_errors=True)
        except OSError:
            pass


def main(argv=None, runner=E.subprocess.run, available=E.big_lock._mem_available_mb) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sports", default=",".join(E.SPORTS))
    ap.add_argument("--draws-root", default=str(ROOT / "exp_output" / "BOARD_DRAWS"))
    ap.add_argument("--state-root", default=str(ROOT / "exp_output" / "BOARD_NEAR"))
    ap.add_argument("--ledger", default=str(ROOT / "exp_output" / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl"))
    ap.add_argument("--log", default=str(ROOT / "exp_output" / "BOARD_NEAR" / "RUNS.jsonl"))
    ap.add_argument("--now", help="replay only: ISO UTC time to run as")
    a = ap.parse_args(argv)
    sports = [s for s in a.sports.split(",") if s]
    if set(sports) - set(E.SPORTS):
        ap.error(f"--sports takes {','.join(E.SPORTS)}")
    fixed = parse_ts(a.now) if a.now else None
    a.clock = (lambda: fixed) if fixed else (lambda: datetime.now(timezone.utc))
    run_at = stamp(a.clock())

    def emit(rec):
        line = json.dumps(dict(rec, event="BOARD_NEAR_STEP", run_at=run_at), sort_keys=True, default=str)
        print(line, flush=True)
        os.makedirs(os.path.dirname(os.path.abspath(a.log)), exist_ok=True)
        with open(a.log, "a") as f:
            f.write(line + "\n")

    if before_morning_run(a.clock()):          # holding /tmp/board_engines.lock now would skip the morning run without a word
        print(json.dumps({"event": "BOARD_NEAR_RUN", "run_at": run_at, "due": {}, "sports": {}, "quiet": "before_morning_run"}, sort_keys=True))
        return 0
    a.deadline = time.monotonic() + MAX_RUN_S
    sweep_scratch()
    due = {}
    for sport in sports:
        found, notes = look(sport, a.draws_root, a.state_root, a.clock())
        for n in notes:
            emit(dict(n, step="look", status="missed" if n.get("closed") else "skipped"))
        if found:
            due[sport] = found
    results = {}
    if due:
        env = E.step_env(os.environ)
        with tempfile.TemporaryDirectory(prefix=SCRATCH) as work:
            # the sport whose start is nearest goes first
            for sport in sorted(due, key=lambda s: min(i["minutes"] for i in due[s].values())):
                try:
                    results[sport] = run_sport(sport, due[sport], Path(work), a, env, emit, runner, available)
                except Exception as e:  # noqa: BLE001  (one sport never stops the next)
                    fail(a.state_root, sport, due[sport], f"error:{type(e).__name__}")
                    emit({"sport": sport, "step": "runner", "status": f"failed:{type(e).__name__}", "stderr_tail": str(e)[:400]})
                    results[sport] = "failed"
    print(json.dumps({"event": "BOARD_NEAR_RUN", "run_at": run_at, "due": {s: {e: i["band"] for e, i in d.items()} for s, d in due.items()},
                      "sports": results, "peak_mb": E._peak_mb()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
