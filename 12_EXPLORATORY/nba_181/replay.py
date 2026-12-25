"""W181.1 step 5: parity.py's 50 games again (same seed, same ESPN-shaped box, same report), with every unpriced quote given a
written reason and the live-against-offline gap split by cause. Writes REPLAY.json. Run from the repo root: replay.py <NBA_EVENTS>."""
from __future__ import annotations

import collections
import gzip
import json
import pickle
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "nba_180"))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT / "src"))
import parity as P  # noqa: E402

CACHE = HERE / "cache"
P.EX.HERE = HERE      # export reads its minutes from cache/ beside the module; ours are here


def setup(store: Path) -> dict:
    """What parity.main builds before its player loop."""
    raw, meta = P.espn_box(store)
    last = P.SEASON - 1
    if not (CACHE / "parity_credit.json").exists():
        P.EP.main(store, last, CACHE / "parity_props.json")
        P.EX.main(store, last, CACHE / "parity_worth.npz", CACHE / "parity_credit.json")
        pj = json.loads((CACHE / "parity_props.json").read_text())
        pj["family"] = json.loads((ROOT / "data/reference/nba_props_v2_2025_26.json").read_text())["family"]
        P.safe_out(CACHE / "parity_props.json").write_text(json.dumps(pj))
    consts = P.PC.load_consts(CACHE / "parity_credit.json")
    rd = lambda k: pd.concat([pd.read_parquet(f) for f in sorted((store / k).glob("*.parquet"))], ignore_index=True)
    sched = rd("schedule")
    sched["game_id"] = sched.game_id.astype(str)
    tt = P.tip_table(sched, rd("espn_schedule"))
    if "game_id" in tt.columns:
        tt = tt.drop_duplicates("game_id").set_index("game_id")
    tip_of = {str(g).lstrip("0"): t.to_pydatetime() for g, t in tt.tip_earliest.items()}
    tips = {(d, frozenset((h, a))): tip_of[g] for g, (d, h, a) in meta.items() if g in tip_of}
    reports = P.WK.reports(store)
    key_of = {(d, h, a): g for g, (d, h, a) in meta.items()}
    feeds = lambda rec, _as_of: (reports.get((key_of[(rec["date"], rec["home"], rec["away"])], 240)), {})
    rows = pd.read_pickle(CACHE / "rows180.pkl")
    rows = rows[rows.season == P.SEASON].reset_index(drop=True)
    quotes = json.loads(gzip.open(HERE.parent / "nba_props_179" / "quotes.json.gz", "rt").read())["quotes"]
    by_game = collections.defaultdict(list)
    for q in quotes:
        by_game[str(q["game"])].append(q)
    rng = np.random.default_rng(P.SEED)
    picked = sorted(rng.choice(sorted(by_game), size=P.GAMES, replace=False))
    return dict(raw=raw, tips=tips, tip_of=tip_of, feeds=feeds, consts=consts, rows=rows,
                quotes=[q for g in picked for q in by_game[g]],
                r=json.loads((HERE.parent / "nba_180" / "PROPS.json").read_text())["r"])


def replay(S: dict, **kw) -> tuple:
    """(per-quote results, the live object)."""
    live = P.V2.NBAEnginePropsV2(S["raw"], S["tips"], S["feeds"], CACHE / "parity_props.json", credit=S["consts"], **kw)
    out = []
    for q in S["quotes"]:
        i, s = q["row"], q["stat"]
        as_of = S["tip_of"][str(q["game"]).lstrip("0")] - timedelta(minutes=240)
        pp = P.V2.parse_market_ticker(q["ticker"])
        if pp is None:
            out.append(dict(q=q, x=None, pp=None, as_of=as_of))
            continue
        x = live.explain(q["ticker"], as_of)
        rec = dict(q=q, x=x, pp=pp, as_of=as_of)
        if x is not None:
            size = P.EP.V.size(S["r"][s]["v2"], S["rows"].sd_min.iat[i], S["rows"].min_if.iat[i])
            off = P.EP.V.at_least(float(S["rows"][f"v2_{s}"].iat[i]), size, int(q["strike"] + 0.5))
            rec.update(dp=abs(x["p_yes"] - off), dmin=abs(x["minutes"] - S["rows"].min_if.iat[i]),
                       dmean=abs(x["mean"] - S["rows"][f"v2_{s}"].iat[i]))
        out.append(rec)
    return out, live


