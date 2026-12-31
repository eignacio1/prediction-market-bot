#!/usr/bin/env python3
"""Mechanical wave pre-flight (W104 / W105, operator 12-09 14:04 PT): every concrete reference in the queue's NOW section must exist.

It does not judge strategy or state; it removes the class of error where a block names a file, script, switch, test or gap that does not
exist, or names a hypothesis / experiment id the repo has never heard of. Run it before any audit and before sending a wave:

    python3 scripts/wave_preflight_check.py            # checks 04_EXECUTION/ACTIVE_QUEUE.md's NOW section against this checkout
    python3 scripts/wave_preflight_check.py --text F   # checks a draft file instead

Exit 1 when anything is unresolved; every finding names the reference and what was searched.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH_RE = re.compile(r"`([A-Za-z0-9_./-]+\.(?:py|md|toml|json|sh|yml|yaml|env|txt|jsonl))`|(?<![\w/])((?:scripts|src|tests|deploy|02_ARCHITECTURE_DESIGN|03_DECISIONS|04_EXECUTION|05_RESEARCH_EXPERIMENTS|12_EXPLORATORY)/[A-Za-z0-9_./-]+\.(?:py|md|toml|json|sh))")
BARE_PY_RE = re.compile(r"(?<![\w/.])([a-z][a-z0-9_]+\.py)\b")
SWITCH_RE = re.compile(r"\b(PM_[A-Z0-9_]+)\b")
ID_RE = re.compile(r"\b((?:GG|H|EXP|B)-[A-Z0-9][A-Z0-9-]*[0-9A-Z])\b")
TASK_RE = re.compile(r"\b([a-z0-9_]+_(?:read|install|stop|readback))\b")
NEW_HINT = re.compile(r"\bnew\b|DRAFT|draft|_W1\d\d|PREFLIGHT_W|COMMON_RULES_W", re.I)


# Wave structure (rules cleanup 2026-12-21, operator 12-18 22:46 PT: "the more the rules list grows -- the higher likelihood you guys just
# don't apply any of them"). Every rule a script can check lives here, not in prose. Applies only when the text has "### W<n>.<k>" blocks.
BLOCK_RE = re.compile(r"^### W?(\d+)\.(\d+)\b.*$", re.M)
PURPOSE_RE = re.compile(r"^PURPOSE:\s*(.*)$", re.M)
KIND_RE = re.compile(r"(BREADTH|DEPTH|EXECUTION|PROOF|PLUMBING)\b")
NEGATED_RE = re.compile(r"\b(never|not|no|don't|do not|without)\b", re.I)
CI_WAIT_RE = re.compile(r"done when merged|wait (?:for|on) CI|until CI (?:is )?green|gh pr checks --watch|gh run watch", re.I)
TIME_DEP_RE = re.compile(r"\b(?:wait until|paste (?:it |this )?after|(?:do not|don't) start until)\b", re.I)
MODEL_RE = re.compile(r"\b(Opus|Fable)\b")
# W171.1: every block lists what it reads; a pull states its cost (calls and rate, or minutes) before a terminal starts it.
PULL_RE = re.compile(r"\bpull(?:s|ed|ing)?\b(?![ -]requests?\b)", re.I)
NO_PULL_RE = re.compile(r"\b(?:no|not|never|without)\b[^.;:]{0,20}$", re.I)
MINUTES_RE = re.compile(r"\d\s*(?:min|mins|minutes?)\b", re.I)
CALLS_RE = re.compile(r"\d[\d,]*k?\s+(?:\w+\s+)?(?:calls?|requests?)\b", re.I)
RATE_RE = re.compile(r"(?:req|reqs|requests?|calls?)\s*(?:/\s*|per\s+)(?:s|sec|second|min|minute)\b|\d\s*/\s*s\b", re.I)


def input_entries(blk: str) -> list[str] | None:
    """The bullet entries under a block's 'Inputs:' line, wrapped lines joined; None when there is no such line."""
    lines = blk.splitlines()
    i = next((n for n, ln in enumerate(lines) if ln.startswith("Inputs:")), None)
    if i is None:
        return None
    out: list[str] = []
    for ln in lines[i + 1:]:
        if ln.startswith("- "):
            out.append(ln[2:].strip())
        elif out and ln.startswith((" ", "\t")) and ln.strip():
            out[-1] += " " + ln.strip()
        else:
            break
    return out


