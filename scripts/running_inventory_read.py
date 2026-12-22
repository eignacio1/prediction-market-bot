#!/usr/bin/env python3
"""W170.7: the box readback behind R1 / R2 (CLAUDE.md "RUNNING - built vs running", METHODS_LIBRARY M9). Read-only.

Per built component: the newest row time it wrote and the rows it wrote in the last 48 h. Only times and counts are printed -- never a price,
a result or a P&L. States come from ``running_inventory.evaluate`` (one rule, not two); a component with no readback is UNKNOWN, never running.

On top of the committed inventory this adds what it did not list:
  order stream   the props, engine-routed and props-shape demo order logs (arm = switch:ARM_ORDERS, combo = switch:PM_COMBO_RFQ_DEMO);
                 a row that is an ORDER counts, a skip row does not
  board producer draws per sport (exp_output/BOARD_ENGINES/RUNS.jsonl, step produce, status ok) and the board challenger
  install_key    every ``*_install`` box task, read against the box's own crontab: no cron line = off; a line = installed, and it runs only
                 if the file that line appends to was written inside the window

Output: one ``C|id|kind|phase|state|last_row|rows48h|gate|age_days`` line per component (``distance_to_optimum`` parses these lines off the
committed result). rows48h is "-" where the evidence is a file time and no row can be counted.

Usage: python3 scripts/running_inventory_read.py [--repo PATH]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(REPO / "src"))

import running_inventory as ri  # noqa: E402
from prediction_market_bot.io_jsonl import iter_ledger_lines, ledger_files  # noqa: E402
from prediction_market_bot.pregame_shadow import silent_arms as sa  # noqa: E402

RESULT_GLOB = "*_running_inventory_read.md"
COUNT_H = 48.0
TIME_KEYS = ri.TIME_KEYS + ("run_at",)
LINE_RE = re.compile(r"^C\|([^|]+(?:\|[^|]*?)*?)\|(cell_runner|engine_model|tree_split|logging_key|order_path|box_install|muse_intake|install_key)"
                     r"\|(\w+)\|([\w/]+)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)$")


# --------------------------------------------------------------------------- supplements
def _order(key: str, directory: str, switch_defined_in: str) -> dict:
    return dict(id=f"stream:{key}", kind="order_path", phase="incident", sport=None, cfg="on", source=switch_defined_in, built_on=None,
                evidence={"type": "ledger", "dir": directory, "glob": "orders.jsonl", "field": "event", "equals": "order"})


def _producer(sport: str) -> dict:
    return dict(id=f"producer:board_{sport.lower()}", kind="engine_model", phase="preparation", sport=sport, cfg="on", built_on=None,
                source="scripts/run_board_engines.py",
                evidence={"type": "ledger", "dir": "exp_output/BOARD_ENGINES", "glob": "RUNS.jsonl", "sport": sport,
                          "where": {"sport": sport.lower(), "step": "produce", "status": "ok"}})


def stream_and_producer_items() -> list[dict]:
    out = [_order("props_arm_orders", "logs/props_arm_orders", "scripts/run_props_arm_orders.py"),
           _order("engine_arm_orders", "logs/engine_arm_orders", "scripts/run_engine_arm_orders.py"),
           _order("props_shape_orders", "logs/props_shape_orders", "scripts/run_props_shape_orders.py")]
    out += [_producer(s) for s in ("NFL", "NBA", "NHL")]
    out.append(dict(id="producer:board_challenger", kind="engine_model", phase="preparation", sport=None, cfg="on", built_on=None,
                    source="scripts/run_board_challenger.py",
                    evidence={"type": "ledger", "dir": "exp_output/BOARD_CHALLENGER", "glob": "BOARD_CHALLENGER.jsonl"}))
    return out


def order_event_names() -> dict[str, str]:
    """The ORDER_EVENT value each writer logs, read from its module (a skip row is not an order)."""
    from prediction_market_bot.decision_trees import engine_arm_orders, props_arm_orders, props_shape_orders
    return {"stream:props_arm_orders": props_arm_orders.ORDER_EVENT, "stream:engine_arm_orders": engine_arm_orders.ORDER_EVENT,
            "stream:props_shape_orders": props_shape_orders.ORDER_EVENT}


def box_crontab() -> Optional[str]:
    try:
        r = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def install_keys(repo: Path) -> dict[str, tuple]:
    """{task name: (crontab BEGIN marker or None, script / module markers, installer path)} for every ``*_install`` box task, read from the installer's own
    source: the block and the lines it says it writes."""
    import box_tasks
    out: dict[str, tuple] = {}
    for name, cmd in box_tasks.TASKS.items():
        m = re.search(r"scripts/(\w+\.py)", cmd)
        if not name.endswith("_install") or not m or not (repo / "scripts" / m.group(1)).exists():
            continue
        text = (repo / "scripts" / m.group(1)).read_text(errors="ignore")  # ledger-read-ok: installer source, not a ledger
        begin = re.search(r'^BEGIN = "(# BEGIN [^"]+)"', text, re.M)
        declared = re.search(r"^(?:MARKERS = \(([^)]*)\)|SCRIPT = (\"[^\"]+\"))", text, re.M)
        markers = re.findall(r'"([^"]+)"', declared.group(1) or declared.group(2)) if declared else []
        out[name] = (begin.group(1) if begin else None, markers, f"scripts/{m.group(1)}")
    return out


def cron_lines(crontab: str, begin: Optional[str], markers: list[str]) -> list[str]:
    """The live lines inside the installer's BEGIN/END block, else any live line naming one of its markers (whole name: ``live`` is not ``live_v3``)."""
    lines = crontab.splitlines()
    live = lambda ln: ln.strip() and not ln.lstrip().startswith("#")    # noqa: E731
    if begin and begin in lines:
        i = lines.index(begin)
        end = begin.replace("# BEGIN", "# END", 1)
        j = lines.index(end, i) if end in lines[i:] else len(lines)
        return [ln for ln in lines[i + 1:j] if live(ln)]
    return [ln for ln in lines if live(ln) and any(re.search(re.escape(m) + r"(?![\w])", ln) for m in markers)]


