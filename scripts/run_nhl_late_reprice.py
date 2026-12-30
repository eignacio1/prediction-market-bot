#!/usr/bin/env python3
"""W187.3: price a hockey game a second time once its goalie is known, without rebuilding the slate.

``board_draws_produce`` saves ``<draws root>/nhl/<event>.inputs.json`` beside each game's draws while PM_NHL_LATE_REPRICE is on. This pass
reads Muse's newest goalie file and, for a game that has not started and whose goalie was just named or changed, re-simulates that one game
from the saved inputs with the same seed, so the goalie is the only thing that moves. Then fresh quotes and that game's challenger rows.
A missing or late file, or a goalie who is no longer named: the game is reported "not_named" and nothing is overwritten.

The parent imports only the standard library and starts no process when no goalie moved. Challenger only: no order, no sizing, Kelly 0.

``--alarm``: exit 4 when a game has started today with no goalie (NHL) or lineup (NBA) file row from today (the poller's check).

``--cron``: install (only when the operator approves it by name), uninstall or read back this job's cron block.

Usage: PM_NHL_LATE_REPRICE=on python3 scripts/run_nhl_late_reprice.py [--draws-root DIR] [--quote-root DIR] [--ledger PATH] [--muse-dir DIR]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import run_board_engines as E  # noqa: E402  (stdlib only: the step runner with its memory floor and MemoryMax)
from prediction_market_bot.atomic_io import atomic_write_text  # noqa: E402

SWITCH = "PM_NHL_LATE_REPRICE"
KEEP_DAYS = 3                       # inputs files of games older than this are removed
ALARM_EXIT = 4
ALARM_KINDS = (("nhl", "goalies"), ("nba", "lineups"))
NAMED_KEYS = ("PM_NHL_", "PM_BOARD_LOW_MEM")     # the switches the first price ran under; the late price runs under the same
CRON_TARGET = {"conf": "cron.nhl_late_reprice", "script": "scripts/run_nhl_late_reprice.py", "tag": "W187.3 NHL LATE REPRICE LINES",
               "log": "logs/nhl_late_reprice.log", "stores": ("exp_output/BOARD_DRAWS/nhl",)}


def _t(s) -> datetime:
    d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def goalie_dir(muse_dir: str = ""):
    if muse_dir:
        return Path(muse_dir)
    from prediction_market_bot.archive_intake.snapshots import vendored_dir
    return vendored_dir("nhl", kind="goalies")


def named_now(d, snapshot_key: str, now: datetime) -> list:
    """[home, away] goalie names on the latest row for the game stamped at or before ``now``; None for a side nobody has named."""
    f = Path(d) / f"goalies-{snapshot_key[-10:]}.jsonl" if d else None
    best = None
    if f is not None and f.is_file():
        for line in f.read_text().splitlines():  # ledger-read-ok: one day's goalie file, a few dozen rows
            try:
                r = json.loads(line)
                if str(r.get("game_id")) == snapshot_key and _t(r["snapshot_at_utc"]) <= now:
                    if best is None or _t(r["snapshot_at_utc"]) >= _t(best["snapshot_at_utc"]):
                        best = r
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
    best = best or {}
    return [best.get("home_goalie") or None, best.get("away_goalie") or None]


def status(rec: dict, names: list) -> str:
    """'reprice' | 'owed' (draws done, rows not written) | 'no_change' | 'not_named'."""
    had = rec.get("goalies") or [None, None]
    if any(h and not n for h, n in zip(had, names)) or not any(names):
        return "owed" if rec.get("pending") else "not_named"       # never trade a named goalie for the previous-starter guess
    if names != had:
        return "reprice"
    return "owed" if rec.get("pending") else "no_change"


def records(draws_root: str, now: datetime, muse_dir: str) -> list:
    """[(path, record, status, names)] for every saved game that has not started."""
    out, d = [], goalie_dir(muse_dir)
    for fp in sorted(Path(draws_root, "nhl").glob("*.inputs.json")):
        rec = json.loads(fp.read_text())  # ledger-read-ok: one game's inputs record (~10 KB)
        tip = _t(rec["tip"])
        if tip <= now:
            if now - tip > timedelta(days=KEEP_DAYS):
                fp.unlink()                                   # the draws store prunes only *.npz
            continue
        names = named_now(d, rec["snapshot_key"], now)
        out.append((fp, rec, status(rec, names), names))
    return out


def summary(d) -> dict:
    """What a reader checks first, from one game's draws."""
    h, a = d.home.astype(float), d.away.astype(float)
    out = {"home_win": round(float((h > a).mean()), 4), "total": round(float((h + a).mean()), 3)}
    out.update({f"over_{x}": round(float(((h + a) > x).mean()), 4) for x in (5.5, 6.5)})
    out.update({f"home_by_over_{x}": round(float(((h - a) > x).mean()), 4) for x in (1.5,)})
    return out


