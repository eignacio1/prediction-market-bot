"""W145.3: build the compact state ``nfl_pam_wr_splits`` reads (depth-chart WR1-3 per team per snapshot, defence passing yards allowed per game).

Sources are free and public (nflverse-data releases): ``depth_charts/depth_charts_<Y>.parquet`` (each row carries the snapshot's own ``dt``, the point-in-time
stamp), ``stats_player/stats_player_week_<Y>.parquet`` and ``schedules/games.parquet`` (the same files, and the same cache directory, ``passyds_model`` uses).
pandas / pyarrow are imported inside the functions, so the router process that READS the state never loads them. Run only from the existing KXNFLPASSYDS
pre-kickoff job (``scripts/passyds_prekickoff_snapshot.py``, under the flag) or by hand for the look-back: no new cron, no new component.
Never raises out of ``refresh_state``: a failed refresh leaves the previous state file in place (stale leaves go unknown after MAX_DEPTH_AGE_DAYS).
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from prediction_market_bot.decision_trees import nfl_pam_wr_splits as npw

BASE = "https://github.com/nflverse/nflverse-data/releases/download"
DEPTH_COLS = ["dt", "team", "gsis_id", "pos_abb", "pos_rank"]


def season_of(now: datetime) -> int:
    return now.year if now.month >= 3 else now.year - 1


def _fetch(url: str, dest: Path, max_age_s: Optional[float]) -> Path:
    from prediction_market_bot.pregame_shadow.passyds_model import _fetch as f
    return f(url, dest, max_age_s)


def depth_wr(path: Path) -> dict:
    """{team: [[first dt, [gsis rank1..3], last dt seen], ...]} from one depth_charts parquet, WR rows only; a repeated identical lineup extends the span."""
    import pyarrow.parquet as pq
    tab = pq.read_table(path, columns=DEPTH_COLS, filters=[("pos_abb", "=", "WR"), ("pos_rank", "<=", npw.N_SLOTS)])  # ledger-read-ok: nflverse depth chart (3.7 MB parquet), column- and row-filtered to WR1-3, not a ledger
    d = tab.to_pandas()
    d = d[d["gsis_id"].notna()]
    out: dict = {}
    for (team, dt), g in d.groupby(["team", "dt"], sort=True):
        g = g.sort_values("pos_rank").drop_duplicates("gsis_id")   # a player in two formation groups keeps his lowest rank
        ids = [str(x) for x in g["gsis_id"].tolist()][: npw.N_SLOTS]
        lst = out.setdefault(team, [])
        if lst and lst[-1][1] == ids:
            lst[-1][2] = str(dt)                      # same lineup seen again: extend the span, keep the first dt
        else:
            lst.append([str(dt), ids, str(dt)])
    return out


def defence_games(stats_paths: List[Path], games_path: Path) -> dict:
    """{defence team: [[gameday, passing yards allowed by that defence to all QBs]]} over REG games."""
    import pandas as pd
    frames = [pd.read_parquet(p, columns=["position", "season_type", "game_id", "opponent_team", "passing_yards"]) for p in stats_paths]  # ledger-read-ok: nflverse player-week stats, 5 columns, not a ledger
    ws = pd.concat(frames, ignore_index=True)
    q = ws[(ws["position"] == "QB") & (ws["season_type"] == "REG")]
    d = q.groupby(["game_id", "opponent_team"], as_index=False)["passing_yards"].sum()
    g = pd.read_parquet(games_path, columns=["game_id", "gameday"])  # ledger-read-ok: nflverse schedule, 2 columns, not a ledger
    d = d.merge(g, on="game_id", how="left").dropna(subset=["gameday"])
    out: dict = {}
    for r in d.sort_values("gameday").itertuples():
        out.setdefault(r.opponent_team, []).append([str(r.gameday)[:10], float(r.passing_yards)])
    return out


def build(now: Optional[datetime] = None, root: Optional[Path] = None, fetch_max_age_s: float = 6 * 3600.0) -> dict:
    now = now or datetime.now(timezone.utc)
    root = Path(root) if root else npw.REPO
    s = season_of(now)
    cache = root / "exp_output" / "NFL" / "passyds_cache"
    raw = npw.state_dir() / "raw"
    depth: dict = {}
    for y in (s - 1, s):
        try:
            p = _fetch(f"{BASE}/depth_charts/depth_charts_{y}.parquet", raw / f"depth_charts_{y}.parquet", fetch_max_age_s if y == s else None)
        except OSError:
            continue
        for team, snaps in depth_wr(p).items():
            depth.setdefault(team, []).extend(snaps)
    stats = [_fetch(f"{BASE}/stats_player/stats_player_week_{y}.parquet", cache / f"w{y}.parquet", fetch_max_age_s if y == s else None) for y in (s - 1, s)]
    games = _fetch(f"{BASE}/schedules/games.parquet", cache / "games.parquet", fetch_max_age_s)
    return {"schema": npw.STATE_SCHEMA, "built_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "season": s,
            "depth": depth, "defence": defence_games(stats, games)}


def write_state(doc: dict, path: Optional[Path] = None) -> Path:
    p = Path(path) if path else npw.state_dir() / "state.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".part")
    tmp.write_text(json.dumps(doc, separators=(",", ":")))
    os.replace(tmp, p)
    return p


def refresh_state(max_age_s: float = 6 * 3600.0, now: Optional[datetime] = None, root: Optional[Path] = None) -> dict:
    """Rebuild the state when the file is missing or older than ``max_age_s``. Returns a one-line-loggable dict; never raises."""
    p = npw.state_dir() / "state.json"
    try:
        if p.exists() and time.time() - p.stat().st_mtime < max_age_s:
            return {"state": "fresh"}
        doc = build(now=now, root=root)
        write_state(doc, p)
        return {"state": "built", "teams_depth": len(doc["depth"]), "teams_defence": len(doc["defence"]), "bytes": p.stat().st_size}
    except Exception as e:  # noqa: BLE001 - a failed refresh keeps the previous file; the leaves go unknown once it is stale
        return {"state": "error", "reason": type(e).__name__ + ":" + str(e)[:100]}
