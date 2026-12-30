"""W187.3 step 4: one December evening, hockey's late goalie pass run minute by minute as its cron would, twice:
  real    the goalie file reaches the server when it really landed in the repo (+5 min, the pull)
  poller  it reaches the server 15 minutes after Muse wrote it (poll 10 + pull 5)
The first price is the server's producer at 14:30Z (dry: no order, no network beyond the store). Run from anywhere:
  replay.py STORE_ROOT PRICE_ARCHIVE DATE [DATE ...]     writes EVENING_<DATE>.md beside this file; scratch under _raw/
Quotes are only those already archived on this Mac; a date with none reports fair values and no choices."""
from __future__ import annotations

import contextlib
import io
import json
import multiprocessing
import os
import resource
import runpy
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(ROOT / "scripts"), str(HERE.parent), str(HERE), str(HERE.parent / "nhl_whole_186")]
from _fence import safe_out  # noqa: E402
import on_time as OT  # noqa: E402
import run_nhl_late_reprice as L  # noqa: E402
from prediction_market_bot import io_jsonl as J  # noqa: E402

SWITCHES = {"PM_BOARD_LOW_MEM": "on", "ARROW_DEFAULT_MEMORY_POOL": "system", "PM_NHL_TEAM_FORM": "on", "PM_NHL_ENDGAME": "on",
            "PM_NHL_PLAYER_DRAWS": "1", "PM_NHL_PLAYER_USAGE": "1", "PM_NHL_SOURCE_STAMP": "on", "PM_MUSE_SNAPSHOT_VENDOR": "on",
            "PM_NHL_LATE_REPRICE": "on"}
CHALLENGE = {"PM_BOARD_CHALLENGER": "on", "PM_BOARD_PROP_SHAPES": "on"}
MINUTES = (6, 21, 36, 51)                     # deploy/cron.nhl_late_reprice
LIVE = "qualitative_data/archive_vendor/snapshots/live/nhl"


def iso(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def peak_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)


# ---- child steps (one process each, so each peak is its own) -----------------------------------------------------------------------
def produce(store_root: str, date: str, out: str) -> None:
    import pandas as pd
    import board_draws_produce as P
    from prediction_market_bot.board_draws import box_sources as BS
    from prediction_market_bot.nhl_engine.frozen import KALSHI_TO_STORE
    back = {v: k for k, v in KALSHI_TO_STORE.items()}
    g = pd.read_parquet(Path(store_root) / "games_2026.parquet", columns=["game_date_et", "home", "away"])
    g = g[g.game_date_et.astype(str).str[:10] == date]
    y, m, d = date.split("-")
    mon = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()[int(m) - 1]
    events = [f"KXNHLGAME-{y[2:]}{mon}{d}{back.get(r.away, r.away)}{back.get(r.home, r.home)}" for r in g.itertuples()]
    r = P.run("nhl", P.PR.utc(f"{date}T14:30:00Z"), events, BS.NhlBoxSource(store_root=store_root), out, dry_run=False, horizon_h=20.0)
    print(json.dumps(r, sort_keys=True, default=str))


def same(store_root: str, date: str, draws_root: str) -> None:
    """The saved inputs, the goalie rows of the first price and its time: the draws must come back identical."""
    import numpy as np
    from prediction_market_bot.board_draws import store
    from prediction_market_bot.board_draws.box_sources import NhlBoxSource
    from prediction_market_bot.nhl_engine import frozen as F
    src = NhlBoxSource(store_root=store_root)
    frozen = F.load_frozen(None)
    out = []
    for fp in sorted(Path(draws_root, "nhl").glob("*.inputs.json")):
        rec = json.loads(fp.read_text())
        old = store.load(draws_root, rec["game_key"])
        L.use_switches(rec)
        new = L.rebuild(rec, src._muse_rows(date), L._t(rec["as_of"]), frozen, store_root=store_root)
        eq = (np.array_equal(old.home, new.home) and np.array_equal(old.away, new.away) and sorted(old.players) == sorted(new.players)
              and all(np.array_equal(old.players[k], new.players[k]) for k in old.players)
              and sorted(old.periods) == sorted(new.periods) and all(np.array_equal(np.asarray(old.periods[k]), np.asarray(new.periods[k])) for k in old.periods))
        out.append({"game": rec["game_key"], "identical": bool(eq), "players": len(old.players), "goalies_at_first": rec["goalies"]})
    print(json.dumps(out))


