#!/usr/bin/env python3
"""W140.2 / GG-2036: READ-ONLY measure of how many NBA games the box-score stores have missed while ESPN 403s the box.

"Expected" = a game on the schedule (vendored file + runtime amendments, as known now) whose tip was more than 3 h ago, on or
after ``--since`` (default 2026-12-02, the first missed slate). "Have" = a game in ``box.json`` (EXP-047 family, combo shadow) or in
``players_2027.json`` (player-points shadow and its settlement), matched on (ET date, team pair). Per team: games missed. Per
player with 15+ minutes a game over his last 5 box games: stale by his team's missed count; the window shift is that count / 20
(the engine builds means from about the last 20 games; an estimate, not a refit). All four stat cells (points, rebounds, assists,
threes) read the same box, so one table covers them. It writes nothing and calls no host.

  PYTHONPATH=src:. venv/bin/python scripts/nba_box_staleness_read.py [--since 2026-12-02] [--now ISO]
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.c1_signal_ingestion import nba_static_schedule as NS  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code  # noqa: E402

WINDOW = 20
CELLS = ("NBA_PLAYER_POINTS", "NBA_PLAYER_REBOUNDS", "NBA_PLAYER_ASSISTS", "NBA_PLAYER_THREES")


def _pair(a: str, b: str) -> str:
    return "|".join(sorted((kalshi_code(a), kalshi_code(b))))


def expected_games(now: datetime, since: str, sched: dict, extra: list) -> dict:
    """{key: (date_et, tip_iso)} for scheduled games since ``since`` that tipped more than 3 h before ``now``."""
    return {k: (v[0], v[4]) for k, v in NS._view(now, sched, extra).items()
            if v[0] >= since and v[3] + timedelta(hours=3) <= now}


def box_keys(raw_box: dict) -> set:
    """(ET date|pair) of every game in box.json."""
    out = set()
    for g in raw_box.values():
        codes = [h.split(":")[0] for h in g["hdr"]]
        if len(codes) == 2:
            out.add(g["date"] + "|" + _pair(*codes))
    return out


def player_store_keys(store: dict) -> set:
    out = set()
    for g in store.get("games", {}).values():
        teams = sorted({r["team"] for r in g.get("rows", [])})
        if len(teams) == 2:
            out.add(NS.et_date_of(NS._utc(g["start_time_utc"])) + "|" + "|".join(teams))
    return out


def team_missed(exp: dict, have: set) -> dict:
    c = collections.Counter()
    for k in exp:
        if k not in have:
            for t in k.split("|")[1:]:
                c[t] += 1
    return dict(c)


def stale_players(raw_box: dict, missed_by_team: dict) -> dict:
    """{stale_by: players} over players averaging 15+ minutes in their last 5 box games, by their team's missed games."""
    from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
    _, pl = F.parse_box(raw_box)
    out = collections.Counter()
    for (team, _name), games in pl.items():
        last5 = sorted(games, key=lambda x: x[0])[-5:]
        if last5 and sum(r["min"] for _, r in last5) / len(last5) >= 15:
            out[missed_by_team.get(team, 0)] += 1
    return dict(sorted(out.items()))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2026-12-02")
    ap.add_argument("--now")
    ap.add_argument("--raw", default=str(ROOT / "data" / "raw" / "nba_props"))
    ap.add_argument("--players", default=str(ROOT / "data" / "raw" / "nba" / "players_2027.json"))
    a = ap.parse_args(argv)
    now = datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    raw = Path(a.raw)
    box = json.loads((raw / "box.json").read_text()) if (raw / "box.json").exists() else {}   # ledger-read-ok: a ~2 MB JSON document, not a ledger
    pp = Path(a.players)
    store = json.loads(pp.read_text()) if pp.exists() else {"games": {}}                       # ledger-read-ok: player box store, a JSON document
    exp = expected_games(now, a.since, NS.load(), NS.load_runtime_amendments(raw / "schedule_amendments.json"))
    bk, pk = box_keys(box), player_store_keys(store)
    miss_box = sorted(k for k in exp if k not in bk)
    miss_pl = sorted(k for k in exp if k not in pk)
    print(f"# NBA box-score staleness @ {now:%Y-%m-%dT%H:%MZ}  (read-only; since ET date {a.since}; expected = tipped > 3 h ago)")
    print(f"box.json: {len(box)} games, latest game date {max((g['date'] for g in box.values()), default='none')}")
    print(f"players_2027.json: {len(store.get('games', {}))} games, latest start "
          f"{max((g.get('start_time_utc', '') for g in store.get('games', {}).values()), default='none')}, "
          f"latest fetch {max((g.get('fetched_at_utc', '') for g in store.get('games', {}).values()), default='none')}")
    print(f"expected since {a.since}: {len(exp)} games; missed in box.json: {len(miss_box)}; missed in players_2027.json: {len(miss_pl)}")
    by_day = collections.defaultdict(lambda: [0, 0, 0])
    for k, (d, _) in exp.items():
        by_day[d][0] += 1
        by_day[d][1] += k not in bk
        by_day[d][2] += k not in pk
    print("## per ET day: expected / missed box.json / missed players_2027.json")
    for d in sorted(by_day):
        print(f"  {d}: {by_day[d][0]} / {by_day[d][1]} / {by_day[d][2]}")
    mt = team_missed(exp, bk)
    print("## games missed per team in box.json (team: n)")
    print("  " + ", ".join(f"{t}:{n}" for t, n in sorted(mt.items(), key=lambda x: (-x[1], x[0]))))
    sp = stale_players(box, mt) if box else {}
    tot = sum(sp.values())
    print(f"## players (15+ min over last 5 box games): {tot}; stale by N games (their team's missed count) -> players")
    for n, c in sp.items():
        print(f"  stale {n}: {c} players, window shift {n}/{WINDOW} = {n / WINDOW:.0%}")
    print("## per EXP-047 cell (all four read the same box.json; one table above covers each)")
    for c in CELLS:
        print(f"  {c}: {tot - sp.get(0, 0)} of {tot} players priced from means that lack at least one game")
    print("## NOT measured here: which logged rows used which stale mean (every row logged after the first missed game "
          "carries a frozen input), the effect of staleness on a price, DNP / injury changes the box does not know.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
