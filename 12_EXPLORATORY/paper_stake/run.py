"""W177.4: four staking rules in known worlds. SPEC.md. Simulated outcomes only; no result is read.
PYTHONPATH=src python3 12_EXPLORATORY/paper_stake/run.py  -> out_worlds.json, WORLDS.md"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
for p in (HERE.parent, HERE.parent / "bet_selectivity"):
    sys.path.insert(0, str(p))
from _fence import safe_out  # noqa: E402
import bet_rules as br  # noqa: E402
import sim  # noqa: E402
from prediction_market_bot.c4_risk_engine import paper_stake as ps  # noqa: E402
from prediction_market_bot.quant.inference import benjamini_hochberg  # noqa: E402

SLATES, SEASONS, LIMIT_DRAWS, N_PLANT, NIGHT_GAMES = 40, 50, 4000, 18, 8
WORLDS = {"fair": (0.0, False), "plus2": (0.02, False), "plus4": (0.04, False), "wrong4": (0.04, True)}
RULES = ("flat", "kelly", "half", "rule")
DIAG = ("oracle", "rule_4x", "flat_lim", "nofloor")  # not part of the pass rule
RULES += DIAG


def history(s, p, rng, k):
    """(mean, se, games) per (arm RIDE|FADE, leaf) from k independent outcome draws pooled."""
    nets = s.nets(s.outcomes(s.draw(rng, k), p))
    st = [[br.clustered_stats(nets[a][d], s.leaf, s.game, s.n_leaf, s.n_game) for d in range(k)] for a in (0, 1)]
    mean = np.array([np.mean([x[0] for x in a], axis=0) for a in st])
    se = np.array([np.sqrt(np.sum([x[1] ** 2 for x in a], axis=0)) / k for a in st])
    games = np.array([np.sum([x[3] for x in a], axis=0) for a in st])
    return mean, se, games


def records(s, p, p_true_net, rng, armable, times):
    """Per armable leaf: the arm picked on the fit draw, its Record on unseen games, and plain Kelly's measured net."""
    fit = history(s, p, rng, times)
    unseen = history(s, p, rng, times)
    fwd = history(s, p, rng, times)
    arm = {int(li): int(np.nanargmax(fit[0][:, li])) for li in armable}
    judged_p = []
    for li, a in arm.items():
        se = max(float(fwd[1][a, li]), 1e-6)
        judged_p.append((li, float(norm.sf(fwd[0][a, li] / se)), fwd[0][a, li] - ps.Z90 * se > 0))
    keep = benjamini_hochberg([x[1] for x in judged_p], q=0.10)
    rejected = keep["rejected"] if isinstance(keep, dict) else keep
    judged = {li: bool(low) and bool(r) for (li, _, low), r in zip(judged_p, rejected)}
    rec, kelly = {}, {}
    for li, a in arm.items():
        both = [(x[0][a, li], x[1][a, li], x[2][a, li]) for x in (unseen, fwd)]
        rec[li] = ps.Record(float(np.mean([b[0] for b in both])), int(sum(b[2] for b in both)),
                            float(np.sqrt(sum(b[1] ** 2 for b in both)) / 2), judged[li])
        if unseen[0][a, li] <= 0:  # the step needs a positive unseen result
            rec[li] = ps.Record(min(rec[li].mean, 0.0), rec[li].games, rec[li].se)
        kelly[li] = float(np.mean([x[0][a, li] for x in (fit, unseen, fwd)]))
    return arm, rec, kelly


def bet_table(s, arm):
    """One row per distinct (contract, side) of each routed leaf's arm."""
    rows, sides = [], []
    for li, a in arm.items():
        m = np.flatnonzero((s.leaf == li) & (s.sides[a] != 0))
        _, first = np.unique(np.stack([s.contract[m], s.sides[a, m]]), axis=1, return_index=True)
        rows.extend(m[first].tolist())
        sides.extend(s.sides[a, m[first]].tolist())
    rows, sides = np.array(rows), np.array(sides)
    return rows, sides, np.where(sides > 0, s.cost_yes[rows], s.cost_no[rows])


def night_pnls(s, rows, sides, cost, seed, night_of):
    """{night: (bet indices, draws x bets net per $)} at the market's own price, with the slate's correlation. Drawn once per world."""
    rng = np.random.default_rng([seed, 77])
    nights = night_of[s.game[rows]]
    out = {}
    for n in np.unique(nights):
        idx = np.flatnonzero(nights == n)
        fair = s.outcomes(s.draw(rng, LIMIT_DRAWS, rows=rows[idx]), s.mid[rows[idx]].astype(float))
        out[n] = (idx, np.where(sides[idx] > 0, fair, ~fair).astype(np.float32) / cost[idx].astype(np.float32) - 1.0)
    return out


