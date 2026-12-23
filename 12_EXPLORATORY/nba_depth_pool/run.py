"""W171.5: pooled NBA depth (PAM lineup mix + S6 rest / density) routing against market-state routing, per SPEC.md.

  python3 run.py coverage   point-in-time leaves and the known-leaf share (reads no outcome)
  python3 run.py score      both routers and the one number; writes result_w171_5.json (refuses under the 60% gate)
Inputs: data/ (fetch.py), the PAM PIT records and name map in qualitative_data/. EXPLORATORY: recorded_at is ignored."""
import csv, dataclasses, gzip, json, re, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP, REPO = HERE.parent, HERE.parent.parent
sys.path[:0] = [str(EXP), str(EXP / "archive_nba_split"), str(REPO / "src")]
from _fence import safe_out  # noqa: E402
from w153_6_fetch import ev_date  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402
from prediction_market_bot.decision_trees import pam_splits as ps  # noqa: E402
from prediction_market_bot.decision_trees.filters.nba_depth import rest_leaves  # noqa: E402
from prediction_market_bot.decision_trees.nba_pam_inputs import rotation  # noqa: E402
from prediction_market_bot.pam.schema import PamRecord  # noqa: E402
from prediction_market_bot.quant.variance import partial_pool  # noqa: E402

