"""W173.7: the fair (or planted) market shaped like the serving map's fit sample. SPEC.md. The outcome column `y` is never
loaded; no result is read."""
import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from prediction_market_bot.quant import money
from prediction_market_bot.quant import retro_route as rr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
COLS = ["ticker", "series", "sport", "family", "game", "horizon", "mid", "spread"]  # never `y`
FAMILY = {"MONEYLINE": "GAME", "SPREAD": "SPREAD", "RUN_LINE": "SPREAD", "PUCK_LINE": "SPREAD", "GAME_TOTAL": "TOTAL", "TEAM_TOTAL": "TEAMTOTAL"}
HORIZON = {"T1": "24h", "T2": "6h", "T3": "30m"}
RHO = {"NBA": 0.029, "NFL": 0.0, "NHL": 0.0, "MLB": 0.0}  # corr(margin, total): W161.4, W166.2; MLB proxy
ARMS = rr.ARMS  # RIDE, FADE, MODEL_FADE, MOMENTUM
TOTAL_GAMES = 375


@lru_cache(maxsize=None)
def fee(series, price):
    return money.fee(series, price, 1)


def skeleton():
    """The map's leaves: (leaf tuples, fit_rows, fit_games, MODEL_FADE share of rows, stored leaf records)."""
    L = json.load(open(ROOT / "retro_route" / "results.json"))["route"]["leaves"]
    keys = [tuple(l["leaf"]) for l in L]
    rows = np.array([l["fit_rows"] for l in L])
    games = np.array([l["fit_games"] for l in L])
    share = np.array([l["fit"].get("MODEL_FADE", [0, 0])[1] / max(l["fit_rows"], 1) for l in L])
    pooled = defaultdict(lambda: [0.0, 0.0])
    for l in L:
        if l["fit"]:
            pooled[l["leaf"][0]][0] += l["fit"].get("MODEL_FADE", [0, 0])[1]
            pooled[l["leaf"][0]][1] += l["fit_rows"]
    thin = np.array([l["thin"] for l in L])
    share[thin] = [pooled[k[0]][0] / pooled[k[0]][1] for k, t in zip(keys, thin) if t]
    return keys, rows, games, share, L


def sport_games(keys, games):
    big = defaultdict(int)
    for k, g in zip(keys, games):
        big[k[0]] = max(big[k[0]], int(g))
    total = sum(big.values())
    return {s: max(big[s], round(TOTAL_GAMES * g / total)) for s, g in big.items()}


class Books:
    """Real price ladders by (sport, horizon, game, family) and pooled prices by (sport, family, horizon, fav bin)."""

    def __init__(self):
        d = pd.read_parquet(ROOT / "market_calibration" / "rows.parquet", columns=COLS)
        d = d[d.family.isin(set(FAMILY.values())) & (d.mid > 0.02) & (d.mid < 0.98) & (d.spread > 0) & (d.spread <= 0.20)].copy()
        d["team"] = d.ticker.str.rsplit("-", n=1).str[1].str.replace(r"[0-9.]+$", "", regex=True)
        d["sport"] = d.sport.str.upper()
        d.loc[d.family == "TOTAL", "team"] = ""
        self.book, self.pool, self.games, self.series = defaultdict(list), defaultdict(list), defaultdict(set), {}
        self.teams = {}
        for r in d[d.horizon.isin(HORIZON.values())].sort_values(["game", "ticker"]).itertuples():
            fb = rr._bin(max(r.mid, 1 - r.mid))
            t = self.teams.setdefault(r.game, [])
            if r.team and r.team not in t:
                t.append(r.team)
            rung = (r.team, float(r.mid), float(r.spread))  # unrounded: rounding can move a price into the next bin
            self.book[(r.sport, r.horizon, r.game, r.family, fb)].append(rung)
            self.pool[(r.sport, r.family, r.horizon, fb)].append(rung + (r.game,))
            self.pool[(r.sport, r.family, "any", fb)].append(rung + (r.game,))
            self.games[r.sport].add(r.game)
            self.series[(r.sport, r.family)] = r.series
        self.games = {s: sorted(g) for s, g in self.games.items()}

    def team_sign(self, game, team):
        t = self.teams.get(game, [])
        return -1.0 if team in t and t.index(team) % 2 else 1.0


