"""W179.1: live against offline on 50 games of 2025-26, margin and total. Server side = the server's own functions fed live-shaped
ESPN rows (season_shifts.apply on parse_box / parse_attempts) on the coefficient file built with the same fold as the table.
Offline side = season_table's engine means plus the weighted shift.csv of each piece.

Usage: PYTHONPATH=src:scripts python3 parity50.py <NBA_EVENTS root holding raw/> <cache with honest.pkl> <ESPN player_box_2026.parquet>"""
from __future__ import annotations

import json
import pickle
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for d in ("nba_season_stakes", "nba_joined_run", "nba_season_shifts"):
    sys.path.insert(0, str(HERE.parent / d))
import parity as P  # noqa: E402
import build_residuals as BR  # noqa: E402
import build as SB  # noqa: E402

from prediction_market_bot.nba_engine import season_shifts as SS  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F  # noqa: E402

L, V4, L3, B = P.L, P.V4, P.L3, P.B
from prediction_market_bot.nba_engine.engine_v2 import V2Params  # noqa: E402
from prediction_market_bot.nba_engine.engine_v3 import Centers  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

N, SEED, BAR = 50, 20261224, 0.05


def nba_store(raw: Path):
    """(games, player_rows, attempts) from the event store's NBA.com box, the feed the offline pieces were fitted on."""
    p = pd.read_parquet(raw / "player_box" / "player_box_2026.parquet")
    p["gid"] = p.game_id.astype(int)
    games, pl, att = {}, {}, {}
    sch = pd.read_parquet(raw / "schedule" / "schedule_2026.parquet")
    sch = sch[sch.season_type.isin(["regular-season", "nba-cup"])]          # the games the offline stakes floor read
    meta = {int(r.game_id): r for r in sch.itertuples() if pd.notna(r.home_pts)}
    for r in p[p.gid.isin(meta)].itertuples():
        if not isinstance(r.minutes, str) or ":" not in r.minutes:
            continue
        mm, ss = r.minutes.split(":")[:2]
        mins = float(mm) + float(ss) / 60.0
        if mins <= 0:
            continue
        g = meta[r.gid]
        day, name = str(g.game_date)[:10], f"{r.first_name} {r.family_name}"
        key = (r.team_tricode, name)
        pl.setdefault(key, []).append((day, dict(name=name, min=mins, threes=float(r.three_pointers_made))))
        att.setdefault(key, []).append((day, float(r.three_pointers_attempted)))
        if g.season_type == "regular-season":
            games[r.gid] = dict(date=day, home=g.home_team_abbreviation, away=g.away_team_abbreviation,
                                pts={g.home_team_abbreviation: float(g.home_pts), g.away_team_abbreviation: float(g.away_pts)})
    return games, pl, att


def espn_store(box_parquet: str):
    """The server's own parse of an ESPN box; all-star sides are not NBA teams and are dropped."""
    espn = pd.read_parquet(box_parquet)
    other = espn.game_id[espn.team_abbreviation.isin(["STARS", "STRIPES", "WORLD", "EAST", "WEST"])]
    box = {}
    for k, g in BR.to_box(espn[~espn.game_id.isin(set(other))]).items():
        try:
            F.parse_box({k: g})
            box[k] = g
        except ValueError as e:
            print("skipped", k, e)
    games, pl = F.parse_box(box)
    return games, pl, C2.parse_attempts(box)