def rebuild(rec: dict, goalie_rows: list, as_of: datetime, frozen, *, store_root: str = ""):
    """One game's draws from its saved inputs and ``goalie_rows`` as of ``as_of``. Same seed, features, absences and player inputs."""
    import pandas as pd
    from prediction_market_bot.board_draws import producers as PR
    from prediction_market_bot.nhl_engine import board_draws_v1 as B
    from prediction_market_bot.nhl_engine.player_layer_v1 import box_player_layer
    row = pd.DataFrame([rec["row"]])
    g = B.emit_game_draws(frozen.fit, row, game_id=rec["game_key"], as_of=as_of, features_as_of=rec["features_as_of"], n=rec["n"], seed=rec["seed"],
                          snapshot_rows=goalie_rows, snapshot_key=rec["snapshot_key"], gsax_by_goalie=rec["gsax_by_goalie"],
                          period_shares=rec["period_shares"], period_shares_source=rec["period_shares_source"], fit_id=rec["fit_id"],
                          who_out=rec.get("who_out"), team_form=rec.get("team_form"))
    layer = box_player_layer(store_root or rec["store_root"], rec["seasons"], season=rec["season"], team_ids=rec["team_ids"], row=row,
                             as_of=_t(rec["as_of"]))              # the first price's time: the same player inputs and player seed
    if layer is not None:
        g = layer(g, joint_version=rec["joint_version"]) if rec["joint_version"] != "base" else layer(g)
    game = PR.Game("nhl", rec["game_key"].split(":", 1)[1], rec["away"], rec["home"], _t(rec["tip"]))
    g = PR.finalize(g, game, as_of, joint_version=rec["joint_version"])
    snap = B.starter_from_snapshot(goalie_rows, rec["snapshot_key"], as_of)
    stamp = dict(g.inputs_stamp)
    stamp["goalie"] = {**stamp["goalie"], **B.source_stamp(snap, rec["snapshot_key"], as_of, rec.get("team_form"), rec.get("who_out"))["goalie"]}
    stamp["pass"] = "late_goalie"
    return B.GameDraws(g.home, g.away, g.players, g.periods, g.seed, g.model_id, g.sport, g.game_id, g.as_of, stamp)


def use_switches(rec: dict) -> None:
    for k in [k for k in os.environ if k.startswith(NAMED_KEYS) and k != SWITCH]:
        del os.environ[k]
    os.environ.update(rec.get("switches") or {})


