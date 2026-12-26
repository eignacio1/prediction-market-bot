"""The rolling backlog (operator 2026-10-30 08:26 PT): one reader for 04_EXECUTION/ROLLING_BACKLOG.json.

The strategic window maintains the JSON; terminals never edit it. Two consumers read it through here, so they cannot disagree:
the Visual Dashboard panel (scripts/build_visual_dashboard_html.py) and ROLLING_BACKLOG.md (this script's CLI, never typed by hand).

    python3 scripts/rolling_backlog.py            # write 04_EXECUTION/ROLLING_BACKLOG.md
    python3 scripts/rolling_backlog.py --check    # exit 1 if the .md is not what the JSON renders to, the JSON is invalid, or it is behind the last closed wave
    python3 scripts/rolling_backlog.py --draw 6   # the next N subjects that can start now, in order, and why the others cannot

Python 3.9 safe (the box).
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = "04_EXECUTION/ROLLING_BACKLOG.json"
OUT = "04_EXECUTION/ROLLING_BACKLOG.md"

# Display order of the groups. A ticket's status must be one of these; tickets keep the file's order inside a group.
GROUPS = ("NOW", "NEXT", "LATER", "PARKED", "DONE")
FIELDS = ("id", "order", "status", "lane", "rank", "title", "measure", "why", "source", "wave")


QUEUE = "04_EXECUTION/ACTIVE_QUEUE.md"
SUBJECT_FIELDS = ("id", "order", "status", "area", "pillar", "subject", "today", "exit", "needs", "then")
MIN_READY = 6                     # fewer whole subjects than this that could start = the backlog cannot feed a wave


def validate_subjects(subs: list) -> None:
    ids = [x.get("id") for x in subs]
    if len(set(ids)) != len(ids) or len({x.get("order") for x in subs}) != len(subs):
        raise ValueError("subjects: duplicate id or order")
    for x in subs:
        gone = [k for k in SUBJECT_FIELDS if x.get(k) in (None, "")]
        if gone:
            raise ValueError(f"subject {x.get('id', '?')} has no {', '.join(gone)}")
        if x["status"] not in GROUPS:
            raise ValueError(f"subject {x['id']}: status {x['status']!r}")
        bad = [n for n in x["needs"] if n.startswith("S-") and n not in ids]
        if bad:
            raise ValueError(f"subject {x['id']} needs {', '.join(bad)}, which is not in the list")
        if x["status"] == "DONE" and not x.get("result"):
            raise ValueError(f"subject {x['id']} is DONE without a 'result' (what came back, and where)")


def not_moved(d: dict, root: pathlib.Path = ROOT) -> list:
    """Joining work marked DONE that the code does not show (operator 12-25 17:49 PT). ``moves`` is 'cells 91' (a count in CONNECTION_MAP.json) or 'test <path>'."""
    out = []
    for x in d.get("subjects", []):
        if x["status"] != "DONE" or not x.get("joins"):
            continue
        kind, _, want = str(x.get("moves", "")).partition(" ")
        if not want:
            out.append(f"{x['id']} is DONE with no 'moves': what the bot decides differently, as a count or a test")
        elif kind == "test":
            if not (root / want).is_file():
                out.append(f"{x['id']} is DONE but {want} does not exist")
        else:
            now = json.loads((root / "02_ARCHITECTURE_DESIGN/CONNECTION_MAP.json").read_text(encoding="utf-8"))["numbers"][kind][0]  # ledger-read-ok: a small repo file
            if now < int(want):
                out.append(f"{x['id']} is DONE but the code shows {kind} {now}, not {want}: passed and off is not finished")
    return out


def review_state(d: dict, root: pathlib.Path = ROOT) -> tuple:
    """The whole-project review as live rows (operator 12-25 23:26 PT: "mapped across the project so it doesn't get lost"): (open rows, all rows, defects).

    A row is closed only when every home is: a subject DONE, a gap no longer OPEN. A row with no home, or a home that does not exist, is a defect."""
    rows = (d.get("review") or {}).get("rows", [])
    subs = {x["id"]: x["status"] == "DONE" for x in d.get("subjects", [])}
    text = "\n".join((root / f"03_DECISIONS/{n}.md").read_text(encoding="utf-8") for n in ("GOVERNANCE_GAP_LOG", "GOVERNANCE_GAP_LOG_ARCHIVE") if (root / f"03_DECISIONS/{n}.md").is_file())  # ledger-read-ok: repo text files
    opened, bad = [], []
    for r in rows:
        left = []
        for h in r.get("home") or []:
            m = re.search(rf"^#+ {h}\b.*?\*\*Status:\*\* *(\w+)", text, re.M | re.S) if h.startswith("GG-") else None
            if h not in subs and not m:
                bad.append(f"review row '{r['area']}' points at {h}, which does not exist")
            elif not (subs.get(h) if h in subs else m.group(1) != "OPEN"):
                left.append(h)
        if not r.get("home"):
            bad.append(f"review row '{r['area']}' has no home: a finding nobody owns is lost")
        if left:
            opened.append((r, left))
    return opened, rows, bad


def draw(d: dict) -> tuple:
    """(ready, waiting): subjects not running and not done, in order. Ready = everything it needs is DONE. waiting = [(subject, [open needs])]."""
    subs = sorted(d.get("subjects", []), key=lambda x: x["order"])
    done = {x["id"] for x in subs if x["status"] == "DONE"}
    ready, waiting = [], []
    for x in subs:
        if x["status"] in ("NOW", "DONE", "PARKED"):
            continue
        miss = [n for n in x["needs"] if n not in done]
        if (d.get("build_freeze") or {}).get("on") and not x.get("joins"):
            miss = ["what we own being joined (Earl 12-25)"] + miss
        if miss:
            waiting.append((x, miss))
        else:
            ready.append(x)
    return ready, waiting


def last_closed_wave(root: pathlib.Path = ROOT):
    """The newest wave the queue calls closed, or None when the queue is not there."""
    p = root / QUEUE
    got = [int(n) for n in re.findall(r"^## ✅ Wave (\d+)", p.read_text(encoding="utf-8"), re.M)] if p.is_file() else []  # ledger-read-ok: a repo text file on a developer machine, never on the server
    return max(got) if got else None


def behind(d: dict, root: pathlib.Path = ROOT) -> list:
    """Why the backlog cannot be trusted to feed the next wave; [] when it can (operator 12-25: "the running backlog so far has been mute")."""
    out = []
    if not d.get("subjects"):
        return out
    q = last_closed_wave(root)
    if q is not None and d.get("closed_wave", 0) < q:
        out.append(f"the queue closed Wave {q}, the backlog stopped at Wave {d.get('closed_wave')}: move its subjects first")
    stale = [x["id"] for x in d["subjects"] if x["status"] == "NOW" and re.match(r"S-(\d+)\.", x["id"]) and q is not None and int(re.match(r"S-(\d+)\.", x["id"]).group(1)) <= q]
    if stale:
        out.append(f"still marked running from a closed wave: {', '.join(stale)}")
    now = {x["id"] for x in d["subjects"] if x["status"] in ("NOW", "DONE")}
    feed = [x for x in d["subjects"] if x["status"] in ("NEXT", "LATER") and all(n in now for n in x["needs"])]
    if len(feed) < MIN_READY:
        out.append(f"only {len(feed)} subjects could start once the running wave lands (at least {MIN_READY} wanted): add whole subjects")
    return out


def validate(d: dict) -> dict:
    """Raise ValueError on any defect; return the parsed data with tickets grouped (file order kept inside a group)."""
    if not isinstance(d, dict):
        raise ValueError("top level is not an object")
    for k in ("as_of", "ranking", "tickets"):
        if k not in d:
            raise ValueError(f"missing {k!r}")
    if not isinstance(d["ranking"], list) or not all(isinstance(x, str) for x in d["ranking"]):
        raise ValueError("ranking must be a list of strings")
    if not isinstance(d["tickets"], list) or not d["tickets"]:
        raise ValueError("tickets must be a non-empty list")
    seen_id, seen_order = set(), set()
    for i, t in enumerate(d["tickets"]):
        if not isinstance(t, dict):
            raise ValueError(f"ticket #{i + 1} is not an object")
        for k in ("id", "order", "status", "title"):
            if k not in t:
                raise ValueError(f"ticket #{i + 1} ({t.get('id', '?')}) missing {k!r}")
        if t["status"] not in GROUPS:
            raise ValueError(f"{t['id']}: status {t['status']!r} is not one of {'/'.join(GROUPS)}")
        if not isinstance(t["order"], int) or isinstance(t["order"], bool):
            raise ValueError(f"{t['id']}: order must be an integer")
        if t["id"] in seen_id:
            raise ValueError(f"duplicate id {t['id']}")
        if t["order"] in seen_order:
            raise ValueError(f"duplicate order {t['order']} ({t['id']})")
        seen_id.add(t["id"])
        seen_order.add(t["order"])
    validate_subjects(d.get("subjects", []))
    return d


def load(root: pathlib.Path = ROOT) -> dict:
    """{'ok': True, ...the file..., 'groups': [[status, [tickets]], ...]} or {'ok': False, 'error': str}. Never raises."""
    try:
        d = validate(json.loads((root / SRC).read_text(encoding="utf-8")))
        d["groups"] = [[g, [t for t in d["tickets"] if t["status"] == g]] for g in GROUPS]
        d["ok"] = True
        return d
    except Exception as e:  # missing file, bad JSON, bad shape: say so, never a blank page
        return {"ok": False, "error": f"{e.__class__.__name__}: {e}"}


def render_md(d: dict) -> str:
    lines = [
        "# Rolling backlog",
        "",
        "> GENERATED from `04_EXECUTION/ROLLING_BACKLOG.json` by `scripts/rolling_backlog.py`. Do not edit this file; the strategic window "
        "edits the JSON. Shown on the Visual Dashboard at `/visual`.",
        "",
        f"**As of:** {d['as_of']}",
        "",
        "**Ranking (highest first):** " + " > ".join(d["ranking"]),
        "",
    ]
    if d.get("about"):
        lines += [d["about"], ""]
    subs = sorted(d.get("subjects", []), key=lambda x: x["order"])
    if subs:
        lines += ["## Subjects: what the next waves are drawn from", ""]
        if (d.get("build_freeze") or {}).get("on"):
            lines += [f"**Building is frozen from Wave {d['build_freeze']['from_wave']}.** {d['build_freeze']['rule']}. {d['build_freeze']['by']}", ""]
        lines += ([f"{x}" for x in d.get("how_a_wave_is_drawn", [])] + [""])
        rv = d.get("review")
        if rv:
            opened, rows, _ = review_state(d)
            left = {r["area"]: h for r, h in opened}
            lines += [f"## The whole-project review ({rv['date']}): {len(rows) - len(opened)} of {len(rows)} rows closed", "",
                      f"{rv['asked']}. Full text: `{rv['full']}`. Rule: {rv['rule']}.", "", "| Area | Verdict | What was found | Still open at |", "|---|---|---|---|"]
            lines += [f"| {r['area']} | {r['verdict']} | {r['found']} | {', '.join(left.get(r['area'], [])) or 'closed'} |" for r in rows] + [""]
        for g in GROUPS:
            rows = [x for x in subs if x["status"] == g]
            if not rows:
                continue
            lines += [f"### {g}", "", "| Id | Subject | Sport | Pillar | Today | Done when | Needs first | Then | Earl's list |", "|---|---|---|---|---|---|---|---|---|"]
            for x in rows:
                lines.append(f"| {x['id']} | **{x['subject']}** | {x['area']} | {x['pillar']} | {x['today']} | {x.get('result') or x['exit']} | "
                             f"{', '.join(x['needs']) or 'nothing'} | {x['then']} | {x.get('el', '')} |")
            lines.append("")
        lines += ["# Tickets: small items that ride along inside a subject", ""]
    for status, tickets in d["groups"]:
        if not tickets:
            continue
        meaning = (d.get("statuses") or {}).get(status, "")
        lines += [f"## {status}" + (f" — {meaning}" if meaning else ""), ""]
        for t in tickets:
            done = status == "DONE"
            title = f"~~{t['title']}~~" if done else t["title"]
            lines.append(f"### {t['id']} · {title}")
            lines.append("")
            meta = [f"order {t['order']}"] + [f"{k}: {t[k]}" for k in ("lane", "rank", "wave") if t.get(k)]
            lines.append("- " + " · ".join(meta))
            for k in ("measure", "why", "source"):
                if t.get(k):
                    lines.append(f"- **{k}:** {t[k]}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list) -> int:
    d = load()
    if not d["ok"]:
        print(f"ROLLING_BACKLOG.json invalid: {d['error']}", file=sys.stderr)
        return 1
    if "--draw" in argv:
        i = argv.index("--draw")
        n = int(argv[i + 1]) if len(argv) > i + 1 else MIN_READY
        ready, waiting = draw(d)
        for w in behind(d):
            print(f"BEHIND: {w}")
        print(f"READY NOW ({len(ready)}):")
        for x in ready[:n]:
            print(f"  {x['id']:8} {x['area']:7} {x['pillar']:9} {x['subject']}\n           today: {x['today'][:150]}")
        print(f"WAITING ({len(waiting)}):")
        for x, miss in waiting:
            print(f"  {x['id']:8} {x['area']:7} {x['subject'][:62]}  <- {', '.join(miss)}")
        return 0
    text = render_md(d)
    out = ROOT / OUT
    if "--check" in argv and not_moved(d):
        print("ROLLING_BACKLOG.json: " + "; ".join(not_moved(d)), file=sys.stderr)
        return 1
    if "--check" in argv and behind(d):
        print("ROLLING_BACKLOG.json is behind: " + "; ".join(behind(d)), file=sys.stderr)
        return 1
    if "--check" in argv:
        if not out.exists() or out.read_text(encoding="utf-8") != text:
            print(f"{OUT} is stale: run python3 scripts/rolling_backlog.py", file=sys.stderr)
            return 1
        print(f"{OUT} matches the JSON ({len(d['tickets'])} tickets)")
        return 0
    out.write_text(text, encoding="utf-8")
    print(f"wrote {OUT} ({len(d['tickets'])} tickets, as of {d['as_of']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
