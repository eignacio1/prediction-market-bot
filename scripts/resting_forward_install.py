#!/usr/bin/env python3
"""W185.1 / EXP-NBAREST-001: install the one cron line in deploy/cron.resting_forward (the morning-after scorer; no order) ONLY when the
surface budget allows (Hard Rule 14), and read it back. Runs ON the box via scripts/box_tasks.py, and only when the operator approves
`resting_forward_install` by name. Writing the orders is a separate switch: PM_RESTING_ARM=on in deploy/demo_fill.env.

  install | uninstall | readback     Exit 0 in every outcome except a crontab write that did not verify.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import archive_cron_install as aci  # noqa: E402

CRON_CONF = ROOT / "deploy" / "cron.resting_forward"
BEGIN = "# BEGIN W185.1 NBA RESTING RECORD LINE"
END = "# END W185.1 NBA RESTING RECORD LINE"
MARKER = "scripts/resting_forward.py"
OWN_KEY = "cron|32 15 * * *|scripts/resting_forward.py --run"
LOG = ROOT / "logs" / "resting_forward.log"


def wanted_lines(conf_text: str, reg: list) -> list[tuple[str, str]]:
    """The conf's scorer line, only if the registry holds its key as live, or paused under exactly OWN_KEY."""
    rr = aci._rr()
    ok = {c["key"] for c in reg if c.get("kind") == "cron"
          and (c.get("status") == "live" or (c.get("status") == "paused" and c.get("key") == OWN_KEY))}
    out = []
    for raw in conf_text.splitlines():
        line = raw.strip()
        if line.startswith("#") or len(line.split()) < 6 or not aci.marker_in(line, MARKER):
            continue
        key, _ = rr._cron_key(line)
        if key in ok:
            out.append((key, line))
    return out


def merged_crontab(current: str, add: list[tuple[str, str]]) -> str:
    body = current if current.endswith("\n") or not current else current + "\n"
    return body + "\n".join([BEGIN] + [l for _, l in add] + [END]) + "\n"


def without_block(current: str) -> tuple[str, bool]:
    lines = current.splitlines()
    if BEGIN not in lines:
        return current, False
    i = lines.index(BEGIN)
    if END not in lines[i:]:
        raise SystemExit("crontab has the BEGIN marker without END; refusing to edit")
    kept = lines[:i] + lines[lines.index(END, i) + 1:]
    return ("\n".join(kept) + "\n") if kept else "", True


def install(live_fn=None, read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup, conf_text=None, reg=None) -> int:
    reg = aci._rr().load() if reg is None else reg
    conf_text = CRON_CONF.read_text() if conf_text is None else conf_text
    ev = aci._budget(live_fn)
    if ev.get("error"):
        print("REFUSED: SURFACE BUDGET could not be read (%s); nothing installed" % ev["error"])
        return 0
    cur = read()
    add = aci.missing_lines(cur, wanted_lines(conf_text, reg))
    blocking, _ = aci.gate(ev, {k for k, _ in add})
    if blocking:
        print("REFUSED: Hard Rule 14 -- no new live component while the budget is RED:")
        for r in blocking:
            print("  - %s" % r)
        return 0
    if not add:
        print("NOTHING TO ADD: the line is already there, or the registry does not allow it")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(merged_crontab(cur, add))
    after = read().splitlines()
    ok = all(l in after for l in cur.splitlines()) and all(l in after for _, l in add)
    print("INSTALLED: the resting scorer line; every prior line preserved" if ok else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def uninstall(read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup) -> int:
    cur = read()
    new, changed = without_block(cur)
    if not changed:
        print("NOT INSTALLED: nothing changed")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(new)
    ok = BEGIN not in read().splitlines()
    print("UNINSTALLED: every other crontab line preserved" if ok else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def readback() -> int:
    print("CRONTAB: %s" % ("installed" if BEGIN in aci._crontab_read().splitlines() else "not installed"))
    print("\n".join(LOG.read_text().splitlines()[-6:]) if LOG.exists() else "  (no log yet)")
    return 0


if __name__ == "__main__":
    cmds = {"install": install, "uninstall": uninstall, "readback": readback}
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in cmds:
        print(__doc__)
        sys.exit(2)
    sys.exit(cmds[cmd]())
