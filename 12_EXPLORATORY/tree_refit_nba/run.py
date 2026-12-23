"""W173.1: NBA state tree + factor splits, per SPEC.md.

  run.py rows    build rows_w173_1.csv.gz from the candle sets
  run.py fit     fit games only: tree and flip rules -> leaf_map_w173_1.json, plus the detectable effect
  run.py judge   judge games only, with the committed map -> result_w173_1.json (one look)
EXPLORATORY."""
import csv, dataclasses, gzip, io, json, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

import numpy as np
import pandas as pd

import lib
sys.path.append(str(lib.REPO / "12_EXPLORATORY" / "archive_nba_split"))
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402
from prediction_market_bot.decision_trees import leaf_map as lm, pam_splits as ps  # noqa: E402
from prediction_market_bot.decision_trees.filters.nba_depth import rest_leaves  # noqa: E402
from prediction_market_bot.decision_trees.nba_pam_inputs import rotation  # noqa: E402
from prediction_market_bot.pam.schema import PamRecord  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402
from prediction_market_bot.quant.money import fee  # noqa: E402

NOW = "2026-12-23T00:00:00Z"
TIMES = {24: "T1", 6: "T2", 2: "H2", 1: "T3"}
BINS = (0.5, 0.65, 0.8, 0.85, 0.92)          # fav price -> 2..6 (2, 3 = serving map's; serving 4 = 80c+)
MTYPE = {"winner": "NBA_MONEYLINE", "spread": "NBA_SPREAD", "total": "NBA_GAME_TOTAL", "teamtotal": "NBA_TEAM_TOTAL"}
ARMS = ("RIDE", "FADE", "FOLLOW")
FACTORS = ("lineup_out", "rest", "venue", "pace", "three", "rotation", "pam")
MIN_LEAF, MIN_JUDGE, MIN_FLIP, Z = 20, 10, 20, 1.2816
ROWS, MAP = lib.HERE / "rows_w173_1.csv.gz", lib.HERE / "leaf_map_w173_1.json"


# ---------------------------------------------------------------- rows ----
def candle_sets(chosen):
    """{ticker: [(ts, bid, ask)]}, first non-empty source wins: 1-minute, hourly cache, this block's pull."""
    out = {}
    def take(ticker, c):
        if ticker in chosen and ticker not in out and c:
            out[ticker] = sorted((int(t), float(b), float(a)) for t, b, a in c if b is not None and a is not None)
    for s in ("KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL"):
        for r in lib.jl(lib.DEPTH / f"candles_{s}.jsonl"):
            take(r["ticker"], r["c"])
    for s in ("KXNBAGAME", "KXNBATEAMTOTAL"):
        for r in lib.jl(lib.FLB / f"candles_{s}.jsonl"):
            take(r["ticker"], [(x["end_period_ts"], (x.get("yes_bid") or {}).get("close"), (x.get("yes_ask") or {}).get("close"))
                               for x in r.get("candlesticks") or []])
    for r in lib.jl(lib.RAW / "candles.jsonl"):
        take(r["ticker"], r["c"])
    return out


def quote(c, cut):
    best = None
    for ts, b, a in c:
        if ts > cut:
            break
        if ts >= cut - 3 * 3600 and 0 < b < a < 1:
            best = (b, a)
    return best