def added_dates(repo: Path, paths: list[str]) -> dict[str, str]:
    """{path: date first committed} from ONE git call (``git log --follow`` per file took minutes); {} without git history."""
    try:
        r = subprocess.run(["git", "-C", str(repo), "log", "--diff-filter=A", "--name-only", "--format=@%cI", "--", *paths],
                           capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return {}
    out, day = {}, None
    for ln in r.stdout.splitlines():
        if ln.startswith("@"):
            day = ln[1:11]
        elif ln and day:
            out[ln] = day          # newest first, so the last write is the first add
    return out


def install_items(repo: Path, crontab: Optional[str]) -> list[dict]:
    items = []
    keys = install_keys(repo)
    added = added_dates(repo, sorted({k[2] for k in keys.values()}))
    for name, (begin, markers, installer) in sorted(keys.items()):
        it: dict[str, Any] = dict(id=f"key:{name}", kind="install_key", phase="incident", sport=None, built_on=added.get(installer), source=installer,
                                  cfg="on", evidence={"type": "none", "why": "the installer declares no crontab block or marker", "gg": "W170.7"})
        items.append(it)
        if not (begin or markers):
            continue
        if crontab is None:
            it["evidence"] = {"type": "none", "why": "crontab not readable here", "gg": "W170.7"}
            continue
        lines = cron_lines(crontab, begin, markers)
        if not lines:
            it.update(cfg="off", gate="approval", text=f"{name}: no line in the box crontab (never installed, or removed)", evidence=None)
            continue
        # a block of several jobs is read on its first line's log and schedule
        targets = [(ln.split()[:5], t) for ln in lines for t in re.findall(r">>\s*(\S+)", ln)]
        if targets:
            sched, path = targets[0]
            it.update(schedule=" ".join(sched), evidence={"type": "file", "path": path, "max_age_h": None})
        else:
            it["evidence"] = {"type": "none", "why": "the cron line appends to no file", "gg": "W170.7"}
    return items


def assemble(repo: Path, crontab: Optional[str]) -> dict:
    """The committed inventory plus the supplements. Order-stream predicates use each writer's own ORDER_EVENT."""
    inv = json.loads((Path(repo) / ri.INVENTORY_REL).read_text())  # ledger-read-ok: the committed inventory JSON (small), not a ledger
    extra = stream_and_producer_items()
    names = order_event_names()
    for it in extra:
        if it["id"] in names:
            it["evidence"]["equals"] = names[it["id"]]
    return dict(inv, items=inv["items"] + extra + install_items(Path(repo), crontab))


# --------------------------------------------------------------------------- one streaming pass per ledger set
def _matches(row: dict, ev: dict) -> bool:
    if ev.get("field") and not ri._field(row, ev["field"]):
        return False
    if ev.get("equals") is not None and ri._field(row, ev["field"]) != ev["equals"]:
        return False
    return all(row.get(k) == v for k, v in (ev.get("where") or {}).items())


def _row_time(row: dict) -> Optional[datetime]:
    return next((x for x in (sa._parse(row.get(k)) for k in TIME_KEYS) if x), None)


def scan(repo: Path, wants: list[tuple[str, list, Any]], now: datetime) -> dict[str, tuple]:
    """``wants`` = [(id, [ledger paths], predicate)]. Returns {id: (newest row time or None, rows in the last 48 h)}.
    A file is streamed once for every component that reads it, one line in memory at a time; a ledger not written for 48 h counts 0 rows and
    its newest row is found in the tail only."""
    since = now - timedelta(hours=COUNT_H)
    best: dict[str, Optional[datetime]] = {i: None for i, _, _ in wants}
    n: dict[str, int] = {i: 0 for i, _, _ in wants}
    by_file: dict[Path, list] = {}
    for i, paths, pred in wants:
        for p in paths:
            by_file.setdefault(Path(p), []).append((i, pred))
    for path, readers in sorted(by_file.items()):
        if not path.exists():
            continue
        fresh = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc) >= since
        lines = iter_ledger_lines(path) if fresh else sa._tail_lines(path, ri.TAIL_BYTES)
        for ln in lines:
            try:
                row = json.loads(ln)
            except ValueError:
                continue
            if not isinstance(row, dict):
                continue
            t = _row_time(row)
            if not t or t > now:
                continue
            for i, pred in readers:
                if pred(row):
                    best[i] = t if best[i] is None or t > best[i] else best[i]
                    n[i] += t >= since
    return {i: (best[i], n[i]) for i in best}


