"""W185.1 dress rehearsal: one night of 2025-26 end to end through the live code (hourly ``declare_resting`` each :39, then the morning-after
scorer), compared order by order with a separate replay at the same minute (``power.orders``). Saved data only, no network.
Needs pyarrow for the box scores. Usage, from the repo root:
  python3 12_EXPLORATORY/resting_forward_185/rehearsal.py <NBA_PROPS_W182_1/raw> <NBA_EVENTS/raw> [YYYY-MM-DD]"""
import gzip
import importlib.util
import json
import sys
import tempfile
import urllib.parse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(Path(__file__).resolve().parent)]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402


def script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def box_json(events: Path, names: dict, until: str) -> dict:
    """The season's played games up to ``until`` in the shape the server's box store has."""
    import pandas as pd
    s = pd.read_parquet(events / "schedule" / "schedule_2026.parquet")
    s = s[(s.season_type != "preseason") & (s.game_date.astype(str).str[:10] <= until)]
    b = pd.read_parquet(events / "player_box" / "player_box_2026.parquet")
    rows = {g: x for g, x in b.groupby("game_id")}
    keys = ["minutes", "points", "rebounds", "assists", "threePointFieldGoalsMade-threePointFieldGoalsAttempted"]
    out = {}
    for g in s.itertuples():
        if g.game_id not in rows:
            continue
        players = []
        for code, x in rows[g.game_id].groupby("team_tricode"):
            athletes = []
            for r in x.itertuples():
                a = str(r.minutes).split(":")
                mins = float(a[0] or 0) + (float(a[1]) / 60 if len(a) > 1 else 0.0) if a[0] else 0.0
                athletes.append({"athlete": {"displayName": names.get(int(r.person_id), f"{r.first_name} {r.family_name}")},
                                 "stats": [str(mins), str(r.points), str(r.rebounds_total), str(r.assists), f"{r.three_pointers_made}-0"]})
            players.append({"team": {"abbreviation": code}, "statistics": [{"keys": keys, "athletes": athletes}]})
        out[g.game_id] = {"date": str(g.game_date)[:10], "box": {"players": players},
                          "hdr": [f"{g.home_team_abbreviation}:home:{g.home_pts}", f"{g.away_team_abbreviation}:away:{g.away_pts}"]}
    return out