class Factors:
    """Every value uses only games that tipped >= 4 h before the row time."""
    def __init__(self, hist):
        self.h = hist
        self.by_game = defaultdict(dict)
        for team, gs in hist.items():
            for g in gs:
                self.by_game[g["game"]][team] = g
        utc = lambda t: datetime.fromtimestamp(t, timezone.utc)
        self.rot_store = {t: [(utc(g["tip"]), {str(p): v for p, v in g["players"].items()}) for g in gs] for t, gs in hist.items()}
        sched, pair = {}, defaultdict(list)
        for t, gs in hist.items():
            sched[t] = [(utc(g["tip"]), g["day"]) for g in gs]
            for g in gs:
                if g["home"]:
                    other = next((o for o in self.by_game[g["game"]] if o != t), None)
                    pair[(t, other)].append((utc(g["tip"]), g["day"]))
        self.sched = {"by_team": sched, "pair": dict(pair)}
        with open(lib.REPO / "qualitative_data/pam_pit/nba/records.jsonl") as f:
            recs = [PamRecord.from_dict(json.loads(l)) for l in f if l.strip()]
        self.pam = ps.PamSplits([dataclasses.replace(r, recorded_at=r.effective_from) for r in recs], ps.NBA_FAMILIES)
        self.names = json.loads((lib.REPO / "qualitative_data/pam_pit/nba/name_map.json").read_text())
        self.cache = {}

    def team(self, t, ts):
        if (t, ts) in self.cache:
            return self.cache[(t, ts)]
        prev = lib.before(self.h, t, ts, 10)
        out = dict(n=len(prev))
        if len(prev) >= 3:
            mins = Counter()
            for g in prev:
                for p, (_n, m) in g["players"].items():
                    mins[p] += m
            top8 = [p for p, _ in sorted(mins.items(), key=lambda x: (-x[1], x[0]))[:8]]
            out["out"] = any(p not in prev[-1]["players"] for p in top8)
            out["pace"] = float(np.mean([g["fga"] - g["orb"] + g["tov"] + 0.44 * g["fta"] for g in prev]))
            out["off3"] = sum(g["fg3a"] for g in prev) / sum(g["fga"] for g in prev)
            opp = [o for g in prev for tm, o in self.by_game[g["game"]].items() if tm != t]
            out["def3"] = sum(o["fg3a"] for o in opp) / sum(o["fga"] for o in opp)
            last5 = prev[-5:]
            m5 = Counter()
            for g in last5:
                for p, (_n, m) in g["players"].items():
                    m5[p] += m
            out["deep"] = sum(v / len(last5) >= 10 for v in m5.values()) > 9
        self.cache[(t, ts)] = out
        return out

    def game(self, g, ts):
        """Game-level pieces at row time ts."""
        h, a = self.team(g["home"], ts), self.team(g["away"], ts)
        iso = datetime.fromtimestamp(g["start"] - 3600, timezone.utc).isoformat()
        rest = rest_leaves(g["home"], g["away"], iso, schedule=self.sched)
        lists = []
        for t in (g["home"], g["away"]):
            rot = rotation(self.rot_store, t, datetime.fromtimestamp(ts, timezone.utc))
            lists.append(None if rot is None else [(self.names[norm_name(n)], m) for _p, n, m in rot if norm_name(n) in self.names])
        d = date.fromisoformat(g["date"])
        pam_side = f"{self.pam.lineup_leaf(lists[0], d)}>{self.pam.lineup_leaf(lists[1], d)}"
        pam_total = self.pam.lineup_leaf(list(lists[0] or ()) + list(lists[1] or ()), d)
        return h, a, rest, pam_side, pam_total

    def row(self, fam, g, ts, team):
        """team = the favoured (winner, spread) or ticker (team total) team; None for totals."""
        h, a, rest, pam_side, pam_total = self.game(g, ts)
        full = "out" in h and "out" in a
        other = None if team is None else (g["away"] if team == g["home"] else g["home"])
        me = None if team is None else (h if team == g["home"] else a)
        them = None if team is None else (a if team == g["home"] else h)
        f = dict.fromkeys(FACTORS, "unknown")
        total = fam == "total"
        f["rest"] = rest["density@total" if total else "rest@side"]
        f["pam"] = pam_total if total else pam_side
        if total:
            f["venue"] = "road_b2b" if rest["rest@side"] in ("away_b2b_only", "both_b2b") else (
                "unknown" if rest["rest@side"] == "unknown" else "road_rested")
        else:
            f["venue"] = "home" if team == g["home"] else "road"
        if full:
            if total:
                f["lineup_out"] = "out" if h["out"] or a["out"] else "full"
                f["rotation"] = "deep" if h["deep"] and a["deep"] else "short"
                f["pace"] = (h["pace"] + a["pace"]) / 2
                f["three"] = (h["off3"] + a["def3"] + a["off3"] + h["def3"]) / 4
            else:
                f["lineup_out"] = "out" if me["out"] else "full"
                f["rotation"] = "deep" if me["deep"] else "short"
                f["pace"] = (h["pace"] + a["pace"]) / 2
                f["three"] = (me["off3"] + them["def3"]) / 2
        return f


