"""W141.1: peak RSS of a routing process with the three logging switches OFF vs ON.

One fresh interpreter per (sport, flags) so peaks do not bleed into each other. Each child builds the real default supply, routes N real
game rows through shadow_route.router_fields exactly as the shadow writers do, and prints its peak RSS. Read-only: no ledger written, no order.
Usage: PYTHONPATH=src python3 scripts/w141_1_rss_probe.py [--sports NHL NBA] [--games 30] [--nhl-store DIR]
Peak RSS comes from resource.getrusage (bytes on macOS, KB on Linux: normalised to MB). Local numbers are NOT the box's: run it on the box
(same command) before reading any budget. NHL needs the compiled event store (NHL_EVENT_STORE); NBA needs nothing but the repo."""
import argparse
import json
import os
import resource
import subprocess
import sys

FLAGS = ("PM_FILTER_LEAVES", "PM_PAM_SPLITS", "PM_ARCHIVE_SPLITS")


def _mb(ru) -> float:
    return round(ru / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)


def _nhl_rows(store: str, n: int):
    import pandas as pd
    mons = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
    g = pd.read_parquet(f"{store}/games_2026.parquet", columns=["game_id", "game_type", "start_time_utc", "game_date_et", "home", "away"])  # ledger-read-ok: one season's games table, 6 columns, hand-run probe
    g = g[g["game_type"] == 2].sort_values("start_time_utc").tail(n)
    rows = []
    for r in g.itertuples():
        y, m, d = str(r.game_date_et)[:10].split("-")
        ev = f"KXNHLTOTAL-{y[2:]}{mons[int(m) - 1]}{d}{r.away}{r.home}"
        ts = (pd.Timestamp(r.start_time_utc) - pd.Timedelta(hours=3)).isoformat()
        rows.append({"sport": "NHL", "market_type": "NHL_GAME_TOTAL", "band": "T3", "event_ticker": ev, "market_ticker": ev + "-6", "yes_bid": 0.48,
                     "yes_ask": 0.52, "mid": 0.5, "ts_utc": ts, "horizon_hours_to_start": 3.0, "half_spread": 0.02, "p_yes": 0.5})
    return rows


def _nba_rows(n: int):
    rows = []
    for i in range(n):
        for ser, mt in (("KXNBATOTAL", "NBA_GAME_TOTAL"), ("KXNBASPREAD", "NBA_SPREAD"), ("KXNBAPTS", "NBA_PLAYER_POINTS")):
            ev = f"{ser}-26DEC{5 + i % 20:02d}NYKBOS"
            rows.append({"sport": "NBA", "market_type": mt, "band": "T2", "event_ticker": ev, "market_ticker": ev + "-1", "yes_bid": 0.48,
                         "yes_ask": 0.52, "mid": 0.5, "ts_utc": f"2026-12-{5 + i % 20:02d}T18:00:00+00:00", "horizon_hours_to_start": 4.0,
                         "half_spread": 0.02, "p_yes": 0.5})
    return rows


def child(sport: str, n: int, store: str):
    from prediction_market_bot.decision_trees.filter_supply import default_supply
    from prediction_market_bot.decision_trees.shadow_route import router_fields
    rows = _nhl_rows(store, n) if sport == "NHL" else _nba_rows(n)
    base = _mb(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    sup, n_leaves, n_known = default_supply(), 0, 0
    for r in rows:
        flt, note = sup.for_row(r)
        out = router_fields(r, r["market_ticker"].split("-", 1)[0], prev_mid=0.5, filters=flt, filters_note=note)["router"]
        fl = out.get("filter_leaves") or {}
        n_leaves += len(fl)
        n_known += sum(1 for v in fl.values() if "unknown" not in str(v).replace(">", "|").split("|"))
    print(json.dumps({"sport": sport, "rows": len(rows), "peak_rss_mb": _mb(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
                      "rss_before_routing_mb": base, "leaf_values": n_leaves, "leaf_values_known": n_known}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sports", nargs="*", default=["NHL", "NBA"])
    ap.add_argument("--games", type=int, default=30)
    ap.add_argument("--nhl-store", default=os.environ.get("NHL_EVENT_STORE", ""))
    ap.add_argument("--child", default=None)
    a = ap.parse_args()
    if a.child:
        return child(a.child, a.games, a.nhl_store)
    res = []
    for sport in a.sports:
        for on in (False, True):
            env = {k: v for k, v in os.environ.items() if k not in FLAGS}
            env.update({"PM_NHL_DEPTH": "off", "PM_CANDIDATE_ARMS": "on"})
            if on:
                env.update({k: "on" for k in FLAGS})
            if a.nhl_store:
                env["NHL_EVENT_STORE"] = a.nhl_store
            p = subprocess.run([sys.executable, __file__, "--child", sport, "--games", str(a.games), "--nhl-store", a.nhl_store],
                                env=env, capture_output=True, text=True)
            line = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
            res.append({"flags": "on" if on else "off", **(json.loads(line[-1]) if line else {"error": p.stderr[-300:]})})
    for r in res:
        print(json.dumps(r))


if __name__ == "__main__":
    main()
