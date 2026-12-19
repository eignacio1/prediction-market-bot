#!/usr/bin/env python3
"""W134.6 (GG-2014): READ-ONLY. Reads logs/mem_sample.log (scripts/mem_sample.py) and prints the numbers the GREEN call needs.

  python scripts/mem_sample_read.py [--since "2026-12-01 00:00"] [--until ...] [--floor 250]

Prints sample count, coverage gaps (> 3 min), the minimum MemAvailable with its time and top process, minutes under the floor, and the
minimum per UTC hour. W138.4 (GG-2030): it also prints, for each UTC hour, the sample at that hour's minimum with the top process and its
RSS (`--since` / `--until` take "YYYY-MM-DD HH:MM"; the box task fixes --since at 2026-12-01). GREEN on memory = samples cover the window AND minimum >= floor. A window with no samples is NOT GREEN.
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
                         "swap": float(p[2]), "load": float(p[3]), "top_mb": float(p[4]), "top": p[5],
                         "top2_mb": float(p[6]) if len(p) >= 8 else None, "top2": p[7] if len(p) >= 8 else None})   # W139.3: optional 2nd process
        except ValueError:
            continue
    return rows


def summarize(rows: list[dict], floor: float = 250.0) -> dict:
    if not rows:
        return {"n": 0, "green": False}
    lo = min(rows, key=lambda r: r["avail"])
    gaps = [(a["ts"], b["ts"]) for a, b in zip(rows, rows[1:]) if (b["ts"] - a["ts"]).total_seconds() > 180]
    hours = defaultdict(lambda: float("inf"))
    hour_row: dict = {}
    for r in rows:
        k = r["ts"].strftime("%m-%d %H")
        hours[k] = min(hours[k], r["avail"])
        if k not in hour_row or r["avail"] < hour_row[k]["avail"]:
            hour_row[k] = r  # the sample at the hour's minimum: its top process is who held the memory then
    return {"n": len(rows), "min": lo, "gaps": gaps, "under": sum(1 for r in rows if r["avail"] < floor), "hours": dict(hours),
            "hour_rows": hour_row, "green": lo["avail"] >= floor}


GATE_HOURS = range(0, 8)   # 00Z-07Z, the evening install gate (W163.4)
GATE_FLOOR = 280.0


def evening_attribution(rows: list[dict], nights: int = 7, floor: float = GATE_FLOOR, hours=GATE_HOURS) -> dict:
    """W163.4: per gate hour (00Z-07Z) of each of the last ``nights`` UTC dates in ``rows``: the hour's minimum MemAvailable and the top-2
    processes at that minute. Also per-hour minimum across the nights (the number the install gate needs) and how often each process
    name is top-1/top-2 at an hour that fell under ``floor`` (who to fix first). The sampler keeps names and RSS, not command lines."""
    dates = sorted({r["ts"].date() for r in rows})[-nights:]
    cell: dict = {}
    for r in rows:
        if r["ts"].date() in dates and r["ts"].hour in hours:
            k = (r["ts"].date(), r["ts"].hour)
            if k not in cell or r["avail"] < cell[k]["avail"]:
                cell[k] = r
    per_hour = {h: min((c["avail"] for (d, hh), c in cell.items() if hh == h), default=None) for h in hours}
    blame: dict = defaultdict(lambda: [0, 0.0])
    for c in cell.values():
        if c["avail"] < floor:
            for nm, mb in ((c["top"], c["top_mb"]), (c.get("top2"), c.get("top2_mb"))):
                if nm:
                    blame[nm][0] += 1
                    blame[nm][1] = max(blame[nm][1], mb)
    return {"dates": dates, "cell": cell, "per_hour_min": per_hour, "blame": dict(blame),
            "under": sum(1 for c in cell.values() if c["avail"] < floor), "hours_seen": len(cell)}


def print_evenings(rows: list[dict], nights: int, floor: float) -> None:
    e = evening_attribution(rows, nights, floor)
    print("EVENING ATTRIBUTION 00Z-07Z, last %d nights (%s -> %s), gate floor %.0f MB" % (
        len(e["dates"]), e["dates"][0] if e["dates"] else "-", e["dates"][-1] if e["dates"] else "-", floor))
    for (d, h), c in sorted(e["cell"].items()):
        print("  %s %02dZ: %4.0f MB at %s  %s %.0f MB%s%s" % (d, h, c["avail"], c["ts"].strftime("%H:%M"), c["top"], c["top_mb"],
              ("  + %s %.0f MB" % (c["top2"], c["top2_mb"])) if c.get("top2") else "", "  <floor" if c["avail"] < floor else ""))
    print("per-hour minimum over the window: " + " ".join("%02dZ:%s" % (h, "-" if v is None else "%.0f" % v) for h, v in e["per_hour_min"].items()))
    print("hours under floor: %d of %d" % (e["under"], e["hours_seen"]))
    print("who is in the room when an hour is under the floor (process: hours, peak MB):")
    for nm, (n, mb) in sorted(e["blame"].items(), key=lambda kv: -kv[1][0]):
        print("  %-42s %2d  %.0f MB" % (nm, n, mb))


def summary_line(rows: list[dict], floor: float = GATE_FLOOR, nights: int = 7) -> str:
    """One line for the session scan: the install gate at a glance."""
    if not rows:
        return "MEM GATE: NO SAMPLES (unmeasured, not green)"
    e = evening_attribution(rows, nights, floor)
    vals = [v for v in e["per_hour_min"].values() if v is not None]
    worst = min(vals) if vals else None
    last = max(r["ts"] for r in rows)
    return "MEM GATE %s: 00Z-07Z worst hour %s MB vs %.0f, %d of %d hours under floor over %d nights (samples to %s)" % (
        "GREEN" if worst is not None and worst >= floor and e["under"] == 0 else "RED", "-" if worst is None else "%.0f" % worst, floor,
        e["under"], e["hours_seen"], len(e["dates"]), last.strftime("%m-%d %H:%MZ"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--evenings", type=int, metavar="N", help="W163.4: per-hour 00Z-07Z attribution for the last N nights, then exit")
    ap.add_argument("--summary", action="store_true", help="W163.4: one MEM GATE line, then exit")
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
    if a.summary:
        print(summary_line(rows, a.floor if a.floor != 250.0 else GATE_FLOOR))
        return 0
    if a.evenings:
        print_evenings(rows, a.evenings, a.floor if a.floor != 250.0 else GATE_FLOOR)
        return 0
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
    print("top process at each UTC hourly minimum (hour: min MB at HH:MM, top process RSS MB):")
    for h, r in sorted(s["hour_rows"].items()):
        print("  %s: %.0f MB at %s  %s %.0f MB%s%s" % (h, r["avail"], r["ts"].strftime("%H:%M"), r["top"], r["top_mb"],
                                                    ("  + %s %.0f MB" % (r["top2"], r["top2_mb"])) if r.get("top2") else "",
                                                    "  <floor" if r["avail"] < a.floor else ""))
    print("MEMORY %s (floor %.0f MB; also needs 0 OOM kills from box_memory_read)" % ("GREEN" if s["green"] else "NOT GREEN", a.floor))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
