"""NBA engine v4 (W132.4): v3 plus the MATCHUP factor class, inside the game means.

v4 = v3 (availability + lineup) + seven team-vs-team inputs that move the simulated margin and total:
the offence's shot mix against the opponent's allowed shot mix, perimeter and interior defence split, and a pace interaction.
Every input is as of the game date, built from completed prior games only (``ratings.add_ratings`` predicate: a game counts when
``tip_latest + COMPLETION_BUFFER <= tip_earliest`` of the game priced), shrunk with K = 10 to the previous season, and measured
against the previous season's league mean. Nothing in v1-v3 is edited: v4 reuses ``engine_v3.game_means`` with a longer factor list.

What this is not: true shot-zone data. The repo holds a single 2025-26 zone snapshot (not point-in-time for any training season), so
zones are proxied by the 3PA share and the 3P% / 2P% a team allows. That gap is registered (GG in GOVERNANCE_GAP_LOG).

Training rule (W132.4): fitting uses seasons <= 2025-26 only (store label 2026); ``assert_training_frame`` raises on anything later.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd

from . import engine_v2 as V, engine_v3 as V3, ratings as R

K = 10.0
TRAIN_MAX_SEASON = 2026                    # store label for 2025-26 (end-year); 2027 = 2026-27 is forward-only
TRAIN_CUTOFF = pd.Timestamp("2026-06-30")  # no training row may be dated after this

# per-team-game stats the matchup class is built from (own offence ``*3``/``*2`` and what the opponent shot against the team)
SHOT_STATS = ("r3", "or3", "p3", "op3", "p2", "op2")
MATCH_STATS = ("pace",) + SHOT_STATS

# name -> (target, description); ``d_`` = home - away shifts the margin, ``s_`` = home + away shifts the total
FACTORS: Dict[str, Tuple[str, str]] = {
    "d_mix": ("margin", "home - away: (offence 3PA share - lg) x (opponent's allowed 3PA share - lg)"),
    "s_mix": ("total", "home + away of the same shot-mix interaction"),
    "d_perim": ("margin", "home - away: matchup 3PA volume x 3 x (offence 3P% + opponent's allowed 3P% - 2 lg)"),
    "s_perim": ("total", "home + away of the perimeter term"),
    "d_int": ("margin", "home - away: matchup 2PA volume x 2 x (offence 2P% + opponent's allowed 2P% - 2 lg)"),
    "s_int": ("total", "home + away of the interior term"),
    "s_pace": ("total", "(home pace - lg) x (away pace - lg)"),
}
NAMES = tuple(FACTORS)


def game_stats(tg: pd.DataFrame) -> pd.DataFrame:
    """Add the per-team-game shot-profile stats (needs the SHOT_COLS box columns and their ``opp_`` twins)."""
    need = ["field_goals_made", "field_goals_attempted", "three_pointers_made", "three_pointers_attempted"]
    miss = [c for c in need + ["opp_" + c for c in need] if c not in tg.columns]
    if miss:
        raise ValueError(f"team-game table lacks shot-profile columns: {miss}")
    g = tg.copy()
    for pre, o in (("", ""), ("o", "opp_")):
        fga, f3a = g[o + "field_goals_attempted"], g[o + "three_pointers_attempted"]
        with np.errstate(invalid="ignore", divide="ignore"):
            g[pre + "r3"] = f3a / fga
            g[pre + "p3"] = g[o + "three_pointers_made"] / f3a
            g[pre + "p2"] = (g[o + "field_goals_made"] - g[o + "three_pointers_made"]) / (fga - f3a)
    return g


def _term(off: dict, dfn: dict, lg: dict) -> Tuple[float, float, float]:
    """(mix, perim, interior) for one offence against one defence."""
    vol3 = 0.5 * (off["r3"] + dfn["or3"])
    mix = (off["r3"] - lg["r3"]) * (dfn["or3"] - lg["r3"])
    perim = vol3 * 3.0 * ((off["p3"] - lg["p3"]) + (dfn["op3"] - lg["op3"]))
    inte = (1.0 - vol3) * 2.0 * ((off["p2"] - lg["p2"]) + (dfn["op2"] - lg["op2"]))
    return mix, perim, inte


def matchup_x(h: dict, a: dict, lg: dict) -> Dict[str, float]:
    """The seven factors for one game from as-of team profiles ``h`` (home) and ``a`` (away) and the league reference ``lg``."""
    mh, ph, ih = _term(h, a, lg)     # home offence vs away defence
    ma, pa, ia = _term(a, h, lg)     # away offence vs home defence
    return dict(d_mix=mh - ma, s_mix=mh + ma, d_perim=ph - pa, s_perim=ph + pa, d_int=ih - ia, s_int=ih + ia,
                s_pace=(h["pace"] - lg["pace"]) * (a["pace"] - lg["pace"]))


def profile_asof(tg: pd.DataFrame, team_id, season: int, cut: pd.Timestamp, k: float = K) -> dict:
    """As-of profile of one team for a game starting at ``cut`` (live path). ``tg`` must already carry ``game_stats`` columns.
    Same formula as ``ratings.add_ratings`` over MATCH_STATS (tested equal)."""
    from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import COMPLETION_BUFFER
    prev = tg[tg["season"] == season - 1]
    cur = tg[(tg["team_id"] == team_id) & (tg["season"] == season) & ((tg["tip_latest"] + COMPLETION_BUFFER) <= cut)]
    out = {}
    for c in MATCH_STATS:
        pt = prev.loc[prev["team_id"] == team_id, c]
        prior = float(pt.mean()) if len(pt) else float(prev[c].mean())
        out[c] = (float(cur[c].sum()) + k * prior) / (len(cur) + k)
    out["n_prior"] = int(len(cur))
    return out


def league_ref(tg: pd.DataFrame, season: int) -> dict:
    """Previous season's league mean of each stat: a reference fixed before the season starts."""
    prev = tg[tg["season"] == season - 1]
    if prev.empty:
        raise ValueError(f"no season {season - 1} in the table: v4 cannot price season {season}")
    return {c: float(prev[c].mean()) for c in MATCH_STATS}