def build_rows():
    G, dropped = lib.games()
    hist = lib.box()
    mk, res = lib.market_lists()
    strikes = {t: s for fam in mk.values() for v in fam.values() for t, s in v}
    plan = []                                                    # (suffix, family, ticker)
    for s, g in G.items():
        eh, ea = lib.expected(hist, g)
        for fam in lib.SERIES:
            plan += [(s, fam, t) for t in lib.rungs(fam, g, mk[fam].get(s, []), eh, ea)]
    candles = candle_sets({t for _s, _f, t in plan})
    F, rows, funnel = Factors(hist), [], Counter(games=len(G), games_no_start=dropped)
    for s, fam, ticker in sorted(plan):
        g = G[s]
        funnel[fam + "_chosen"] += 1
        c = candles.get(ticker)
        if not c:
            funnel[fam + "_no_candles"] += 1
            continue
        if res.get(ticker) not in ("yes", "no"):
            funnel[fam + "_no_result"] += 1
            continue
        prev = None
        for hrs, band in TIMES.items():
            ts = g["start"] - hrs * 3600
            q = quote(c, ts)
            if q is None:
                funnel[f"{fam}_{band}_noquote"] += 1
                prev = None
                continue
            b, a = q
            mid = (a + b) / 2
            move = None if prev is None else mid - prev
            prev = mid
            if a - b > 0.10 + 1e-9 or max(mid, 1 - mid) > 0.98:
                funnel[f"{fam}_{band}_ineligible"] += 1
                continue
            y = 1 if res[ticker] == "yes" else 0
            team = None if fam == "total" else lib.team_of(ticker)
            if fam in ("winner", "spread"):
                other = g["away"] if team == g["home"] else g["home"]
                if mid < 0.5:
                    team = other
                    if fam == "winner":                          # the favourite's own ticker view
                        b, a, mid, y = 1 - a, 1 - b, 1 - mid, 1 - y
                        move = None if move is None else -move
            rows.append(dict(game=s, date=g["date"], family=fam, ticker=ticker, strike=strikes.get(ticker), band=band,
                             bid=round(b, 4), ask=round(a, 4), move=None if move is None else round(move, 4), y=y,
                             **F.row(fam, g, ts, team)))
    df = pd.DataFrame(rows)
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    with gzip.GzipFile(lib.safe_out(ROWS), "wb", mtime=0) as f:
        f.write(buf.getvalue().encode())
    print(json.dumps(dict(sorted(funnel.items())), indent=1))
    print("rows", len(df), "games", df.game.nunique(), df.groupby(["family", df.date < lib.FIT_END]).game.nunique().to_dict())


# ---------------------------------------------------------------- shared ----
def cost(side_yes, bid, ask):
    return np.where(side_yes, ask, 1 - bid)


