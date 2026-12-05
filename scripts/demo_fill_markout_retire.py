#!/usr/bin/env python3
"""W146.4 (PLUMBING): retire the idle demo-fill markout collector's CRON LINE, and read back that the line is gone.

WHY. `scripts/demo_fill_markout_collector.py` has written `new_rows=0` on every run since 11-19: its only input, `shadow_order`
events in logs/demo_fill_policy.jsonl, ended 11-18 00:51Z, and every 10 minutes it still reads ~116 MB of that log. Arm-order
markouts and E3 do NOT depend on it: `arm_orders_read.py` computes them from placement/join.py (its own fills pull + 1-minute
candles), and E3 uses no markouts. Only `paginate_fills` is imported from the collector.

WHAT THIS REMOVES. Exactly the crontab line(s) that run scripts/demo_fill_markout_collector.py, and the
`# BEGIN/END W81.1-B DEMO FILL MARKOUT COLLECTOR` comment block if nothing else is left inside it. Nothing else:
  * scripts/demo_fill_markout_collector.py STAYS (arm_orders_read.py and Look 2 load it by path);
  * exp_output/FORWARD_TEST/markouts/ STAYS (33,535 rows; demo_fill_forward_report.py reads it);
  * the registry entry is NOT edited here. It flips to `retired`, and its staleness alarm goes, only in the change that follows
    this task's readback (the alarm must keep watching until the line is proven gone).

RUNS ONLY ON THE OPERATOR'S APPROVAL of the task `demo_fill_markout_retire` BY NAME, and not before 2026-12-08T10:00Z (enforced
here, not only by convention). NOT RUN by W146.4.

  retire     time gate -> backup -> remove the line -> re-read the crontab and prove the line is gone and no other line moved.
  readback   is the line present? the crontab block, the collector log tail, markouts.jsonl size / mtime. Read-only.

Python 3.9-safe (the box). Same mechanics as scripts/mem_sample_install.py (backup-or-abort, no other line touched).
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import archive_cron_install as aci  # noqa: E402

NOT_BEFORE = datetime(2026, 12, 8, 10, 0, tzinfo=timezone.utc)
BEGIN = "# BEGIN W81.1-B DEMO FILL MARKOUT COLLECTOR"
END = "# END W81.1-B DEMO FILL MARKOUT COLLECTOR"
MARKER = "scripts/demo_fill_markout_collector.py"
LOG = ROOT / "logs" / "demo_fill_markout.log"
MARKOUTS = ROOT / "exp_output" / "FORWARD_TEST" / "markouts" / "markouts.jsonl"


def is_job_line(line: str) -> bool:
    """An active (non-comment) cron line that runs the collector. Token-bounded, like every other installer."""
    s = line.strip()
    return bool(s) and not s.startswith("#") and len(s.split()) >= 6 and aci.marker_in(s, MARKER)


def without_job(current: str) -> Tuple[str, list]:
    """(crontab with the collector line(s) removed, the removed lines). The W81.1-B comment block goes only when nothing but
    comments is left inside it. A BEGIN without its END aborts rather than guess."""
    lines = current.splitlines()
    removed = [l for l in lines if is_job_line(l)]
    kept = [l for l in lines if not is_job_line(l)]
    stripped = [l.strip() for l in kept]
    if BEGIN in stripped:
        i = stripped.index(BEGIN)
        j = next((k for k in range(i + 1, len(stripped)) if stripped[k] == END), None)
        if j is None:
            raise SystemExit("crontab has the W81.1-B BEGIN marker without END; refusing to edit")
        if all((not s) or s.startswith("#") for s in stripped[i + 1:j]):
            kept = kept[:i] + kept[j + 1:]
    return (("\n".join(kept) + "\n") if kept else ""), removed


def retire(now: Optional[datetime] = None, read: Callable[[], str] = aci._crontab_read,
           write: Callable[[str], None] = aci._crontab_write, backup: Callable = aci._backup) -> int:
    now = now or datetime.now(timezone.utc)
    if now < NOT_BEFORE:
        print("REFUSED: not before %s (now %s); nothing changed" % (NOT_BEFORE.strftime("%Y-%m-%dT%H:%MZ"), now.strftime("%Y-%m-%dT%H:%MZ")))
        return 0
    cur = read()
    new, removed = without_job(cur)
    if not removed:
        print("NOT INSTALLED: no collector line in the crontab; nothing changed")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(new)
    after = read()
    after_lines = after.splitlines()
    gone = not any(is_job_line(l) for l in after_lines)
    others_kept = after_lines == new.splitlines()
    for l in removed:
        print("  - %s" % l[:140])
    if gone and others_kept:
        print("READBACK OK: the collector line is gone and every other crontab line is unchanged (%d lines)" % len(after_lines))
        print("NEXT (separate change, only after this readback): registry entry -> retired and its staleness alarm removed.")
        return 0
    print("ERROR: readback did not verify (line gone=%s, other lines unchanged=%s); the backup above is the pre-change crontab" % (gone, others_kept))
    return 1


def _tail(path: Path, n: int = 3, chunk: int = 8192) -> list:
    """Last n lines of a log without reading the whole file."""
    try:
        with open(str(path), "rb") as fh:
            fh.seek(0, 2)
            size = fh.tell()
            fh.seek(max(0, size - chunk))
            return fh.read().decode("utf-8", "replace").splitlines()[-n:]
    except OSError:
        return []


def _stat(path: Path) -> str:
    try:
        st = path.stat()
        return "%d bytes, mtime %s" % (st.st_size, datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    except OSError:
        return "missing"


def readback(read: Callable[[], str] = aci._crontab_read) -> int:
    cur = read()
    present = [l for l in cur.splitlines() if is_job_line(l)]
    print("COLLECTOR CRON LINE: %s" % ("PRESENT (%d)" % len(present) if present else "ABSENT"))
    for l in present:
        print("  %s" % l[:170])
    print("W81.1-B comment block in crontab: %s" % ("yes" if BEGIN in (l.strip() for l in cur.splitlines()) else "no"))
    print("\nLOG logs/demo_fill_markout.log: %s" % _stat(LOG))
    for l in _tail(LOG):
        print("  " + l[:200])
    print("\nmarkouts.jsonl (kept either way): %s" % _stat(MARKOUTS))
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("retire", "readback"):
        print(__doc__)
        sys.exit(2)
    sys.exit({"retire": retire, "readback": readback}[cmd]())
