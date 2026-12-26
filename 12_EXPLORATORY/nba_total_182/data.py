"""Team-game frame for the total model: one row per team per game, from the NBA event store (read only)."""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = sys.argv[1] if len(sys.argv) > 1 else "exp_output/NBA_EVENTS"
RIM_FT = 4
HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"                       # development pickles and the export's output; not in git


def safe_out(path):   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p = Path(path).resolve()
    if HERE != p and HERE not in p.parents:
        raise PermissionError(f"refusing to write outside {HERE}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def rd(root, table, cols=None):
    return pd.concat([pd.read_parquet(f, columns=cols).assign(season=int(f[-12:-8]))
                      for f in sorted(glob.glob(f"{root}/raw/{table}/*.parquet"))], ignore_index=True)


def mins(v):
    a = str(v).split(":")
    return float(a[0]) + (float(a[1]) / 60 if len(a) > 1 else 0.0)


def load(root):
    tb = rd(root, "team_box")
    tb["game_id"] = tb.game_id.astype(str).str.zfill(10)
    sc = rd(root, "schedule")
    sc["game_id"] = sc.game_id.astype(str).str.zfill(10)
    day = dict(zip(sc.game_id, pd.to_datetime(sc.game_date.astype(str).str[:10])))
    tb = tb[tb.season_type_id.astype(str).isin(["2", "4"]) & (tb.season >= 2017) & (tb.season <= 2026)].copy()
    tb["date"] = tb.game_id.map(day)
    tb = tb[tb.date.notna()]
    tb["min"] = tb.minutes.map(mins) / 5
    tb["poss"] = tb.field_goals_attempted - tb.rebounds_offensive + tb.turnovers + .44 * tb.free_throws_attempted
    sh = rd(root, "shots", ["game_id", "team_id", "shot_value", "shot_distance", "shot_result"])
    sh["game_id"] = sh.game_id.astype(str).str.zfill(10)
    sh["rim"] = (sh.shot_value == 2) & (sh.shot_distance <= RIM_FT)
    sh["made"] = sh.shot_result == "Made"
    sh["rimm"] = sh.rim & sh.made
    rim = sh.groupby(["game_id", "team_id"])[["rim", "rimm"]].sum()
    tb = tb.join(rim, on=["game_id", "team_id"])
    g = tb.merge(tb[["game_id", "side", "team_tricode", "poss", "points"]], on="game_id", suffixes=("", "_o"))
    g = g[g.side != g.side_o].copy()
    g["ps"] = (g.poss + g.poss_o) / 2
    g["pace"] = g.ps / g["min"] * 48
    g["ot"] = ((g["min"] - 48) / 5).round().clip(lower=0)
    g["rimA"], g["rimM"] = g.rim.astype(float), g.rimm.astype(float)
    g["threeA"], g["threeM"] = g.three_pointers_attempted, g.three_pointers_made
    g["midA"] = (g.field_goals_attempted - g.threeA - g.rimA).clip(lower=0)
    g["midM"] = (g.field_goals_made - g.threeM - g.rimM).clip(lower=0)
    g["ftA"], g["ftM"] = g.free_throws_attempted, g.free_throws_made
    g = g.sort_values(["date", "game_id", "side"]).reset_index(drop=True)
    prev = g.groupby(["season", "team_tricode"]).date.shift()
    g["rest"] = (g.date - prev).dt.days.fillna(5).clip(upper=5)
    g["b2b"] = (g.rest == 1).astype(float)
    g["gno"] = g.groupby(["season", "team_tricode"]).cumcount()
    return g
