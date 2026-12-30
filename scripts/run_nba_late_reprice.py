#!/usr/bin/env python3
"""W177.1: re-price an NBA game when tonight's injury news changes, without rebuilding the slate's draws.

For every saved ``<draws root>/nba/<event>.inputs.json`` (written by the producer when PM_NBA_WHO_PLAYS is on) whose game has not tipped:
read the newest official report slot and the lineup feed; if any rotation player's chance of playing changed (or the game was priced before any report), re-simulate that one game with
the same seed, overwrite its draws, fetch fresh quotes and write the game's challenger rows. Nothing moves when the news did not.

Challenger only: no order, no sizing, Kelly 0. Each step is its own process and the parent imports only the standard library, so the box holds
one of them at a time. Morning team ratings and rosters are kept: this pass changes who plays, nothing else.

Usage: PM_NBA_WHO_PLAYS=on python3 scripts/run_nba_late_reprice.py [--draws-root DIR] [--quote-root DIR] [--ledger PATH]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import run_board_engines as E  # noqa: E402  (stdlib only: the step runner with its lock, memory floor and MemoryMax)
from prediction_market_bot.atomic_io import atomic_write_text  # noqa: E402

SWITCH = "PM_NBA_WHO_PLAYS"
KEEP_DAYS = 3         # inputs files of games older than this are removed
MOVE = 0.005          # a change in a player's chance of playing below this is the same news


def changed(before, after: dict) -> list:
    """[(side, player, old p, new p)] for every rotation player whose chance of playing moved. ``before`` None: the game was priced with no
    report, so every player not certain to play counts."""
    out = []
    for side, probs in after.items():
        old = (before or {}).get(side) or {}
        for name, p in probs.items():
            was = old.get(name)
            if was is None:
                if before is not None or p < 1 - MOVE:
                    out.append((side, name, None, round(p, 3)))
            elif abs(p - was) > MOVE:
                out.append((side, name, round(was, 3), round(p, 3)))
    return out


def summary(d) -> dict:
    """The three numbers a reader checks first, from one game's draws (NBA board draws have no ties)."""
    h, a = d.home, d.away
    return {"home_win": round(float((h > a).mean()), 4), "margin": round(float((h.astype(float) - a).mean()), 2),
            "total": round(float((h.astype(float) + a).mean()), 2)}


def reprice(draws_root: str, now: datetime, snaps=None) -> list:
    """Re-simulate every saved game whose news changed. -> one record per game looked at."""
    from prediction_market_bot.board_draws import producers as PR, store
    from prediction_market_bot.board_draws.box_sources import tonight_news
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import InjurySnapshots
    from prediction_market_bot.nba_engine import board_draws_nba as B, who_plays as WP
    snaps = snaps or InjurySnapshots(ROOT / "data" / "raw" / "nba_injury")
    prior, table = WP.load_prior(), WP.load_share_table()
    out = []
    for fp in sorted(Path(draws_root, "nba").glob("*.inputs.json")):
        rec = json.loads(fp.read_text())  # ledger-read-ok: one game's inputs record (~20 KB)
        tip = datetime.fromisoformat(rec["tip"])
        if tip <= now:
            if now - tip > timedelta(days=KEEP_DAYS):
                fp.unlink()                                   # the draws store prunes only *.npz
            continue
        key = rec["game_key"]
        old = store.load(draws_root, key)
        if old is None:
            out.append({"game": key, "status": "no_draws"})
            continue
        try:
            inp, model, meta = WP.compose(rec, prior, tonight_news(rec, snaps, now), now, table)
            if inp is None:
                out.append({"game": key, "status": "cannot_price", "reason": meta["reason"]})
                continue
            inp = replace(inp, usual_pts=tuple(rec["usual_pts"]) if rec.get("usual_pts") else None)      # GG-2192: same rule as the morning build
            moved = changed(rec.get("p"), meta["p"])
            fresh = rec.get("p") is None                      # priced with no report: these draws carry no factors at all
            if not (fresh or moved or rec.get("pending")):
                out.append({"game": key, "status": "no_change"})
                continue
            if fresh or moved:
                g = B.build_game_draws(inp, model)
                game = PR.Game("nba", key.split(":", 1)[1], rec["away"], rec["home"], tip)
                g = PR.finalize(g, game, now, joint_version=rec.get("joint_version", "base"))
                PR.assert_stamps_not_after(g, now)
                store.save(draws_root, g)
                rec.update(p=meta["p"], pending=True)
                atomic_write_text(fp, json.dumps(rec, sort_keys=True))
                new = g
            else:
                new = old                                   # draws already re-priced; only the rows are still owed
            out.append({"game": key, "status": "repriced", "moved": [[rec[s], n, a, b] for s, n, a, b in moved],
                        "before": summary(old) if fresh or moved else None, "after": summary(new)})
        except Exception as e:  # noqa: BLE001  (one game's failure never stops the others; counted and printed)
            out.append({"game": key, "status": f"error:{type(e).__name__}", "detail": str(e)[:200]})
    return out