DATA = HERE / "data"
CUT = date(2026, 3, 17)
SERIES = {"KXNBAGAME": "moneyline", "KXNBASPREAD": "spread", "KXNBATOTAL": "total"}
CODE = {"GS": "GSW", "NO": "NOP", "NY": "NYK", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"}
TEAMS = set("ATL BKN BOS CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS".split())
MIN_LEAF_GAMES, ARMS = 10, ("ride", "fade")
fee = lambda p: 0.07 * p * (1 - p)


def box_store():
    """(by_team for nba_pam_inputs.rotation, schedule for nba_depth.rest_leaves) from the one season file, playoffs and play-in included."""
    d = pd.read_parquet(DATA / "nba" / "player_box_2026.parquet", columns=["game_id", "game_date", "game_date_time", "athlete_id",
                        "athlete_display_name", "minutes", "did_not_play", "team_abbreviation", "home_away"])
    d["team"] = d.team_abbreviation.astype(str).map(lambda t: CODE.get(t, t))
    d = d[d.team.isin(TEAMS)]
    by_team, sched, pair = defaultdict(list), defaultdict(list), defaultdict(list)
    for _gid, g in d.groupby("game_id"):
        tip = g.game_date_time.iloc[0].to_pydatetime().astimezone(timezone.utc)
        day = str(g.game_date.iloc[0])
        sides = {}
        for team, t in g.groupby("team"):
            sides[t.home_away.iloc[0]] = team
            played = {str(int(r.athlete_id)): (str(r.athlete_display_name), float(r.minutes))
                      for r in t.itertuples() if not r.did_not_play and r.minutes > 0 and not pd.isna(r.athlete_id)}
            by_team[team].append((tip, played))
            sched[team].append((tip, day))
        if len(sides) == 2:
            pair[(sides["home"], sides["away"])].append((tip, day))
    for v in [*by_team.values(), *sched.values(), *pair.values()]:
        v.sort(key=lambda x: x[0])
    return dict(by_team), {"by_team": dict(sched), "pair": dict(pair)}


def pam_index():
    """PamSplits with recorded_at set to effective_from: the records were written in November 2026 (SPEC: the reason this is exploratory)."""
    with open(REPO / "qualitative_data" / "pam_pit" / "nba" / "records.jsonl") as f:
        recs = [PamRecord.from_dict(json.loads(l)) for l in f if l.strip()]
    return ps.PamSplits([dataclasses.replace(r, recorded_at=r.effective_from) for r in recs], ps.NBA_FAMILIES)


def quote(c, cut):
    best = None
    for ts, b, a in c:
        if ts <= cut and b is not None and a is not None:
            best = (float(b), float(a))
    return best


def market_rows(funnel):
    """One dict per quoted market passing the SPEC filters; ``result`` is carried through but not read here."""
    for series, fam in SERIES.items():
        for l in open(DATA / f"candles_{series}.jsonl"):
            r = json.loads(l)
            d = ev_date(r["event"])
            if d < date(2026, 2, 11) or d > date(2026, 6, 30):
                continue
            funnel[fam + "_markets"] += 1
            q = quote(r["c"], r["start"] - 3600)
            if q is None:
                funnel[fam + "_noquote"] += 1
                continue
            b, a = q
            if not (0 < b < a < 1 and a - b <= 0.10 + 1e-9):
                funnel[fam + "_badquote"] += 1
                continue
            mid = (a + b) / 2
            if fam != "moneyline" and not 0.25 <= mid <= 0.75:
                funnel[fam + "_outband"] += 1
                continue
            m = re.match(r"KX\w+-\d\d[A-Z]{3}\d\d([A-Z]{3})([A-Z]{3})", r["event"])
            p = max(mid, 1 - mid)
            yield dict(family=fam, ticker=r["ticker"], date=d, away=m[1], home=m[2], start=r["start"], bid=b, ask=a, mid=mid,
                       tier="T1" if p < 0.60 else "T2" if p < 0.75 else "T3", result=r["result"])


def join():
    funnel = Counter()
    by_team, sched = box_store()
    pam = pam_index()
    names = json.loads((REPO / "qualitative_data" / "pam_pit" / "nba" / "name_map.json").read_text())
    cache, rows = {}, []
    for r in market_rows(funnel):
        key = (r["date"], r["home"], r["away"])
        if key not in cache:
            ts = datetime.fromtimestamp(r["start"] - 3600, timezone.utc)
            lists = []
            for team in (r["home"], r["away"]):
                rot = rotation(by_team, team, ts)
                lists.append(None if rot is None else [(names[norm_name(n)], m) for _p, n, m in rot if norm_name(n) in names])
                if rot:
                    funnel["rot_players"] += len(rot)
                    funnel["rot_players_mapped"] += len(lists[-1])
            side = f"{pam.lineup_leaf(lists[0], r['date'])}>{pam.lineup_leaf(lists[1], r['date'])}"
            total = pam.lineup_leaf(list(lists[0] or ()) + list(lists[1] or ()), r["date"])
            rest = rest_leaves(r["home"], r["away"], ts.isoformat(), schedule=sched)
            tips = [t for t, d in sched["pair"].get((r["home"], r["away"]), []) if d == r["date"].isoformat()]
            funnel["games"] += 1
            funnel["games_no_schedule_match"] += not tips
            funnel["games_tip_differs_2h"] += bool(tips) and abs(tips[0].timestamp() - r["start"]) > 7200
            cache[key] = dict(pam_side=side, pam_total=total, rest_side=rest["rest@side"], rest_total=rest["density@total"])
        leaves = cache[key]
        is_total = r["family"] == "total"
        r["pam"] = leaves["pam_total" if is_total else "pam_side"]
        r["rest"] = leaves["rest_total" if is_total else "rest_side"]
        r["game"] = f"{r['date']}|{r['away']}@{r['home']}"
        rows.append(r)
    return pd.DataFrame(rows), cache, funnel


def known(leaf):
    return "unknown" not in leaf


def coverage(cache):
    out = {}
    for name, part in (("all", cache), ("fit", {k: v for k, v in cache.items() if k[0] <= CUT}),
                       ("judge", {k: v for k, v in cache.items() if k[0] > CUT})):
        out[name] = dict(games=len(part), **{f: round(float(np.mean([known(v[f]) for v in part.values()])), 4)
                                             for f in ("pam_side", "pam_total", "rest_side", "rest_total")})
    out["leaf_games_judge"] = {f: dict(Counter(v[f] for k, v in cache.items() if k[0] > CUT).most_common())
                               for f in ("pam_side", "pam_total", "rest_side", "rest_total")}
    return out


def add_net(df, rows_y):
    y = (df.result == "yes").astype(float)
    yes = y - df.ask - fee(df.ask)
    no = (1 - y) - (1 - df.bid) - fee(1 - df.bid)
    fav = df.mid >= 0.5
    df["ride"], df["fade"] = np.where(fav, yes, no), np.where(fav, no, yes)
    with gzip.open(rows_y, "rt") as f:
        file_y = {(r["date"], r["home"], r["away"]): int(float(r["y"])) for r in csv.DictReader(f)}
    ml = df[df.family == "moneyline"]
    bad = sum(file_y[(r.date.isoformat(), r.home, r.away)] != (r.result == "yes") for r in ml.itertuples())
    return int(bad), len(ml)


def pick(est):
    best = max(ARMS, key=lambda a: est[a])
    return best if est[best] > 0 else "no_bet"


def fit_router(fit, factors):
    """{cell: base estimates}, {(cell, factor, arm): {leaf: shrunk - mu}} from per-game means on the fit set."""
    base, dev = {}, {}
    per = fit.groupby(["family", "tier", "game"]).agg(ride=("ride", "mean"), fade=("fade", "mean"), pam=("pam", "first"), rest=("rest", "first")).reset_index()
    for cell, g in per.groupby(["family", "tier"]):
        base[cell] = {a: float(g[a].mean()) for a in ARMS}
        for f in factors:
            for a in ARMS:
                leaves = {}
                for leaf, t in g.groupby(f):
                    if known(leaf) and len(t) >= MIN_LEAF_GAMES:
                        se = float(t[a].std(ddof=1) / np.sqrt(len(t)))
                        if se > 0:
                            leaves[leaf] = (float(t[a].mean()), se)
                if len(leaves) >= 2:
                    pp = partial_pool(leaves)
                    dev[(cell, f, a)] = {c["cell"]: c["shrunk"] - pp["mu"] for c in pp["cells"]}
    return base, dev


def arm_of(base, dev, factors, cell, leaf):
    if cell not in base:
        return "no_bet"
    return pick({a: base[cell][a] + sum(dev.get((cell, f, a), {}).get(leaf[f], 0.0) for f in factors) for a in ARMS})


def routed(judge, base, dev, factors):
    """Per-game net (mean over families of the row mean) and the arm of every (family, tier, pam, rest) combination present."""
    combos = {}
    for k in judge[["family", "tier", "pam", "rest"]].drop_duplicates().itertuples(index=False):
        cell = (k.family, k.tier)
        combos[tuple(k)] = (arm_of(base, {}, (), cell, {}), arm_of(base, dev, factors, cell, {"pam": k.pam, "rest": k.rest}))
    arms = [combos[(r.family, r.tier, r.pam, r.rest)][1] for r in judge.itertuples()]
    net = np.select([np.array(arms) == "ride", np.array(arms) == "fade"], [judge.ride, judge.fade], 0.0)
    per = judge.assign(net=net, bet=np.array(arms) != "no_bet").groupby(["game", "family"])[["net", "bet"]].mean().groupby("game").mean()
    return per, combos


def stat(x, B=4000):
    x = np.asarray(x, float)
    G, rng = len(x), np.random.default_rng(7)
    lo, hi = np.percentile(rng.choice(x, (B, G)).mean(1), [2.5, 97.5])
    sd = float(x.std(ddof=1))
    return dict(games=G, mean=float(x.mean()), lo=float(lo), hi=float(hi), sd=sd, detectable=2.8 * sd / np.sqrt(G))


def score(df):
    fit, judge = df[df.date <= CUT], df[df.date > CUT]
    base, dev0 = fit_router(fit, ())
    base_net, _ = routed(judge, base, dev0, ())
    res = dict(base_arms={f"{c[0]} {c[1]}": dict(arm=pick(v), **{a: round(v[a], 4) for a in ARMS}, fit_games=int(fit[(fit.family == c[0]) & (fit.tier == c[1])].game.nunique())) for c, v in base.items()},
               base_net=stat(base_net.net), base_bet_share=float(base_net.bet.mean()),
               fit_games=int(fit.game.nunique()), judge_games=int(judge.game.nunique()), judge_rows=len(judge))
    for label, factors in (("depth", ("pam", "rest")), ("pam_alone", ("pam",)), ("rest_alone", ("rest",))):
        _, dev = fit_router(fit, factors)
        net, combos = routed(judge, base, dev, factors)
        diff = net.net - base_net.net
        changed = {k: v for k, v in combos.items() if v[0] != v[1]}
        cells_moved = Counter(f"{v[0]}->{v[1]}" for v in changed.values())
        in_changed = judge.set_index(["family", "tier", "pam", "rest"]).index.isin(list(changed))
        res[label] = dict(diff=stat(diff), net=stat(net.net), bet_share=float(net.bet.mean()),
                          splits_with_nonzero_spread=sum(any(abs(x) > 1e-12 for x in v.values()) for v in dev.values()),
                          split_tests=len(dev), combos=len(combos), combos_changed=len(changed),
                          combos_changed_to_bet=sum(v[1] != "no_bet" for v in changed.values()), moves=dict(cells_moved),
                          judge_rows_changed=int(in_changed.sum()), games_with_changed_value=int((diff.abs() > 1e-12).sum()),
                          diff_by_family={f: stat(routed(judge[judge.family == f], base, dev, factors)[0].net - routed(judge[judge.family == f], base, dev0, ())[0].net)
                                          for f in ("moneyline", "spread", "total")})
    return res


if __name__ == "__main__":
    df, cache, funnel = join()
    cov = coverage(cache)
    print(json.dumps(dict(funnel=funnel, coverage=cov), indent=1))
    if sys.argv[1] == "score":
        if min(cov["all"]["pam_side"], cov["all"]["pam_total"]) < 0.60:
            raise SystemExit("known-leaf share under 60%: stop (SPEC gate)")
        bad, n = add_net(df, EXP / "nba_arch_w109" / "applied_path_out_rows.csv.gz")
        res = dict(funnel=funnel, coverage=cov, ml_outcome_mismatch=[bad, n], **score(df))
        safe_out(HERE / "result_w171_5.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(json.dumps({k: v for k, v in res.items() if k not in ("funnel", "coverage")}, indent=1, default=float))
