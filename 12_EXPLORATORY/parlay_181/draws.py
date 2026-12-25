"""W181.6 step 3: the same twenty pairs in our own simulated games, base and Wave-corrected, against the measured link (``draws.json``).

NFL: the frozen player layer (base, ``w166_2_nfl_a``) on the same player-games and lines as ``history.py``, on W166.2's proxy board (margin
N(spread_line, 13.5), total N(total_line, 13.0)); 2021-24 and 2025 apart, because W166.2 chose its correction on 2025. NBA: W161.4's saved
2025-26 readings, no rebuild.
    PYTHONPATH=src python3 12_EXPLORATORY/parlay_181/draws.py --nfl <passyds_cache> --nflverse <dir>
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

import history as H
from fit import both
from prediction_market_bot.board_draws import pairs as P
from prediction_market_bot.nfl_engine import player_layer as PLY
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
N, SIG_M, SIG_T = 4000, 13.5, 13.0
VERSIONS = ("base", "w166_2_nfl_a")
SAVED = HERE.parent / "joint_structure"
NBA_SAVED = {"nba|assists|rebounds|same": "reb_x_ast", "nba|points|points|mates": "teammates_pts"}


class Collect(H.Out):
    """history.py's walk, keeping each game's legs instead of the outcomes."""

    def __init__(self, wanted):
        super().__init__(wanted)
        self.kept = []

    def game(self, sport, season, gid, entities):
        self.kept.append((season, gid, entities))


def draws(cache: Path, kept) -> dict:
    """{(version, key, split): [(pa, pb, pab, weight), ...]} from the layer's draws."""
    layer = PLY.load_frozen(REPO / "models")
    w = PLY.load_week_stats(cache, range(2019, 2026))
    w = PLY.add_rates(w[w.season_type == "REG"], layer.priors)
    stats = ("PASSYDS", "RECYDS", "RSHYDS", "TD")
    rates = {(r.player_id, r.game_id): {s: getattr(r, "rate_" + s) for s in stats} | {"n": r.n_prior} for r in w.itertuples()}
    g = pd.read_csv(cache.parent / "w179_6_nflverse" / "games.csv").set_index("game_id")
    out = defaultdict(list)
    for gi, (season, gid, entities) in enumerate(kept):
        r = g.loc[gid]
        if pd.isna(r.spread_line) or pd.isna(r.total_line):
            continue
        split = "2025" if season == 2025 else "2021-24"
        for version in VERSIONS:
            spec = PLY.JOINT_V2_SPECS[version]
            rng = np.random.default_rng(gi)
            m = rng.normal(r.spread_line, SIG_M, N)
            tot = np.maximum(rng.normal(r.total_line, SIG_T, N), 10.0)
            hp, ap = np.maximum(np.rint((tot + m) / 2), 0), np.maximum(np.rint((tot - m) / 2), 0)
            z, players, legs = {}, {}, []
            for leg, lines in entities:
                home = leg.side == "home"
                own, opp = (hp, ap) if home else (ap, hp)
                if leg.kind == "player":
                    rate = rates.get((leg.player, gid))
                    if rate is None or rate["n"] < PLY.MIN_PRIOR:
                        legs.append(None)
                        continue
                    if spec and leg.team not in z:
                        z[leg.team] = np.exp(spec["s_team"] * rng.standard_normal(N) - 0.5 * spec["s_team"] ** 2)
                    if spec and leg.player not in z:
                        z[leg.player] = np.exp(spec["s_player"] * rng.standard_normal(N) - 0.5 * spec["s_player"] ** 2)
                    k = (leg.player, leg.stat)
                    if k not in players:
                        ctr = (float((own - opp).mean()), float((own + opp).mean())) if spec else None
                        mu, alpha = PLY.joint_v2_mu_alpha(layer, leg.stat, float(rate[leg.stat]), own, opp, spec,
                                                          z.get(leg.team, 1.0), z.get(leg.player, 1.0), ctr)
                        players[k] = rng.negative_binomial(1.0 / alpha, 1.0 / (1.0 + alpha * mu))
                    value = players[k]
                elif leg.kind == "total":
                    value = hp + ap
                else:
                    value = own - opp
                legs.append([value >= line for line, _, _ in lines])
            for (i, (a, _)), (j, (b, _)) in itertools.combinations(enumerate(entities), 2):
                key = P.pair_key(a, b)
                if key not in out_keys or not legs[i] or not legs[j]:
                    continue
                x, y = (legs[i], legs[j]) if (P.leg_type(a), a.team or "") == H.k_first(a, b) else (legs[j], legs[i])
                wt = 1.0 / (len(x) * len(y))
                for xa, ya in itertools.product(x, y):
                    out[(version, "|".join(key), split)].append((xa.mean(), ya.mean(), (xa & ya).mean(), wt))
    return out


def implied_rho(rows) -> float:
    """The one link that gives the draws' own average "both" at the draws' own single-leg chances."""
    r = np.array(rows)
    pa, pb = np.clip(r[:, 0], 0.001, 0.999), np.clip(r[:, 1], 0.001, 0.999)
    a, b, w = norm.ppf(pa), norm.ppf(pb), r[:, 3]
    target = np.dot(w, r[:, 2])
    f = lambda rho: float(np.dot(w, both(pa, pb, a, b, rho)) - target)
    lo, hi = -0.95, 0.97
    if f(lo) >= 0:
        return lo
    if f(hi) <= 0:
        return hi
    return float(brentq(f, lo, hi, xtol=1e-4))


def main() -> None:
    global out_keys
    ap = argparse.ArgumentParser()
    ap.add_argument("--nfl", type=Path, required=True)
    ap.add_argument("--nflverse", type=Path, required=True)
    a = ap.parse_args()
    bought = json.loads((HERE / "bought.json").read_text())
    out_keys = {tuple(k.split("|")) for k, _ in bought["top20"]}
    collect = Collect(out_keys)
    H.nfl(a.nfl, a.nflverse, H.Lines(bought["lines"]), collect)
    d = draws(a.nfl, collect.kept)
    links = json.loads((HERE / "links.json").read_text())
    saved = {v: json.loads((SAVED / f).read_text()) for v, f in (("base", "result_atlas_nba_all_base.json"),
                                                                    ("corrected", "result_heldout_nba_w161_4_nba_a.json"))}
    out = {}
    for key, m in links.items():
        pa, pb = m["pa"], m["pb"]
        cents = lambda rho: float(100 * (both(pa, pb, norm.ppf(pa), norm.ppf(pb), rho) - pa * pb))
        row = {"measured_rho": m["rho"], "measured_cents": m["cents"]}
        if key.startswith("nfl"):
            for split in ("2021-24", "2025"):
                for version in VERSIONS:
                    rows = d.get((version, key, split))
                    if rows:
                        rho = implied_rho(rows)
                        row[f"{version}_{split}"] = {"rho": rho, "cents": cents(rho), "n": len(rows)}
        elif key in NBA_SAVED:
            row["saved_2025_26"] = {v: _find(saved[v], NBA_SAVED[key]) for v in saved}
        else:
            row["note"] = "draws not measured"
        out[key] = row
    safe_out(HERE / "draws.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


def _find(tree, name):
    """The saved reading for a pair, wherever the file nests it."""
    if isinstance(tree, dict):
        if name in tree:
            return {k: tree[name][k] for k in ("rho_real", "rho_draws", "n_units") if k in tree[name]}
        for v in tree.values():
            hit = _find(v, name)
            if hit:
                return hit
    return None


if __name__ == "__main__":
    main()
