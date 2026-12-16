#!/usr/bin/env python3
"""READ-ONLY (W159.5, GG-2037, EXP-NFLINPLAY-002 / 003): did the NFL in-play cells write rows on the last game day, and from which source?

Box task ``nfl_inplay_rows_read``. COUNTS AND SCHEMA ONLY: no price, no score, no mean, no verdict. The in-play rows are forward rows of
EXP-NFLINPLAY-002 / 003, which are frozen until their looks (COMMON_RULES_W159 rule 3); a row count is not a look.

Prints, for each of the last ``--days`` (default 3) NFL game days that have anything on disk:
  * the installed crontab line's PM_NFL_INPLAY* settings (names and values; nothing else of the line), so "was the flip applied" is read, not assumed;
  * rows per cell (4 markets x ARITH / FLOW / T5) split by ``source`` (apisports = the permitted path; other = ESPN-era), ARITH by quarter,
    and how many distinct games wrote;
  * the API-Sports capture: lines, distinct games, statuses seen and the DISTINCT RAW TIMER VALUES (the unit of the clock is read from these);
  * the pass log: passes by recency (OK / BLIND / CLOCK_UNVERIFIED / IDLE ...) and skip reasons summed (clock_unverified, halftime_abstain ...);
  * the football API's own call counter for the UTC day (data/raw/nfl_apisports/budget.json) against the 80 soft / 90 hard / 100 plan caps.
Last, one line per band: cells with an apisports row on the last game day / 4. FLOW is an identity copy and is not counted by B1H (EXP-003).

A game day is the UTC date of (timestamp - 12 h): the cron window 17:00Z-06:59Z maps to one day, so a Sunday slate that ends after 00:00Z is one day.
Streams every file (peak well under 60 MB); writes nothing.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from prediction_market_bot.io_jsonl import iter_lines, jsonl_files   # noqa: E402

SHADOW = REPO / "data" / "shadow" / "nfl_inplay"
BUDGET = REPO / "data" / "raw" / "nfl_apisports" / "budget.json"
MARKETS = ("nfl_moneyline", "nfl_spread", "nfl_game_total", "nfl_team_total")
BANDS = ("T4NFL-ARITH", "T4NFL-FLOW", "T5")
CAPTURE, PASS_LOG = "apisports_capture.jsonl", "pass_log.jsonl"
SOFT, HARD, PLAN = 80, 90, 100
ENV_PREFIX = "PM_NFL_INPLAY"
MAX_TIMER_VALUES = 24


def game_day(ts) -> str:
    """UTC date of (ts - 12 h); '' when ts does not parse."""
    try:
        t = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except ValueError:
        return ""
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return (t - timedelta(hours=12)).astimezone(timezone.utc).date().isoformat()


def _rows(path: Path):
    for line in iter_lines(path):
        line = line.strip()
        if line:
            try:
                yield json.loads(line)
            except ValueError:
                yield {"_bad_line": True}


def installed_env(crontab_text: str) -> dict:
    """PM_NFL_INPLAY* assignments on the cron line(s) that run the in-play runner; {} when the line is not installed."""
    out: dict = {}
    for line in crontab_text.splitlines():
        if "run_nfl_inplay_shadow.py" not in line or line.lstrip().startswith("#"):
            continue
        for tok in line.split():
            if tok.startswith(ENV_PREFIX) and "=" in tok:
                k, v = tok.split("=", 1)
                out.setdefault(k, set()).add(v)
        out["_lines"] = out.get("_lines", 0) + 1
    return out


def _crontab() -> str:
    try:
        return subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def read_cells(root: Path) -> dict:
    """{(market, band, day): {'rows', 'apisports', 'other', 'games', 'quarters'}} streamed from the 12 cell files."""
    cells: dict = defaultdict(lambda: {"rows": 0, "apisports": 0, "other": 0, "games": set(), "quarters": Counter()})
    for market in MARKETS:
        for band in BANDS:
            for p in jsonl_files(root, f"{market}_{band}.jsonl"):
                for r in _rows(Path(p)):
                    d = game_day(r.get("ts_utc"))
                    if not d:
                        continue
                    c = cells[(market, band, d)]
                    c["rows"] += 1
                    c["apisports" if r.get("source") == "apisports" else "other"] += 1
                    c["games"].add(r.get("api_game_id") or r.get("espn_event_id") or "?")
                    if r.get("quarter"):
                        c["quarters"][str(r["quarter"])] += 1
    return cells


def read_capture(root: Path) -> dict:
    caps: dict = defaultdict(lambda: {"lines": 0, "games": set(), "status": Counter(), "timers": Counter()})
    for p in jsonl_files(root, CAPTURE):
        for r in _rows(Path(p)):
            d = game_day(r.get("ts_utc"))
            if not d:
                continue
            c = caps[d]
            c["lines"] += 1
            c["games"].add(r.get("api_id"))
            c["status"][str(r.get("status"))] += 1
            c["timers"][str(r.get("timer_raw"))] += 1
    return caps


def read_passes(root: Path) -> dict:
    out: dict = defaultdict(lambda: {"passes": 0, "recency": Counter(), "skips": Counter(), "rows": 0, "arith_switch": 0})
    for p in jsonl_files(root, PASS_LOG):
        for r in _rows(Path(p)):
            d = game_day(r.get("ts_utc"))
            if not d:
                continue
            c = out[d]
            c["passes"] += 1
            c["recency"][str(r.get("recency", "none"))] += 1
            c["rows"] += int(r.get("rows") or 0)
            c["arith_switch"] += 1 if r.get("arith_switch") == "on" else 0
            for k, n in (r.get("skips") or {}).items():
                c["skips"][k] += int(n)
    return out


def read_budget(path: Path) -> str:
    try:
        d = json.loads(path.read_text())   # ledger-read-ok: bounded JSON document, not a ledger
    except (OSError, ValueError):
        return "budget.json: not found (no API-Sports call has been made on this box yet)"
    return (f"API-Sports football calls, UTC {d.get('day_utc')}: used {d.get('used')} of plan {PLAN} "
            f"(soft stop {SOFT}, hard stop {HARD}); last calls: {', '.join(map(str, (d.get('log') or [])[-3:])) or '-'}")


def report(root: Path, days: int, crontab_text: str, budget_path: Path) -> str:
    L: list[str] = []
    env = installed_env(crontab_text)
    L.append("== CRONTAB: PM_NFL_INPLAY* on the installed in-play line(s) ==")
    if not env:
        L.append("  in-play line not found in the crontab (or crontab unreadable)")
    else:
        L.append(f"  lines running the in-play runner: {env.pop('_lines', 0)}   (more than 1 = duplicate cron entries)")
        for k in sorted(env):
            L.append(f"  {k} = {','.join(sorted(env[k]))}")
        for need in ("PM_NFL_INPLAY_SOURCE", "PM_NFL_INPLAY_TIMER", "PM_NFL_INPLAY_ARITH_SOURCE"):
            if need not in env:
                L.append(f"  {need}: not set")
    cells, caps, passes = read_cells(root), read_capture(root), read_passes(root)
    alldays = sorted({d for (_, _, d) in cells} | set(caps) | set(passes))
    L.append(f"\n== game days on disk: {len(alldays)}; showing the last {min(days, len(alldays))} ==")
    shown = alldays[-days:]
    for d in shown:
        L.append(f"\n-- game day {d} (UTC date of ts - 12 h) --")
        L.append("  cell                                   rows  apisports  other  games  by quarter")
        for band in BANDS:
            for market in MARKETS:
                c = cells.get((market, band, d))
                if c is None:
                    L.append(f"  {market + ' / ' + band:<36} {0:>6} {0:>10} {0:>6} {0:>6}")
                    continue
                q = " ".join(f"{k}={v}" for k, v in sorted(c["quarters"].items())) or "-"
                L.append(f"  {market + ' / ' + band:<36} {c['rows']:>6} {c['apisports']:>10} {c['other']:>6} {len(c['games']):>6}  {q}")
        cp = caps.get(d)
        if cp:
            tv = sorted(cp["timers"].items(), key=lambda kv: -kv[1])
            L.append(f"  capture: {cp['lines']} lines, {len(cp['games'])} games, statuses "
                     f"{dict(sorted(cp['status'].items()))}")
            L.append(f"  raw timer values seen ({len(tv)} distinct; the unit is read from these): "
                     + ", ".join(f"{k}(x{n})" for k, n in tv[:MAX_TIMER_VALUES]) + (" ..." if len(tv) > MAX_TIMER_VALUES else ""))
        else:
            L.append("  capture: none")
        ps = passes.get(d)
        if ps:
            L.append(f"  passes: {ps['passes']} (arith switch on in {ps['arith_switch']}), rows written {ps['rows']}, recency {dict(sorted(ps['recency'].items()))}")
            L.append(f"  skips: {dict(sorted(ps['skips'].items())) or '-'}")
        else:
            L.append("  passes: none logged")
    L.append("\n== " + read_budget(budget_path) + " ==")
    last = shown[-1] if shown else None
    L.append(f"\n== SUMMARY for the last game day on disk: {last or 'none'} (counts of cells, not a score) ==")
    for band in BANDS:
        n_ap = sum(1 for m in MARKETS if last and cells.get((m, band, last), {}).get("apisports"))
        n_any = sum(1 for m in MARKETS if last and cells.get((m, band, last), {}).get("rows"))
        note = {"T4NFL-ARITH": "counted by B1H when fresh", "T4NFL-FLOW": "identity copy, never counted by B1H (EXP-003); expect 0",
                "T5": "EXP-NFLINPLAY-002 last quarter"}[band]
        L.append(f"  {band:<12} {n_ap}/4 cells with an apisports row, {n_any}/4 with any row  ({note})")
    L.append("NO SCORE: no price, margin or outcome is printed or computed here.")
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(SHADOW))
    ap.add_argument("--budget", default=str(BUDGET))
    ap.add_argument("--days", type=int, default=3)
    ap.add_argument("--crontab-file", default=None, help="read this file instead of `crontab -l` (tests)")
    a = ap.parse_args(argv)
    cron = Path(a.crontab_file).read_text() if a.crontab_file else _crontab()   # ledger-read-ok: a crontab text, not a ledger
    print(report(Path(a.root), a.days, cron, Path(a.budget)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
