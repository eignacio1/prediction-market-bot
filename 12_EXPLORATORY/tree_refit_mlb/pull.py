"""W173.3 pull: market lists, a month-even game draw, hourly candles. One request a second; appends as it goes, so a rerun resumes.
usage: python pull.py <raw_dir>   (raw stays out of git). Stops at CAP calls."""
import json
import random
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

B = "https://api.elections.kalshi.com/trade-api/v2"
CAP, SEED, PER_STRATUM = 3600, 1733, 73
SERIES = ("KXMLBGAME", "KXMLBTOTAL", "KXMLBSPREAD", "KXMLBTEAMTOTAL")
MON = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
EV = re.compile(r"-26([A-Z]{3})(\d\d)(\d\d)(\d\d)([A-Z]+?)(G\d)?$")
RAW = Path(sys.argv[1])
RAW.mkdir(parents=True, exist_ok=True)
calls_file = RAW / "calls.txt"
calls = int(calls_file.read_text()) if calls_file.exists() else 0
gap, slow_until = 1.0, 0.0


def get(url):
    global calls, gap, slow_until
    for attempt in range(8):
        if calls >= CAP:
            raise SystemExit(f"call cap {CAP} reached")
        time.sleep(gap * (2 if time.time() < slow_until else 1))
        calls += 1
        safe_out(calls_file).write_text(str(calls))
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(5)
                slow_until = time.time() + 60
            elif e.code == 404:
                return {"error": 404}
            else:
                time.sleep(5)
        except Exception:
            time.sleep(5)
    return {"error": "gave up"}


def parse(event):
    """(start datetime UTC, team string, G suffix) from an event ticker; Eastern is UTC-4 all regular season."""
    m = EV.search(event)
    if not m:
        return None
    mon, dd, hh, mi, teams, g = m.groups()
    et = datetime(2026, MON[mon], int(dd), int(hh), int(mi), tzinfo=timezone.utc)
    return et + timedelta(hours=4), teams, g


def listing(series):
    f = RAW / f"markets_{series}.json"
    if f.exists():
        return json.loads(f.read_text())
    out, cur = [], ""
    while True:
        d = get(f"{B}/historical/markets?series_ticker={series}&limit=1000&cursor={cur}")
        ms = d.get("markets", [])
        out += [{k: m.get(k) for k in ("ticker", "event_ticker", "floor_strike", "result", "volume_fp")} for m in ms]
        cur = d.get("cursor")
        oldest = min((p[0] for p in (parse(m["event_ticker"]) for m in ms) if p), default=None)
        if not cur or not ms or (oldest and oldest < datetime(2026, 3, 20, tzinfo=timezone.utc)):
            break
    safe_out(f).write_text(json.dumps(out))
    return out


# Kalshi team code -> Statcast code, where they differ
ALIAS = {"ARI": "AZ", "OAK": "ATH", "CHW": "CWS", "KCR": "KC", "SDP": "SD", "SFG": "SF", "TBR": "TB", "WSN": "WSH"}


def split_teams(s, codes):
    for i in (2, 3):
        a, h = s[:i], s[i:]
        if ALIAS.get(a, a) in codes and ALIAS.get(h, h) in codes:
            return a, h
    return None


def pick(mk, away, home):
    """The eight fixed-strike contracts of one game, as (kind, ticker, result); None for a missing one."""
    def one(series, cond):
        return next(((m["ticker"], m["result"]) for m in mk.get(series, []) if cond(m)), None)
    tail = lambda m: m["ticker"].rsplit("-", 1)[1]
    out = [("winner", one("KXMLBGAME", lambda m: tail(m) == home))]
    out += [(f"total_{k}", one("KXMLBTOTAL", lambda m: m["floor_strike"] == k - 0.5)) for k in (8, 9, 10)]
    for side, code in (("home", home), ("away", away)):
        is_team = lambda m, c=code: re.fullmatch(c + r"\d+", tail(m)) is not None
        out.append((f"team_{side}", one("KXMLBTEAMTOTAL", lambda m: is_team(m) and m["floor_strike"] == 3.5)))
        out.append((f"spread_{side}", one("KXMLBSPREAD", lambda m: is_team(m) and m["floor_strike"] == 1.5)))
    return [(k, v[0], v[1]) for k, v in out if v]


