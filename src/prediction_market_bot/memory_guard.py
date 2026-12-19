"""W134.2 (GG-2014): box memory is an alarmed health signal.

The box (984,676 kB RAM) sat at 39-137 MB MemAvailable with 20-39 OOM kills a day (11-26..11-28) and nothing alarmed: memory was not
in deploy/healthcheck.sh, the SURFACE BUDGET or the session scan, and a handoff carried "~430 MB free" for days. This module is the one
place the rule lives; the healthcheck, the budget probe (scripts/runtime_registry.py), STATE_OF_THE_BOT and the install gate
(scripts/lib/install_memory_gate.py) all read it.

THE FLOOR, derived (not a round number):
  FLOOR_MB = 250 = the largest measured single-job peak AFTER the W131.2..W134.1 fixes (nba_player_points T3 at 211 MB, GG-2014 W133.1
  note: ps sampling over ssh, 05:22Z and the 05:47Z 10-minute sample) plus ~18% margin. Cross-checks, all in GG-2014:
    * the largest process the kernel killed before the fixes was 240.5 MB anon-rss (stems 20261129T0217Z_box_memory_read and
      20261129T0524Z_box_memory_read), so 250 MB of free memory is enough to hold that job whole;
    * peaks after the fixes: run_t4_mlb_live 153 MB, demo_cancel_sweeper 137 MB, web_dashboard 135 MB (stem 20261129T0524Z_box_memory_read:
      peak 131.7 / 149.3 / 133.5 MB), combo RFQ fetch 158 MB (W134.1, page size 250);
    * healthy idle read 568 MB (stem 20261129T0524Z_box_memory_read), the bad reads 39-137 MB (stems 20261126T0452Z_box_memory_read,
      20261129T0003Z_box_memory_read, 20261129T0017Z_box_memory_read).
  Below the floor the next job to start can be killed, so it FAILs; it is not a warning.
  ANY OOM kill in the last 24 h FAILs too: one kill is a job that did not run (the combo RFQ was killed twice, 11-27 and 11-28, and wrote
  no row and no log line, GG-2014 W134.1).

Alarm-only module: it reads, prints and (with --record) appends one sample line; it never kills, restarts or changes anything.
Standalone: ``python -m prediction_market_bot.memory_guard [<project dir>] [--record] [--json]``. Prints one line starting ``OK``, ``FAIL`` or
``UNKNOWN`` (UNKNOWN = could not read memory or the kernel log; the healthcheck turns it into a WARN, never into a silent pass).
Env overrides exist for tests only: PMBOT_MEMINFO_FILE PMBOT_OOM_LOG_FILE PMBOT_PROC_DIR.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

FLOOR_MB = 250.0
SAMPLES_REL = "logs/mem_samples.jsonl"
OOM_RE = re.compile(r"Out of memory: Killed process (\d+) \((\S+)\).*?anon-rss:(\d+)kB")
TS_RE = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)")
_INTERESTING = ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree")



def peak_rss_mb(status_path: str = "/proc/self/status") -> float:
    """This process's own peak RSS in MB. Linux: VmHWM, which belongs to the current address space. getrusage's ru_maxrss is NOT used there: the kernel
    carries the parent's high-water mark through fork+exec, so a child started late in a big pytest run reports pytest's peak (W165.2: a bare
    interpreter read 1,208 MB in CI). Fallback (macOS, no /proc): ru_maxrss, bytes on darwin."""
    try:
        with open(status_path) as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    return round(int(line.split()[1]) / 1024.0, 1)
    except OSError:
        pass
    import resource
    ru = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(ru / 1e6 if sys.platform == "darwin" else ru / 1e3, 1)

def parse_meminfo(text: str) -> dict:
    """{"MemTotal": MB, "MemAvailable": MB, "SwapTotal": MB, "SwapFree": MB} for the keys present."""
    out = {}
    for ln in text.splitlines():
        k, _, v = ln.partition(":")
        if k in _INTERESTING and v.split():
            out[k] = round(int(v.split()[0]) / 1024.0, 1)
    return out


def parse_oom(text: str) -> list:
    """One dict per kernel OOM-kill line: pid, comm, anon_rss_mb, ts (journal short-iso stamp, or None)."""
    out = []
    for ln in text.splitlines():
        m = OOM_RE.search(ln)
        if m:
            t = TS_RE.match(ln)
            out.append({"pid": int(m.group(1)), "comm": m.group(2), "anon_rss_mb": round(int(m.group(3)) / 1024, 1),
                        "ts": t.group(1) if t else None})
    return out


def _what(argv: list, comm: str) -> str:
    """The script or module a python process runs, else its comm."""
    cmd = " ".join(argv)
    m = re.search(r"(scripts/\S+\.py|-m prediction_market_bot\.\S+|\S+\.py)", cmd)
    return m.group(1) if m else comm


def top_processes(n: int = 3, proc_dir: str = "/proc") -> list:
    """The n processes with the largest resident set (VmRSS), any command: [{pid, comm, what, rss_mb}]."""
    rows = []
    try:
        entries = list(Path(proc_dir).iterdir())
    except OSError:
        return rows
    for p in entries:
        if not p.name.isdigit():
            continue
        try:
            st = {}
            for ln in (p / "status").read_text().splitlines():
                k, _, v = ln.partition(":")
                if k in ("Name", "VmRSS"):
                    st[k] = v.strip()
            rss = int(st["VmRSS"].split()[0]) / 1024.0 if st.get("VmRSS") else None
            if rss is None:
                continue                       # kernel threads have no VmRSS
            raw = (p / "cmdline").read_bytes() if (p / "cmdline").exists() else b""
            argv = [x.decode(errors="replace") for x in raw.split(b"\0") if x]
            rows.append({"pid": int(p.name), "comm": st.get("Name", "?"), "what": _what(argv, st.get("Name", "?")),
                         "rss_mb": round(rss, 1)})
        except (OSError, KeyError, ValueError, IndexError):
            continue
    return sorted(rows, key=lambda r: -r["rss_mb"])[:n]


def read_oom(since: str = "24 hours ago") -> Optional[list]:
    """OOM kills in the window, or None when the kernel log cannot be read (never an empty list for "could not read")."""
    f = os.environ.get("PMBOT_OOM_LOG_FILE")
    if f:
        try:
            return parse_oom(Path(f).read_text())
        except OSError:
            return None
    try:
        r = subprocess.run(["journalctl", "-k", "--since", since, "--no-pager", "-o", "short-iso"],
                           capture_output=True, text=True, timeout=20)
        if r.returncode == 0:
            return parse_oom(r.stdout)
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def snapshot(project: Optional[str] = None) -> dict:
    """Everything the alarm needs, read once. Keys: mem_available_mb, mem_total_mb, swap_free_mb, oom_kills_24h (None = unreadable),
    killed (the largest killed process), top3, min_available_7d_mb (from logs/mem_samples.jsonl plus this read), ts."""
    mf = os.environ.get("PMBOT_MEMINFO_FILE", "/proc/meminfo")
    try:
        mi = parse_meminfo(Path(mf).read_text())   # ledger-read-ok: /proc/meminfo, a ~1.5 kB kernel file
    except OSError:
        mi = {}
    kills = read_oom()
    top = top_processes(3, os.environ.get("PMBOT_PROC_DIR", "/proc"))
    avail = mi.get("MemAvailable")
    killed = max(kills, key=lambda k: k["anon_rss_mb"]) if kills else None
    snap = {"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "mem_available_mb": avail,
            "mem_total_mb": mi.get("MemTotal"), "swap_free_mb": mi.get("SwapFree"),
            "oom_kills_24h": None if kills is None else len(kills), "killed": killed, "top3": top}
    snap["min_available_7d_mb"] = min_available_7d(project, avail)
    return snap


def min_available_7d(project: Optional[str], now_mb: Optional[float], days: float = 7.0) -> Optional[float]:
    """Lowest MemAvailable among the recorded samples of the last ``days`` and the current read. Reads only the file's tail."""
    vals = [now_mb] if now_mb is not None else []
    if project:
        f = Path(project) / SAMPLES_REL
        try:
            cutoff = datetime.now(timezone.utc).timestamp() - days * 86400
            size = f.stat().st_size
            with open(f, "rb") as fh:
                fh.seek(max(0, size - 65536))
                tail = fh.read().decode(errors="replace").splitlines()   # ledger-read-ok: the last 64 kB only (seek above)
            for ln in tail:
                try:
                    d = json.loads(ln)
                    t = datetime.fromisoformat(d["ts"].replace("Z", "+00:00")).timestamp()
                    if t >= cutoff and d.get("mem_available_mb") is not None:
                        vals.append(float(d["mem_available_mb"]))
                except (ValueError, KeyError, TypeError):
                    continue                    # a torn first line of the tail, or a bad row
        except OSError:
            pass
    return min(vals) if vals else None