def unpriced_pull(entry: str) -> bool:
    if not any(not NO_PULL_RE.search(entry[: m.start()]) for m in PULL_RE.finditer(entry)):
        return False
    return not (MINUTES_RE.search(entry) or (CALLS_RE.search(entry) and RATE_RE.search(entry)))


# W129 (operator 12-22 18:42 PT: "that needs to be wired shut prior to me sending any blocks to the terms"): Wave 172 sent four blocks to a fee
# table whose own note said it was wrong. An input that warns about itself, or that an OPEN gap names, must be answered in the block.
WARN_RE = re.compile(r"known gap|undated|\bunderstates?\b|\boverstates?\b|out of date|\bINFERRED\b|not verified|\bunverified\b|do not use|deprecated", re.I)
FILE_RE = re.compile(r"`([A-Za-z0-9_./-]+\.(?:py|json|toml))`")
GAP_LOG = "03_DECISIONS/GOVERNANCE_GAP_LOG.md"


def open_gaps(text: str) -> dict[str, str]:
    """{gap id: its full entry} for entries whose own status line is OPEN."""
    out = {}
    for b in re.split(r"(?m)^(?=### GG-\d)", text)[1:]:
        if re.search(r"^\*\*Status:\*\* OPEN\b", b, re.M):
            out[re.match(r"### (GG-\d+)", b).group(1)] = b
    return out


def input_warnings(blk: str, files: list[str], gaps: dict[str, str], root: Path) -> list[str]:
    """Self-declared warnings and OPEN gaps on the code and data files under Inputs (and the data files beside a module that it names).
    Answered by the gap id, or by the file's name inside a 'Known limits:' paragraph of the block."""
    m = re.search(r"^Known limits:.*?(?=\n\s*\n|\Z)", blk, re.M | re.S)
    limits = m.group(0) if m else ""
    todo: list[str] = []
    for e in input_entries(blk) or []:
        for tok in FILE_RE.findall(e):
            hit = [f for f in files if f == tok] or ([f for f in files if Path(f).name == tok] if "/" not in tok else [])
            todo += hit[:1]
    out, seen = [], set()
    while todo:
        f = todo.pop(0)
        path = root / f
        if f in seen or not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        seen.add(f)
        text, name = path.read_text(errors="replace"), Path(f).name  # ledger-read-ok: source and small data files, capped at 2 MB
        if f.endswith(".py"):
            todo += [g for g in files if str(Path(g).parent) == str(Path(f).parent) and g.endswith((".json", ".toml")) and Path(g).name in text]
        w = WARN_RE.search(text)
        if w and name not in limits:
            out.append(f"INPUT warns about itself: {f}: ...{' '.join(text[max(0, w.start() - 60): w.end() + 160].split())}...")
        for gid, body in gaps.items():
            if re.search(r"(?<![\w/])(?:[\w./-]*/)?" + re.escape(name) + r"\b", body) and gid not in blk:
                out.append(f"INPUT has an OPEN gap the block does not name: {f}: {gid} {body.splitlines()[0][:110]}")
    return out


POWER_RE = re.compile(r"^Power:.*?detects\s*\+?([\d.]+)(?:c\b| squared points| points| goals).*?expected\s*\+?([\d.]+)(?:c\b| squared points| points| goals)", re.M | re.I)   # a price race is sized in points, not cents (W188.1)


def power_finding(blk: str) -> str | None:
    """W133: a PROOF block says what its sample can detect and what it expects to find, and the first is not the larger."""
    m = POWER_RE.search(blk)
    if not m:
        return "is PROOF with no 'Power: ... detects Xc ... expected Yc' line"
    detects, expected = float(m.group(1)), float(m.group(2))
    if detects > expected and "UNDERPOWERED ON PURPOSE:" not in blk:
        return f"can only detect {detects:g}c and expects {expected:g}c: add games, or say 'UNDERPOWERED ON PURPOSE:' and why"
    return None


