#!/usr/bin/env python3
"""W141.7 equality proof: API-NBA vs the ESPN box scores already in box.json (SW-10 D5, GG-2036). Read-only on every store.

Takes >= --min-games completed games from before --before (default 2026-12-02, the first missed slate), fetches the same games from
API-NBA (budgeted: 1 call per UTC date + 1 per game, cached for the later backfill), and compares what the engine reads: per player
minutes, points, rebounds, assists, threes, as parse_box() sees them on both sides. Prints a markdown report: games, players
matched, mismatches by field, players present on one side only, game-mapping misses. Exit 0 = every field equal; 1 = any mismatch.

usage: nba_apisports_equality_proof.py [--raw data/raw/nba_props] [--min-games 10] [--before 2026-12-02]
"""
from __future__ import annotations
import argparse, collections, json, sys
from datetime import datetime, timezone, date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from prediction_market_bot.c1_signal_ingestion import nba_apisports as AP
from prediction_market_bot.c1_signal_ingestion import nba_ingest as N
from prediction_market_bot.pregame_shadow.nba_engine_props_forecaster import parse_box

FIELDS = ("min", "points", "rebounds", "assists", "threes")


def pick(box: dict, before: str, n: int) -> dict:
    by_date = collections.defaultdict(list)
    for gid, g in box.items():
        if g.get("source") != AP.SOURCE and g["date"] < before:
            by_date[g["date"]].append(gid)
    chosen: dict = {}
    for d in sorted(by_date, reverse=True):          # newest dates first: fewest listing calls
        for gid in by_date[d]:
            chosen[gid] = box[gid]
        if len(chosen) >= n:
            break
    return chosen


def key_of(g: dict) -> tuple:
    h = {x.split(":")[1]: N.kalshi_code(x.split(":")[0]) for x in g["hdr"]}
    return g["date"], h["home"], h["away"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw/nba_props")
    ap.add_argument("--min-games", type=int, default=10)
    ap.add_argument("--before", default="2026-12-02")
    a = ap.parse_args()
    raw = Path(a.raw)
    box = json.loads((raw / "box.json").read_text())   # ledger-read-ok: bounded JSON document / env file, not a ledger
    chosen = pick(box, a.before, a.min_games)
    if len(chosen) < a.min_games:
        print(f"only {len(chosen)} ESPN games before {a.before}; need {a.min_games}"); return 2
    keys = {key_of(g): gid for gid, g in chosen.items()}
    d0, d1 = date.fromisoformat(min(k[0] for k in keys)), date.fromisoformat(max(k[0] for k in keys))
    cache_root = raw.parent / "nba_apisports"
    client = AP.Client(AP.load_key(), AP.Budget(cache_root / "budget.json"))
    now = datetime.now(timezone.utc)
    rep = AP.sync_cache(client, now, d0, d1, skip=lambda r: (r["et_date"], r["home"], r["away"]) not in keys, root=cache_root, max_games=len(keys) + 2)
    cache = AP.load_cache(cache_root)
    api_by_key = {(r["et_date"], r["home"], r["away"]): r for r in cache["games"].values() if r.get("lines") is not None}
    idx = AP.index_from_box(box)
    miss_map = [k for k in keys if k not in api_by_key]
    mism, only_espn, only_api, matched, games_ok = collections.Counter(), [], [], 0, 0
    examples: dict = collections.defaultdict(list)
    name_diffs = []
    for k, gid in sorted(keys.items()):
        r = api_by_key.get(k)
        if r is None:
            continue
        games_ok += 1
        e_games, e_pl = parse_box({gid: chosen[gid]})
        entry = AP.box_entry(r, AP.to_espn_summary(r, r["lines"], idx), r["retrieved_utc"])
        a_games, a_pl = parse_box({"x": entry})
        e = {kk: v[0][1] for kk, v in e_pl.items()}
        p = {kk: v[0][1] for kk, v in a_pl.items()}
        for kk in sorted(set(e) | set(p)):
            if kk not in p:
                only_espn.append((k, kk)); continue
            if kk not in e:
                only_api.append((k, kk)); continue
            matched += 1
            for f in FIELDS:
                if abs(e[kk][f] - p[kk][f]) > 1e-9:
                    mism[f] += 1
                    if len(examples[f]) < 6:
                        examples[f].append((k, kk[1], e[kk][f], p[kk][f]))
        if e_games[gid]["pts"] != a_games["x"]["pts"]:
            mism["team_points"] += 1
            examples["team_points"].append((k, e_games[gid]["pts"], a_games["x"]["pts"]))
    print(f"# W141.7 equality proof, {datetime.now(timezone.utc):%Y-%m-%d %H:%MZ}")
    print(f"games chosen {len(keys)} ({d0}..{d1}); mapped to an API game {games_ok}; unmapped {len(miss_map)} {miss_map}")
    print(f"sync: {rep}; budget used today: {client.budget.used()}")
    print(f"players matched by (team, name): {matched}; only in ESPN {len(only_espn)}; only in API {len(only_api)}")
    print("\n| field | players compared | mismatches |\n|---|---|---|")
    for f in FIELDS + ("team_points",):
        print(f"| {f} | {matched if f != 'team_points' else games_ok} | {mism[f]} |")
    for f, ex in examples.items():
        print(f"\nmismatch examples [{f}] (game, player, espn, api): {ex}")
    print(f"\nonly in ESPN (first 15): {only_espn[:15]}\nonly in API (first 15): {only_api[:15]}")
    ok = games_ok == len(keys) and not only_espn and not only_api and not sum(mism.values())
    print(f"\nVERDICT: {'EQUAL on every compared field' if ok else 'NOT EQUAL -- see above; do not flip PM_NBA_BOX_SOURCE'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
