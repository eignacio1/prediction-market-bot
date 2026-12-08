"""W151.1 (B-149): a box-sized NHL data directory, built deterministically from synthetic values. Not a test (pytest does not collect it).

    python tests/fixtures/mem_w151_1/build_fixture.py <outdir> [box|small|stress]

Why a generator and not committed files: the box's NHL stores are ~110 MB (7,041 boxscore files + the compiled event store); the
data is synthetic, so the SPEC below (counts and byte targets read from the box) is what is versioned.

SPEC provenance (box task ``state_sizes_read`` 20261208T013441Z, 04_EXECUTION/BOX_TASKS/results/): data/raw/nhl/boxscore 7,041 files /
100.4 MB (15.4 KB largest); exp_output/NHL_EVENTS/events_2025.parquet 8.1 MB; shifts_2025.parquet 5.2 MB. The read lists only files
>= 100 KB and caps at 60 lines, so games / box_players / rosters sizes are NOT read: they are set from rows-per-game ratios
(not verified on the box). ``stress`` is 3x the season (headroom for a full season of events).
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

SEASON = 2025
NOW = datetime(2026, 12, 5, 12, tzinfo=timezone.utc)
TEAMS = ["ANA", "BOS", "BUF", "CAR", "CBJ", "CGY", "CHI", "COL", "DAL", "DET", "EDM", "FLA", "LAK", "MIN", "MTL", "NJD", "NSH", "NYI",
         "NYR", "OTT", "PHI", "PIT", "SEA", "SJS", "STL", "TBL", "TOR", "UTA", "VAN", "VGK", "WPG", "WSH"]
KALSHI_CODE = {"SJS": "SJ", "TBL": "TB", "LAK": "LA", "NJD": "NJ"}
EVENT_TYPES = ["shot-on-goal", "missed-shot", "blocked-shot", "goal", "hit", "faceoff", "giveaway", "takeaway", "stoppage", "penalty"]

# games_played: finished games in the store; box_files: boxscore JSON count; *_rows: rows to reach the byte targets (calibrated, see below)
SPECS = {
    "box": dict(box_files=7041, store_games=400, events_per_game=1850, shifts_per_game=2870, slate_games=40),
    "stress": dict(box_files=7041, store_games=1200, events_per_game=1850, shifts_per_game=2870, slate_games=40),
    "small": dict(box_files=300, store_games=60, events_per_game=40, shifts_per_game=60, slate_games=12),
}


def _venue(i: int) -> str:
    from prediction_market_bot.nhl_engine.factors_w112 import ARENAS
    names = sorted(ARENAS)
    return names[i % len(names)]


def _wr(df, path, rows_per_game):
    """One row group per compile chunk, as compile_store's ParquetWriter does (one write_table per part of COMPILE_CHUNK_GAMES games)."""
    from prediction_market_bot.c1_signal_ingestion import nhl_event_store as es
    df.to_parquet(path, index=False, row_group_size=max(1, es.COMPILE_CHUNK_GAMES * rows_per_game))