def library_finding(body: str, library: str) -> str | None:
    """W134: the wave before this one has been read back into METHODS_LIBRARY.md."""
    wave = re.search(r"^###\s+W(\d+)\.\d+", body, re.M)
    done = re.search(r"Lessons harvested through: Wave (\d+)", library)
    if wave and (not done or int(done.group(1)) < int(wave.group(1)) - 1):
        return (f"METHODS_LIBRARY has lessons through Wave {done.group(1) if done else 'none'}; add Wave {int(wave.group(1)) - 1}'s "
                f"LIBRARY lines before sending Wave {wave.group(1)} (W134)")
    return None


EARLS_LIST = Path(__file__).resolve().parents[1] / "04_EXECUTION" / "EARLS_LIST.md"


def earls_list_status(text: str) -> dict[str, str]:
    """{'EL-01': 'SHRUNK', ...} from the table in EARLS_LIST.md (last cell of each row)."""
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^\| (EL-\d+) \|.*\| ([^|]+) \|\s*$", text, re.M)}


def earls_list_finding(body: str, text: str | None = None) -> str | None:
    """A wave names the rows of his list it moves, at least one not already finished (operator 12-23 14:27 PT)."""
    m = re.search(r"^\*\*Earl's list:\*\*(.*)$", body, re.M)
    if not m:
        return "WAVE has no '**Earl's list:**' line: which rows of 04_EXECUTION/EARLS_LIST.md it moves (operator 12-23 14:27 PT)"
    st = earls_list_status(EARLS_LIST.read_text() if text is None else text)  # ledger-read-ok: one short markdown table
    ids = re.findall(r"EL-\d+", m.group(1))
    bad = [i for i in ids if i not in st]
    if bad:
        return f"WAVE's Earl's list line names rows that do not exist: {', '.join(bad)}"
    if not any(st[i].startswith(("UNTOUCHED", "SHRUNK", "MOVING")) for i in ids):
        return "WAVE's Earl's list line moves no row that is UNTOUCHED, SHRUNK or MOVING"
    return None


SUBJECT_RE = re.compile(r"^SUBJECT:\s*(\S.*)$", re.M)
BETTEST_RE = re.compile(r"^BET TEST:\s*(\S.*)$", re.M)
BETGAP_RE = re.compile(r"ours\s+([\d.]+).*?kalshi\s+([\d.]+).*?`[^`]+`", re.I)


def _backlog_ids() -> set:
    try:
        return {x["id"] for x in json.loads((ROOT / "04_EXECUTION/ROLLING_BACKLOG.json").read_text(encoding="utf-8")).get("subjects", [])}  # ledger-read-ok: a repo text file on a developer machine
    except (OSError, ValueError):
        return set()


def _frozen_out(sid: str) -> bool:
    """Operator 12-25 17:49 PT: nothing new until what we own is joined. True when the subject does not join anything while the freeze is on."""
    d = json.loads((ROOT / "04_EXECUTION/ROLLING_BACKLOG.json").read_text(encoding="utf-8"))  # ledger-read-ok: a repo text file on a developer machine
    return bool((d.get("build_freeze") or {}).get("on")) and not any(x["id"] == sid and x.get("joins") for x in d.get("subjects", []))


def _board_ids() -> set:
    return set(re.findall(r"^\[\[built\]\]\nid = \"(\w+)\"", (ROOT / "02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml").read_text(encoding="utf-8"), re.M))  # ledger-read-ok: a repo text file


MAP_FILE = Path(__file__).resolve().parents[1] / "02_ARCHITECTURE_DESIGN" / "CONNECTION_MAP.json"


