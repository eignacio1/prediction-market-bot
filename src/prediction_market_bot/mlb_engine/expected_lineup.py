"""W181.8 tomorrow's starter and tomorrow's lineup, from earlier days only. Challenger code: nothing here orders, installs or switches anything.

One function, `rows`, builds the inputs for fitting, grading and a morning price alike: for a target team game it reads only that team's
games with an EARLIER date (both games of a doubleheader are read from the previous day). The target needs a date, two teams and
day/night; its lineup and starter are used only as labels, so a game that has not been played prices the same way.

Models (12_EXPLORATORY/mlb_181/SPEC.md): a logistic per candidate, numpy only. Starter chances add to one (with a "someone else" row);
lineup chances add to nine."""
from __future__ import annotations

from collections import defaultdict

import numpy as np
import pandas as pd

OTHER = -1          # "someone else" starter / a lineup place no candidate fills
START_DAYS = 45     # starter candidates: started for the team this recently
BAT_GAMES = 15      # lineup candidates: batted for the team in this many games
RIDGE = 1.0

STARTER_COLS = ("one", "other", "d_le3", "d4", "d5", "d6", "d7", "d8_10", "q1", "q2", "q3", "q4", "starts30", "relief3")
BAT_COLS = ("one", "last", "sh5", "sh15", "sh45", "sh_hand", "same_side", "gsince", "consec", "dgan", "dgan_consec", "rest")


class History:
    """Per-team game log in date order, built once from the event store. `rows` never reads a date on or after the target's."""

    def __init__(self, games: pd.DataFrame, lineups: pd.DataFrame, pa: pd.DataFrame, day_night: dict[int, str]):
        self.day_night = day_night
        dates = pa["game_date"].to_numpy()
        top = (pa["inning_topbot"] == "Top").to_numpy()
        fld = np.where(top, pa["home_team"], pa["away_team"])
        bat = np.where(top, pa["away_team"], pa["home_team"])
        pk = pa["game_pk"].astype("int64").to_numpy()
        pit = pa["pitcher"].astype("int64").to_numpy()
        hit = pa["batter"].astype("int64").to_numpy()
        batted, pitched = defaultdict(set), defaultdict(set)
        for g, f, b, p, h in zip(pk, fld, bat, pit, hit):
            batted[(g, b)].add(h)
            pitched[(g, f)].add(p)
        hands = pd.DataFrame({"p": pit, "d": dates, "r": (pa["p_throws"] == "R").to_numpy()})
        self.throws = _first_dates(hands, "p", "r")
        sides = pd.DataFrame({"b": hit, "d": dates, "r": (pa["stand"] == "R").to_numpy()})
        self.stand = {k: (g["d"].to_numpy(), np.cumsum(g["r"].to_numpy())) for k, g in sides.sort_values(["b", "d"]).groupby("b")}
        order = defaultdict(dict)
        for r in lineups.itertuples(index=False):
            order[(int(r.game_pk), r.team_side)][int(r.slot)] = int(r.batter)
        log = defaultdict(list)
        g = games.sort_values(["game_date", "game_pk"])
        for r in g.itertuples(index=False):
            gpk, date = int(r.game_pk), np.datetime64(r.game_date, "D")
            sp = {"home": _int(r.home_starter), "away": _int(r.away_starter)}
            for side, other, team in (("home", "away", r.home_team), ("away", "home", r.away_team)):
                nine = order.get((gpk, side), {})
                log[team].append({"pk": gpk, "date": date, "sp": sp[side], "vs": sp[other],
                                  "order": [nine.get(s, OTHER) for s in range(1, 10)],
                                  "batted": batted.get((gpk, team), set()), "relief": pitched.get((gpk, team), set()) - {sp[side]},
                                  "night": day_night.get(gpk, "night") == "night"})
        self.log = dict(log)
        self.dates = {t: np.array([x["date"] for x in v]) for t, v in self.log.items()}

    def hand(self, pitcher: int, date) -> int | None:
        """1 = throws right, from days before `date`; None if never seen."""
        hit = self.throws.get(pitcher)
        return None if hit is None or hit[0] >= np.datetime64(date, "D") else hit[1]

    def side(self, batter: int, date) -> int | None:
        """1 = bats right, 0 = left, 2 = both, from days before `date`; None if never seen."""
        hit = self.stand.get(batter)
        if hit is None:
            return None
        n = int(np.searchsorted(hit[0], np.datetime64(date, "ns")))
        if not n:
            return None
        share = hit[1][n - 1] / n
        return 2 if 0.1 < share < 0.9 else int(share >= 0.5)