def load(part):
    df = pd.read_csv(ROWS, dtype={c: str for c in FACTORS if c not in ("pace", "three")})
    df = df[(df.date < lib.FIT_END) if part == "fit" else (df.date >= lib.FIT_END)].reset_index(drop=True)
    mid = (df.bid + df.ask) / 2
    df["fav"] = np.where(mid >= 0.5, mid, 1 - mid)
    df["bin"] = 1 + sum((df.fav >= e - 1e-9).astype(int) for e in BINS)
    mv = df.move.fillna(0)
    df["mbin"] = np.where(df.move.isna(), "na", np.where(mv >= 0.005 - 1e-9, "up", np.where(mv <= -0.005 + 1e-9, "down", "flat")))
    series = df.family.map(lib.SERIES)

    def net(side_yes, valid):
        q = cost(side_yes, df.bid, df.ask)
        fees = np.array([fee(s, round(float(p), 4), 100, at=NOW) / 100 for s, p in zip(series, q)])
        x = np.where(side_yes, df.y, 1 - df.y) - q - fees
        return np.where(valid, x, np.nan), np.where(valid, q, np.nan)

    fav_yes = mid >= 0.5
    moved = df.mbin.isin(["up", "down"])
    for a, side, valid in (("RIDE", fav_yes, True), ("FADE", ~fav_yes, True), ("FOLLOW", df.mbin == "up", moved)):
        df[a], df["q_" + a] = net(np.asarray(side), np.asarray(valid if valid is not True else np.ones(len(df), bool)))
    df["yes_RIDE"], df["yes_FADE"], df["yes_FOLLOW"] = fav_yes, ~fav_yes, df.mbin == "up"
    df["leaf"] = [f"NBA|{MTYPE[f]}|{b}|{p}|{m}" for f, b, p, m in zip(df.family, df.band, df["bin"], df.mbin)]
    return df


def node_stat(t, arm):
    """(mean of per-game means, se with floor, games, rows) or None."""
    t = t[t[arm].notna()]
    if len(t) == 0:
        return None
    per = t.groupby("game")[[arm, "q_" + arm]].mean()
    G = len(per)
    if G < 2:
        return None
    q = float(per["q_" + arm].mean())
    se = max(float(per[arm].std(ddof=1)) / np.sqrt(G), float(np.sqrt(q * (1 - q) / G)))
    return float(per[arm].mean()), se, G, len(t)


def tau2_mom(items):
    """items: (node mean, se, games, parent mean). Games-weighted method of moments."""
    w = sum(G for _m, _se, G, _p in items)
    return max(0.0, sum(G * ((m - p) ** 2 - se ** 2) for m, se, G, p in items) / w) if w else 0.0


def shrink(m, se, tau2, pm, pv):
    w = se ** 2 / (se ** 2 + tau2)
    return w * pm + (1 - w) * m, (1 - w) * se ** 2 + w ** 2 * pv


LEVELS = (["family"], ["family", "bin"], ["family", "bin", "band"], ["family", "bin", "band", "mbin"])


def fit_tree(df):
    """{leaf: {arm: (mean, var, games, rows)}} and tau per level."""
    post, taus = {}, {}
    for arm in ARMS:
        r = node_stat(df, arm)
        parent = {(): (r[0], r[1] ** 2)}
        keys = []
        for level in LEVELS:
            nodes = {k: (node_stat(t, arm), len(t), t.game.nunique()) for k, t in df[df[arm].notna()].groupby(level)}
            pkey = lambda k: k[:len(keys)]
            t2 = tau2_mom([(s[0], s[1], s[2], parent[pkey(k)][0]) for k, (s, _n, _g) in nodes.items() if s])
            taus.setdefault(arm, []).append(round(float(np.sqrt(t2)), 4))
            new = {}
            for k, (s, n, g) in nodes.items():
                pm, pv = parent[pkey(k)]
                new[k] = shrink(s[0], s[1], t2, pm, pv) if s else (pm, pv + t2)
                if level is LEVELS[-1]:
                    fam, b, band, mbin = k
                    post.setdefault(f"NBA|{MTYPE[fam]}|{band}|{b}|{mbin}", {})[arm] = (new[k][0], new[k][1], g, n)
            parent, keys = new, level
    return post, taus


def choose(arms):
    best, lo_best = "NO_BET", 0.0
    for a, (m, v, g, _n) in arms.items():
        lo = m - Z * np.sqrt(v)
        if g >= MIN_LEAF and lo > lo_best:
            best, lo_best = a, lo
    return best


