"""W138.3 power calendar for the pot-of-gold arm (same family as scripts/w137_1_split_calendar.py).

For each family node that can earn the arm: bootstrap the family's logged per-game payoffs (scripts/w138_3_pot_summary.py output),
shifted so the per-contract net equals an assumed true value mu (every row's net += mu - m_hat: s_g += n_g (mu - m_hat), the
stake B_g unchanged), draw the family's recent games-per-week from them, and apply the router-v2 pot-of-gold rule as the pipeline does:
  key 2: the betting e-process (evidence/betting.py) has EVER reached 10 (running max, as pipeline.Result.path_log_e);
  key 1: P(net > 0) >= 0.90 now, from the row-pooled mean, its game-clustered variance and the root prior N(0, 0.10^2)
         (no sibling pooling: this is an upper bound on weeks, as calendar.weeks_to_bar is).
It answers "how long if the net is really mu", not "will it": mu is a design value. The null second moment of a game's return,
(1 - c)/c with c the game's mean cost per row, stands in for the per-row sums the pipeline has. Combos: a stylised calendar (one
effective contract per game at the logged mean ask), because no combo row has a settlement joined yet.
Run: PYTHONPATH=src python3 scripts/w138_3_pot_calendar.py [summary.json] [out_prefix]"""
import json
import math
import random
import statistics
import sys

from prediction_market_bot.decision_trees.evidence import betting as B
from prediction_market_bot.decision_trees.evidence.model import norm_cdf

NEED = math.log(10.0)
ROOT_VAR = 0.10 ** 2
HORIZON = {"NFL": 4, "NBA": 17, "NHL": 17, "MLB": 0}  # weeks 2026-12-15 -> end of regular season; MLB idle until 2027
MUS = (0.01, 0.02, 0.03, 0.05)
SIMS = 300
MIN_GAMES = 30  # a family with fewer logged games has no payoff shape to bootstrap: listed, not simulated


def sim_once(games, mu, m_hat, per_week, horizon, rng):
    """games: [[look, s, B, n]] -> (week the arm is earned or None, week key 2 alone is first met or None)."""
    stats = [0.0, 0.0, 0.0, 0]  # S1, S2, SQ, games (betting.update layout)
    ss = sn = nn = tot_s = tot_n = 0.0
    run = best = 0.0
    e_wk = arm_wk = None
    for w in range(1, horizon + 1):
        k = int(per_week) + (1 if rng.random() < per_week - int(per_week) else 0)
        xs, qs = [], []
        for _ in range(k):
            _, s, b, n = games[rng.randrange(len(games))]
            s2 = s + n * (mu - m_hat)
            c = min(0.99, max(0.01, b / n))
            xs.append(s2 / b)
            qs.append((1.0 - c) / c)
            ss += s2 * s2
            sn += s2 * n
            nn += n * n
            tot_s += s2
            tot_n += n
        run += B.log_wealth(B.bet_fraction(stats[0], stats[1], stats[2]), xs)
        best = max(best, run)
        B.update(stats, xs, qs)
        if e_wk is None and best >= NEED:
            e_wk = w
        g = stats[3]
        if arm_wk is None and best >= NEED and g >= 2 and tot_n > 0:
            m = tot_s / tot_n
            se2 = g / (g - 1.0) * (ss - 2 * m * sn + m * m * nn) / tot_n ** 2
            if se2 > 0:
                p = 1.0 / ROOT_VAR + 1.0 / se2
                if norm_cdf(((m / se2) / p) * math.sqrt(p)) >= 0.90:
                    arm_wk = w
    return arm_wk, e_wk


def cell(games, mu, per_week, horizon, seed):
    m_hat = sum(g[1] for g in games) / sum(g[3] for g in games)
    rng = random.Random(seed)
    arm, e = [], []
    for _ in range(SIMS):
        a, b = sim_once(games, mu, m_hat, per_week, horizon, rng)
        arm.append(a)
        e.append(b)
    got = sorted(a for a in arm if a is not None)
    return {"p_earned_in_season": round(len(got) / SIMS, 3), "median_week": (got[len(got) // 2] if len(got) * 2 > SIMS else None),
            "p_key2_alone": round(sum(b is not None for b in e) / SIMS, 3)}


def stylised_combo(c, per_week, mu, horizon, seed, sims=SIMS):
    """One effective contract per game at all-in cost c; win probability c + mu (so net = mu per contract)."""
    rng = random.Random(seed)
    games = [[0, (1 - c) if i < 1000 * (c + mu) else -c, c, 1] for i in range(1000)]
    m_hat = sum(g[1] for g in games) / 1000.0
    arm = [sim_once(games, mu, m_hat, per_week, horizon, rng)[0] for _ in range(sims)]
    got = sorted(a for a in arm if a is not None)
    return {"p_earned_in_season": round(len(got) / sims, 3), "median_week": (got[len(got) // 2] if len(got) * 2 > sims else None)}


def main(path="12_EXPLORATORY/pot_of_gold_evidence/pot_summary_20261203.json", prefix="12_EXPLORATORY/pot_of_gold_evidence/CALENDAR"):
    j = json.load(open(path))
    rows, lines = [], []
    lines += ["| family | games logged | games/wk (last 4 looks) | season weeks | observed net/contract | " +
              " | ".join(f"true net {m:+.2f}" for m in MUS) + " |", "|---|---|---|---|---|" + "---|" * len(MUS)]
    for fam, v in sorted(j["families"].items()):
        sport = fam.split("|")[0]
        pg = v["per_game"]
        looks = sorted({x[0] for x in pg})
        recent = [x for x in pg if x[0] > looks[-1] - 4]
        per_week = len(recent) / 4.0
        hz = HORIZON.get(sport, 0)
        obs = v["net"]["mean"]
        cells = []
        for i, mu in enumerate(MUS):
            if hz == 0 or len(pg) < MIN_GAMES:
                cells.append(None)
                continue
            cells.append(cell(pg, mu, per_week, hz, 7 + i))
        rows.append({"family": fam, "games": v["games"], "games_per_week": per_week, "season_weeks": hz, "observed_net": obs,
                     "calendar": {f"{m:+.2f}": c for m, c in zip(MUS, cells)}})
        txt = [("idle/thin" if c is None else f"{int(round(c['p_earned_in_season'] * 100))}% by season end"
                + (f", median wk {c['median_week']}" if c["median_week"] else "")) for c in cells]
        lines.append(f"| {fam} | {v['games']} | {per_week:.0f} | {hz} | {obs:+.3f} | " + " | ".join(txt) + " |")
    combo = {f"{m:+.2f}": stylised_combo(0.069, 40.0, m, 17, 99) for m in MUS}
    lines += ["", "Combos (stylised: NBA same-game combos with a quoted ask <= 0.15 and an engine price; 35 games in the 4.2-day log window; "
              "one effective contract per game at the logged mean ask 0.069; 40 games/wk assumed (the NBA schedule caps near 50); 17 weeks):",
              "| " + " | ".join(f"true net {m:+.2f}" for m in MUS) + " |", "|" + "---|" * len(MUS),
              "| " + " | ".join(f"{int(round(c['p_earned_in_season'] * 100))}%" + (f", median wk {c['median_week']}" if c["median_week"] else "")
                                for c in combo.values()) + " |"]
    with open(prefix + ".json", "w") as fh:
        json.dump({"schema": 1, "sims": SIMS, "summary": path, "rows": rows, "combos_stylised": combo}, fh, indent=1, sort_keys=True)
    with open(prefix + ".md", "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
