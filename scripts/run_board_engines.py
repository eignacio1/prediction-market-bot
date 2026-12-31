"""W168.1: the board engines on a schedule. Sport by sport (NFL, NBA, NHL): the producer for the next slate, then the board challenger on that slate.

Orders nothing, sizes nothing (Kelly 0). Every step is its own process: it takes the shared big_lock before any heavy import, waits (bounded) until
the box has MEM_FLOOR_MB free, and runs under its own MemoryMax (``systemd-run --scope``, where there is one). One JSON line per step goes to
stdout and to exp_output/BOARD_ENGINES/RUNS.jsonl: status, rows written, peak memory, seconds. A sport whose step fails is skipped for this run
and counted; nothing is retried.

Before each producer, ``quotes``: one pass of the price archiver over that sport's game and player series (needs .env's venue key, like its cron). At the
scheduled hour NFL has no quote inside the anchor's 45 minutes and the NBA / NHL crons do not archive at all (player props never before 17Z), so without
it those rows carry no anchor. A failed pass is counted and the sport goes on with whatever the archive holds.

The challenger runs with PM_BOARD_PROP_SHAPES=on (W166.1 logging key: fills the prop_shape* columns; Kelly 0, no orders).

W184.2, PM_BOARD_SECOND_PRICE (default OFF): after every sport's first pass, a second produce + challenge with the switches of
deploy/board_switches_184.env, into its own draws root and ledger, at the first pass's decision time. Old beside new; the first pass is not touched.

Usage: python3 scripts/run_board_engines.py [--sports nfl,nba,nhl] [--draws-root DIR] [--quote-root DIR] [--ledger PATH] [--log PATH]
       python3 scripts/run_board_engines.py --read [--log PATH] [--days 3]     # rows per sport per slate, from the run log
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot import big_lock, io_jsonl  # noqa: E402  (both stdlib only)

SPORTS = ("nfl", "nba", "nhl")
LOG = "exp_output/BOARD_ENGINES/RUNS.jsonl"
MEMORY_MAX_MB = {"quotes": 150, "produce": 300, "challenge": 200}   # measured peaks 47 / 226 / 84 MB (W168.1, macOS); produce has headroom for Linux
MEMORY_MAX_MB.update(produce2=300, challenge2=200)   # W184.2 second pass, same caps
SECOND_SWITCH = "PM_BOARD_SECOND_PRICE"   # W184.2, default OFF; "on" = every sport, or a list: "nhl,nfl"
SWITCH_FILE = ROOT / "deploy" / "board_switches_184.env"
MEM_FLOOR_MB = 250             # box_tasks.MEM_FLOOR_MB (the W134.6 slate-peak figure): a step does not start into less than this
MEM_WAIT_S = 600
STEP_TIMEOUT_S = 900
QUOTE_SERIES = {"nfl": ("KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL", "KXNFLTEAMTOTAL", "KXNFLPASSYDS", "KXNFLRSHYDS", "KXNFLRECYDS", "KXNFLREC", "KXNFLTD",
                        "KXNFLPASSTDS", "KXNFLPASSATT", "KXNFLPASSCOMP", "KXNFLRSHATT", "KXNFLRRYDS", "KXNFLPASSINT", "KXNFLWINMARGIN"),
                "nba": ("KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNBATEAMTOTAL", "KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT", "KXNBASTL",
                        "KXNBABLK", "KXNBAPRA", "KXNBAWINMARGIN"),
                "nhl": ("KXNHLGAME", "KXNHLSPREAD", "KXNHLTOTAL", "KXNHLTEAMTOTAL", "KXNHLPTS", "KXNHLGOAL", "KXNHLAST", "KXNHLSAVES")}
EXIT_NO_ROOM = 75
# every series ``board_draws/legs.py`` can price (W181.5: here, not in the challenger, so a numpy-free parent can name them)
GAME_FAMILIES = ("GAME", "SPREAD", "TOTAL", "TEAMTOTAL")
MARGIN_SPORTS = ("nfl", "nba")                 # W180.6: win margin parses and prices for these two (legs.WINMARGIN_SETTLED)
PERIODS = {"nba": ("1H", "2H", "1Q", "2Q", "3Q", "4Q"), "nfl": ("1H", "2H", "1Q", "2Q", "3Q", "4Q"), "nhl": ("1P", "2P", "3P"), "mlb": ("F3", "F5", "F7")}
GAME_QUOTES_SWITCH = "PM_BOARD_GAME_QUOTES"    # W181.5: "on" = write each game's latest quotes to a small file the near-start run reads. Default OFF


def board_series(sport: str) -> list:
    """Every series ``legs.py`` can price for ``sport``: game families, their period variants, and the player stat series."""
    from prediction_market_bot.board_draws import legs as L
    pre = "KX" + sport.upper()
    out = [pre + f for f in GAME_FAMILIES]
    out += [pre + p + f for p in PERIODS.get(sport, ()) for f in GAME_FAMILIES[1:]]
    out += [pre + s for s in L.PLAYER_SERIES.get(sport, {})]
    out += [pre + "WINMARGIN"] if sport in MARGIN_SPORTS else []
    return out


LOW_MEM = "PM_BOARD_LOW_MEM"       # W182.6, default OFF: the same rows in less memory (see low_mem and run_board_challenger.slate_price_root)


def low_mem(environ=os.environ) -> bool:
    """True when PM_BOARD_LOW_MEM is 'on'. Then pyarrow is told to use the C allocator, which gives freed memory back to the machine; its default
    pool keeps it (hockey produce with players: 377 MB against 151 MB, W182.6). Call it before pyarrow or pandas is imported: the pool is chosen once."""
    if environ.get(LOW_MEM) != "on":
        return False
    environ.setdefault("ARROW_DEFAULT_MEMORY_POOL", "system")
    return True


def step_env(environ) -> dict:
    """The environment every board step runs in (the morning run and the near-start run price with the same switches)."""
    env = dict(environ, PM_BOARD_CHALLENGER="on", PM_BOARD_PROP_SHAPES="on")   # this runner IS their schedule; installing it is the switch
    # ON 2026-12-25, operator 02:06 PT "yes -- proceed with recommendations" (items 2 and 3): the W179.1 NBA price and the W179.3 NHL price. Challenger rows
    # only, no orders. Peaks measured on the box first: NBA 238 MB, NHL 172 MB of 300 (box 20261225T1026Z / 1027Z). TURN OFF = delete the key; .env wins.
    for k in ("PM_NBA_WHO_PLAYS", "PM_NBA_SEASON_SHIFTS", "PM_NHL_TEAM_FORM"):
        env.setdefault(k, "on")
    # ON 2026-12-25, operator 11:13 PT "Yes to both": Wave 180's football players, winning margins and our own number (a stamp). Box dry run 240 MB of 300.
    # Approved but NOT on, no room yet (backlog S-01): PM_NHL_PLAYER_DRAWS + PM_NHL_PLAYER_USAGE (290 of 300), PM_BOARD_FACTS + PM_PROPS_CONTEXT (196 to 250 of 200).
    for k, v in (("PM_NFL_PLAYER_USAGE", "on"), ("PM_NFL_SIM_V4", "on"), ("PM_NFL_GAME_RATING", "1")):
        env.setdefault(k, v)
    # ON 2026-12-30, operator 11:48 PT "Yes I approve" (nhl_late_reprice_install): saves each hockey game's inputs file for the late goalie pass. No price changes.
    env.setdefault("PM_NHL_LATE_REPRICE", "on")
    env["PYTHONPATH"] = os.pathsep.join(p for p in (str(ROOT / "src"), str(ROOT), env.get("PYTHONPATH")) if p)
    return env


def switch_lines(path=SWITCH_FILE) -> dict:
    """KEY=VALUE lines of the bundle file; blank lines and comments skipped."""
    out = {}
    for line in Path(path).read_text().splitlines():  # ledger-read-ok: the bounded switch file, a dozen lines
        line = line.split("#", 1)[0].strip()
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def second_env(env: dict, sport: str, path=SWITCH_FILE) -> tuple:
    """(environment of the second pass, the switches its prices are stamped with). Only this sport's and the board's lines; .env wins."""
    mine = (f"PM_{sport.upper()}_", "PM_BOARD_")
    env2 = dict(env)
    for k, v in switch_lines(path).items():
        if k.startswith(mine):
            env2.setdefault(k, v)
    on = [k for k in sorted(env2) if k.startswith(mine) and k != SECOND_SWITCH and str(env2[k]).strip().lower() in ("1", "on", "true", "yes")]
    return env2, ";".join(f"{k}={env2[k]}" for k in on)


def second_sports(env: dict, sports: list) -> list:
    """The sports that get a second price: "on" = all of ``sports``, a comma list = those only, anything else = none."""
    want = env.get(SECOND_SWITCH, "").strip().lower()
    return list(sports) if want == "on" else [s for s in sports if s in {w.strip() for w in want.split(",")}]


def _first_ts(ledger: str, offset: int):
    """``ts`` of the first row the first challenge pass wrote, so the second pass reads quotes at the same moment."""
    try:
        with open(ledger, "rb") as f:  # ledger-read-ok: one line at a known offset
            f.seek(offset)
            return json.loads(f.readline()).get("ts")
    except (OSError, ValueError):
        return None


def run_second(sport: str, a, env: dict, first: dict, emit, runner=subprocess.run) -> str:
    """"ok" | "failed". New price beside old: own draws root, own ledger. A failure here never changes the first pass or its result."""
    env2, named = second_env(env, sport)
    rec = run_step(sport, "produce2", str(ROOT / "scripts" / "board_draws_produce.py"),
                   ["--sport", sport, "--next-slate", "--part-slate", "--prune", "--root", a.second_root, "--archive-dir", a.quote_root,
                    "--as-of", first["as_of"], "--switches", named], env2, runner)
    out = rec.get("out") or {}
    rows, dates = out.get("written") or 0, out.get("slate_dates") or []
    if rec["status"] == "ok" and not rows:
        rec["status"] = "failed:nothing_written"
    rec.update(rows=rows, slate_dates=dates, skipped=out.get("skipped"), first_errors=out.get("first_errors"), switches=named)
    emit(rec)
    if rec["status"] != "ok":
        return "failed"
    with tempfile.TemporaryDirectory(prefix="board_engines2_") as view:
        slate_view(a.second_root, sport, dates, view)
        args = ["--board", "--sport", sport, "--draws-root", view, "--quote-root", a.quote_root, "--out", a.second_ledger, "--switches", named]
        args += ["--now", first["ts"]] if first.get("ts") else []
        args += ["--markets", first["markets"]]
        rec = run_step(sport, "challenge2", str(ROOT / "scripts" / "run_board_challenger.py"), args, env2, runner)
    out = rec.get("out") or {}
    series = first.get("series") or {}      # the second price reads the first's list, so it lost the same series
    rec.update(rows=out.get("rows") or 0, slate_dates=dates, engine_priced=out.get("engine_priced"), anchored=out.get("anchored"),
               errors=out.get("errors"), switches=named, series_asked=series.get("asked"), series_got=series.get("got"),
               series_lost=series.get("lost"))
    if rec["status"] == "ok" and not rec["rows"]:
        rec["status"] = "failed:no_rows"
    if rec["status"] == "ok" and rec.get("errors") == rec["rows"]:
        rec["status"] = "failed:all_rows_errored"
    emit(rec)
    return "ok" if rec["status"] == "ok" else "failed"


def late_second(sport: str, script: str, child_args: list, keys: list, a, first_ts, markets: str, written, runner=subprocess.run) -> dict:
    """W188.1: a late pass redid ``keys`` at the first price; redo the second from the same news cut, in its own draws root, ledger and memory
    caps, priced off the first's saved quote list at the first rows' time. Runs after the first is on disk and never changes its result."""
    env2, named = second_env(step_env(os.environ), sport)
    env2.setdefault("ARROW_DEFAULT_MEMORY_POOL", "system")
    rec = run_step(sport, "produce2", script, ["--reprice", "--draws-root", a.second_root, *child_args], env2, runner)
    states = {g["game"]: g["status"] for g in (rec.get("out") or {}).get("games") or []}
    ready = [k for k in keys if states.get(k) in ("repriced", "no_change")]       # anything else is older news: no second row for it
    out = {"status": rec["status"], "games": len(ready), "not_ready": [[k, states.get(k, "no_second_inputs")] for k in keys if k not in ready],
           "rows": 0, "peak_mb": {"price": rec.get("peak_mb")}}
    if rec["status"] != "ok":
        out["stderr_tail"] = rec.get("stderr_tail")
        return out
    if not ready:
        return out
    if not first_ts or not os.path.exists(markets):
        out["status"] = "failed:no_first_quote"
        return out
    with tempfile.TemporaryDirectory(prefix="late_second_") as view:
        (Path(view) / sport).mkdir()
        for key in ready:
            name = key.split(":", 1)[1] + ".npz"
            os.symlink(Path(a.second_root, sport, name).resolve(), Path(view, sport, name))
        ch = run_step(sport, "challenge2", str(ROOT / "scripts" / "run_board_challenger.py"),
                      ["--board", "--sport", sport, "--draws-root", view, "--quote-root", a.quote_root, "--out", a.second_ledger,
                       "--switches", named, "--now", first_ts, "--markets", markets], env2, runner)
    out["rows"] = (ch.get("out") or {}).get("rows") or 0
    out["peak_mb"]["rows"] = ch.get("peak_mb")
    out["status"] = ch["status"] if ch["status"] != "ok" or out["rows"] else "failed:no_rows"
    if out["status"] == "ok":
        written(a.second_root, ready)
    return out


def _peak_mb() -> float:
    """This process's own peak resident set. VmHWM on Linux (ru_maxrss there carries the parent's peak through fork+exec)."""
    try:
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    return round(int(line.split()[1]) / 1024.0, 1)
    except (OSError, ValueError):
        pass
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / 1e6 if sys.platform == "darwin" else r / 1e3, 1)


def wait_for_room(floor_mb: float = MEM_FLOOR_MB, max_wait_s: float = MEM_WAIT_S, poll_s: float = 10.0, available=big_lock._mem_available_mb,
                  sleep=time.sleep) -> bool:
    """True once MemAvailable >= floor (at once where /proc/meminfo does not exist); False when the bound is hit first."""
    waited = 0.0
    while True:
        free = available()
        if free is None or free >= floor_mb:
            return True
        if waited >= max_wait_s:
            return False
        sleep(poll_s)
        waited += poll_s


def child(step: str, script: str, args: list) -> int:
    """Inside the step's process: lock, room, then the script as ``__main__``. Its last stdout line is the step's memory."""
    big_lock.acquire(f"board_engines_{step}")          # held until this process exits
    if not wait_for_room():
        print(json.dumps({"event": "BOARD_ENGINES_NO_ROOM", "step": step, "floor_mb": MEM_FLOOR_MB}))
        return EXIT_NO_ROOM
    sys.argv = [script, *args]
    sys.path.insert(0, str(Path(script).parent))
    code = 0
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.stdout.flush()
        print(json.dumps({"event": "BOARD_ENGINES_PEAK", "peak_mb": _peak_mb()}))
    return code


def step_command(step: str, script: str, args: list) -> list:
    cmd = [sys.executable, str(Path(__file__).resolve()), "--child", step, script, *args]
    if shutil.which("systemd-run"):
        cmd = ["systemd-run", "--scope", "-q", "-p", f"MemoryMax={MEMORY_MAX_MB[step]}M", "-p", "MemorySwapMax=0", *cmd]
    return cmd


def _json_lines(text: str) -> list:
    out = []
    for line in (text or "").splitlines():
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def run_step(sport: str, step: str, script: str, args: list, env: dict, runner=subprocess.run) -> dict:
    """One step, never retried. {"status": "ok" | "failed:<why>", "seconds", "peak_mb", "out": the script's summary line or None}."""
    t0 = time.time()
    peak, summary, stderr = None, None, ""
    try:
        r = runner(step_command(step, script, args), capture_output=True, text=True, timeout=STEP_TIMEOUT_S, env=env, cwd=str(ROOT))
        for d in _json_lines(r.stdout):
            if d.get("event") == "BOARD_ENGINES_PEAK":
                peak = d.get("peak_mb")
            elif str(d.get("event", "")).startswith("BOARD_"):
                summary = d
        stderr = (r.stderr or "")[-400:]
        status = ("ok" if r.returncode == 0 else "failed:no_memory_room" if r.returncode == EXIT_NO_ROOM
                  else "failed:killed_memory_max" if r.returncode in (-9, 137) else f"failed:exit_{r.returncode}")
    except subprocess.TimeoutExpired:
        status = "failed:timeout"
    except OSError as e:
        status = f"failed:{type(e).__name__}"
    rec = {"sport": sport, "step": step, "status": status, "seconds": round(time.time() - t0, 1), "peak_mb": peak, "out": summary}
    if status != "ok":
        rec["stderr_tail"] = stderr
    return rec


def slate_view(draws_root: str, sport: str, dates: list, into: str) -> int:
    """Link only this slate's draws into ``into/<sport>/``: the store keeps 3 days, and the challenger reads every file it is shown."""
    src, dst = Path(draws_root) / sport, Path(into) / sport
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for p in sorted(src.glob("*.npz")):
        if not p.name.endswith(".tmp.npz") and p.name[:7] in dates:     # <DDMMMYY><AWAY><HOME>.npz
            os.symlink(p.resolve(), dst / p.name)
            n += 1
    return n


def run_sport(sport: str, a, env: dict, emit, runner=subprocess.run, first=None) -> str:
    """"ok" | "no_slate" | "failed". The first failed step ends the sport for this run. ``first`` collects what the second pass needs."""
    if sport in QUOTE_SERIES:
        rec = run_step(sport, "quotes", str(ROOT / "scripts" / "archive_market_prices.py"),
                       ["--series", *QUOTE_SERIES[sport], "--out", a.quote_root], env, runner)
        emit(rec)          # a failed quote pass is counted, and the sport goes on: the producer reads the newest archive rows there are
    rec = run_step(sport, "produce", str(ROOT / "scripts" / "board_draws_produce.py"),
                   ["--sport", sport, "--next-slate", "--part-slate", "--prune", "--root", a.draws_root, "--archive-dir", a.quote_root], env, runner)
    out = rec.get("out") or {}
    if rec["status"] == "ok" and not out:
        rec["status"] = "failed:no_summary_line"
    rows, dates = out.get("written") or 0, out.get("slate_dates") or []
    if first is not None:
        first["as_of"] = out.get("as_of")
    rec.update(rows=rows, slate_dates=dates, games=out.get("games"), skipped=out.get("skipped"), first_errors=out.get("first_errors"))
    if rec["status"] == "ok" and not rows and (out.get("games") or any(k.startswith("error") or k == "no_tip" for k in (out.get("skipped") or {}))):
        rec["status"] = "failed:nothing_written"      # games on the slate (or a feed with no tips) and no draws: not the same as no slate
    emit(rec)
    if rec["status"] != "ok":
        return "failed"
    if not rows:
        return "no_slate"
    with tempfile.TemporaryDirectory(prefix="board_engines_") as view:
        slate_view(a.draws_root, sport, dates, view)
        before = os.path.getsize(a.ledger) if os.path.exists(a.ledger) else 0
        args = ["--board", "--sport", sport, "--draws-root", view, "--quote-root", a.quote_root, "--out", a.ledger]
        args += ["--save-markets", first["markets"]] if first and first.get("markets") else []
        rec = run_step(sport, "challenge", str(ROOT / "scripts" / "run_board_challenger.py"), args, env, runner)
    out = rec.get("out") or {}
    if first is not None:
        first["ts"] = _first_ts(a.ledger, before)
    rec.update(rows=out.get("rows") or 0, slate_dates=dates, engine_priced=out.get("engine_priced"), anchored=out.get("anchored"),
               prop_status=out.get("prop_status"), errors=out.get("errors"))
    series = out.get("series") or {}
    rec.update(series_asked=series.get("asked"), series_got=series.get("got"), series_lost=series.get("lost"))
    if first is not None:
        first["series"] = series
    if series.get("lost"):                  # W185.4 (GG-2208): a lost series is said out loud, not a shorter list
        print(f"ALARM BOARD_SERIES_LOST sport={sport} got {series.get('got')} of {series.get('asked')} series: {series['lost']}", flush=True)
    if rec["status"] == "ok" and not rec["rows"]:
        rec["status"] = "failed:no_rows"
    if rec["status"] == "ok" and rec.get("errors") == rec["rows"]:     # W185.4: rows that are all errors priced nothing
        rec["status"] = "failed:all_rows_errored"
    if rec["status"] == "ok" and env.get(GAME_QUOTES_SWITCH, "").strip().lower() == "on":
        try:
            import run_board_near_start as N
            rec["game_quote_files"] = N.save_quotes(a.ledger, before, a.state_root)
        except Exception as e:  # noqa: BLE001  (the rows are written; a missing quote file only costs the later move)
            rec["game_quote_files"] = f"failed:{type(e).__name__}"
    emit(rec)
    return "ok" if rec["status"] == "ok" else "failed"


def read(log: str, days: float = 3.0) -> list:
    """Rows per sport per slate from the run log's tail: the latest run of each (run day, sport, slate, step)."""
    if not os.path.exists(log):
        return []
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    keep: dict = {}
    for line in io_jsonl.ledger_tail_lines(log, 2000):
        for d in _json_lines(line):
            if d.get("run_at", "") >= since and d.get("step") in ("produce", "challenge", "produce2", "challenge2"):
                keep[(d["run_at"][:10], d.get("sport"), ",".join(d.get("slate_dates") or []), d["step"])] = d
    return [{"run_day": k[0], "sport": k[1], "slate": k[2], "step": k[3], "status": v.get("status"), "rows": v.get("rows"),
             "engine_priced": v.get("engine_priced"), "anchored": v.get("anchored"), "peak_mb": v.get("peak_mb"), "seconds": v.get("seconds"),
             "skipped": v.get("skipped")} for k, v in sorted(keep.items())]


def main(argv=None, runner=subprocess.run) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--child"]:
        return child(argv[1], argv[2], argv[3:])
    ap = argparse.ArgumentParser()
    ap.add_argument("--sports", default=",".join(SPORTS))
    ap.add_argument("--draws-root", default=str(ROOT / "exp_output" / "BOARD_DRAWS"))
    ap.add_argument("--quote-root", default=str(ROOT / "exp_output" / "PRICE_ARCHIVE"))
    ap.add_argument("--ledger", default=str(ROOT / "exp_output" / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl"))
    ap.add_argument("--log", default=str(ROOT / LOG))
    ap.add_argument("--second-root", default=str(ROOT / "exp_output" / "BOARD_DRAWS_SECOND"))
    ap.add_argument("--second-ledger", default=str(ROOT / "exp_output" / "BOARD_CHALLENGER" / "BOARD_CHALLENGER_SECOND.jsonl"))
    ap.add_argument("--state-root", default=str(ROOT / "exp_output" / "BOARD_NEAR"))
    ap.add_argument("--read", action="store_true", help="print rows per sport per slate from the run log; runs nothing")
    ap.add_argument("--days", type=float, default=3.0)
    a = ap.parse_args(argv)
    if a.read:
        rows = read(a.log, a.days)
        for r in rows:
            print(json.dumps(r, sort_keys=True))
        print(json.dumps({"event": "BOARD_ENGINES_READ", "lines": len(rows), "days": a.days}))
        return 0
    sports = [s for s in a.sports.split(",") if s]
    if set(sports) - set(SPORTS):
        ap.error(f"--sports takes {','.join(SPORTS)}")
    run_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    env = step_env(os.environ)

    def emit(rec):
        line = json.dumps(dict(rec, event="BOARD_ENGINES_STEP", run_at=run_at), sort_keys=True, default=str)
        print(line, flush=True)
        os.makedirs(os.path.dirname(a.log), exist_ok=True)
        with open(a.log, "a") as f:
            f.write(line + "\n")

    t0 = time.time()
    results, firsts = {}, {}
    both = second_sports(env, sports)
    lists = tempfile.TemporaryDirectory(prefix="board_markets_") if both else None     # W184.2: each sport's priced markets, for the second price
    for sport in sports:
        if sport in both:
            firsts[sport] = {"markets": os.path.join(lists.name, f"{sport}.json")}
        try:
            results[sport] = run_sport(sport, a, env, emit, runner, first=firsts.get(sport))
        except Exception as e:  # noqa: BLE001  (one sport never stops the next)
            emit({"sport": sport, "step": "runner", "status": f"failed:{type(e).__name__}", "stderr_tail": str(e)[:400]})
            results[sport] = "failed"
    summary = {"event": "BOARD_ENGINES_RUN", "run_at": run_at, "sports": results, "failed": sum(v == "failed" for v in results.values())}
    if both:     # after every first pass, so the old rows are never later for it
        second = {}
        for sport in both:
            if results[sport] != "ok" or not firsts[sport].get("as_of"):
                continue
            try:
                second[sport] = run_second(sport, a, env, firsts[sport], emit, runner)
            except Exception as e:  # noqa: BLE001  (one sport never stops the next)
                emit({"sport": sport, "step": "runner2", "status": f"failed:{type(e).__name__}", "stderr_tail": str(e)[:400]})
                second[sport] = "failed"
        summary["second"] = second
        lists.cleanup()
    print(json.dumps(dict(summary, seconds=round(time.time() - t0, 1)), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