def summary(res: list) -> dict:
    ok = [r for r in res if r["x"] is not None]
    d = np.array([r["dp"] for r in ok])
    return dict(quotes=len(res), old_format=sum(r["pp"] is None for r in res), priced=len(ok),
                priced_share=round(len(ok) / sum(r["pp"] is not None for r in res), 4),
                within_2c=round(float((d <= 0.02).mean()), 4), p95=round(float(np.quantile(d, 0.95)), 4),
                max=round(float(d.max()), 4))


def drift(S: dict, res: list) -> dict:
    """The quotes more than 2c from offline: give live the offline judge's value one part at a time."""
    V = P.EP.V
    wide = [r for r in res if r["x"] is not None and r["dp"] > 0.02]
    got: dict = collections.defaultdict(list)
    worst = []
    for r in wide:
        x, i, s, n = r["x"], r["q"]["row"], r["q"]["stat"], int(r["q"]["strike"] + 0.5)
        row, rs = S["rows"].iloc[i], S["r"][s]["v2"]
        mu_o, m_o, sd_o = float(row[f"v2_{s}"]), float(row.min_if), float(row.sd_min)
        mu_l, m_l, sd_l, inc_l = x["mean"], x["minutes"], x["minutes_sd"], x["star_add"]
        rate_o, inc_o = float(row[f"rate_{s}"]), float(row[f"inc_{s}"])
        off = V.at_least(mu_o, V.size(rs, sd_o, m_o), n)
        price = lambda mu=mu_l, m=m_l, sd=sd_l: V.at_least(mu, V.size(rs, sd, m), n)
        swaps = {"expected minutes": price(mu=(mu_l - inc_l) * m_o / m_l + inc_l, m=m_o),
                 "spread of minutes": price(sd=sd_o),
                 "per-minute rate": price(mu=(mu_l - inc_l) * rate_o / x["rate"] + inc_l),
                 "missing-star add": price(mu=mu_l - inc_l + inc_o),
                 "everything in the mean": price(mu=mu_o)}
        for k, v in swaps.items():
            got[k].append(abs(v - off))
        worst.append(dict(ticker=r["q"]["ticker"], dp=round(r["dp"], 4), minutes=[round(m_l, 1), round(m_o, 1)],
                          rate=[round(x["rate"], 3), round(rate_o, 3)], star_add=[round(inc_l, 2), round(inc_o, 2)],
                          games=x["games"], stars_out=x["stars_out"], new_to_team=x["new_to_team"], no_report=x["no_report"]))
    return dict(wider_than_2c=len(wide), mean_gap=round(float(np.mean([r["dp"] for r in wide])), 4),
                no_report_among_them=sum(r["x"]["no_report"] for r in wide),
                no_report_among_all=sum(r["x"]["no_report"] for r in res if r["x"] is not None),
                swapped={k: dict(back_within_2c=int(sum(v <= 0.02 for v in a)), mean_gap=round(float(np.mean(a)), 4))
                         for k, a in got.items()},
                worst=sorted(worst, key=lambda w: -w["dp"])[:8])


if __name__ == "__main__":
    S = setup(Path(sys.argv[1]))
    res, live = replay(S)
    ok = [r for r in res if r["x"] is not None]
    before = json.loads((HERE.parent / "nba_180" / "PARITY.json").read_text())["players"]
    out = dict(before=dict(compared=before["compared"], unpriced=before["unpriced"], why=before["why_unpriced"], p=before["p"]),
               after=summary(res),
               no_report_priced=sum(r["x"]["no_report"] for r in ok),
               new_to_team_priced=sum(r["x"]["new_to_team"] for r in ok),
               within_2c_no_report=round(float(np.mean([r["dp"] <= 0.02 for r in ok if r["x"]["no_report"]])), 4),
               within_2c_report=round(float(np.mean([r["dp"] <= 0.02 for r in ok if not r["x"]["no_report"]])), 4),
               unpriced=dict(collections.Counter(live.skips[r["q"]["ticker"]] for r in res
                                                 if r["x"] is None and r["pp"] is not None)),
               unpriced_tickers=[r["q"]["ticker"] for r in res if r["x"] is None and r["pp"] is not None],
               drift=drift(S, res))
    P.safe_out(HERE / "REPLAY.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
