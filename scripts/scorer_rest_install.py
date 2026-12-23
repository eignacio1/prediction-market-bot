#!/usr/bin/env python3
"""W175.4: install the resting cheap-scorer DEMO-ORDER cron line that deploy/cron.scorer_rest mirrors -- ONLY when the SURFACE BUDGET
allows (Hard Rule 14). Runs ON the box (via scripts/box_tasks.py) after the operator approves `scorer_rest_install` by name. Same
mechanics as scripts/props_shape_orders_install.py. The line turns nothing on: PM_SCORER_REST (deploy/demo_fill.env) is OFF until
the window sets it. The registry entry is `paused` until the install; flip it to live after.

  install    budget probe -> backup -> append the missing line inside `# BEGIN/END W175.4 SCORER REST LINE`.
  uninstall  cancels this stream's resting demo orders, then removes exactly that block (backup first).
  readback   the installed line, the cron log tail and the order log with mtime.

Exit code is 0 in every outcome except a crontab write that did not verify.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import archive_cron_install as aci  # noqa: E402

CRON_CONF = ROOT / "deploy" / "cron.scorer_rest"
BEGIN = "# BEGIN W175.4 SCORER REST LINE"
END = "# END W175.4 SCORER REST LINE"
MARKERS = ("scripts/run_scorer_rest_orders.py",)
OWN_KEY = "cron|*/5 * * * *|scripts/run_scorer_rest_orders.py"
LOG = ROOT / "logs" / "scorer_rest.log"
LEDGERS = ROOT / "logs" / "scorer_rest"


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
    add = aci.missing_lines(cur, wanted_lines(conf_text, reg))
    blocking, exempt = aci.gate(ev, {k for k, _ in add})
    print("SURFACE BUDGET: %s (box HEAD %s, as of %s)" % (ev.get("budget"), ev.get("head"), ev.get("as_of")))
    for r in exempt:
        print("  exempt (own first-run state): %s" % r)
    if blocking:
        print("REFUSED: Hard Rule 14 -- no new live component while the budget is RED. Red items:")
        for r in blocking:
            print("  - %s" % r)
        return 0
    if not add:
        print("ALREADY INSTALLED: the scorer-rest line is in the crontab; nothing changed")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(merged_crontab(cur, add))
    after = read().splitlines()
    ok = all(l in after for l in cur.splitlines()) and all(l in after for _, l in add)
    for k, l in add:
        print("  + %s" % l[:120])
    print("INSTALLED: %d scorer-rest line(s) appended; every prior crontab line preserved" % len(add) if ok
          else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def cancel_resting() -> None:
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "scripts" / "run_scorer_rest_orders.py"), "--cancel-all"], cwd=ROOT, check=False)


def uninstall(read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup, cancel=cancel_resting) -> int:
    cur = read()
    new, changed = without_block(cur)
    if changed and cancel is not None:
        cancel()
    if not changed:
        print("NOT INSTALLED: no W175.4 block in the crontab; nothing changed")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(new)
    after = read()
    ok = BEGIN not in after and all(l in after.splitlines() for l in new.splitlines())
    print("UNINSTALLED: W175.4 block removed; every other crontab line preserved" if ok else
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
    for f in sorted(d.glob("*")) if d.exists() else []:
        print("  %s  %d bytes  mtime %s" % (f.name, f.stat().st_size, datetime.fromtimestamp(f.stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")))
    if not d.exists():
        print("  logs/scorer_rest: (none yet)")
    print("\nLOG TAIL (logs/scorer_rest.log), error lines in last 500: %s" % (
        sum(1 for l in LOG.read_text().splitlines()[-500:] if "Traceback" in l or "ERROR" in l) if LOG.exists() else "no log"))  # ledger-read-ok: the cron text log (summary lines only, one per run)
    print("\n".join(LOG.read_text().splitlines()[-6:]) if LOG.exists() else "  (no log yet)")  # ledger-read-ok: the cron text log (summary lines only, one per run)
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("install", "uninstall", "readback"):
        print(__doc__)
        sys.exit(2)
    sys.exit({"install": install, "uninstall": uninstall, "readback": readback}[cmd]())
