"""W188.1 step 6: the two saved nights (NBA 12-28, hockey 12-19 and 12-28) end to end, both prices, late news, the race. Twice.

Run ``fetch.py`` first, then ``python3 replay.py`` (the project venv). Every step is its own process with the environment the server's morning
runner would give it, so each peak is its own (on this Mac, not the server). No order, no demo order. The only network is Kalshi's public
market results for the settle step (kept in _raw/, so the second run reads the same answers). Writes only under this folder.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import multiprocessing
import os
import resource
import runpy
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WT = ROOT.parent
NEWS = WT / "20261230T164948Z-w187-3-news-goalie" / "12_EXPLORATORY" / "nhl_goalie_187"
NBA_NIGHT = WT / "20261230T164907Z-w187-1-nba-live" / "12_EXPLORATORY" / "nba_live_187" / "_raw" / "r1228"
NBA_CURRENT = WT / "20261222T004358Z-w167-4-game-routes" / "exp_output" / "NBA_EVENTS" / "current"
NHL_STORE = WT / "20261222T004358Z-w167-4-game-routes" / "exp_output" / "NHL_EVENTS"
NBA_RAW = Path("/Users/earlignacio/PredictionMarketEvidence/data/exp_output/NBA_EVENTS/raw")
ARCHIVE = Path("/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/exp_output/PRICE_ARCHIVE")
sys.path[:0] = [str(ROOT / "src"), str(ROOT), str(ROOT / "scripts"), str(HERE.parent), str(NEWS)]
from _fence import safe_out  # noqa: E402
import run_board_engines as E  # noqa: E402

NBA_GAMES = "26DEC28CLEBOS,26DEC28GSWPHX,26DEC28MINDEN,26DEC28NOPTOR"
NBA_AS_OF = "2026-12-28T23:55:00Z"
NBA_EARLY = "2026-12-28T17:00:00Z"          # an earlier build of the same night, so the late pass has news to find
NHL_DATES = ("2026-12-19", "2026-12-28")
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
peaks: dict = {}


# ---------------------------------------------------------------- children
def offline_injuries() -> None:
    """No injury report is fetched: the saved night is replayed from saved inputs only, and this Mac's venv has no PDF reader."""
    from prediction_market_bot.c1_signal_ingestion import nba_injury_reports as IR

    def refuse(url: str) -> bytes:
        raise OSError("replay is offline")

    IR.InjurySnapshots.__init__.__defaults__ = (refuse, IR.parse_pdf_bytes)


def child(name: str, args: list) -> None:
    """One step inside its own process; the last printed line is its answer."""
    offline_injuries()
    if name == "nba_produce":
        from prediction_market_bot.c1_signal_ingestion import nba_current_season as C
        C.DEFAULT_OUT = NBA_CURRENT
        import board_draws_produce as P
        P.main(args)
    elif name == "nba_late":
        import run_nba_late_reprice as L
        root, now = args
        games = L.reprice(root, datetime.fromisoformat(now.replace("Z", "+00:00")))
        L.rows_written(root, [g["game"] for g in games if g["status"] == "repriced"])
        print(json.dumps({"games": games}))
    elif name == "nhl_late":
        import run_nhl_late_reprice as L
        root, now, muse = args
        games = L.reprice(root, L._t(now), muse, str(NHL_STORE))
        L.rows_written(root, [g["game"] for g in games if g["status"] == "repriced"])
        print(json.dumps({"games": games}))
    elif name == "nhl_morning":
        import pandas as pd
        import board_draws_produce as P
        from prediction_market_bot.board_draws import box_sources as BS
        from prediction_market_bot.nhl_engine.frozen import KALSHI_TO_STORE
        date, out, named = args
        back = {v: k for k, v in KALSHI_TO_STORE.items()}
        g = pd.read_parquet(NHL_STORE / "games_2026.parquet", columns=["game_date_et", "home", "away"])
        g = g[g.game_date_et.astype(str).str[:10] == date]
        day = date[2:4] + MONTHS[int(date[5:7]) - 1] + date[8:]
        events = [f"KXNHLGAME-{day}{back.get(r.away, r.away)}{back.get(r.home, r.home)}" for r in g.itertuples()]
        source = BS.NhlBoxSource(store_root=str(NHL_STORE))
        r = P.run("nhl", P.PR.utc(f"{date}T14:30:00Z"), events, source, out, dry_run=False, horizon_h=20.0)
        print(json.dumps(r, sort_keys=True, default=str))


