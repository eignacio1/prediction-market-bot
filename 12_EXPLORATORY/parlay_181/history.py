"""W181.6 step 2 input: per game, what actually happened for every bought pair type (SPEC, "Links in life").

One instance = (pair type, leg A cell, leg B cell, yA, yB, game, season, weight). A cell is (sport, type, line, pre-game p bucket); the marginal
used later is the cell's realised frequency in the seasons being scored. Run with a python that reads parquet:
    PYTHONPATH=src python3 12_EXPLORATORY/parlay_181/history.py --nfl <passyds_cache> --nflverse <dir> --nba <NBA_EVENTS/raw> --out <file.npz>
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from prediction_market_bot.board_draws import pairs as P

HERE = Path(__file__).resolve().parent
SEASONS = {"nfl": (2021, 2022, 2023, 2024, 2025), "nba": (2023, 2024, 2025)}   # NBA label = ending year
TRAIL, MIN_PRIOR, N_LINES = 16, 4, 3
NFL_COLS = {"PASSYDS": "passing_yards", "RECYDS": "receiving_yards", "RSHYDS": "rushing_yards"}
NBA_COLS = {"points": "points", "rebounds": "rebounds_total", "assists": "assists"}


def phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


class Lines:
    """The lines people bought for a type, drawn as often as bought, among those the player's own history makes plausible."""

    def __init__(self, bought: dict, seed: int = 20261225):
        self.b = {k: [(int(l), n) for l, n in v.items()] for k, v in bought.items()}
        self.rng = random.Random(seed)

    def draw(self, sport: str, typ: str, p_of) -> list:
        ok = [(l, n, p) for l, n in self.b.get(f"{sport}|{typ}", []) for p in (p_of(l),) if typ == "TD" or 0.08 <= p <= 0.92]
        if not ok:
            return []
        picks = self.rng.choices(ok, weights=[n for _, n, _ in ok], k=N_LINES)
        return [(l, p) for l, _, p in picks]


def trailing_p(past: list):
    return lambda line: (sum(v >= line for v in past) + 0.5) / (len(past) + 1.0)


def ent(sport, gk, typ, team, player, side=None):
    """A stand-in for board_draws.legs.Leg, so the pair type is named by the same function the pricer uses."""
    kind = typ if typ in ("ml", "spread", "total") else "player"
    return SimpleNamespace(sport=sport, game_key=gk, kind=kind, stat=typ, team=team, player=player, jersey=None, period=None, side=side)


class Out:
    def __init__(self, wanted: set):
        self.wanted, self.cells, self.rows, self.games = wanted, {}, defaultdict(list), []
        self.multi, self.rng, self.kid = [], random.Random(181), {k: i for i, k in enumerate(sorted(wanted))}

    def sets(self, g, season, entities, tries=12) -> None:
        """Random 3 and 4 leg parlays of one game whose every pair is one of the twenty types (one row each, for the judge)."""
        live = [e for e in entities if e[1]]
        for size in (3, 4):
            for _ in range(tries):
                pick, kids = [], []
                for e in self.rng.sample(live, len(live)):
                    ks = [P.pair_key(e[0], o[0]) for o in pick]
                    if all(k in self.wanted for k in ks):
                        pick.append(e)
                        kids += [self.kid[k] for k in ks]           # order: (1,0), (2,0), (2,1), (3,0), (3,1), (3,2)
                    if len(pick) == size:
                        break
                if len(pick) < size:
                    continue
                legs = [(e[0], self.rng.choice(e[1])) for e in pick]
                cells = [self.cell(e.sport, P.leg_type(e), l, p) for e, (l, p, _) in legs]
                pad = 4 - size
                self.multi.append([size, season, g] + cells + [-1] * pad + [y for _, (_, _, y) in legs] + [0] * pad + kids + [-1] * (6 - len(kids)))

    def cell(self, sport, typ, line, p) -> int:
        return self.cells.setdefault((sport, typ, int(line), min(9, int(p * 10))), len(self.cells))

    def game(self, sport, season, gid, entities) -> None:
        """entities = [(stand-in leg, [(line, p_pre, y), ...])]."""
        g = len(self.games)
        self.games.append((sport, season, gid))
        self.sets(g, season, entities)
        for (a, la), (b, lb) in itertools.combinations(entities, 2):
            k = P.pair_key(a, b)
            if k not in self.wanted or not la or not lb:
                continue
            if (P.leg_type(a), a.team or "") != k_first(a, b):
                a, b, la, lb = b, a, lb, la
            w = 1.0 / (len(la) * len(lb))
            rows = self.rows[k]
            for (l1, p1, y1), (l2, p2, y2) in itertools.product(la, lb):
                rows.append((self.cell(k[0], k[1], l1, p1), self.cell(k[0], k[2], l2, p2), y1, y2, g, season, w))