def assert_training_frame(df: pd.DataFrame, *, season_col: str = "season", date_col: str = "tip_earliest") -> None:
    """Raise on any row that would let 2026-27 (or any post-2026-06-30) data into a fit."""
    if season_col in df.columns and (df[season_col] > TRAIN_MAX_SEASON).any():
        raise ValueError(f"training frame holds season > {TRAIN_MAX_SEASON} (post-2025-26) rows")
    if date_col in df.columns:
        d = pd.to_datetime(df[date_col])
        if d.dt.tz is not None:
            d = d.dt.tz_convert("UTC").dt.tz_localize(None)
        if (d > TRAIN_CUTOFF).any():
            raise ValueError(f"training frame holds rows dated after {TRAIN_CUTOFF.date()}")


def training_frame(tg: pd.DataFrame, k: float = K) -> pd.DataFrame:
    """One row per training game: v2-core means, realised scores (labels), and the seven matchup columns, all as of the tip.

    Seasons <= TRAIN_MAX_SEASON with a previous season in the table only; raises if anything later is passed in."""
    assert_training_frame(tg)
    tg = game_stats(tg)
    core = R.game_inputs(R.add_ratings(tg, k=k))
    hat = R.add_ratings(tg, k=k, stats=MATCH_STATS)
    hat = hat.set_index(["game_id", "side"])
    lg = {s: {c: float(tg.loc[tg["season"] == s - 1, c].mean()) for c in MATCH_STATS} for s in sorted(tg["season"].unique())
          if (tg["season"] == s - 1).any()}
    rows = []
    for gid, g in core.iterrows():
        if g["season"] not in lg or (gid, "home") not in hat.index or (gid, "away") not in hat.index:
            continue
        h = {c: hat.at[(gid, "home"), c + "_hat"] for c in MATCH_STATS}
        a = {c: hat.at[(gid, "away"), c + "_hat"] for c in MATCH_STATS}
        x = matchup_x(h, a, lg[g["season"]])
        if all(np.isfinite(v) for v in x.values()):
            rows.append(dict(game_id=gid, **x))
    out = core.join(pd.DataFrame(rows).set_index("game_id"), how="inner")
    out = out[out["season_type"] == "regular-season"]
    assert_training_frame(out)
    return out