def wants_for(repo: Path, items: list) -> list:
    import distance_to_optimum as dto
    out = []
    for it in items:
        ev = it.get("evidence")
        if it["cfg"] != "on" or not ev:
            continue
        if ev["type"] == "b1h":
            files = dto.cell_ledger(repo, ev["market_type"], ev["band"])
            if files is None:
                continue
            ok = dto.cell_row_filter(ev["market_type"], ev["band"])
            out.append((it["id"], [Path(f) for f in files], ok or (lambda r: True)))
        elif ev["type"] == "ledger" and (repo / ev["dir"]).exists():
            out.append((it["id"], ledger_files(repo / ev["dir"], ev["glob"]), lambda r, ev=ev: _matches(r, ev)))
    return out


# --------------------------------------------------------------------------- states, then lines
def read(repo: Path = REPO, now: Optional[datetime] = None, crontab: Optional[str] = None) -> dict:
    repo = Path(repo)
    now = now or datetime.now(timezone.utc)
    inv = assemble(repo, crontab)
    res = ri.evaluate(inv, repo, now)
    counts = scan(repo, wants_for(repo, inv["items"]), now) if res["basis"]["on_box"] else {}
    by_id = {it["id"]: it for it in inv["items"]}
    import distance_to_optimum as dto
    starts = dto.sport_last_starts(repo, now) if res["basis"]["on_box"] else {}
    for r in res["items"]:
        it = by_id[r["id"]]
        r["rows48h"] = None
        if r["id"] not in counts:
            continue
        t, r["rows48h"] = counts[r["id"]]
        r["last_row"] = t.strftime("%Y-%m-%dT%H:%MZ") if t else r["last_row"]
        ev = it["evidence"]
        if ev["type"] == "ledger" and ("where" in ev or r["id"].startswith(("stream:", "producer:"))) and r["state"] != "off" and starts.get(it.get("sport")) != "unreadable":
            # the supplements' predicates are applied on the full file here, not on evaluate()'s single-field tail read
            start = starts.get(it.get("sport")) if it.get("sport") else None
            floor = (start if isinstance(start, datetime) else now) - timedelta(hours=dto.HONEST_GRACE_H)
            r["state"] = "running" if t and t >= floor else "not_writing"
            r.update(gate=None if r["state"] == "running" else "defect", last_row=t.strftime("%Y-%m-%dT%H:%MZ") if t else None,
                     age_days=None if r["state"] == "running" or not t else (now - t).days)
    return res