def wiring_findings(name: str, blk: str) -> list[str]:
    """From Wave 189 (W204, W205): a block says which connection number it moves, from the map's own reading today, and which earlier results it read."""
    out = []
    now = json.loads(MAP_FILE.read_text(encoding="utf-8"))["numbers"]  # ledger-read-ok: one small generated map
    m = re.search(r"^MAP:\s*(\w+)\s+(\d+)\s*(?:of \d+\s*)?(?:->|to)\s*(\d+)", blk, re.M)
    if not m and not re.search(r"^MAP:\s*(holes|aux|push)\b.{20,}", blk, re.M):
        out.append(f"BLOCK {name} has no 'MAP: <{'|'.join(now)}> <today> to <after>' line (or 'MAP: holes|aux|push <what is joined>'): it moves no connection (W205)")
    elif m and m.group(1) not in now:
        out.append(f"BLOCK {name} MAP names '{m.group(1)}', which the connection map does not measure: {sorted(now)}")
    elif m and int(m.group(2)) != now[m.group(1)][0]:
        out.append(f"BLOCK {name} MAP says {m.group(1)} is {m.group(2)} today; the map says {now[m.group(1)][0]}")
    elif m and int(m.group(3)) <= int(m.group(2)):
        out.append(f"BLOCK {name} MAP does not raise {m.group(1)}")
    pr = re.search(r"^PRIOR:\s*(.+)$", blk, re.M)
    files = re.findall(r"`([^`]+\.(?:md|py))`", pr.group(1)) if pr else []
    if not pr or not (files or re.match(r"none\b.{20,}", pr.group(1))):
        out.append(f"BLOCK {name} has no 'PRIOR: `result or code file` <what it already answered>' line (or 'PRIOR: none - <what was searched>'): seven drafts repeated something we had (W204)")
    out += [f"BLOCK {name} PRIOR names a file that does not exist: {f}" for f in files if not (MAP_FILE.parents[1] / f).exists()]
    return out


