#!/usr/bin/env python3
"""One command to start a session: check the ground, print a one-page brief, claim the work (SW-12, 2026-12-24).

    python3 scripts/session_start.py W178.1            # a terminal with a wave block
    python3 scripts/session_start.py task "<one deliverable, and the measure it moves>"
    python3 scripts/session_start.py window            # the strategic window (no claim)

Replaces reading session_delta.sh's full diff (about 140 KB) and three long files at every start. It prints pointers with line numbers, not
file contents, and it refuses only what would lose work: the shared main checkout, a stale base, a block that is missing or already running.
Stdlib only; read-only except for the claim row, which ``claim_session.sh`` writes. ADR-0041: nothing on disk is shortened; re-read a shared
file fresh before writing to it (Hard Rule 10)."""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_store  # noqa: E402

QUEUE = "04_EXECUTION/ACTIVE_QUEUE.md"
CLAIMS = "04_EXECUTION/SESSION_CLAIMS.md"
GAPS = "03_DECISIONS/GOVERNANCE_GAP_LOG.md"
STALE_COMMITS = 200
NOW = datetime.now(timezone.utc)


def sh(*cmd, cwd=None, timeout=60) -> tuple:
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def block_of(queue: str, task: str) -> dict | None:
    """The block's title, line range, text, purpose, owned cell; plus the wave header's range."""
    lines = queue.splitlines()
    n = task.upper().lstrip("W")
    at = next((i for i, x in enumerate(lines) if re.match(rf"### W{re.escape(n)}\b", x)), None)
    if at is None:
        return None
    end = next((i for i in range(at, len(lines)) if lines[i].strip() == "END OF BLOCK"), len(lines) - 1)
    head = next((i for i in range(at, -1, -1) if lines[i].startswith("## ")), 0)
    first = next((i for i in range(head, len(lines)) if lines[i].startswith("### W")), at)
    text = "\n".join(lines[at:end + 1])
    wave = "\n".join(lines[head:first])
    tbl = wave.find("| Block | Owns |")      # a wave has a subject table too, with the same ids (12-25: every brief printed the subject as the files owned)
    own = re.search(rf"^\| {re.escape(n)} \|(.*)\|\s*$", wave[tbl:] if tbl >= 0 else wave, re.M)
    purpose = re.search(r"^PURPOSE:\s*(.*)$", text, re.M)
    return dict(id="W" + n, title=lines[at].lstrip("# "), text=text, wave=wave, lines=(at + 1, end + 1), wave_lines=(head + 1, first),
                owns=own.group(1).strip() if own else "", purpose=purpose.group(1) if purpose else "")


def open_claims(claims: str, hours: int = 24) -> dict:
    """{task: last row} for tasks whose newest row of the last ``hours`` is a claim, not a close-out."""
    out: dict = {}
    for line in claims.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 3:
            continue
        try:
            t = datetime.fromisoformat(c[0].replace("Z", "+00:00"))
        except ValueError:
            continue
        ids = set(re.findall(r"\bW\d+\.\d+\b", c[1] + " " + c[2][:60]))
        if t.tzinfo is None or NOW - t > timedelta(hours=hours):
            continue
        for k in ids:
            if re.match(r"(CLOSED|MERGED:|HANDED OFF)", c[2]):
                out.pop(k, None)
            else:
                out[k] = f"{c[0]} {c[2][:90]}"
    return out


def finished(claims: str, task: str, hours: int = 72) -> str:
    """The block's close-out row, when its newest row is one: a second run would do the work twice."""
    last = ""
    for line in claims.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 3 and re.search(rf"\b{re.escape(task)}\b", c[1] + " " + c[2][:60]) and c[0][:4].isdigit():
            last = f"{c[0]} {c[2][:120]}" if re.match(r"(CLOSED|MERGED:|HANDED OFF)", c[2]) and c[0][:10] >= (NOW - timedelta(hours=hours)).strftime("%Y-%m-%d") else ""
    return last


def owned_missing(owns: str, root: Path) -> list:
    """Existing files the block owns that are not on this checkout (``new`` ones are expected to be missing)."""
    return [p for new, p in re.findall(r"(new )?`([^`]+)`", owns) if not new and "/" in p and not (root / p).exists()]