def _int(v) -> int:
    return OTHER if pd.isna(v) else int(v)


def _first_dates(d: pd.DataFrame, key: str, val: str) -> dict:
    f = d.sort_values([key, "d"]).groupby(key).first()
    return {int(k): (np.datetime64(r["d"], "D"), int(r[val])) for k, r in f.iterrows()}


def starter_rows(h: History, team: str, date) -> tuple[list[int], np.ndarray]:
    """(candidates ending with OTHER, inputs) for the team's starter on `date`, from earlier days."""
    date = np.datetime64(date, "D")
    log = h.log.get(team, [])
    n = int(np.searchsorted(h.dates[team], date)) if log else 0
    last, n30, relief = {}, defaultdict(int), set()
    for x in reversed(log[:n]):
        age = int((date - x["date"]) / np.timedelta64(1, "D"))
        if age > START_DAYS:
            break
        if x["sp"] != OTHER:
            last.setdefault(x["sp"], age)
            if age <= 30:
                n30[x["sp"]] += 1
        if age <= 3:
            relief |= x["relief"]
    cands = sorted(last, key=lambda p: (-last[p], p))
    # the queue: longest rested first among those still in turn (started in the last 12 days)
    queue = {p: i for i, p in enumerate([p for p in cands if last[p] <= 12])}
    X = np.zeros((len(cands) + 1, len(STARTER_COLS)))
    X[:, 0] = 1.0
    for i, p in enumerate(cands):
        d, q = last[p], queue.get(p, 99)
        X[i, 2:] = [d <= 3, d == 4, d == 5, d == 6, d == 7, 8 <= d <= 10, q == 0, q == 1, q == 2, q == 3, n30[p], p in relief]
    X[-1, 1] = 1.0
    return cands + [OTHER], X


def lineup_rows(h: History, team: str, date, night: bool) -> dict:
    """Candidates and their inputs for each hand of the opposing starter: X[hand] (0 left, 1 right), spot[hand]."""
    date = np.datetime64(date, "D")
    log = h.log.get(team, [])
    n = int(np.searchsorted(h.dates[team], date)) if log else 0
    past = log[:n]
    cands = sorted(set().union(*[x["batted"] for x in past[-BAT_GAMES:]])) if past else []
    X = np.zeros((2, len(cands), len(BAT_COLS)))
    spot = np.full((2, len(cands)), 9.0)
    if not cands:
        return {"cands": cands, "X": X, "spot": spot}
    recent = past[-45:]
    gap = int((date - past[-1]["date"]) / np.timedelta64(1, "D"))
    dgan = float((not night) and past[-1]["night"] and gap == 1)
    hands = [h.hand(x["vs"], date) for x in recent]
    sets = [set(x["order"]) for x in recent]
    for i, b in enumerate(cands):
        started = [b in s for s in sets]
        gsince = next((k for k, x in enumerate(reversed(past[-BAT_GAMES:])) if b in x["batted"]), BAT_GAMES)
        consec = 0
        for s in reversed(sets):
            if b not in s:
                break
            consec += 1
        consec = min(consec, 20) / 10.0
        side = h.side(b, date)
        sh45 = np.mean(started)
        base = [1.0, started[-1], np.mean(started[-5:]), np.mean(started[-15:]), sh45, 0.0, 0.0, gsince / 5.0, consec, dgan,
                dgan * consec, min(gap, 5)]
        spots_all = [x["order"].index(b) + 1 for x, s in zip(recent, started) if s]
        for hand in (0, 1):
            vs = [s for s, t in zip(started, hands) if t == hand]
            row = list(base)
            row[5] = np.mean(vs) if vs else sh45
            row[6] = float(side is not None and side == hand)
            X[hand, i] = row
            mine = [x["order"].index(b) + 1 for x, s, t in zip(recent, started, hands) if s and t == hand][-10:]
            use = mine or spots_all[-10:]
            spot[hand, i] = np.mean(use) if use else 9.0
    return {"cands": cands, "X": X, "spot": spot}


def fit_logit(X: np.ndarray, y: np.ndarray, ridge: float = RIDGE, iters: int = 40) -> np.ndarray:
    """Ridge logistic by Newton steps; column 0 (the constant) is not penalised."""
    pen = np.full(X.shape[1], ridge)
    pen[0] = 0.0
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(-(X @ b)))
        step = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + np.diag(pen + 1e-9), X.T @ (y - p) - pen * b)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    return b