def shape_findings(body: str) -> list[str]:
    """Is the wave cut and ordered right? (W162, from Wave 180; operator 12-24: "segmented for different terminals unnecessarily".)

    One subject, one terminal; and a FADE bet that rests on our price alone is not tested before that price misses results by no more than Kalshi's.
    Routing, the other arms and breadth never wait for the price (ADR-0077, DOCTRINE 7; W164): they write 'routing - why'.
    """
    heads = [h for h in BLOCK_RE.finditer(body)]
    out: list[str] = []
    seen: dict[str, str] = {}
    for i, h in enumerate(heads):
        if int(h.group(1)) < 180:
            continue
        blk = body[h.start(): heads[i + 1].start() if i + 1 < len(heads) else len(body)]
        name = f"W{h.group(1)}.{h.group(2)}"
        if int(h.group(1)) >= 182:                 # from Wave 182 a block is drawn from the backlog, never invented in the wave text (operator 12-25 11:45 PT)
            bl = re.search(r"^BACKLOG:\s*(S-[\w.]+)", blk, re.M)
            if not bl:
                out.append(f"BLOCK {name} has no 'BACKLOG: S-..' line: the subject it was drawn from (scripts/rolling_backlog.py --draw 6)")
            elif bl.group(1) not in _backlog_ids():
                out.append(f"BLOCK {name} names {bl.group(1)}, which is not a subject in ROLLING_BACKLOG.json")
            elif int(h.group(1)) >= 183 and _frozen_out(bl.group(1)):
                out.append(f"BLOCK {name} builds something new ({bl.group(1)}): building is frozen until what we own is joined (operator 12-25 17:49 PT); only he lifts it")
        if int(h.group(1)) >= 183:                 # W175: 181.2 was "re-run, exact" on a list that named the wrong starter in 51 graded team-games
            chg = re.search(r"^DECIDES DIFFERENTLY:\s*(\S.{30,})$", blk, re.M)
            if not chg or re.match(r"(none|nothing|n/a)\b", chg.group(1), re.I):
                out.append(f"BLOCK {name} has no 'DECIDES DIFFERENTLY: <which cells or structures, and the game that will show it>' line: passed and off is not finished (operator 12-25)")
            trv = re.search(r"^TRAVELS:\s*(.+)$", blk, re.M)     # operator 12-25 23:20 PT: 90+ cells, one machine; a gain that stops at one cell does not compound
            if not trv or not all(re.search(rf"\b{w}\b", trv.group(1), re.I) for w in ("down", "across", "back up")):
                out.append(f"BLOCK {name} has no 'TRAVELS: down <cells, trees, structures> · across <other cells and sports, or why not> · back up <what its results correct>' line (DOCTRINE 1c)")
            asm = re.search(r"^ASSETS:\s*(.+)$", blk, re.M)      # operator 12-25 16:35 PT: a built asset nobody uses is the miss
            named = set(re.findall(r"\b[a-z]+(?:_[a-z]+)+\b", asm.group(1))) if asm else set()
            if not asm or not (re.match(r"none\b", asm.group(1)) or named & _board_ids()):
                out.append(f"BLOCK {name} has no 'ASSETS: <ids from ASSET_BOARD.md it uses>' line (or 'ASSETS: none - why')")
            elif named - _board_ids():
                out.append(f"BLOCK {name} names assets that are not on the board: {sorted(named - _board_ids())}")
            if re.search(r"^PURPOSE:\s*DEPTH", blk, re.M):         # W176 (182.2): a correction bolted onto old errors, sent as an expert's model
                pil = re.search(r"^PILOT:\s*(.+)$", blk, re.M)
                if not pil or not re.search(r"[\d.]+\D* against [\d.]+.*`[^`]+`", pil.group(1)):
                    out.append(f"BLOCK {name} has no 'PILOT: <method> <number> against <today's number> `file`' line: the window builds the plainest version"
                               " of the expert's method first and sends the block only if it moves the number (W176)")
                ch = re.search(r"^CHAIN:\s*(.+)$", blk, re.M)
                if not ch or [w.split()[0] for w in ch.group(1).split(">") if w.split()] != ["load", "diagnose", "build", "calibrate", "judge"] or len(re.findall(r"\bM\d+\b", ch.group(1))) < 5:
                    out.append(f"BLOCK {name} needs 'CHAIN: load Mn > diagnose Mn > build Mn > calibrate Mn > judge Mn': a library section for every step (W176)")
            tr = re.search(r"^TRUTH:\s*(.+)$", blk, re.M)
            if not tr or not (re.match(r"none\b", tr.group(1)) or re.search(r"checked against .+?\d+ (of|differ|wrong)", tr.group(1))):
                out.append(f"BLOCK {name} has no 'TRUTH: <what it is graded on> checked against <a second source>: N of M differ' line (or 'TRUTH: none - why'):"
                           " the window checks the answer key before the wave is sent (W175)")
        if int(h.group(1)) >= 189:
            out += wiring_findings(name, blk)
        sm = SUBJECT_RE.search(blk)
        if not sm:
            out.append(f"BLOCK {name} has no 'SUBJECT:' line: the one model or number it owns, e.g. 'NBA game price' (W162)")
        else:
            key = re.sub(r"[^a-z0-9]+", " ", sm.group(1).lower()).strip()
            if key in seen:
                out.append(f"BLOCK {name} has the same SUBJECT as {seen[key]}: one subject, one terminal; merge them (W162)")
            seen.setdefault(key, name)
        bm = BETTEST_RE.search(blk)
        if not bm:
            out.append(f"BLOCK {name} has no 'BET TEST:' line: 'none', 'routing - why', 'without our price - why', or 'ours <miss> kalshi <miss> `file`' (W162)")
        elif not re.match(r"(none|routing|without our price)\b", bm.group(1), re.I):
            gm = BETGAP_RE.search(bm.group(1))
            if not gm:
                out.append(f"BLOCK {name} tests a bet on our price without showing both misses and the file they come from (W162)")
            elif float(gm.group(1)) > float(gm.group(2)):
                out.append(f"BLOCK {name} tests a bet on a price that misses by {gm.group(1)} against Kalshi's {gm.group(2)}: fix the model first (W162)")
    return out


