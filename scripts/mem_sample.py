#!/usr/bin/env python3
"""W134.6 (GG-2014): one line a minute to logs/mem_sample.log -- MemAvailable, SwapFree, load, and the biggest process by RSS.

Why: the box kept no memory history, so "MemAvailable >= 250 MB at the slate peak" could not be read after the fact (W134.6). Read-only on the
system: reads /proc, appends one ~70-byte line. No network, no order, no state. Stdlib only, ~10 MB.
Line: ISO-UTC avail_mb swapfree_mb load1 top_rss_mb top_comm
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "logs" / "mem_sample.log"


def meminfo(text: str) -> dict:
    out = {}
    for ln in text.splitlines():
        k, _, v = ln.partition(":")
        if k in ("MemAvailable", "SwapFree"):
            out[k] = int(v.split()[0]) / 1024.0
    return out


def top_process(proc: Path = Path("/proc")) -> tuple[float, str]:
    best = (0.0, "-")
    for p in proc.iterdir():
        if not p.name.isdigit():
            continue
        try:
            rss = 0.0
            for ln in (p / "status").read_text().splitlines():
                if ln.startswith("VmRSS:"):
                    rss = int(ln.split()[1]) / 1024.0
                    break
            if rss > best[0]:
                argv = [x for x in (p / "cmdline").read_bytes().decode(errors="replace").split("\0") if x]
                what = next((Path(a).name for a in argv[1:] if a.endswith(".py")), Path(argv[0]).name if argv else (p / "comm").read_text().strip())
                best = (rss, what[:40].replace(" ", "_"))
        except OSError:
            continue
    return best


def line(now: datetime, mem: dict, load1: str, top: tuple[float, str]) -> str:
    return "%s %.0f %.0f %s %.0f %s" % (now.strftime("%Y-%m-%dT%H:%M:%SZ"), mem.get("MemAvailable", -1), mem.get("SwapFree", -1), load1, top[0], top[1])


def main() -> int:
    mem = meminfo(Path("/proc/meminfo").read_text())
    load1 = Path("/proc/loadavg").read_text().split()[0]
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(line(datetime.now(timezone.utc), mem, load1, top_process()) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