def main(root: str, cache: str, box_parquet: str) -> None:
    """``box_parquet`` = "nba" runs the server's functions on the offline feed, so only the code differs."""
    raw = Path(root) / "raw"
    par, cen, sha = SS.load_coeffs(HERE / "coeffs_2026_fold.json")
    model = B.MeansModel(V2Params(**par), Centers(cen), None)
    honest = pickle.loads((Path(cache) / "honest.pkl").read_bytes())
    honest.index = honest.index.astype(str).str.lstrip("0")
    stg = V4.game_stats(L.load_history(str(raw)))
    stg = stg[stg["season_type"] == "regular-season"]
    lg, ids = V4.league_ref(stg, 2026), L.abbr_id_map(str(raw))

    SB.RAW = raw
    prev = {n: {"min": v[0], "games": v[1]} for n, v in SB.box(2025)[1].items()}

    table = pd.read_csv(HERE.parent / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    table["key"] = table.game_id.str.lstrip("0")
    now = table[table.season == 2026]
    if box_parquet == "nba":
        games, pl, att = nba_store(raw)
    else:
        games, pl, att = espn_store(box_parquet)
    rows = [dict(game_id=r.game_id, date=str(r.date)[:10], home=r.home, away=r.away, eng_margin=r.eng_margin,
                 eng_total=r.eng_total, margin=r.margin, total=r.total) for r in now.itertuples()]
    shifts = {}
    for name, d in (("form", "nba_team_form"), ("stakes", "nba_season_stakes"), ("value", "nba_player_value")):
        s = pd.read_csv(HERE.parent / d / "shift.csv.gz", dtype={"game_id": str})
        shifts[name] = s.assign(key=s.game_id.str.lstrip("0")).set_index("key")
    weights = SS.load_weights()[0]

    played = {(str(r.date)[:10], t) for r in now.itertuples() for t in (r.home, r.away)}
    points = json.loads(SS.WEIGHTS_PATH.read_text())["rest_points"]
    out = []
    for r in now.sample(N, random_state=SEED).sort_values(["date", "game_id"]).itertuples():
        day = str(r.date)[:10]
        cut = pd.Timestamp(f"{day}T07:05:00Z")
        h, a = ids[r.home], ids[r.away]
        gm = L.game_means(L.team_rating(stg, h, 2026, cut), L.team_rating(stg, a, 2026, cut))
        x = V4.matchup_x(V4.profile_asof(stg, h, 2026, cut), V4.profile_asof(stg, a, 2026, cut), lg)
        hon = {k: float(v) for k, v in honest.loc[r.key].items()
               if k in model.params.shift_margin or k in model.params.shift_total} if r.key in honest.index else {}
        news = B.team_means(model, B.MeansInput({**gm, **x, **hon}, {}, "no_pam_artifact"))[:2]
        morning = B.team_means(model, B.MeansInput({**gm, **x}, {}, "no_pam_artifact"))[:2]
        before = [z for z in rows if z["date"] < day]
        got = SS.apply(r.home, r.away, day, datetime(int(day[:4]), int(day[5:7]), int(day[8:]), 23, tzinfo=timezone.utc),
                       dict(games={k: g for k, g in games.items() if g["date"] < day}, player_rows=pl, attempts=att,
                            prev_season=prev, residuals=before))
        rec = dict(game_id=r.key, date=day, home=r.home, away=r.away, news_m=news[0] - r.eng_margin,
                   news_t=news[1] - r.eng_total, morning_m=morning[0] - r.eng_margin, morning_t=morning[1] - r.eng_total)
        for name in shifts:
            m, t = got["pieces"][name][:2]
            om, ot = (shifts[name].loc[r.key][c] if r.key in shifts[name].index else 0.0 for c in ("shift_margin", "shift_total"))
            wm, wt = weights[name]
            rec[name + "_m"], rec[name + "_t"] = wm * (m - om), wt * (t - ot)
        y = str(date.fromisoformat(day) - timedelta(days=1))
        offline = points["home_b2b"] * ((y, r.home) in played) + points["away_b2b"] * ((y, r.away) in played)
        rec["rest_m"], rec["rest_t"] = got["pieces"]["rest"][0] - offline, got["pieces"]["rest"][1]
        rec["gap_m"] = rec["news_m"] + rec["rest_m"] + sum(rec[n + "_m"] for n in shifts)
        rec["gap_t"] = rec["news_t"] + sum(rec[n + "_t"] for n in shifts)
        out.append(rec)
    d = pd.DataFrame(out)
    cols = [c for c in d.columns if c.endswith(("_m", "_t"))]
    summary = {c: dict(mean=round(float(d[c].mean()), 4), mean_abs=round(float(d[c].abs().mean()), 4),
                       max_abs=round(float(d[c].abs().max()), 4)) for c in cols}
    print(pd.DataFrame(summary).T.to_string())
    bad = d[(d.gap_m.abs() > BAR) | (d.gap_t.abs() > BAR)]
    print(f"games {len(d)}; within {BAR} on both: {len(d) - len(bad)}; coefficients {sha[:12]}")
    if len(bad):
        print(bad[["date", "home", "away", "gap_m", "gap_t", "form_m", "form_t", "stakes_m", "news_m", "news_t"]].head(12).to_string(index=False))
    safe_out(HERE / ("parity50_same_feed.json" if box_parquet == "nba" else "parity50.json")).write_text(json.dumps(dict(games=len(d), within=len(d) - len(bad), bar=BAR, coeffs_sha=sha,
                                                        parts=summary), indent=1, sort_keys=True))


if __name__ == "__main__":
    main(*sys.argv[1:4])
