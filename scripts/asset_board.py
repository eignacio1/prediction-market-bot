#!/usr/bin/env python3
"""The board: every price, model and tool we built, whether it is on, what it beats and who should use it (operator 2026-12-25 16:35 PT).

    python3 scripts/asset_board.py --write         # 02_ARCHITECTURE_DESIGN/ASSET_BOARD.md
    python3 scripts/asset_board.py --check         # CI: the page is current, every reader reads it, every engine module is on it
    python3 scripts/asset_board.py --brief NBA     # the lines session_start.py prints for a block's sport

Source: the [[built]] rows of ASSET_REGISTRY.toml. ON / OFF is read from scripts/run_board_engines.py, never typed. A new module under an engine folder
fails the check until it is a row, belongs to one, or is listed in board.not_assets. Stdlib only."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
REG = "02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml"
OUT = "02_ARCHITECTURE_DESIGN/ASSET_BOARD.md"
PKG = "src/prediction_market_bot"
FOLDERS = ("nba_engine", "nfl_engine", "nhl_engine", "mlb_engine", "board_draws")
SPORTS = ("NBA", "NFL", "NHL", "MLB")
VERDICTS = ("passed", "narrow", "not proven", "failed", "tool")
NEED = ("id", "sport", "does", "better", "verdict", "skills", "switch", "modules", "readers", "result", "next")


def load(root: Path = ROOT) -> dict:
    return tomllib.loads((root / REG).read_text(encoding="utf-8"))  # ledger-read-ok: a repo text file on a developer machine


def switched_on(root: Path = ROOT) -> set:
    """Switches the daily board run turns on by itself: the loops in run_board_engines.py that call env.setdefault."""
    s = (root / "scripts/run_board_engines.py").read_text(encoding="utf-8")  # ledger-read-ok: source file
    on: set = set()
    for m in re.finditer(r"for [^\n]* in \((.*?)\):\n\s+env\.setdefault", s, re.S):
        on |= set(re.findall(r'"(PM_\w+)"', m.group(1)))
    return on


def state(b: dict, on: set) -> str:
    """The switch, then whether anyone has seen it in a row: on is not used (NBA, 12-25: on, and 0 of 5 games)."""
    s = _switch(b, on)
    return s if s != "ON" else f"ON, seen: {b['seen']}" if b.get("seen") else "ON, not yet seen in rows"


def _switch(b: dict, on: set) -> str:
    if b.get("running"):
        return "ON"
    if not b["switch"]:
        return "built, no switch"
    lit = [s for s in b["switch"] if s in on]
    return "ON" if len(lit) == len(b["switch"]) else "OFF" if not lit else "part ON"


def covers(b: dict, sport: str) -> bool:
    return b["sport"] == "ALL" or sport in [x.strip() for x in b["sport"].split(",")]


def _reads(n: str) -> str:
    """A switch by name; a module only where it is imported (a comment that says "passer" is not a reader)."""
    if n.startswith("PM_"):
        return rf"\b{n}\b"
    folder, stem = n.split("/")
    return rf"import[^\n]*\b{stem}\b|\b{stem} import|\b{folder}\.{stem}\b"


def findings(d: dict, root: Path = ROOT) -> list:
    out, B, skills = [], d.get("built", []), {s["id"] for s in d["board"]["skill"]}
    ids = [b.get("id") for b in B]
    out += [f"{i}: listed twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    mine: set = set()
    for b in B:
        miss = [k for k in NEED if k not in b]
        if miss:
            out.append(f"{b.get('id')}: missing {miss}")
            continue
        mine |= set(b["modules"])
        if b["verdict"] not in VERDICTS:
            out.append(f"{b['id']}: verdict must be one of {VERDICTS}")
        out += [f"{b['id']}: unknown skill {s}" for s in b["skills"] if s not in skills]
        out += [f"{b['id']}: no file {PKG}/{m}.py" for m in b["modules"] if not (root / PKG / f"{m}.py").exists()]
        out += [f"{b['id']}: no file {f}" for f in b["readers"] + [b["result"]] + b.get("files", []) if not (root / f).exists()]
        names = b["modules"] + b["switch"]
        for f in b["readers"]:
            p = root / f
            if names and p.exists() and not any(re.search(_reads(n), p.read_text(encoding="utf-8")) for n in names):  # ledger-read-ok: source file
                out.append(f"{b['id']}: {f} does not read it")
    known = {m.split("/")[1] for m in mine} | set(d["board"]["not_assets"])
    for folder in FOLDERS:
        for p in sorted((root / PKG / folder).glob("*.py")):
            if p.stem not in known:
                out.append(f"NOT ON THE BOARD: {folder}/{p.name}. Add a [[built]] row in ASSET_REGISTRY.toml, or name it in board.not_assets if it is plumbing")
    return out


def matrix(d: dict, on: set) -> list:
    """skill, then per sport the best state among the assets that have it."""
    rank = {"ON": 0, "part ON": 1, "built, no switch": 2, "OFF": 3}
    rows = []
    for s in d["board"]["skill"]:
        cells = []
        for sp in SPORTS:
            have = [b for b in d["built"] if s["id"] in b["skills"] and covers(b, sp) and b["verdict"] != "failed"]
            best = min(have, key=lambda b: rank[_switch(b, on)]) if have else None
            cells.append("**MISSING**" if best is None else {"ON": "on", "part ON": "part on"}.get(_switch(best, on), "built, off"))
        rows.append((s["say"], cells))
    return rows


def render(d: dict, root: Path = ROOT) -> str:
    on, B = switched_on(root), d["built"]
    st = [state(b, on) for b in B]
    lit, seen = sum(x.startswith("ON") for x in st), sum(x.startswith("ON, seen") for x in st)
    m = matrix(d, on)
    gaps = [f"{sp}: {say.lower()}" for say, c in m for sp, x in zip(SPORTS, c) if "MISSING" in x]
    L = ["# The board: what we built, whether it is on, and who should be using it", "",
         "Generated by `scripts/asset_board.py --write` from `ASSET_REGISTRY.toml`. Do not edit. ON means logging only: no order follows any of these, Kelly 0.", "",
         f"**{len(B)} built. {lit} switched on, {seen} of them seen in real rows, {len(B) - lit} off. {len(gaps)} places where a sport lacks a skill another has.**", "",
         "## What one sport knows and another does not", "", "| Skill | " + " | ".join(SPORTS) + " |", "|---|" + "---|" * len(SPORTS)]
    L += [f"| {say} | " + " | ".join(c) + " |" for say, c in m]
    L += ["", "**on** = switched on (the State column below says if it was seen in rows) · **built, off** = works, not switched on · **MISSING** = nobody has carried it over", ""]
    for sp in SPORTS + ("ALL",):
        rows = [(b, s) for b, s in zip(B, st) if (b["sport"].split(",")[0].strip() == sp)]
        if not rows:
            continue
        L += [f"## {'Every sport' if sp == 'ALL' else sp}", "", "| Asset | What it does | How much better | Verdict | State | Should feed next |", "|---|---|---|---|---|---|"]
        L += [f"| [`{b['id']}`](../{b['result']}) | {b['does']} | {b['better']} | {b['verdict']} | {s} | {'; '.join(b['next'])} |" for b, s in rows]
        L.append("")
    return "\n".join(L)


def brief(d: dict, sport: str, root: Path = ROOT) -> list:
    on = switched_on(root)
    rows = [b for b in d["built"] if covers(b, sport) and b["sport"] != "ALL"] if sport in SPORTS else d["built"]
    return [f"{b['id']} [{state(b, on)}, {b['verdict']}] {b['does']}. Next: {'; '.join(b['next'])}" for b in rows]


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--write", action="store_true")
    a.add_argument("--check", action="store_true")
    a.add_argument("--brief", metavar="SPORT")
    o = a.parse_args()
    d = load()
    if o.brief:
        print("\n".join(brief(d, o.brief.upper())))
        return 0
    bad = findings(d)
    if o.write and not bad:
        (ROOT / OUT).write_text(render(d), encoding="utf-8")
        print(f"wrote {OUT} ({len(d['built'])} assets)")
    elif o.check and not bad and (not (ROOT / OUT).exists() or (ROOT / OUT).read_text(encoding="utf-8") != render(d)):  # ledger-read-ok: a repo text file
        bad = [f"{OUT} is behind the registry or the switches: python3 scripts/asset_board.py --write"]
    print("\n".join(bad) if bad else "asset_board: OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
