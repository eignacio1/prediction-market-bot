"""W136.3 fit: parameters for the NFL v3 drive simulation (EXP-NFLD1-001). Writes src/.../nfl_engine/v3_params.json.

Source: nflverse pbp, regular season, seasons FIT_FIRST..FIT_LAST (2026 is never read: forward rows stay out of sample).
Realised weather (the pbp wind / temp / roof / weather text) is used HERE ONLY, to learn effect sizes on past games. Every
effect is then applied to a FORECAST at pricing time, scaled by kappa = slope of realised exposure on forecast exposure
(backfill overlap), because a coefficient learned on the realised value is too big for a noisy forecast.
Matchup crosses come from matchup_cross.MatchupBook, built from games strictly before (season, week).
Usage: python3 fit_params.py <pbp_dir> [out_json]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine.matchup_cross import MatchupBook, build_team_games  # noqa: E402

FIT_FIRST, FIT_LAST = 2013, 2025       # 2011-12 only feed matchup priors
LOAD_FIRST = 2011
NQ = 400                               # quantile points per yardage bank
COLS = ["season", "week", "game_id", "season_type", "home_team", "posteam", "defteam", "play_type", "down", "ydstogo",
        "yardline_100", "game_seconds_remaining", "half_seconds_remaining", "qtr", "score_differential", "yards_gained",
        "sack", "qb_hit", "interception", "fumble_lost", "complete_pass", "epa", "success", "penalty", "qb_kneel",
        "qb_spike", "wind", "temp", "roof", "weather", "punt_attempt", "field_goal_attempt", "field_goal_result",
        "kick_distance", "drive", "fixed_drive", "touchdown", "return_yards", "kickoff_attempt", "two_point_attempt",
        "extra_point_attempt", "extra_point_result", "drive_start_yard_line", "play_id", "penalty_team", "penalty_yards"]
FEATURES_PASS = ["d2", "d3", "d4", "lty", "d3lty", "yl", "diff", "late", "latediff", "wind", "cold", "precip", "xp", "xr"]


def exposures(wind, temp, roof, precip) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(wind_ex, cold_ex, precip_flag) -- one definition shared with board_v3. Indoor roofs zero everything."""
    wind, temp, precip = (np.asarray(x, float) for x in (wind, temp, precip))
    indoor = np.isin(np.asarray(roof, dtype=object), ["dome", "closed"])
    w = np.where(indoor, 0.0, np.nan_to_num(np.maximum(wind - 10.0, 0.0) / 10.0))
    c = np.where(indoor, 0.0, np.nan_to_num(np.maximum(50.0 - temp, 0.0) / 10.0))
    p = np.where(indoor, 0.0, np.nan_to_num(precip))
    return w, c, p


def fit_logit(X: np.ndarray, y: np.ndarray, l2: float = 1.0, iters: int = 30) -> np.ndarray:
    """Ridge logistic by Newton; intercept is column 0 and unpenalised."""
    b = np.zeros(X.shape[1])
    pen = np.full(X.shape[1], l2)
    pen[0] = 0.0
    for _ in range(iters):
        z = np.clip(X @ b, -30, 30)
        p = 1 / (1 + np.exp(-z))
        g = X.T @ (p - y) + pen * b
        H = (X * (p * (1 - p))[:, None]).T @ X + np.diag(pen) + 1e-9 * np.eye(len(b))
        step = np.linalg.solve(H, g)
        b -= step
        if np.abs(step).max() < 1e-7:
            break
    return b


def quantiles(v: np.ndarray, n: int = NQ) -> list[float]:
    return [round(float(x), 3) for x in np.quantile(v, (np.arange(n) + 0.5) / n)]


def load(pbp_dir: Path) -> pd.DataFrame:
    parts = []
    for s in range(LOAD_FIRST, FIT_LAST + 1):
        f = pbp_dir / f"pbp_{s}.parquet"
        if not f.exists():
            continue
        d = pd.read_parquet(f)
        d = d[[c for c in COLS if c in d.columns]]
        d["season"] = s
        parts.append(d)
    return pd.concat(parts, ignore_index=True)