def extra():
    """Amendment 1: 600 judge games outside the main draw, two contracts each, own cap of 1,200 calls."""
    global calls, calls_file, CAP
    calls_file = RAW / "calls_extra.txt"
    calls, CAP = (int(calls_file.read_text()) if calls_file.exists() else 0), 1200
    order = json.loads((RAW / "games.json").read_text())["order"]
    n, pool = defaultdict(int), []
    for x in order:
        k = max(int(x["date"][5:7]), 4)
        if n[k] < PER_STRATUM:
            n[k] += 1
        elif x["date"] > "2026-07-15" and not re.search(r"G\d$", x["suffix"]):
            pool.append(x)
    pool.sort(key=lambda x: x["game_pk"])
    draw = random.Random(SEED).sample(pool, min(600, len(pool)))
    safe_out(RAW / "extra_games.json").write_text(json.dumps([x["game_pk"] for x in draw]))
    print("pool", len(pool), "drawn", len(draw), flush=True)
    out = RAW / "candles_extra.jsonl"
    done = {json.loads(l)["ticker"] for l in out.open()} if out.exists() else set()
    for i, x in enumerate(draw):
        for kind, t, _res in x["contracts"]:
            if kind in ("winner", "total_9") and t not in done:
                pull_one(x, t, out)
        if i % 50 == 49:
            print("extra games", i + 1, "calls", calls, flush=True)
    print("done extra calls", calls)


def pull_one(x, t, out):
    d = get(f"{B}/historical/markets/{t}/candlesticks?start_ts={x['start'] - 28 * 3600}&end_ts={x['start']}&period_interval=60")
    if "candlesticks" not in d:
        print("no candles", t, d, flush=True)
        return
    cs = [[c["end_period_ts"], c["yes_bid"].get("close"), c["yes_ask"].get("close"), c.get("volume")] for c in d["candlesticks"]]
    with safe_out(out).open("a") as fh:
        fh.write(json.dumps({"ticker": t, "c": cs}) + "\n")


def main():
    lists = {s: listing(s) for s in SERIES}
    ev = defaultdict(lambda: defaultdict(list))
    for s, ms in lists.items():
        for m in ms:
            ev[m["event_ticker"].split("-", 1)[1]][s].append(m)
    g = pd.read_parquet(Path.home() / "mlb_store/tables/games.parquet")
    g = g[g.game_date >= "2026-01-01"]
    codes = set(g.home_team)
    bykey = defaultdict(list)
    for r in g.sort_values("game_pk").itertuples():
        bykey[(r.game_date.date(), r.away_team, r.home_team)].append(int(r.game_pk))
    games, dropped = [], defaultdict(int)
    slots = defaultdict(list)
    for suffix, mk in ev.items():
        p = parse("-" + suffix)
        if not p:
            dropped["unparsed_ticker"] += 1
            continue
        start, teams, dh = p
        sp = split_teams(teams, codes)
        day = (start - timedelta(hours=4)).date()
        if not sp:
            dropped["unknown_teams"] += 1
            continue
        key = (day, ALIAS.get(sp[0], sp[0]), ALIAS.get(sp[1], sp[1]))
        if key in bykey:
            slots[key].append((dh or "", start, suffix, sp))
    for key, lst in slots.items():
        pks = bykey[key]
        for dh, start, suffix, sp in lst:
            if len(pks) == 1 and len(lst) == 1:
                pk = pks[0]
            elif len(pks) == 2 and dh in ("G1", "G2"):
                pk = pks[int(dh[1]) - 1]
            else:
                dropped["ambiguous_game"] += 1
                continue
            games.append({"game_pk": pk, "date": str(key[0]), "start": int(start.timestamp()), "suffix": suffix,
                          "contracts": pick(ev[suffix], *sp)})
    stratum = lambda d: max(int(d[5:7]), 4)
    by = defaultdict(list)
    for x in sorted(games, key=lambda x: x["game_pk"]):
        by[stratum(x["date"])].append(x)
    rng = random.Random(SEED)
    for k in sorted(by):
        rng.shuffle(by[k])
    order = [by[k][i] for i in range(max(map(len, by.values()))) for k in sorted(by) if i < len(by[k])]
    safe_out(RAW / "games.json").write_text(json.dumps({"matched": len(games), "store": len(g), "dropped": dropped, "order": order}))
    print("matched", len(games), "of", len(g), dict(dropped), "listing calls", calls, flush=True)
    out = RAW / "candles.jsonl"
    done = {json.loads(l)["ticker"] for l in out.open()} if out.exists() else set()
    n = defaultdict(int)
    for x in order:
        k = stratum(x["date"])
        if n[k] >= PER_STRATUM:
            continue
        need = [c for c in x["contracts"] if c[1] not in done]
        if calls + len(need) > CAP:
            break
        n[k] += 1
        for _, t, _res in need:
            pull_one(x, t, out)
        if sum(n.values()) % 25 == 0:
            print("games", sum(n.values()), "calls", calls, flush=True)
    print("done games", dict(n), "calls", calls)


if __name__ == "__main__":
    extra() if sys.argv[2:] == ["extra"] else main()
