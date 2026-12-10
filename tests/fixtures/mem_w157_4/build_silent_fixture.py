"""W157.4 (B-149, GG-2060): a box-sized repo tree for silent_arms, built deterministically from synthetic values. Not a test (pytest does not collect it).

    python tests/fixtures/mem_w157_4/build_silent_fixture.py <outdir> [box|small]

SPEC is versioned, the data is not. Sizes are ESTIMATES, not box reads (the 12-08 state_sizes_read lists only non-ledger files >= 3 MB and has no
MLB / NFL schedule cache or ledger sizes): MLB games cache 12 seasons x 2,430 rows x 60 columns, NFL schedule 26 seasons x 285 x 48 columns,
NBA ESPN stores 1,300 games a season, ledgers 4-30 MB so the 1 MB and 12 MB tail reads are real tails. ``small`` is for the unit tests.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
NOW = datetime(2026, 12, 9, 20, 0, tzinfo=timezone.utc)
SPECS = {
    "box": dict(mlb_seasons=12, nfl_seasons=26, nba_games=1300, nhl_games=1400, ledger_mb=6, audit_mb=30, orders_mb=24),
    "small": dict(mlb_seasons=2, nfl_seasons=3, nba_games=120, nhl_games=120, ledger_mb=1.5, audit_mb=14, orders_mb=2),
}


def _filler(n: int, cols: int, rng) -> dict:
    out = {}
    for i in range(cols):
        out[f"f{i}"] = rng.normal(size=n) if i % 3 else np.array([f"x{j % 977}" for j in range(n)], dtype=object)
    return out


def _fill_file(p: Path, mb: float, row_fn) -> None:
    """Write rows to reach ``mb`` megabytes; the last 300 rows carry recent timestamps (row_fn(i, recent))."""
    p.parent.mkdir(parents=True, exist_ok=True)
    target = int(mb * 1e6)
    first = row_fn(0, False)
    n = max(400, target // len(first))
    with open(p, "w") as fh:
        for i in range(n):
            fh.write(row_fn(i, i >= n - 300))


def build(out: Path, spec: str = "box", link_deploy: bool = True) -> Path:
    S = SPECS[spec]
    out = Path(out)
    rng = np.random.default_rng(157)
    ex = out / "exp_output"
    # MLB games cache (current season in games_current, as the box)
    n = 2430 * S["mlb_seasons"]
    seasons = np.repeat(np.arange(2027 - S["mlb_seasons"], 2027), 2430)
    start = pd.Timestamp("2015-04-01 17:05", tz="UTC") + pd.to_timedelta(np.arange(n) * 3.1, unit="h")
    g = pd.DataFrame({"season": seasons, "game_type": np.where(np.arange(n) % 40 == 0, "S", "R"),
                      "status": np.where(np.arange(n) % 90 == 0, "Postponed", "Final"),
                      "start_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"), **_filler(n, 56, rng)})
    d = ex / "MLB_GAME" / "cache_w47"
    d.mkdir(parents=True)
    g.to_parquet(d / "games.parquet", index=False)
    cur = g[g.season == 2026].copy()
    cur.to_parquet(d / "games_current.parquet", index=False)
    # NFL schedule
    m = 285 * S["nfl_seasons"]
    days = pd.Timestamp("2000-09-03") + pd.to_timedelta(np.arange(m) // 16 * 7 + (np.arange(m) % 3), unit="D")
    nfl = pd.DataFrame({"gameday": days.strftime("%Y-%m-%d"), "gametime": np.where(np.arange(m) % 7 == 0, None, "13:00"),
                        **_filler(m, 46, rng)})
    d = ex / "NFL" / "cache_w47"
    d.mkdir(parents=True)
    nfl.to_parquet(d / "schedule_extended.parquet", index=False)
    # NBA: ESPN store for the runner (games_{season}.json) + the event-store schedule
    for season, off in ((2026, -300), (2027, 0)):
        games = {}
        for i in range(S["nba_games"]):
            t = NOW + timedelta(days=off, hours=3 * i / 4)
            games[f"g{season}{i}"] = {"id": f"g{season}{i}", "season_type": 2 if i % 60 else 1, "start_time_utc": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                      **{f"k{j}": "v" * 30 for j in range(24)}}
        (out / "data" / "raw" / "nba").mkdir(parents=True, exist_ok=True)
        (out / "data" / "raw" / "nba" / f"games_{season}.json").write_text(json.dumps({"season": season, "dates": {}, "games": games}))
    k = S["nba_games"]
    tips = pd.Timestamp(NOW) - pd.to_timedelta(np.arange(k)[::-1] * 0.7, unit="h")
    es = pd.DataFrame({"date": tips.strftime("%Y-%m-%dT%H:%MZ"), "season_type": 2,
                       "status_type_name": np.where(np.arange(k) % 50 == 0, "STATUS_POSTPONED", "STATUS_FINAL"), **_filler(k, 30, rng)})
    d = ex / "NBA_EVENTS" / "raw" / "espn_schedule"
    d.mkdir(parents=True)
    es.to_parquet(d / "espn_schedule_2027.parquet", index=False)
    # NHL schedule
    nd = out / "data" / "raw" / "nhl" / "schedule"
    nd.mkdir(parents=True)
    for s_ in (2026, 2025):
        gl = [{"id": i, "start_time_utc": (NOW - timedelta(days=(0 if s_ == 2026 else 365)) + timedelta(hours=0.6 * (i - S["nhl_games"] // 2))).strftime("%Y-%m-%dT%H:%M:%SZ"),
               **{f"k{j}": "v" * 24 for j in range(14)}} for i in range(S["nhl_games"])]
        (nd / f"{s_}.json").write_text(json.dumps({"games": gl}))

    def ts(i, recent):
        return (NOW - timedelta(minutes=(300 - i % 300) if recent else 90000 - i % 80000)).strftime("%Y-%m-%dT%H:%M:%SZ")

    def shadow_row(i, recent):
        return json.dumps({"ts_utc": ts(i, recent), "ticker": f"KXT-{i % 500}", "p": 0.5, **{f"c{j}": 0.123456 for j in range(30)}}) + "\n"

    for sport, cells in (("MLB", ("MLB_MONEYLINE", "MLB_RUN_LINE", "MLB_GAME_TOTAL", "MLB_TEAM_TOTAL")), ("NFL", ("NFL_MONEYLINE", "NFL_SPREAD", "NFL_GAME_TOTAL", "NFL_TEAM_TOTAL")),
                         ("NBA", ("NBA_MONEYLINE", "NBA_SPREAD", "NBA_GAME_TOTAL", "NBA_TEAM_TOTAL", "NBA_NBA_PLAYER_POINTS_X"))):
        for c in cells:
            for band in ("T1", "T2", "T3"):
                _fill_file(ex / "PREGAME_SHADOW" / f"{c if sport != 'NBA' or 'POINTS' in c else c}_{band}.jsonl", S["ledger_mb"], shadow_row)
    for c in ("NHL_MONEYLINE", "NHL_PUCK_LINE", "NHL_GAME_TOTAL"):
        for band in ("T1", "T2", "T3"):
            _fill_file(out / "data" / "shadow" / "nhl" / f"{c}_{band}.jsonl", S["ledger_mb"], shadow_row)
    for c in ("NFL_MONEYLINE", "NFL_SPREAD", "NFL_GAME_TOTAL", "NFL_TEAM_TOTAL"):
        _fill_file(ex / "PREGAME_SHADOW_NFLQB" / f"NFLQB_{c}_T1.jsonl", S["ledger_mb"], shadow_row)
    for i in range(10):
        _fill_file(ex / "PREGAME_SHADOW_PASSYDS" / f"snap_2026-12-{i + 1:02d}.jsonl", 1.2, shadow_row)

    def eng_row(i, recent):
        return json.dumps({"logged_at": ts(i, recent), "game_id": i, **{f"c{j}": 0.1 for j in range(30)}}) + "\n"

    for dname in ("NBA_ENGINE_LIVE", "NBA_ENGINE_LIVE_V2", "NBA_ENGINE_LIVE_V3"):
        _fill_file(ex / dname / "rows.jsonl", S["ledger_mb"], eng_row)
    for dname in ("PREGAME_SHADOW_EXP047", "PREGAME_SHADOW_EXP047_C2", "PREGAME_SHADOW_EXP047_S", "PREGAME_SHADOW_EXP047_PAM5"):
        for j in range(3):
            _fill_file(ex / dname / f"NBAENG_P{j}.jsonl", S["ledger_mb"], shadow_row)
    _fill_file(ex / "PREGAME_SHADOW_EXP040" / "NBAMIN_X_T1.jsonl", S["ledger_mb"], shadow_row)
    for dname in ("COMBO_SHADOW", "COMBO_RFQ_DEMO"):
        _fill_file(ex / dname / "rows.jsonl", S["ledger_mb"], shadow_row)
    for dname in ("nhl_inplay", "nfl_inplay"):
        _fill_file(out / "data" / "shadow" / dname / "NHL_X_T4.jsonl", S["ledger_mb"], shadow_row)
        _fill_file(out / "data" / "shadow" / dname / "NHL_X_T5.jsonl", S["ledger_mb"], shadow_row)
    lg = out / "logs"

    def audit_row(i, recent):
        return json.dumps({"timestamp": ts(i, recent), "session_id": ("PT-1" if i % 5 == 0 else "XX-9"), "event": "e", "detail": "d" * 160}) + "\n"

    _fill_file(lg / "audit_mlb.jsonl", S["audit_mb"], audit_row)
    _fill_file(lg / "ride_board" / "decisions.jsonl", S["orders_mb"], shadow_row)
    _fill_file(lg / "arm_orders" / "orders.jsonl", S["orders_mb"], shadow_row)
    _fill_file(lg / "t4_mlb_cycle_log.jsonl", 2, shadow_row)
    if link_deploy:    # the cron lines the run-gated / per-run arms read; the CI golden leaves it out so a cron edit never moves it
        (out / "deploy").symlink_to(ROOT / "deploy")
    return out


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "box")
    print("built", sys.argv[1])
