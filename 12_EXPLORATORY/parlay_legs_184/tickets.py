"""W184.5: last season's NBA legs and the tickets drawn from them by the SPEC's fixed rule (no result chooses a ticket). Read-only on committed files."""
from __future__ import annotations

import gzip
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from prediction_market_bot.board_draws import pairs as P

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP))
from _fence import safe_out  # noqa: E402,F401

QUOTES = EXP / "nba_props_tree_182/quotes.json.gz"
LINES = EXP / "line_choices_183/rows.csv.gz"
W114 = EXP / "sgp_correlation/w114_joint_rows.csv.gz"
WIDEST, LO, HI, PER, SEED = 0.10, 0.15, 0.60, 40, 1845
GLX, GLW = np.polynomial.legendre.leggauss(24)


def quoted(bid, ask) -> bool:
    return bid == bid and ask == ask and bid > 0 and ask < 1 and 0 <= ask - bid <= WIDEST + 1e-9


def legs() -> tuple:
    """{game code: [leg]} and counts. A leg's mid, p (our engine) and y are all the YES side's."""
    raw = json.loads(gzip.open(QUOTES, "rt").read())
    q = pd.DataFrame(raw["rows"], columns=raw["columns"])
    out, n = {}, {"prop_rows": len(q), "prop_no_quote": 0, "prop_sat_out": 0, "prop_settle_disagrees": 0, "prop": 0, "line": 0}
    for r in q.itertuples():
        if not quoted(r.bid60, r.ask60):
            n["prop_no_quote"] += 1
            continue
        if not r.played:
            n["prop_sat_out"] += 1
            continue
        if int(r.actual > r.strike) != int(r.settle):
            n["prop_settle_disagrees"] += 1
            continue
        early = (r.bid240 + r.ask240) / 2 if quoted(r.bid240, r.ask240) else None
        out.setdefault(r.ticker.split("-")[1], []).append(
            {"ticker": r.ticker, "date": r.date, "mid": (r.bid60 + r.ask60) / 2, "early": early, "p": float(r.v2), "y": int(r.settle), "stars_out": int(r.stars_out)})
        n["prop"] += 1
    t = pd.read_csv(LINES, low_memory=False)
    t = t[(t.sport == "NBA") & (t.band == "T3")]
    for r in t.itertuples():
        if not quoted(float(r.bid), float(r.ask)) or r.p != r.p or r.y != r.y:
            continue
        day = pd.to_datetime(r.game[:7], format="%y%b%d").strftime("%Y-%m-%d")
        out.setdefault(r.game, []).append({"ticker": r.ticker, "date": day, "mid": (float(r.bid) + float(r.ask)) / 2, "early": None, "p": float(r.p), "y": int(r.y), "stars_out": None})
        n["line"] += 1
    for g, v in out.items():
        for leg in v:
            leg["game"] = g
            leg["leg"] = P.parse(leg["ticker"], "yes")[0]
    return out, n


def clash(a, b) -> bool:
    """Legs that may not share a ticket: one nests in or settles the other."""
    x, y = a["leg"], b["leg"]
    if a["game"] != b["game"]:
        return False
    if x.kind == "player" and y.kind == "player":
        return (x.team, x.player, x.jersey, x.stat) == (y.team, y.player, y.jersey, y.stat)
    sides = {"ml", "spread"}
    if x.kind in sides and y.kind in sides:
        return True
    if x.kind == y.kind == "total":
        return True
    return x.kind == y.kind == "team_total" and x.side == y.side


def signed(leg: dict, yes: bool) -> dict:
    l = P.parse(leg["ticker"], "yes" if yes else "no")[0]
    early = leg["early"]
    return {"ticker": leg["ticker"], "game": leg["game"], "leg": l, "yes": yes, "mid": leg["mid"] if yes else 1 - leg["mid"],
            "p": float(np.clip(leg["p"] if yes else 1 - leg["p"], 1e-4, 1 - 1e-4)), "y": leg["y"] if yes else 1 - leg["y"],
            "early": None if early is None else early if yes else 1 - early}


def pair_status(a: dict, b: dict) -> str:
    if a["game"] != b["game"]:
        return "cross"
    return P.LINKS.get(P.pair_key(a["leg"], b["leg"]), (0, "untested", 0))[1]


def rng_for(tag: str) -> random.Random:
    return random.Random(SEED * 2**32 + int(hashlib.sha256(tag.encode()).hexdigest()[:8], 16))


def _draw(rng: random.Random, pools: list, size: int, fits, want: int, tries: int) -> list:
    """Up to ``want`` distinct tickets. pools: one list of legs per slot (the same list repeated for a same-game ticket)."""
    got, seen = [], set()
    same = pools[0] is pools[-1]
    for _ in range(tries):
        if len(got) == want:
            break
        pick = rng.sample(pools[0], size) if same else [rng.choice(p) for p in rng.sample(pools, size)]
        sides = [rng.getrandbits(1) for _ in range(size)]
        product = 1.0
        for l, s in zip(pick, sides):
            product *= l["mid"] if s else 1 - l["mid"]
        if not LO <= product <= HI:
            continue
        key = tuple(sorted((l["ticker"], s) for l, s in zip(pick, sides)))
        if key in seen or not fits(pick):
            continue
        seen.add(key)
        got.append([l["signed"][s] for l, s in zip(pick, sides)])
    return got