def build(out: Path, kind: str = "box") -> dict:
    import pandas as pd
    s = SPECS[kind]
    rng = np.random.default_rng(1511)
    raw = out / "data" / "raw" / "nhl"
    store = out / "exp_output" / "NHL_EVENTS"
    muse = out / "exp_output" / "NHL_MUSE"
    for d in (raw / "boxscore", raw / "schedule", store, muse):
        d.mkdir(parents=True, exist_ok=True)
    if not (out / "models").exists():
        (out / "models").symlink_to(ROOT / "models")

    # ---- boxscores: parse_game_row's input, padded to the box's ~14 KB per file
    first = datetime(2018, 10, 4, 23, tzinfo=timezone.utc)
    games = []
    for i in range(s["box_files"]):
        t = first + timedelta(days=i * 2900 // s["box_files"], hours=(i % 5))  # ~8 seasons of history
        h, a = TEAMS[i % 32], TEAMS[(i * 7 + 3) % 32 if (i * 7 + 3) % 32 != i % 32 else (i + 1) % 32]
        gid = 2018020001 + i
        gs = int(rng.integers(0, 7)), int(rng.integers(0, 7))
        pbg = {}
        for side, base in (("homeTeam", 8000000), ("awayTeam", 8100000)):
            sk = [{"playerId": base + k, "pim": int(rng.integers(0, 3)), "powerPlayGoals": int(rng.integers(0, 2)), "toi": "12:%02d" % (k % 60),
                   "name": {"default": "Player %d Surname%d" % (k, k)}, "sweaterNumber": k, "position": "C", "goals": 0, "assists": 0,
                   "points": 0, "plusMinus": 0, "hits": 1, "blockedShots": 1, "shifts": 20, "giveaways": 0, "takeaways": 0, "shots": 2,
                   "faceoffWinningPctg": 0.5, "sog": 2} for k in range(18)]
            pbg[side] = {"forwards": sk[:12], "defense": sk[12:],
                         "goalies": [{"playerId": base + 90 + (i % 3), "starter": True, "toi": "60:00", "shotsAgainst": 28, "saves": 26,
                                      "powerPlayGoalsAgainst": 0, "name": {"default": "Goalie %d" % (i % 3)}, "decision": "W"}]}
        payload = {"id": gid, "season": 20182019 + (i * 2900 // s["box_files"] // 365) * 10001,
                   "gameType": 2, "gameState": "FINAL", "gameDate": t.strftime("%Y-%m-%d"), "startTimeUTC": t.isoformat().replace("+00:00", "Z"),
                   "venue": {"default": _venue(i)}, "neutralSite": False,
                   "homeTeam": {"abbrev": h, "score": gs[0] + 1, "sog": 30}, "awayTeam": {"abbrev": a, "score": gs[1], "sog": 28},
                   "periodDescriptor": {"periodType": "REG"}, "gameOutcome": {"lastPeriodType": "REG"}, "playerByGameStats": pbg}
        (raw / "boxscore" / f"{gid}.json").write_text(json.dumps({"fetched_at_utc": "2026-12-01T00:00:00+00:00", "payload": payload}))
        games.append((gid, h, a, t))

    # ---- schedule: the in-progress season, finished games + the slate (open Kalshi markets)
    sched = []
    gm_rows, ev_rows, sh_rows, bx_rows, ro_rows = [], [], [], [], []
    start0 = datetime(2025, 10, 7, 23, tzinfo=timezone.utc)
    for i in range(s["store_games"]):
        t = start0 + timedelta(hours=(i * 4300) // s["store_games"])      # spans Oct..mid-Dec 2025 (shape only)
        h, a = (i * 5) % 32, (i * 5 + 1 + (i // 32) % 30) % 32
        gid = 2025020001 + i
        gm_rows.append({"game_id": gid, "season": SEASON, "game_type": 2, "start_time_utc": t.isoformat(), "game_date_et": t.strftime("%Y-%m-%d"),
                        "venue": _venue(h), "neutral_site": False, "home_team_id": h + 1, "home": TEAMS[h], "away_team_id": a + 1, "away": TEAMS[a]})
        n = s["events_per_game"]
        et = rng.choice(EVENT_TYPES, n, p=[.22, .1, .1, .03, .15, .12, .06, .06, .1, .06])
        ev_rows.append(pd.DataFrame({"game_id": gid, "event_id": np.arange(n), "period": rng.integers(1, 4, n), "time_in_period": rng.integers(0, 1200, n),
                                     "type": et, "x": rng.integers(-99, 100, n).astype(float), "y": rng.integers(-42, 43, n).astype(float),
                                     "owner_team_id": rng.choice([h + 1, a + 1], n), "player_id": rng.integers(8000000, 8100200, n),
                                     "zone": rng.choice(["O", "D", "N"], n), "detail": rng.integers(0, 1000, n)}))
        m = s["shifts_per_game"]
        sh_rows.append(pd.DataFrame({"game_id": gid, "team_id": rng.choice([h + 1, a + 1], m), "player_id": rng.integers(8000000, 8000040, m) + 100 * rng.integers(0, 2, m),
                                     "shift_number": rng.integers(1, 30, m), "period": rng.integers(1, 4, m), "start_s": rng.integers(0, 1200, m),
                                     "duration_s": rng.integers(20, 90, m).astype(float)}))
        for tid in (h + 1, a + 1):
            for k in range(20):
                grp = "goalies" if k == 0 else "forwards" if k < 13 else "defense"
                bx_rows.append({"game_id": gid, "season": SEASON, "team_id": tid, "player_id": 8000000 + tid * 100 + k, "group": grp,
                                "toi_s": 3600.0 if k == 0 else float(600 + 20 * k), "pim": float(rng.integers(0, 3)), "pp_goals": float(rng.integers(0, 2) if k else 0),
                                "shots_against": float(28 + rng.integers(0, 6)) if k == 0 else np.nan, "saves": float(25 + rng.integers(0, 5)) if k == 0 else np.nan,
                                "starter": True if k == 0 else False})
                ro_rows.append({"game_id": gid, "player_id": 8000000 + tid * 100 + k, "first": "First%d" % k, "last": "Last%d_%d" % (tid, k),
                                "position": "G" if k == 0 else "C" if k < 13 else "D"})
        sched.append({"game_id": gid, "game_date": t.strftime("%Y-%m-%d"), "start_time_utc": t.isoformat(), "home": TEAMS[h], "away": TEAMS[a],
                      "state": "FINAL", "schedule_state": "OK"})
    # the slate: scheduled games the Kalshi board lists (in the schedule, in the store's games table, no events yet)
    slate = []
    for j in range(s["slate_games"]):
        st = NOW + timedelta(hours=(0.5, 3.5, 6.0, 9.0, 20.0, 30.0, 40.0, 47.0)[j % 8], days=j // 8 * 0)
        st = st.replace(minute=0, second=0, microsecond=0) + timedelta(minutes=30 if j % 8 == 0 else 0)
        h, a = (j * 3) % 32, (j * 3 + 5 + j % 7) % 32
        gid = 2025029000 + j
        slate.append((gid, h, a, st))
        gm_rows.append({"game_id": gid, "season": SEASON, "game_type": 2, "start_time_utc": st.isoformat(), "game_date_et": st.strftime("%Y-%m-%d"),
                        "venue": _venue(h), "neutral_site": False, "home_team_id": h + 1, "home": TEAMS[h], "away_team_id": a + 1, "away": TEAMS[a]})
        sched.append({"game_id": gid, "game_date": st.strftime("%Y-%m-%d"), "start_time_utc": st.isoformat(), "home": TEAMS[h], "away": TEAMS[a],
                      "state": "FUT", "schedule_state": "OK"})
    for season, rows in ((2026, sched), (2025, [])):
        (raw / "schedule" / f"{season}.json").write_text(json.dumps({"fetched_at_utc": "2026-12-05T00:00:00+00:00", "games": rows}))
    pd.DataFrame(gm_rows).to_parquet(store / f"games_{SEASON}.parquet", index=False)
    _wr(pd.concat(ev_rows, ignore_index=True), store / f"events_{SEASON}.parquet", s["events_per_game"])
    _wr(pd.concat(sh_rows, ignore_index=True), store / f"shifts_{SEASON}.parquet", s["shifts_per_game"])
    pd.DataFrame(bx_rows).to_parquet(store / f"box_players_{SEASON}.parquet", index=False)
    pd.DataFrame(ro_rows).to_parquet(store / f"rosters_{SEASON}.parquet", index=False)

    # ---- Muse: confirmed-goalie snapshots for the slate day (small, as on the box)
    day = NOW.strftime("%Y-%m-%d")
    with (muse / f"goalies-{day}.jsonl").open("w") as fh:
        for gid, h, a, st in slate[:8]:
            fh.write(json.dumps({"game_id": f"{TEAMS[h]}-{TEAMS[a]}-{day}", "snapshot_at_utc": (NOW - timedelta(hours=2)).isoformat(),
                                 "home_goalie": "Goalie Home%d" % h, "home_confirmed": True, "away_goalie": "Goalie Away%d" % a, "away_confirmed": False}) + "\n")

    # ---- the open Kalshi board, as fetch_open_markets returns it
    markets = {"KXNHLGAME": [], "KXNHLSPREAD": [], "KXNHLTOTAL": []}
    for gid, h, a, st in slate:
        hc, ac = KALSHI_CODE.get(TEAMS[h], TEAMS[h]), KALSHI_CODE.get(TEAMS[a], TEAMS[a])
        for series in markets:
            ev = f"{series}-{st:%y}{st:%b}{st:%d}".upper() + f"{ac}{hc}"
            sufs = [hc, ac] if series == "KXNHLGAME" else [f"{hc}2", f"{ac}2", f"{hc}3", f"{ac}3"] if series == "KXNHLSPREAD" else ["5", "6", "7", "8"]
            for k, suf in enumerate(sufs):
                bid = round(0.30 + 0.05 * ((gid + k) % 8), 2)
                markets[series].append({"ticker": f"{ev}-{suf}", "event_ticker": ev, "yes_bid_dollars": f"{bid:.2f}", "yes_ask_dollars": f"{bid + 0.03:.2f}",
                                        "occurrence_datetime": (st + timedelta(hours=3)).isoformat().replace("+00:00", "Z")})
    (out / "markets.json").write_text(json.dumps(markets))
    sizes = {p.name: p.stat().st_size for p in store.glob("*.parquet")}
    box_total = sum(p.stat().st_size for p in (raw / "boxscore").glob("*.json"))
    return {"kind": kind, "store_bytes": sizes, "boxscore_files": s["box_files"], "boxscore_bytes": box_total,
            "markets": {k: len(v) for k, v in markets.items()}}


if __name__ == "__main__":
    o = Path(sys.argv[1])
    o.mkdir(parents=True, exist_ok=True)
    print(json.dumps(build(o, sys.argv[2] if len(sys.argv) > 2 else "box"), indent=1))
