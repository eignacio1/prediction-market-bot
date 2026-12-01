#!/usr/bin/env python3
"""W134.6 (GG-2014): READ-ONLY. Reads logs/mem_sample.log (scripts/mem_sample.py) and prints the numbers the GREEN call needs.

  python scripts/mem_sample_read.py [--since "2026-12-01 00:00"] [--until ...] [--floor 250]

Prints sample count, coverage gaps (> 3 min), the minimum MemAvailable with its time and top process, minutes under the floor, and the
minimum per UTC hour. GREEN on memory = samples cover the window AND minimum >= floor. A window with no samples is NOT GREEN.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "logs" / "mem_sample.log"


def parse(text: str) -> list[dict]:
    rows = []
    for ln in text.splitlines():
        p = ln.split()
        if len(p) < 6:
            continue
        try:
            rows.append({"ts": datetime.strptime(p[0], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc), "avail": float(p[1]),
                         "swap": float(p[2]), "load": float(p[3]), "top_mb": float(p[4]), "top": p[5]})
        except ValueError:
            continue
    return rows


def summarize(rows: list[dict], floor: float = 250.0) -> dict:
    if not rows:
        return {"n": 0, "green": False}
    lo = min(rows, key=lambda r: r["avail"])
    gaps = [(a["ts"], b["ts"]) for a, b in zip(rows, rows[1:]) if (b["ts"] - a["ts"]).total_seconds() > 180]
    hours = defaultdict(lambda: float("inf"))
    for r in rows:
        k = r["ts"].strftime("%m-%d %H")
        hours[k] = min(hours[k], r["avail"])
    return {"n": len(rows), "min": lo, "gaps": gaps, "under": sum(1 for r in rows if r["avail"] < floor), "hours": dict(hours),
            "green": lo["avail"] >= floor}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--floor", type=float, default=250.0)
    a = ap.parse_args(argv)
    rows = parse(LOG.read_text()) if LOG.exists() else []
    f = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    if a.since:
        rows = [r for r in rows if r["ts"] >= f(a.since)]
    if a.until:
        rows = [r for r in rows if r["ts"] <= f(a.until)]
    s = summarize(rows, a.floor)
    if not s["n"]:
        print("NO SAMPLES in window (log %s): memory is NOT GREEN, it is unmeasured" % ("missing" if not LOG.exists() else "has none in range"))
        return 0
    m = s["min"]
    print("samples %d  %s -> %s" % (s["n"], rows[0]["ts"].strftime("%m-%d %H:%MZ"), rows[-1]["ts"].strftime("%m-%d %H:%MZ")))
    print("MIN MemAvailable %.0f MB at %s (swapfree %.0f MB, load %.2f, top %s %.0f MB)" % (
        m["avail"], m["ts"].strftime("%m-%d %H:%MZ"), m["swap"], m["load"], m["top"], m["top_mb"]))
    print("samples under %.0f MB: %d" % (a.floor, s["under"]))
    print("gaps > 3 min: %d%s" % (len(s["gaps"]), "".join("\n  %s -> %s" % (x.strftime("%m-%d %H:%M"), y.strftime("%H:%M")) for x, y in s["gaps"][:10])))
    print("min per UTC hour: " + " ".join("%s:%.0f" % (h, v) for h, v in sorted(s["hours"].items())))
    print("MEMORY %s (floor %.0f MB; also needs 0 OOM kills from box_memory_read)" % ("GREEN" if s["green"] else "NOT GREEN", a.floor))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
