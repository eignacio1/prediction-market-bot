"""W179.2 step 4, money look (SPEC "Money"): only for filters that earned it, (a) and (b). 2025-26 games only.

Smallest detectable effect, stated before the pull: a $1-payout contract's net has sd about .48; with about 2,000 bets
and a design effect near 1.3 for within-game dependence, 2.8*se is about 3.4c a bet. A smaller gain cannot be seen.

Sample: 130 seeded games; per game four series listings, then up to 18 random judged player-stats that have a market,
each at the strike nearest the engine's own mean (chosen before any quote). Quote: last 1-minute candle with a two-sided
book in the two hours ending 60 min before tip. Side: the arm's larger edge after the taker fee, no bet if none is
positive. Cap 3,000 calls, at most 5 a second. Usage: money.py --store S --cache rows.pkl [--seed 20261224]"""
import argparse, gzip, json, random, sys, time, urllib.error, urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as S  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant.money import fee  # noqa: E402

API = "https://api.elections.kalshi.com/trade-api/v2/"
SERIES = {"points": "KXNBAPTS", "rebounds": "KXNBAREB", "assists": "KXNBAAST", "threes": "KXNBA3PT"}
CAP, ALREADY, GAMES, PER_GAME = 3000, 1, 130, 18
calls, last = ALREADY, 0.0


def get(path):
    global calls, last
    wait = 5
    while calls < CAP:
        time.sleep(max(0.0, 0.22 - (time.time() - last)))
        last, calls = time.time(), calls + 1
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "pm-research"}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429:
                return {"error": e.code}
        except OSError:
            pass
        time.sleep(wait)
        wait = min(wait * 2, 60)
    return {"error": "cap"}


def num(d, k):
    v = (d or {}).get(k + "_dollars", (d or {}).get(k))
    if v is None:
        return None
    v = float(v)
    return v / 100 if v > 1 else v


def pull(d, store, seed):
    sch = S.R.load(store)[2]
    info = sch.set_index("game_id")
    rd = lambda t: pd.concat([pd.read_parquet(f) for f in sorted((store / t).glob("*.parquet"))], ignore_index=True)
    s = rd("schedule")
    s["game_id"] = s.game_id.astype(str)
    tips = S.R.tip_table(s, rd("espn_schedule"))
    if "game_id" in tips.columns:
        tips = tips.drop_duplicates("game_id").set_index("game_id")
    names = rd("player_box")
    names = dict(zip(names.person_id, (names.first_name + " " + names.family_name).str.strip()))
    rng = random.Random(seed)
    games = sorted(d.game.unique())
    rng.shuffle(games)
    out, done, empty = [], 0, 0
    for gid in games:
        if done >= GAMES or calls >= CAP - 25:
            break
        g = info.loc[gid]
        date = pd.Timestamp(g.date)
        if date >= pd.Timestamp("2026-11-01"):
            continue
        tail = date.strftime("%y%b%d").upper() + g.away_team_abbreviation + g.home_team_abbreviation
        markets = {}
        for stat, series in SERIES.items():
            res = get(f"historical/markets?event_ticker={series}-{tail}&limit=200")
            for m in res.get("markets", []):
                nm = S.R.norm_name(str(m.get("yes_sub_title", "")).split(":")[0])
                if m.get("floor_strike") is not None:
                    markets.setdefault((nm, stat), []).append((float(m["floor_strike"]), m["ticker"]))
        if not markets:
            empty += 1
            continue
        done += 1
        cands = []
        for i, r in d[d.game == gid].iterrows():
            for stat in S.STATS:
                ms = markets.get((S.R.norm_name(names.get(r.player, "")), stat))
                if ms:
                    cands.append((i, stat, min(ms, key=lambda x: (abs(x[0] + 0.5 - r[f"mu0_{stat}"]), x[0]))))
        rng.shuffle(cands)
        t1 = int(tips.loc[gid].tip_earliest.timestamp()) - 3600
        for i, stat, (strike, ticker) in cands[:PER_GAME]:
            res = get(f"historical/markets/{ticker}/candlesticks?start_ts={t1 - 7200}&end_ts={t1}&period_interval=1")
            for c in reversed(res.get("candlesticks", [])):
                bid, ask = num(c.get("yes_bid"), "close"), num(c.get("yes_ask"), "close")
                if bid and ask and 0 < bid < ask < 1:
                    out.append({"row": int(i), "game": gid, "stat": stat, "strike": strike, "ticker": ticker,
                                "bid": bid, "ask": ask, "ts": c.get("end_period_ts")})
                    break
        print(done, len(out), calls, flush=True)
    return {"calls": calls, "games": done, "games_without_markets": empty, "seed": seed, "quotes": out}


def look(d, fit, q):
    mus = S.arms(d, fit)
    rows = []
    for x in q:
        i, stat, line = x["row"], x["stat"], int(x["strike"] + 0.5)
        series = SERIES[stat]
        hit = d[f"y_{stat}"].iat[i] >= line
        rec = {"game": x["game"], "stat": stat}
        for arm in ("B0", "a", "b"):
            p = float(S.R.nb_tail(np.array([mus[stat][arm][i]]), fit[stat]["r"], line)[0])
            yes, no = x["ask"], 1 - x["bid"]
            fy, fn = fee(series, yes, 1), fee(series, no, 1)
            ey, en = p - yes - fy, (1 - p) - no - fn
            if max(ey, en) <= 0:
                rec[arm], rec[arm + "_bet"] = 0.0, 0
            elif ey >= en:
                rec[arm], rec[arm + "_bet"] = float(hit) - yes - fy, 1
            else:
                rec[arm], rec[arm + "_bet"] = float(not hit) - no - fn, 1
        rows.append(rec)
    r = pd.DataFrame(rows)
    out = {"quotes": len(r), "games": int(r.game.nunique()), "arms": {}, "paired_per_quote": {}}
    for arm in ("B0", "a", "b"):
        bets = r[r[arm + "_bet"] == 1]
        out["arms"][arm] = {"bets": len(bets), "net_per_bet": S.cell(bets[arm].to_numpy(), bets.game.tolist()),
                            "by_stat": {s: (int(len(v)), round(float(v[arm].mean()), 4)) for s, v in bets.groupby("stat")}}
    for name, arm, base in (("a_minus_B0", "a", "B0"), ("b_minus_a", "b", "a")):
        out["paired_per_quote"][name] = S.cell((r[arm] - r[base]).to_numpy(), r.game.tolist())
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--seed", type=int, default=20261224)
    a = ap.parse_args()
    d = pd.read_pickle(a.cache)
    d = d[d.season == S.JUDGE].reset_index(drop=True)
    qp = HERE / "quotes.json.gz"
    if qp.exists():
        q = json.load(gzip.open(qp, "rt"))
    else:
        q = pull(d, Path(a.store), a.seed)
        with gzip.open(safe_out(qp), "wt") as f:
            json.dump(q, f)
    res = {"calls": q["calls"], "games_without_markets": q["games_without_markets"], "seed": q["seed"],
           **look(d, json.loads((HERE / "FIT.json").read_text()), q["quotes"])}
    safe_out(HERE / "MONEY.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