def limited(game, usd, pnls):
    """The real ``apply_limits``, one night at a time."""
    tail = max(int(LIMIT_DRAWS * 0.01), 1)
    out = np.zeros(len(usd))
    for idx, pnl in pnls.values():
        def worst(legs):
            dep = pnl[:, [b["j"] for b in legs]] @ np.array([b["stake_usd"] for b in legs], np.float32)
            return max(0.0, float(-np.partition(dep, tail)[:tail].mean()))

        bets = [{"i": int(i), "j": j, "g": int(game[i]), "stake_usd": float(usd[i])} for j, i in enumerate(idx) if usd[i] > 0]
        for b in ps.apply_limits(bets, game_of=lambda b: b["g"], game_worst=worst, night_worst=worst):
            out[b["i"]] = b["stake_usd"]
    return out


def season_stats(stake, ret, nights, compound):
    """(log growth, P&L $, worst drawdown, ever lost half) per season. stake: $ on a $1,000 bankroll; ret: seasons x bets."""
    order = np.unique(nights)
    night = np.stack([ret[:, nights == n] @ stake[nights == n] for n in order], axis=1)  # seasons x nights, $
    if compound:
        path = ps.BANKROLL_USD * np.cumprod(np.maximum(1.0 + night / ps.BANKROLL_USD, 1e-9), axis=1)
    else:
        path = ps.BANKROLL_USD + np.cumsum(night, axis=1)
    path = np.concatenate([np.full((len(path), 1), ps.BANKROLL_USD), path], axis=1)
    peak = np.maximum.accumulate(path, axis=1)
    end = np.maximum(path[:, -1], 1e-6)
    return (np.log(end / ps.BANKROLL_USD), path[:, -1] - ps.BANKROLL_USD, (1 - path / peak).max(1),
            (path <= ps.BANKROLL_USD / 2).any(1))


_SHARED = []


def one_slate(seed):
    if not _SHARED:
        _SHARED.extend((sim.Books(), sim.skeleton()))
    books, skel = _SHARED
    s = sim.Slate(books, seed, skel)
    fr, fg = skel[1], skel[2]
    armable = np.flatnonzero((fr >= br.MIN_ROWS) & (fg >= br.MIN_GAMES))
    night_of = np.random.default_rng(20_000 + seed).permutation(s.n_game) // NIGHT_GAMES
    out = {}
    for w, (world, (edge, wrong)) in enumerate(WORLDS.items()):
        rng = np.random.default_rng([seed, w])
        pick = np.random.default_rng(10_000 + seed).choice(armable, size=2 * N_PLANT, replace=False)
        arms_of = np.random.default_rng(11_000 + seed).integers(0, 2, size=2 * N_PLANT)
        set_a = {int(i): int(a) for i, a in zip(pick[:N_PLANT], arms_of[:N_PLANT])}
        set_b = {int(i): int(a) for i, a in zip(pick[N_PLANT:], arms_of[N_PLANT:])}
        p_hist = s.p_true(set_a if edge else None, edge)
        p_bet = s.p_true(set_b, edge) if wrong else p_hist
        tn = s.true_net(p_bet)
        arm, rec, kelly = records(s, p_hist, tn, rng, armable, 1)
        _, rec4, _ = records(s, p_hist, tn, np.random.default_rng([seed, w, 4]), armable, 4)
        rows, sides, cost = bet_table(s, arm)
        leaf = s.leaf[rows]
        nights = night_of[s.game[rows]]
        y = s.outcomes(s.draw(rng, SEASONS, rows=rows), p_bet[rows])
        ret = np.where(sides > 0, y, ~y) / cost[None, :] - 1.0

        e = np.array([kelly[li] for li in leaf])
        f = np.where(e > 0, e / (1 - cost), 0.0)
        for n in np.unique(nights):
            total = f[nights == n].sum()
            if total > 1:
                f[nights == n] /= total
        stakes = {"flat": np.ones(len(rows)), "kelly": f * ps.BANKROLL_USD, "half": 0.5 * f * ps.BANKROLL_USD}
        pnls = night_pnls(s, rows, sides, cost, seed, night_of)
        steps, found = {}, {}
        planted = set(set_b if wrong else set_a) if edge else set()
        for name, book in (("rule", rec), ("rule_4x", rec4), ("oracle", None)):
            sized = []
            for li, c, a in zip(leaf, cost, [arm[int(x)] for x in leaf]):
                r = book[int(li)] if book is not None else ps.Record(float(np.nan_to_num(tn[li, a])), 10 ** 9, 0.0, True)
                sized.append(ps.size(True, r, float(c)))
            usd = np.array([x.usd for x in sized])
            stakes[name] = limited(s.game[rows], usd, pnls)
            if name == "rule":
                steps = {k: sum(x.step == k for x in sized) for k in (ps.MEASURING, ps.UNSEEN, ps.JUDGED)}
                stakes["flat_lim"] = limited(s.game[rows], np.ones(len(rows)), pnls)
                up = np.where([x.step == ps.MEASURING for x in sized], 0.0, usd)
                stakes["nofloor"] = limited(s.game[rows], up, pnls)
                # which armable leaves reach which step: truly good (net > 0 in the betting seasons) v not
                for li, a in arm.items():
                    step = ps.step_of(True, rec[li])
                    kind = "good" if tn[li, a] > 0 else "not"
                    found[kind] = found.get(kind, 0) + 1
                    found[f"{kind}_{step}"] = found.get(f"{kind}_{step}", 0) + 1
        res = {}
        for name in RULES:
            g, pnl, dd, half = season_stats(stakes[name], ret, nights, compound=name != "flat")
            res[name] = {"growth": g, "pnl": pnl, "dd": dd, "half": half, "staked": float(stakes[name].sum())}
        out[world] = {"rules": res, "bets": len(rows), "steps": steps, "found": found}
    return out