def one_pass(store_root: str, draws_root: str, now: str, muse: str) -> None:
    t0 = time.time()
    games = L.reprice(draws_root, L._t(now), muse, store_root)
    print(json.dumps({"games": games, "seconds": round(time.time() - t0, 1), "peak_mb": peak_mb()}))


def prices(before: str, after: str) -> None:
    """Every line and player price of each game, before and after the late pass."""
    from slate import legs_for
    from prediction_market_bot.board_draws import price as PR, store
    out = []
    for fp in sorted(Path(before, "nhl").glob("*.inputs.json")):
        key = json.loads(fp.read_text())["game_key"]
        a, b = store.load(before, key), store.load(after, key)
        lines, players = legs_for(a)
        have = {l.ticker for l in legs_for(b)[1]}
        row = {"game": key, "lines": len(lines), "players": len(players), "lines_moved": [], "players_moved": []}
        for kind, legs in (("lines", lines), ("players", [p for p in players if p.ticker in have])):
            for leg in legs:
                x, y = PR.price_leg(a, leg)["p"], PR.price_leg(b, leg)["p"]
                if x is not None and y is not None and x != y:
                    row[f"{kind}_moved"].append((leg.ticker, round(100 * (y - x), 2)))
        out.append(row)
    print(json.dumps(out))


# ---- the evening ---------------------------------------------------------------------------------------------------------------------
def _step(conn, name: str, args: tuple) -> None:
    """In the spawned process: one step, its stdout caught; the last line is the step's answer."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        if name == "challenger":
            sys.argv = [str(ROOT / "scripts" / "run_board_challenger.py"), *args]
            try:
                runpy.run_path(sys.argv[0], run_name="__main__")
            except SystemExit as e:
                if e.code:
                    raise
        else:
            {"produce": produce, "same": same, "pass": one_pass, "prices": prices}[name](*args)
    conn.send(buf.getvalue())


def run_child(env: dict, name: str, args: tuple) -> str:
    """A fresh interpreter per step (spawn), with exactly ``env``."""
    ctx = multiprocessing.get_context("spawn")
    recv, send = ctx.Pipe(duplex=False)
    keep = dict(os.environ)
    os.environ.clear()
    os.environ.update(env)
    try:
        p = ctx.Process(target=_step, args=(send, name, args))
        p.start()
    finally:
        os.environ.clear()
        os.environ.update(keep)
    send.close()                                  # so a child that dies ends the read instead of hanging it
    try:
        out = recv.recv()
    except EOFError:
        p.join()
        raise SystemExit(f"{name} failed (exit {p.exitcode}); its error is above")
    p.join()
    return out


def child(env: dict, name: str, *args) -> object:
    return json.loads(run_child(env, name, args).strip().splitlines()[-1])


def file_times(date: str) -> dict:
    """When Muse wrote the day's goalie file, and when this repo first had it."""
    for r in json.loads((HERE / "on_time.json").read_text()):
        if r["sport"] == "nhl" and r["day"] == date:
            at = lambda s: datetime.strptime(f"2026-{s}", "%Y-%m-%d %H:%MZ").replace(tzinfo=timezone.utc)  # noqa: E731
            return {"real": at(r["repo_landed"]) + timedelta(minutes=OT.PULL_MIN),
                    "poller": at(r["muse_written"]) + timedelta(minutes=OT.PULL_MIN + OT.POLL_MIN)}
    raise SystemExit(f"{date} is not in on_time.json")


def pass_times(date: str) -> list:
    d = datetime.fromisoformat(f"{date}T00:00:00+00:00")
    hours = [(0, h) for h in range(15, 24)] + [(1, h) for h in range(0, 4)]
    return [d + timedelta(days=k, hours=h, minutes=m) for k, h in hours for m in MINUTES]


