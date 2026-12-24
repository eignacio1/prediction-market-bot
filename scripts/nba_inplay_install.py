#!/usr/bin/env python3
"""W177.5: install the NBA in-game recorder cron line that deploy/cron.nba_inplay mirrors (records rows only; no order, stake or
kelly) -- ONLY when the SURFACE BUDGET allows (Hard Rule 14) -- and read back what it wrote. Runs ON the box through
scripts/box_tasks.py, and only when the operator approves the install task by name. Same mechanics as
scripts/nba_engine_props_shadow_install.py (budget probe, crontab backup-or-abort, one BEGIN/END block, no other line touched).

  install          the recorder line as written in the cron file. The Muse lineup read stays OFF: the five on the floor come
                   from Kalshi's feed only, so there is no opening five and no listed outs.
  install-lineups  the same line with PM_MUSE_SNAPSHOT_VENDOR=on PM_MUSE_SNAPSHOT_FAMILIES=nba:lineups set for this one
                   process (both switches are approval-gated, so this is a separate named task). Replaces the plain line.
  uninstall        removes exactly the block (backup first).
  readback         the installed line, the recorder's --health and the log tail.

Exit code is 0 in every outcome except a crontab write that did not verify.
"""
from __future__ import annotations

import subprocess
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import archive_cron_install as aci  # noqa: E402

CRON_CONF = ROOT / "deploy" / "cron.nba_inplay"
BEGIN = "# BEGIN W176.1 NBA INPLAY SHADOW"
END = "# END W176.1 NBA INPLAY SHADOW"
SCRIPT = "scripts/run_nba_inplay_shadow.py"
OWN_KEY = "cron|* 0-7,17-23 * * *|" + SCRIPT
LOG = ROOT / "logs" / "nba_inplay.log"
GATE = "PM_NBA_INPLAY=1"
LINEUPS = "PM_MUSE_SNAPSHOT_VENDOR=on PM_MUSE_SNAPSHOT_FAMILIES=nba:lineups"


def wanted_lines(conf_text: str, reg: list, lineups: bool = False) -> list[tuple[str, str]]:
    rr = aci._rr()
    ok = any(c.get("kind") == "cron" and c.get("key") == OWN_KEY and c.get("status") in ("live", "paused") for c in reg)
    out = []
    for raw in conf_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or len(line.split()) < 6 or not aci.marker_in(line, SCRIPT):
            continue
        key, _ = rr._cron_key(line)
        if ok and key == OWN_KEY:
            out.append((key, line.replace(GATE, GATE + " " + LINEUPS) if lineups else line))
    return out


def without_block(current: str) -> tuple[str, bool]:
    lines = current.splitlines()
    if BEGIN not in (l.strip() for l in lines):
        return current, False
    i = next(k for k, l in enumerate(lines) if l.strip() == BEGIN)
    j = next((k for k, l in enumerate(lines) if l.strip() == END and k > i), None)
    if j is None:
        raise SystemExit("crontab has the BEGIN marker without END; refusing to edit")
    kept = lines[:i] + lines[j + 1:]
    return ("\n".join(kept) + "\n") if kept else "", True


def merged_crontab(current: str, add: list[tuple[str, str]]) -> str:
    body = current if current.endswith("\n") or not current else current + "\n"
    return body + "\n".join([BEGIN] + [l for _, l in add] + [END]) + "\n"


def install(live_fn=None, read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup,
            conf_text=None, reg=None, lineups: bool = False) -> int:
    rr = aci._rr()
    reg = rr.load() if reg is None else reg
    conf_text = CRON_CONF.read_text() if conf_text is None else conf_text
    ev = aci._budget(live_fn)
    if ev.get("error"):
        print("REFUSED: SURFACE BUDGET could not be read (%s); nothing installed" % ev["error"])
        return 0
    cur = read()
    want = wanted_lines(conf_text, reg, lineups)
    if not want:
        print("REFUSED: no recorder line with a registry row in %s; nothing installed" % CRON_CONF.name)
        return 0
    add = aci.missing_lines(cur, want)
    blocking, exempt = aci.gate(ev, {OWN_KEY})
    print("SURFACE BUDGET: %s (box HEAD %s, as of %s)" % (ev.get("budget"), ev.get("head"), ev.get("as_of")))
    for r in exempt:
        print("  exempt (own first-run state): %s" % r)
    if blocking:
        print("REFUSED: Hard Rule 14 -- no new live component while the budget is RED. Red items:")
        for r in blocking:
            print("  - %s" % r)
        return 0
    if not add:
        print("ALREADY INSTALLED: this recorder line is in the crontab; nothing changed")
        return 0
    base, _ = without_block(cur)  # an earlier block of ours is replaced, never doubled
    if aci.marker_in(base, SCRIPT):
        print("REFUSED: a recorder line exists outside the block; not adding a second one")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(merged_crontab(base, add))
    after = read().splitlines()
    ok = all(l in after for l in base.splitlines()) and all(l in after for _, l in add) \
        and sum(aci.marker_in(l, SCRIPT) for l in after if not l.startswith("#")) == 1
    print("INSTALLED: NBA in-game recorder (lineup read %s); every other crontab line preserved" % ("ON" if lineups else "OFF")
          if ok else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def uninstall(read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup) -> int:
    cur = read()
    new, changed = without_block(cur)
    if not changed:
        print("NOT INSTALLED: no recorder block in the crontab; nothing changed")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(new)
    after = read()
    ok = BEGIN not in after and all(l in after.splitlines() for l in new.splitlines())
    print("UNINSTALLED: recorder block removed; every other crontab line preserved" if ok else
          "ERROR: crontab write did not verify")
    return 0 if ok else 1


def readback() -> int:
    lines = aci._crontab_read().splitlines()
    if BEGIN in (l.strip() for l in lines):
        i = next(k for k, l in enumerate(lines) if l.strip() == BEGIN)
        j = next((k for k, l in enumerate(lines) if l.strip() == END and k > i), len(lines))
        print("CRONTAB BLOCK (lineup read %s):" % ("ON" if LINEUPS in "\n".join(lines[i:j]) else "OFF"))
        print("\n".join(l[:200] for l in lines[i:j + 1]))
    else:
        print("CRONTAB BLOCK: not installed")
    r = subprocess.run([sys.executable, str(ROOT / SCRIPT), "--health"], capture_output=True, text=True, cwd=str(ROOT))
    print("\nHEALTH (exit %d):\n%s" % (r.returncode, (r.stdout + r.stderr)[-2000:].strip()))
    print("\nLOG TAIL (logs/nba_inplay.log):")
    if LOG.exists():
        with open(LOG, errors="replace") as fh:
            print("".join(deque(fh, maxlen=6)).rstrip())
    else:
        print("  (no log yet)")
    return 0


if __name__ == "__main__":
    cmds = {"install": install, "install-lineups": lambda: install(lineups=True), "uninstall": uninstall, "readback": readback}
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in cmds:
        print(__doc__)
        sys.exit(2)
    sys.exit(cmds[cmd]())