def rows_written(draws_root: str, keys: list) -> None:
    for key in keys:
        fp = Path(draws_root, "nba", key.split(":", 1)[1] + ".inputs.json")
        rec = json.loads(fp.read_text())  # ledger-read-ok: one game's inputs record
        rec["pending"] = False
        atomic_write_text(fp, json.dumps(rec, sort_keys=True))


def main(argv=None, runner=E.subprocess.run) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws-root", default=str(ROOT / "exp_output" / "BOARD_DRAWS"))
    ap.add_argument("--quote-root", default=str(ROOT / "exp_output" / "PRICE_ARCHIVE"))
    ap.add_argument("--ledger", default=str(ROOT / "exp_output" / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl"))
    ap.add_argument("--reprice", action="store_true", help="the pricing child: re-simulate and print, nothing else")
    ap.add_argument("--now", default="", help="the news cut, ISO UTC (default: the clock); both prices of one pass share it")
    ap.add_argument("--second-root", default=str(ROOT / "exp_output" / "BOARD_DRAWS_SECOND"))
    ap.add_argument("--second-ledger", default=str(ROOT / "exp_output" / "BOARD_CHALLENGER" / "BOARD_CHALLENGER_SECOND.jsonl"))
    a = ap.parse_args(argv)
    if os.environ.get(SWITCH, "").strip().lower() != "on":
        print(f"{SWITCH} is not 'on': nothing read, nothing written.")
        return 0
    now = datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else datetime.now(timezone.utc)
    if a.reprice:
        games = reprice(a.draws_root, now)
        print(json.dumps({"event": "BOARD_NBA_LATE_PRICE", "games": games}))
        return 0
    if not any(Path(a.draws_root, "nba").glob("*.inputs.json")):
        print(json.dumps({"event": "NBA_LATE_REPRICE", "games": 0}))
        return 0
    env = dict(os.environ, PM_BOARD_CHALLENGER="on", PM_BOARD_PROP_SHAPES="on")
    env["PYTHONPATH"] = os.pathsep.join(p for p in (str(ROOT / "src"), str(ROOT), env.get("PYTHONPATH")) if p)
    second = bool(E.second_sports(os.environ, ["nba"]))      # W188.1: off, every step and argument is as before
    cut = ["--now", now.isoformat()] if second else []
    rec = E.run_step("nba", "produce", str(Path(__file__).resolve()), ["--reprice", "--draws-root", a.draws_root, *cut], env, runner)
    games = (rec.get("out") or {}).get("games") or []
    keys = [g["game"] for g in games if g["status"] == "repriced"]
    log = {"event": "NBA_LATE_REPRICE", "run_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "status": rec["status"], "games": games,
           "peak_mb": {"price": rec.get("peak_mb")}}
    if rec["status"] != "ok" or not keys:
        if rec["status"] != "ok":
            log["stderr_tail"] = rec.get("stderr_tail")
        print(json.dumps(log, sort_keys=True))
        return 0 if rec["status"] == "ok" else 1
    q = E.run_step("nba", "quotes", str(ROOT / "scripts" / "archive_market_prices.py"),
                   ["--series", *E.QUOTE_SERIES["nba"], "--out", a.quote_root], env, runner)      # quotes AFTER the news, never before it
    with tempfile.TemporaryDirectory(prefix="nba_late_") as view:
        (Path(view) / "nba").mkdir()
        for key in keys:
            name = key.split(":", 1)[1] + ".npz"
            os.symlink(Path(a.draws_root, "nba", name).resolve(), Path(view, "nba", name))
        markets = str(Path(view) / "markets.json")
        before = os.path.getsize(a.ledger) if os.path.exists(a.ledger) else 0
        ch = E.run_step("nba", "challenge", str(ROOT / "scripts" / "run_board_challenger.py"),
                        ["--board", "--sport", "nba", "--draws-root", view, "--quote-root", a.quote_root, "--out", a.ledger,
                         *(["--save-markets", markets] if second else [])], env, runner)
        n2 = None
        if second and ch["status"] == "ok" and (ch.get("out") or {}).get("rows"):
            try:
                n2 = E.late_second("nba", str(Path(__file__).resolve()), cut, keys, a, E._first_ts(a.ledger, before), markets, rows_written, runner)
            except Exception as e:  # noqa: BLE001  (the first price is already written; the second never takes it down)
                n2 = {"status": f"failed:{type(e).__name__}"}
    if n2 is not None:
        log["second"] = n2
    n = (ch.get("out") or {}).get("rows") or 0
    if ch["status"] == "ok" and n:
        rows_written(a.draws_root, keys)
    log["peak_mb"].update(quotes=q.get("peak_mb"), rows=ch.get("peak_mb"))
    log.update(quotes=q["status"], rows_status=ch["status"], rows=n)
    print(json.dumps(log, sort_keys=True))
    return 0 if ch["status"] == "ok" and n else 1


if __name__ == "__main__":
    raise SystemExit(main())