def fit(frame: pd.DataFrame, v3_art: dict) -> dict:
    """Fit the matchup shifts on the residuals of the v2-core means (the v3 availability factors are NOT in this frame: the v3
    training parquet is not rebuildable, so v4's shifts assume orthogonality to them - registered as unverified)."""
    assert_training_frame(frame)
    cols = {f: frame[f].to_numpy(float) for f in NAMES}
    mu_h = (frame["mu_poss"] * frame["ppp_h"] / 100.0).to_numpy()
    mu_a = (frame["mu_poss"] * frame["ppp_a"] / 100.0).to_numpy()
    centers = V3.fit_centers(cols)
    cen = {f: centers.mean and cols[f] - centers.mean[f] for f in NAMES}
    mf = [f for f in NAMES if FACTORS[f][0] == "margin"]
    tf = [f for f in NAMES if FACTORS[f][0] == "total"]
    hp, ap = frame["home_pts"].to_numpy(), frame["away_pts"].to_numpy()
    p = V.fit_params(mu_h, mu_a, hp, ap, cen, mf, tf)
    p0 = V.fit_params(mu_h, mu_a, hp, ap)
    return dict(shift_margin=p.shift_margin, shift_total=p.shift_total, centers=centers.mean,
                n_train_games=int(len(frame)), train_seasons=sorted(int(s) for s in frame["season"].unique()),
                train_max_tip=str(pd.to_datetime(frame["tip_earliest"]).max()),
                sd_margin_core=p0.sd_margin, sd_margin_matchup=p.sd_margin, sd_total_core=p0.sd_total, sd_total_matchup=p.sd_total,
                base_v3_sha256=v3_art["sha256"], K=K, factors=list(NAMES), version="v4-matchup-1")


def seal(body: dict) -> dict:
    body = {k: v for k, v in body.items() if k != "sha256"}
    body["sha256"] = hashlib.sha256(json.dumps(body, sort_keys=True, indent=1).encode()).hexdigest()
    return body


def load_frozen(path: Path, v3_art: dict) -> dict:
    """Load the v4 matchup artifact, verify its own hash and that it was fitted against THIS v3 artifact."""
    art = json.loads(Path(path).read_text())  # ledger-read-ok: frozen model / map / table committed to git (4-200 kB), changes only through a PR
    want = art.pop("sha256")
    got = hashlib.sha256(json.dumps(art, sort_keys=True, indent=1).encode()).hexdigest()
    if got != want:
        raise ValueError(f"frozen v4 artifact hash mismatch: file {want[:16]} != computed {got[:16]}")
    if art["base_v3_sha256"] != v3_art["sha256"]:
        raise ValueError("v4 artifact was fitted against a different v3 artifact")
    art["sha256"] = want
    return art


def build_model(v3_art: dict, v4_art: dict):
    """(V2Params, Centers): the v3 model with the matchup shifts and centres appended. Platt, hca, tbias and SDs stay v3's."""
    prm = v3_art["params"]
    p = V.V2Params(hca=prm["hca"], tbias=prm["tbias"], sd_margin=prm["sd_margin"], sd_total=prm["sd_total"],
                   shift_margin={**prm["shift_margin"], **v4_art["shift_margin"]},
                   shift_total={**prm["shift_total"], **v4_art["shift_total"]},
                   platt={f: tuple(v) for f, v in prm["platt"].items()})
    return p, V3.Centers({**v3_art["centers"], **v4_art["centers"]})