def render_line(r: dict) -> str:
    def s(v):
        return "-" if v is None else str(v)
    state = "UNKNOWN" if r["state"] in ("unverifiable", "n/a") else r["state"]
    return "|".join(["C", r["id"], r["kind"], r["phase"], state, s(r["last_row"]), s(r.get("rows48h")), s(r.get("gate") if state != "running" else None), s(r["age_days"])])


def parse_lines(text: str) -> list[dict]:
    """The inverse of ``render_line`` (ids contain '|' in cron keys, so the eight trailing fields are split from the right)."""
    out = []
    for ln in text.splitlines():
        if not ln.startswith("C|"):
            continue
        parts = ln[2:].rsplit("|", 7)
        if len(parts) != 8:
            continue
        i, kind, phase, state, last, rows, gate, age = parts
        out.append(dict(id=i, kind=kind, phase=phase, state="unverifiable" if state == "UNKNOWN" else state, last_row=None if last == "-" else last,
                        rows48h=None if rows == "-" else int(rows), gate=None if gate == "-" else gate, age_days=None if age == "-" else int(age)))
    return out


def r1_by_kind(items: list) -> list[str]:
    """R1 = running / built per phase x kind, never pooled. Out-of-season and identity-copy components are not in "built"; UNKNOWN stays in it."""
    lines = []
    for phase in ri.PHASES:
        for kind in ri.KINDS + ("install_key",):
            sel = [i for i in items if i["phase"] == phase and i["kind"] == kind]
            if not sel:
                continue
            n = lambda *s: sum(1 for i in sel if i["state"] in s)    # noqa: E731
            tail = f" · not counted: {n('out_of_season')} out of season, {n('identity_copy')} identity-copy" if n("out_of_season", "identity_copy") else ""
            lines.append(f"R1 {phase:13} {kind:12} {n('running'):>3} / {len(sel) - n('out_of_season', 'identity_copy'):<3} running · "
                         f"{n('not_writing')} installed not writing · {n('off')} off · {n('unverifiable', 'n/a')} UNKNOWN{tail}")
    return lines


def current(repo: Path = REPO, now: Optional[datetime] = None) -> tuple[dict, str]:
    """(states, basis) for ``distance_to_optimum``: measured here on the box; elsewhere the newest committed box readback, with the gate text
    joined from the inventory; with neither, the local evaluation, where what needs the box stays UNKNOWN."""
    repo = Path(repo)
    now = now or datetime.now(timezone.utc)
    import distance_to_optimum as dto
    if any((repo / r).exists() for r, _ in dto.B1H_LEDGER_ROOTS):
        return read(repo, now, box_crontab()), "box ledgers and crontab, read now"
    for p in reversed(sorted((repo / ri.RESULTS_REL).glob(RESULT_GLOB))):
        text = p.read_text(errors="ignore")  # ledger-read-ok: a committed box result (under 60 KB), not a ledger
        items = parse_lines(text)
        if items:
            known = {i["id"]: i for i in assemble(repo, None)["items"]}
            for r in items:
                r["text"] = (known.get(r["id"]) or {}).get("text") or f"gate {r['gate']} as read on the box"
                r["age_basis"] = "as read on the box" if r["age_days"] is not None else None
            return {"items": items}, f"box result {p.name}"
    return read(repo, now, None), "no ledgers here and no running_inventory_read result: what needs the box is UNKNOWN"


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=str(REPO))
    a = ap.parse_args(argv)
    now = datetime.now(timezone.utc)
    res = read(Path(a.repo), now, box_crontab())
    b = res["basis"]
    print(f"RUNNING readback {now:%Y-%m-%dT%H:%MZ} · " + ("box ledgers" if b["on_box"] else "NO ledgers in this checkout: states below are not a box readback")
          + f" · running = newest row inside B1H's {b['grace_h']:g} h grace · rows48h = rows in the last {COUNT_H:g} h")
    print("\n".join(r1_by_kind(res["items"])))
    for r in res["items"]:
        print(render_line(r))
    try:
        import resource
        print(f"peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // (1024 * 1024 if sys.platform == 'darwin' else 1024)} MB")
    except ImportError:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
