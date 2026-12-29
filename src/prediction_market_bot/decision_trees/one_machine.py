"""The two files every cell shares (DOCTRINE 1c). Written before Wave 183 so its blocks plug together without waiting for each other. Pure: no order, no network.

CHOICES (what a cell's tree says), in ``choices/<sport>_<part>.json`` (each block its own part, no cell in two files):
  {"schema": 1, "as_of": iso, "cells": {"<market_type>|<band>": {"asks": [question, ...], "leaves": [{"when": {question: [lo, hi] | value}, "arms": {arm: {"net", "se", "games"}}, "pick": arm}]}}}
  ``net`` is dollars a contract, bought at the ask, after the taker fee, held to settlement (``retro_route.side_net``). Nobody subtracts a taking cost from it again.
  ``gap`` and ``gap_se`` come from the shared game (``board_draws``), never from a cell's own older model.
  REST (Wave 185, optional): a bid left inside the spread instead of paying the ask. Its ``net`` is dollars per ORDER SENT (an unfilled order is 0, maker fee off), so it
  compares with the others; it also says ``side``, ``offer``, ``start`` and ``cancel`` (minutes before the start) and ``fill``. A file without it is still whole.
  A leaf applies when every ``when`` holds (lo <= x < hi). First match wins. A question the row cannot answer never matches, so the answer is None and the cell keeps the tree it has.
LESSONS (what results send back up), append-only, one file a layer, ``lessons/<layer>.jsonl``:
  {"layer": "information|game|quant|execution", "name": str, "sport": "NBA"|"*", "market": market_type|"*", "band": "T1"|"*", "value": x, "se": x, "games": n, "through": "YYYY-MM-DD", "source": path}
  A price range, hours or a price version goes in the name: ``take_cost:p00-15:h06-24``, ``price_error:<version>``.
  ``lesson`` returns the newest row at the narrowest scope that exists: the cell, then the market, then the sport, then everything. So a cell with nothing of its own starts from its neighbours."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Optional

ARMS = ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM", "POT_OF_GOLD", "NO_BET")
REST, REST_FIELDS = "REST", {"side", "offer", "start", "cancel", "fill"}
QUESTIONS = ("price", "spread", "move", "hours", "gap", "gap_se", "ladder_gap", "why", "book_gap")
LAYERS = ("information", "game", "quant", "execution")
HERE = Path(__file__).resolve().parent
CHOICES, LESSONS = HERE / "choices", HERE / "lessons"


def check_choices(d: Mapping) -> list:
    """Every defect in a choices file; [] when a block may hand it over."""
    bad = [] if d.get("schema") == 1 and d.get("as_of") else ["no schema 1 or as_of"]
    for cell, c in (d.get("cells") or {}).items():
        asks = set(c.get("asks") or ())
        if "|" not in cell or not c.get("leaves") or not asks <= set(QUESTIONS):
            bad.append(f"{cell}: needs '<market_type>|<band>', leaves, and questions from QUESTIONS")
        for i, leaf in enumerate(c.get("leaves") or ()):
            arms = leaf.get("arms") or {}
            if leaf.get("pick") not in (*ARMS, REST) or not set(leaf.get("when") or {}) <= asks:
                bad.append(f"{cell} leaf {i}: pick or question unknown")
            if set(arms) - {REST} != set(ARMS) - {"NO_BET"} or any(a is not None and not {"net", "se", "games"} <= set(a) for a in arms.values()):
                bad.append(f"{cell} leaf {i}: all five arms are listed, each with net, se, games, or null with the arm not applicable")
            if (leaf.get("pick") == REST and not arms.get(REST)) or (arms.get(REST) and not REST_FIELDS <= set(arms[REST])):
                bad.append(f"{cell} leaf {i}: REST says side, offer, start, cancel and fill, and is only picked when it is there")
    return bad


def _fits(rule: Any, x: Any) -> bool:
    if x is None:
        return False
    return rule[0] <= x < rule[1] if isinstance(rule, (list, tuple)) else x == rule


def choose(choices: Optional[Mapping], market_type: str, band: str, answers: Mapping) -> Optional[dict]:
    """{"pick", "leaf", "arms"} for this market now, or None: no file, no cell, or a question without an answer."""
    c = ((choices or {}).get("cells") or {}).get(f"{market_type}|{band}")
    for i, leaf in enumerate((c or {}).get("leaves") or ()):
        if all(_fits(r, answers.get(q)) for q, r in leaf["when"].items()):
            return {"pick": leaf["pick"], "leaf": i, "arms": leaf["arms"]}
    return None


def load_choices(sport: str, root: Path = CHOICES) -> Optional[dict]:
    """Every part of a sport joined; a defective part, or a cell two parts claim, is refused whole."""
    cells: dict = {}
    for p in sorted(Path(root).glob(f"{sport.lower()}_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))  # ledger-read-ok: a small committed file
        if check_choices(d) or set(d["cells"]) & set(cells):
            raise ValueError(f"{p.name}: {check_choices(d) or 'a cell is in two files'}")
        cells.update(d["cells"])
    return {"schema": 1, "as_of": "joined", "cells": cells} if cells else None


def check_lesson(r: Mapping) -> list:
    need = ("layer", "name", "sport", "market", "band", "value", "se", "games", "through", "source")
    return [f"no {k}" for k in need if r.get(k) in (None, "")] + ([] if r.get("layer") in LAYERS else [f"layer {r.get('layer')!r}"])


def lesson(rows, layer: str, name: str, sport: str, market: str = "*", band: str = "*") -> Optional[dict]:
    """The newest lesson at the narrowest scope there is."""
    mine = [r for r in rows if r["layer"] == layer and r["name"] == name]
    for scope in ((sport, market, band), (sport, market, "*"), (sport, "*", "*"), ("*", "*", "*")):
        got = [r for r in mine if (r["sport"], r["market"], r["band"]) == scope]
        if got:
            return max(got, key=lambda r: r["through"])
    return None


def load_lessons(root: Path = LESSONS) -> list:
    return [r for p in sorted(Path(root).glob("*.jsonl")) for r in (json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()) if not check_lesson(r)]  # ledger-read-ok: small committed files
