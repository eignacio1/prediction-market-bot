#!/usr/bin/env python3
"""W134.6 (GG-2014): one line a minute to logs/mem_sample.log -- MemAvailable, SwapFree, load, and the biggest process by RSS.

Why: the box kept no memory history, so "MemAvailable >= 250 MB at the slate peak" could not be read after the fact (W134.6). Read-only on the
system: reads /proc, appends one ~70-byte line. No network, no order, no state. Stdlib only, ~10 MB.
Line: ISO-UTC avail_mb swapfree_mb load1 top_rss_mb top_comm [second_rss_mb second_comm]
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


# Interpreter options that consume the next argument (so `python -W ignore -m mod` finds `mod`, not `ignore`).
_ARG_OPTS = {"-W", "-X", "-Q"}


def process_name(argv: list[str], comm: str = "") -> str:
    """W139.3 (GG-2030): what to call a process. `python -m pkg.mod` is named `pkg.mod` (it used to read "python", which hid the
    nba_engine.live_v* crons); `python -c` is `python_-c`; otherwise the first `.py` argument (unchanged), else argv[0]'s basename."""
    if not argv:
        return comm or "-"
    i = 1
    while i < len(argv) and argv[i].startswith("-"):  # interpreter options end at the first non-option (a script) or at -m / -c
        a = argv[i]
        if a == "-m" and i + 1 < len(argv):
            return argv[i + 1][:40].replace(" ", "_")
        if a.startswith("-m") and len(a) > 2 and not a.startswith("--"):
            return a[2:][:40].replace(" ", "_")
        if a == "-c":
            return "python_-c"
        i += 2 if a in _ARG_OPTS else 1
    what = next((Path(a).name for a in argv[1:] if a.endswith(".py")), Path(argv[0]).name)
    return what[:40].replace(" ", "_")


def top_processes(proc: Path = Path("/proc"), k: int = 2) -> list[tuple[float, str]]:
    """The k biggest processes by RSS, largest first, as (MB, name). W139.3: two, so a minute where two heavy jobs overlap can be named."""
    found = []
    for p in proc.iterdir():
        if not p.name.isdigit():
            continue
        try:
            rss = 0.0
            for ln in (p / "status").read_text().splitlines():  # ledger-read-ok: /proc/<pid>/status, cmdline, comm: kernel-generated, a few kB each
                if ln.startswith("VmRSS:"):
                    rss = int(ln.split()[1]) / 1024.0
                    break
            if rss > 0:
                argv = [x for x in (p / "cmdline").read_bytes().decode(errors="replace").split("\0") if x]  # ledger-read-ok: /proc/<pid>/status, cmdline, comm: kernel-generated, a few kB each
                found.append((rss, process_name(argv, (p / "comm").read_text().strip() if not argv else "")))  # ledger-read-ok: /proc/<pid>/status, cmdline, comm: kernel-generated, a few kB each
        except OSError:
            continue
    found.sort(key=lambda t: -t[0])
    return found[:k] or [(0.0, "-")]


def top_process(proc: Path = Path("/proc")) -> tuple[float, str]:
    return top_processes(proc, 1)[0]


def line(now: datetime, mem: dict, load1: str, top: tuple[float, str], second: tuple[float, str] | None = None) -> str:
    out = "%s %.0f %.0f %s %.0f %s" % (now.strftime("%Y-%m-%dT%H:%M:%SZ"), mem.get("MemAvailable", -1), mem.get("SwapFree", -1), load1, top[0], top[1])
    return out + (" %.0f %s" % second if second else "")   # W139.3: optional 7th/8th fields; readers that take the first six are unaffected


def main() -> int:
    mem = meminfo(Path("/proc/meminfo").read_text())
    load1 = Path("/proc/loadavg").read_text().split()[0]
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        tops = top_processes()
        f.write(line(datetime.now(timezone.utc), mem, load1, tops[0], tops[1] if len(tops) > 1 else None) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
