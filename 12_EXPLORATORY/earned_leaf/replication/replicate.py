"""W152.2 replication of the earned leaf's exact v1 rule on independent history (2025-26 season, Kalshi 1-minute candles).
DESCRIPTIVE. Imports retro_route's leaf_key / fav_price / move_bin / side_net / dedupe / add_moves / game_id / boot_ci: the rule is not re-implemented.

Spec, fixed BEFORE any net was read (counts only were printed while the fetch ran):
  Grid. The bot logs three snapshots per ticker (T1, T2, T3). From the look-back ledger's cadence (horizon only, no outcome):
  NFL spread T2 median 470 min (425-475) and T3 median 55 (52-60) before start; NBA T2 464 (253-464), T3 51 (19-59). Primary grid: T3 = start-55 min,
  T2 = start-465 min, for every sport (NHL has no cadence on this machine; it gets the same grid). The row's `move` is the YES mid at T3 minus the YES mid at
  T2 (the bot's "previous row"), the same row set retro_route.dedupe + add_moves would give. A ticker with no two-sided, uncrossed quote at T2 has no move
  (counted as dropped, never imputed). Quote = the last candle at or before the snapshot minute (candles are sparse: forward-filled).
  Rule. leaf_key == (sport, market_type, 'T3', 4, 'down'): favourite (mid) >= 0.80, YES mid fell >= 0.005. RIDE the favourite at the taker touch to settlement;
  net = retro_route.side_net (exact taker fee). Game-clustered 90% bootstrap, the look's own seed 111, n 2000 (leaf_map_forward constants).
  Baseline. The same rows without the move condition (fav bin 4, any move), and split up / flat / down, so the move condition's contribution reads.
  Power (rule 4). Per-game sd of the game's mean net; detectable |net| = 2.5 * sd / sqrt(games), 80% power, one-sided 0.05.
  Sensitivity (declared, not chosen after): T3 in {52, 55, 60}, T2 in {425, 465, 475}.
No p-value is printed. No verdict. Nothing here reads a 2026-27 row (the fetch never requested one).
usage: replicate.py <out.json>"""
import json, os, sys, zlib
from collections import defaultdict
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402

DATA = os.path.join(HERE, "data")
SPORT = {"KXNFL": "NFL", "KXNBA": "NBA", "KXNHL": "NHL"}
# (series, sport, market_type)
FAMILIES = (("KXNFLSPREAD", "NFL", "NFL_SPREAD"), ("KXNFLGAME", "NFL", "NFL_MONEYLINE"),
            ("KXNBASPREAD", "NBA", "NBA_SPREAD"), ("KXNBAGAME", "NBA", "NBA_MONEYLINE"),
            ("KXNHLSPREAD", "NHL", "NHL_PUCK_LINE"), ("KXNHLGAME", "NHL", "NHL_MONEYLINE"))
GRIDS = ((55, 465), (52, 465), (60, 465), (55, 425), (55, 475))
PRIMARY = (55, 465)
SAMPLE_MOD = {"KXNBASPREAD": 3}   # NBA spread is a declared 1-in-3 sample of games (crc32 of the event ticker), the fetch rate bound


def _f(x):
    return None if x in (None, "") else float(x)


def quote_at(c, t):
    """Forward-filled (bid, ask) at epoch t from sparse candles [[end_ts, bid, ask], ...] sorted ascending; None before the first."""
    lo, hi, idx = 0, len(c) - 1, -1
    while lo <= hi:
        mid = (lo + hi) // 2
        if c[mid][0] <= t:
            idx = mid; lo = mid + 1
        else:
            hi = mid - 1
    return None if idx < 0 else (_f(c[idx][1]), _f(c[idx][2]))


def two_sided(q):
    return q is not None and q[0] is not None and q[1] is not None and 0.0 < q[0] < q[1] < 1.0