class Slate:
    """One price skeleton: every fit row of the map with its game, contract and price. Outcomes are drawn later."""

    def __init__(self, books: Books, seed: int, skel=None):
        keys, fr, fg, share, _ = skel or skeleton()
        rng = np.random.default_rng(seed)
        self.keys, self.n_leaf = keys, len(keys)
        per_sport = sport_games(keys, fg)
        base, template, offset = {}, {}, 0
        for s, n in sorted(per_sport.items()):
            base[s] = offset
            for i, t in enumerate(rng.choice(len(books.games[s]), size=n)):
                template[offset + i] = books.games[s][t]
            offset += n
        self.n_game = offset
        self.game_sport = [s for s, n in sorted(per_sport.items()) for _ in range(n)]
        cols = defaultdict(list)
        contracts, model_side = {}, {}
        for li, (sport, mtype, band, pbin, mbin) in enumerate(keys):
            fam = FAMILY[mtype.split("_", 1)[1]]
            h = HORIZON[band]
            series = books.series[(sport, fam)]
            n_games, n_rows = int(fg[li]), int(fr[li])
            if not n_games:  # a leaf seen only in the held-out 30%
                continue
            chosen = base[sport] + rng.choice(per_sport[sport], size=n_games, replace=False)
            counts = np.full(n_games, n_rows // n_games)
            counts[: n_rows % n_games] += 1
            for g, c in zip(chosen.tolist(), counts.tolist()):
                tg = template[g]
                rungs = [(r, tg) for r in books.book.get((sport, h, tg, fam, pbin), [])]
                if not rungs:
                    pool = books.pool.get((sport, fam, h, pbin)) or books.pool[(sport, fam, "any", pbin)]
                    want = 1 if fam == "GAME" else min(c, 3)
                    rungs = [(pool[i][:3], pool[i][3]) for i in rng.integers(0, len(pool), want)]
                if fam == "GAME":
                    rungs = rungs[:1]
                start = int(rng.integers(0, len(rungs)))
                for j in range(c):
                    (team, mid, spread), owner = rungs[(start + j) % len(rungs)]
                    sign = books.team_sign(owner, team)
                    var = "M" if fam in ("GAME", "SPREAD") else "T" if fam == "TOTAL" else "TT+" if sign > 0 else "TT-"
                    ck = (g, fam, team, mbin == "na", int(round(mid * 20)))
                    cid = contracts.setdefault(ck, len(contracts))
                    ms = model_side.setdefault((g, var), bool(rng.random() < 0.5))
                    ya, na = mid + spread / 2, 1 - mid + spread / 2
                    cols["leaf"].append(li)
                    cols["game"].append(g)
                    cols["contract"].append(cid)
                    cols["var"].append(var)
                    cols["sign"].append(sign if var == "M" else 1.0)
                    cols["mid"].append(mid)
                    cols["cost_yes"].append(min(ya, 0.995) + fee(series, round(min(ya, 0.995), 4)))
                    cols["cost_no"].append(min(na, 0.995) + fee(series, round(min(na, 0.995), 4)))
                    cols["fav_yes"].append(mid >= 0.5)
                    cols["model_row"].append(bool(rng.random() < share[li]))
                    cols["model_yes"].append(ms)
                    cols["mom"].append({"up": 1, "down": -1}.get(mbin, 0))
                    cols["family"].append(fam)
        self.n_contract = len(contracts)
        for k, v in cols.items():
            setattr(self, k, np.asarray(v))
        self.base_latent()
        # side taken by each arm: +1 YES, -1 NO, 0 none
        fav = np.where(self.fav_yes, 1, -1)
        mf = np.where(self.model_row, np.where(self.model_yes, 1, -1), 0)
        self.sides = np.stack([fav, -fav, mf, self.mom])  # arms x rows

    def base_latent(self):
        """Loadings of each row's latent on the game's (margin, total) factors."""
        rho = np.array([RHO[self.game_sport[g]] for g in self.game])
        a = np.zeros(len(self.leaf))  # on the margin factor
        b = np.zeros(len(self.leaf))  # on the total factor
        a[self.var == "M"] = self.sign[self.var == "M"]
        b[self.var == "T"] = 1.0
        for v, s in (("TT+", 1.0), ("TT-", -1.0)):
            m = self.var == v
            norm_ = np.sqrt(2 * (1 + s * rho[m]))
            a[m], b[m] = s / norm_, 1.0 / norm_
        self.load = (a, b, rho)

    def draw(self, rng, n_draws, dep="base", w=0.0, rows=None):
        """(draws x rows) latent standard normals. dep: base | half | double (w = shared-factor weight for double)."""
        a, b, rho = self.load
        g, contract = self.game, self.contract
        if rows is not None:
            a, b, rho, g, contract = a[rows], b[rows], rho[rows], g[rows], contract[rows]
        zm = rng.standard_normal((n_draws, self.n_game))
        zt = rng.standard_normal((n_draws, self.n_game))
        z = (zm[:, g] * a).astype(np.float32)
        r = rho.astype(np.float32)
        total = zm[:, g] * r + zt[:, g] * np.sqrt(1 - r * r)
        z += (total * b).astype(np.float32)
        if dep == "half":
            eps = rng.standard_normal((n_draws, self.n_contract))
            z = np.float32(np.sqrt(0.5)) * z + np.float32(np.sqrt(0.5)) * eps[:, contract].astype(np.float32)
        elif dep == "double":
            f = rng.standard_normal((n_draws, self.n_game))
            z = np.float32(np.sqrt(1 - w)) * z + np.float32(np.sqrt(w)) * f[:, g].astype(np.float32)
        return z

    def mean_abs_corr(self, dep="base", w=0.0, pairs=4000, seed=1):
        """Mean |latent correlation| between two different contracts of one game (by simulation)."""
        rng = np.random.default_rng(seed)
        first = np.unique(self.contract, return_index=True)[1]
        games = rng.choice(self.n_game, size=60, replace=False)
        rows = first[np.isin(self.game[first], games)]
        z = self.draw(rng, pairs, dep, w, rows)
        out = []
        for gm in games:
            idx = np.flatnonzero(self.game[rows] == gm)
            if len(idx) > 1:
                c = np.corrcoef(z[:, idx].T)
                out.extend(np.abs(c[np.triu_indices(len(idx), 1)]))
        return float(np.mean(out))

    def double_weight(self):
        target = min(1.0, 2 * self.mean_abs_corr())
        lo, hi = 0.0, 1.0
        for _ in range(8):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self.mean_abs_corr("double", mid) < target else (lo, mid)
        return (lo + hi) / 2

    def p_true(self, planted=None, edge=0.0):
        """True P(YES) per row. planted: {leaf: arm index 0 RIDE or 1 FADE} given `edge` net after costs."""
        p = self.mid.astype(float).copy()
        for li, ai in (planted or {}).items():
            m = np.flatnonzero(self.leaf == li)
            side = self.sides[ai, m]
            cost = np.where(side > 0, self.cost_yes[m], self.cost_no[m])
            q = np.clip(cost + edge, 0.001, 0.999)
            p[m] = np.where(side > 0, q, 1 - q)
        return p

    def nets(self, y):
        """(arms x draws x rows) net per contract, NaN where the arm takes no position. y: bool (draws x rows)."""
        out = []
        for side in self.sides:
            net = np.where(side > 0, y - self.cost_yes, (~y) - self.cost_no).astype(np.float64)
            net[:, side == 0] = np.nan
            out.append(net)
        return out

    def true_net(self, p):
        """(leaf x arm) expected net per row of each arm."""
        out = np.full((self.n_leaf, len(ARMS)), np.nan)
        for a, side in enumerate(self.sides):
            m = side != 0
            v = np.where(side > 0, p - self.cost_yes, (1 - p) - self.cost_no)[m]
            n = np.bincount(self.leaf[m], minlength=self.n_leaf)
            with np.errstate(invalid="ignore"):
                out[:, a] = np.bincount(self.leaf[m], v, self.n_leaf) / n
        return out

    def bets(self):
        """(leaf x arm) distinct (contract, side) the arm would bet."""
        out = np.zeros((self.n_leaf, len(ARMS)))
        for a, side in enumerate(self.sides):
            m = side != 0
            u = np.unique(np.stack([self.leaf[m], self.contract[m], side[m]]), axis=1)
            out[:, a] = np.bincount(u[0], minlength=self.n_leaf)
        return out

    def outcomes(self, z, p):
        return z > norm.ppf(1 - p).astype(np.float32)