def peak_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)


def _run(conn, kind: str, argv: list, log: str) -> None:
    """In the spawned process: one step, its stdout caught, its stderr kept in ``log``; answers (stdout, own peak MB)."""
    os.chdir(ROOT)
    errors = safe_out(log)
    with open(errors, "a") as err:
        os.dup2(err.fileno(), 2)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        if kind == "challenger":
            sys.argv = [str(ROOT / "scripts" / "run_board_challenger.py"), *argv]
            try:
                runpy.run_path(sys.argv[0], run_name="__main__")
            except SystemExit as e:
                if e.code:
                    raise
        else:
            child(kind, argv)
    conn.send((buf.getvalue(), peak_mb()))


def spawn(label: str, env: dict, kind: str, argv: list, log: Path) -> str:
    """A fresh interpreter per step with exactly ``env``; keep its peak memory under ``label``. -> stdout."""
    ctx = multiprocessing.get_context("spawn")
    recv, send = ctx.Pipe(duplex=False)
    keep = dict(os.environ)
    os.environ.clear()
    os.environ.update(env)
    try:
        p = ctx.Process(target=_run, args=(send, kind, argv, str(log)))
        p.start()
    finally:
        os.environ.clear()
        os.environ.update(keep)
    send.close()                                  # so a child that dies ends the read instead of hanging it
    try:
        text, mb = recv.recv()
    except EOFError:
        p.join()
        raise SystemExit(f"{label} failed (exit {p.exitcode}); see {log}")
    p.join()
    peaks[label] = max(mb, peaks.get(label, 0.0))
    return text


def step(label: str, env: dict, name: str, args: list, log: Path) -> dict:
    text = spawn(label, env, name, args, log)
    lines = [x for x in text.strip().splitlines() if x.startswith("{")]
    return json.loads(lines[-1]) if lines else {}


def envs(sport: str) -> tuple:
    """(first env, second env, second's stamp), as scripts/run_board_engines.py builds them."""
    base = {k: v for k, v in os.environ.items() if not k.startswith("PM_")}
    first = E.step_env(dict(base, PM_BOARD_LOW_MEM="on", PM_MUSE_SNAPSHOT_VENDOR="on"))
    first.update(ARROW_DEFAULT_MEMORY_POOL="system", PYTHONHASHSEED="0")
    second, named = E.second_env(first, sport)
    return first, second, named


def challenge(label: str, env: dict, sport: str, draws: Path, markets: Path, quotes: Path, now: str, out: Path, log: Path, named: str = "") -> None:
    args = ["--board", "--sport", sport, "--draws-root", str(draws),
            "--quote-root", str(quotes), "--out", str(out), "--now", now, "--markets", str(markets)]
    spawn(label, env, "challenger", args + (["--switches", named] if named else []), log)


def view(root: Path, sport: str, keys: list, into: Path) -> Path:
    """Only these games' saved draws."""
    (into / sport).mkdir(parents=True)
    for k in keys:
        name = k.split(":", 1)[1] + ".npz"
        link = safe_out(into / sport) / name
        link.symlink_to((root / sport / name).resolve())
    return into


