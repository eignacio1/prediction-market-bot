"""W177.2: the reason facts for every saved NBA row, each as of the row's own time (SPEC.md). No outcome is read here: the only result
column used is to recover which of the two teams a winner row's quotes belong to, and that comes from the candles, not from the result.

  python3 facts.py engine <NBA schedule parquet>   write engine_t3.csv (game -> engine home win probability, T-60)
  import facts; facts.Slate().rows()               the rows, each with its facts
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / "tree_refit_nba"))
import lib  # noqa: E402
from _fence import safe_out  # noqa: E402
import run as W173  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402
from prediction_market_bot.decision_trees import reasons as R  # noqa: E402

ET = ZoneInfo("America/New_York")
# the saved quote candles are gitignored; they live in the worktree that pulled them (W173.1)
if not (lib.RAW / "candles.jsonl").exists():
    lib.RAW = lib.WT / "20261223T052240Z-w173-1-nba-state-tree/12_EXPLORATORY/tree_refit_nba/data/raw"
INJ = (EXP / "20261012_nba_points_minutes" / "inj", EXP / "20261013_nba_games_availability" / "inj2026")
ENGINE = EXP / "nba_engine_v3" / "w97" / "study_v3_lead60_rows.csv.gz"
ENGINE_T3 = HERE / "engine_t3.csv"
HOURS = {band: h for h, band in W173.TIMES.items()}
SERIES = {v: k for k, v in R.FAMILIES.items()}
MISSING = ("Out", "Doubtful")
ORDINAL = {1: "leading", 2: "second-best", 3: "third-best", 4: "fourth-best", 5: "fifth-best"}


def write_engine(schedule_parquet: str) -> None:
    s = pd.read_parquet(schedule_parquet)
    s = s[s.game_id.astype(str).str.startswith("002")]
    e = pd.read_csv(ENGINE, dtype={"game_id": str}, low_memory=False)
    e = e[(e.family == "ml") & (e.season == 2026)][["game_id", "v3_all"]]
    m = e.merge(s[["game_id", "game_date", "home_team_abbreviation", "away_team_abbreviation"]].astype(str), on="game_id")
    m["game"] = [f"{pd.Timestamp(d):%y%b%d}".upper() + a + h for d, a, h in
                 zip(m.game_date, m.away_team_abbreviation, m.home_team_abbreviation)]
    m[["game", "v3_all"]].rename(columns={"v3_all": "p_home"}).sort_values("game").to_csv(safe_out(ENGINE_T3), index=False)
    print(len(e), "engine games,", len(m), "joined to teams")


def injuries() -> dict:
    """[(report time, {player: status})] in time order; a later folder overrides an earlier one for the same day."""
    days = {}
    for d in INJ:
        for f in sorted(d.glob("inj_*.json")):
            days[f.stem[4:]] = json.loads(f.read_text())
    out = []
    for day, slots in days.items():
        for slot, names in slots.items():
            out.append((datetime.fromisoformat(f"{day}T{slot}").replace(tzinfo=ET).timestamp(), names))
    out.sort(key=lambda x: x[0])
    return out


def points() -> dict:
    d = pd.read_parquet(lib.DEPTH / "nba" / "player_box_2026.parquet", columns=["game_id", "athlete_id", "points"]).dropna()
    return {(g, int(a)): float(p) for g, a, p in d.itertuples(index=False)}


class Slate:
    def __init__(self):
        self.games, _ = lib.games()
        self.hist = lib.box()
        self.f = W173.Factors(self.hist)
        self.inj = injuries()
        self.times = np.array([t for t, _ in self.inj])
        self.pts = points()
        self.engine = dict(pd.read_csv(ENGINE_T3).itertuples(index=False)) if ENGINE_T3.exists() else {}
        self.cache = {}

    def report(self, ts: float) -> dict:
        """The latest report published at or before ts, if it is under 24h old."""
        i = int(np.searchsorted(self.times, ts, side="right")) - 1
        return self.inj[i][1] if i >= 0 and ts - self.times[i] <= 24 * 3600 else {}

    def team(self, t: str, ts: float, day: str, road: bool) -> dict:
        prev = lib.before(self.hist, t, ts, 10)
        out = dict(miss=None, out=[], burden=None, rest_note="", pace=None, off3=None, def3=None)
        if len(prev) < 3:
            return out
        mins, played, pts, name = Counter(), Counter(), Counter(), {}
        for g in prev:
            for p, (n, m) in g["players"].items():
                mins[p] += m
                played[p] += 1
                pts[p] += self.pts.get((g["game"], p), 0.0)
                name[p] = n
        report = self.report(ts)
        if any(report.get(norm_name(n)) for n in name.values()):     # the team has a line in the report
            top8 = [p for p, _ in sorted(mins.items(), key=lambda x: (-x[1], x[0]))[:8]]
            gone = [p for p in top8 if report.get(norm_name(name[p])) in MISSING]
            out["miss"] = sum(mins[p] / played[p] for p in gone)
            scorer = {p: i + 1 for i, p in enumerate(sorted(mins, key=lambda p: -pts[p] / played[p]))}
            for p in sorted(gone, key=lambda p: scorer[p]):
                rank = ORDINAL.get(scorer[p])
                who = f"{R.team_name(t)}'s {rank} scorer {name[p]}" if rank else f"{name[p]} ({R.team_name(t)}, {mins[p] / played[p]:.0f} min)"
                out["out"].append(f"{who} is out")
        d = date.fromisoformat(day)
        days = [date.fromisoformat(g["day"][:10]) for g in prev]
        b2b = d - timedelta(days=1) in days
        crowded = sum(1 for x in days if 0 < (d - x).days <= 3) >= 2
        out["burden"] = (1.0 + (0.25 if road else 0.0)) if b2b else 0.5 if crowded else 0.0
        out["rest_note"] = (f"{R.team_name(t)} played last night{' and is on the road' if road else ''}" if b2b
                            else f"{R.team_name(t)} is on a third game in four days" if crowded else "")
        out["pace"] = float(np.mean([g["fga"] - g["orb"] + g["tov"] + 0.44 * g["fta"] for g in prev]))
        out["off3"] = sum(g["fg3a"] for g in prev) / sum(g["fga"] for g in prev)
        opp = [o for g in prev for tm, o in self.f.by_game[g["game"]].items() if tm != t]
        out["def3"] = sum(o["fg3a"] for o in opp) / sum(o["fga"] for o in opp)
        return out

    def game(self, suffix: str, band: str) -> dict:
        """Game-level facts at the band's time (no price in it)."""
        key = (suffix, band)
        if key in self.cache:
            return self.cache[key]
        g = self.games[suffix]
        ts = g["start"] - HOURS[band] * 3600
        sides = {t: self.team(t, ts, g["date"], t == g["away"]) for t in (g["home"], g["away"])}
        league = [self.f.team(t, ts) for t in self.hist]
        league = [x for x in league if "pace" in x]
        pam = self.f.game(g, ts)[3].split(">")
        facts = dict(home=g["home"], away=g["away"], types={g["home"]: pam[0], g["away"]: pam[1]},
                     league_pace=float(np.mean([x["pace"] for x in league])) if league else None,
                     league3=float(np.mean([(x["off3"] + x["def3"]) / 2 for x in league])) if league else None,
                     engine_home_p=self.engine.get(suffix) if band == "T3" else None,
                     **{k: {t: v[k] for t, v in sides.items()} for k in ("miss", "out", "burden", "rest_note", "pace", "off3", "def3")})
        self.cache[key] = facts
        return facts

    def rows(self, on: str | None = None) -> pd.DataFrame:
        """The saved rows with a ``facts`` column. ``on`` = one night (YYYY-MM-DD)."""
        d = pd.read_csv(lib.HERE / "rows_w173_1.csv.gz")
        if on:
            d = d[d.date == on]
        d = d[d.game.isin(self.games)].reset_index(drop=True)
        candles = W173.candle_sets(set(d[d.family == "winner"].ticker))
        yes = []
        for r in d.itertuples():
            g = self.games[r.game]
            team = None if r.family == "total" else lib.team_of(r.ticker)
            if r.family == "winner":      # the row carries the favourite's view; flipped when the ticker team was under 50c
                b, a = W173.quote(candles[r.ticker], g["start"] - HOURS[r.band] * 3600)
                if (a + b) / 2 < 0.5:
                    team = g["away"] if team == g["home"] else g["home"]
                    assert abs((1 - a) - r.bid) < 1e-9, r.ticker
            yes.append(team)
        d["yes"] = yes
        home_mid = {}
        for r in d[(d.family == "winner") & (d.band == "T3")].itertuples():
            m = (r.bid + r.ask) / 2
            home_mid[r.game] = m if r.yes == self.games[r.game]["home"] else 1 - m
        facts = []
        for r in d.itertuples():
            facts.append({**self.game(r.game, r.band), "family": r.family, "yes": r.yes if isinstance(r.yes, str) else None,
                          "bid": r.bid, "ask": r.ask, "move": None if pd.isna(r.move) else r.move,
                          "winner_home_mid": home_mid.get(r.game) if r.band == "T3" else None})
        d["facts"] = facts
        d["series"] = d.family.map(SERIES)
        return d


if __name__ == "__main__":
    if sys.argv[1:2] == ["engine"]:
        write_engine(sys.argv[2])