def data_places(text: str, root: Path, main: Path) -> list:
    """Git-ignored stores the block or its wave names, and where each is: this copy, the data folder, the main folder, what finished copies
    left, or the private repo. An old copy is the last resort while they still exist: they are going away (scripts/copies.py)."""
    data, seen, out = data_store.data_dir(main), set(), []
    for p in re.findall(r"\b((?:exp_output|data/raw)/[A-Za-z0-9_./-]+)", text):
        p = p.rstrip("./")
        if p in seen or "<" in p:
            continue
        seen.add(p)
        at = data_store.find(p, root, main, data)
        if at is None:
            hit = data_store.on_github(p, data)
            if hit:
                out.append((p, f"in the private data repo ({hit[0][0]}, {len(hit)} files): python3 scripts/data_store.py get {p}"))
                continue
            old = next((x / p for x in sorted((main.parent / "PM-worktrees").glob("*")) if (x / p).exists()), None)
            if old:
                out.append((p, f"{old} (an old copy, going away: python3 scripts/data_store.py adopt \"{old}\" {p})"))
                continue
        out.append((p, str(at) if at else None))
    return out


def gap_lines(log: str, text: str) -> list:
    out = []
    for g in sorted(set(re.findall(r"GG-\d+", text))):
        m = re.search(rf"^### {g} — (.*)\n\*\*Status:\*\* (\S+)", log, re.M)
        out.append(f"{g} {m.group(2) if m else 'archived or not in the live log'}{': ' + m.group(1)[:110] if m else ''}")
    return out


def tools() -> list:
    bad = [m for m in ("pytest", "pandas", "numpy") if importlib.util.find_spec(m) is None]
    out = [] if sys.version_info >= (3, 11) else [f"python {sys.version.split()[0]}: the repo needs 3.11 or later"]
    return out + ([f"missing packages: {', '.join(bad)} (activate the project's environment)"] if bad else [])


def ground(root: Path) -> tuple:
    """(refusals, facts). A refusal loses work if ignored; a fact is worth knowing."""
    code, _ = sh("git", "fetch", "--quiet", "origin", "main", cwd=root)
    refuse, facts = [], [] if code == 0 else ["could not fetch origin: everything below may be old"]
    _, branch = sh("git", "rev-parse", "--abbrev-ref", "HEAD", cwd=root)
    _, gd = sh("git", "rev-parse", "--path-format=absolute", "--git-dir", cwd=root)
    _, gc = sh("git", "rev-parse", "--path-format=absolute", "--git-common-dir", cwd=root)
    main = Path(gc).parent
    if gd == gc:
        refuse.append('this is the shared main folder. Run scripts/new_session_worktree.sh "<slug>", cd into the path it prints, start again')
    _, behind = sh("git", "rev-list", "--count", "HEAD..origin/main", cwd=root)
    if behind.isdigit() and int(behind) > STALE_COMMITS:
        refuse.append(f"this checkout is {behind} commits behind origin/main (GG-2054): make a fresh worktree")
    elif behind.isdigit() and int(behind):
        facts.append(f"{behind} commits behind origin/main: git merge --no-edit origin/main before you read anything")
    _, sha = sh("git", "rev-parse", "--short", "HEAD", cwd=root)
    facts.insert(0, f"branch {branch} at {sha}")
    return refuse, facts, main


def built_assets(root: Path, text: str) -> list:
    """What we already built for the block's sport, on or off (operator 12-25: "put the developed prices on the board so nobody misses it")."""
    out = []
    for sp in [s for s in ("NBA", "NFL", "NHL", "MLB") if re.search(rf"\b{s}\b", text)] or ["ALL"]:
        out += [x for x in sh(sys.executable, "scripts/asset_board.py", "--brief", sp, cwd=root)[1].splitlines() if x not in out]
    out.append("HOW CONNECTED WE ARE (02_ARCHITECTURE_DESIGN/CONNECTION_MAP.md). Work that raises none of these is not finished: say so in the handoff.")
    out += ["  " + x.strip() for x in sh(sys.executable, "scripts/connection_map.py", cwd=root)[1].splitlines() if " of " in x]
    return out


