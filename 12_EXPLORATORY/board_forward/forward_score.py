#!/usr/bin/env python3
"""W168.2 forward score, REPORT ONLY: engine vs the generic stand-in vs the market's mid on rows the bot logged itself and ``board_ledger_settle`` settled.

One row per market: the latest logged row before the game start its draws carried (rows with no stamped start are dropped and counted). The sealed rows of
H-POOLED-1 are dropped. No arm is routed and no money is computed, so no leaf or leaf-map test is read.

  engine   = ``anchored_p`` as logged (``anchored_engine.p_all`` on a combo)         raw = ``engine_p`` as logged
  generic  = game lines: 167.4's stand-in draws, anchored here to the logged bid/ask of the same tickers (``anchor_on``) of the same run;
             combos: ``anchored_standin.p_all`` as logged; player rungs: no stand-in draws exist, ``prop_shape_p`` is shown as "shape" instead
  mid      = (yes_bid + yes_ask) / 2 as logged
Differences are per-row log loss with a 90% game-clustered bootstrap (b = 2000); negative = the first is better.
"""
from __future__ import annotations

import argparse
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "src", ROOT / "scripts", ROOT / "12_EXPLORATORY", ROOT / "12_EXPLORATORY" / "board_anchor"):
    sys.path.append(str(p))

import acceptance  # noqa: E402  (the 167.4 stand-in, reused as is)
import board_ledger_settle as S  # noqa: E402
from prediction_market_bot.board_draws import anchor as A, challenger as C, legs as L, quotes as Q  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

FAMILY_167_4 = {"ml": "moneyline", "spread": "spread", "total": "total", "team_total": "team_total"}


def mid_of(r):
    b, a = r.get("yes_bid"), r.get("yes_ask")
    if b is None or a is None or a < b or (b <= 0 and a >= 1):
        return None
    return (b + a) / 2


def ll(p, y):
    p = min(max(p, 0.005), 0.995)
    return -math.log(p if y else 1 - p)


def select(ledger: Path):
    """{ticker: the latest pre-start settled row} and the drop counts."""
    last, drop = {}, Counter()
    for r in S.rows_of(S.settled_path(ledger)):
        if r.get("outcome") not in (0, 1):
            continue
        if S.is_sealed(r):
            drop["sealed"] += 1
            continue
        tip, ts = S.tip_of(r), S.parse_utc(r.get("ts"))
        if tip is None:
            drop["no_start_time"] += 1
            continue
        if ts is None or ts >= tip:
            drop["logged_after_start"] += 1
            continue
        k = r["ticker"]
        if k not in last or ts > S.parse_utc(last[k]["ts"]):
            last[k] = r
    return last, drop


