#!/usr/bin/env python3
"""W178.4: install, read back and remove the two NBA lines this wave wrote (the late who-plays re-price, and the nightly score against
Kalshi). Runs ON the box via scripts/box_tasks.py, and only when the operator approves the ``*_install`` task by name. Neither line places
an order or sizes anything. Same mechanics as scripts/board_engines_install.py: budget probe, crontab backup-or-abort, one BEGIN/END block,
no other line touched. The registry entries stay ``paused`` until the window flips them after the install.

Usage: w178_4_cron_install.py <late|score> <install|uninstall|readback>
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import archive_cron_install as aci  # noqa: E402
import board_engines_install as bei  # noqa: E402

TARGETS = {
    "late": {"conf": "cron.nba_late_reprice", "script": "scripts/run_nba_late_reprice.py", "tag": "W178.4 NBA LATE REPRICE LINES",
             "log": "logs/nba_late_reprice.log", "stores": ("exp_output/BOARD_DRAWS/nba",)},
    "score": {"conf": "cron.engine_vs_kalshi_nightly", "script": "scripts/engine_vs_kalshi_nightly.py", "tag": "W178.4 NBA NIGHTLY SCORE LINE",
              "log": "logs/engine_vs_kalshi_nightly.log", "stores": ("exp_output/ENGINE_VS_KALSHI",)},
}


def markers(t: dict) -> tuple[str, str]:
    return "# BEGIN " + t["tag"], "# END " + t["tag"]


def wanted_lines(t: dict, conf_text: str, reg: list) -> list[tuple[str, str]]:
    """The conf's lines for this job whose registry entry is this job's own (paused before its first install, live after)."""
    rr = aci._rr()
    known = {c["key"] for c in reg if c.get("kind") == "cron" and c.get("status") in ("live", "paused")}
    out = []
    for raw in conf_text.splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and len(line.split()) >= 6 and aci.marker_in(line, t["script"]):
            key, _ = rr._cron_key(line)
            if key in known:
                out.append((key, line))
    return out


def install(t: dict, live_fn=None, read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup, conf_text=None, reg=None) -> int:
    begin, end = markers(t)
    reg = aci._rr().load() if reg is None else reg
    conf_text = (ROOT / "deploy" / t["conf"]).read_text() if conf_text is None else conf_text  # ledger-read-ok: tiny committed cron conf
    ev = aci._budget(live_fn)
    if ev.get("error"):
        print("REFUSED: SURFACE BUDGET could not be read (%s); nothing installed" % ev["error"])
        return 0
    cur = read()
    add = aci.missing_lines(cur, wanted_lines(t, conf_text, reg))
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
        print("ALREADY INSTALLED (or no line with a registry entry): nothing changed")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    body = cur if cur.endswith("\n") or not cur else cur + "\n"
    write(body + "\n".join([begin] + [line for _, line in add] + [end]) + "\n")
    after = read().splitlines()
    ok = all(x in after for x in cur.splitlines()) and all(x in after for _, x in add)
    print("INSTALLED: %d line(s) appended; every prior crontab line preserved" % len(add) if ok else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def without_block(t: dict, current: str) -> tuple[str, bool]:
    begin, end = markers(t)
    kept, changed = current.splitlines(), False
    while begin in (x.strip() for x in kept):
        i = next(k for k, x in enumerate(kept) if x.strip() == begin)
        j = next((k for k, x in enumerate(kept) if x.strip() == end and k > i), None)
        if j is None:
            raise SystemExit("crontab has the BEGIN marker without END; refusing to edit")
        kept, changed = kept[:i] + kept[j + 1:], True
    if not changed:
        return current, False
    return ("\n".join(kept) + "\n") if kept else "", True


def uninstall(t: dict, read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup) -> int:
    cur = read()
    new, changed = without_block(t, cur)
    if not changed:
        print("NOT INSTALLED: no %s block in the crontab; nothing changed" % t["tag"])
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(new)
    after = read()
    ok = markers(t)[0] not in after and all(x in after.splitlines() for x in new.splitlines())
    print("UNINSTALLED; every other crontab line preserved" if ok else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def readback(t: dict, read=aci._crontab_read) -> int:
    lines = [x.strip() for x in read().splitlines()]
    begin, end = markers(t)
    if begin in lines:
        i = lines.index(begin)
        j = next((k for k in range(i + 1, len(lines)) if lines[k] == end), len(lines))
        print("CRONTAB BLOCK (%d lines):" % (j - i - 1))
        print("\n".join(x[:170] for x in lines[i:j + 1]))
    else:
        print("CRONTAB BLOCK: not installed")
    for name in t["stores"]:
        d = ROOT / name
        files = sorted(d.glob("*"), key=lambda f: f.stat().st_mtime)[-8:] if d.exists() else []
        for f in files:
            st = f.stat()
            print("  %s/%s  %d bytes  mtime %s" % (name, f.name, st.st_size, datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")))
        if not files:
            print("  %s: (none yet)" % name)
    log = ROOT / t["log"]
    print("LOG TAIL (%s):" % t["log"])
    print("\n".join(x[:600] for x in bei._tail(log, 8)) if log.exists() else "  (no log yet)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in TARGETS or sys.argv[2] not in ("install", "uninstall", "readback"):
        print(__doc__)
        sys.exit(2)
    sys.exit({"install": install, "uninstall": uninstall, "readback": readback}[sys.argv[2]](TARGETS[sys.argv[1]]))
