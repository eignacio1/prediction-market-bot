"""W156.4 step 1: count open NFL-only / NHL-only multigame combos on Kalshi (read-only, public endpoint, $0, no writes except --out).
Streams pages of 250 and keeps one compact tuple per MEMBER combo (never the market dicts), so peak memory stays small.
  PYTHONPATH=src:. python3 12_EXPLORATORY/pot_of_gold/multigame_nfl_nhl/count_open_combos.py [--max-pages N] [--out FILE.json]
A combo is a member of sport S when EVERY leg's event_ticker starts with KXS and the legs span >= 2 distinct game suffixes."""
from __future__ import annotations
import argparse, json, re, resource, sys, time, urllib.parse, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))
from _fence import safe_out  # noqa: E402
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
_MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
_SUF = re.compile(r"^(\d\d)([A-Z]{3})(\d\d)([A-Z0-9]+)$")
_SERIES = re.compile(r"^(KX[A-Z0-9]+)-")


def classify(m: dict):
    legs = m.get("mve_selected_legs") or []
    if not legs:
        return None
    sports, suffixes, series = set(), set(), []
    for l in legs:
        ev = str(l.get("event_ticker") or "")
        sm = _SERIES.match(ev + "-")
        s = sm.group(1) if sm else ""
        for sp in ("NFL", "NHL"):
            if s.startswith("KX" + sp):
                sports.add(sp)
                break
        else:
            sports.add("OTHER")
        suffixes.add(ev.split("-", 1)[1] if "-" in ev else "")
        series.append(s)
    if len(sports) != 1 or "OTHER" in sports:
        return None
    sp = sports.pop()
    return sp, tuple(sorted(suffixes)), series


def fetch(max_pages: int):
    seen = dict(fetched=0, pages=0, truncated=False)
    cur = ""
    for _ in range(max_pages):
        q = {"status": "open", "mve_filter": "only", "limit": 250, **({"cursor": cur} if cur else {})}
        d = None
        for i in range(4):
            try:
                req = urllib.request.Request(KALSHI + "/markets?" + urllib.parse.urlencode(q), headers={"User-Agent": "research-client"})
                d = json.load(urllib.request.urlopen(req, timeout=20))
                break
            except Exception:
                time.sleep(2 + i)
        if d is None:
            seen["truncated"] = True
            return seen
        for m in d.get("markets", []):
            if not m.get("mve_selected_legs"):
                continue
            seen["fetched"] += 1
            c = classify(m)
            if c:
                bid, ask = float(m.get("yes_bid_dollars") or 0), float(m.get("yes_ask_dollars") or 0)
                yield (m.get("mve_collection_ticker"), *c, ask > 0 and float(m.get("yes_ask_size_fp") or 0) > 0, bid > 0 and float(m.get("yes_bid_size_fp") or 0) > 0)
        seen["pages"] += 1
        if seen["pages"] % 25 == 0:
            print(f"page {seen['pages']} fetched {seen['fetched']}", file=sys.stderr, flush=True)
        cur = d.get("cursor") or ""
        if not cur:
            return seen
    seen["truncated"] = True
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-pages", type=int, default=400)
    ap.add_argument("--out")
    a = ap.parse_args()
    from prediction_market_bot.nfl_engine import combo_price as CP
    members = []
    g = fetch(a.max_pages)
    while True:
        try:
            members.append(next(g))
        except StopIteration as e:
            seen = e.value
            break
    out = dict(asof=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), **seen, by_sport={})
    for sp in ("NFL", "NHL"):
        mem = [m for m in members if m[1] == sp]
        multi = [m for m in mem if len(m[2]) >= 2]
        single = len(mem) - len(multi)
        per_day = defaultdict(int)
        for _, _, suf, _, _, _ in multi:
            ds = [m_ for m_ in (_SUF.match(s) for s in suf) if m_]
            if ds:
                first = min((2000 + int(x[1]), _MON.index(x[2]) + 1, int(x[3])) for x in ds)
                per_day["%04d-%02d-%02d" % first] += 1
        legc = sorted(len(m[3]) for m in multi)
        gc = Counter(len(m[2]) for m in multi)
        ser = Counter(s for m in multi for s in m[3])
        priced_series = None
        if sp == "NFL":
            # engine-priceable leg = parse_leg gives a kind (game legs) -- player legs counted separately (need the player layer)
            def kind(s):
                return CP.parse_leg(f"{s}-26DEC14AAABBB-X", "yes").kind or ("player" if s in CP.PL.SERIES else None)
            ok = {s: kind(s) is not None for s in ser}
            game_only = {s: (CP.parse_leg(f"{s}-26DEC14AAABBB-X", "yes").kind not in (None, "player")) for s in ser}
            full_game = sum(all(game_only.get(s, False) for s in m[3]) for m in multi)
            full_with_players = sum(all(ok.get(s, False) for s in m[3]) for m in multi)
            leg_ok = sum(c for s, c in ser.items() if ok.get(s)) / max(1, sum(ser.values()))
            priced_series = dict(share_combos_all_legs_game_market=round(full_game / max(1, len(multi)), 3),
                                 share_combos_all_legs_priceable_with_player_layer=round(full_with_players / max(1, len(multi)), 3),
                                 share_legs_priceable_with_player_layer=round(leg_ok, 3))
        out["by_sport"][sp] = dict(
            members=len(mem), multigame=len(multi), single_game=single, games_per_combo=dict(sorted(gc.items())),
            legs=dict(min=legc[0] if legc else None, median=legc[len(legc) // 2] if legc else None, max=legc[-1] if legc else None),
            quoted_ask=sum(m[4] for m in multi), quoted_bid=sum(m[5] for m in multi),
            by_collection=dict(Counter(m[0] for m in multi)), by_first_game_date=dict(sorted(per_day.items())),
            leg_series=dict(ser.most_common(25)), pricing=priced_series)
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    out["rss_peak_mb"] = round(r / (1024 * 1024) if sys.platform == "darwin" else r / 1024, 1)
    txt = json.dumps(out, indent=1)
    print(txt)
    if a.out:
        safe_out(Path(a.out)).write_text(txt + "\n")  # every write goes through the fence


if __name__ == "__main__":
    main()