def summarise(results):
    out = {}
    for world in WORLDS:
        out[world] = {"bets": float(np.mean([r[world]["bets"] for r in results])),
                      "found": {k: float(np.mean([r[world]["found"].get(k, 0) for r in results]))
                                for k in sorted({k for r in results for k in r[world]["found"]})},
                      "steps": {k: float(np.mean([r[world]["steps"][k] for r in results])) for k in results[0][world]["steps"]}}
        flat = np.array([r[world]["rules"]["flat"]["pnl"].mean() for r in results])
        for name in RULES:
            cat = lambda k: np.concatenate([r[world]["rules"][name][k] for r in results])  # noqa: E731
            diff = np.array([r[world]["rules"][name]["pnl"].mean() for r in results]) - flat
            out[world][name] = {"ruined": float((cat("pnl") <= -ps.BANKROLL_USD).mean()), "growth": float(cat("growth").mean()), "pnl": float(cat("pnl").mean()),
                                "dd50": float(np.median(cat("dd"))), "dd95": float(np.quantile(cat("dd"), 0.95)),
                                "p_half": float(cat("half").mean()),
                                "staked": float(np.mean([r[world]["rules"][name]["staked"] for r in results])),
                                "pnl_vs_flat": float(diff.mean()), "pnl_vs_flat_se": float(diff.std(ddof=1) / np.sqrt(len(diff)))}
    return out


def table(out):
    lines = [f"# W177.4 worlds: {SLATES} slates x {SEASONS} seasons = {SLATES * SEASONS} seasons per world, $1,000 paper", "",
             "| world | rule | staked $ | mean P&L $ | log growth | median worst DD | 95th worst DD | P(lose half) |",
             "|---|---|---|---|---|---|---|---|"]
    for world in WORLDS:
        for name in RULES:
            v = out[world][name]
            growth = f"ruin in {v['ruined']:.0%}" if v["ruined"] > 0 else f"{v['growth']:+.4f}"
            label = f"{name} (diag)" if name in DIAG else name
            lines.append(f"| {world} | {label} | {v['staked']:,.0f} | {v['pnl']:+.1f} | {growth} | "
                         f"{v['dd50']:.1%} | {v['dd95']:.1%} | {v['p_half']:.1%} |")
    a, b = out["plus4"], out["fair"]
    grow = a["flat"]["ruined"] > a["rule"]["ruined"] or a["rule"]["growth"] > a["flat"]["growth"]
    dd = a["rule"]["dd50"] <= a["flat"]["dd50"]
    fair = b["rule"]["pnl_vs_flat"] >= -2 * b["rule"]["pnl_vs_flat_se"]
    lines += ["", "## Pass rule (declared in SPEC before the run)",
              f"- +4c growth above flat: {grow} (rule {a['rule']['growth']:+.4f}; flat lost the whole bankroll in {a['flat']['ruined']:.0%} of seasons)",
              f"- +4c median worst drawdown no worse than flat: {dd} ({a['rule']['dd50']:.2%} v {a['flat']['dd50']:.2%})",
              f"- fair: P&L minus flat {b['rule']['pnl_vs_flat']:+.1f} (2 SE {2 * b['rule']['pnl_vs_flat_se']:.1f}): {fair}",
              f"- VERDICT: {'PASS' if grow and dd and fair else 'FAIL'}", "",
              "Armable leaves per slate, truly good v not, by the step the rule gave them: " + "; ".join(
                  f"{w}: " + ", ".join(f"{k} {v:.1f}" for k, v in out[w]["found"].items()) for w in WORLDS), "",
              "Bets per season and the rule's step counts: " + "; ".join(
                  f"{w}: {out[w]['bets']:.0f} bets, " + ", ".join(f"{k} {v:.0f}" for k, v in out[w]["steps"].items()) for w in WORLDS)]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    with Pool(5) as pool:
        results = pool.map(one_slate, range(SLATES))
    out = summarise(results)
    safe_out(HERE / "out_worlds.json").write_text(json.dumps(out, indent=1))
    safe_out(HERE / "WORLDS.md").write_text(table(out))
    print(table(out))