def reprice(draws_root: str, now: datetime, muse_dir: str = "", store_root: str = "") -> list:
    """Re-simulate every unstarted game whose goalie was just named or changed. One game in memory at a time. -> one record per game."""
    from prediction_market_bot.board_draws import producers as PR, store
    from prediction_market_bot.board_draws.box_sources import NhlBoxSource
    from prediction_market_bot.nhl_engine import frozen as F
    source = NhlBoxSource(muse_dir=str(goalie_dir(muse_dir) or ""))
    frozen, out = None, []
    for fp, rec, what, names in records(draws_root, now, muse_dir):
        key = rec["game_key"]
        if what in ("no_change", "not_named"):
            out.append({"game": key, "status": what, "goalies": names})
            continue
        try:
            old = store.load(draws_root, key)
            if old is None:
                out.append({"game": key, "status": "no_draws"})
                continue
            if what == "reprice":
                frozen = frozen or F.load_frozen(source.artifact or None)
                if frozen.fit_id != rec["fit_id"]:
                    out.append({"game": key, "status": "fit_changed"})      # the next scheduled board run prices it
                    continue
                use_switches(rec)
                rows = source._muse_rows(rec["snapshot_key"][-10:])
                new = rebuild(rec, rows, now, frozen, store_root=store_root)
                PR.assert_stamps_not_after(new, now)
                store.save(draws_root, new)
                rec.update(goalies=names, pending=True)
                atomic_write_text(fp, json.dumps(rec, sort_keys=True))
            else:
                new = old                                   # draws already re-priced; only the rows are still owed
            g = new.inputs_stamp["goalie"]
            out.append({"game": key, "status": "repriced", "goalies": names, "file": g.get("file"), "age_hours": g.get("age_hours"),
                        "rate_source": g.get("rate_source"), "before": summary(old) if what == "reprice" else None, "after": summary(new)})
        except Exception as e:  # noqa: BLE001  (one game's failure never stops the others; counted and printed)
            out.append({"game": key, "status": f"error:{type(e).__name__}", "detail": str(e)[:200]})
    return out


def rows_written(draws_root: str, keys: list) -> None:
    for key in keys:
        fp = Path(draws_root, "nhl", key.split(":", 1)[1] + ".inputs.json")
        rec = json.loads(fp.read_text())  # ledger-read-ok: one game's inputs record
        rec["pending"] = False
        atomic_write_text(fp, json.dumps(rec, sort_keys=True))