# ---------------------------------------------------------------- the NBA night
def nba_night(run: Path, log: Path) -> dict:
    exp = run / "exp_output"
    first_env, second_env, named = envs("nba")
    ledgers = (exp / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl", exp / "BOARD_CHALLENGER" / "BOARD_CHALLENGER_SECOND.jsonl")
    out = {"late": {}}
    for i, (side, env, stamp) in enumerate((("first", first_env, ""), ("second", second_env, named))):
        root = exp / ("BOARD_DRAWS", "BOARD_DRAWS_SECOND")[i]
        for label, as_of, into in ((f"nba_{side}_produce", NBA_AS_OF, root), (f"nba_{side}_early_build", NBA_EARLY, run / f"early_{side}")):
            saved = safe_out(HERE / "_raw" / "props_in")
            props = safe_out(run / f"props_{label}")
            shutil.copytree(saved, props)          # the engine appends its morning residuals: one fresh copy a build
            args = ["--sport", "nba", "--root", str(into), "--archive-dir", str(NBA_NIGHT / "quotes"), "--as-of", as_of,
                    "--games", NBA_GAMES, "--nba-raw", str(NBA_RAW), "--props-raw", str(props)]
            step(label, env, "nba_produce", args + (["--switches", stamp] if stamp else []), log)
        challenge(f"nba_{side}_rows", env, "nba", root, NBA_NIGHT / "markets.json", NBA_NIGHT / "quotes", NBA_AS_OF, ledgers[i], log, stamp)
        late = step(f"nba_{side}_late_price", env, "nba_late", [str(run / f"early_{side}"), NBA_AS_OF], log)
        out["late"][side] = [{k: g.get(k) for k in ("game", "status", "before", "after")} | {"names_moved": len(g.get("moved") or [])}
                             for g in late["games"]]
    return out


# ---------------------------------------------------------------- the hockey evenings
def news_replay():
    """187.3's replay, loaded by path (same file name as this one): its quote, goalie-file time and cron-minute helpers."""
    spec = importlib.util.spec_from_file_location("news_replay", NEWS / "replay.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def nhl_night(run: Path, date: str, log: Path) -> dict:
    NR = news_replay()
    import run_nhl_late_reprice as L
    exp = run / "exp_output"
    first_env, second_env, named = envs("nhl")
    sides = (("first", first_env, "", exp / "BOARD_DRAWS", exp / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl"),
             ("second", second_env, named, exp / "BOARD_DRAWS_SECOND", exp / "BOARD_CHALLENGER" / "BOARD_CHALLENGER_SECOND.jsonl"))
    quote_now = datetime.fromisoformat(f"{date}T15:00:00+00:00")
    morning = NR.iso(quote_now)
    markets = safe_out(run / f"markets_{date}.json")
    markets.write_text(json.dumps(NR.quotes_at(str(ARCHIVE), date, quote_now)))
    keys: list = []
    for side, env, stamp, root, ledger in sides:
        before = set((root / "nhl").glob("*.npz"))
        got = step(f"nhl_{side}_produce", env, "nhl_morning", [date, str(root), stamp], log)
        new = sorted("nhl:" + p.stem for p in set((root / "nhl").glob("*.npz")) - before)
        keys = keys or new
        challenge(f"nhl_{side}_rows", env, "nhl", view(root, "nhl", new, run / f"view_{date}_{side}"), markets, ARCHIVE, morning, ledger, log, stamp)
        if got.get("written") != len(new):
            raise SystemExit(f"{date} {side}: {got.get('written')} written, {len(new)} files")
    # the late goalie pass, both prices off one goalie file, at the minutes its cron runs
    landed = NR.file_times(date)["poller"]
    src = ROOT / NR.LIVE / f"goalies-{date}.jsonl"
    empty, full = run / f"muse_{date}_empty", run / f"muse_{date}"
    empty.mkdir()
    full.mkdir()
    safe_out(full / src.name).write_bytes(src.read_bytes())
    passes = []
    for now in NR.pass_times(date):
        muse = full if now >= landed else empty
        work = [any(w in ("reprice", "owed") for _f, _r, w, _n in L.records(str(root), now, str(muse))) for *_x, root, _l in sides]
        if not any(work):
            continue
        rec = {"at": NR.iso(now), "games": {}}
        mk = safe_out(run / f"markets_{date}_{now:%H%M}.json")
        mk.write_text(json.dumps(NR.quotes_at(str(ARCHIVE), date, now)))
        for (side, env, stamp, root, ledger), has in zip(sides, work):
            if not has:
                continue
            got = step(f"nhl_{side}_late_price", env, "nhl_late", [str(root), NR.iso(now), str(muse)], log)
            done = []
            for g in got["games"]:
                rec["games"].setdefault(g["game"], {})[side] = {k: g.get(k) for k in ("status", "goalies", "before", "after")}
                if g["status"] == "repriced":
                    done.append(g["game"])
            if done:
                into = view(root, "nhl", done, run / f"view_{date}_{side}_{now:%H%M}")
                challenge(f"nhl_{side}_late_rows", env, "nhl", into, mk, ARCHIVE, NR.iso(now), ledger, log, stamp)
        passes.append(rec)
    return {"games": keys, "goalie_file_on_server": NR.iso(landed), "markets_at_morning": len(json.loads(markets.read_text())), "passes": passes}


# ---------------------------------------------------------------- settle, race
def rows_of(path: Path):
    with open(path) as f:  # ledger-read-ok: this replay's own scratch output, three slates
        for line in f:
            yield json.loads(line)


def settle(ledger: Path, cache_file: Path) -> Path:
    """Results from Kalshi's public feed for the rows that may be read: never a spread, never a sealed NBA prop."""
    import board_ledger_settle as S
    import price_race as PR
    clean = safe_out(ledger.parent.parent / "to_settle" / ledger.name)
    clean.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows_of(ledger)
                             if not PR.is_spread(r.get("ticker", "")) and not PR.sealed_prop(r)))
    for _ in range(10):                          # one pass stops at 1,500 calls; a replay reads every result
        got = S.run(clean, S.ValueCache(cache_file), now=datetime(2026, 12, 30, tzinfo=timezone.utc))
        print("settle:", got)
        if not got["call_cap_hits"]:
            break
    return S.settled_path(clean)


def final_scores(settled: Path) -> dict:
    """{game_key: (home margin, total)} from fetch.py's files; a shootout's winner comes from the settled winner contract."""
    import engine_vs_kalshi_nightly as EVK
    import results_back as RB
    finals = RB.nba_finals(HERE / "_raw" / "results" / "box.json")
    for g in json.loads((HERE / "_raw" / "results" / "nhl_finals.json").read_text()):
        away, home = (RB.NHL_TO_KALSHI.get(g[k], g[k]) for k in ("away", "home"))
        key = f"nhl:{EVK.suffix(g['date'], away, home)}"
        margin, total = g["home_goals"] - g["away_goals"], g["home_goals"] + g["away_goals"]
        if margin == 0:
            won = {r["ticker"].rsplit("-", 1)[1]: r["outcome"] for r in rows_of(settled)
                   if r.get("game_key") == key and r["ticker"].startswith("KXNHLGAME-") and r.get("outcome") is not None}
            if home not in won and away not in won:
                continue
            margin = 1 if won.get(home, 1 - won.get(away, 0)) >= 0.5 else -1
            total += 1                               # the shootout goal, as the official score and the total contracts count it
        finals[key] = (margin, total)
    return finals


def one_run(n: int) -> dict:
    import price_race as PR
    run = safe_out(HERE / "_raw" / f"run{n}")
    shutil.rmtree(run, ignore_errors=True)
    for sub in ("exp_output/BOARD_CHALLENGER", "exp_output/BOARD_DRAWS", "exp_output/BOARD_DRAWS_SECOND"):
        safe_out(run / sub / "x").parent.mkdir(parents=True, exist_ok=True)
    log = run / "children.log"
    nights = {"nba": nba_night(run, log), **{f"nhl_{d}": nhl_night(run, d, log) for d in NHL_DATES}}
    paths = PR.paths_beside(run / "exp_output" / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl")
    paths["settled"] = settle(paths["ledger"], safe_out(HERE / "_raw" / "kalshi_results.jsonl"))
    finals = final_scores(paths["settled"])
    # one morning after another, each into the same page folder, as the server's job would
    out = run / "race"
    mornings = (("2026-12-19", {"2026-12-19"}), ("2026-12-28", {"2026-12-28"}))
    results = {}
    for day, days in mornings:
        res = PR.run(**paths, box=HERE / "_raw" / "results" / "box.json", finals=finals, out=out, days=days)
        results[day] = res
        safe_out(out / f"page_{day}.md").write_text((out / "latest.md").read_text())
        print("\n".join(PR.summary_lines(res)))
    files = sorted(p for p in out.iterdir())
    digests = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in files}
    return {"nights": nights, "files": digests, "spread_left_out": res["spread_contracts_left_out"], "finals": finals}


def main() -> int:
    first, second = one_run(1), one_run(2)
    same = first["files"] == second["files"] and first["nights"] == second["nights"]
    safe_out(HERE / "REPLAY.json").write_text(json.dumps({"identical_twice": same, "peak_mb_on_this_mac": peaks, "run1": first,
                                                          "files_run2": second["files"]}, indent=1, sort_keys=True) + "\n")
    for day in ("2026-12-19", "2026-12-28"):
        safe_out(HERE / f"page_{day}.md").write_text((HERE / "_raw" / "run1" / "race" / f"page_{day}.md").read_text())
    print(json.dumps({"identical_twice": same, "files": first["files"], "peaks_mb": peaks}))
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
