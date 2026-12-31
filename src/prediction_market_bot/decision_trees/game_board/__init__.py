"""One game, every line, every arm that applies, each at its own price and time horizon (Wave 190, DOCTRINE 1d). Pure: no order, no network.

OPTIONS ARE NEVER REMOVED HERE (Earl, 12-30 22:09 PT: "stop eliminating options"). The trees route among them; our price is one view of several and no arm but MODEL_FADE needs any.
A STRING is one line x one arm x one side x one horizon x one way in x one view. One game opens many; none is the game's price.
  sid          "<ticker>|<band>|<arm>|<side>|<how>|<view>"
  game, ticker, cell, band, arm, side
  how          "take" (pays the other side's price now) or "rest@<price>" (waits at its own bid, may never fill). Two ways in are two trades,
               and every arm gets both.
  view         whose chance ``ours`` is: "our game", or another the caller gives in ``decision["views"]`` {"ladder": p, "books": p}. MODEL_FADE has one string a view.
  entry, fee   what THIS string pays: its own side's price, and the fee at that price. Dollars a contract.
  ours, edge   that view's chance that this side wins, and ours - entry - fee. Both None when there is none: the string still stands on the market and its record. An edge is not a worth.
  can, why_not False with one plain reason when the arm does not apply now. Such a string is kept, never dropped.
  facts_as_of, facts   the moment the game's facts are from, and {name: value}
  clock        what its horizon allowed (``clock.plan``), or None
  quote_ts     the moment of the price
  worth        past net of this trade: {"net", "se", "games", "scope", "source"} or None
  fills        what its orders did: {"orders", "filled", "median_s", "scope"} or None. A fill alone never writes a worth.
  story, route set by ``routes``; absent before it
ORDER, for each row, because a fact must be able to turn a trade around (audit, 12-30):
  1 clock   ``plan(row, ctx) -> {"budget_ms", "depth", "max_age_h"}``         what this horizon has time for, before the game is asked
  2 facts   ``update(row, decision, ctx, plan) -> decision``                  the game's answer again when something changed: ``our_p``, ``price_as_of``, ``facts``
    then the frame itself: an answer older than ``max_age_h`` is no answer, and says so
  3 arms    ``expand(row, decision, ctx) -> strings``                         every arm picks its side and price from that answer
Then, for the whole game:
  4 record  ``apply(strings, ctx) -> strings``   sets ``worth`` and ``fills``
  5 routes  ``apply(strings, ctx) -> strings``   sets ``story`` and ``route``; a set of strings or a parlay is named inside ``route``, no string is added
After 3 a stage may set only its own fields. A stage that is missing, fails or breaks a rule is named in ``notes`` and costs only itself.
A parlay enters as a row of its own, with ``game`` and ``legs``.
CTX, the same for every stage. The caller (``scripts/run_game_board.py``) fills it; a stage says "not given" when a key it needs is absent:
  now (iso) · sport ("NBA") · game_key ("nba:26DEC28CLEBOS") · draws_root · draws (the saved GameDraws, or None) · prev_mid {ticker: mid}
  feed (the in-game state as the recorder logged it, or None) · news (dated facts about this game) · records (rows of ``fills_back`` and the lessons)
Switch ``PM_GAME_BOARD``, default OFF: "on", or a list ("arms,facts"). ``arms`` is needed by the rest. ``route`` leads nothing."""
from __future__ import annotations

import importlib
import os
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping, Optional

from prediction_market_bot.decision_trees import one_machine as OM