def quotes_at(archive: str, date: str, now: datetime) -> list:
    """The latest archived quote of each of the date's hockey markets at or before ``now`` (at most 3 hours old)."""
    y, m, d = date.split("-")
    day = y[2:] + "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()[int(m) - 1] + d
    best: dict = {}
    for offset in (0, 1):
        f = Path(archive) / f"prices_{(datetime.fromisoformat(date) + timedelta(days=offset)):%Y-%m-%d}.jsonl"
        if not J.exists(str(f)):
            continue
        for line in J.iter_lines(str(f)):
            if "KXNHL" not in line or day not in line:
                continue
            r = json.loads(line)
            t = L._t(r["run_ts"])
            if now - timedelta(hours=3) <= t <= now and (r["ticker"] not in best or t > best[r["ticker"]][0]):
                best[r["ticker"]] = (t, r)
    num = lambda v: None if v in (None, "") else float(v)  # noqa: E731    the archive keeps dollars as text; the challenger takes numbers
    return [{"ticker": k, "event_ticker": r["event_ticker"], "yes_bid": num(r.get("yes_bid")), "yes_ask": num(r.get("yes_ask"))}
            for k, (_t, r) in sorted(best.items())]


def challenge(env: dict, draws_root: str, markets: str, archive: str, now: str, out: str) -> dict:
    run_child(env, "challenger", ("--board", "--sport", "nhl", "--draws-root", draws_root, "--markets", markets,
                                  "--quote-root", archive, "--now", now, "--out", out))
    with open(out) as fh:  # ledger-read-ok: this replay's own scratch output, one slate
        return {row["ticker"]: row for row in map(json.loads, fh) if not row.get("error")}


def choices(env: dict, archive: str, date: str, before: str, after: str, now: datetime, scratch: Path) -> dict:
    mk = quotes_at(archive, date, now)
    if not mk:
        return {"markets": 0}
    mf = safe_out(scratch / "markets.json")
    mf.write_text(json.dumps(mk))
    a = challenge(env, before, str(mf), archive, iso(now), str(scratch / "rows_before.jsonl"))
    b = challenge(env, after, str(mf), archive, iso(now), str(scratch / "rows_after.jsonl"))
    both = sorted(set(a) & set(b))
    priced = [t for t in both if a[t].get("engine_p") is not None and b[t].get("engine_p") is not None]
    dp = [100 * abs(b[t]["engine_p"] - a[t]["engine_p"]) for t in priced]
    return {"markets": len(mk), "rows": len(both), "engine_priced": len(priced), "moved": sum(1 for x in dp if x > 0),
            "mean_cents": round(sum(dp) / len(dp), 3) if dp else 0.0, "max_cents": round(max(dp), 2) if dp else 0.0,
            **{f"{k}_changed": sum(1 for t in both if f(a[t]) != f(b[t])) for k, f in CHOICES.items()}}


def _arms(node) -> list:
    """Every arm named anywhere in a route record (leaf, map, after filter, after depth) and the gap's bin."""
    if isinstance(node, dict):
        return [(k, v) for k, v in sorted(node.items()) if (k.startswith("arm") or k in ("leaf_arm", "bin", "side")) and not isinstance(v, (dict, list))] \
            + [x for k, v in sorted(node.items()) if isinstance(v, (dict, list)) for x in _arms(v)]
    return [x for v in node for x in _arms(v)] if isinstance(node, list) else []


CHOICES = {"arm": lambda r: r.get("arm"),
           "model_side": lambda r: ((r.get("candidate_arms") or {}).get("model") or {}).get("side"),
           "fade_side": lambda r: ((r.get("candidate_arms") or {}).get("fade") or {}).get("side"),
           "tree_route": lambda r: _arms(r.get("dual")),
           "gap_route": lambda r: _arms(r.get("gap_route"))}


