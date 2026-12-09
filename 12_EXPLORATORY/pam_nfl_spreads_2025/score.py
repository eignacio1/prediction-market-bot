"""W153.4 (H-DEPTH-PAM-WR-2, backward, exploratory): PAM NFL WR archetype mix x opposing pass defence, scored on 2025 KXNFLSPREAD.
SPEC, fixed BEFORE any net was read (coverage counts only were printed):
  Rows: KXNFLSPREAD markets of the 2025 season (start 2025-09-01..2026-03-01; nothing from 2026-11-12 on), T3 snapshot = last candle quote at or before
    start-55 min, two-sided uncrossed, 0.10 <= mid <= 0.90 (the H-DEPTH-PAM-6 band; wings are fee-dominated).
  Leaf: the PAM-WR-1 machinery imported read-only (WrState.leaf(subject team, opponent, T3 time)): offence WR-VERT tercile of the SUBJECT team x opponent
    pass-defence tercile; point in time at the T3 instant (depth snapshot dt <= T3, record effective_from <= game day, defence games before the day).
    'unknown' (no depth snapshot / <3 defence games) is counted, never scored. 'norec' is its own leaf.
  Arms: RIDE = taker buy of the side with mid >= .5; FADE = the other side; NO BET = 0. Net = payoff - ask - exact taker fee (retro_route.side_net).
  Split: time. Train = first 60% of games by start; held out = last 40%. Game-clustered everywhere (retro_route.boot_ci, seed 111, 90%).
  POOLED (first): routed arm per leaf = argmax over {RIDE, FADE, NO BET} of train mean net (leaf with < 10 train games -> NO BET); score the routed arm
    on held-out rows. Reported: routed net per bet placed, RIDE-all net on the same held-out rows, their difference per row (no bet = 0 vs ride).
    Detectable = 2.5 * sd_game / sqrt(games) (80% power, one-sided .05). Wiring gate (declared now): routed-minus-ride difference > 0 with 90% CI lower > 0
    AND point estimate >= detectable. Otherwise wire nothing.
  PER LEAF: RIDE / FADE net, n games, detectable, on all games and held-out games.
No p-value verdict; no word 'edge'.  usage: score.py <state.json> <out.json>"""
import json, os, sys, zlib
from collections import defaultdict
from datetime import datetime, timezone, timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "src")); sys.path.insert(0, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant import retro_route as rr, leaf_map_forward as lmf  # noqa: E402
from prediction_market_bot.decision_trees import nfl_pam_wr_splits as npw  # noqa: E402
from prediction_market_bot.pregame_shadow.nfl_forecaster import parse_market_ticker  # noqa: E402

DATA = os.path.join(HERE, "data")
T3 = 55 * 60
LO, HI = 0.10, 0.90
TRAIN_FRAC, MIN_TRAIN_GAMES = 0.6, 10


def quote_at(c, t):
    lo, hi, idx = 0, len(c) - 1, -1
    while lo <= hi:
        m = (lo + hi) // 2
        if c[m][0] <= t: idx = m; lo = m + 1
        else: hi = m - 1
    if idx < 0: return None
    b, a = c[idx][1], c[idx][2]
    return None if b in (None, "") or a in (None, "") else (float(b), float(a))


def load_rows(state):
    rows = []
    for line in open(os.path.join(DATA, "candles_KXNFLSPREAD.jsonl")):
        m = json.loads(line)
        pm = parse_market_ticker(m["ticker"])
        if pm is None or not pm.get("subject"): continue
        c = sorted(m["c"], key=lambda k: k[0]); s = m["start"]
        q = quote_at(c, s - T3)
        if q is None or not (0 < q[0] < q[1] < 1): continue
        mid = (q[0] + q[1]) / 2
        if not (LO <= mid <= HI): continue
        subj = pm["subject"]; opp = pm["home"] if subj == pm["away"] else pm["away"]
        t = datetime.fromtimestamp(s - T3, timezone.utc)
        rows.append({"sport": "NFL", "market_type": "NFL_SPREAD", "market_ticker": m["ticker"], "event_ticker": m["event"], "yes_bid": q[0],
                     "yes_ask": q[1], "mid": mid, "y": 1.0 if m["result"] == "yes" else 0.0, "start": s,
                     "leaf": state.leaf(subj, opp, t)})
    return rows


def nets(r):
    f = rr.fav_side(r); o = "NO" if f == "YES" else "YES"
    return rr.side_net(r, f), rr.side_net(r, o)


def per_game(vals):  # list of (game, v)
    g = defaultdict(list)
    for k, v in vals: g[k].append(v)
    return g


def summ(g):
    n = len(g)
    if n == 0: return {"games": 0, "rows": 0}
    allv = [x for v in g.values() for x in v]
    gm = [sum(v) / len(v) for v in g.values()]
    mu = sum(gm) / n
    sd = (sum((x - mu) ** 2 for x in gm) / (n - 1)) ** .5 if n > 1 else None
    o = {"games": n, "rows": len(allv), "mean": round(sum(allv) / len(allv), 4), "sd_game": None if sd is None else round(sd, 4),
         "detectable": None if sd is None else round(2.5 * sd / n ** .5, 4)}
    if n >= 5:
        _, lo, hi, _ = rr.boot_ci(g, n=lmf.BOOT_N, seed=lmf.BOOT_SEED, alpha=lmf.ALPHA); o["lo90"], o["hi90"] = round(lo, 4), round(hi, 4)
    return o


def main(state_path, out):
    st = npw.load_state(state_path)
    assert st is not None, "state"
    rows = load_rows(st)
    games = sorted({rr.game_id(r): r["start"] for r in rows}.items(), key=lambda kv: kv[1])
    cut = games[int(len(games) * TRAIN_FRAC)][1]
    train_g = {g for g, s in games if s < cut}
    res = {"rows": len(rows), "games": len(games), "train_games": len(train_g), "heldout_games": len(games) - len(train_g),
           "cut_start_utc": datetime.fromtimestamp(cut, timezone.utc).isoformat(),
           "unknown_rows": sum(1 for r in rows if r["leaf"] == "unknown"), "unknown_games": len({rr.game_id(r) for r in rows if r["leaf"] == "unknown"}),
           "leaf_rows": {l: sum(1 for r in rows if r["leaf"] == l) for l in npw.ALL_LEAVES}}
    sc = [r for r in rows if r["leaf"] != "unknown"]
    # per leaf, per arm
    res["per_leaf"] = {}
    for l in npw.ALL_LEAVES:
        d = {}
        for part, sel in (("all", lambda r: True), ("heldout", lambda r: rr.game_id(r) not in train_g), ("train", lambda r: rr.game_id(r) in train_g)):
            rs = [r for r in sc if r["leaf"] == l and sel(r)]
            d[part] = {"RIDE": summ(per_game((rr.game_id(r), nets(r)[0]) for r in rs)), "FADE": summ(per_game((rr.game_id(r), nets(r)[1]) for r in rs))}
        res["per_leaf"][l] = d
    pool = {"RIDE_all": summ(per_game((rr.game_id(r), nets(r)[0]) for r in sc)), "FADE_all": summ(per_game((rr.game_id(r), nets(r)[1]) for r in sc))}
    # routing from train
    route = {}
    for l in npw.ALL_LEAVES:
        tr = res["per_leaf"][l]["train"]
        best, bv = "NO_BET", 0.0
        if tr["RIDE"]["games"] >= MIN_TRAIN_GAMES:
            for arm in ("RIDE", "FADE"):
                if tr[arm]["mean"] > bv: best, bv = arm, tr[arm]["mean"]
        route[l] = best
    res["route_from_train"] = route
    ho = [r for r in sc if rr.game_id(r) not in train_g]
    routed, ride, diff = [], [], []
    for r in ho:
        rd, fd = nets(r); arm = route[r["leaf"]]
        g = rr.game_id(r); v = rd if arm == "RIDE" else fd if arm == "FADE" else None
        ride.append((g, rd)); diff.append((g, (0.0 if v is None else v) - rd))
        if v is not None: routed.append((g, v))
    pool["heldout_routed_per_bet"] = summ(per_game(routed))
    pool["heldout_ride_all"] = summ(per_game(ride))
    pool["heldout_routed_minus_ride_per_row"] = summ(per_game(diff))
    pool["heldout_rows_no_bet"] = len(ho) - len(routed)
    pool["heldout_rows"] = len(ho)
    d = pool["heldout_routed_minus_ride_per_row"]
    pool["gate_clears"] = bool(d.get("mean", 0) > 0 and d.get("lo90", -1) > 0 and d["mean"] >= (d.get("detectable") or 9))
    res["pooled"] = pool
    json.dump(res, open(safe_out(out), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "per_leaf"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
