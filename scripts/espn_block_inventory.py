#!/usr/bin/env python3
"""W139.1 / GG-2033: READ-ONLY inventory of every consumer of the hosts that 403 the box (site.api.espn.com, cdn.nba.com).

Per consumer: who calls it, what it writes, when that file / log last moved, the last 403 line and last Traceback in its log,
and what it feeds. Then the props challenger ledgers (EXP-047 / C1 / C2 / S / PAM5), the combo ledgers, the tips and box
stores, the vendored schedule's coverage, and (``--probe``) ONE GET per consumer URL with no retry, no other host, no changed
header, to record today's status code. It writes nothing and calls no host that is not already a consumer.

  PYTHONPATH=src:. venv/bin/python scripts/espn_block_inventory.py [--probe] [--now ISO]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

# id, host(s), caller (registry entry or "manual"), files it writes, log, what it feeds, how stale it may go
CONSUMERS = [
    ("props_refresh", "site.api.espn.com scoreboard+summary", "cron :39 run_nba_engine_props_shadow.py (also :41 nba_combo_shadow, 18:17 combo_rfq_demo via refresh())",
     ["data/raw/nba_props/tips.json", "data/raw/nba_props/box.json"], "logs/nba_engine_props_shadow.log",
     "tip times + box scores for EXP-047 / C1 / C2 / S / PAM5, the combo shadow and combo RFQ; NBA props arm orders", "tips: none (a game with no tip is skipped); box: ratings drift per missed game"),
    ("combo_shadow", "via refresh()", "cron :41 nba_combo_shadow.py", ["exp_output/COMBO_SHADOW"], "logs/nba_combo_shadow.log",
     "NBA same-game combo pot-of-gold shadow (B4)", "tips only"),
    ("combo_rfq", "via refresh()", "cron 18:17 combo_rfq_demo.py", ["exp_output/COMBO_RFQ_DEMO"], "logs/combo_rfq_demo.log",
     "NBA combo RFQ demo execution", "tips only"),
    ("lineup_window", "site.api.espn.com scoreboard", "cron */15 nba_lineup_window_capture.py", [], "logs/nba_lineup_window_cron.log",
     "capture-only injury-status timing beside the KXNBAPTS book; the scoreboard supplies tip times for the window", "per slot; a missed window is not recoverable"),
    ("player_box", "site.api.espn.com summary", "cron 10:04 nba_player_box_backfill.py --seasons 2027 (+ Sun 11:18 --seasons 2026)", ["data/raw/nba/players_2027.json"], "logs/nba_player_points_backfill.log",
     "2026-27 player box scores for the NBA player-points shadow and its settlement", "box scores for a settled game: days; settlement waits on them"),
    ("nba_t1_paper", "site.api.espn.com NBA scoreboard", "cron 18:00 and 01:30 run_paper_trade.py (legacy NBA T1 paper)", [], "logs/paper_late_cron.log",
     "legacy NBA T1 paper pipeline: which games are live / scheduled for its paper entries", "per run; paper only"),
    ("nba_t4_live", "site.api.espn.com NBA scoreboard+summary", "cron 23:00 run_t4_live.py (legacy NBA T4 live pass)", [], "logs/t4_live_cron.log",
     "legacy NBA T4 in-game pass: live status and box stats for open T4 paper positions", "live: minutes; paper only"),
    ("nfl_injury", "none since W140.1 (was site.api.espn.com NFL scoreboard+injuries); now nflverse injuries + nflverse schedule", "cron 22,52 nfl_injury_snapshot.py", ["exp_output/NFL/INJURY_SNAPSHOTS"], "logs/nfl_injury_snapshot_cron.log",
     "point-in-time NFL injury snapshots before kickoff (capture-only)", "per kickoff window; a missed pre-kickoff snapshot is not recoverable"),
    ("nfl_inplay", "site.api.espn.com + sports.core.api.espn.com", "cron */2 run_nfl_inplay_shadow.py (registry live since W140.1; installed 2026-11-26)", ["data/shadow/nfl_inplay"], "logs/nfl_inplay.log",
     "NFL in-play shadow pricer (T4NFL-ARITH / T4NFL-FLOW): live plays feed + pre-game pickcenter line", "live: seconds; with the scoreboard 403 it cannot see which game is live, and since W140.1 logs recency BLIND (with the error) instead of IDLE"),
    ("nfl_results", "none since W140.1 (was site.api.espn.com NFL scoreboard); now Kalshi settlement via position_sweep", "manual apply_resolved_nfl_game_markets.py", [], "",
     "settles open NFL game-market paper positions from Kalshi's own result", "none: a settled market is read when asked"),
    ("mlb_family", "site.api.espn.com MLB", "cron 06:30 run_resolve_mlb.py ; run_t4_mlb_live.py ; fetch_hits_unblocked_network.py (manual)", [], "logs/resolve_mlb_cron.log",
     "MLB resolution and T4 live; MLB is idle until the 2027 season", "none until March"),
    ("cdn_nba", "cdn.nba.com", "data_offload.py probe (PAUSED), blend_test_read.py", [], "",
     "reachability probe only (nba_cdn row); no data consumer found by grep", "none"),
]
LEDGERS = [("EXP-047", "exp_output/PREGAME_SHADOW_EXP047"), ("EXP-047-C1", "exp_output/PREGAME_SHADOW_EXP047_C1"),
           ("EXP-047-C2", "exp_output/PREGAME_SHADOW_EXP047_C2"), ("EXP-047-S", "exp_output/PREGAME_SHADOW_EXP047_S"),
           ("EXP-047-PAM5", "exp_output/PREGAME_SHADOW_EXP047_PAM5"), ("combo shadow", "exp_output/COMBO_SHADOW"),
           ("combo RFQ", "exp_output/COMBO_RFQ_DEMO")]
PROBES = [("espn_nba_scoreboard", "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"),
          ("espn_nfl_scoreboard", "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"),
          ("espn_core_nfl", "https://sports.core.api.espn.com/v2/sports/football/leagues/nfl"),
          ("cdn_nba_boxscore", "https://cdn.nba.com/static/json/liveData/boxscore/boxscore_0022500001.json")]
BLOCK = re.compile(r"\b403\b(?!\w)|Forbidden|HTTP Error 4|urlopen error|timed out", re.I)   # not a session id that happens to hold 403


def age_h(p: Path, now: datetime):
    try:
        return round((now.timestamp() - p.stat().st_mtime) / 3600, 1)
    except OSError:
        return None


def newest(path: Path):
    """Newest regular file under ``path`` (or the file itself)."""
    if path.is_file():
        return path
    best = None
    for f in path.rglob("*") if path.is_dir() else []:
        if "segments" in f.relative_to(path).parts or f.name.endswith(".tmp"):
            continue    # W144.5: rotated segments / staging files are not a ledger's live file; last_row_ts falls back to them
        if f.is_file() and (best is None or f.stat().st_mtime > best.stat().st_mtime):
            best = f
    return best


def tail_text(path: Path, nbytes: int) -> str:
    """The last ``nbytes`` of a file as text (a log can be megabytes; the inventory never reads one whole)."""
    with open(path, "rb") as h:
        h.seek(0, 2)
        h.seek(max(0, h.tell() - nbytes))
        return h.read().decode("utf-8", "replace")  # ledger-read-ok: bounded by construction, at most nbytes from the end


def last_row_ts(f: Path):
    """``ts_utc`` of the last JSON line of a .jsonl file (from its last 64 KB), else None."""
    try:
        for ln in reversed(tail_text(f, 65536).splitlines()):
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            return r.get("ts_utc") or r.get("ts")
    except OSError:
        return None
    from prediction_market_bot.io_jsonl import ledger_tail_lines
    try:    # W144.5: the live file is empty / has no row (everything was rotated): the last row is the newest segment's
        for ln in reversed(ledger_tail_lines(f, 5)):
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            return r.get("ts_utc") or r.get("ts")
    except OSError:
        return None
    return None


def scan_log(path: Path, tail_lines: int = 4000) -> dict:
    """Last block line, last 'refresh:' line, last Traceback (up to 14 lines) from the tail of a log; nothing if absent."""
    if not path.is_file():
        return {"present": False}
    lines = tail_text(path, 2_000_000).splitlines()[-tail_lines:]
    blk = next((l for l in reversed(lines) if BLOCK.search(l)), None)
    ref = next((l for l in reversed(lines) if l.startswith("refresh:")), None)
    tb = None
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].startswith("Traceback"):
            tb = [lines[i]]
            for ln in lines[i + 1:i + 80]:
                tb.append(ln)
                if ln and not ln[0].isspace():      # the unindented exception line closes the block
                    break
            tb = tb[-14:]
            break
    ends = {}
    for i, l in enumerate(lines):
        if l.startswith("Traceback"):
            for ln in lines[i + 1:i + 80]:
                if ln and not ln[0].isspace():
                    ends[ln[:110]] = ends.get(ln[:110], 0) + 1
                    break
    failed = sum(1 for l in lines if l.startswith("CHALLENGER_FAILED"))
    return {"present": True, "lines_scanned": len(lines), "tracebacks_by_exception": dict(sorted(ends.items(), key=lambda kv: -kv[1])[:6]),
            "challenger_failed_lines": failed, "last_block_line": (blk or "")[:240] or None,
            "last_refresh_line": (ref or "")[:260] or None, "last_traceback": tb}


def tips_box(root: Path, now: datetime) -> dict:
    raw = root / "data" / "raw" / "nba_props"
    out = {}
    tp = raw / "tips.json"
    if tp.exists():
        t = json.loads(tp.read_text())
        sp = raw / "tips_static.json"
        dates = sorted(k.split("|")[0] for k in t)
        out["tips"] = {"age_h": age_h(tp, now), "keys": len(t), "from_static": len(json.loads(sp.read_text())) if sp.exists() else 0,
                       "first": dates[0] if dates else None, "last": dates[-1] if dates else None}
    bp = raw / "box.json"
    if bp.exists():
        try:
            b = json.loads(bp.read_text())
            out["box"] = {"age_h": age_h(bp, now), "parses": True, "games": len(b),
                          "latest_game_date": max((g.get("date", "") for g in b.values()), default=None)}
        except ValueError as e:
            out["box"] = {"age_h": age_h(bp, now), "parses": False, "error": str(e)[:120]}
    return out


def probe(url: str) -> str:
    """One GET, no retry, the same empty/UA headers the consumers send; the status code only."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r:
            return str(r.status)
    except urllib.error.HTTPError as e:
        return str(e.code)
    except Exception as e:  # noqa: BLE001
        return f"ERR {type(e).__name__}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    root = Path(a.root)
    now = datetime.fromisoformat(a.now).replace(tzinfo=timezone.utc) if a.now else datetime.now(timezone.utc)
    print(f"# ESPN / cdn.nba.com consumer inventory @ {now:%Y-%m-%dT%H:%MZ}  (read-only; box HEAD per deploy_truth_read)\n")
    print("## consumers (file age in hours; the log's last block line and last Traceback)")
    for cid, host, caller, files, log, feeds, tol in CONSUMERS:
        print(f"\n### {cid}  [{host}]\n caller: {caller}\n feeds: {feeds}\n may go stale: {tol}")
        for f in files:
            n = newest(root / f)
            print(f" writes {f}: " + (f"newest {n.relative_to(root)} age {age_h(n, now)} h" if n else "absent"))
        if log:
            lg = root / log
            s = scan_log(lg)
            print(f" log {log}: " + (f"age {age_h(lg, now)} h" if s["present"] else "absent"))
            for k in ("last_block_line", "last_refresh_line", "tracebacks_by_exception", "challenger_failed_lines"):
                if s.get(k):
                    print(f"   {k}: {s[k]}")
            if s.get("last_traceback"):
                print("   last_traceback:\n     " + "\n     ".join(x[:200] for x in s["last_traceback"]))
    print("\n## tips and box stores")
    print(json.dumps(tips_box(root, now), indent=1))
    print("\n## props / combo ledgers (newest file age; ts_utc of its last row)")
    for name, d in LEDGERS:
        n = newest(root / d)
        print(f" {name:14s} {d}: " + (f"{n.name} age {age_h(n, now)} h, last row {last_row_ts(n)}" if n else "absent"))
    print("\n## vendored schedule")
    try:
        from prediction_market_bot.c1_signal_ingestion import nba_static_schedule as NS
        print(json.dumps(NS.coverage(root / "data" / "reference" / "nba_schedule_2026_27.json")))
    except Exception as e:  # noqa: BLE001
        print(f"not loadable: {e!r}")
    if a.probe:
        print("\n## probes (one GET each, no retry)")
        for name, url in PROBES:
            print(f" {name}: {probe(url)}  {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