def evening(store_root: str, archive: str, scratch: Path, date: str) -> None:
    base = {k: v for k, v in os.environ.items() if not k.startswith("PM_")}
    env = {**base, **SWITCHES}
    day = safe_out(scratch / date)
    shutil.rmtree(day, ignore_errors=True)
    first = safe_out(day / "first")
    first.mkdir(parents=True)
    built = child(env, "produce", store_root, date, str(first))
    identical = child(env, "same", store_root, date, str(first))
    times = file_times(date)
    src = ROOT / LIVE / f"goalies-{date}.jsonl"
    recs = {r["game_key"]: r for r in (json.loads(f.read_text()) for f in (first / "nhl").glob("*.inputs.json"))}
    tips = {k: L._t(r["tip"]) for k, r in recs.items()}
    arms = {}
    for arm, landed in times.items():
        root = safe_out(day / arm)
        shutil.copytree(first, root)
        empty, full = day / f"muse_{arm}_empty", day / f"muse_{arm}"
        empty.mkdir()
        full.mkdir()
        dst = safe_out(full / src.name)
        dst.write_bytes(src.read_bytes())
        log, priced = [], {}
        for now in pass_times(date):
            muse = full if now >= landed else empty
            seen = L.records(str(root), now, str(muse))
            what = [w for _f, _r, w, _n in seen]
            if not any(w in ("reprice", "owed") for w in what):
                log.append((iso(now), len(seen), {w: what.count(w) for w in set(what)}, None))
                continue
            got = child(env, "pass", store_root, str(root), iso(now), str(muse))
            done = [g["game"] for g in got["games"] if g["status"] == "repriced"]
            L.rows_written(str(root), done)           # no network here: the quotes and rows step is shown once, below
            for g in got["games"]:
                if g["status"] == "repriced":
                    priced.setdefault(g["game"], []).append((now, g))
            log.append((iso(now), len(seen), {s: [g["status"] for g in got["games"]].count(s) for s in {g["status"] for g in got["games"]}}, got))
        arms[arm] = {"landed": landed, "log": log, "priced": priced, "root": root}
    moved = child(env, "prices", str(first), str(arms["poller"]["root"]))
    ran = [x for x in arms["poller"]["log"] if x[3]]
    pick = {"markets": 0}
    if ran:
        pick = choices({**env, **CHALLENGE}, archive, date, str(first), str(arms["poller"]["root"]), L._t(ran[0][0]), day)
    other = {k: not_assumed(recs[k], p[0][1]["goalies"]) for k, p in arms["poller"]["priced"].items()}
    report(date, built, identical, tips, arms, moved, pick, ran[0][0] if ran else None, other)


def not_assumed(rec: dict, named: list) -> int:
    """Sides whose named goalie is worth something else than the one the first price stood in (its own gs value)."""
    from prediction_market_bot.decision_trees.filters.nhl_depth import norm_name
    table = {norm_name(k): v for k, v in rec["gsax_by_goalie"].items()}
    return sum(1 for n, s in zip(named, "ha") if n and norm_name(n) in table and abs(table[norm_name(n)] - rec["row"][f"gs_{s}"]) > 1e-9)