def k_first(a, b):
    """The (type, team) that pair_key puts first."""
    return min((P.leg_type(a), a.team or ""), (P.leg_type(b), b.team or ""))


def nfl(cache: Path, nflverse: Path, lines: Lines, out: Out) -> None:
    w = pd.concat([pd.read_parquet(cache / f"w{y}.parquet") for y in range(2019, 2026)])
    w = w[w.season_type == "REG"]
    stats = {}
    for r in w.itertuples():
        stats[(r.player_id, r.season, r.week)] = {"team": r.team, "PASSYDS": r.passing_yards, "RECYDS": r.receiving_yards,
                                                  "RSHYDS": r.rushing_yards, "TD": r.rushing_tds + r.receiving_tds,
                                                  "att": r.attempts, "car": r.carries}
    ids = pd.read_csv(nflverse / "players.csv", low_memory=False).dropna(subset=["pfr_id", "gsis_id"])
    gsis = dict(zip(ids.pfr_id, ids.gsis_id))
    played = defaultdict(set)                                    # (season, week, team) -> gsis ids with an offensive snap
    for y in SEASONS["nfl"]:
        s = pd.read_csv(nflverse / f"snap_counts_{y}.csv")
        for r in s[(s.game_type == "REG") & (s.offense_snaps > 0)].itertuples():
            if r.pfr_player_id in gsis:
                played[(y, r.week, r.team)].add(gsis[r.pfr_player_id])
    for (pid, season, week), v in stats.items():                 # before snap counts (priors only): a stat row means played
        if season < SEASONS["nfl"][0] and isinstance(pid, str):
            played[(season, week, v["team"])].add(pid)
    hist: dict = defaultdict(list)
    g = pd.read_csv(nflverse / "games.csv")
    g = g[(g.game_type == "REG") & g.season.between(2019, 2025) & g.result.notna()].sort_values(["season", "week"])
    for (season, week), wk in g.groupby(["season", "week"], sort=True):
        today = []
        for r in wk.itertuples():
            gk, entities = r.game_id, []
            for team, side in ((r.home_team, "home"), (r.away_team, "away")):
                roster = []
                for pid in sorted(played.get((season, week, team), ())):
                    v = stats.get((pid, season, week), {})
                    val = {k: float(v.get(k, 0) or 0) for k in ("PASSYDS", "RECYDS", "RSHYDS", "TD", "att", "car")}
                    today.append((pid, val))
                    if len(hist[pid]) >= MIN_PRIOR:
                        roster.append((pid, val, hist[pid][-TRAIL:]))
                if season not in SEASONS["nfl"]:
                    continue
                mean = lambda h, c: sum(x[c] for x in h) / len(h)
                top = lambda c, n: [x[0] for x in sorted(roster, key=lambda x: -mean(x[2], c))[:n]]
                qb = [p for p in top("att", 1) if any(mean(h, "att") >= 15 for q, _, h in roster if q == p)]
                rec, rush = top("RECYDS", 4), top("car", 2)
                pool = {"PASSYDS": qb, "RECYDS": rec, "RSHYDS": rush, "TD": sorted(set(rec) | set(rush))}
                for pid, val, h in roster:
                    for typ, members in pool.items():
                        if pid not in members:
                            continue
                        pl = [(l, p, int(val[typ] >= l)) for l, p in lines.draw("nfl", typ, trailing_p([x[typ] for x in h]))]
                        entities.append((ent("nfl", gk, typ, team, pid, side), pl))
                if pd.notna(r.spread_line):
                    mu = r.spread_line if side == "home" else -r.spread_line
                    margin = r.result if side == "home" else -r.result
                    entities.append((ent("nfl", gk, "ml", team, None, side), [(1, phi(mu / 13.5), int(margin > 0))]))
                    sp = lines.draw("nfl", "spread", lambda l: phi((mu - (l - 0.5)) / 13.5))
                    entities.append((ent("nfl", gk, "spread", team, None, side), [(l, p, int(margin >= l)) for l, p in sp]))
            if season in SEASONS["nfl"] and pd.notna(r.total_line):
                tl = lines.draw("nfl", "total", lambda l: phi((r.total_line - (l - 0.5)) / 13.0))
                entities.append((ent("nfl", gk, "total", "", None), [(l, p, int(r.total >= l)) for l, p in tl]))
            if season in SEASONS["nfl"]:
                out.game("nfl", int(season), gk, entities)
        for pid, val in today:                                   # after the whole week: no same-week leakage
            hist[pid].append(val)


