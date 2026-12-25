#!/usr/bin/env python3
"""W180.6: the saved slates (real Kalshi listings) through the ONE path (``challenger.board_rows`` -> ``run``), facts on, no draws.

``--rows TICKER_PREFIX,...`` prints one row layer by layer; default prints the fact-fill table by sport and fact. No result is read.
The engine layer is empty here by construction (no draws): it is shown by the box run and by ``nhl_props_live/e2e.py``."""
import argparse
import importlib.util
import json
import os
import resource
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.board_draws import challenger as C  # noqa: E402
from prediction_market_bot.decision_trees import props_context_data as PC  # noqa: E402

SLATES = (ROOT / "12_EXPLORATORY/nfl_props_live/slate.json", HERE / "slate_nba_nhl.json")


def rows_for(path: Path, per_series: int, sport: str = None, facts: bool = True) -> tuple:
    d = json.loads(path.read_text())
    seen, mk = Counter(), []
    for m in d["markets"]:
        if sport and not m["ticker"].startswith("KX" + sport.upper()):
            continue
        key = (m.get("series_ticker") or m["ticker"].split("-")[0], m["event_ticker"])
        if seen[key] >= per_series:
            continue
        seen[key] += 1
        mk.append({"ticker": m["ticker"], "event_ticker": m["event_ticker"], "yes_bid": _f(m.get("yes_bid_dollars")), "yes_ask": _f(m.get("yes_ask_dollars"))})
    rows, stats = C.board_rows(mk, max_rows=10 ** 6)
    now = d["saved_at"]
    out = C.run(rows, lambda g: None, C.Evidence(ride={}, leaf_map={}), tier_for=lambda r: None, now_iso=now, append=lambda x: None, force=True,
                row_source="board", context_fn=PC.context_fn(ROOT, force=True) if facts else lambda *a: None,
                facts_fn=C.game_facts_fn() if facts else None)
    return out, stats


def _f(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if 0 < v < 1 else None


def flat(block, prefix: str) -> list:
    """(fact, filled, why) for every leaf of a context / game_facts block. None, "unknown:..." and {"error": ...} are not filled."""
    if not isinstance(block, dict):
        return [(prefix, False, "no_block")]
    if "error" in block:
        return [(prefix, False, str(block["error"])[:60])]
    if "filters" in block and "note" in block:
        if not block["filters"]:
            return [(prefix, False, str(block["note"])[:60])]
        block = block["filters"]
    out, whys = [], block.get("why") if isinstance(block.get("why"), dict) else {}
    for k, v in sorted(block.items()):
        if k == "why" and isinstance(v, dict):
            continue
        if isinstance(v, dict) and ("value" in v or "why" in v or "reason" in v):
            val = v.get("value")
            out.append((f"{prefix}.{k}", val is not None, str(v.get("why") or v.get("reason") or "none")[:60]))
        elif isinstance(v, dict):
            out += flat(v, f"{prefix}.{k}")
        else:
            filled = v is not None and not str(v).startswith("unknown") and v != ""
            out.append((f"{prefix}.{k}", filled, str(whys.get(k) or v)[:60] if not filled else ""))
    return out


_CTX: dict = {}


def PC_FN(root: str):
    if root not in _CTX:
        _CTX[root] = PC.context_fn(Path(root), force=True)
    return _CTX[root]


def october_players(games: int = 10) -> list:
    """(decision time, ticker) for the player markets of W175.2's ten October games, picked by ticker order. Quotes only."""
    path = ROOT / "12_EXPLORATORY/nhl_props_live/e2e.py"
    spec = importlib.util.spec_from_file_location("w175_2_e2e", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return [(r["decision"], q["ticker"]) for r in mod.ten_games() for f in ("KXNHLGOAL", "KXNHLPTS") for q in r["families"].get(f, {}).get("quotes", [])]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rows", help="comma list of ticker prefixes: print the first row of each")
    ap.add_argument("--store-root", help="a checkout that holds exp_output/NHL_EVENTS (the store is not in git)")
    ap.add_argument("--per-series", type=int, default=12, help="markets kept per series and game")
    ap.add_argument("--sport", choices=C.ARM_SPORTS, help="one sport only (the box runs one a process; use for peak memory)")
    ap.add_argument("--no-facts", action="store_true", help="facts off, the memory baseline")
    a = ap.parse_args()
    if a.store_root:
        os.environ.setdefault("NHL_EVENT_STORE", str(Path(a.store_root) / "exp_output" / "NHL_EVENTS"))
    all_rows = []
    for p in SLATES:
        out, stats = rows_for(p, a.per_series, a.sport, not a.no_facts)
        print(json.dumps({"slate": p.name, "rows": len(out), "errors": sum(1 for r in out if r.get("error")), "games": stats["games"], "unpriced": stats["unpriced"]}))
        all_rows += out
    if a.rows:
        for pre in a.rows.split(","):
            row = next((r for r in all_rows if str(r.get("ticker", "")).startswith(pre)), None)
            print(f"== {pre}\n{json.dumps(row, indent=1, sort_keys=True, default=str)}")
        return 0
    fill = defaultdict(lambda: [0, 0, Counter()])
    for r in all_rows:
        if r.get("error"):
            continue
        sport = r["sport"]
        items = flat(r.get("game_facts"), "game")
        if r.get("leg_kind") == "player" or r.get("context") is not None:
            items += flat(r.get("context"), "player")
        for fact, ok, why in items:
            c = fill[(sport, fact)]
            c[1] += 1
            c[0] += ok
            if not ok:
                c[2][why] += 1
    if a.store_root and not a.no_facts and a.sport in (None, "nhl"):
        for decided, ticker in october_players():
            for fact, ok, why in flat(PC_FN(a.store_root)(ticker, decided), "player"):
                c = fill[("nhl (15-31 Oct games)", fact)]
                c[1] += 1
                c[0] += ok
                if not ok:
                    c[2][why] += 1
    print("| sport | fact | filled | rows | % | why unknown (rows) |\n|---|---|---|---|---|---|")
    for (sport, fact), (ok, n, why) in sorted(fill.items()):
        print(f"| {sport} | {fact} | {ok} | {n} | {100 * ok // n} | {'; '.join(f'{k} ({v})' for k, v in why.most_common(2))} |")
    print(json.dumps({"peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 ** 2 if sys.platform == "darwin" else 1024), 1)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
