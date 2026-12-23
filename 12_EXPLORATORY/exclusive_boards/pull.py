"""W174.3 pull: lists (exclusivity), seeded board draw, hourly candles and pre-start prints. Resumable, 1 req/s.

Usage: pull.py lists | boards. Raw responses stay in cache/ (not committed). Public data, no login.
"""
import csv
import json
import random
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

BASE = "https://api.elections.kalshi.com/trade-api/v2"
CACHE = HERE / "cache"
CAP, GAP, SEED, PER_SPORT = 3520, 1.0, 1743, 70  # 3,600 less the live season-board snapshot
CUT = datetime(2026, 11, 1, tzinfo=timezone.utc)
SERIES = {"NFL": "KXNFLFIRSTTD", "NHL": "KXNHLFIRSTGOAL"}
# Kalshi ticker code -> league code where they differ
ALIAS = {"NFL": {"LAR": "LA", "JAC": "JAX", "WSH": "WAS"}, "NHL": {"LA": "LAK", "NJ": "NJD", "SJ": "SJS", "TB": "TBL"}}
_state = {"last": 0.0, "slow_until": 0.0, "calls": None}


def calls():
    if _state["calls"] is None:
        p = CACHE / "calls.log"
        _state["calls"] = sum(1 for _ in open(p)) if p.exists() else 0
    return _state["calls"]


