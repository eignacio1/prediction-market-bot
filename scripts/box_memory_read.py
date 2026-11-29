#!/usr/bin/env python3
"""W98.3: READ-ONLY box memory probe (GG-1581). Runs ON the box via scripts/box_tasks.py. Writes nothing.

  python scripts/box_memory_read.py [--since "2026-11-03 00:00"]

Prints: memory/swap totals, load, per-process live RSS + peak RSS (VmHWM) + swap for the python/bot processes grouped by
script (so stacked copies show), OOM kills since --since (default: last 24 h) by killed process, and the t3_skips.jsonl
tally. Peak RSS of already-finished runs is not recoverable from the kernel; the OOM line carries the RSS at kill time.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OOM_RE = re.compile(r"Out of memory: Killed process (\d+) \((\S+)\).*?anon-rss:(\d+)kB")
TS_RE = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)")


def parse_oom(text: str) -> list[dict]:
    """One dict per kill. ``ts`` is the journalctl short-iso stamp of the kill line when it has one (W131.2)."""
    out = []
    for ln in text.splitlines():
        m = OOM_RE.search(ln)
        if m:
            t = TS_RE.match(ln)
            out.append({"pid": int(m.group(1)), "comm": m.group(2), "anon_rss_mb": round(int(m.group(3)) / 1024, 1),
                        "ts": t.group(1) if t else None})
    return out


def is_interpreter(argv: list[str]) -> bool:
    """W131.2 (GG-2014): True only for a process whose own executable is a python interpreter. The sh / flock / timeout /
    nice wrappers cron puts in front of a job carry the job's command line in their args but are 1-2 MB, not copies."""
    return bool(argv) and Path(argv[0]).name.startswith("python")


# State files the jobs read (W131.2): their size is the floor of what a whole-file read costs in memory.
STATE_FILES = ("logs/demo_fill_policy.jsonl", "exp_output/arm_orders/orders.jsonl", "exp_output/ride_board/orders.jsonl",
               "logs/arm_orders/orders.jsonl", "logs/ride_board/orders.jsonl")
STATE_GLOBS = ("exp_output/PREGAME_SHADOW/*.jsonl", "exp_output/PREGAME_SHADOW_PRESEASON/*.jsonl",
               "exp_output/*/orders.jsonl", "logs/*/orders.jsonl")


def _status(pid: str) -> dict:
    out = {}
    try:
        for ln in Path("/proc/%s/status" % pid).read_text().splitlines():
            k, _, v = ln.partition(":")
            if k in ("VmRSS", "VmHWM", "VmSwap"):
                out[k] = int(v.split()[0]) / 1024.0
    except OSError:
        pass
    return out


def processes() -> list[dict]:
    rows = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        try:
            raw = (p / "cmdline").read_bytes()
        except OSError:
            continue
        argv = [x.decode(errors="replace") for x in raw.split(b"\0") if x]
        if not is_interpreter(argv):
            continue
        cmd = " ".join(argv)
        if "python" not in cmd or ("scripts/" not in cmd and "prediction_market_bot" not in cmd):
            continue
        m = re.search(r"(scripts/\S+\.py(?: --bands? \S+)?|-m prediction_market_bot\.\S+)", cmd)
        st = _status(p.name)
        if st:
            rows.append({"pid": int(p.name), "what": m.group(1) if m else cmd[:80], **st})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="24 hours ago")
    a = ap.parse_args(argv)
    print("== meminfo / load ==")
    for ln in Path("/proc/meminfo").read_text().splitlines():
        if ln.split(":")[0] in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree"):
            print("  " + ln)
    print("  loadavg: " + Path("/proc/loadavg").read_text().strip())
    rows = processes()
    print("\n== bot python processes now (%d) ==" % len(rows))
    by = Counter(r["what"] for r in rows)
    for r in sorted(rows, key=lambda r: -r.get("VmRSS", 0)):
        print("  pid %-7d %-58s rss %6.1f MB  peak %6.1f MB  swap %6.1f MB%s" % (
            r["pid"], r["what"][:58], r.get("VmRSS", 0), r.get("VmHWM", 0), r.get("VmSwap", 0),
            "   <-- %d copies running" % by[r["what"]] if by[r["what"]] > 1 else ""))
    k = subprocess.run(["journalctl", "-k", "--since", a.since, "--no-pager", "-o", "short-iso"],
                       capture_output=True, text=True)
    oom = parse_oom(k.stdout if k.returncode == 0 else subprocess.run(["dmesg", "-T"], capture_output=True, text=True).stdout)
    print("\n== OOM kills since %r: %d ==" % (a.since, len(oom)))
    hours = Counter((o["ts"] or "?")[11:13] for o in oom)
    if oom:
        print("  by UTC-offset hour of the journal stamp: " + " ".join("%s:%d" % (h, n) for h, n in sorted(hours.items())))
        for o in oom[-12:]:
            print("  %s pid %-7d %-10s anon-rss %.1f MB" % (o["ts"], o["pid"], o["comm"], o["anon_rss_mb"]))
    for comm, n in Counter(o["comm"] for o in oom).most_common():
        big = max(o["anon_rss_mb"] for o in oom if o["comm"] == comm)
        print("  %-20s kills %-3d largest anon-rss at kill %.1f MB" % (comm, n, big))
    print("\n== state files jobs load (MB) ==")
    seen: set = set()
    files = [ROOT / f for f in STATE_FILES] + [q for g in STATE_GLOBS for q in sorted(ROOT.glob(g))]
    sized = []
    for f in files:
        if f in seen or not f.exists():
            continue
        seen.add(f)
        sized.append((f.stat().st_size / 1e6, f.relative_to(ROOT)))
    for mb, f in sorted(sized, reverse=True)[:14]:
        print("  %8.1f MB  %s" % (mb, f))
    print("\n== data inputs the forecasters load (W132.1: sum of file sizes, MB) ==")
    for d in ("data/raw/nba", "data/raw/nhl/boxscore", "data/raw/nhl/schedule", "data/raw/nfl", "data/raw/mlb", "models"):
        fs = [q for q in (ROOT / d).rglob("*") if q.is_file()] if (ROOT / d).exists() else []
        big = max(fs, key=lambda q: q.stat().st_size) if fs else None
        print("  %8.1f MB in %5d files  %s%s" % (sum(q.stat().st_size for q in fs) / 1e6, len(fs), d,
              ("  (largest %s %.1f MB)" % (big.name, big.stat().st_size / 1e6)) if big else ""))
    sk = ROOT / "logs" / "t3_skips.jsonl"
    rws = [json.loads(x) for x in sk.read_text().splitlines() if x.strip()] if sk.exists() else []
    print("\n== lock skips (logs/t3_skips.jsonl): %d  %s ==" % (len(rws), json.dumps(Counter(r.get("runner") for r in rws))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