def cut_factors(df, cuts):
    df = df.copy()
    for c in ("pace", "three"):
        x = pd.to_numeric(df[c], errors="coerce")
        lo, hi = cuts[c]
        df[c] = np.where(x.isna(), "unknown", np.where(x <= lo, "low", np.where(x <= hi, "mid", "high")))
    return df


def fit_splits(df, post, tree):
    """[{leaf, factor, value, arm, ...}] per the flip rule."""
    out, taus = [], {}
    for fac in FACTORS:
        d = df[~df[fac].astype(str).str.contains("unknown")]
        for arm in ARMS:
            groups = []
            for (leaf, val), t in d.groupby(["leaf", fac]):
                s = node_stat(t, arm)
                if s and s[2] >= MIN_FLIP:
                    groups.append((leaf, val, s))
            t2 = tau2_mom([(s[0], s[1], s[2], post[l][arm][0]) for l, _v, s in groups])
            taus[f"{fac}|{arm}"] = round(float(np.sqrt(t2)), 4)
            for leaf, val, s in groups:
                m, v = shrink(s[0], s[1], t2, *post[leaf][arm][:2])
                out.append(dict(leaf=leaf, factor=fac, value=val, arm=arm, mean=m, lo=m - Z * np.sqrt(v), games=s[2], tau2=t2))
    by = defaultdict(dict)
    for r in out:
        by[(r["leaf"], r["factor"], r["value"])][r["arm"]] = r
    flips = []
    for (leaf, fac, val), arms in by.items():
        cur = tree.get(leaf, "NO_BET")
        cur_mean = arms[cur]["mean"] if cur in arms else 0.0
        if cur != "NO_BET" and cur not in arms:
            continue
        cand = [r for a, r in arms.items() if a != cur and r["lo"] > 0 and r["mean"] > cur_mean]
        if cand:
            r = max(cand, key=lambda r: r["lo"])
            flips.append(dict(leaf=leaf, factor=fac, value=val, arm=r["arm"], was=cur, mean=round(float(r["mean"]), 4),
                              lo=round(float(r["lo"]), 4), games=r["games"]))
    return flips, taus, len(by)


def tree_arms(df, tree):
    return np.array([tree.get(l, "NO_BET") for l in df.leaf])


def split_arms(df, base, flips):
    idx = defaultdict(list)
    for f in flips:
        idx[f["leaf"]].append(f)
    out = base.copy()
    for i, r in enumerate(df[["leaf", *FACTORS]].to_dict("records")):
        want = {f["arm"] for f in idx.get(r["leaf"], ()) if str(r[f["factor"]]) == str(f["value"])}
        if len(want) == 1:
            out[i] = want.pop()
    return out


def nets(df, arms):
    """(net per row with no bet = 0, bet mask). An arm that takes no position on a row is no bet."""
    net = np.zeros(len(df))
    bet = np.zeros(len(df), bool)
    for a in ARMS:
        m = (arms == a) & df[a].notna().to_numpy()
        net[m] = df[a].to_numpy()[m]
        bet |= m
    return net, bet


def boot(game, num, den, level=0.90, B=4000):
    """Game-clustered ratio sum(num)/sum(den): mean, interval, se, one-sided p."""
    t = pd.DataFrame(dict(g=game, n=num, d=den)).groupby("g")[["n", "d"]].sum()
    n, d, G = t.n.to_numpy(), t.d.to_numpy(), len(t)
    if d.sum() == 0:
        return dict(games=0, mean=None)
    rng = np.random.default_rng(lib.SEED)
    i = rng.integers(0, G, (B, G))
    ms = n[i].sum(1) / np.maximum(d[i].sum(1), 1e-12)
    lo, hi = np.percentile(ms, [50 * (1 - level), 100 - 50 * (1 - level)])
    return dict(games=int((d > 0).sum()), mean=float(n.sum() / d.sum()), lo=float(lo), hi=float(hi), se=float(ms.std(ddof=1)),
                p=float(((ms <= 0).sum() + 1) / (B + 1)))


