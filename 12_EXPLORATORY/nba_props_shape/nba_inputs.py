"""W161.4: per-game NBA board inputs + realised box scores for admissible games, built the way W160.2-A built them (same recipe, same roster rule).

``load(raw)`` -> dict(model, games) where each game is dict(gid, split 'train'|'test', inp: GameInputs, real: {(side, code): {stat: x}}, home_pts, away_pts).
Window: 2025-26 regular season from 2025-11-01 (PAM exists) to ADMISSIBLE_BEFORE (2026-11-06T01:03Z, GG-2075 floor). train = tip < CUT (2026-02-11 ET, the
cut the means model and PAM ridge are fitted before, W151.5); test = tip >= CUT. The means of a TRAIN game are in-sample for the means model (flagged in the result).
Top ``TOP`` players per team by expected minutes carry legs; a player who did not play has no realised row (DNP dropped, W113.3's survivorship caveat).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import defaultdict
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EX = HERE.parent
REPO = EX.parent
sys.path[:0] = [str(REPO / "src"), str(EX / "nba_board"), str(EX), str(EX / "nba_board_draws")]
import calibrate_w160_2a as C  # noqa: E402  (helpers only; its main() is not run)
import study_a as SA  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_ingest as NI  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import COMPLETION_BUFFER  # noqa: E402
from prediction_market_bot.decision_trees import pam_splits as ps  # noqa: E402
from prediction_market_bot.nba_engine import board_draws_nba as B, engine_v4 as V4, engine_v4_pam as VP, joint as J  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F47  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname  # noqa: E402

CUT, LEAD, ET, TOP = C.CUT, C.LEAD, C.ET, 5
START = pd.Timestamp("2025-11-01", tz="UTC")


def load(raw, limit=None):
    raw = Path(raw)
    tg = SA.load(raw)
    tg = tg[(tg.season_type == "regular-season") & (tg.season <= V4.TRAIN_MAX_SEASON)]
    frame = V4.training_frame(tg)
    tip = pd.to_datetime(frame.tip_earliest, utc=True)
    train = frame[tip < CUT]
    sel = frame[(tip >= START) & (tip < pd.Timestamp(B.ADMISSIBLE_BEFORE))]
    assert tip[sel.index].max() < pd.Timestamp(B.ADMISSIBLE_BEFORE)
    if limit:
        sel = sel.iloc[:: max(1, len(sel) // limit)][:limit]
    base_p, base_c = VP.v4_params(train)
    w151 = C._load_w151()
    tips = {int(g): pd.Timestamp(t).tz_convert("UTC").to_pydatetime() for g, t in zip(frame.index, tip)}
    by_team = w151.build_by_team(raw, tips)
    pam = ps.load_pit("NBA", str(REPO / "qualitative_data" / "pam_pit"))
    nm = json.loads((REPO / "qualitative_data" / "pam_pit" / "nba" / "name_map.json").read_text())

    def x_for(gid, r, lead):
        t = tips[int(gid)]
        row_ts = t - lead
        return VP.game_x(by_team, pam, nm, int(r.home_team), int(r.away_team), row_ts, pd.Timestamp(t).tz_convert("America/New_York").date()), row_ts

    cols = {f: np.full(len(train), np.nan) for f in VP.NAMES}
    rm, rt = np.zeros(len(train)), np.zeros(len(train))
    for i, (gid, r) in enumerate(train.iterrows()):
        m, t = VP.means(base_p, base_c, r)
        rm[i], rt[i] = (r.home_pts - r.away_pts) - m, (r.home_pts + r.away_pts) - t
        if pd.Timestamp(tips[int(gid)]) >= pd.Timestamp("2025-11-01", tz="UTC"):
            for f, v in x_for(gid, r, timedelta(hours=4) + LEAD)[0].items():
                cols[f][i] = v
    model = B.MeansModel(base_p, base_c, VP.fit_shifts(rm, rt, cols, VP.K_RIDGE))

    pb = pd.concat([pd.read_parquet(f) for f in sorted((raw / "player_box").glob("player_box_202[3-6].parquet"))], ignore_index=True)
    pb = pb[pb.season_type_id.astype(str) == "2"]
    pb["mins"] = pb.minutes.map(w151.minutes)
    pb = pb[pb.mins > 0]
    tb = pd.concat([pd.read_parquet(f, columns=["game_id", "team_id", "team_tricode", "side", "points"]) for f in sorted((raw / "team_box").glob("team_box_202[3-6].parquet"))])
    kc = {int(r.team_id): NI.kalshi_code(r.team_tricode) for r in tb.drop_duplicates("team_id").itertuples()}
    tb["gid"] = tb.game_id.astype(int)
    gdate = {g: tips[g].astimezone(ET).date().isoformat() for g in tips}
    games, plrows, stat_of = {}, defaultdict(list), {}
    for gid, g in tb.groupby("gid"):
        if gid not in tips:
            continue
        h, a = g[g.side == "home"].iloc[0], g[g.side == "away"].iloc[0]
        games[gid] = dict(date=gdate[gid], home=kc[int(h.team_id)], away=kc[int(a.team_id)], pts={kc[int(h.team_id)]: float(h.points), kc[int(a.team_id)]: float(a.points)})
    for r in pb.itertuples():
        gid = int(r.game_id)
        if gid not in games:
            continue
        name = f"{r.first_name} {r.family_name}".strip()
        row = dict(name=name, min=float(r.mins), points=float(r.points), rebounds=float(r.rebounds_total), assists=float(r.assists), threes=float(r.three_pointers_made))
        plrows[(kc[int(r.team_id)], name)].append((gdate[gid], row))
        stat_of[(gid, kc[int(r.team_id)], name)] = row
    team_games, appear = defaultdict(list), defaultdict(dict)
    for (tm, name), lst in plrows.items():
        for d, row in lst:
            appear[(tm, d)][name] = row
    for g, v in games.items():
        for tm in (v["home"], v["away"]):
            team_games[tm].append(v["date"])
    for tm in team_games:
        team_games[tm] = sorted(set(team_games[tm]))

    def roster_current(team, before):          # W160.2-A's rule: >= MIN_PRIOR_GAMES appearances in the last 10 team games, mean min >= MIN_MPG, top ROTATION
        prior = [d for d in team_games[team] if d < before][-10:]
        acc = defaultdict(list)
        for d in prior:
            for name, row in appear[(team, d)].items():
                acc[name].append(row)
        out = [(float(np.mean([r["min"] for r in rs])), name, {s_: float(np.mean([r[s_] for r in rs])) for s_ in J.STATS})
               for name, rs in acc.items() if len(rs) >= F47.MIN_PRIOR_GAMES and np.mean([r["min"] for r in rs]) >= F47.MIN_MPG]
        out.sort(key=lambda x: (-x[0], x[1]))
        return out[:F47.ROTATION]

    out, skipped = [], defaultdict(int)
    for gid, r in sel.iterrows():
        gid = int(gid)
        gm = games.get(gid)
        if gm is None:
            skipped["no_store_game"] += 1
            continue
        tp = tips[gid]
        as_of = tp - LEAD
        home, away = gm["home"], gm["away"]
        x, row_ts = x_for(gid, r, LEAD)
        why = "" if x else "pam_missing"
        cur = tg[(tg.season == 2026)]
        done = cur[(cur.team_id.isin([int(r.home_team), int(r.away_team)])) & (cur.tip_latest + COMPLETION_BUFFER <= r.tip_earliest)]
        through = (done.tip_latest + COMPLETION_BUFFER).max().to_pydatetime() if len(done) else as_of - timedelta(days=30)
        ros = {}
        for side, tm in (("home", home), ("away", away)):
            lst = roster_current(tm, gm["date"])
            codes = [(_initial(n) + _norm_surname(n)) for _, n, _ in lst]
            dup = {c for c in codes if codes.count(c) > 1}
            lst = [e for e, c in zip(lst, codes) if c not in dup]
            ros[side] = None if len(lst) < 5 else (tuple(n for _, n, _ in lst), J.JointRoster(tuple(n for _, n, _ in lst), [m for m, _, _ in lst], {s: [mu[s] for _, _, mu in lst] for s in J.STATS}, 114.0))
        if ros["home"] is None or ros["away"] is None:
            skipped["roster_lt5"] += 1
            continue
        stamps = {"team_ratings": ("NBA_EVENTS team_box (v4 as-of ratings)", through),
                  "rotation": ("NBA_EVENTS player_box (games before the ET date)", min(C.et_midnight(tp), row_ts)),
                  "pam": ("pam_pit/nba records (day resolution)", C.et_midnight(tp))}
        inp = B.GameInputs(f"nba:{C.ev_suffix(tp, away, home)}", tp, as_of, B.MeansInput({k: float(r[k]) for k in ("mu_poss", "ppp_h", "ppp_a") + V4.NAMES}, x, why),
                           ros["home"][1], ros["away"][1], ros["home"][0], ros["away"][0], stamps)
        real = {}
        for side, tm in (("home", home), ("away", away)):
            names, jr = ros[side]
            for i in np.argsort(-np.asarray(jr.mpg))[:TOP]:
                row = stat_of.get((gid, tm, names[i]))
                if row is not None:
                    real[(side, _initial(names[i]) + _norm_surname(names[i]))] = {s: row[s] for s in J.STATS}
        out.append(dict(gid=gid, split="train" if pd.Timestamp(tp) < CUT else "test", inp=inp, real=real, home_pts=float(r.home_pts), away_pts=float(r.away_pts), tip=tp.isoformat()))
    return dict(model=model, games=out, skipped=dict(skipped))