def report(date, built, identical, tips, arms, moved, pick, pick_at, other) -> None:
    short = lambda t: t.strftime("%m-%d %H:%MZ")  # noqa: E731
    names = lambda k: k.split(":", 1)[1][len("26DEC00"):]  # noqa: E731
    md = [f"# W187.3 step 4: the {date} hockey evening, replayed", "",
          f"First price: the server's producer at 14:30Z, {built['written']} of {built['games']} games, peak {built['peak_rss_mb']} MB, {built['seconds']} s. "
          f"Passes: every {MINUTES} from 15:06Z to 03:51Z, one process each. No order, no network.", "",
          f"Saved inputs + the first price's goalie rows and time give back the same draws, byte for byte: "
          f"{sum(x['identical'] for x in identical)} of {len(identical)} games.", "",
          "| goalie file on the server | games | re-priced before the start | passes that priced | most re-prices of one game | pass seconds (max) | pass peak MB (max) |",
          "|---|---|---|---|---|---|---|"]
    for arm, a in arms.items():
        ran = [x[3] for x in a["log"] if x[3]]
        md.append(f"| {arm}: {short(a['landed'])} | {len(tips)} | {len(a['priced'])} | {len(ran)} | {max((len(v) for v in a['priced'].values()), default=0)} "
                  f"| {max((r['seconds'] for r in ran), default='-')} | {max((r['peak_mb'] for r in ran), default='-')} |")
    p = arms["poller"]
    catchable = sum(1 for t in tips.values() if t >= p["landed"] + timedelta(minutes=20))
    md += ["", f"Games whose start was at least 20 minutes after the poller's file: {catchable}. Re-priced among them: "
           f"{sum(1 for k in p['priced'] if tips[k] >= p['landed'] + timedelta(minutes=20))}.", "",
           "| game | start | home / away goalie named | re-priced at | goalie rate from (home, away) | sides not the assumed goalie | home win before > after | total before > after | over 5.5 before > after |",
           "|---|---|---|---|---|---|---|---|---|"]
    for k, tip in sorted(tips.items(), key=lambda kv: (kv[1], kv[0])):
        if k not in p["priced"]:
            md.append(f"| {names(k)} | {short(tip)} | - | not before the start | | | | | |")
            continue
        now, g = p["priced"][k][0]
        b, a = g["before"], g["after"]
        md.append(f"| {names(k)} | {short(tip)} | {g['goalies'][0]} / {g['goalies'][1]} | {short(now)} | {g['rate_source']['h']}, {g['rate_source']['a']} | {other[k]} | {b['home_win']:.4f} > {a['home_win']:.4f} "
                  f"| {b['total']:.3f} > {a['total']:.3f} | {b['over_5.5']:.4f} > {a['over_5.5']:.4f} |")
    lm = [c for r in moved for _t, c in r["lines_moved"]]
    pm = [c for r in moved for _t, c in r["players_moved"]]
    mean = lambda xs: sum(map(abs, xs)) / len(xs) if xs else 0.0  # noqa: E731
    md += ["", "Fair values from the draws (no quote read), first price against the poller arm:", "",
           f"- lines: {len(lm)} of {sum(r['lines'] for r in moved)} moved; mean {mean(lm):.2f}c, largest {max(map(abs, lm), default=0):.2f}c",
           f"- player prices: {len(pm)} of {sum(r['players'] for r in moved)} moved; mean {mean(pm):.2f}c, largest {max(map(abs, pm), default=0):.2f}c", ""]
    if pick.get("markets"):
        md += [f"Choices, on the quotes this Mac archived at or before the first pass that priced ({pick_at}), same quotes both sides:", "",
               f"- {pick['rows']} challenger rows, {pick['engine_priced']} with an engine price; {pick['moved']} moved, mean {pick['mean_cents']}c, "
               f"largest {pick['max_cents']}c",
               f"- choices re-run, rows changed: arm {pick['arm_changed']}, model side {pick['model_side_changed']}, "
               f"fade side {pick['fade_side_changed']}, tree route {pick['tree_route_changed']}, gap bin or route {pick['gap_route_changed']}", ""]
    else:
        md += ["Choices: no hockey quote from that evening is archived on this Mac, so none are reported.", ""]
    md += ["## Every line price that moved (cents, first price to poller arm)", "",
           ", ".join(f"{t} {c:+.2f}" for r in moved for t, c in r["lines_moved"] if c) or "none", ""]
    md += ["## Every pass that priced", "", "| arm | pass | unstarted games | result | seconds | peak MB |", "|---|---|---|---|---|---|"]
    for arm, a in arms.items():
        md += [f"| {arm} | {t} | {n} | {' '.join(f'{k}={v}' for k, v in sorted(w.items()))} | {got['seconds']} | {got['peak_mb']} |"
               for t, n, w, got in a["log"] if got]
        idle = [x for x in a["log"] if not x[3]]
        md.append(f"| {arm} | {len(idle)} other passes | | nothing moved: no process started | | |")
    safe_out(HERE / f"EVENING_{date}.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    store_root, archive = sys.argv[1], sys.argv[2]
    scratch = safe_out("nhl_goalie_187/_raw/replay")
    for date in sys.argv[3:]:
        evening(store_root, archive, scratch, date)
