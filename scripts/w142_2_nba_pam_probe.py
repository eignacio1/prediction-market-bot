"""W142.2: NBA PAM / archive splits on REAL stored games: known share of leaves and peak RSS of a routing process, switches OFF vs ON.

Replays the last N games of a ``players_<season>.json`` store as if each were routed 3 h before tip (point in time: the provider sees only
games that started >= 4 h before that row), through the real default supply -> ``shadow_route.router_fields``, for the seven NBA series that
carry a PAM / archive cell. Props use the home team's top-minutes player (ticker built the way Kalshi builds it). One fresh interpreter per
(flags) so peaks do not bleed. Read-only: no ledger, no order, no network.
Usage: PYTHONPATH=src python3 scripts/w142_2_nba_pam_probe.py --store DIR [--games 40]
Peak RSS is resource.getrusage (bytes on macOS, KB on Linux: normalised to MB). Local numbers are NOT the box's: run the same command on the box.
"Known" = a leaf with no ``unknown`` component. These are EXPECTED rotations (recent minutes), not confirmed lineups."""
import argparse
import json
import os
import re
import resource
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

FLAGS = ("PM_FILTER_LEAVES", "PM_PAM_SPLITS", "PM_ARCHIVE_SPLITS")
GAME_SERIES = (("KXNBASPREAD", "NBA_SPREAD"), ("KXNBAGAME", "NBA_GAME"), ("KXNBATOTAL", "NBA_GAME_TOTAL"), ("KXNBATEAMTOTAL", "NBA_TEAM_TOTAL"))
PROP_SERIES = (("KXNBAPTS", "NBA_PLAYER_POINTS"), ("KXNBAREB", "NBA_PLAYER_REBOUNDS"), ("KXNBAAST", "NBA_PLAYER_ASSISTS"))
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def _mb(ru) -> float:
    return round(ru / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)


def _surname_token(name: str) -> str:
    from prediction_market_bot.decision_trees.nba_pam_inputs import _norm_surname
    return _norm_surname(name)


def replay_rows(store_dir: str, n: int):
    files = sorted(f for f in os.listdir(store_dir) if re.fullmatch(r"players_\d{4}\.json", f))
    raw = json.loads(open(os.path.join(store_dir, files[-1])).read())  # ledger-read-ok: probe reads one player box store, once
    games = sorted(raw["games"].values(), key=lambda g: g["start_time_utc"])[-n:]
    rows = []
    for g in games:
        start = datetime.fromisoformat(g["start_time_utc"].replace("Z", "+00:00"))
        teams = {r["team"]: r["home"] for r in g["rows"]}
        if len(teams) != 2:
            continue
        home = next(t for t, h in teams.items() if h)
        away = next(t for t in teams if t != home)
        et = start - timedelta(hours=5)
        ev_tail = f"-{et:%y}{MON[et.month - 1]}{et:%d}{away}{home}"
        ts = (start - timedelta(hours=3)).isoformat()
        base = {"sport": "NBA", "band": "T3", "ts_utc": ts, "horizon_hours_to_start": 3.0, "half_spread": 0.02, "p_yes": 0.5, "yes_bid": 0.48,
                "yes_ask": 0.52, "mid": 0.5}
        for ser, mt in GAME_SERIES:
            rows.append(dict(base, market_type=mt, event_ticker=ser + ev_tail, market_ticker=ser + ev_tail + "-1"))
        top = max((r for r in g["rows"] if r["team"] == home and not r["dnp"]), key=lambda r: r["minutes"], default=None)
        if top:
            tok = f"{home}{top['name'].strip()[:1].upper()}{_surname_token(top['name'])}7"
            for ser, mt in PROP_SERIES:
                rows.append(dict(base, market_type=mt, event_ticker=ser + ev_tail, market_ticker=f"{ser}{ev_tail}-{tok}-10"))
    return rows


def child(store_dir: str, n: int):
    os.environ["NBA_PLAYER_STORE"] = store_dir
    from prediction_market_bot.decision_trees.filter_supply import candidate_leaves, default_supply
    from prediction_market_bot.decision_trees.shadow_route import router_fields
    rows = replay_rows(store_dir, n)
    base = _mb(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    sup, per, row_all, row_any, nrows_with = default_supply(), {}, 0, 0, 0
    t0 = time.time()
    for r in rows:
        flt, note = sup.for_row(r)
        out = router_fields(r, r["market_ticker"].split("-", 1)[0], prev_mid=0.5, filters=flt, filters_note=note)["router"]
        fl = out.get("filter_leaves") or {}
        if fl:
            nrows_with += 1
            ks = [("unknown" not in str(v).replace(">", "|").split("|")) for v in fl.values()]
            row_all += all(ks)
            row_any += any(ks)
        for k, v in fl.items():
            a = per.setdefault(k, [0, 0])
            a[1] += 1
            a[0] += "unknown" not in str(v).replace(">", "|").split("|")
    el = time.time() - t0
    print(json.dumps({"rows": len(rows), "rows_with_leaves": nrows_with, "rows_all_known": row_all, "rows_any_known": row_any,
                      "per_filter_known_of_n": {k: v for k, v in sorted(per.items())}, "sec_per_row": round(el / max(len(rows), 1), 4),
                      "peak_rss_mb": _mb(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss), "rss_before_routing_mb": base}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", required=True)
    ap.add_argument("--games", type=int, default=40)
    ap.add_argument("--child", action="store_true")
    a = ap.parse_args()
    if a.child:
        return child(a.store, a.games)
    for on in (False, True):
        env = {k: v for k, v in os.environ.items() if k not in FLAGS}
        env.update({"PM_NHL_DEPTH": "off", "PM_CANDIDATE_ARMS": "on"})
        if on:
            env.update({k: "on" for k in FLAGS})
        p = subprocess.run([sys.executable, __file__, "--child", "--store", a.store, "--games", str(a.games)], env=env, capture_output=True, text=True)
        line = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
        print(json.dumps({"flags": "on" if on else "off", **(json.loads(line[-1]) if line else {"error": p.stderr[-400:]})}))


if __name__ == "__main__":
    main()