def tickets(by_game: dict) -> list:
    """[{set, size, night, unit, legs}]; set = priceable | wide | cross."""
    for v in by_game.values():
        for l in v:
            l["signed"] = (signed(l, False), signed(l, True))
    cache = {}

    def pair(a, b):                                  # (may share a ticket, has an accepted link)
        k = (a["ticker"], b["ticker"])
        if k not in cache:
            ok = not clash(a, b)
            cache[k] = (ok, ok and pair_status(a, b) == "accepted")
        return cache[k]

    legal = lambda t: all(pair(x, y)[0] for x, y in itertools.combinations(t, 2))
    priceable = lambda t: all(pair(x, y)[1] for x, y in itertools.combinations(t, 2))
    out, nights = [], {}
    for g in sorted(by_game):
        pool = sorted(by_game[g], key=lambda l: l["ticker"])
        nights.setdefault(pool[0]["date"], []).append(pool)
        players = [l for l in pool if l["leg"].kind == "player" and l["leg"].stat in ("points", "rebounds", "assists")]
        for size in (2, 3):
            for name, src, fits, tries in (("priceable", players, priceable, 8000), ("wide", pool, legal, 2000)):
                if len(src) >= size:
                    for t in _draw(rng_for(f"{name}|{g}|{size}"), [src] * size, size, fits, PER, tries):
                        out.append({"set": name, "size": size, "night": pool[0]["date"], "unit": g, "legs": t})
    for d in sorted(nights):
        for size in (2, 3):
            if len(nights[d]) >= size:
                for t in _draw(rng_for(f"cross|{d}|{size}"), list(nights[d]), size, lambda t: True, PER, 2000):
                    out.append({"set": "cross", "size": size, "night": d, "unit": d, "legs": t})
    return out


def both(pa, pb, r):
    """P(both) under the Gaussian link, vectorised (Gauss-Legendre on the bivariate density from 0 to r)."""
    pa, pb, r = np.broadcast_arrays(np.asarray(pa, float), np.asarray(pb, float), np.asarray(r, float))
    a, b = norm.ppf(pa), norm.ppf(pb)
    out = pa * pb
    for x, w in zip(GLX, GLW):
        s = 0.5 * r * (x + 1)
        out = out + 0.5 * r * w * np.exp(-(a * a - 2 * s * a * b + b * b) / (2 * (1 - s * s))) / (2 * np.pi * np.sqrt(1 - s * s))
    return out


def engine_links() -> dict:
    """{W114 pair class: mean tetrachoric link of the simulated game}."""
    d = pd.read_csv(W114)
    pa, pb, pj = (d[c].to_numpy() for c in ("p_a", "p_b", "p_joint"))
    lo, hi = np.full(len(d), -0.97), np.full(len(d), 0.97)
    for _ in range(40):
        mid = (lo + hi) / 2
        low = both(pa, pb, mid) < pj
        lo, hi = np.where(low, mid, lo), np.where(low, hi, mid)
    d["rho"] = (lo + hi) / 2
    return d.groupby("type").rho.mean().round(4).to_dict()


def engine_rho(a: dict, b: dict, table: dict) -> float:
    """The simulated game's link for two YES legs of one game; 0 for a class it never measured."""
    x, y = a["leg"], b["leg"]
    if x.kind == "player" and y.kind == "player":
        stats = {x.stat, y.stat}
        if (x.team, x.player, x.jersey) == (y.team, y.player, y.jersey):
            name = {"rebounds": "PTS x REB (same player)", "assists": "PTS x AST (same player)", "threes": "PTS x 3PM (same player)"}
            return table.get(name.get(next(iter(stats - {"points"}), ""), ""), 0.0) if "points" in stats else 0.0
        if stats == {"points"}:
            return table["PTS x PTS (teammates)" if x.team == y.team else "PTS x PTS (opponents)"]
        if x.team == y.team and stats == {"points", "assists"}:
            return table["PTS x AST (teammates)"]
        if x.team == y.team and stats == {"rebounds"}:
            return table["REB x REB (teammates)"]
        return 0.0
    if y.kind == "player":
        x, y = y, x
    if x.kind == "player":                                   # x player, y a game line
        own = 1.0 if x.side == y.side else -1.0
        if y.kind == "total":
            return table.get({"points": "TOT x PTS", "threes": "TOT x 3PM"}.get(x.stat, ""), 0.0)
        if y.kind in ("ml", "spread"):
            return own * table.get({"points": "WIN x PTS", "rebounds": "WIN x REB"}.get(x.stat, ""), 0.0)
        return table["TT x PTS (own)"] if x.stat == "points" and own > 0 else 0.0
    kinds = {x.kind, y.kind}
    home = lambda leg: 1.0 if leg.side == "home" else -1.0
    if kinds == {"ml", "total"}:
        return home(x if x.kind == "ml" else y) * table["ML x TOT"]
    if kinds == {"spread", "total"}:
        return home(x if x.kind == "spread" else y) * table["SPR x TOT"]
    if kinds in ({"ml", "team_total"}, {"spread", "team_total"}):
        return (1.0 if x.side == y.side else -1.0) * table["ML x TT"]
    return 0.0
