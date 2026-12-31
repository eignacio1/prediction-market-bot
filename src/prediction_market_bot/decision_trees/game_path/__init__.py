"""The pathway from a sport's one simulated game to every cell's decision (Wave 189, DOCTRINE 1c). Pure: no order, no network.

What is shared is the game (its facts, as of one moment), never a price: each line, arm and horizon keeps its own price (DOCTRINE 1d). Not built yet: scoring every arm that applies to a row; ``pick`` and ``lean`` are one each.

A PART is one module in this folder. Each block owns its own part and nothing else here:
  COVERS   frozenset of "<market_type>|<band>", as the registry writes them. A cell is in one part only.
  decide(row, ctx) -> dict or None      the cell's decision from the SHARED saved game (``board_draws``), never from the row's own older model.

The dict every part returns (``check`` refuses anything else):
  pick        an arm of ``one_machine.ARMS`` or REST; "NO_BET" when the game cannot answer
  lean        what the game alone says to do now, after the fee: ``lean(our_p, bid, ask, fee_yes, fee_no)``, each fee at the price that side pays. It moves when the game moves. It leads nothing.
              (Wave 183 joined 33 cells whose every pick was fixed at no bet: a 3-point move of the game changed 0 of 200 rows. That is not joined.)
  our_p       our price of YES from the shared game, or None
  no_price    None, or one plain reason why there is no price of ours (required when ``our_p`` is None)
  answers     {question: value} the tree asked; ``gap`` = our_p - mid
  price_model, price_as_of   which saved game, and when it was made
  orders      always "off"
The row a part gets is a copy whose ``mid`` is filled from the bid and ask when the writer has none (the board run). ``decide`` puts it on the row as ``game_decision`` beside today's decision. Nothing an order reads changes; the old fields stay byte-identical.
Switch ``PM_GAME_PATH``, default OFF: "on" = every part, or a list ("lines,players"). A part that fails says so on the row and costs the row nothing."""
from __future__ import annotations

import importlib
import os
from functools import lru_cache
from typing import Any, Mapping, Optional

from prediction_market_bot.decision_trees import one_machine as OM

SWITCH, KEY = "PM_GAME_PATH", "game_decision"
PARTS = ("lines", "players", "inplay", "combos")
FIELDS = {"pick", "lean", "our_p", "no_price", "answers", "price_model", "price_as_of", "orders"}


def parts_on(env: Optional[Mapping[str, str]] = None) -> tuple:
    want = (os.environ if env is None else env).get(SWITCH, "").strip().lower()
    return PARTS if want == "on" else tuple(p for p in PARTS if p in {w.strip() for w in want.split(",")})


def cell_of(row: Mapping[str, Any]) -> str:
    return f"{str(row.get('market_type') or '').lower()}|{row.get('band')}"


@lru_cache(maxsize=None)
def part(name: str):
    return importlib.import_module(f"{__name__}.{name}")


def covered() -> dict:
    """{cell: part}. Raises when two parts claim one cell."""
    out: dict = {}
    for p in PARTS:
        for c in part(p).COVERS:
            if c in out:
                raise ValueError(f"{c} is in {out[c]} and {p}")
            out[c] = p
    return out


def lean(our_p: Optional[float], bid: Optional[float], ask: Optional[float], fee_yes: float, fee_no: Optional[float] = None) -> dict:
    """{"side", "price", "edge"}: the side whose price leaves money after its fee (dollars a contract; one fee given = both sides) if our price is right, else side None.
    ``edge`` is the better side's, below zero too, so a small move of the game always shows. No price or no two-sided book: all None."""
    if our_p is None or bid is None or ask is None or not 0 < bid <= ask < 1:
        return {"side": None, "price": None, "edge": None}
    yes, no = our_p - ask - fee_yes, bid - our_p - (fee_yes if fee_no is None else fee_no)
    side, price, edge = ("YES", ask, yes) if yes >= no else ("NO", 1 - bid, no)
    return {"side": side if edge > 0 else None, "price": round(price, 4), "edge": round(edge, 4)}


def check(d: Mapping[str, Any]) -> list:
    bad = [f"no {k}" for k in sorted(FIELDS - set(d))]
    if d.get("pick") not in OM.ARMS + (OM.REST,):
        bad.append(f"pick {d.get('pick')!r}")
    if d.get("our_p") is None and (not d.get("no_price") or d.get("pick") != "NO_BET"):
        bad.append("no price of ours: needs a reason and NO_BET")
    ln = d.get("lean")
    if not isinstance(ln, Mapping) or set(ln) != {"side", "price", "edge"} or (d.get("our_p") is None and ln["side"] is not None):
        bad.append("lean must come from game_path.lean")
    if d.get("orders") != "off":
        bad.append("orders must be off")
    return bad


def decide(row: Mapping[str, Any], ctx: Optional[Mapping[str, Any]] = None, env: Optional[Mapping[str, str]] = None) -> dict:
    """{} with the part off or the cell uncovered, else {"game_decision": {...}}. Never raises."""
    on = parts_on(env)
    if not on:
        return {}
    try:
        name = next((p for p in on if cell_of(row) in part(p).COVERS), None)       # only the parts that are on: a broken one silences no other
        if name is None:
            return {}
        bid, ask = row.get("yes_bid"), row.get("yes_ask")
        if row.get("mid") is None and bid is not None and ask is not None:
            row = {**row, "mid": (float(bid) + float(ask)) / 2}
        got = part(name).decide(row, ctx or {})
        if got is None:
            return {}
        bad = check(got)
        if bad:
            raise ValueError("; ".join(bad))
        return {KEY: {"part": name, **got}}
    except Exception as e:  # noqa: BLE001
        return {KEY: {"pick": "NO_BET", "no_price": (type(e).__name__ + ": " + str(e))[:160], "our_p": None, "lean": lean(None, None, None, 0.0), "error": True, "orders": "off"}}