def verdict(snap: dict) -> tuple:
    """(status, text) with status OK | FAIL | UNKNOWN. FAIL when MemAvailable < FLOOR_MB or any OOM kill in 24 h; the text names the
    top 3 processes by RSS and the killed process."""
    avail, kills = snap.get("mem_available_mb"), snap.get("oom_kills_24h")
    if avail is None:
        return "UNKNOWN", "MemAvailable could not be read (no /proc/meminfo)"
    top = "; ".join("%s %.0f MB (pid %d)" % (t["what"], t["rss_mb"], t["pid"]) for t in snap.get("top3") or []) or "none read"
    why = []
    if avail < FLOOR_MB:
        why.append("MemAvailable %.0f MB < %.0f MB floor" % (avail, FLOOR_MB))
    k = snap.get("killed")
    if kills:
        why.append("%d OOM kill(s) in 24 h, largest killed: %s %.0f MB anon-rss%s" % (
            kills, k["comm"], k["anon_rss_mb"], (" at " + k["ts"]) if k and k.get("ts") else ""))
    if why:
        return "FAIL", "%s; top 3 by RSS: %s" % ("; ".join(why), top)
    if kills is None:
        return "UNKNOWN", "MemAvailable %.0f MB (floor %.0f) but the kernel OOM log could not be read; top 3 by RSS: %s" % (
            avail, FLOOR_MB, top)
    return "OK", "MemAvailable %.0f MB (floor %.0f MB), 0 OOM kills in 24 h; top 3 by RSS: %s" % (avail, FLOOR_MB, top)


def budget_reason(snap: dict) -> Optional[str]:
    """The SURFACE BUDGET reason for a FAIL snapshot (None when OK or UNKNOWN: an unreadable log is shown, not turned red)."""
    s, text = verdict(snap)
    return ("MEMORY " + text) if s == "FAIL" else None


def record(project: str, snap: dict) -> None:
    f = Path(project) / SAMPLES_REL
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        with open(f, "a") as fh:
            fh.write(json.dumps({"ts": snap["ts"], "mem_available_mb": snap.get("mem_available_mb"),
                                 "oom_kills_24h": snap.get("oom_kills_24h")}) + "\n")
    except OSError:
        pass


def main(argv: Optional[list] = None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    rec = "--record" in a
    as_json = "--json" in a
    a = [x for x in a if x not in ("--record", "--json")]
    project = a[0] if a else None
    snap = snapshot(project)
    s, text = verdict(snap)
    if as_json:
        print(json.dumps({**snap, "status": s, "text": text, "floor_mb": FLOOR_MB}))
        return 0
    print("%s: %s" % (s, text))
    if rec and project and s != "UNKNOWN":
        record(project, snap)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