def terminal(root: Path, task: str, again: bool, claim: bool) -> int:
    refuse, facts, main = ground(root)
    queue = (root / QUEUE).read_text(encoding="utf-8")  # ledger-read-ok: a repo text file on a developer machine, never on the server
    b = block_of(queue, task)
    if b is None:
        refuse.append(f"no block '### {task}' in {QUEUE} at this commit: the wave is not on main yet, or this checkout is old")
    else:
        claims = (root / CLAIMS).read_text(encoding="utf-8")  # ledger-read-ok: a repo text file on a developer machine, never on the server
        run, done = open_claims(claims), finished(claims, b["id"])
        if done and not again:
            refuse.append(f"{b['id']} is already finished ({done}). To run it again on purpose: --again")
        if b["id"] in run and not again:
            refuse.append(f"{b['id']} is already claimed ({run[b['id']]}). Another terminal has it. If that one died, start again with --again")
    print("\n".join(["== GROUND"] + ["  " + f for f in facts + tools()]))
    if refuse:
        print("\n".join(["== STOP"] + ["  " + r for r in refuse]))
        return 1
    print(f"== {b['title']}\n  block: {QUEUE} lines {b['lines'][0]}-{b['lines'][1]} · wave header (pass rule, Seals, Dependencies, ownership): lines "
          f"{b['wave_lines'][0]}-{b['wave_lines'][1]}\n  purpose: {b['purpose'][:260]}\n  you own: {b['owns'] or 'NOT LISTED: ask the window before editing a shared file'}")
    for p in owned_missing(b["owns"], root):
        print(f"  MISSING on this commit: {p}")
    others = {k: v for k, v in run.items() if k != b["id"]}
    print("== ALSO RUNNING NOW\n" + ("\n".join(f"  {k}: {v[21:]}" for k, v in sorted(others.items())) or "  nobody"))
    data = data_places(b["text"] + "\n" + b["wave"], root, main)
    if data:
        print("== DATA NOT IN GIT (use the copy. What you download goes in the data folder's store/, at the same path, so it outlives your copy: python3 scripts/data_store.py path <rel>; write nowhere else outside your own tree)")
        for p, at in data:
            print(f"  {p}: {at or 'not on this machine, build or fetch it'}")
    subj = re.search(r"^SUBJECT:.*$", b["text"], re.M)
    print("== ALREADY BUILT: use these, do not rebuild them (02_ARCHITECTURE_DESIGN/ASSET_BOARD.md)\n"
          + "\n".join("  " + x for x in built_assets(root, b["title"] + " " + (subj.group(0) if subj else ""))))
    gaps = gap_lines((root / GAPS).read_text(encoding="utf-8"), b["text"])  # ledger-read-ok: a repo text file on a developer machine, never on the server
    if gaps:
        print("== GAPS YOUR BLOCK NAMES\n" + "\n".join("  " + g for g in gaps))
    heavy = "closed until 04Z" if NOW.hour >= 16 or NOW.hour < 4 else "open until 16Z"
    print(f"== RULES\n  read 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md (one page) and your METHODS sections; heavy server reads are {heavy}\n"
          "  next: commit your Expert sheet before any code; close with /session-end at the end or at 60% context")
    if claim:
        kind = re.search(r"\b(D\d|B\d|E\d|P\d|R\d|PLUMBING)\b", b["purpose"])
        code, out = sh("bash", "scripts/claim_session.sh", f"{b['title'][:80]}. FOR {kind.group(1) if kind else 'see PURPOSE'}", b["id"], cwd=root, timeout=180)
        print("== CLAIM\n  " + (out.splitlines()[-1] if out else "no output"))
        return code
    return 0


def loose(root: Path, what: str, claim: bool) -> int:
    refuse, facts, _ = ground(root)
    if not re.search(r"\b(D\d|B\d|E\d|P\d|R\d|PLUMBING)\b", what):
        refuse.append("name the measure this moves (B, D, E, P or R number, CLAUDE.md 'What winning looks like') or PLUMBING (Hard Rule 12)")
    print("\n".join(["== GROUND"] + ["  " + f for f in facts + tools()]))
    if refuse:
        print("\n".join(["== STOP"] + ["  " + r for r in refuse]))
        return 1
    if claim:
        code, out = sh("bash", "scripts/claim_session.sh", what, "TBD", cwd=root, timeout=180)
        print("== CLAIM\n  " + (out.splitlines()[-1] if out else "no output"))
        return code
    return 0


def review_lines(root: Path) -> list:
    sys.path.insert(0, str(root / "scripts"))
    import rolling_backlog as rb
    d = rb.load(root)
    if not d.get("ok") or not d.get("review"):
        return ["the review is missing from ROLLING_BACKLOG.json: restore it before anything else"]
    opened, rows, bad = rb.review_state(d, root)
    return [f"{len(rows) - len(opened)} of {len(rows)} areas closed. Full text: {d['review']['full']}"] + bad + [f"{r['area']}: {r['found']} -> {', '.join(h)}" for r, h in opened]


def left_for_window(root: Path) -> list:
    """Every line a terminal wrote under OPEN FOR THE WINDOW since the last closed wave. December's 230 had no reader."""
    sys.path.insert(0, str(root / "scripts"))
    import rolling_backlog as rb
    last, out = rb.last_closed_wave(root) or 0, []
    for f in sorted((root / "11_MEMORY_HANDOFF").glob("SESSION_HANDOFF_*_W*.md")):
        w = re.search(r"_W(\d+)_(\w+)\.md$", f.name)
        if not w or int(w.group(1)) < last:
            continue
        m = re.search(r"(?im)^\W*OPEN FOR THE WINDOW(.*)$", t := f.read_text(encoding="utf-8", errors="replace"))  # ledger-read-ok: a repo text file on a developer machine
        if m:
            body = re.split(r"\n#+ |\n---", t[m.end():])[0]
            out += [f"W{w.group(1)}.{w.group(2)}: " + re.sub(r"\s+", " ", x).strip(" -*")[:200] for x in re.split(r"\n(?=[-*\d])", m.group(1) + "\n" + body) if len(x.strip()) > 15]
    return out or ["none"]


