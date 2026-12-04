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


def key_of(g: dict) -> tuple:
    h = {x.split(":")[1]: N.kalshi_code(x.split(":")[0]) for x in g["hdr"]}
    return g["date"], h["home"], h["away"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw/nba_props")
    ap.add_argument("--min-games", type=int, default=10)
    ap.add_argument("--before", default="2026-12-02")
    ap.add_argument("--anchor-id", type=int, default=0)
    a = ap.parse_args()
    raw = Path(a.raw)
    box = json.loads((raw / "box.json").read_text())   # ledger-read-ok: bounded JSON document / env file, not a ledger
    espn_keys = {key_of(g): gid for gid, g in box.items() if g.get("source") != AP.SOURCE and g["date"] < a.before}
    cache_root = raw.parent / "nba_apisports"
    client = AP.Client(AP.load_key(), AP.Budget(cache_root / "budget.json"))
    cache = AP.load_cache(cache_root)
    # The free plan serves older games by id (not by date). Walk ids downward from just under the first post-block game and keep the
    # ones ESPN also has: one /games?id call each, then one stat call per matched game.
    anchor = a.anchor_id or (min(int(r["api_id"]) for r in cache["games"].values() if r["et_date"] >= a.before) - 1)
    keys: dict = {}
    lookups, gid_try = 0, anchor
    while len(keys) < a.min_games and lookups < a.min_games * 3:
        lookups += 1
        if str(gid_try) in cache["games"]:                  # looked up and fetched by an earlier run: no second call
            gm, gid_try = {k: v for k, v in cache["games"][str(gid_try)].items() if k not in ("lines", "retrieved_utc")}, gid_try - 1
            k = (gm["et_date"], gm["home"], gm["away"])
            if k in espn_keys:
                keys[k] = espn_keys[k]
            continue
        try:
            resp = client.get("/games", {"id": gid_try}).get("response") or []
        except (AP.ApiSportsError, AP.BudgetExhausted) as e:
            print(f"stopped at id {gid_try}: {e}"); break
        gm = AP.parse_game(resp[0]) if resp else None
        gid_try -= 1
        if not gm or not gm["final"]:
            continue
        k = (gm["et_date"], gm["home"], gm["away"])
        if k in espn_keys:
            keys[k] = espn_keys[k]
            rec = cache["games"].setdefault(str(gm["api_id"]), {**gm, "lines": None, "retrieved_utc": None})
            if rec.get("lines") is None:
                rec["lines"] = AP.parse_stat_lines(client.get("/players/statistics", {"game": gm["api_id"]}).get("response") or [])
                rec["retrieved_utc"] = datetime.now(timezone.utc).isoformat()
                AP.save_cache(cache, cache_root)
    chosen = {gid: box[gid] for gid in keys.values()}
    if len(chosen) < a.min_games:
        print(f"only {len(chosen)} comparable games found in {lookups} lookups; need {a.min_games}"); return 2
    d0, d1 = min(k[0] for k in keys), max(k[0] for k in keys)
    rep = {"id_lookups": lookups, "anchor_id": anchor}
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
