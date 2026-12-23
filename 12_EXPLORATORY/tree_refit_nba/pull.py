"""W173.1 pull: hourly candles for what the saved sets lack. One request at a time, resumable. Usage: pull.py [minutes]"""
import json, sys, time, urllib.request, urllib.error
import lib

API = "https://api.elections.kalshi.com/trade-api/v2/historical/markets/"
CAP, ALREADY = 3600, 16   # 16 = market-list calls made before this script


def main(minutes=60):
    lib.safe_out(lib.RAW / "x")
    G, dropped = lib.games()
    hist = lib.box()
    mk, _ = lib.market_lists()
    have_path = lib.safe_out(lib.RAW / "candles.jsonl")
    done = {r["ticker"] for r in lib.jl(have_path)} if have_path.exists() else set()
    plan = []
    for s in sorted(G, key=lambda s: (G[s]["start"], s)):          # judge games past the cached winner / team-total sets
        if G[s]["date"] > "2026-04-17":
            eh, ea = lib.expected(hist, G[s])
            for fam in ("winner", "teamtotal"):
                plan += [(t, G[s]["start"]) for t in lib.rungs(fam, G[s], mk[fam].get(s, []), eh, ea)]
    early = [s for s in G if G[s]["date"] < "2026-02-11"]          # fit games before the saved spread / total candles
    for s in lib.month_round_robin(early, G):
        eh, ea = lib.expected(hist, G[s])
        for fam in ("spread", "total"):
            plan += [(t, G[s]["start"]) for t in lib.rungs(fam, G[s], mk[fam].get(s, []), eh, ea)]
    print(f"games {len(G)} no_start {dropped} planned {len(plan)} done {len(done)}", flush=True)
    calls, gap, slow_until, t0 = ALREADY + len(done), 1.0, 0.0, time.time()
    with open(have_path, "a") as out:
        for ticker, start in plan:
            if ticker in done:
                continue
            while True:
                if calls >= CAP or time.time() - t0 > minutes * 60:
                    print(f"STOP calls {calls} minutes {(time.time() - t0) / 60:.1f}", flush=True)
                    return
                u = f"{API}{ticker}/candlesticks?start_ts={start - 28 * 3600}&end_ts={start}&period_interval=60"
                calls += 1
                tick = time.time()
                try:
                    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "pm-research"}), timeout=60))
                except urllib.error.HTTPError as e:
                    if e.code == 429:
                        time.sleep(5)
                        gap, slow_until = 2.0, time.time() + 60
                        continue
                    print("HTTP", e.code, ticker, flush=True)
                    d = {"candlesticks": [], "error": e.code}
                except OSError as e:
                    print("ERR", ticker, e, flush=True)
                    time.sleep(5)
                    continue
                break
            c = [[x["end_period_ts"], (x.get("yes_bid") or {}).get("close"), (x.get("yes_ask") or {}).get("close")]
                 for x in d.get("candlesticks", [])]
            out.write(json.dumps(dict(ticker=ticker, start=start, c=c)) + "\n")
            out.flush()
            if time.time() > slow_until:
                gap = 1.0
            time.sleep(max(0.0, gap - (time.time() - tick)) if gap == 1.0 else gap)
    print(f"DONE calls {calls} minutes {(time.time() - t0) / 60:.1f}", flush=True)


if __name__ == "__main__":
    main(*(float(a) for a in sys.argv[1:]))
