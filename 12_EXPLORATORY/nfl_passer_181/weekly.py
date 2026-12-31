"""The one weekly rebuild (run through weekly.sh): the coming weeks' ratings with the start model's passer, the passer sheet and the slate.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_passer_181/weekly.py <data_dir>"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from common import HERE, B, load
import picks as P
from _fence import safe_out
from prediction_market_bot.nfl_engine import passer as PQ
from prediction_market_bot.nfl_engine import weather_forecast as WF

SEASON = 2026


def coming_weeks(data) -> list:
    g = data.games[(data.games.season == SEASON) & data.games.home_score.isna()]
    return sorted(g.week.unique().tolist())[:2]


def main(d: Path, out: Path = HERE, now: datetime = None) -> None:
    """``out`` and ``now`` are for W188.3's weekly job; by hand both keep their old values."""
    data, prm, coef, p_q = load(d)
    src = PQ.Sources(d, data.games, B.SS.code)
    model = P.Named(data, src)
    name = lambda p: src.players.get(p, {}).get("name", p)  # noqa: E731
    now = now or datetime.now(timezone.utc)
    today = np.datetime64(now.date())
    built, sheet, slate = [], [], []
    for week in coming_weeks(data):
        wk = data.games[(data.games.season == SEASON) & (data.games.week == week)]
        day = wk.day.min()
        vals, unk = data.passer_values(day, prm["prior_n"], prm["hl_q"])
        for p in data.qb_i:
            vals.setdefault(p, unk)
        st = data.state(SEASON, day, prm, coef, (vals, unk))
        games = []
        for r in wk.itertuples():
            g = data.inputs(r, p_q)
            g["gameday"] = str(r.gameday)[:10]
            if pd.isna(r.home_score) and str(r.roof) not in ("dome", "closed"):
                fc = WF.fetch_forecast(r.stadium_id, r.kick)
                g["wind"] = float(fc["wind_mph"]) if fc and fc.get("wind_mph") is not None else 0.0
                g["wind_source"] = f"forecast issued {fc['issued_utc']}" if fc else "no forecast: 0"
            for side in ("home", "away"):
                team = getattr(r, f"{side}_team")
                probs = model.probs.get((team, r.day), {})
                named = g[f"{side}_qb"]
                g[f"{side}_qb_chance"] = round(probs.get(named, 0.0), 3)
                if pd.isna(r.home_score):
                    report = src.injuries.get((SEASON, week, team), {})
                    for p, pv in sorted(probs.items(), key=lambda kv: -kv[1]):
                        status, practice = report.get(p, ("", ""))
                        sheet.append(f"| {week} | {team} | {name(p)} | {pv:.0%} | {vals.get(p, unk):+.1f} | {status or '-'} | {practice or '-'} |")
            games.append(g)
        used = {g[k] for g in games for k in ("home_qb", "away_qb")}
        # W186.1: every passer of this season or last, with his name, so a change dated after this build can still be priced
        recent = data.qb[(data.qb.season >= SEASON - 1) & (data.qb.day < day)].groupby("pid")["size"].sum().sort_values()
        st["qb"] = {p: round(float(vals.get(p, unk)), 4) for p in used | set(recent.index) if p}
        st["qb_names"] = {name(p): p for p in recent.index}     # two men with one name: the one with more dropbacks wins
        st["as_of_utc"] = str(min(np.datetime64(day, "D"), today)) + "T00:00:00Z"
        built.append({"season": SEASON, "week": int(week), "state": st, "games": games, "passer_rule": "start model (W181.2)"})
        for g, r in zip(games, wk.itertuples()):
            if not pd.isna(r.home_score):
                continue
            got = B.GR.rate(st, g)
            line = "-" if pd.isna(r.spread_line) else f"{r.spread_line:+.1f} / {r.total_line:.1f}"
            slate.append(f"| {week} | {g['away']} at {g['home']} | {g['away_qb_name']} ({g['away_qb_chance']:.0%}) | "
                         f"{g['home_qb_name']} ({g['home_qb_chance']:.0%}) | {got['margin']:+.1f} / {got['total']:.1f} | {line} |")
    old = json.loads(B.GR.RATINGS_PATH.read_text())  # ledger-read-ok: reference file committed to git
    redone = {w["week"] for w in built}
    weeks = [w for w in old["weeks"] if w["week"] not in redone] + built
    safe_out(out / "nfl_game_ratings.json").write_text(json.dumps(
        {"built_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "params": prm, "weeks": weeks}, indent=1, default=float) + "\n")
    stamp = now.strftime("%Y-%m-%d %H:%MZ")
    safe_out(out / "passer_sheet.md").write_text("\n".join(
        [f"# Who starts and what he is worth (built {stamp})", "",
         "Value: points a game above an average passer. A week whose injury report is not out yet reads as nobody hurt.", "",
         "| week | team | passer | chance he starts | value | report | practice |", "|---|---|---|---|---|---|---|", *sheet]) + "\n")
    safe_out(out / "slate.md").write_text("\n".join(
        [f"# Coming games: our margin and total beside the market's (built {stamp})", "",
         "Margin is home minus away. The market line is shown beside ours and is not an input. Logged only: no price or order moves.", "",
         "| week | game | away passer (chance) | home passer (chance) | ours margin / total | market margin / total |",
         "|---|---|---|---|---|---|", *slate]) + "\n")
    print("\n".join(slate))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