def main(raw: Path, events: Path, night: str) -> int:
    import power
    from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
    run, scorer = script("run_nba_engine_props_shadow"), script("resting_forward")

    every = [json.loads(gzip.decompress(f.read_bytes())) for f in sorted(raw.glob("g[0-9]*.json.gz"))]
    names = {m["player"]: m["name"] for g in every for m in g["markets"]}
    games = [g for g in every if g["date"][:10] == night and g.get("tip")]
    markets = {m["ticker"]: (g, m) for g in games for m in g["markets"]}
    tips = {(night, frozenset((g["event"][7:10], g["event"][10:13]))): datetime.fromtimestamp(g["tip"], timezone.utc) for g in games}
    box = box_json(events, names, night)
    before = {k: v for k, v in box.items() if v["date"] < night}

    def quoted(now):
        def lister(series):
            out = []
            for t, (g, m) in markets.items():
                seen = [c for c in m["candles"] if c[0] <= now.timestamp()]
                if t.split("-")[0] != series or not seen:
                    continue
                bid, ask = seen[-1][1], seen[-1][2]
                out.append({"ticker": t, "yes_sub_title": f"{m['name']}: {int(m['strike'] + .5)}+", "floor_strike": m["strike"],
                            "yes_bid_dollars": None if bid is None else str(bid), "yes_ask_dollars": None if ask is None else str(ask)})
            return True, out
        return lister

    def fetch(path):
        u = urllib.parse.urlparse(path)
        if u.path == "/markets/candlesticks":
            q = dict(urllib.parse.parse_qsl(u.query))
            lo, hi = int(q["start_ts"]), int(q["end_ts"])
            return {"markets": [{"market_ticker": t, "candlesticks": [
                {"end_period_ts": c[0], "price": {"high_dollars": None if c[4] is None else str(c[4])}}
                for c in markets[t][1]["candles"] if lo <= c[0] <= hi]} for t in q["market_tickers"].split(",")]}
        if u.path.startswith("/markets/"):
            m = markets[u.path.rsplit("/", 1)[-1]][1]
            return {"market": {"settlement_value_dollars": m["settle"], "result": m["result"]}}
        return None

    tmp = Path(tempfile.mkdtemp(dir=safe_out(Path(__file__).resolve().parent / "_tmp" / "x").parent))
    ledger, raw_dir = tmp / "ledger", tmp / "raw"
    raw_dir.mkdir()
    safe_out(raw_dir / "box.json").write_text(json.dumps(before))
    g0, pl = F.parse_box(before)
    fc = F.NBAEngineProps(g0, pl, tips)
    fc.forecast = lambda ticker, now: None          # the rule never reads our price
    first, last = min(tips.values()), max(tips.values())
    now = (first - timedelta(hours=8)).replace(minute=39, second=0, microsecond=0)
    totals = defaultdict(int)
    while now < last:
        got = run.declare_resting(fc=fc, pl=pl, list_markets=quoted(now), ledger_dir=ledger, run_id=f"rehearsal-{now:%H%M}", now=now,
                                  sha="rehearsal", clock=lambda n=now: n)
        for k, v in got.items():
            totals[k] += v
        now += timedelta(hours=1)
    safe_out(raw_dir / "box.json").write_text(json.dumps(box))             # the morning after: tonight's box scores are in
    safe_out(raw_dir / "tips.json").write_text("{}")
    morning = datetime.fromisoformat(night + "T12:00:00+00:00") + timedelta(days=1)
    counts = scorer.score(fetch=fetch, box=scorer.Box(raw_dir), ledger_dir=ledger, inj_dir=tmp / "none", now=morning)

    live = {r["ticker"]: r for r in scorer.rows(ledger / "fills.jsonl")}
    replay = {o["ticker"]: o for o in power.orders(raw) if o["date"] == night}
    print("ledger kept in", ledger)
    print("declare:", dict(totals))
    print("score:", counts)
    both = sorted(set(live) & set(replay))
    differ = [t for t in both if (live[t]["price"], live[t]["filled"], round(live[t]["worth"], 4)) !=
              (replay[t]["price"], replay[t]["filled"], round(replay[t]["worth"], 4))]
    print(f"orders: live {len(live)} replay {len(replay)} both {len(both)} differ {len(differ)}")
    print("only live:", sorted(set(live) - set(replay)))
    print("only replay:", sorted(set(replay) - set(live)))
    for t in differ:
        print("  differ", t, live[t]["price"], live[t]["filled"], live[t]["worth"], "| replay", replay[t])
    for name, x in (("live", live), ("replay", replay)):
        judged = [r for r in x.values() if r["stat"] in ("points", "threes")]
        print(f"{name}: judged orders {len(judged)} filled {sum(r['filled'] for r in judged)} dollars {sum(r['worth'] for r in judged):+.4f}")
    print("box mismatches:", [r["ticker"] for r in live.values() if r["box_mismatch"]])
    print("nights line:", json.dumps(scorer.rows(ledger / "nights.jsonl")[-1]["cells"]))
    o = next(r for r in scorer.rows(ledger / "orders.jsonl") if r["judged"])
    f = live[o["ticker"]]
    print("one order:", json.dumps({k: o[k] for k in ("player", "stat", "strike", "price", "yes_bid", "yes_ask", "place_ts", "cancel_ts")}),
          "->", json.dumps({k: f[k] for k in ("filled", "touched", "settle", "worth", "box_value")}))
    return 0 if set(live) == set(replay) and not differ else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "2026-03-29"))