SWITCH, KEY = "PM_GAME_BOARD", "game_board"
STAGES = ("clock", "facts", "arms", "record", "routes")
ARMS = tuple(a for a in OM.ARMS if a != "NO_BET")          # waiting is a way in for every arm, not an arm (``one_machine.REST`` worths belong to how = rest)
WAYS = ("take", "rest")
FIXED = ("sid", "game", "ticker", "cell", "band", "arm", "side", "how", "view", "entry", "fee", "ours", "edge", "can", "why_not", "facts_as_of", "facts", "clock", "quote_ts")
FIELDS = set(FIXED) | {"worth", "fills"}
OWN = {"record": {"worth", "fills"}, "routes": {"story", "route"}}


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
    if s["can"] and (s["side"] not in ("YES", "NO") or s["entry"] is None or not 0 < s["entry"] < 1 or not str(s["how"]).startswith(("take", "rest@"))):
        bad.append("a string that can act needs its side, its own price and its way in")
    if not s["can"] and not s["why_not"]:
        bad.append("a string that cannot act says why")
    if (s["ours"] is None) != (s["edge"] is None):
        bad.append("edge and ours come together")
    if s["worth"] is not None and not {"net", "se", "games", "scope", "source"} <= set(s["worth"]):
        bad.append("a worth carries net, se, games, scope and source")
    if s["fills"] is not None and not {"orders", "filled", "median_s", "scope"} <= set(s["fills"]):
        bad.append("fills carry orders, filled, median_s and scope")
    return bad


def age_h(then: Any, now: Any) -> Optional[float]:
    try:
        a, b = (datetime.fromisoformat(str(x).replace("Z", "+00:00")) for x in (then, now))
    except ValueError:
        return None
    a, b = (x if x.tzinfo else x.replace(tzinfo=timezone.utc) for x in (a, b))
    return (b - a).total_seconds() / 3600


def _answer(row: Mapping, decision: Optional[Mapping], ctx: Mapping, on: tuple, notes: list, done: set) -> dict:
    """The game's answer for this row: planned, brought up to date, and refused when it is too old for its horizon."""
    d, plan = dict(decision or {}), None
    for name in ("clock", "facts"):
        if name not in on:
            continue
        try:
            if name == "clock":
                plan = dict(stage(name).plan(row, ctx))
            else:
                d = dict(stage(name).update(row, dict(d), ctx, plan))
            done.add(name)
        except Exception as e:  # noqa: BLE001
            notes.append(f"{name} {row.get('market_ticker')}: {type(e).__name__}: {e}"[:160])
    limit = (plan or {}).get("max_age_h")
    if limit is not None and d.get("our_p") is not None:
        age = age_h(d.get("price_as_of"), row.get("ts_utc") or ctx.get("now"))
        if age is None or age > limit:
            d.update(our_p=None, no_price="the game's facts carry no readable time" if age is None else f"facts {age:.2f} h old, {row.get('band')} allows {limit:g} h")
    d["clock"] = plan
    return d


def build(rows: Iterable[tuple], ctx: Optional[Mapping[str, Any]] = None, env: Optional[Mapping[str, str]] = None) -> dict:
    """One game's strings from [(row, its game_decision or None), ...]. {} when off. Never raises.
    {"strings": [...], "notes": [...], "stages": [the ones that ran]}"""
    on = stages_on(env)
    if not on:
        return {}
    ctx, notes, out, done = dict(ctx or {}), [], [], set()
    for row, decision in rows:
        try:
            new = stage("arms").expand(row, _answer(row, decision, ctx, on, notes, done), ctx)
            bad = [b for s in new for b in check(s)]
            if bad:
                raise ValueError(bad[0])
            out += new
            done.add("arms")
        except Exception as e:  # noqa: BLE001
            notes.append(f"arms {row.get('market_ticker')}: {type(e).__name__}: {e}"[:160])
    for name in [s for s in on if s in OWN]:
        try:
            new = stage(name).apply([dict(s) for s in out], ctx)
            if [{k: v for k, v in s.items() if k not in OWN[name]} for s in new] != [{k: v for k, v in s.items() if k not in OWN[name]} for s in out]:
                raise ValueError("dropped or added a string, or changed a field that is not its own")
            bad = [b for s in new for b in check(s)]
            if bad:
                raise ValueError(bad[0])
            out = new
            done.add(name)
        except Exception as e:  # noqa: BLE001
            notes.append(f"{name}: {type(e).__name__}: {e}"[:160])
    return {"strings": out, "notes": notes, "stages": [s for s in STAGES if s in done]}