def build_rows(series, sport, mtype, t3_min, t2_min, drops):
    rows, seen = [], set()
    for line in open(os.path.join(DATA, f"candles_{series}.jsonl")):
        try:
            m = json.loads(line)
        except Exception:
            continue
        if m["ticker"] in seen:
            continue
        seen.add(m["ticker"])
        if zlib.crc32(m["event"].encode()) % SAMPLE_MOD.get(series, 1):
            continue
        c = sorted(m["c"], key=lambda k: k[0])
        s = m["start"]
        q3, q2 = quote_at(c, s - t3_min * 60), quote_at(c, s - t2_min * 60)
        drops["markets"] += 1
        if not two_sided(q3):
            drops["no_t3_quote"] += 1
        if not two_sided(q2):
            drops["no_t2_quote"] += 1
        for band, q, tm in (("T2", q2, t2_min), ("T3", q3, t3_min)):
            if not two_sided(q):
                continue
            ts = datetime.fromtimestamp(s - tm * 60, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
            rows.append({"sport": sport, "market_type": mtype, "band": band, "market_ticker": m["ticker"], "event_ticker": m["event"],
                         "run_id": band + ":" + m["event"], "yes_bid": q[0], "yes_ask": q[1], "mid": (q[0] + q[1]) / 2.0,
                         "y": 1.0 if m["result"] == "yes" else 0.0, "ts_utc": ts, "start": s})
    return rows


def stats(rows):
    g = defaultdict(list)
    for r in rows:
        g[rr.game_id(r)].append(rr.side_net(r, rr.fav_side(r)))
    if not g:
        return {"games": 0, "rows": 0}
    nets = [x for v in g.values() for x in v]
    gm = [sum(v) / len(v) for v in g.values()]
    n = len(g)
    mean = sum(nets) / len(nets)
    sd = (sum((x - sum(gm) / n) ** 2 for x in gm) / (n - 1)) ** 0.5 if n > 1 else None
    out = {"games": n, "rows": len(nets), "mean": round(mean, 4),
           "win_rate": round(sum(1 for r in rows if (r["y"] == 1.0) == (rr.fav_side(r) == "YES")) / len(rows), 4),
           "mean_price_paid": round(sum((float(r["yes_ask"]) if rr.fav_side(r) == "YES" else 1.0 - float(r["yes_bid"])) for r in rows) / len(rows), 4),
           "sd_game": None if sd is None else round(sd, 4),
           "detectable": None if sd is None else round(2.5 * sd / n ** 0.5, 4)}
    if n >= 5:
        _m, lo, hi, _p = rr.boot_ci(g, n=lmf.BOOT_N, seed=lmf.BOOT_SEED, alpha=lmf.ALPHA)
        out["lo90"], out["hi90"] = round(lo, 4), round(hi, 4)
    return out


def run(series, sport, mtype, t3, t2):
    drops = defaultdict(int)
    rows = rr.dedupe(build_rows(series, sport, mtype, t3, t2, drops))
    rr.add_moves(rows)
    t3rows = [r for r in rows if r["band"] == "T3"]
    res = {"grid": [t3, t2], "markets": drops["markets"], "t3_two_sided": drops["markets"] - drops["no_t3_quote"],
           "t2_missing_among_markets": drops["no_t2_quote"], "t3_rows": len(t3rows),
           "t3_rows_with_move": sum(1 for r in t3rows if r["move"] is not None)}
    withmove = [r for r in t3rows if r["move"] is not None]
    bin4 = [r for r in withmove if rr._bin(rr.fav_price(r)) == 4]
    res["bin4"] = stats(bin4)
    res["rule_down"] = stats([r for r in bin4 if rr.move_bin(r) == "down"])
    for k in ("up", "flat"):
        res["bin4_" + k] = stats([r for r in bin4 if rr.move_bin(r) == k])
    res["bin4_not_down"] = stats([r for r in bin4 if rr.move_bin(r) != "down"])
    for fs in ("NO", "YES"):
        res["rule_down_" + fs + "fav"] = stats([r for r in bin4 if rr.move_bin(r) == "down" and rr.fav_side(r) == fs])
        res["bin4_" + fs + "fav"] = stats([r for r in bin4 if rr.fav_side(r) == fs])
        res["bin4_not_down_" + fs + "fav"] = stats([r for r in bin4 if rr.move_bin(r) != "down" and rr.fav_side(r) == fs])
    res["games_in_family"] = len({rr.game_id(r) for r in t3rows})
    return res


if __name__ == "__main__":
    out = {}
    only = sys.argv[2:] or None
    for series, sport, mtype in FAMILIES:
        if only and series not in only or not os.path.exists(os.path.join(DATA, f"candles_{series}.jsonl")):
            continue
        out[series] = [run(series, sport, mtype, a, b) for a, b in GRIDS]
        print(series, "primary:", json.dumps(out[series][0]), flush=True)
    with open(safe_out(sys.argv[1]), "w") as f:
        json.dump(out, f, indent=1)
