"""W177.3 replay: every exit rule on the same minute path, $1 a side, judged beside betting less (SPEC.md).

Usage: score.py <games dir> [<games dir> ...]   (the 176.3 cache and this block's pull). Writes results.json and TABLE.md.
"""
import csv, gzip, hashlib, json, subprocess, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees import exit_rules as ex  # noqa: E402
from prediction_market_bot.quant.money import fee_k007, fee_rate  # noqa: E402

ROWS = HERE.parent / "tree_refit_nba" / "rows_w173_1.csv.gz"
SEED, NIGHTS, BOOT, BOOT_NIGHTS, PER_NIGHT = 1773, 40_000, 1000, 8_000, 15


def fee(ticker: str, price: float) -> float:
    return max(fee_rate(ticker, price), fee_k007(price))


def cents(x) -> float:
    return float(x) if x not in (None, "") else 0.0


def load_game(path: Path, row: dict):
    """(minute path as [(ts, yes_bid, yes_ask)], half-time wall clock) from first play to last, or None."""
    d = json.load(gzip.open(path, "rt"))
    events = [e for p in d["stats"].get("pbp", {}).get("periods", []) for e in p.get("events", []) if e.get("wall_clock")]
    ends = sorted(e["wall_clock"] for e in events if e.get("event_type") == "endperiod")
    if not events or len(ends) < 2 or d["winner"]["ticker"] != row["ticker"]:
        return None
    first, last = min(e["wall_clock"] for e in events), max(e["wall_clock"] for e in events)
    path_ = [(c["end_period_ts"], cents((c.get("yes_bid") or {}).get("close")), cents((c.get("yes_ask") or {}).get("close")))
             for c in d["winner"]["raw"]["candlesticks"] if first <= c["end_period_ts"] <= last + 60]
    return (path_, ends[1]) if len(path_) >= 60 else None


def replay(rule: ex.Rule, ticker: str, entry: float, yes: bool, won: int, path_: list, half_wall: int):
    """(P&L per $1, left early?, fair-market cost per $1) of one bet under one rule."""
    contracts = 1.0 / entry
    held, cash, done, pending, cost = contracts, 0.0, [], None, 0.0
    for ts, yb, ya in path_:
        bid, ask = (yb, ya) if yes else (1 - ya, 1 - yb)
        if pending is not None:                                # decided a minute ago: fill at this minute's bid
            if 0 < bid < 1:
                n = min(pending, held)
                cash += n * (bid - fee(ticker, bid))
                cost += n * (max(ask - bid, 0) / 2 + fee(ticker, bid))
                held, pending = held - n, None
            continue
        if held <= 1e-9:
            break
        d = ex.evaluate(rule, entry=entry, contracts=held, bid=bid if 0 < bid < 1 else None,
                        half_reached=ts >= half_wall, done=done)
        if d.mark:
            done.append(d.mark)
        if d.action != ex.HOLD:
            pending = d.contracts
    pnl = cash + held * won - 1.0 - contracts * fee(ticker, entry)
    return pnl, float(held < contracts - 1e-9), cost


class Nights:
    """One fixed draw of nights from n games: PER_NIGHT games without replacement, one column (side) each."""

    def __init__(self, n: int, nights: int, seed: int):
        rng = np.random.default_rng(seed)
        k = min(PER_NIGHT, n)
        self.game = np.argsort(rng.random((nights, n)), axis=1)[:, :k]
        self.pick = rng.random((nights, k))

    def stats(self, pnl: np.ndarray, valid: np.ndarray):
        """pnl, valid: (games, sides). The side is drawn evenly from the valid ones."""
        count = valid.sum(1)
        first = np.argmax(valid, axis=1)
        side = np.where(count[self.game] == 2, (self.pick < 0.5).astype(int), first[self.game])
        night = pnl[self.game, side].mean(1)
        p1 = np.percentile(night, 1)
        return float(p1), float(night[night <= p1].mean())


def summarise(pnl, base, valid, nights):
    """D = average above betting less at the same worst night; k = that smaller stake."""
    mean, hold_mean = float(pnl[valid].mean()), float(base[valid].mean())
    p1, es = nights.stats(pnl, valid)
    hp1, hes = nights.stats(base, valid)
    k = min(1.0, p1 / hp1) if hp1 < 0 else 1.0
    return dict(mean=mean, hold_mean=hold_mean, worst_1in100=p1, hold_worst=hp1, mean_worst_1pct=es, hold_mean_worst_1pct=hes,
                k=k, D=mean - k * hold_mean)


def boot_D(pnl, base, valid):
    n = len(pnl)
    nights, rng = Nights(n, BOOT_NIGHTS, SEED + 1), np.random.default_rng(SEED + 2)
    out = []
    for _ in range(BOOT):
        i = rng.integers(0, n, n)
        v = valid[i]
        p, b = pnl[i], base[i]
        hp1 = nights.stats(b, v)[0]
        k = min(1.0, nights.stats(p, v)[0] / hp1) if hp1 < 0 else 1.0
        out.append(p[v].mean() - k * b[v].mean())
    return [float(np.percentile(out, 5)), float(np.percentile(out, 95))]


