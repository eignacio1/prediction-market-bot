"""W160.1 item 2: one-off Kalshi series survey (MLB / NBA / NFL / NHL + combo collections), public API, $0, read-only.

For every Sports-category series whose ticker starts KXMLB / KXNBA / KXNFL / KXNHL / KXMVE: count markets open NOW (capped at
``--cap`` per series) and keep up to 3 sample market tickers + titles (fixture material, no outcomes). Writes JSON; the registry is NOT edited.
Usage: python3 scripts/board_draws_series_survey.py OUT.json [--cap 3000]
"""
from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://api.elections.kalshi.com/trade-api/v2"
PREFIXES = ("KXMLB", "KXNBA", "KXNFL", "KXNHL", "KXMVE")


def get(path: str, **q) -> dict:
    url = f"{BASE}{path}?{urllib.parse.urlencode(q)}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "board-draws-survey"}), timeout=30) as r:
                return json.load(r)
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return {}


def collections() -> list:
    """Open combo (MVE) collections: ticker, leg-series set (from associated_event_tickers), leg-count limits where the API gives them."""
    out = []
    for c in get("/multivariate_event_collections", status="open", limit=200).get("multivariate_contracts", []):
        evs = c.get("associated_event_tickers") or []
        out.append({"collection": c.get("collection_ticker"), "title": c.get("title"), "n_events": len(evs),
                    "leg_series": sorted({e.split("-")[0] for e in evs}), "allowed_leg_misses": c.get("allowed_leg_misses"),
                    "size_min": c.get("size_min"), "size_max": c.get("size_max"), "keys": sorted(c.keys())})
    return out


def main(out: str, cap: int = 3000) -> None:
    series = [s for s in get("/series", category="Sports").get("series", []) if s["ticker"].startswith(PREFIXES)]
    rows = []
    for s in sorted(series, key=lambda s: s["ticker"]):
        n, cur, samples = 0, None, []
        while n < cap:
            q = dict(series_ticker=s["ticker"], status="open", limit=1000)
            if cur:
                q["cursor"] = cur
            d = get("/markets", **q)
            ms = d.get("markets", [])
            n += len(ms)
            for m in ms:
                if len(samples) < 3:
                    samples.append({"ticker": m["ticker"], "title": m.get("title"), "yes_sub_title": m.get("yes_sub_title")})
            cur = d.get("cursor")
            if not cur or not ms:
                break
            time.sleep(0.1)
        rows.append({"series": s["ticker"], "title": s.get("title"), "frequency": s.get("frequency"), "open_markets": n,
                     "capped": n >= cap, "samples": samples})
        time.sleep(0.1)
    json.dump({"surveyed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "cap": cap, "series": rows, "collections": collections()},
              open(out, "w"), indent=1)
    print(len(rows), "series;", sum(1 for r in rows if r["open_markets"]), "with open markets")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 3000)


def report(json_path: str, md_path: str) -> None:
    """Markdown list for the registry: per sport, series with markets open now that are game-scoped (their sample parses to a game),
    split into registered (named in market_type_registry.py) and not registered, with the leg shape board_draws parses (or why not)."""
    import re
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from prediction_market_bot.board_draws.legs import parse_ticker

    root = Path(__file__).resolve().parent.parent
    reg = set(re.findall(r"KX[A-Z0-9]+", (root / "src/prediction_market_bot/c5_execution/market_type_registry.py").read_text()))
    doc = json.load(open(json_path))  # ledger-read-ok: the committed survey snapshot (~340 kB), read once by a one-off report
    out = [f"# Kalshi series survey, open now ({doc['surveyed_at']})", "",
           "Public `/series?category=Sports` + `/markets?status=open` per series, $0, read-only (`scripts/board_draws_series_survey.py`). "
           f"Counts cap at {doc['cap']} per series. **The registry is not edited by this file**: the unregistered game-scoped rows are the list "
           "for it. `shape` = what `board_draws/legs.py` parses the sample ticker to (`reason` when it does not price).", ""]
    for pre, sport in (("KXNBA", "NBA"), ("KXNFL", "NFL"), ("KXNHL", "NHL"), ("KXMLB", "MLB"), ("KXMVE", "Combos (MVE)")):
        rows = [s for s in doc["series"] if s["series"].startswith(pre) and s["open_markets"] > 0 and s["samples"]]
        game = []
        for s in rows:
            l = parse_ticker(s["samples"][0]["ticker"])
            if l.game_key:
                game.append((s, l))
        if pre == "KXMVE":
            out += ["## Combo (MVE) collections open now", "",
                    "Leg series are listed for the four sports only (the collections also carry every other Kalshi category). "
                    "`*` = the sample ticker parses to a priceable leg in board_draws; the single-game collections "
                    "(KXMVENBASINGLEGAME, KXMVENFLSINGLEGAME) had NO open collection at survey time.", "",
                    "| collection | events | size min/max | sports leg series |", "|---|---:|---|---|"]
            for c in doc.get("collections", []):
                ls = []
                for x in c["leg_series"]:
                    if not x.startswith(("KXNBA", "KXNFL", "KXNHL", "KXMLB")):
                        continue
                    ex = next((t["samples"][0]["ticker"] for t in doc["series"] if t["series"] == x and t["samples"]), None)
                    ls.append(x + ("*" if ex and parse_ticker(ex).kind else ""))
                out.append(f"| {c['collection']} | {c['n_events']} | {c['size_min']}/{c['size_max']} | {', '.join(ls)} |")
            out.append("")
            continue
        out += [f"## {sport}: {sum(s['open_markets'] for s in doc['series'] if s['series'].startswith(pre))} open markets in {len(rows)} series; "
                f"{len(game)} game-scoped", ""]
        out += ["| series | open | registered | shape | sample |", "|---|---:|---|---|---|"]
        for s, l in sorted(game, key=lambda x: (x[0]["series"] not in reg, -x[0]["open_markets"])):
            shape = (l.kind + (f"/{l.period}" if l.period else "") + (f"/{l.stat}" if l.stat else "")) if l.kind else (l.reason or "")
            out.append(f"| {s['series']} | {s['open_markets']}{'+' if s['capped'] else ''} | {'yes' if s['series'] in reg else 'NO'} | {shape} | `{s['samples'][0]['ticker']}` |")
        miss = sorted(r for r in reg if r.startswith(pre) and r not in {s['series'] for s in rows})
        if miss:
            out += ["", f"Registered {sport} families with NO open market now: {', '.join(miss)}"]
        out.append("")
    open(md_path, "w").write("\n".join(out))
