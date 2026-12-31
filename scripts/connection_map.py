#!/usr/bin/env python3
"""What every cell stands on, and how far an improvement travels (operator 2026-12-25 17:35 PT: "our quant mechanics need to compound/build on each other,
otherwise that calculations are segmented and don't matter because theres no context").

    python3 scripts/connection_map.py             # the numbers
    python3 scripts/connection_map.py --write     # 02_ARCHITECTURE_DESIGN/CONNECTION_MAP.md and .json
    python3 scripts/connection_map.py --check     # current, and no number is lower than the committed one

ADR-0073 (accepted 2026-10-13): one engine per sport prices the whole board; thin per-cell models are "interim scaffolding". This counts how much of that is true.
All five are read from the code:
  choices  leaves of the serving tree whose choice reads our price / all its leaves (the rest look only at the market)
  cells    BUILT: logging cells whose decision moves when the sport's one game is pushed at the bottom (``push_test.py``'s committed result;
           a sentence in the registry counts for nothing). RUNNING, printed beside it and in no number: those whose rows on the server carry a
           priced ``game_decision``, from the last committed box read. Only running is finished.
  quant    quant modules that something which prices or logs live reaches by import / quant modules
  fills    order streams whose fills change a file the router reads / order streams (declared below; no path exists today)
  wins     built assets on the board that are switched on / built assets that passed

W190.6, the board (strings, not only cells), kept apart so a stage landing never turns the check red; none may fall:
  strings  strings a game: every line x arm x side x way in, averaged over the saved night of each sport (``path_lines_189``)
  arms     arms that can act on at least one of those strings / the frame's arms
  stages   of the board's five stages, how many are in the tree (in the tree is not switched on, and not running)"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
OUT, DATA = "02_ARCHITECTURE_DESIGN/CONNECTION_MAP.md", "02_ARCHITECTURE_DESIGN/CONNECTION_MAP.json"
PKG = "src/prediction_market_bot/"
BANDS = ("T1", "T2", "T3", "T4", "T5")
BOARD_NOTE = "board chain logs rows, arm NO_BET"       # W180.6: reads the shared game, tree fixed at no bet
PUSH = "12_EXPLORATORY/push_189/PUSH_RESULT.json"       # W189.5: what moved under a push; written by push_test.py --write
READS = "04_EXECUTION/BOX_TASKS/results"                # <stamp>_game_path_read.md: what the server's rows carry
RANK = {"none": 0, "own": 1, "read": 2, "game": 3}
STREAMS = ("ARM_ORDERS", "ENGINE_ARM_ORDERS", "PROPS_ARM_ORDERS", "PROPS_SHAPE_ORDERS", "COMBO_RFQ_DEMO")
STREAMS_FED_BACK: tuple = ()                            # add a stream only with the file and the reader that carries its fills back


def moved() -> set:
    """{"market_type|band"} the committed push test says move with the game."""
    f = ROOT / PUSH
    got = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}  # ledger-read-ok: committed result
    return {k for k, v in got.items() if v["status"] == "moved"}


def running() -> dict:
    """{"cells": built cells with a priced game_decision row on the server, "read": the read's date}, or read None."""
    for f in sorted((ROOT / READS).glob("*_game_path_read.md"), reverse=True):
        text = f.read_text(encoding="utf-8")  # ledger-read-ok: committed box result
        if "RUNNING_TOTAL|" not in text:
            continue                                       # a read that failed says nothing
        live = {m[0] for m in re.findall(r"^RUNNING\|([^|\n]+\|[^|\n]+)\|\d+\|(\d+)\|", text, re.M) if int(m[1]) > 0}
        day = f.name[:8]
        return {"cells": len(live & moved()), "read": f"{day[:4]}-{day[4:6]}-{day[6:]}"}
    return {"cells": None, "read": None}


def running_line(run: dict) -> str:
    return f"**Running on the server:** {run['cells']} of those cells (read {run['read']})." if run["read"] else "**Running on the server:** not read."


def cells() -> dict:
    from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY
    out: dict = {}
    push = moved()
    for (m, b), x in MARKET_TYPE_REGISTRY.items():
        note = str(x.notes or "")
        st = x.status.value
        if st in ("shadow", "active"):
            s = "game" if f"{m.value}|{b.value}" in push else "read" if BOARD_NOTE in note else "own"
            text = f"{x.citing_decision} {x.reason} {x.closed_hypotheses}"
            what = "shared game" if s != "own" else (re.findall(r"EXP-?[A-Z]*-?\d+", text) or ["its own model"])[0]
        else:
            s, what = "none", ""
        band = b.value if b.value in BANDS else "T4"
        old = out.setdefault(m.value, {}).get(band)
        if old is None or old[0] == "none" or 0 < RANK[s] < RANK[old[0]]:     # T4 sub-bands: the column shows the least joined
            out[m.value][band] = [s, what]
        out[m.value].setdefault("_n", []).append(s)
    return out


def quant() -> tuple:
    files = {f: open(f, errors="ignore").read() for f in glob.glob(str(ROOT / PKG / "**/*.py"), recursive=True) + glob.glob(str(ROOT / "scripts/*.py"))}  # ledger-read-ok: source files
    stem = {f: os.path.basename(f)[:-3] for f in files}
    mods = {(os.path.basename(os.path.dirname(f)), stem[f]): f for f in files if PKG in f and stem[f] != "__init__"}

    def deps(f):
        t = files[f]
        got = {mods[k] for k in re.findall(r"\b(\w+)(?=\.(\w+)\b)", t) if k in mods}       # lookahead: a.b.c is both a.b and b.c
        for pkg, names in re.findall(r"from [\w.]*?(\w+) import (\([^)]*\)|[^\n]+)", t):
            got |= {mods[(pkg, n)] for n in re.findall(r"\w+", names) if (pkg, n) in mods}
        return got
    seen: set = set()
    reg = (ROOT / "02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml").read_text(encoding="utf-8") + (ROOT / "scripts/run_board_engines.py").read_text(encoding="utf-8")  # ledger-read-ok: repo files
    live = set(re.findall(r"(\w+)\.py", reg))                    # every script a cron, a service or the board run starts
    todo = [f for f in files if stem[f] in live and PKG + "quant/" not in f]
    while todo:
        f = todo.pop()
        if f not in seen:
            seen.add(f)
            todo += deps(f)
    q = [f for (pkg, _s), f in mods.items() if pkg == "quant"]
    return sorted(stem[f] for f in q if f in seen), sorted(stem[f] for f in q if f not in seen)


def wins() -> tuple:
    import asset_board as ab
    d = ab.load(ROOT)
    on = ab.switched_on(ROOT)
    p = [b for b in d["built"] if b["verdict"] == "passed"]
    return [b["id"] for b in p if ab.state(b, on).startswith("ON")], [b["id"] for b in p if not ab.state(b, on).startswith("ON")]


def choices() -> list:
    leaves = json.loads((ROOT / PKG / "decision_trees/leaf_map.json").read_text(encoding="utf-8"))["leaves"]  # ledger-read-ok: frozen map committed to git
    return [sum(v["arm"] == "MODEL_FADE" for v in leaves.values()), len(leaves)]


def board() -> dict:
    import push_test as P
    from prediction_market_bot.decision_trees import game_board as B

    per, can = {}, set()
    for sport in P.SPORTS:
        games = P.saved_rows(sport)
        n = 0
        for game, rows in games.items():
            got = B.build(rows, {"now": rows[0][0]["ts_utc"], "sport": sport.upper(), "game_key": f"{sport}:{game}"}, {B.SWITCH: "arms"})
            n += len(got["strings"])
            can |= {s["arm"] for s in got["strings"] if s["can"]}
        per[sport] = round(n / len(games))
    there = [s for s in B.STAGES if importlib.util.find_spec(f"{B.__name__}.{s}")]
    return {"strings_a_game": per, "arms": [len(can), len(B.ARMS)], "stages": [len(there), len(B.STAGES)]}


def fallen(old: dict, new: dict) -> list:
    """Which board numbers are lower than the committed ones."""
    bad = [f"strings a game ({k})" for k, v in (old.get("strings_a_game") or {}).items() if new["strings_a_game"].get(k, 0) < v]
    return bad + [k for k in ("arms", "stages") if k in old and new[k][0] < old[k][0]]


def board_line(b: dict) -> str:
    per = ", ".join(f"{k.upper()} {v}" for k, v in b["strings_a_game"].items())
    return f"**Board:** strings a game {per} · arms that can act {b['arms'][0]} of {b['arms'][1]} · stages in the tree {b['stages'][0]} of {b['stages'][1]}."


def measure() -> dict:
    c = cells()
    flat = [s for v in c.values() for s in v["_n"] if s != "none"]
    used, idle = quant()
    lit, dark = wins()
    return dict(cells=c, board=board(), numbers=dict(cells=[flat.count("game"), len(flat)], choices=choices(), quant=[len(used), len(used) + len(idle)], fills=[len(STREAMS_FED_BACK), len(STREAMS)],
                                      wins=[len(lit), len(lit) + len(dark)]), reads_but_no_bet=flat.count("read"), quant_idle=idle, wins_off=dark)


SAY = {"cells": "cells built: their decision moves when the sport's game is pushed", "choices": "tree choices that look at our price at all", "quant": "quant modules reached by anything that runs", "fills": "order streams whose fills change what a tree reads",
       "wins": "proven gains switched on"}


def render(m: dict, run: dict | None = None) -> str:
    n = m["numbers"]
    L = ["# The connection map: what everything stands on, and how far an improvement travels", "",
         "Generated by `scripts/connection_map.py --write` from the code. Do not edit. `tests/test_connection_map.py` (CI and prepush) refuses a change that lowers any of these.", "",
         "| How connected are we | Today |", "|---|---|"] + [f"| {SAY[k]} | **{a} of {b}** |" for k, (a, b) in n.items()]
    L += ["", running_line(run or running()), "", board_line(m["board"])]
    L += ["", f"{m['reads_but_no_bet']} more cells read the shared game but are fixed at no bet.", "",
          "## Every market, by band", "", "**game** = its decision moves with the shared game (every registered sub-band, for T4) · **reads** = reads it, fixed at no bet · **own** = decides on a separate older model · blank = not built", "",
          "| Market | " + " | ".join(BANDS) + " | Stands on |", "|---|" + "---|" * (len(BANDS) + 1)]
    name = {"game": "**game**", "read": "reads", "own": "own", "none": ""}
    for k, v in sorted(m["cells"].items()):
        on = sorted({v[b][1] for b in BANDS if b in v and v[b][1]})
        L.append(f"| {k.replace('_', ' ')} | " + " | ".join(name[v[b][0]] if b in v else "" for b in BANDS) + f" | {', '.join(on)} |")
    L += ["", "## Quant that nothing running uses", "", ", ".join(m["quant_idle"]), "", "## Proven gains still off", "", ", ".join(m["wins_off"]), ""]
    return "\n".join(L)


def unboarded(m: dict | None) -> dict:
    return {k: v for k, v in (m or {}).items() if k != "board"}


def same_page(a: str, b: str) -> bool:
    """Equal but for the running and board lines: a new server read or a landed stage never turns the check red."""
    keep = lambda s: [x for x in s.splitlines() if not x.startswith(("**Running on the server:**", "**Board:**"))]
    return keep(a) == keep(b)


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--write", action="store_true")
    a.add_argument("--check", action="store_true")
    o = a.parse_args()
    m = measure()
    old = json.loads((ROOT / DATA).read_text(encoding="utf-8")) if (ROOT / DATA).exists() else None  # ledger-read-ok: a small repo file
    bad = [f"{SAY[k]} fell from {old['numbers'][k][0]} to {v[0]}: something was disconnected" for k, v in m["numbers"].items() if old and v[0] < old["numbers"].get(k, [0])[0]]
    bad += [f"board: {k} fell: something was disconnected" for k in fallen((old or {}).get("board") or {}, m["board"])]
    if o.write and not bad:
        (ROOT / DATA).write_text(json.dumps(m, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        (ROOT / OUT).write_text(render(m), encoding="utf-8")
    elif o.check and not bad and (unboarded(old) != unboarded(m) or not same_page((ROOT / OUT).read_text(encoding="utf-8"), render(m))):  # ledger-read-ok: a small repo file
        bad = [f"{OUT} is behind the code: python3 scripts/connection_map.py --write"]
    for k, (x, y) in m["numbers"].items():
        print(f"{x:3} of {y:3}  {SAY[k]}")
    run = running()
    print(f"{run['cells']:3} of {m['numbers']['cells'][1]:3}  cells running on the server (read {run['read']})" if run["read"] else "  running on the server: not read")
    print(board_line(m["board"]).replace("*", ""))
    print("\n".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
