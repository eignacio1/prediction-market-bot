"""One game, every line, every arm that applies, each at its own price and time horizon (Wave 190, DOCTRINE 1d). Pure: no order, no network.

A STRING is one line x one arm x one side x one horizon. One game opens many; none is the game's price.
  sid          "<ticker>|<band>|<arm>|<side>"
  game, ticker, cell, band, arm, side
  entry, fee   what THIS string pays: its own side's price (a waiting bid pays its own bid), and the fee at that price. Dollars a contract.
  ours         our chance that this side wins, at ``facts_as_of``; None when the game cannot answer
  edge         ours - entry - fee; None without ``ours``. Not a worth: nothing here is judged on a result.
  can, why_not False with one plain reason when the arm does not apply to this line now. A string that cannot act is kept and says why, never dropped.
  facts_as_of  the moment the game's facts are from; quote_ts the moment of the price
  worth        {"net", "se", "games", "scope", "source"} from past results, or None. Set by ``record``.
STAGES, in order; each is one module here, owned by one Wave 190 block, and has ``apply(strings, ctx) -> strings``:
  arms    makes the strings (``expand(row, decision, ctx)``), so it has no ``apply``
  facts   what has changed in the game: ``facts_as_of``, ``ours``, ``edge``, and ``facts`` {name: value}
  clock   what each horizon has time to run: ``clock`` {"budget_ms", "used_ms", "depth", "fresh"}
  record  what this string, then its wider neighbours, did before: ``worth``
  routes  the stories, and which strings to use, at what paper size, how to leave, or none: ``story``, ``route``
A stage only adds fields or sets the ones named for it; it never drops a string, never changes another's price, and sends nothing.
Switch ``PM_GAME_BOARD``, default OFF: "on", or a list ("arms,facts"). ``arms`` is needed by the rest. A stage that is missing or fails is
named in ``notes`` and the rest still run. ``route`` leads nothing: every pick stays what the cell has earned."""
from __future__ import annotations

import importlib
import os
from typing import Any, Iterable, Mapping, Optional

from prediction_market_bot.decision_trees import one_machine as OM

SWITCH, KEY = "PM_GAME_BOARD", "game_board"
STAGES = ("arms", "facts", "clock", "record", "routes")
ARMS = tuple(a for a in OM.ARMS if a != "NO_BET") + (OM.REST,)
FIELDS = {"sid", "game", "ticker", "cell", "band", "arm", "side", "entry", "fee", "ours", "edge", "can", "why_not", "facts_as_of", "quote_ts", "worth"}
FIXED = ("game", "ticker", "cell", "band", "arm", "side", "entry", "fee", "quote_ts")     # after ``arms``, no stage may change these


def stages_on(env: Optional[Mapping[str, str]] = None) -> tuple:
    want = (os.environ if env is None else env).get(SWITCH, "").strip().lower()
    on = STAGES if want == "on" else tuple(s for s in STAGES if s in {w.strip() for w in want.split(",")})
    return on if "arms" in on else ()


def stage(name: str):
    return importlib.import_module(f"{__name__}.{name}")


def check(s: Mapping[str, Any]) -> list:
    bad = [f"no {k}" for k in sorted(FIELDS - set(s))]
    if bad:
        return bad
    if s["arm"] not in ARMS:
        bad.append(f"arm {s['arm']!r}")
    if s["can"] and (s["side"] not in ("YES", "NO") or s["entry"] is None or not 0 < s["entry"] < 1):
        bad.append("a string that can act needs its side and its own price")
    if not s["can"] and not s["why_not"]:
        bad.append("a string that cannot act says why")
    if (s["ours"] is None) != (s["edge"] is None):
        bad.append("edge and ours come together")
    return bad


def build(rows: Iterable[tuple], ctx: Optional[Mapping[str, Any]] = None, env: Optional[Mapping[str, str]] = None) -> dict:
    """One game's strings from [(row, its game_decision or None), ...]. {} when off. Never raises.
    {"strings": [...], "notes": [...], "stages": [...]}"""
    on = stages_on(env)
    if not on:
        return {}
    ctx, notes, out, done = dict(ctx or {}), [], [], ["arms"]
    for row, decision in rows:
        try:
            out += stage("arms").expand(row, decision, ctx)
        except Exception as e:  # noqa: BLE001
            notes.append(f"arms {row.get('market_ticker')}: {type(e).__name__}: {e}"[:160])
    for name in on[1:]:
        before = [tuple(s[k] for k in FIXED) for s in out]
        try:
            new = stage(name).apply([dict(s) for s in out], ctx)
            if [tuple(s[k] for k in FIXED) for s in new] != before:
                raise ValueError("changed a line, an arm or its price, or dropped a string")
            out = new
            done.append(name)
        except Exception as e:  # noqa: BLE001
            notes.append(f"{name}: {type(e).__name__}: {e}"[:160])
    return {"strings": out, "notes": notes, "stages": done}
