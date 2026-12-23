#!/usr/bin/env python3
"""W130.1: install the NFL in-play shadow cron line (live NFL state priced vs Kalshi, shadow rows only; no order, stake or kelly) that
deploy/cron.nfl_inplay mirrors -- ONLY when the SURFACE BUDGET allows (Hard Rule 14) -- and read back what it
wrote. Runs ON the box (via scripts/box_tasks.py), and only when the operator approves the task `nfl_inplay_install`
by name. Same mechanics as scripts/ride_board_install.py (budget probe, crontab backup-or-abort, one BEGIN/END block, no other
line touched). The registry entry is `paused` until then: the operator's named approval IS the activation, so this installer
accepts that entry's key whether paused or live (and no other paused key); flip the registry to live after it runs.

  install    budget probe -> backup -> append the missing line inside `# BEGIN/END W130.1 NFL INPLAY SHADOW LINE`.
  uninstall  removes exactly that block (backup first).
  readback   the installed line, the cron log tail and the shadow ledgers with sizes and mtimes.

Exit code is 0 in every outcome except a crontab write that did not verify.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import archive_cron_install as aci  # noqa: E402

CRON_CONF = ROOT / "deploy" / "cron.nfl_inplay"
BEGIN = "# BEGIN W130.1 NFL INPLAY SHADOW LINE"
END = "# END W130.1 NFL INPLAY SHADOW LINE"
MARKERS = ("scripts/run_nfl_inplay_shadow.py",)
OWN_KEY = "cron|*/2 17-23,0-6 * * *|scripts/run_nfl_inplay_shadow.py"
LOG = ROOT / "logs" / "nfl_inplay.log"
LEDGERS = ROOT / "data" / "shadow" / "nfl_inplay"


def wanted_lines(conf_text: str, reg: list) -> list[tuple[str, str]]:
    rr = aci._rr()
    live = {c["key"] for c in reg if c.get("kind") == "cron" and (c.get("status") == "live" or
                                                                 (c.get("status") == "paused" and c.get("key") == OWN_KEY))}
    out = []
    for raw in conf_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or len(line.split()) < 6 or not any(aci.marker_in(line, m) for m in MARKERS):
            continue
        key, _ = rr._cron_key(line)
        if key in live:
            out.append((key, line))
    return out


def merged_crontab(current: str, add: list[tuple[str, str]]) -> str:
    body = current if current.endswith("\n") or not current else current + "\n"
    return body + "\n".join([BEGIN] + [l for _, l in add] + [END]) + "\n"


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


def block_lines(current: str):
    """Stripped lines strictly between BEGIN and END, or None when the block is absent (W159.5)."""
    lines = current.splitlines()
    i = next((k for k, l in enumerate(lines) if l.strip() == BEGIN), None)
    if i is None:
        return None
    j = next((k for k, l in enumerate(lines) if l.strip() == END and k > i), None)
    if j is None:
        raise SystemExit("crontab has the BEGIN marker without END; refusing to edit")
    return [l.strip() for l in lines[i + 1:j]]


def install(live_fn=None, read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup,
            conf_text=None, reg=None) -> int:
    rr = aci._rr()
    reg = rr.load() if reg is None else reg
    conf_text = CRON_CONF.read_text() if conf_text is None else conf_text
    ev = aci._budget(live_fn)
    if ev.get("error"):
        print("REFUSED: SURFACE BUDGET could not be read (%s); nothing installed" % ev["error"])
        return 0
    cur = read()
    wanted = wanted_lines(conf_text, reg)
    have = block_lines(cur)
    # W159.5: the installed block differs from deploy/cron.nfl_inplay (an env value was added). missing_lines() matches whole lines, so
    # without this the new line would be appended BESIDE the old one: two runners, and the old (ESPN, blind) one can win the flock.
    replacing = have is not None and bool(wanted) and sorted(have) != sorted(l for _, l in wanted)
    add = wanted if replacing else aci.missing_lines(cur, wanted)
    blocking, exempt = aci.gate(ev, set() if replacing else {k for k, _ in add})
    print("SURFACE BUDGET: %s (box HEAD %s, as of %s)" % (ev.get("budget"), ev.get("head"), ev.get("as_of")))
    for r in exempt:
        print("  exempt (own first-run state): %s" % r)
    if blocking:
        print("REFUSED: Hard Rule 14 -- no new live component while the budget is RED. Red items:")
        for r in blocking:
            print("  - %s" % r)
        return 0
    if not add:
        print("ALREADY INSTALLED: the NFL in-play shadow line is in the crontab; nothing changed")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    if replacing:
        old_lines = set(have)
        write(merged_crontab(without_block(cur)[0], add))
        after = read().splitlines()
        kept = [l for l in cur.splitlines() if l.strip() not in old_lines and l.strip() not in (BEGIN, END)]
        ok = (all(l in after for l in kept) and all(l in after for _, l in add) and not any(h in after for h in old_lines)
              and sum(1 for l in after if "scripts/run_nfl_inplay_shadow.py" in l) == len(add))
        for k, l in add:
            print("  + %s" % l[:120])
        print("REPLACED: the in-play block now matches deploy/cron.nfl_inplay (%d line); every other crontab line preserved" % len(add)
              if ok else "ERROR: crontab write did not verify")
        return 0 if ok else 1
    write(merged_crontab(cur, add))
    after = read().splitlines()
    ok = all(l in after for l in cur.splitlines()) and all(l in after for _, l in add)
    for k, l in add:
        print("  + %s" % l[:120])
    print("INSTALLED: %d in-play line(s) appended; every prior crontab line preserved" % len(add) if ok
          else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def uninstall(read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup) -> int:
    cur = read()
    new, changed = without_block(cur)
    if not changed:
        print("NOT INSTALLED: no W130.1 block in the crontab; nothing changed")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(new)
    after = read()
    ok = BEGIN not in after and all(l in after.splitlines() for l in new.splitlines())
    print("UNINSTALLED: W130.1 block removed; every other crontab line preserved" if ok else
          "ERROR: crontab write did not verify")
    return 0 if ok else 1


def readback() -> int:
    lines = aci._crontab_read().splitlines()
    if BEGIN in (l.strip() for l in lines):
        i = next(k for k, l in enumerate(lines) if l.strip() == BEGIN)
        j = next((k for k, l in enumerate(lines) if l.strip() == END and k > i), len(lines))
        print("CRONTAB BLOCK (%d lines):" % (j - i - 1))
        print("\n".join(l[:170] for l in lines[i:j + 1]))
    else:
        print("CRONTAB BLOCK: not installed")
    d = LEDGERS
    for f in sorted(list(d.glob("*.jsonl")) + list(d.glob("*.json"))) if d.exists() else []:
        print("  %s  %d bytes  mtime %s" % (f.name, f.stat().st_size, datetime.fromtimestamp(f.stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")))
    if not d.exists():
        print("  data/shadow/nfl_inplay: (none yet)")
    print("\nLOG TAIL (logs/nfl_inplay.log), error lines in last 500: %s" % (
        sum(1 for l in LOG.read_text().splitlines()[-500:] if "Traceback" in l or "ERROR" in l) if LOG.exists() else "no log"))
    print("\n".join(LOG.read_text().splitlines()[-6:]) if LOG.exists() else "  (no log yet)")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("install", "uninstall", "readback"):
        print(__doc__)
        sys.exit(2)
    sys.exit({"install": install, "uninstall": uninstall, "readback": readback}[cmd]())