def structure_findings(body: str) -> list[str]:
    """WINDOW_RULES 3 / 5 / 6, Hard Rules 12 and 17, D-34. Empty list when the text has no blocks."""
    heads = list(BLOCK_RE.finditer(body))
    if not heads:
        return []
    out: list[str] = []
    header = body[: heads[0].start()]
    if not re.search(r"^\W*Dependencies:", header, re.M | re.I):
        out.append("WAVE has no Dependencies line in its header (WINDOW_RULES 5)")
    if not re.search(r"^\*\*Already ours:\*\*.*?used.*?not used", body, re.M | re.I | re.S):
        out.append("WAVE header has no '**Already ours:**' line: what we own that this wave uses, and what it does not use and why (W136)")
    if not re.search(r"^\*\*Audit:\*\*\s*\S.{20,}", body, re.M):
        out.append("WAVE has no '**Audit:**' line: what the audit agent found and what changed (operator 12-23 09:41 PT; AUDITOR_BRIEF.md)")
    for label, why in (("Pushback", "why these blocks, what is left out and why (retired in error 12-21)"),
                       ("Connector", "the block that wires something we own into a tree, or the reason there is none (operator 10-09, 11-10, 11-30)"),
                       ("Directives", "the OPERATOR_DIRECTIVES.md ids this wave was checked against")):
        if not re.search(r"^\*\*%s:\*\*\s*\S.{15,}" % label, body, re.M):
            out.append(f"WAVE has no '**{label}:**' line: {why} (W142)")
    con = re.search(r"^\*\*Connector:\*\*\s*(.+)$", body, re.M)
    if int(heads[0].group(1)) >= 183 and con and re.match(r"(none|no block|nothing)\b", con.group(1), re.I):
        out.append("WAVE says it connects nothing: that is no longer accepted (WINDOW_RULES 25 of 11-30 was cut to this line on 12-21; operator 12-25 17:46 PT)")
    lf = earls_list_finding(body)
    if lf:
        out.append(lf)
    if "Hard Rule 17" not in header and "COMMON_RULES.md" not in header:
        out.append("WAVE header cites neither Hard Rule 17 nor COMMON_RULES.md for delivery (WINDOW_RULES 6)")
    m = MODEL_RE.search(header)
    if m and not NEGATED_RE.search(header[max(0, m.start() - 40): m.end() + 10]):
        out.append(f"WAVE names {m.group(1)} for terminals; Sonnet is the ceiling unless the operator says otherwise (D-34)")
    fix_blocks = []
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        blk = body[h.start(): end]
        name = f"W{h.group(1)}.{h.group(2)}"
        pm = PURPOSE_RE.search(blk)
        if not pm:
            out.append(f"BLOCK {name} has no 'PURPOSE:' line (Hard Rule 12)")
        else:
            km = KIND_RE.match(pm.group(1).strip())
            if not km:
                out.append(f"BLOCK {name} PURPOSE does not open with its kind: BREADTH / DEPTH / EXECUTION / PROOF / PLUMBING (WINDOW_RULES 3)")
            elif km.group(1) == "PLUMBING" and "OPERATOR-REQUESTED" not in pm.group(1):
                fix_blocks.append(name)   # a block the operator asked for by name is his call, not window padding
        if pm and pm.group(1).strip().startswith("PROOF"):
            pf = power_finding(blk)
            if pf:
                out.append(f"BLOCK {name} {pf} (W133)")
        if not re.search(r"^EXPERT:.{20,}\breject", blk, re.M | re.I):
            out.append(f"BLOCK {name} has no 'EXPERT:' line naming the specialist and what they would reject (operator 12-22 22:04 PT)")
        if pm and not pm.group(1).strip().startswith("PLUMBING") and not re.search(r"^IF IT WORKS:\s*\S.{15,}", blk, re.M):
            out.append(f"BLOCK {name} has no 'IF IT WORKS:' line: what the bot does differently if it works, and if it fails (DOCTRINE 7)")
        if not re.search(r"^METHODS:.*\bM\d{1,2}\b", blk, re.M):
            out.append(f"BLOCK {name} has no 'METHODS:' line naming a METHODS_LIBRARY section (M1-M14; operator 12-21 21:50 PT)")
        entries = input_entries(blk)
        if not entries:
            out.append(f"BLOCK {name} has no 'Inputs:' line followed by at least one '- ' entry (W171.1)")
        for e in entries or []:
            if unpriced_pull(e):
                out.append(f"BLOCK {name} Inputs entry mentions a pull without calls and rate, or minutes: {e[:120]}")
        if "END OF BLOCK" not in blk:
            out.append(f"BLOCK {name} has no 'END OF BLOCK' line")
    out += shape_findings(body)
    if len(fix_blocks) > 1:
        out.append(f"WAVE has {len(fix_blocks)} PLUMBING blocks (fixes, landings, infrastructure) ({', '.join(fix_blocks)}); at most one (WINDOW_RULES 3, W114)")
    for ln in body.splitlines():
        for rx, label in ((CI_WAIT_RE, "waits on CI (Hard Rule 17)"), (TIME_DEP_RE, "waits on future time (WINDOW_RULES 5)")):
            if rx.search(ln) and not NEGATED_RE.search(ln):
                out.append(f"LINE {label}: {ln.strip()[:140]}")
    return out


