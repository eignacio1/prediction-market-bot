"""The parts of the chain that only our own logs can time (parts 1-2 and 5). Time fields only: no price, pick, fill or result is read.

  python3.11 -B chain.py <PMBackup/files> <repo>/qualitative_data/archive_vendor/snapshots/live > chain.json

Order rows from 2026-12-17 on are not read (demo-book seal). Muse files give the publisher's own stamp and our first sight of it."""
import collections
import datetime as dt
import gzip
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

FILES, LIVE = Path(sys.argv[1]), Path(sys.argv[2])
ET = ZoneInfo("America/New_York")


def t(x):
    d = dt.datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    return (d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)).timestamp()


def q(values):
    v = sorted(x for x in values if x is not None and x >= 0)
    if not v:
        return {"n": 0, "p50_s": None, "p90_s": None}
    return {"n": len(v), "p50_s": round(v[len(v) // 2], 1), "p90_s": round(v[min(len(v) - 1, int(len(v) * 0.9))], 1)}


def rows(path):
    op = gzip.open if str(path).endswith(".gz") else open
    with op(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def muse(sport, pattern, stamps):
    """Publisher's stamp -> the first snapshot that carried it."""
    first = {}
    for f in sorted((LIVE / sport).glob(pattern)):
        for r in rows(f):
            for key, made in stamps(r):
                seen = t(r["snapshot_at_utc"])
                if made and (key not in first or seen < first[key][1]):
                    first[key] = (t(made), seen)
    return q(seen - made for made, seen in first.values())


out = {"reach_us": {
    "nhl|goalie confirmed": muse("nhl", "goalies-*.jsonl", lambda r: [((r["game_id"], s, m), m) for s, m in (r.get("confirmed_at_utc") or {}).items()]),
    "nfl|inactives announced": muse("nfl", "inactives-*.jsonl", lambda r: [((r["game_id"], r.get("announced_at_utc")), r.get("announced_at_utc"))]),
}}
nba = []
for r in rows(FILES / "exp_output/NBA_ENGINE_LIVE_V3/injury_snapshots.jsonl.copy.gz"):
    slot = dt.datetime.strptime(r["slot_et"], "%Y-%m-%d %H:%M").replace(tzinfo=ET)
    nba.append(t(r["captured_utc"]) - slot.timestamp())
out["reach_us"]["nba|injury report slot"] = q(nba)

lag, to_quote = [], []
for f in sorted((FILES / "data/shadow/nfl_inplay").glob("nfl_*.jsonl.copy.gz")):
    for r in rows(f):
        if r.get("source") == "kalshi" and r.get("wall_clock_source") == "provider":
            lag.append(r.get("feed_lag_s"))
            to_quote.append(r.get("state_to_quote_s"))
out["reach_us"]["nfl|play (in game)"] = q(lag)
out["state_to_quote"] = {"nfl": q(to_quote)}
nhl_quote = []
for f in sorted((FILES / "data/shadow/nhl_inplay").glob("*.jsonl.copy.gz")):
    for r in rows(f):
        v = r.get("state_to_quote_s")
        nhl_quote.append(None if v is None else abs(v))          # hockey takes the quote first: this is how old it is at the state
out["state_to_quote"]["nhl"] = q(nhl_quote)
out["reach_us"]["nhl|play (in game)"] = {"n": 0, "p50_s": None, "p90_s": None, "why": "no play wallclock in the hockey rows"}

order = collections.defaultdict(list)
for r in rows(FILES / "logs/arm_orders/orders.jsonl.copy.gz"):
    sub = r.get("submit_ts_utc")
    if not sub or sub[:10] >= "2026-12-17" or str(r.get("ts", ""))[:10] >= "2026-12-17":
        continue
    stamp = str(r.get("row_id", "")).split("|")[0].split("-")[-1]
    for fmt in ("%Y%m%dT%H%M%SZ", "%Y%m%dT%H%M"):
        try:
            made = dt.datetime.strptime(stamp, fmt).replace(tzinfo=dt.timezone.utc).timestamp()
        except ValueError:
            continue
        order[str(r.get("sport")).lower()].append(t(r["ts"]) - made)
        break
out["answer_to_order"] = {s: q(v) for s, v in sorted(order.items())}
print(json.dumps(out, indent=1))
