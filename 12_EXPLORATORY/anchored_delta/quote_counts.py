"""W161.5 item 4, key 2 (COUNTS ONLY, no price, no outcome read): how many combo (MVE) markets and illiquid unregistered legs carried a trade
("a quote": volume > 0, i.e. a retail price existed) before the GG-2075 floor 2026-11-06T01:03Z. Public API, $0, read-only, capped pages.
Combos are classified with ``board_draws.legs`` (same-game / multigame, legs priceable by today's draws per ``PRICEABLE_NOW`` + the registered families).
Run: python3 quote_counts.py <out.json> [pages]
"""
import json
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.board_draws import legs as L  # noqa: E402

FLOOR_TS = 1793840580      # 2026-11-06T01:03:00Z
BASE = "https://api.elections.kalshi.com/trade-api/v2/markets"
REG = {"KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNBATEAMTOTAL", "KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT", "KXNFLGAME", "KXNFLSPREAD",
       "KXNFLTOTAL", "KXNFLTEAMTOTAL", "KXNFLPASSYDS", "KXNHLGAME", "KXNHLSPREAD", "KXNHLTOTAL"}
PRICED = REG | {s for v in L.PRICEABLE_NOW.values() for s in v}


def page(q):
    with urllib.request.urlopen(urllib.request.Request(BASE + q, headers={"User-Agent": "research-client"}), timeout=60) as r:
        return json.load(r)


def main(out, pages=10):
    c, cur, note = Counter(), None, ""
    for _ in range(pages):
        try:
            d = page(f"?status=settled&mve_filter=only&limit=1000&max_close_ts={FLOOR_TS}" + (f"&cursor={cur}" if cur else ""))
        except Exception as e:
            note = f"stopped: {type(e).__name__}"
            break
        for m in d.get("markets", []):
            c["combos"] += 1
            traded = float(m.get("volume_fp") or 0) > 0
            c["combos_traded"] += traded
            cb = L.parse_combo(m)
            sports = [l for l in cb.legs if l.game_key]
            if len(sports) != len(cb.legs) or not cb.legs:
                c["has_non_sports_leg"] += 1
                c["has_non_sports_leg_traded"] += traded
                continue
            kind = "same_game" if cb.same_game else "multigame"
            c[kind] += 1
            c[kind + "_traded"] += traded
            ok = all(l.series in PRICED for l in cb.legs)
            c[kind + "_all_legs_priced_by_draws_or_registered"] += ok
            c[kind + "_all_legs_priced_traded"] += ok and traded
        cur = d.get("cursor")
        time.sleep(0.4)
        if not cur:
            break
    res = dict(floor="2026-11-06T01:03:00Z", pages_cap=pages, counts=dict(c), note=note or "complete" if not cur else "capped at pages_cap",
               definition="traded = volume_fp > 0 at settlement; counts only")
    # illiquid single legs (the families this block registers): settled markets before the floor, traded or not
    fam = {}
    for s in sorted({x for v in L.PRICEABLE_NOW.values() for x in v}):
        tot = traded = 0
        cur2 = None
        for _ in range(3):
            try:
                d = page(f"?series_ticker={s}&status=settled&limit=1000&max_close_ts={FLOOR_TS}" + (f"&cursor={cur2}" if cur2 else ""))
            except Exception:
                break
            for m in d.get("markets", []):
                tot += 1
                traded += float(m.get("volume_fp") or 0) > 0
            cur2 = d.get("cursor")
            time.sleep(0.4)
            if not cur2:
                break
        fam[s] = dict(settled_markets=tot, traded=traded, capped=bool(cur2))
        print(s, fam[s], flush=True)
    res["families"] = fam
    safe_out(out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res["counts"], indent=1), res["note"])


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10)