def minutes(s) -> float:
    s = str(s or "")
    if ":" in s:
        m, sec = s.split(":")[:2]
        return float(m or 0) + float(sec or 0) / 60.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def nba(raw: Path, lines: Lines, out: Out) -> None:
    hist: dict = defaultdict(list)
    for season in (2022,) + SEASONS["nba"]:
        box = pd.read_parquet(raw / "player_box" / f"player_box_{season}.parquet")
        box = box[box.game_id.astype(str).str.startswith("002")].copy()
        box["min"] = box["minutes"].map(minutes)
        box = box[box["min"] > 0]
        sch = pd.read_parquet(raw / "schedule" / f"schedule_{season}.parquet")
        day = dict(zip(sch.game_id.astype(str), sch.game_date.astype(str)))
        box["day"] = box.game_id.astype(str).map(day)
        for _, night in box.dropna(subset=["day"]).groupby("day", sort=True):
            today = []
            for gid, gm in night.groupby("game_id", sort=True):
                entities = []
                for team, tm in gm.groupby("team_tricode", sort=True):
                    roster = []
                    for r in tm.itertuples():
                        val = {k: float(getattr(r, c)) for k, c in NBA_COLS.items()}
                        val["min"] = r.min
                        today.append((r.person_id, val))
                        if len(hist[r.person_id]) >= MIN_PRIOR:
                            roster.append((r.person_id, val, hist[r.person_id][-TRAIL:]))
                    roster.sort(key=lambda x: -sum(h["min"] for h in x[2]) / len(x[2]))
                    for pid, val, h in roster[:8]:
                        for typ in NBA_COLS:
                            pl = [(l, p, int(val[typ] >= l)) for l, p in lines.draw("nba", typ, trailing_p([x[typ] for x in h]))]
                            entities.append((ent("nba", str(gid), typ, team, pid), pl))
                if season in SEASONS["nba"]:
                    out.game("nba", season, str(gid), entities)
            for pid, val in today:
                hist[pid].append(val)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--nfl", type=Path, required=True)
    ap.add_argument("--nflverse", type=Path, required=True)
    ap.add_argument("--nba", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    bought = json.loads((HERE / "bought.json").read_text())
    out = Out({tuple(k.split("|")) for k, _ in bought["top20"]})
    lines = Lines(bought["lines"])
    nfl(a.nfl, a.nflverse, lines, out)
    nba(a.nba, lines, out)
    keys = sorted(out.rows)
    arrays = {f"r{i}": np.array(out.rows[k], dtype=float) for i, k in enumerate(keys)}
    meta = {"keys": keys, "cells": [list(c) for c in out.cells], "games": out.games}
    np.savez_compressed(a.out, meta=json.dumps(meta), multi=np.array(out.multi), multi_keys=json.dumps(sorted(out.wanted)), **arrays)
    for k in keys:
        r = out.rows[k]
        print("|".join(k), "instances", len(r), "games", len({x[4] for x in r}))
    print("missing", sorted("|".join(k) for k in out.wanted - set(keys)))


if __name__ == "__main__":
    main()