def window(root: Path) -> int:
    _, facts, _ = ground(root)
    print("\n".join(["== GROUND"] + ["  " + f for f in facts]))
    cp = root / "04_EXECUTION/.last_session_checkpoint"
    base = cp.read_text().strip().splitlines()[-1].split("\t") if cp.exists() and cp.read_text().strip() else None  # ledger-read-ok: a repo text file on a developer machine, never on the server
    if base and sh("git", "cat-file", "-e", base[0], cwd=root)[0] == 0:
        _, log = sh("git", "log", "--first-parent", "--format=%h %s", f"{base[0]}..origin/main", cwd=root)
        rows = [x for x in log.splitlines() if not re.search(r"^\w+ (box |Session (claim|close)|chore|Box)", x)]
        print(f"== SINCE THE LAST LANDING ({base[1]}, {base[2]}): {len(log.splitlines())} commits, {len(rows)} that are not claims or server results")
        print("\n".join("  " + x[:130] for x in rows[:12]))
        _, d = sh("git", "diff", f"{base[0]}..origin/main", "--", "03_DECISIONS/DECISION_LOG/DECISION_LOG.md", cwd=root)
        print("== DECISIONS SINCE\n" + ("\n".join("  " + x[1:240] for x in d.splitlines() if x.startswith("+|"))[:3000] or "  none"))
    run = open_claims((root / CLAIMS).read_text(encoding="utf-8"), 48)  # ledger-read-ok: a repo text file on a developer machine, never on the server
    print("== TERMINALS RUNNING\n" + ("\n".join(f"  {k}: {v}" for k, v in sorted(run.items())) or "  none"))
    code, prs = sh("gh", "api", "repos/eignacio1/prediction-market-bot/pulls?state=open&per_page=50", cwd=root)
    try:
        print("== OPEN PRS\n" + ("\n".join(f"  #{p['number']} {p['title'][:100]}" for p in json.loads(prs)) or "  none") if code == 0 else "== OPEN PRS\n  could not read GitHub")
    except ValueError:
        print("== OPEN PRS\n  could not read GitHub")
    err = (root / "04_EXECUTION/WINDOW_ERROR_LOG.md").read_text(encoding="utf-8")  # ledger-read-ok: a repo text file on a developer machine, never on the server
    print("== THE WINDOW'S LAST MISTAKES\n" + "\n".join("  " + x[3:170] for x in re.findall(r"^## W\d+ .*$", err, re.M)[-4:]))
    print("== THE BOARD: EVERYTHING BUILT, ON OR OFF\n" + "\n".join("  " + x[:200] for x in built_assets(root, "")))
    _, bl = sh(sys.executable, "scripts/rolling_backlog.py", "--draw", "6", cwd=root)
    print("== BACKLOG: WHAT THE NEXT WAVE IS DRAWN FROM\n" + "\n".join("  " + x[:170] for x in bl.splitlines()))
    print("\n".join(["== THE WHOLE-PROJECT REVIEW: WHAT IS STILL NOT JOINED (DOCTRINE 1c)"] + ["  " + x for x in review_lines(root)]))
    print("\n".join(["== LEFT FOR THE WINDOW BY THE TERMINALS SINCE THE LAST CLOSED WAVE: each one gets a home or a reason"] + ["  " + x for x in left_for_window(root)]))
    print("== NEXT\n  health: bash .claude/hooks/governance_scan_full.sh | python3 scripts/scan_brief.py · server: box tasks health_read, mem_sample_read"
          "\n  then CLAUDE.md 'Window start': the seven questions, before the first word to Earl")
    return 0


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", help="a block id such as W178.1, 'task', or 'window'")
    a.add_argument("focus", nargs="?", default="")
    a.add_argument("--again", action="store_true", help="take over a block whose terminal died")
    a.add_argument("--no-claim", action="store_true", help="print the brief only")
    o = a.parse_args()
    code, root = sh("git", "rev-parse", "--show-toplevel")
    if code:
        print("not inside the repository")
        return 2
    if o.what == "window":
        return window(Path(root))
    if o.what == "task":
        return loose(Path(root), o.focus, not o.no_claim)
    return terminal(Path(root), o.what, o.again, not o.no_claim)


if __name__ == "__main__":
    sys.exit(main())
