"""W148.2 (B-149): fixture replay + peak-RSS harness for the evening NBA/NHL/passyds jobs. Not a test (pytest does not collect it).

    python tests/w148_2_replay_harness.py nhl <outdir>     # real NhlPregameForecaster + evaluate + append_rows + on_row
    python tests/w148_2_replay_harness.py passyds-model-prep <outdir>   # then: passyds-model <outdir> (real Runtime + fields())
    python tests/w148_2_replay_harness.py nba-v2-prep <outdir>          # then: nba-v2 <outdir> (real live_v2.run on a season-sized event store)
    #   nba-v1 <outdir> runs live.run on the same fixture.
    python tests/w148_2_replay_harness.py passyds <outdir> # real load_kickoffs on a season-sized nflverse-shaped parquet + run()
Run it once under the code BEFORE a change and once AFTER (PYTHONPATH picks the tree); the printed digests must match.
Prints one JSON line: sha256 of every file written, sha256 of the on_row calls, peak RSS (MB, ru_maxrss), tracemalloc peak is
left to the caller. Everything is deterministic: fixed clock, fixed run id, fixed code sha, no network, no model file.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import resource
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "scripts", ROOT):
    sys.path.insert(0, str(p))

NOW = datetime(2026, 12, 5, 12, tzinfo=timezone.utc)


def _peak_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / (1e6 if sys.platform == "darwin" else 1e3), 1)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _tree_digest(root: Path) -> dict:
    return {str(p.relative_to(root)): _sha(p) for p in sorted(root.rglob("*")) if p.is_file()}


def nhl(out: Path) -> dict:
    from prediction_market_bot.c2_feature_store.nhl_features import NhlFeatureStore
    from prediction_market_bot.c3_forecasting import nhl_pregame as m
    ev = importlib.import_module("nhl_shadow_eval")
    n = len(m.GLM_FEATURES)
    params = {"glm": {"mu": [0.0] * n, "sd": [1.0] * n, "coef": [0.0] * n, "intercept": 1.1}, "bivariate_c": 0.1,
              "tiebreak": {"a": 0.0, "b": 0.5}, "calibration": {"total_scale": 1.0, "platt_a": 0.0, "platt_b": 1.0}}
    teams = ["CHI", "BUF", "BOS", "TOR", "NYR", "NJD", "DET", "MTL"]
    games, i = [], 0
    for day in range(60):                      # 60 days x 4 games: a season-sized history
        for k in range(4):
            h, a = teams[(day + k) % 8], teams[(day + k + 3) % 8]
            i += 1
            t = datetime(2026, 10, 7, 23, tzinfo=timezone.utc) + timedelta(days=day)
            games.append({"game_id": i, "start_time_utc": t.isoformat(), "home": h, "away": a,
                          "home_score_ex_so": (day + k) % 5, "away_score_ex_so": (day * 3 + k) % 4,
                          "home_sog": 28 + k, "away_sog": 27, "home_pp_goals": k % 2, "away_pp_goals": 0, "home_pim": 4,
                          "away_pim": 6, "home_starter_id": 100 + (day + k) % 8, "away_starter_id": 200 + (day + k) % 8,
                          "home_goalies_used": [100 + (day + k) % 8], "away_goalies_used": [200 + (day + k) % 8],
                          "home_goalie_sa": 28, "home_goalie_saves": 26, "away_goalie_sa": 30, "away_goalie_saves": 27})
    starts = {"T1": NOW + timedelta(hours=30), "T2": NOW + timedelta(hours=6), "T3": NOW + timedelta(hours=0.5)}
    sched, markets, gid = [], {"KXNHLGAME": [], "KXNHLSPREAD": [], "KXNHLTOTAL": []}, 9000
    for bi, (band, st) in enumerate(starts.items()):
        for j in range(3):
            h, a = teams[(bi * 3 + j) % 8], teams[(bi * 3 + j + 2) % 8]
            gid += 1
            sched.append({"game_id": gid, "game_date": st.strftime("%Y-%m-%d"), "start_time_utc": st.isoformat(), "home": h, "away": a,
                          "state": "FUT", "schedule_state": "OK"})
            et = f"{st:%y}{st:%b}{st:%d}".upper() + f"{a}{h}"
            for series, suffix in (("KXNHLGAME", h), ("KXNHLSPREAD", f"{h}2"), ("KXNHLTOTAL", "6")):
                markets[series].append({"ticker": f"{series}-{et}-{suffix}", "event_ticker": f"{series}-{et}",
                                        "yes_bid_dollars": "0.46", "yes_ask_dollars": "0.50",
                                        "occurrence_datetime": (st + timedelta(hours=3)).isoformat().replace("+00:00", "Z")})
    fc = m.NhlPregameForecaster(m.NhlGoalsModel(params), "sha", NhlFeatureStore(games), sched)
    index = ev.build_start_index(sched)
    calls = []
    rows = ev.evaluate(markets, fc, index, NOW, "REPLAY-1", "fixedsha")
    root = out / "shadow"
    counts = ev.append_rows(rows, root, on_row=lambda r: calls.append(r),
                            extra_for=lambda r: {"router_stub": r["market_type"] + ":" + r["band"]})
    counts2 = ev.append_rows(rows, root)       # idempotent second pass
    return {"rows": len(rows), "counts": counts, "second_pass": counts2, "files": _tree_digest(root),
            "on_row_sha": hashlib.sha256(json.dumps(calls, sort_keys=True).encode()).hexdigest(), "on_row_n": len(calls)}


def passyds_prep(out: Path) -> dict:
    """Write the schedule fixture in its OWN process, so the measured run does not carry pandas from building it."""
    import pandas as pd
    # nflverse schedules.parquet shape: ~7,000 rows (1999-2026) x ~46 columns, gameday a string, gametime "HH:MM" or NaN
    n, kick = 7000, datetime(2026, 12, 6, 18, 0, tzinfo=timezone.utc)
    teams = sorted({"ARI", "ATL", "BAL", "BUF", "CAR", "CHI", "CIN", "CLE", "DAL", "DEN", "DET", "GB", "HOU", "IND", "JAX", "KC",
                    "LA", "LAC", "LV", "MIA", "MIN", "NE", "NO", "NYG", "NYJ", "PHI", "PIT", "SEA", "SF", "TB", "TEN", "WAS"})
    rows = []
    for i in range(n):
        d = datetime(1999, 9, 12) + timedelta(days=i % 9800)
        row = {"game_id": f"{i}_x", "gameday": d.strftime("%Y-%m-%d"), "gametime": None if i % 97 == 0 else f"{13 + i % 8}:{(i % 4) * 15:02d}",
               "home_team": teams[i % 32], "away_team": teams[(i * 7 + 3) % 32] if (i * 7 + 3) % 32 != i % 32 else teams[(i + 1) % 32],
               "home_rest": 6 + i % 3, "away_rest": 7 - i % 2}
        row.update({f"extra_{j}": float(i + j) for j in range(39)})
        rows.append(row)
    rows.append({"game_id": "w", "gameday": "2026-12-06", "gametime": "13:00", "home_team": "CHI", "away_team": "NE", "home_rest": 7,
                 "away_rest": 7, **{f"extra_{j}": 0.0 for j in range(39)}})
    pd.DataFrame(rows).to_parquet(out / "schedule_extended.parquet")
    return {"rows": len(rows)}


def passyds(out: Path) -> dict:
    snap = importlib.import_module("passyds_prekickoff_snapshot")
    sched = out / "schedule_extended.parquet"
    kick = datetime(2026, 12, 6, 18, 0, tzinfo=timezone.utc)
    snap.load_kickoffs.__defaults__ = (sched,)      # run(sched="auto") calls load_kickoffs() with its default path
    now = (kick - timedelta(minutes=20)).timestamp()
    ev = "KXNFLPASSYDS-26DEC06NECHI"
    markets = [{"ticker": f"{ev}-T{k}", "event_ticker": ev, "floor_strike": 200 + 25 * k + 0.5, "no_sub_title": "Drake Maye: 250+",
                "occurrence_datetime": (kick + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")} for k in range(8)]
    book = {"orderbook_fp": {"yes_dollars": [["0.2000", "50.00"]], "no_dollars": [["0.7600", "50.00"]]}}

    class Client:
        def get(self, path, **params):
            return book, "http://x" + path
    snap.tc._list_open = lambda client, series, **f: markets
    snap.model_fields = lambda m, now: {"model_p": None, "model_id": None, "model_sha256": None, "factor_inputs": None, "factor_as_of": None}
    store = out / "store"
    c = snap.run(Client(), store, now=now, sha="fixed")          # sched="auto": the real load_kickoffs
    assert c["est_kickoff"] == 0, "schedule path not exercised"
    idx = snap.load_kickoffs(sched)
    ko = idx.kickoff_for_event("KXNFLGAME-26DEC06NECHI")
    return {"counters": {k: v for k, v in c.items()}, "files": _tree_digest(store), "kickoff": [ko[0].isoformat(), ko[1]] if ko else None,
            "est_kickoff": c["est_kickoff"], "pandas_loaded": "pandas" in sys.modules}


def passyds_model_prep(out: Path) -> dict:
    """nflverse-shaped cache: stats_player_week_{2018..2026}.parquet (~24k rows x ~115 columns each) + games.parquet."""
    import numpy as np
    import pandas as pd
    rng = np.random.default_rng(7)
    teams = ["ARI", "ATL", "BAL", "BUF", "CAR", "CHI", "CIN", "CLE", "DAL", "DEN", "DET", "GB", "HOU", "IND", "JAX", "KC",
             "LA", "LAC", "LV", "MIA", "MIN", "NE", "NO", "NYG", "NYJ", "PHI", "PIT", "SEA", "SF", "TB", "TEN", "WAS"]
    qb_name = {t: f"Qb{t}" for t in teams}
    qb_name["NE"] = "Drake Maye"
    cache = out / "exp_output" / "NFL" / "passyds_cache"
    cache.mkdir(parents=True, exist_ok=True)
    games = []
    for season in range(2018, 2027):
        rows = []
        for week in range(1, 18):
            for g in range(16):
                h, a = teams[(g * 2 + week) % 32], teams[(g * 2 + 1 + week * 3) % 32]
                if h == a:
                    a = teams[(teams.index(a) + 1) % 32]
                gid = f"{season}_{week:02d}_{a}_{h}"
                day = datetime(season, 9, 7) + timedelta(days=7 * (week - 1) + g % 3)
                games.append({"game_id": gid, "gameday": day.strftime("%Y-%m-%d"), "home_team": h, "away_team": a,
                              "season": season, "week": week, "gametime": "13:00", **{f"g_{j}": float(j) for j in range(30)}})
                for team, opp in ((h, a), (a, h)):
                    for k in range(45):
                        pos = "QB" if k == 0 else ("RB", "WR", "TE", "OL", "DL", "LB", "DB")[k % 7]
                        rows.append({"player_id": f"{team}-{k}", "player_display_name": qb_name[team] if k == 0 else f"P{team}{k}",
                                     "position": pos, "team": team, "opponent_team": opp, "season": season, "week": week,
                                     "season_type": "REG" if week <= 17 else "POST", "game_id": gid,
                                     "attempts": float(rng.integers(20, 50)) if k == 0 else 0.0,
                                     "passing_yards": float(rng.normal(250, 60)) if k == 0 else 0.0})
        df = pd.DataFrame(rows)
        filler = pd.DataFrame(rng.random((len(df), 105)), columns=[f"stat_{j}" for j in range(105)])
        df = pd.concat([df, filler], axis=1)
        df.loc[df.index % 31 == 0, "season_type"] = "POST"      # postseason rows must be dropped by the season_type filter
        df.to_parquet(cache / f"w{season}.parquet")
    pd.DataFrame(games).to_parquet(cache / "games.parquet")
    return {"cache_files": len(list(cache.glob("*.parquet")))}


def passyds_model(out: Path) -> dict:
    import time
    pm = importlib.import_module("prediction_market_bot.pregame_shadow.passyds_model")
    now = datetime(2026, 12, 6, 17, 40, tzinfo=timezone.utc)
    for f in (out / "exp_output" / "NFL" / "passyds_cache").glob("*.parquet"):
        import os
        os.utime(f, (time.time(), time.time()))               # fresh: _fetch must not touch the network
    rt = pm.Runtime(out, ROOT / "models", now)
    ev = "KXNFLPASSYDS-26DEC06NECHI"
    res = [rt.fields({"event_ticker": ev, "floor_strike": 200 + 25 * k + 0.5, "no_sub_title": "Drake Maye: 250+"}, now) for k in range(8)]
    res.append(rt.fields({"event_ticker": ev, "floor_strike": 225.5, "no_sub_title": "Nobody Here: 250+"}, now))
    blob = json.dumps(res, sort_keys=True, default=str)
    qg = rt.qg.to_csv(index=False)
    dg = rt.dg.to_csv(index=False)
    return {"fields_sha": hashlib.sha256(blob.encode()).hexdigest(), "qg_sha": hashlib.sha256(qg.encode()).hexdigest(),
            "dg_sha": hashlib.sha256(dg.encode()).hexdigest(), "qg_rows": len(rt.qg), "dg_rows": len(rt.dg),
            "model_status": [r.get("model_status") for r in res], "model_p0": res[0].get("model_p")}


NBA = ["ATL", "BOS", "BKN", "CHA", "CHI", "CLE", "DAL", "DEN", "DET", "GSW", "HOU", "IND", "LAC", "LAL", "MEM", "MIA", "MIL", "MIN", "NOP", "NYK",
       "OKC", "ORL", "PHI", "PHX", "POR", "SAC", "SAS", "TOR", "UTA", "WAS"]
TIP = datetime(2026, 12, 6, 0, 30, tzinfo=timezone.utc)          # 19:30 ET on 12-05
NBA_NOW = TIP - timedelta(minutes=35)


def nba_v2_prep(out: Path) -> dict:
    """Event store 2019-2026 (1,230 games a season, box ~45 columns), the 2027 current-season table, tonight's schedule, a price archive."""
    import numpy as np
    import pandas as pd
    from prediction_market_bot.c1_signal_ingestion import nba_factors as F, nba_point_in_time as P
    rng = np.random.default_rng(11)
    raw = out / "raw"
    sch_all, box_all, esp_all = [], [], []
    for season in range(2019, 2028):
        gid = 0
        for d in range(0, 165):                              # ~7.5 games a day over a 165-day season
            day = datetime(season - 1, 10, 22) + timedelta(days=d)
            for g in range(7 + d % 2):
                gid += 1
                h, a = (d * 5 + g * 2) % 30, (d * 5 + g * 2 + 1 + d % 7) % 30
                if h == a:
                    a = (a + 1) % 30
                game_id = f"{season}{gid:05d}"
                tip = day.replace(hour=0 if g % 2 else 23, minute=30, tzinfo=timezone.utc)
                sch_all.append({"game_id": game_id, "season": season, "season_type": "regular-season", "game_date": day.strftime("%Y-%m-%d"),
                                "home_team_id": h + 1, "home_team_abbreviation": NBA[h], "away_team_id": a + 1, "away_team_abbreviation": NBA[a],
                                **{f"s_{j}": float(j) for j in range(20)}})
                esp_all.append({"date": tip.isoformat(), "home_abbreviation": NBA[h], "away_abbreviation": NBA[a], "season": season})
                for side, tid in (("home", h), ("away", a)):
                    box_all.append({"game_id": game_id, "team_id": tid + 1, "side": side, "points": float(rng.integers(95, 130)),
                                    "minutes": "240:00", "field_goals_attempted": float(rng.integers(80, 100)),
                                    "field_goals_made": float(rng.integers(35, 50)), "three_pointers_attempted": float(rng.integers(25, 45)),
                                    "three_pointers_made": float(rng.integers(8, 18)), "free_throws_attempted": float(rng.integers(15, 30)),
                                    "rebounds_offensive": float(rng.integers(6, 14)), "turnovers": float(rng.integers(8, 18)),
                                    **{f"b_{j}": float(rng.random()) for j in range(32)}})
    sch, box, esp = pd.DataFrame(sch_all), pd.DataFrame(box_all), pd.DataFrame(esp_all)
    for name, df, season_col in (("schedule", sch, "season"), ("team_box", None, None), ("espn_schedule", esp, "season")):
        (raw / name).mkdir(parents=True, exist_ok=True)
    for season in range(2019, 2027):
        sch[sch["season"] == season].to_parquet(raw / "schedule" / f"{season}.parquet")
        esp[esp["season"] == season].drop(columns="season").to_parquet(raw / "espn_schedule" / f"{season}.parquet")
        ids = set(sch.loc[sch["season"] == season, "game_id"])
        box[box["game_id"].isin(ids)].to_parquet(raw / "team_box" / f"{season}.parquet")
    # tonight (ET 12-05): three games with a tip inside the window, appended to the 2027 schedule rows
    tonight = []
    for k, (a, h) in enumerate((("OKC", "DAL"), ("BOS", "MIA"), ("LAL", "DEN"))):
        tonight.append({"game_id": f"2027T{k}", "season": 2027, "season_type": "regular-season", "game_date": "2026-12-05",
                        "home_team_id": NBA.index(h) + 1, "home_team_abbreviation": h, "away_team_id": NBA.index(a) + 1,
                        "away_team_abbreviation": a})
    esp_t = pd.DataFrame([{"date": TIP.isoformat(), "home_abbreviation": r["home_team_abbreviation"],
                           "away_abbreviation": r["away_team_abbreviation"]} for r in tonight])
    sch27 = pd.concat([sch[sch["season"] == 2027], pd.DataFrame(tonight)], ignore_index=True)
    esp27 = pd.concat([esp[esp["season"] == 2027].drop(columns="season"), esp_t], ignore_index=True)
    # current-season table: the real builder over the 2027 games played so far (the tonight rows have no box and drop out)
    tb27 = box[box["game_id"].isin(set(sch.loc[sch["season"] == 2027, "game_id"]))]
    cur = F.team_game_table(sch27, tb27, P.tip_table(sch27, esp27))
    cur[cur["season"] == 2027].to_parquet(out / "team_game_2027.parquet")
    esp27.to_parquet(out / "espn_schedule_now.parquet")
    arch = out / "archive"
    arch.mkdir(exist_ok=True)
    for day in ("2026-12-05", "2026-12-06"):
        with open(arch / f"prices_{day}.jsonl", "w") as fh:
            for i in range(30000):                           # noise series the reader must skip + the NBA series
                fh.write(json.dumps({"series_ticker": "KXNFLPASSYDS", "ticker": f"KXNFLPASSYDS-X-{i % 500}", "run_ts": f"{day}T00:{i % 60:02d}:00Z",
                                     "yes_mid": 0.5}) + "\n")
            if day == "2026-12-05":
                for a, h in (("OKC", "DAL"), ("BOS", "MIA"), ("LAL", "DEN")):
                    ev = f"26DEC05{a}{h}"
                    for minute in (5, 20, 40, 55):
                        ts = (TIP - timedelta(minutes=120 - minute)).strftime("%Y-%m-%dT%H:%M:%SZ")
                        for series, tk, mid in (("KXNBAGAME", f"KXNBAGAME-{ev}-{h}", 0.60 + minute / 1000), ("KXNBAGAME", f"KXNBAGAME-{ev}-{a}", 0.40),
                                                ("KXNBATOTAL", f"KXNBATOTAL-{ev}-225", 0.5), ("KXNBATOTAL", f"KXNBATOTAL-{ev}-235", 0.3),
                                                ("KXNBASPREAD", f"KXNBASPREAD-{ev}-{h}5", 0.55), ("KXNBATEAMTOTAL", f"KXNBATEAMTOTAL-{ev}-{h}115", 0.5)):
                            fh.write(json.dumps({"series_ticker": series, "ticker": tk, "run_ts": ts, "yes_mid": mid, "half_spread": 0.02}) + "\n")
    return {"games": len(sch), "box_rows": len(box)}


def nba_v2(out: Path, mod: str = "live_v2") -> dict:
    import pandas as pd
    L2 = importlib.import_module(f"prediction_market_bot.nba_engine.{mod}")
    cur = pd.read_parquet(out / "team_game_2027.parquet")
    esp = pd.read_parquet(out / "espn_schedule_now.parquet")
    odir = out / "rows_out"
    st = L2.run(str(out / "raw"), esp, cur, now=NBA_NOW, out_dir=odir, archive_dir=out / "archive")
    st.pop("as_of", None)
    return {"status": st, "files": _tree_digest(odir), "scipy_loaded": "scipy" in sys.modules}


if __name__ == "__main__":
    which, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    res = {"nhl": nhl, "passyds": passyds, "passyds-prep": passyds_prep,
                                          "passyds-model-prep": passyds_model_prep, "passyds-model": passyds_model,
                                          "nba-v2-prep": nba_v2_prep, "nba-v2": nba_v2,
                                          "nba-v1": lambda o: nba_v2(o, "live")}[which](out)
    res["peak_rss_mb"] = _peak_mb()
    print(json.dumps(res, sort_keys=True))