def now_section(text: str) -> str:
    i = text.find("## ▶ NOW")
    j = text.find("## Needs your decision", i)
    return text[i:j] if i >= 0 else text


def git_files() -> list[str]:
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True).stdout
    return out.splitlines()


def grep_repo(token: str, paths: list[str]) -> bool:
    r = subprocess.run(["git", "-C", str(ROOT), "grep", "-q", "-F", token, "--", *paths], capture_output=True)
    return r.returncode == 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", help="draft file to check instead of the queue's NOW section")
    a = ap.parse_args(argv)
    src = Path(a.text) if a.text else ROOT / "04_EXECUTION" / "ACTIVE_QUEUE.md"
    body = now_section(src.read_text())  # ledger-read-ok: the queue or a wave draft, a small markdown file
    files = git_files()
    basenames = {Path(f).name for f in files}
    findings: list[str] = []
    lines = body.splitlines()

    def line_of(tok: str) -> str:
        for ln in lines:
            if tok in ln:
                return ln.strip()[:140]
        return ""

    seen = set()
    for m in PATH_RE.finditer(body):
        p = m.group(1) or m.group(2)
        if p in seen:
            continue
        seen.add(p)
        ctx = line_of(p)
        if "/" in p:
            ok = p in files or any(f.startswith(p.rstrip("/")) for f in files)
        else:
            ok = Path(p).name in basenames
        if not ok and not NEW_HINT.search(ctx):
            findings.append(f"PATH not on this checkout: {p}  | {ctx}")
    for m in BARE_PY_RE.finditer(body):
        p = m.group(1)
        if p in seen:
            continue
        seen.add(p)
        if p not in basenames and not NEW_HINT.search(line_of(p)):
            findings.append(f"SCRIPT not found anywhere: {p}  | {line_of(p)}")
    for sw in sorted(set(SWITCH_RE.findall(body))):
        if not grep_repo(sw, ["src", "scripts", "deploy"]) and not NEW_HINT.search(line_of(sw)):
            findings.append(f"SWITCH not read anywhere in src/ scripts/ deploy/: {sw}  | {line_of(sw)}")
    for tid in sorted(set(ID_RE.findall(body))):
        where = ["03_DECISIONS", "02_ARCHITECTURE_DESIGN", "04_EXECUTION/ROLLING_BACKLOG.json", "05_RESEARCH_EXPERIMENTS", "12_EXPLORATORY"]
        if not grep_repo(tid, where) and not NEW_HINT.search(line_of(tid)):
            findings.append(f"ID unknown to the gap log / doctrine / backlog / experiments: {tid}  | {line_of(tid)}")
    tasks_src = (ROOT / "scripts" / "box_tasks.py").read_text()  # ledger-read-ok: source file, not a ledger
    for t in sorted(set(TASK_RE.findall(body))):
        if f'"{t}"' not in tasks_src and not NEW_HINT.search(line_of(t)):
            findings.append(f"BOX TASK not in the allowlist: {t}  | {line_of(t)}")

    findings.extend(structure_findings(body))
    lib = ROOT / "04_EXECUTION" / "WAVE_BLOCKS" / "METHODS_LIBRARY.md"
    lf = library_finding(body, lib.read_text() if lib.is_file() else "")
    if lf:
        findings.append(lf)
    gap_path = ROOT / GAP_LOG
    gaps = open_gaps(gap_path.read_text()) if gap_path.is_file() else {}  # ledger-read-ok: the gap log, one markdown file
    heads = list(BLOCK_RE.finditer(body))
    for i, h in enumerate(heads):
        blk = body[h.start(): heads[i + 1].start() if i + 1 < len(heads) else len(body)]
        findings.extend(f"W{h.group(1)}.{h.group(2)} {w}" for w in input_warnings(blk, files, gaps, ROOT))

    print(f"wave_preflight_check: {src.name}, {len(seen)} paths, {len(set(SWITCH_RE.findall(body)))} switches, "
          f"{len(set(ID_RE.findall(body)))} ids, {len(set(TASK_RE.findall(body)))} task names checked")
    for f in findings:
        print("  - " + f)
    print("CLEAN" if not findings else f"{len(findings)} unresolved (fix, or mark the line 'new' / 'DRAFT' if it is created by the block)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
