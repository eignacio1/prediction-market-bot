"""W179.2 step 2: one saved slate (a past game day) run through the real props row writer, every step printed.

python slate.py --store <NBA_EVENTS> --date 2026-01-14 --out <dir>
Writes the box, tips and player store the box jobs read, from games before ``date`` only, then calls ``runner.run_once``. Every
date is moved one year later (2025-26 replayed as 2026-27): the depth profiles and filters are built for this season's rows and
refuse a row from the season they were built on."""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from datetime import timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F  # noqa: E402

SEASON_FROM = "2025-10-20"


def later(x):
    return x.replace(year=x.year + 1)


def later_day(d: str) -> str:
    return str(int(d[:4]) + 1) + d[4:]


def minutes(s) -> float:
    a, _, b = str(s or "").partition(":")
    return (int(a) + int(b or 0) / 60.0) if a.isdigit() else 0.0


def read(store: Path, name: str) -> pd.DataFrame:
    return pd.concat([pd.read_parquet(f) for f in sorted((store / "raw" / name).glob("*.parquet"))], ignore_index=True)  # ledger-read-ok: small replay inputs, not a ledger


def build(store: Path, date: str, out: Path) -> None:
    """box.json (ESPN summary shape), players_2026.json (player-ingest shape) and tips.json from games before ``date``."""
    from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import tip_table
    sch = read(store, "schedule")
    sch["game_id"] = sch.game_id.astype(str)
    sch["day"] = sch.game_date.astype(str).str[:10]
    tips = tip_table(sch, read(store, "espn_schedule"))
    tips = tips.drop_duplicates("game_id").set_index("game_id") if "game_id" in tips.columns else tips
    season = sch[(sch.day >= SEASON_FROM) & (sch.day <= date)]
    pb = read(store, "player_box")
    pb["game_id"] = pb.game_id.astype(str)
    rows = {g: f for g, f in pb[pb.game_id.isin(season.game_id)].groupby("game_id")}
    keys = ["minutes", "points", "rebounds", "assists", "threePointFieldGoalsMade-threePointFieldGoalsAttempted"]
    box, players, tipmap = {}, {"games": {}}, {}
    for g in season.itertuples():
        home, away = F.kalshi_code(g.home_team_abbreviation), F.kalshi_code(g.away_team_abbreviation)
        if g.game_id not in tips.index:
            continue
        tip = later(tips.tip_earliest[g.game_id].to_pydatetime())
        if g.day == date:
            tipmap[f"{later_day(date)}|" + "|".join(sorted((home, away)))] = tip.isoformat()
            continue
        f = rows.get(g.game_id)
        if f is None:
            continue
        teams, flat = [], []
        for code, t in f.groupby("team_tricode"):
            ath = []
            for r in t.itertuples():
                m, name = minutes(r.minutes), f"{r.first_name} {r.family_name}"
                ath.append({"athlete": {"displayName": name}, "didNotPlay": m <= 0,
                            "stats": [round(m, 2), r.points, r.rebounds_total, r.assists, f"{int(r.three_pointers_made)}-{int(r.three_pointers_attempted)}"]})
                flat.append({"team": F.kalshi_code(code), "player_id": str(r.person_id), "name": name, "minutes": round(m, 2), "dnp": m <= 0})
            teams.append({"team": {"abbreviation": code}, "statistics": [{"keys": keys, "athletes": ath}]})
        box[g.game_id] = {"date": later_day(g.day), "box": {"players": teams},
                          "hdr": [f"{g.home_team_abbreviation}:home:{g.home_pts}", f"{g.away_team_abbreviation}:away:{g.away_pts}"]}
        players["games"][g.game_id] = {"start_time_utc": tip.isoformat(), "rows": flat}
    out.mkdir(parents=True, exist_ok=True)
    for name, obj in (("box.json", box), ("players_2027.json", players), ("tips.json", tipmap)):
        (out / name).write_text(json.dumps(obj))


def run(out: Path, date: str, home_of: dict) -> list:
    date = later_day(date)
    from prediction_market_bot.decision_trees import filter_supply as FS
    from prediction_market_bot.pregame_shadow.runner import run_once
    import run_nba_engine_props_shadow as S
    os.environ["NBA_PLAYER_STORE"] = str(out)
    games, pl = F.parse_box(json.loads((out / "box.json").read_text()))  # ledger-read-ok: small replay inputs, not a ledger
    tips = S.load_tips(out / "tips.json")
    fc = F.NBAEngineProps(games, pl, tips)
    now = min(tips.values()) - timedelta(minutes=40)
    mk = []
    ev_day = pd.Timestamp(date).strftime("%y%b%d").upper()
    for (day, pair) in tips:
        a, b = sorted(pair)
        home = home_of[pair]
        away = a if b == home else b
        for team in (away, home):
            for _mins, name, means in fc.roster(team, date):
                first, _, last = name.partition(" ")
                tag = f"{team}{first[0].upper()}{''.join(c for c in last.upper() if c.isalpha())}7"
                for series, (_mt, stat) in F.SERIES.items():
                    n = max(1, round(means[stat]))
                    ev = f"{series}-{ev_day}{away}{home}"
                    mk.append({"series": series, "event_ticker": ev, "ticker": f"{ev}-{tag}-{n}",
                               "yes_bid_dollars": "0.4800", "yes_ask_dollars": "0.5000"})
    got: list = []
    run_once(forecaster=fc, cells=[(mt, s) for s, (mt, _st) in F.SERIES.items()],
             list_markets=lambda s: (True, [m for m in mk if m["series"] == s]), kickoff_for=fc.kickoff_for_event,
             ledger_dir=out / "ledger", run_id="slate", now_utc=now, code_sha="slate", props_for=S._props_supply(games, pl),
             on_row=got.append, filter_supply=FS.default_supply())
    return got


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", type=Path, required=True)
    ap.add_argument("--date", default="2026-01-14")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if not (a.out / "box.json").exists():
        build(a.store, a.date, a.out)
    sch = read(a.store, "schedule")
    day = sch[sch.game_date.astype(str).str[:10] == a.date]
    home_of = {frozenset((F.kalshi_code(g.home_team_abbreviation), F.kalshi_code(g.away_team_abbreviation))): F.kalshi_code(g.home_team_abbreviation)
               for g in day.itertuples()}
    got = run(a.out, a.date, home_of)
    (a.out / "rows.json").write_text(json.dumps(got, default=str))
    c = Counter()
    for r in got:
        rt = r.get("router") or {}
        c["rows"] += 1
        c["filters_note:" + str(rt.get("filters_note"))] += 1
    print(len(got), dict(c))
    if got:
        print(json.dumps(got[0], default=str, indent=1)[:5000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