def _logistic(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


def starter_probs(X: np.ndarray, coef) -> np.ndarray:
    p = _logistic(X @ np.asarray(coef))
    return p / p.sum()


def lineup_probs(X: np.ndarray, coef, total: float = 9.0) -> np.ndarray:
    """Chances that add to `total` (one shift on the logit scale, so each stays between 0 and 1). Fewer than nine candidates: all 1."""
    z = X @ np.asarray(coef)
    if len(z) <= total:
        return np.ones(len(z))
    lo, hi = -40.0, 40.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _logistic(z + mid).sum() < total else (lo, mid)
    return _logistic(z + lo)


def likely_nine(cands: list[int], p: np.ndarray, spot: np.ndarray) -> list[int]:
    """The nine most likely, in batting order (mean recent spot, then ranked)."""
    top = np.argsort(-p, kind="stable")[:9]
    nine = [cands[i] for i in sorted(top, key=lambda i: (spot[i], -p[i]))]
    return nine + [OTHER] * (9 - len(nine))


def draw_nine(cands: list[int], p: np.ndarray, spot: np.ndarray, rng: np.random.Generator) -> list[int]:
    """One lineup: nine players drawn so that each appears with chance p (systematic sampling), in spot order."""
    if len(cands) <= 9:
        return likely_nine(cands, p, spot)
    order = rng.permutation(len(cands))
    cum = np.cumsum(p[order])
    pick = order[np.minimum(np.searchsorted(cum, rng.random() + np.arange(9), side="right"), len(cands) - 1)]
    return [cands[i] for i in sorted(pick, key=lambda i: (spot[i], -p[i]))]


def morning(h: History, team: str, opponent: str, date, night: bool, models: dict) -> dict:
    """Everything known about one team's starter and lineup on the morning of `date`."""
    own_ids, own_x = starter_rows(h, team, date)
    opp_ids, opp_x = starter_rows(h, opponent, date)
    opp_p = starter_probs(opp_x, models["starter"])
    right = sum(p * (0.72 if c == OTHER or h.hand(c, date) is None else h.hand(c, date)) for c, p in zip(opp_ids, opp_p))
    lu = lineup_rows(h, team, date, night)
    probs = [lineup_probs(lu["X"][k], models["lineup"]) for k in (0, 1)] if lu["cands"] else [np.zeros(0)] * 2
    mixed = (1 - right) * probs[0] + right * probs[1]
    return {"starter_ids": own_ids, "starter_p": starter_probs(own_x, models["starter"]), "cands": lu["cands"], "p_hand": probs,
            "p": mixed, "spot": lu["spot"], "opp_right": float(right),
            "nine": likely_nine(lu["cands"], mixed, lu["spot"][int(right >= 0.5)])}


def draw_scenarios(h: History, home: str, away: str, date, night: bool, models: dict, rng: np.random.Generator,
                   n_scn: int = 40):
    """(ids[n_scn + 1, side, 9], opposing starter[n_scn + 1, side], the two morning reads); side 0 = the away team bats.

    Rows 0..n_scn-1 are drawn: a starter from each team's chances, then a lineup from the chances against his hand.
    Row n_scn is the likely nine against the likeliest starter, kept to show what the single guess would have said."""
    m = {0: morning(h, away, home, date, night, models), 1: morning(h, home, away, date, night, models)}
    ids, opp = np.zeros((n_scn + 1, 2, 9), np.int64), np.zeros((n_scn + 1, 2), np.int64)
    for side in (0, 1):
        pitching = m[1 - side]                            # the other team's starter
        p = pitching["starter_p"]
        picks = np.searchsorted(np.cumsum(p), (rng.permutation(n_scn) + rng.random(n_scn)) / n_scn)
        for s, k in enumerate(np.minimum(picks, len(p) - 1)):
            pitcher = pitching["starter_ids"][k]
            hand = None if pitcher == OTHER else h.hand(pitcher, date)
            hand = int(rng.random() < 0.72) if hand is None else hand
            mine = m[side]
            opp[s, side] = pitcher
            ids[s, side] = (draw_nine(mine["cands"], mine["p_hand"][hand], mine["spot"][hand], rng) if mine["cands"]
                            else [OTHER] * 9)
        ids[n_scn, side] = m[side]["nine"]
        opp[n_scn, side] = pitching["starter_ids"][int(np.argmax(p))]
    return ids, opp, m
