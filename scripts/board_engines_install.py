#!/usr/bin/env python3
"""W168.1: install the one daily board-engines cron line (producer + board challenger; no order, stake or kelly) that
deploy/cron.board_engines mirrors, ONLY when the SURFACE BUDGET allows (Hard Rule 14), and read back what it wrote. Runs ON
the box (via scripts/box_tasks.py), and only when the operator approves the task `board_engines_install` by name. Same
mechanics as scripts/nba_combo_shadow_install.py (budget probe, crontab backup-or-abort, one BEGIN/END block, no other line
touched). The registry entry is `paused` until then; flip it to live after this runs.

  install    budget probe -> backup -> append the line inside `# BEGIN/END W168.1 BOARD ENGINES LINE`.
  uninstall  removes exactly that block (backup first).
  readback   the installed line, the log tail and the two stores it writes, with mtimes.

Exit code is 0 in every outcome except a crontab write that did not verify.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import archive_cron_install as aci  # noqa: E402

CRON_CONF = ROOT / "deploy" / "cron.board_engines"
BEGIN = "# BEGIN W168.1 BOARD ENGINES LINE"
END = "# END W168.1 BOARD ENGINES LINE"
MARKERS = ("scripts/run_board_engines.py",)
OWN_KEYS = tuple(f"cron|{t}|scripts/run_board_engines.py" for t in ("0 11 * * *", "5 7 * * *", "30 14 * * *"))
LOG = ROOT / "logs" / "board_engines.log"
STORES = ("exp_output/BOARD_ENGINES", "exp_output/BOARD_CHALLENGER")


def wanted_lines(conf_text: str, reg: list) -> list[tuple[str, str]]:
    rr = aci._rr()
    live = {c["key"] for c in reg if c.get("kind") == "cron" and (c.get("status") == "live" or
                                                                 (c.get("status") == "paused" and c.get("key") in OWN_KEYS))}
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
    kept, changed = current.splitlines(), False
    while BEGIN in (l.strip() for l in kept):          # every block: a later install appends the lines an earlier one lacked (W169.4)
        i = next(k for k, l in enumerate(kept) if l.strip() == BEGIN)
        j = next((k for k, l in enumerate(kept) if l.strip() == END and k > i), None)
        if j is None:
            raise SystemExit("crontab has the BEGIN marker without END; refusing to edit")
        kept, changed = kept[:i] + kept[j + 1:], True
    if not changed:
        return current, False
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
        print("ALREADY INSTALLED: the board engines line is in the crontab; nothing changed")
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
    print("INSTALLED: %d board engines line(s) appended; every prior crontab line preserved" % len(add) if ok
          else "ERROR: crontab write did not verify")
    return 0 if ok else 1


def uninstall(read=aci._crontab_read, write=aci._crontab_write, backup=aci._backup) -> int:
    cur = read()
    new, changed = without_block(cur)
    if not changed:
        print("NOT INSTALLED: no W168.1 block in the crontab; nothing changed")
        return 0
    b = backup(cur)
    if not b:
        print("ABORTED: crontab backup missing or unreadable; nothing written")
        return 0
    print("BACKUP: %s" % b)
    write(new)
    after = read()
    ok = BEGIN not in after and all(l in after.splitlines() for l in new.splitlines())
    print("UNINSTALLED: W168.1 block removed; every other crontab line preserved" if ok else
          "ERROR: crontab write did not verify")
    return 0 if ok else 1


def _tail(path: Path, n: int) -> list[str]:
    with path.open("rb") as fh:          # the last 16 kB only; the log grows for as long as the line is installed
        fh.seek(max(0, path.stat().st_size - 16384))
        return fh.read().decode("utf-8", "replace").splitlines()[-n:]


def readback() -> int:
    lines = aci._crontab_read().splitlines()
    if BEGIN in (l.strip() for l in lines):
        i = next(k for k, l in enumerate(lines) if l.strip() == BEGIN)
        j = next((k for k, l in enumerate(lines) if l.strip() == END and k > i), len(lines))
        print("CRONTAB BLOCK (%d lines):" % (j - i - 1))
        print("\n".join(l[:170] for l in lines[i:j + 1]))
    else:
        print("CRONTAB BLOCK: not installed")
    for name in STORES:
        d = ROOT / name
        files = sorted(d.glob("*")) if d.exists() else []
        for f in files:
            st = f.stat()
            print("  %s/%s  %d bytes  mtime %s" % (name, f.name, st.st_size, datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")))
        if not files:
            print("  %s: (none yet)" % name)
    print("LOG TAIL (logs/board_engines.log):")
    print("\n".join(l[:300] for l in _tail(LOG, 6)) if LOG.exists() else "  (no log yet)")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("install", "uninstall", "readback"):
        print(__doc__)
        sys.exit(2)
    sys.exit({"install": install, "uninstall": uninstall, "readback": readback}[cmd]())