def get(path):
    for attempt in range(6):
        if calls() >= CAP:
            raise SystemExit(f"call cap {CAP} reached")
        gap = GAP * 2 if time.time() < _state["slow_until"] else GAP
        time.sleep(max(0.0, _state["last"] + gap - time.time()))
        _state["last"] = time.time()
        _state["calls"] += 1
        with open(safe_out(CACHE / "calls.log"), "a") as f:
            f.write(path + "\n")
        try:
            req = urllib.request.Request(BASE + path, headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(5)
                _state["slow_until"] = time.time() + 60
                continue
            if e.code < 500:
                raise
            time.sleep(3)
        except (urllib.error.URLError, TimeoutError):
            time.sleep(3)
    raise SystemExit("six failures: " + path)


def cached(name, fn):
    p = CACHE / name
    if p.exists():
        return json.loads(p.read_text())
    d = fn()
    safe_out(p).write_text(json.dumps(d))
    return d


def ts(s):
    s = s.replace("Z", "+00:00")
    if "." in s:  # pad fractional seconds for Python 3.9
        a, b = s.split(".")
        frac, tz = b.split("+")
        s = f"{a}.{frac[:6]:0<6}+{tz}"
    return int(datetime.fromisoformat(s).timestamp())


def markets(series):
    """Every historical market of a series, trimmed to the fields used."""
    def fetch():
        out, cur = [], ""
        while True:
            d = get(f"/historical/markets?series_ticker={series}&limit=1000" + (f"&cursor={cur}" if cur else ""))
            out += [{k: m.get(k) for k in ("ticker", "event_ticker", "result", "settlement_value_dollars",
                                           "yes_sub_title", "rules_primary", "open_time")} for m in d["markets"]]
            cur = d.get("cursor")
            if not cur or not d["markets"]:
                return out
    return cached(f"markets_{series}.json", fetch)


def starts(sport):
    """{(ET date, away, home): start epoch} from the league schedules on disk."""
    out = {}
    if sport == "NFL":
        with open(CACHE / "games.csv") as f:
            for g in csv.DictReader(f):
                if g["gameday"] >= "2025-01-01" and g["gametime"]:
                    t = datetime.fromisoformat(f"{g['gameday']}T{g['gametime']}").replace(tzinfo=ZoneInfo("America/New_York"))
                    out[(g["gameday"], g["away_team"], g["home_team"])] = int(t.timestamp())
    else:
        root = next(p for p in HERE.parents if (p / ".git").exists())
        for base in (root, root.parent.parent / "Prediction Markets"):  # the event store is untracked
            p = base / "exp_output/NHL_EVENTS/schedule_games.json"
            if p.exists():
                for g in json.loads(p.read_text()):
                    out[(g["game_date_et"], g["away"], g["home"])] = ts(g["start_time_utc"])
                break
    return out


def start_of(sport, event, table):
    """Start epoch for KX...-26NOV03WPGMTL, or None."""
    code = event.split("-", 1)[1]
    day = datetime.strptime(code[:7], "%y%b%d")
    teams = code[7:]
    al = ALIAS[sport]
    for i in (2, 3, 4):
        a, h = teams[:i], teams[i:]
        k = (day.strftime("%Y-%m-%d"), al.get(a, a), al.get(h, h))
        if k in table:
            return table[k]
    return None


def boards(sport):
    """{event: (markets, start)} for finished boards that started before the cut."""
    by = defaultdict(list)
    for m in markets(SERIES[sport]):
        by[m["event_ticker"]].append(m)
    table, out, dropped = starts(sport), {}, Counter()
    for ev, ms in sorted(by.items()):
        if any(m["result"] not in ("yes", "no", "scalar") for m in ms):
            dropped["unsettled"] += 1
            continue
        s = start_of(sport, ev, table)
        if s is None:
            dropped["no start"] += 1
        elif s >= CUT.timestamp():
            dropped["on or after 2026-11-01"] += 1
        else:
            out[ev] = (ms, s)
    return out, dropped


def draw():
    """Seeded order: 70 a sport, evenly by month, random inside month, sports and months alternating."""
    orders = {}
    for sport in SERIES:
        rng = random.Random(f"{SEED}-{sport}")
        bs, _ = boards(sport)
        months = defaultdict(list)
        for ev, (_, s) in bs.items():
            months[datetime.fromtimestamp(s, timezone.utc).strftime("%Y-%m")].append(ev)
        for k in sorted(months):
            rng.shuffle(months[k])
        keys = sorted(months)
        rng.shuffle(keys)
        picked = []
        while len(picked) < PER_SPORT and any(months.values()):
            for k in keys:
                if months[k] and len(picked) < PER_SPORT:
                    picked.append(months[k].pop())
        halves = ["fit", "judge"] * (len(picked) // 2 + 1)
        rng.shuffle(halves)
        orders[sport] = [(sport, ev, halves[i]) for i, ev in enumerate(picked)]
    return [x for pair in zip(orders["NHL"], orders["NFL"]) for x in pair]


def pull_board(sport, ev, ms, start):
    out = {}
    for m in ms:
        t = m["ticker"]
        d = cached(f"c/{t}.json", lambda: get(
            f"/historical/markets/{t}/candlesticks?start_ts={start - 86400}&end_ts={start}&period_interval=60"))
        cs = [[c["end_period_ts"], c["yes_bid"].get("close"), c["yes_ask"].get("close"), float(c.get("volume") or 0)]
              for c in d.get("candlesticks", [])]
        trades = []
        if any(c[3] > 0 for c in cs):  # no pre-game volume -> no prints to fetch
            def fetch(t=t):
                got, cur = [], ""
                while True:
                    r = get(f"/historical/trades?ticker={t}&limit=1000&max_ts={start}" + (f"&cursor={cur}" if cur else ""))
                    got += r["trades"]
                    cur = r.get("cursor")
                    if not cur or not r["trades"]:
                        return got
            trades = cached(f"t/{t}.json", fetch)
        out[t] = {"c": cs, "t": trades}
    return out


def main(mode):
    if mode == "lists":
        for sport in SERIES:
            bs, dropped = boards(sport)
            print(sport, "boards", len(bs), "dropped", dict(dropped), flush=True)
        return
    all_b = {s: boards(s)[0] for s in SERIES}
    for n, (sport, ev, half) in enumerate(draw()):
        ms, start = all_b[sport][ev]
        p = CACHE / f"b/{ev}.json"
        if p.exists():
            continue
        data = pull_board(sport, ev, ms, start)
        safe_out(p).write_text(json.dumps({"sport": sport, "event": ev, "half": half, "start": start, "order": n,
                                           "lines": data}))
        print(n, ev, half, len(ms), "calls", calls(), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