# ---------------------------------------------------------------- fit ----
def fit():
    df = load("fit")
    cuts = {c: [float(x) for x in pd.to_numeric(df[c], errors="coerce").dropna().quantile([1 / 3, 2 / 3])] for c in ("pace", "three")}
    df = cut_factors(df, cuts)
    post, taus = fit_tree(df)
    tree = {l: choose(a) for l, a in post.items()}
    flips, split_tau, tested = fit_splits(df, post, tree)
    arms = tree_arms(df, tree)
    net, bet = nets(df, arms)
    per = pd.DataFrame(dict(g=df.game, n=net * bet, d=bet)).groupby("g").sum()
    per = per[per.d > 0]
    sd = float((per.n / per.d).std(ddof=1)) if len(per) > 1 else float(df.assign(x=df.RIDE).groupby("game").x.mean().std(ddof=1))
    nj = pd.read_csv(ROWS, usecols=["game", "date"]).query("date >= @lib.FIT_END").game.nunique()
    nj_bet = int(round(nj * len(per) / df.game.nunique()))
    detect = 2.486 * sd / np.sqrt(max(nj_bet, 1))
    leaves = {}
    for l, a in sorted(post.items()):
        games = max(x[2] for x in a.values())
        leaves[l] = dict(arm=tree[l], thin=games < MIN_LEAF, fit_games=games, fit_rows=max(x[3] for x in a.values()), bh=False, test=None,
                         fit={k: dict(mean=round(float(m), 4), sd=round(float(np.sqrt(v)), 4), lo=round(float(m - Z * np.sqrt(v)), 4), games=g)
                              for k, (m, v, g, _n) in a.items()})
    doc = dict(version="w173_1", note="CHALLENGER, EXPLORATORY. Not readable by the router as is: bins 4-6 and band H2 differ from the serving map; "
               "arm FOLLOW is the serving map's MOMENTUM.", source="12_EXPLORATORY/tree_refit_nba/run.py fit", fit_games=int(df.game.nunique()),
               key=["sport", "market_type", "band", "fav_price_bin", "move_bin"], bins={"2": "50-65c", "3": "65-80c", "4": "80-85c", "5": "85-92c", "6": "92-98c"},
               leaves=leaves, splits=flips, factor_cuts=cuts, tau=taus, split_tau=split_tau, split_cells_tested=tested,
               before_judge=dict(fit_per_game_sd=sd, judge_games=int(nj), judge_games_expected_to_bet=nj_bet, detectable=float(detect)))
    lib.safe_out(MAP).write_text(json.dumps(doc, indent=1) + "\n")
    print("fit rows", len(df), "games", df.game.nunique(), "leaves", len(leaves), "arms", dict(Counter(tree.values())))
    print("tau", taus, "flips", len(flips), "of", tested, "cells")
    print("fit in-sample per contract", float(net[bet].sum() / max(bet.sum(), 1)), "bet share", float(bet.mean()))
    print("before judge:", doc["before_judge"])


# ---------------------------------------------------------------- judge ----
def serving_nets(df):
    m = lm.LeafMap.load()
    net, side, why = np.zeros(len(df)), np.full(len(df), "", object), Counter()
    for i, r in enumerate(df.itertuples()):
        if r.band == "H2":
            continue
        mid = (r.bid + r.ask) / 2
        row = m.row_for("NBA", MTYPE[r.family], r.band, mid, None if pd.isna(r.move) else mid - r.move, r.ticker, r.bid, r.ask)
        d = m.decide(row)
        why[d.reason] += 1
        if d.side:
            yes = d.side == "yes"
            q = r.ask if yes else 1 - r.bid
            net[i] = (r.y if yes else 1 - r.y) - q - fee(lib.SERIES[r.family], round(q, 4), 100, at=NOW) / 100
            side[i] = d.side
    return net, side, why