def generic_prices(ledger: Path, rows: dict) -> dict:
    """{ticker: stand-in P(yes)} for the selected single game-line rows, anchored on the logged quotes of the same (game, run)."""
    want = {}
    for tk, r in rows.items():
        if r.get("row_source") != C.COMBO_SOURCE and (r.get("leg") or {}).get("kind") != "player":
            want.setdefault((r["game_key"], r["ts"], r.get("row_source")), []).append(tk)
    books = {k: {} for k in want}
    for r in S.rows_of(ledger):                               # quotes only, from the logged ledger
        k = (r.get("game_key"), r["ts"], r.get("row_source"))
        if k in books:
            books[k][r["ticker"]] = (r.get("yes_bid"), r.get("yes_ask"))
    out, draws = {}, {}
    for (gk, ts, src), tickers in sorted(want.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        sport, suffix = gk.split(":", 1)
        if sport not in acceptance.SD_M:
            continue
        if gk not in draws:
            draws.clear()                                     # one game in hand at a time
            draws[gk] = acceptance.standin({"suffix": suffix, "sport": sport, "decision": ts})
        on = {t for tk in tickers for t in rows[tk].get("anchor_on") or []}
        quotes = [Q.Quote(t, b, a, ts, None, "live_book") for t, (b, a) in books[(gk, ts, src)].items()
                  if t in on and L.parse_ticker(t).kind != "player" and not (b is None and a is None)]
        anchored = A.anchor(draws[gk], quotes, decision_ts=ts, ess_floor=0.1 * draws[gk].n, max_age_s=2700)
        if anchored.status != "ok":
            continue
        for tk in tickers:
            leg = L.parse_ticker(tk)
            p = C.price_weighted(draws[gk], leg, anchored)["p"]
            if p is not None:
                out[tk] = p if leg.yes else 1.0 - p
    return out


def score(ledger: Path) -> dict:
    """{"table": [one dict per sport x series x book], "dropped": {reason: n}}."""
    rows, drop = select(ledger)
    gen = generic_prices(ledger, rows)
    cells: dict = {}
    for tk, r in rows.items():
        sport, fam = S.family_of(r)
        combo = r.get("row_source") == C.COMBO_SOURCE
        kind = "combo" if combo else (r.get("leg") or {}).get("kind")
        if combo:
            e, raw, g = (r.get("anchored_engine") or {}).get("p_all"), (r.get("engine") or {}).get("p_all"), (r.get("anchored_standin") or {}).get("p_all")
            game = "+".join(r.get("game_keys") or [])
        else:
            e, raw, game = r.get("anchored_p"), r.get("engine_p"), r.get("game_key")
            g = r.get("prop_shape_p") if kind == "player" else gen.get(tk)
        m = mid_of(r)
        if e is None or m is None or g is None:
            drop["no_engine_price" if e is None else ("no_two_sided_mid" if m is None else "no_generic_price")] += 1
            continue
        cells.setdefault((sport, fam, kind), []).append((game, r["outcome"], {"e": e, "g": g, "m": m, "raw": raw}))
    table = []
    for (sport, fam, kind), v in sorted(cells.items()):
        row = {"sport": sport, "family": fam, "kind": FAMILY_167_4.get(kind, kind), "games": len({x[0] for x in v}), "legs": len(v),
               "other": "shape" if kind == "player" else "generic"}
        for name in ("e", "g", "m"):
            row["ll_" + name] = sum(ll(p[name], y) for _, y, p in v) / len(v)
            row["br_" + name] = sum((p[name] - y) ** 2 for _, y, p in v) / len(v)
        rawv = [(y, p["raw"]) for _, y, p in v if p["raw"] is not None]
        row["ll_raw"] = sum(ll(p, y) for y, p in rawv) / len(rawv) if rawv else None
        for a, b in (("e", "g"), ("e", "m"), ("g", "m")):
            by: dict = {}
            for game, y, p in v:
                by.setdefault(game, []).append(ll(p[a], y) - ll(p[b], y))
            row[f"{a}_{b}"] = cluster_bootstrap(by, alpha=0.10)
        table.append(row)
    return {"table": table, "dropped": dict(sorted(drop.items()))}


def render(res: dict) -> str:
    f = lambda t: f"{t[0]:+.4f} [{t[1]:+.4f}, {t[2]:+.4f}]"  # noqa: E731
    out = ["DESCRIPTIVE (no family has a registered judged n; no verdict, no route changes). e = engine anchored, g = generic stand-in (props: routed shape), "
           "m = mid. Log loss; 90% game-clustered bootstrap, unreliable under ~15 games.", "",
           "| sport × series | kind | games / legs | log loss e / g / m | e raw | Brier e / g / m | e − g | e − m | g − m |", "|---|---|---|---|---|---|---|---|---|"]
    for r in res["table"]:
        out.append(f"| {r['sport']} {r['family']} | {r['kind']} ({r['other']}) | {r['games']} / {r['legs']} | {r['ll_e']:.4f} / {r['ll_g']:.4f} / {r['ll_m']:.4f} | "
                   f"{'-' if r['ll_raw'] is None else format(r['ll_raw'], '.4f')} | {r['br_e']:.4f} / {r['br_g']:.4f} / {r['br_m']:.4f} | {f(r['e_g'])} | {f(r['e_m'])} | {f(r['g_m'])} |")
    if not res["table"]:
        out.append("| (no scorable settled rows) | | 0 / 0 | | | | | | |")
    out += ["", "Dropped rows: " + (", ".join(f"{k} {v}" for k, v in res["dropped"].items()) or "none")]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default=str(ROOT / C.LEDGER))
    a = ap.parse_args(argv)
    print(render(score(Path(a.ledger))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