def main(pbp_dir: Path, out: Path) -> None:
    pb = load(pbp_dir)
    pb = pb[pb.season_type == "REG"].copy()
    tg = build_team_games(pb.assign(sack=pb.sack.fillna(0), qb_hit=pb.qb_hit.fillna(0)))
    book = MatchupBook(tg)
    # --- point-in-time matchup crosses per (season, week, off, def)
    keys = pb[["season", "week", "posteam", "defteam"]].dropna().drop_duplicates()
    rows = []
    for s, w, o, d in keys.itertuples(index=False):
        rows.append((s, w, o, d, book.cross(int(s), int(w), o, d, "pass"), book.cross(int(s), int(w), o, d, "rush"),
                     book.cross(int(s), int(w), o, d, "pressure")))
    cr = pd.DataFrame(rows, columns=["season", "week", "posteam", "defteam", "xp", "xr", "xk"])
    pb = pb.merge(cr, on=["season", "week", "posteam", "defteam"], how="left")
    # --- realised weather exposure per game (TRAINING ONLY)
    txt = pb.weather.fillna("").str.lower()
    pb["precip_real"] = txt.str.contains(r"rain|snow|shower|drizzle|sleet|storm").astype(float)
    pb["wind_ex"], pb["cold_ex"], pb["precip_ex"] = exposures(pb.wind, pb.temp, pb.roof, pb.precip_real)
    pb["wind"], pb["cold"], pb["precip"] = pb.wind_ex, pb.cold_ex, pb.precip_ex
    f = pb[(pb.season >= FIT_FIRST) & pb.xp.notna()].copy()

    # ---------------- play-calling: pass probability on 1st-4th down scrimmage plays
    sc = f[f.play_type.isin(["pass", "run"]) & f.down.between(1, 4) & (f.qb_kneel.fillna(0) == 0) & (f.qb_spike.fillna(0) == 0)
           & f.yardline_100.notna() & f.score_differential.notna() & f.half_seconds_remaining.notna()].copy()
    sc["y"] = (sc.play_type == "pass").astype(float)
    def feats(d):
        late = ((d.qtr >= 4) & (d.game_seconds_remaining <= 900)).astype(float)
        diff = np.clip(d.score_differential, -21, 21) / 10.0
        lty = np.log(np.maximum(d.ydstogo, 1))
        return np.column_stack([np.ones(len(d)), d.down == 2, d.down == 3, d.down == 4, lty, (d.down == 3) * lty,
                                d.yardline_100 / 100.0, diff, late, late * diff, d.wind, d.cold, d.precip, d.xp * 10, d.xr * 5]).astype(float)
    Xp = feats(sc)
    beta_pass = fit_logit(Xp, sc.y.to_numpy())

    # ---------------- pass outcomes (dropbacks)
    pa = sc[sc.y == 1].copy()
    X0 = lambda d: np.column_stack([np.ones(len(d)), d.wind, d.cold, d.precip, d.xp * 10, d.xk * 10]).astype(float)  # noqa: E731
    pa["sack_"] = pa.sack.fillna(0)
    b_sack = fit_logit(X0(pa), pa.sack_.to_numpy())
    att = pa[pa.sack_ == 0]
    b_int = fit_logit(X0(att), att.interception.fillna(0).to_numpy())
    att2 = att[att.interception.fillna(0) == 0]
    b_cmp = fit_logit(X0(att2), att2.complete_pass.fillna(0).to_numpy())
    cmp_ = att2[att2.complete_pass.fillna(0) == 1]
    ycmp = cmp_.yards_gained.to_numpy(float)
    # mean-yards shift regression (OLS) on weather + cross
    def ols(d, y, cols):
        X = np.column_stack([np.ones(len(d))] + [d[c].to_numpy(float) * k for c, k in cols])
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        return [float(x) for x in b[1:]]
    sh_cmp = ols(cmp_, ycmp, [("wind", 1), ("cold", 1), ("precip", 1), ("xp", 10)])
    # sack yards, incompletion has 0 yards
    ysack = pa[pa.sack_ == 1].yards_gained.to_numpy(float)

    # ---------------- runs
    ru = sc[(sc.y == 0) & sc.yards_gained.notna()].copy()
    yrun = ru.yards_gained.to_numpy(float)
    b_fum = fit_logit(np.column_stack([np.ones(len(ru)), ru.wind, ru.cold, ru.precip]).astype(float), ru.fumble_lost.fillna(0).to_numpy())
    sh_run = ols(ru, yrun, [("wind", 1), ("cold", 1), ("precip", 1), ("xr", 10)])

    # ---------------- kicks, starts, clock
    pu = f[(f.punt_attempt == 1) & f.kick_distance.notna()]
    ypunt = (pu.kick_distance - pu.return_yards.fillna(0)).to_numpy(float)
    fg = f[(f.field_goal_attempt == 1) & f.kick_distance.notna()].copy()
    fgb = fit_logit(np.column_stack([np.ones(len(fg)), fg.kick_distance / 10.0, (fg.kick_distance / 10.0) ** 2]).astype(float),
                    (fg.field_goal_result == "made").astype(float).to_numpy())
    xp_ = f[(f.extra_point_attempt == 1)]
    p_xp = float((xp_.extra_point_result == "good").mean())
    ds = f[f.fixed_drive.notna() & f.play_type.isin(["pass", "run"])].sort_values(["game_id", "play_id"]).groupby(["game_id", "fixed_drive"], as_index=False).first()
    ystart = ds.yardline_100.dropna().to_numpy(float)
    ystart = ystart[(ystart > 0) & (ystart < 100)]
    s = f.sort_values(["game_id", "play_id"]).copy()
    s["dt"] = s.game_seconds_remaining - s.groupby("game_id").game_seconds_remaining.shift(-1)
    s["same_q"] = s.qtr == s.groupby("game_id").qtr.shift(-1)
    s = s[s.same_q & s.dt.between(1, 60) & s.play_type.isin(["pass", "run"])]
    clk = {"run": quantiles(s[s.play_type == "run"].dt.to_numpy(float), 80),
           "pass_inc": quantiles(s[(s.play_type == "pass") & (s.complete_pass.fillna(0) == 0) & (s.sack.fillna(0) == 0)].dt.to_numpy(float), 80),
           "pass_cmp": quantiles(s[(s.play_type == "pass") & (s.complete_pass.fillna(0) == 1)].dt.to_numpy(float), 80),
           "sack": quantiles(s[s.sack.fillna(0) == 1].dt.to_numpy(float), 80)}

    # ---------------- penalty no-plays: rate per snap, signed advance for the offence, clock
    npl = f[(f.play_type == "no_play") & (f.penalty.fillna(0) == 1) & f.penalty_yards.notna() & f.down.between(1, 4)].copy()
    adv = np.where(npl.penalty_team == npl.defteam, npl.penalty_yards, -npl.penalty_yards).astype(float)
    p_pen = float(len(npl) / (len(npl) + len(sc)))
    nps = f.sort_values(["game_id", "play_id"]).copy()
    nps["dt"] = nps.game_seconds_remaining - nps.groupby("game_id").game_seconds_remaining.shift(-1)
    nps = nps[(nps.play_type == "no_play") & (nps.penalty.fillna(0) == 1) & nps.dt.between(1, 60)]
    clk["pen"] = quantiles(nps.dt.to_numpy(float), 80)

    # ---------------- forecast attenuation kappa (backfill overlap with realised conditions)
    fd = ROOT / "src/prediction_market_bot/decision_trees/filter_data"
    bf = pd.read_csv(fd / "nfl_weather_backfill.csv")
    sch = pd.read_csv(fd / "nfl_schedule.csv")
    g = pb.groupby(["season", "week", "home_team"], as_index=False).agg(rw=("wind_ex", "first"), rc=("cold_ex", "first"),
                                                                       roof=("roof", "first"), rp=("precip_ex", "first"))
    g = g.rename(columns={"home_team": "home"})
    # the schedule frame names the Rams / Raiders etc. by the same abbreviations nflverse pbp uses in all but a few seasons
    m = sch.merge(bf, on=["stadium_id", "kickoff_utc"], how="inner").merge(g, on=["season", "week", "home"], how="inner", suffixes=("_f", "_r"))
    m = m[~m.roof_f.isin(["dome", "closed"])]
    # g carries pbp realised columns named wind/temp/precip; backfill forecast columns carry *_f? resolve explicitly
    fw, fc, fp = exposures(m.wind_mph, m.temp_f, m.roof_f, (m.precip_mm >= 0.3).astype(float))
    rw, rc, rp = m.rw.to_numpy(float), m.rc.to_numpy(float), m.rp.to_numpy(float)   # realised exposures, already built
    kappa = {}
    for name, fx, rx in (("wind", fw, rw), ("cold", fc, rc), ("precip", fp, rp)):
        ok = np.isfinite(fx) & np.isfinite(rx)
        kappa[name] = round(float((fx[ok] * rx[ok]).sum() / max((fx[ok] ** 2).sum(), 1e-9)), 4) if ok.sum() > 30 else 1.0
    kappa["n_overlap"] = int(len(m))

    params = {
        "fit": {"first": FIT_FIRST, "last": FIT_LAST, "n_play_calls": int(len(sc)), "n_pass": int(sc.y.sum())},
        "features_pass": FEATURES_PASS,
        "beta_pass": [round(float(x), 5) for x in beta_pass],
        "b_sack": [round(float(x), 5) for x in b_sack], "b_int": [round(float(x), 5) for x in b_int],
        "b_cmp": [round(float(x), 5) for x in b_cmp], "b_fum": [round(float(x), 5) for x in b_fum],
        "shift_cmp": sh_cmp, "shift_run": sh_run,
        "bank_cmp": quantiles(ycmp), "bank_run": quantiles(yrun), "bank_sack": quantiles(ysack, 100),
        "bank_punt": quantiles(ypunt, 100), "bank_start": quantiles(ystart, 100),
        "p_pen": round(p_pen, 5), "bank_pen": quantiles(adv, 100),
        "fg_beta": [round(float(x), 5) for x in fgb], "p_xp": round(p_xp, 4), "clock": clk,
        "kappa": kappa, "cross_scale": {"xp": 10, "xr": 5, "xk": 10},
    }
    # the fence keeps exploratory writes inside 12_EXPLORATORY; the frozen copy is then copied to src/.../v3_params.json by hand (cp)
    out = safe_out(out)
    out.write_text(json.dumps(params, separators=(",", ":")))
    print(json.dumps({k: v for k, v in params.items() if not k.startswith("bank") and k != "clock"}, indent=1)[:3500])
    print("bytes", out.stat().st_size)


if __name__ == "__main__":
    pdir = Path(sys.argv[1])
    outp = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "v3_params.json"
    main(pdir, outp)
