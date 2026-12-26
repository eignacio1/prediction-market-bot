#!/usr/bin/env python3
"""W183.4: install the daily settle-split-lessons cron line that deploy/cron.results_back mirrors -- only when the SURFACE BUDGET allows (Hard Rule 14)
and the memory gate shows the job fits. Runs ON the server (scripts/box_tasks.py), only when the operator approves `results_back_install` by name.
The registry entry is `paused` until then; flip it to live after the install. Reads public results, writes exp_output/LESSONS/ and settled copies; no order.

  install | uninstall | readback
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts" / "lib")]
import archive_cron_install as aci  # noqa: E402
from install_memory_gate import enforce  # noqa: E402

CRON_CONF = ROOT / "deploy" / "cron.results_back"
BEGIN = "# BEGIN W183.4 RESULTS BACK LINE"
END = "# END W183.4 RESULTS BACK LINE"
OWN_KEY = "cron|20 11 * * *|scripts/results_back.py --scope"
LOG = ROOT / "logs" / "results_back.log"


def wanted_line() -> str:
    return next(l.strip() for l in CRON_CONF.read_text().splitlines() if l.strip() and not l.startswith("#"))


def without_block(cur: str) -> str:
    lines = cur.splitlines()
    if BEGIN not in lines:
        return cur
    i = lines.index(BEGIN)
    if END not in lines[i:]:
        raise SystemExit("crontab has the BEGIN marker without END; refusing to edit")
    kept = lines[:i] + lines[lines.index(END, i) + 1:]
    return "".join(l + "\n" for l in kept)


def install(live_fn=None, read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup, reg=None) -> int:
    reg = aci._rr().load() if reg is None else reg
    ev = aci._budget(live_fn)
    if ev.get("error"):
        print("REFUSED: SURFACE BUDGET could not be read (%s); nothing installed" % ev["error"])
        return 0
    cur = read()
    if BEGIN in cur.splitlines():
        print("ALREADY INSTALLED; nothing changed")
        return 0
    blocking = aci.gate(ev, {OWN_KEY})[0] + enforce({OWN_KEY}, reg, ev)
    if blocking:
        print("REFUSED (surface budget / memory gate):")
        for r in blocking:
            print("  - %s" % r)
        return 0
    if not backup(cur):
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    body = cur if not cur or cur.endswith("\n") else cur + "\n"
    write(body + "\n".join([BEGIN, wanted_line(), END]) + "\n")
    after = read().splitlines()
    ok = wanted_line() in after and all(l in after for l in cur.splitlines())
    print("INSTALLED: 1 line appended; every prior crontab line preserved" if ok else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def uninstall(read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup) -> int:
    cur = read()
    new = without_block(cur)
    if new == cur:
        print("NOT INSTALLED; nothing changed")
        return 0
    if not backup(cur):
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    write(new)
    ok = BEGIN not in read().splitlines()
    print("UNINSTALLED" if ok else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def readback() -> int:
    print("CRONTAB LINE: %s" % ("installed" if BEGIN in aci._crontab_read().splitlines() else "not installed"))
    lines = LOG.read_text().splitlines() if LOG.exists() else []
    print("\n".join(l[:400] for l in lines if l.startswith(("RUN ", "TRUTH ", "ALARM", "Traceback"))) [-4000:] or "(no log yet)")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("install", "uninstall", "readback"):
        print(__doc__)
        sys.exit(2)
    sys.exit({"install": install, "uninstall": uninstall, "readback": readback}[cmd]())