def alarm(now: datetime, live_root=None, fetch=None) -> list:
    """One line per sport whose news is missing for a game that has started today (ET): no row stamped between 12:00Z and that start."""
    import muse_freshness as MF
    day = now.astimezone(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")
    floor = _t(f"{day}T12:00:00Z")
    out = []
    for sport, kind in ALARM_KINDS:
        try:
            begun = [s for s in MF.starts(sport, day, *([fetch] if fetch else [])) if s <= now]
        except Exception as e:  # noqa: BLE001  (an unreadable schedule is said, not alarmed)
            print(f"news alarm: {sport} schedule unreadable ({type(e).__name__})")
            continue
        if not begun:
            continue
        f = Path(live_root or MF.sn.LIVE_ROOT) / sport / f"{kind}-{day}.jsonl"
        stamps = []
        if f.is_file():
            for line in f.read_text().splitlines():  # ledger-read-ok: one day's file, a few hundred rows
                try:
                    stamps.append(_t(json.loads(line)["snapshot_at_utc"]))
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
        missed = [s for s in begun if not any(floor <= t <= s for t in stamps)]
        if missed:
            out.append(f"{sport} {kind}: {len(missed)} game(s) on {day} started with no file from that day "
                       f"(first {missed[0].strftime('%H:%MZ')})")
    return out


def main(argv=None, runner=E.subprocess.run) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws-root", default=str(ROOT / "exp_output" / "BOARD_DRAWS"))
    ap.add_argument("--quote-root", default=str(ROOT / "exp_output" / "PRICE_ARCHIVE"))
    ap.add_argument("--ledger", default=str(ROOT / "exp_output" / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl"))
    ap.add_argument("--muse-dir", default="", help="replay only: the goalie files' folder")
    ap.add_argument("--now", default="", help="the news cut, ISO UTC (default: the clock); both prices of one pass share it")
    ap.add_argument("--second-root", default=str(ROOT / "exp_output" / "BOARD_DRAWS_SECOND"))
    ap.add_argument("--second-ledger", default=str(ROOT / "exp_output" / "BOARD_CHALLENGER" / "BOARD_CHALLENGER_SECOND.jsonl"))
    ap.add_argument("--reprice", action="store_true", help="the pricing child: re-simulate and print, nothing else")
    ap.add_argument("--alarm", action="store_true", help="the poller's check: exit 4 when a game started without the day's news file")
    ap.add_argument("--cron", choices=("install", "uninstall", "readback"), help="the box tasks: this job's own cron block, nothing else")
    a = ap.parse_args(argv)
    if a.cron:
        import w178_4_cron_install as CI                 # same budget probe, crontab backup and one BEGIN/END block
        return getattr(CI, a.cron)(CRON_TARGET)
    now = _t(a.now) if a.now else datetime.now(timezone.utc)
    if a.alarm:
        lines = alarm(now)
        for line in lines:
            print(f"::error::news alarm: {line}")
        return ALARM_EXIT if lines else 0
    if os.environ.get(SWITCH, "").strip().lower() != "on":
        print(f"{SWITCH} is not 'on': nothing read, nothing written.")
        return 0
    if a.reprice:
        print(json.dumps({"event": "BOARD_NHL_LATE_PRICE", "games": reprice(a.draws_root, now, a.muse_dir)}))
        return 0
    seen = records(a.draws_root, now, a.muse_dir)
    idle = [{"game": r["game_key"], "status": what, "goalies": n} for _f, r, what, n in seen if what in ("no_change", "not_named")]
    if len(idle) == len(seen):
        print(json.dumps({"event": "NHL_LATE_REPRICE", "run_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "status": "nothing_moved", "games": idle},
                         sort_keys=True))
        return 0
    env = E.step_env(os.environ)
    env.setdefault("ARROW_DEFAULT_MEMORY_POOL", "system")
    second = bool(E.second_sports(os.environ, ["nhl"]))      # W188.1: off, every step and argument is as before
    extra = (["--muse-dir", a.muse_dir] if a.muse_dir else []) + (["--now", now.isoformat()] if second else [])
    child = ["--reprice", "--draws-root", a.draws_root] + extra
    rec = E.run_step("nhl", "produce", str(Path(__file__).resolve()), child, env, runner)
    games = (rec.get("out") or {}).get("games") or []
    keys = [g["game"] for g in games if g["status"] == "repriced"]
    log = {"event": "NHL_LATE_REPRICE", "run_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "status": rec["status"], "games": games,
           "peak_mb": {"price": rec.get("peak_mb")}, "seconds": {"price": rec.get("seconds")}}
    if rec["status"] != "ok" or not keys:
        if rec["status"] != "ok":
            log["stderr_tail"] = rec.get("stderr_tail")
        print(json.dumps(log, sort_keys=True))
        return 0 if rec["status"] == "ok" else 1
    q = E.run_step("nhl", "quotes", str(ROOT / "scripts" / "archive_market_prices.py"),
                   ["--series", *E.QUOTE_SERIES["nhl"], "--out", a.quote_root], env, runner)      # quotes AFTER the news, never before it
    with tempfile.TemporaryDirectory(prefix="nhl_late_") as view:
        (Path(view) / "nhl").mkdir()
        for key in keys:
            name = key.split(":", 1)[1] + ".npz"
            os.symlink(Path(a.draws_root, "nhl", name).resolve(), Path(view, "nhl", name))
        markets = str(Path(view) / "markets.json")
        before = os.path.getsize(a.ledger) if os.path.exists(a.ledger) else 0
        ch = E.run_step("nhl", "challenge", str(ROOT / "scripts" / "run_board_challenger.py"),
                        ["--board", "--sport", "nhl", "--draws-root", view, "--quote-root", a.quote_root, "--out", a.ledger,
                         *(["--save-markets", markets] if second else [])], env, runner)
        n2 = None
        if second and ch["status"] == "ok" and (ch.get("out") or {}).get("rows"):
            try:
                n2 = E.late_second("nhl", str(Path(__file__).resolve()), extra, keys, a, E._first_ts(a.ledger, before), markets, rows_written,
                                   runner)
            except Exception as e:  # noqa: BLE001  (the first price is already written; the second never takes it down)
                n2 = {"status": f"failed:{type(e).__name__}"}
    if n2 is not None:
        log["second"] = n2
    n = (ch.get("out") or {}).get("rows") or 0
    if ch["status"] == "ok" and n:
        rows_written(a.draws_root, keys)
    log["peak_mb"].update(quotes=q.get("peak_mb"), rows=ch.get("peak_mb"))
    log["seconds"].update(quotes=q.get("seconds"), rows=ch.get("seconds"))
    log.update(quotes=q["status"], rows_status=ch["status"], rows=n)
    print(json.dumps(log, sort_keys=True))
    return 0 if ch["status"] == "ok" and n else 1


if __name__ == "__main__":
    raise SystemExit(main())
