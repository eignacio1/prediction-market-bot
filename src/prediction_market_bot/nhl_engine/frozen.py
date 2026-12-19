"""NHL engine: the frozen fit and the upcoming-game feature row (W163.5, closes GG-2090; DEPTH D6 / BREADTH B4).

Two jobs, both point in time:

1. ``fit_artifact`` (run ONCE, off the box, by ``12_EXPLORATORY/nhl_board_inputs/fit_frozen.py``): fits the engine on seasons BEFORE 2026-27
   only (store season labels are start years, so seasons <= 2025) and writes ``models/nhl_engine_board_v1.json`` + ``.sha256``. Hard Rule 4: the
   artifact is frozen; nothing refits it in production. It carries the Poisson-GLM coefficients, the shared-factor dispersion ``k``, the home share
   of OT/SO tie-breaks, the tie-odds tilt, the xG logistic coefficients (one model per season the box scores: 2025 fit on seasons < 2025, 2026 fit
   on seasons < 2026, exactly how ``inputs.xg_by_season`` scored them in the fit frame), and the measured regulation goal share by period.
   The in-season ``model.level_adjust`` recalibration is NOT applied (it needs the current season's results folded in; stamped ``level_adjust: off``).

2. ``UpcomingRows`` (runs on the box): reads the two seasons the box keeps (``nhl_event_store.store_seasons``), scores shots with the frozen xG
   models, builds the team-game table of FINISHED games (start + COMPLETION_BUFFER <= as_of), appends a zero placeholder team-game row at the
   game's tip, and runs ``inputs.game_features``. That function reads each row's features before folding its outcome in, so the placeholder's
   features contain exactly the finished games and nothing else (tested: a game's features do not change when its own result is added).
   One placeholder per call, never several: a team's second upcoming game must not see the first one's zeros.

Applies to regular-season NHL games (``emit_game_draws`` refuses playoff overtime). Does not apply to a game missing from the store's schedule,
or whose team has no finished game in the kept seasons (counted skips, never a default).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from . import inputs as I
from .model import Fitted

ROOT = Path(__file__).resolve().parents[3]
ARTIFACT = ROOT / "models" / "nhl_engine_board_v1.json"
ARTIFACT_ID = "nhl_engine_board_v1"
FIT_THROUGH_SEASON = 2025          # last store season in the fit (2025-26); 2026-27 is the season being priced
XG_FIRST = 2022                    # first scored season; 2021 is the xG burn-in (w97_4_build)
COMPLETION_BUFFER = timedelta(hours=4)   # a game that started 4 h ago is final (regulation + OT + shootout) for the purposes of the feature cut
# Kalshi ticker codes -> the NHL store / Muse codes (the four that differ)
KALSHI_TO_STORE = {"LA": "LAK", "NJ": "NJD", "SJ": "SJS", "TB": "TBL"}
EV_COLS = ["game_id", "season", "type", "period_type", "period", "sort_order", "time_in_period_s", "x", "y", "owner_is_home", "shot_type",
           "home_skaters", "away_skaters", "home_goalie", "away_goalie"]
BOX_COLS = ["game_id", "team_id", "player_id", "group", "starter", "goals_against", "shots_against"]


def store_code(kalshi: str) -> str:
    return KALSHI_TO_STORE.get(kalshi, kalshi)


def _utc(x) -> datetime:
    if isinstance(x, datetime):
        return x if x.tzinfo else x.replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(str(x).replace("Z", "+00:00")).astimezone(timezone.utc)


# ------------------------------------------------------------------ the artifact
def canonical_sha(body: dict) -> str:
    b = {k: v for k, v in body.items() if k != "sha256"}
    return hashlib.sha256(json.dumps(b, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@dataclass
class Frozen:
    fit: Fitted
    xg: dict                     # {season: (coef ndarray, intercept)}
    period_shares: tuple
    fit_id: str
    sha256: str
    meta: dict


def load_frozen(path: Optional[Path] = None, expect_sha: Optional[str] = None) -> Frozen:
    p = Path(path or ARTIFACT)
    body = json.loads(p.read_text())  # ledger-read-ok: the frozen artifact, a few KB
    sha = canonical_sha(body)
    if body.get("sha256") != sha:
        raise ValueError(f"{p.name}: stored sha256 {body.get('sha256')} != content {sha} (the frozen artifact was edited)")
    side = p.with_suffix(".sha256")
    if side.exists() and side.read_text().split()[0] != sha:  # ledger-read-ok: the frozen artifact, a few KB
        raise ValueError(f"{side.name} disagrees with {p.name}")
    if expect_sha and expect_sha != sha:
        raise ValueError(f"frozen artifact is {sha}, expected {expect_sha}")
    f = body["fit"]
    fit = Fitted(np.asarray(f["coef"], float), float("inf") if f["k"] is None else float(f["k"]), float(f["p_home_ot"]), float(f["tie_odds"]))
    xg = {int(s): (np.asarray(m["coef"], float), float(m["intercept"])) for s, m in body["xg_models"].items()}
    return Frozen(fit, xg, tuple(body["period_shares"]), f"{body['id']}@{sha[:12]}", sha, body)


# ------------------------------------------------------------------ reading the store
def read_tables(root, seasons, ev_cols=EV_COLS, box_cols=BOX_COLS):
    root = Path(root)
    rd = lambda n, cols=None: [pd.read_parquet(root / f"{n}_{s}.parquet", columns=cols) for s in seasons if (root / f"{n}_{s}.parquet").exists()]  # noqa: E731
    g, ev, bx = rd("games"), rd("events", ev_cols), rd("box_players", box_cols)
    if not g:
        raise FileNotFoundError(f"no games_<season>.parquet for {list(seasons)} under {root}")
    return pd.concat(g, ignore_index=True), pd.concat(ev, ignore_index=True), pd.concat(bx, ignore_index=True)


def xg_apply(s: pd.DataFrame, xg: dict) -> pd.DataFrame:
    """Score shots with the frozen per-season logistic models (a season with no model is an error: never scored by a model that saw it)."""
    out = []
    for t in sorted(s["season"].unique()):
        if int(t) not in xg:
            raise KeyError(f"no frozen xG model for season {t}")
        coef, b = xg[int(t)]
        part = s[s["season"] == t].copy()
        part["xg"] = 1.0 / (1.0 + np.exp(-(I.design(part) @ coef + b)))
        out.append(part)
    return pd.concat(out, ignore_index=True)


def finished(g: pd.DataFrame, as_of=None) -> pd.DataFrame:
    g = g[g["game_type"].isin([2, 3]) & g["game_state"].isin(["OFF", "FINAL"])].copy()
    g["game_id"] = g["game_id"].astype("int64")
    if as_of is not None:
        g = g[pd.to_datetime(g["start_time_utc"], utc=True) + COMPLETION_BUFFER <= pd.Timestamp(_utc(as_of))]
    return g


# ------------------------------------------------------------------ fit (off the box, once)
def fit_artifact(root, out: Optional[Path] = None, built_utc: Optional[str] = None) -> dict:
    """Fit on seasons <= FIT_THROUGH_SEASON and return the artifact body (written by the caller). Deterministic for a given store."""
    from sklearn.linear_model import LogisticRegression
    from . import model
    seasons = list(range(2021, FIT_THROUGH_SEASON + 1))
    g, ev, bx = read_tables(root, seasons)
    g = finished(g)
    ev = ev[ev["game_id"].isin(g["game_id"])]
    shots = I.shots(ev)
    # the xG models the box will use: season t scored by a model fit on seasons < t (identical to inputs.xg_by_season)
    xgm = {}
    for t in (2025, 2026):
        tr = shots[shots["season"] < t]
        m = LogisticRegression(C=1.0, max_iter=500).fit(I.design(tr), tr["goal"])
        xgm[str(t)] = {"coef": [float(c) for c in m.coef_[0]], "intercept": float(m.intercept_[0]),
                       "train_seasons": [int(x) for x in sorted(tr["season"].unique())], "n_shots": int(len(tr))}
    sx = I.xg_by_season(shots, XG_FIRST)
    g = g[g["season"] >= XG_FIRST]
    sx = sx[sx["game_id"].isin(g["game_id"])]
    tg = I.team_game_table(g, sx, ev[ev["game_id"].isin(g["game_id"])])
    fr = I.game_features(tg, I.previous_starter_gsax(g, bx, sx))
    meta = g[["game_id", "game_type", "home_score", "away_score"]]
    fr = fr.merge(meta, on="game_id", how="left")
    reg = tg[["game_id", "is_home", "reg_goals"]].pivot(index="game_id", columns="is_home", values="reg_goals")
    reg = reg.set_axis(["reg_h" if c else "reg_a" for c in reg.columns], axis=1)
    fr = fr.merge(reg.reset_index(), on="game_id", how="left")
    tr = fr[(fr["game_type"] == 2) & fr["reg_h"].notna() & fr["home_score"].notna()].reset_index(drop=True)
    hw = (tr["home_score"] > tr["away_score"]).to_numpy()
    m = model.fit(tr, tr["reg_h"].to_numpy(), tr["reg_a"].to_numpy(), hw)
    # regulation goals by period, regular season, seasons in the fit
    rg = ev[(ev["type"] == "goal") & (ev["period_type"] == "REG") & ev["game_id"].isin(g.loc[g["game_type"] == 2, "game_id"])]
    byp = rg.groupby("period").size().reindex([1, 2, 3]).fillna(0).to_numpy(float)
    from .board_draws_v1 import fit_period_shares
    shares = fit_period_shares([byp])
    body = {"id": ARTIFACT_ID, "built_utc": built_utc or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "doc": "Frozen NHL engine fit for the board producer (W163.5, GG-2090). Hard Rule 4: never refit in production.",
            "training_window": {"store_seasons": seasons, "xg_burn_in": [2021], "glm_seasons": [int(x) for x in sorted(tr["season"].unique())],
                                "regular_season_games": int(len(tr)), "last_game_start_utc": str(tr["start"].max()),
                                "note": "season labels are start years: 2025 = 2025-26; 2026-27 is the season priced and is not in the fit"},
            "fit": {"coef": [float(c) for c in m.coef], "k": None if not np.isfinite(m.k) else float(m.k), "p_home_ot": float(m.p_home_ot),
                    "tie_odds": float(m.tie_odds), "features": model.FEATS},
            "xg_models": xgm, "period_shares": [float(x) for x in shares],
            "period_goals": [int(x) for x in byp],
            "game_features_params": {"half_life": 40.0, "prior_sec": 10800.0, "defaults": "inputs.game_features signature"},
            "level_adjust": "off"}
    body["sha256"] = canonical_sha(body)
    if out:
        out = Path(out)
        out.write_text(json.dumps(body, indent=1, sort_keys=True) + "\n")
        out.with_suffix(".sha256").write_text(f"{body['sha256']}  {out.name}\n")
    return body


# ------------------------------------------------------------------ the upcoming-game row (on the box)
def _event_chunks(path, want: set, rows: int = 12000):
    """Stream one events parquet as DataFrames of whole games (a game's rows are contiguous in the file; checked per chunk: a game that reappears
    after its block closed raises). Only games in ``want``. Peak memory is a few batches, not the season."""
    import pyarrow.parquet as pq
    done: set = set()
    buf: list = []
    n = 0

    def emit(df):
        gids = set(df["game_id"].unique())
        if gids & done:
            raise ValueError(f"{Path(path).name}: events of a game are not contiguous; refusing to chunk")
        done.update(gids)
        return df

    for b in pq.ParquetFile(path).iter_batches(batch_size=8000, columns=EV_COLS):
        df = b.to_pandas()
        df = df[df["game_id"].isin(want)]
        if len(df):
            buf.append(df)
            n += len(df)
        if n >= rows and len(buf):
            cur = pd.concat(buf, ignore_index=True)
            last = cur["game_id"].iloc[-1]                      # the block still open at the tail
            tail = cur["game_id"] == last
            yield emit(cur[~tail])
            buf, n = [cur[tail]], int(tail.sum())
    if buf:
        yield emit(pd.concat(buf, ignore_index=True))




class UpcomingRows:
    """Compacts the kept seasons ONCE per process into per-game aggregates (team-game table, xG faced per side, goalie starters) in streamed chunks of
    whole games (``_event_chunks``), drops the raw events, then ``row_for`` builds the one-row feature frame of an upcoming game as of ``as_of``.
    The per-game aggregates do not depend on the cut: ``as_of`` filters finished games afterwards."""

    def __init__(self, root, frozen: Frozen, seasons: Optional[list] = None) -> None:
        self.root, self.frozen = Path(root), frozen
        if seasons is None:
            from prediction_market_bot.c1_signal_ingestion import nhl_event_store as es
            seasons = es.store_seasons()
        self.seasons = [int(s) for s in seasons]
        gl = []
        for s in self.seasons:
            p = self.root / f"games_{s}.parquet"
            if p.exists():
                gl.append(pd.read_parquet(p))  # ledger-read-ok: the season's games table, ~1.4k rows
        if not gl:
            raise FileNotFoundError(f"no games_<season>.parquet for {self.seasons} under {self.root}")
        self._g = pd.concat(gl, ignore_index=True)
        self._tg, self._faced, self._bx = self._compact()

    def _compact(self):
        import pyarrow.parquet as pq
        fin = finished(self._g)
        tgs, faced, bxs, names = [], [], [], {}
        for s in self.seasons:
            gs = fin[fin["season"] == s]
            ev_p, bx_p = self.root / f"events_{s}.parquet", self.root / f"box_players_{s}.parquet"
            if not len(gs) or not ev_p.exists():
                continue
            bx = pd.read_parquet(bx_p, columns=BOX_COLS)  # ledger-read-ok: goalie box rows of one season, 400 KB parquet; filtered to starters at once
            bx = bx[(bx["group"] == "goalies") & (bx["starter"] == True)]  # noqa: E712
            bxs.append(bx)
            rp = self.root / f"rosters_{s}.parquet"
            if rp.exists():
                from prediction_market_bot.decision_trees.filters.nhl_depth import norm_name
                r = pd.read_parquet(rp, columns=["game_id", "player_id", "first", "last"])  # ledger-read-ok: one season's roster names, column-pruned, filtered at once
                r = r[r["player_id"].isin(bx["player_id"].unique())].drop_duplicates("player_id", keep="last")
                names.update({int(a): norm_name(f"{b} {c}") for a, b, c in zip(r["player_id"], r["first"], r["last"])})
            want = set(gs["game_id"].tolist())
            for ev in _event_chunks(ev_p, want):
                sx = xg_apply(I.shots(ev), self.frozen.xg)
                gc = gs[gs["game_id"].isin(ev["game_id"].unique())]
                tgs.append(I.team_game_table(gc, sx, ev))
                faced.append(sx.groupby(["game_id", "owner_is_home"])["xg"].sum().reset_index())
                del ev, sx
        self._names = names
        return (pd.concat(tgs, ignore_index=True), pd.concat(faced, ignore_index=True), pd.concat(bxs, ignore_index=True))

    @property
    def schedule(self) -> pd.DataFrame:
        return self._g

    def lookup(self, date_et: str, home: str, away: str) -> Optional[pd.Series]:
        """The scheduled game (any state) for the ticker's date and store team codes."""
        g = self._g
        m = g[(g["game_date_et"].astype(str) == date_et) & (g["home"] == home) & (g["away"] == away) & (g["game_type"] == 2)]
        return m.iloc[0] if len(m) else None

    def row_for(self, game: pd.Series, as_of: datetime, tip_utc: Optional[datetime] = None):
        """(one-row ``game_features`` frame, features_as_of). Raises ``LookupError(reason)`` when a team has no finished game in the store."""
        as_of = _utc(as_of)
        tip = _utc(tip_utc) if tip_utc is not None else _utc(game["start_time_utc"])
        g = finished(self._g, as_of)
        tg = self._tg[self._tg["game_id"].isin(g["game_id"])]
        for side in ("home", "away"):
            if not len(g[(g["home"] == game[side]) | (g["away"] == game[side])]):
                raise LookupError(f"no_team_history:{game[side]}")
        gid = int(game["game_id"])
        if gid in set(g["game_id"]):
            raise LookupError("game_already_final")
        season = int(game["season"])
        ph = pd.DataFrame({"game_id": [gid, gid], "season": season, "game_type": 2, "start_time_utc": tip.strftime("%Y-%m-%dT%H:%M:%SZ"),
                           "is_home": [True, False], "team": [game["home"], game["away"]], "team_id": [game["home_team_id"], game["away_team_id"]],
                           "opp": [game["away"], game["home"]], "s5v5": 0.0, "spp": 0.0, "spk": 0.0, "xf5": 0.0, "xfpp": 0.0, "xfpk": 0.0,
                           "xa5": 0.0, "xa_on_our_pk": 0.0, "xa_on_our_pp": 0.0, "reg_goals": 0.0, "start": pd.Timestamp(tip)})
        tg2 = pd.concat([tg, ph.reindex(columns=tg.columns)], ignore_index=True)
        g2 = pd.concat([g, pd.DataFrame([{**{c: game.get(c) for c in g.columns}, "game_id": gid, "start_time_utc": ph["start_time_utc"].iloc[0]}])], ignore_index=True)
        g2["game_id"] = g2["game_id"].astype("int64")
        gs = I.previous_starter_gsax(g2, self._bx, self._faced[self._faced["game_id"].isin(g["game_id"])])
        fr = I.game_features(tg2, gs)
        row = fr[fr["game_id"] == gid].reset_index(drop=True)
        if len(row) != 1:
            raise LookupError("feature_row_missing")
        last = (pd.to_datetime(g["start_time_utc"], utc=True) + COMPLETION_BUFFER).max()
        return row, min(last.to_pydatetime(), as_of)

    def goalie_gsax(self, as_of: datetime, prior_shots: float = 400.0, half_life: float = 40.0) -> dict:
        """{normalized goalie name: decayed, shrunk goals-saved-above-expected per shot through the finished games at ``as_of``}: the SAME quantity
        ``inputs.previous_starter_gsax`` reads for a team's previous starter (same constants, tested equal), so a Muse-named starter can replace the
        proxy in ``emit_game_draws(gsax_by_goalie=...)`` without leaving the scale the model was fit on. A goalie with no start in the kept seasons is
        absent (the proxy is kept for him, said in the stamp)."""
        g = finished(self._g, as_of)
        faced = self._faced[self._faced["game_id"].isin(g["game_id"])].assign(team_is_home=lambda d: ~d["owner_is_home"].astype(bool))
        gm = g[["game_id", "start_time_utc", "home_team_id", "away_team_id"]].copy()
        gm["start"] = pd.to_datetime(gm["start_time_utc"], utc=True)
        long = pd.concat([gm.assign(team_id=gm["home_team_id"], team_is_home=True), gm.assign(team_id=gm["away_team_id"], team_is_home=False)])
        long = long.merge(faced[["game_id", "team_is_home", "xg"]], on=["game_id", "team_is_home"], how="left") \
                   .merge(self._bx[["game_id", "team_id", "player_id", "goals_against", "shots_against"]].drop_duplicates(["game_id", "team_id"]),
                          on=["game_id", "team_id"], how="left").sort_values(["start", "game_id"])
        decay = 0.5 ** (1.0 / half_life)
        sn: dict = {}
        sd: dict = {}
        saved = (long["xg"] - long["goals_against"]).fillna(0.0).to_numpy()
        shots_a = long["shots_against"].fillna(0.0).to_numpy()
        gk = long["player_id"].fillna(-1).to_numpy()
        for i in range(len(long)):
            if gk[i] != -1:
                sn[gk[i]] = sn.get(gk[i], 0.0) * decay + saved[i]
                sd[gk[i]] = sd.get(gk[i], 0.0) * decay + shots_a[i]
        return {n: sn[pid] / (sd[pid] + prior_shots) for pid, n in self._names.items() if pid in sn}