def judge():
    doc = json.loads(MAP.read_text())
    df = cut_factors(load("judge"), doc["factor_cuts"])
    tree = {l: v["arm"] for l, v in doc["leaves"].items()}
    arms = tree_arms(df, tree)
    net, bet = nets(df, arms)
    res = dict(judge_games=int(df.game.nunique()), rows=len(df), rows_not_in_map=int((~df.leaf.isin(tree)).sum()),
               primary=boot(df.game, net * bet, bet.astype(float)), per_opportunity=boot(df.game, net, np.ones(len(df))),
               bet_share=float(bet.mean()), bets=int(bet.sum()))
    always = {a: boot(df.game, df[a].fillna(0), df[a].notna().astype(float)) for a in ARMS}
    res["every_row_one_arm"] = always

    def table(keys, mask):
        out = {}
        for k, t in df[mask].groupby(keys):
            i = t.index
            out["|".join(map(str, k))] = dict(rows=len(t), bets=int(bet[i].sum()), arms=dict(Counter(arms[i][bet[i]])),
                                              **{x: y for x, y in boot(t.game, net[i] * bet[i], bet[i].astype(float)).items() if x in ("mean", "lo", "hi", "games")})
        return out

    res["by_family_time"] = table(["family", "band"], np.ones(len(df), bool))
    res["by_bin"] = table(["bin"], np.ones(len(df), bool))

    s = df.band != "H2"
    sd = df[s].reset_index(drop=True)
    snet, sside, why = serving_nets(sd)
    tside = np.full(len(df), "", object)
    for a in ARMS:
        m = (arms == a) & bet
        tside[m] = np.where(df["yes_" + a].to_numpy()[m], "yes", "no")
    tside, tnet = tside[s.to_numpy()], net[s.to_numpy()]
    res["vs_serving"] = dict(rows=len(sd), tree_bets=int((tside != "").sum()), serving_bets=int((sside != "").sum()),
                             disagree=float((tside != sside).mean()), both_bet_opposite=int(((tside != "") & (sside != "") & (tside != sside)).sum()),
                             serving_reasons=dict(why), serving_per_contract=boot(sd.game, snet, (sside != "").astype(float)),
                             serving_per_opportunity=boot(sd.game, snet, np.ones(len(sd))),
                             tree_minus_serving_per_opportunity=boot(sd.game, tnet - snet, np.ones(len(sd))))

    tests = []
    for leaf, t in df[bet].groupby("leaf"):
        if t.game.nunique() >= MIN_JUDGE:
            b = boot(t.game, net[t.index], np.ones(len(t)))
            tests.append(dict(leaf=leaf, arm=tree[leaf], bets=len(t), **b))
    tests.sort(key=lambda r: r["p"])
    k = max([i + 1 for i, r in enumerate(tests) if r["p"] <= 0.10 * (i + 1) / len(tests)], default=0)
    for i, r in enumerate(tests):
        r["bh"] = i < k
    res["leaves"] = tests

    warms = split_arms(df, arms, doc["splits"])
    wnet, wbet = nets(df, warms)
    changed = (warms != arms)
    res["splits"] = dict(rules=len(doc["splits"]), rules_by_factor=dict(Counter(f["factor"] for f in doc["splits"])), judge_rows_changed=int(changed.sum()),
                         bet_share=float(wbet.mean()), per_contract=boot(df.game, wnet, wbet.astype(float)),
                         with_minus_without_per_opportunity=boot(df.game, wnet - net, np.ones(len(df))),
                         changed_rows_net=boot(df.game[changed], wnet[changed], wbet[changed].astype(float)) if changed.any() else None)
    per_game = lambda mask: float(df[mask].groupby("game").size().reindex(df.game.unique(), fill_value=0).mean())
    res["bets_per_game_day"] = dict(judge_rows_bet_per_game=per_game(bet), games_per_day=float(df.groupby("date").game.nunique().mean()))
    lib.safe_out(lib.HERE / "result_w173_1.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k not in ("leaves",)}, indent=1, default=float))
    print("leaves tested", len(tests), "bh", k, tests[:12])


if __name__ == "__main__":
    {"rows": build_rows, "fit": fit, "judge": judge}[sys.argv[1]]()