def main(dirs):
    with gzip.open(ROWS, "rt") as f:
        rows = {r["game"]: r for r in csv.DictReader(f) if r["family"] == "winner" and r["band"] == "T3"}
    files = {}
    for d in dirs:
        for p in sorted(Path(d).glob("*.json.gz")):
            files.setdefault(p.name.split(".")[0].split("-", 1)[1], p)
    games, dropped = [], 0
    for g in sorted(set(files) & set(rows), key=lambda g: (rows[g]["date"], g)):
        loaded = load_game(files[g], rows[g])
        if loaded is None:
            dropped += 1
            continue
        games.append((g, rows[g], *loaded))
    n = len(games)
    names = list(ex.RULES)
    pnl = {r: np.zeros((n, 2)) for r in names}
    left = {r: np.zeros((n, 2)) for r in names}
    fair = {r: np.zeros((n, 2)) for r in names}
    kind = np.empty((n, 2), dtype=object)
    for i, (g, row, path_, half_wall) in enumerate(games):
        fav_yes, y = row["venue"] == "home", int(row["y"])
        for side, (entry, yes, won) in enumerate(((float(row["ask"]), fav_yes, y), (1 - float(row["bid"]), not fav_yes, 1 - y))):
            entry = round(entry, 4)
            kind[i, side] = ex.kind_of(entry)
            for r in names:
                pnl[r][i, side], left[r][i, side], fair[r][i, side] = replay(ex.RULES[r], row["ticker"], entry, yes, won, path_, half_wall)

    split = n // 2
    halves = {"fit": slice(0, split), "judge": slice(split, n)}
    table = {}
    for half, sl in halves.items():
        nights = Nights(sl.stop - sl.start, NIGHTS, SEED)
        for k_ in ex.KINDS + ("all",):
            valid = np.ones((sl.stop - sl.start, 2), bool) if k_ == "all" else kind[sl] == k_
            keep = valid.any(1)
            v, ng = valid[keep], int(keep.sum())
            nk = nights if ng == sl.stop - sl.start else Nights(ng, NIGHTS, SEED)
            for r in names:
                p, b = pnl[r][sl][keep], pnl["hold"][sl][keep]
                s = summarise(p, b, v, nk)
                removed, given = s["worst_1in100"] - s["hold_worst"], s["hold_mean"] - s["mean"]
                s.update(games=ng, bets=int(v.sum()), left_early=float(left[r][sl][keep][v].mean()),
                         fair_market_cost=float(fair[r][sl][keep][v].mean()), worst_removed=removed, average_given_up=given,
                         removed_per_cost=None if given <= 0 else removed / given)
                table[f"{half}/{k_}/{r}"] = s

    chosen = {}
    for k_ in ex.KINDS:
        best = max(names, key=lambda r: table[f"fit/{k_}/{r}"]["D"])
        chosen[k_] = best if table[f"fit/{k_}/{best}"]["D"] > 1e-12 else "hold"

    sl = halves["judge"]
    base = pnl["hold"][sl]
    mapped = base.copy()
    for k_ in ex.KINDS:
        mask = kind[sl] == k_
        mapped[mask] = pnl[chosen[k_]][sl][mask]
    every = np.ones((n - split, 2), bool)
    primary = summarise(mapped, base, every, Nights(n - split, NIGHTS, SEED))
    primary["ci90"] = boot_D(mapped, base, every)
    ships = {}
    for k_ in ex.KINDS:
        r = chosen[k_]
        if r == "hold":
            ships[k_] = dict(rule="hold", ships="hold", why="nothing beat betting less on the fit half")
            continue
        valid = kind[sl] == k_
        keep = valid.any(1)
        ci = boot_D(pnl[r][sl][keep], base[keep], valid[keep])
        s = table[f"judge/{k_}/{r}"]
        ok = primary["ci90"][0] > 0 and ci[0] > 0 and s["worst_1in100"] > s["hold_worst"]
        ships[k_] = dict(rule=r, ci90=ci, ships=r if ok else "hold", why="passed" if ok else "did not clear the judge half")

    meta = dict(games=n, dropped_no_clock=dropped, fit_games=split, judge_games=n - split, seed=SEED,
                first=games[0][1]["date"], split_date=games[split][1]["date"], last=games[-1][1]["date"],
                rows_sha256=hashlib.sha256(ROWS.read_bytes()).hexdigest(),
                games_sha256=hashlib.sha256("".join(g[0] for g in games).encode()).hexdigest(),
                commit=subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
                command="score.py " + " ".join(Path(d).as_posix().split("exp_output/")[-1] for d in dirs))
    safe_out(HERE / "results.json").write_text(json.dumps(dict(meta=meta, chosen=chosen, primary=primary, ships=ships, table=table), indent=1))

    c = lambda x: f"{100 * x:+.1f}"
    lines = [f"{n} games ({split} fit, {n - split} judge from {meta['split_date']}), $1 a side. Cents per $1; a night is 15 bets.", ""]
    for half in ("judge", "fit"):
        for k_ in ex.KINDS + ("all",):
            s0 = table[f"{half}/{k_}/hold"]
            lines += [f"### {half}: {k_} ({s0['bets']} bets)", "",
                      "| rule | average | worst night in 100 | left early | beats betting less by | fair-market cost |", "|---|---|---|---|---|---|"]
            lines += [f"| {r} | {c(s['mean'])} | {c(s['worst_1in100'])} | {s['left_early']:.0%} | {c(s['D'])} | {100 * s['fair_market_cost']:.1f} |"
                      for r in names for s in [table[f"{half}/{k_}/{r}"]]]
            lines.append("")
    safe_out(HERE / "TABLE.md").write_text("\n".join(lines))
    print(json.dumps(dict(meta=meta, chosen=chosen, primary=primary, ships=ships), indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
