"""W183.2 table: one row per game x market x line x time of 2025-26: the answers, each arm's excess and net, the game.

Run from this folder, after nhl_pull.py: ``PYTHONPATH=../../src python3 table.py`` -> rows.csv.gz. No row dated 2026-11-01 or later exists in any input used."""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
X = HERE.parent
sys.path.insert(0, str(X))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees import line_answers as LA  # noqa: E402
from prediction_market_bot.quant import retro_route as R  # noqa: E402

ARMS = ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM", "POT_OF_GOLD")
NFL_ALIAS = {"LAR": "LA", "JAC": "JAX", "WSH": "WAS"}


def tail_team(ticker):
    return re.match(r"[A-Z]+", ticker.rsplit("-", 1)[1]).group(0)


def nba():
    r = pd.read_csv(X / "tree_refit_nba/rows_w173_1.csv.gz")
    s = pd.read_csv(X / "nba_joined_run/season_table.csv.gz")
    early, s = s[s.season < 2026], s[s.season == 2026]
    sd_m, sd_t = float((early.margin - early.eng_margin).std()), float((early.total - early.eng_total).std())
    team_res = np.r_[((early.total + early.margin) - (early.eng_total + early.eng_margin)) / 2,
                     ((early.total - early.margin) - (early.eng_total - early.eng_margin)) / 2]
    sd_side = float(np.std(team_res))
    price = {pd.Timestamp(g.date).strftime("%y%b%d").upper() + g.away + g.home: g for g in s.itertuples()}
    out = []
    for x in r[r.band.isin(("T1", "T2", "T3"))].itertuples():
        g, home = price.get(x.game), x.game[-3:]
        market = {"winner": "nba_moneyline", "spread": "nba_spread", "total": "nba_game_total", "teamtotal": "nba_team_total"}[x.family]
        team = None if x.family == "total" else tail_team(x.ticker)
        if x.family == "winner" and x.venue == "road":
            team = x.game[-6:-3]  # the row is quoted from the favourite's side; the ticker stays the home team's
        p = None
        if g is not None:
            sign = 1.0 if team == home else -1.0
            if x.family == "total":
                p = norm.sf(x.strike, g.eng_total, sd_t)
            elif x.family == "teamtotal":
                p = norm.sf(x.strike, (g.eng_total + sign * g.eng_margin) / 2, sd_side)
            else:
                p = norm.sf(0.0 if x.family == "winner" else x.strike, sign * g.eng_margin, sd_m)
        out.append(dict(sport="NBA", ticker=x.ticker, market=market, band=x.band, game=x.game, home=home, team=team, strike=x.strike, bid=x.bid, ask=x.ask,
                        move=x.move, y=x.y, p=p, why="personnel" if x.lineup_out == "out" else "none"))
    return pd.DataFrame(out)


def nfl():
    r = pd.read_csv(X / "tree_refit_nfl/nfl_rows.csv.gz")
    r = r[(r.season == 2025) & r.band.isin(("T1", "T2", "T3"))]
    j = pd.read_csv(X / "nfl_rating_180/judge_games.csv")
    early, j = j[j.season == 2024], j[j.season == 2025].set_index("game_id")
    sd_m, sd_t = float((early.y_margin - early.margin).std()), float((early.y_total - early.total).std())
    assert np.corrcoef(j.margin, j.y_margin)[0, 1] > 0.2, "margin is not home minus away"
    out = []
    for x in r.itertuples():
        home = x.game_id.split("_")[-1]
        total = x.market_type == "NFL_GAME_TOTAL" or "TOTAL" in x.market_ticker
        team = None if total else NFL_ALIAS.get(tail_team(x.market_ticker), tail_team(x.market_ticker))
        away = x.game_id.split("_")[-2]
        assert team in (None, home, away), (x.market_ticker, x.game_id)
        p = None
        if x.game_id in j.index:
            g = j.loc[x.game_id]
            p = norm.sf(x.strike, g.total, sd_t) if total else norm.sf(x.strike, g.margin if team == home else -g.margin, sd_m)
        out.append(dict(sport="NFL", ticker=x.market_ticker, market="nfl_game_total" if total else "nfl_spread", band=x.band, game=x.game_id, home=home, team=team,
                        strike=x.strike, bid=x.yes_bid, ask=x.yes_ask, move=x.move, y=x.y, p=p,
                        why="personnel" if x.qb_change == 1 else "none"))
    return pd.DataFrame(out)


def nhl():
    sys.path.insert(0, str(X / "tree_refit_nhl"))
    sys.path.insert(0, str(X / "nhl_who_plays"))
    sys.path.insert(0, str(X / "nhl_price_179"))
    import pull
    pull.CACHE = HERE / "cache"
    import rows as N
    import join
    from yardstick import joint
    price_rows, counts = N.load()
    y_by = N.outcomes()
    meta = {}
    import gzip
    import json
    for f in (HERE / "cache").glob("list_*.json.gz"):
        for m in json.load(gzip.open(f, "rt")):
            meta[m["ticker"]] = m
    y = pd.read_csv(X / "nhl_who_plays/yardstick.csv.gz")
    sh = np.load(X / "nhl_price_179/joined_shift.npz")
    assert list(sh["game_id"]) == list(y.game_id)
    lh, la = join.rates(y, sh["dm"], sh["dt"])
    games = {}
    for i, g in enumerate(y.itertuples()):
        games[int(g.game_id)] = (g, lh[i], la[i])
    out = []
    for x in price_rows.itertuples():
        t = x.ticker
        if x.h not in (24, 6, 0) or t not in y_by or y_by[t] not in (0.0, 1.0):
            continue
        suffix = t.split("-")[1]
        market = {"total": "nhl_game_total", "spread": "nhl_puck_line", "winner": "nhl_moneyline"}[x.family]
        team = None if x.family == "total" else tail_team(t)
        strike = float(meta[t]["floor_strike"]) if x.family != "winner" else np.nan
        got, p, home = games.get(int(x.game_id)), None, None
        if got:
            g, h_rate, a_rate = got
            code = pull.ALIAS.get(g.home, g.home)
            home = code if suffix.endswith(code) else None
            assert home, (suffix, g.home)
            s = joint(h_rate, a_rate, g.k, g.tie_odds)
            n = s.shape[0]
            a_, b_ = np.arange(n)[:, None], np.arange(n)[None, :]
            tie = np.trace(s)
            if x.family == "winner":
                p_home = s[a_ > b_].sum() + g.p_ot * tie
                p = p_home if team == home else 1 - p_home
            elif x.family == "spread":
                margin = (a_ - b_) if team == home else (b_ - a_)
                p = s[margin > strike].sum()
            else:
                p = s[(a_ + b_ + (a_ == b_)) > strike].sum()
        out.append(dict(sport="NHL", ticker=t, market=market, band={24: "T1", 6: "T2", 0: "T3"}[x.h], game=str(x.game_id), home=home or suffix[-3:],
                        team=team, strike=strike, bid=x.bid, ask=x.ask,
                        move=None if x.prev_mid is None or pd.isna(x.prev_mid) else x.mid - x.prev_mid, y=y_by[t], p=p, why=None))
    print("nhl", counts)
    return pd.DataFrame(out)


def ladder_gaps(d):
    """ladder_gap for every row, from the other lines of the same game at the same time (leave one out)."""
    out = pd.Series(np.nan, index=d.index)
    mid = (d.bid + d.ask) / 2
    for _, g in d.groupby(["sport", "game", "band"]):
        margin = []  # (index, threshold on HOME margin, P(home margin > threshold))
        for i, x in g[g.market.str.endswith(("spread", "puck_line"))].iterrows():
            margin.append((i, x.strike, mid[i]) if x.team == x.home else (i, -x.strike, 1 - mid[i]))
        for i, x in g.iterrows():
            if x.market.endswith("moneyline"):
                q = LA.implied([(k, p) for j, k, p in margin], 0.0)
                q = q if q is None or x.team == x.home else 1 - q
            elif x.market.endswith(("spread", "puck_line")):
                k = x.strike if x.team == x.home else -x.strike
                q = LA.implied([(kk, p) for j, kk, p in margin if j != i], k)
                q = q if q is None or x.team == x.home else 1 - q
            else:
                others = g[(g.market == x.market) & (g.team.fillna("") == ("" if pd.isna(x.team) else x.team)) & (g.index != i)]
                q = LA.implied([(o.strike, mid[o.Index]) for o in others.itertuples()], x.strike)
            if q is not None:
                out[i] = mid[i] - q
    return out


def arms(d):
    cols = {f"{k}_{a}": [] for a in ARMS for k in ("x", "n")}
    for x in d.itertuples():
        row = dict(market_ticker=x.ticker, yes_bid=x.bid, yes_ask=x.ask, mid=(x.bid + x.ask) / 2, p_yes=None if pd.isna(x.p) else x.p,
                   move=None if pd.isna(x.move) else x.move)
        got = []
        for y in (float(x.y), 1.0, 0.0):
            r = {**row, "y": y}
            got.append({**R.arm_nets(r), "POT_OF_GOLD": R.extra_nets(r)["POT_OF_GOLD"]})
        for a in ARMS:
            net = got[0][a]
            cols[f"n_{a}"].append(net)
            cols[f"x_{a}"].append(None if net is None else (got[1][a] - got[2][a]) * (float(x.y) - row["mid"]))
    return pd.DataFrame(cols, index=d.index).astype(float)


def build():
    d = pd.concat([nba(), nfl(), nhl()], ignore_index=True)
    d = d[d.y.isin((0, 1))].reset_index(drop=True)
    d["mid"] = (d.bid + d.ask) / 2
    d["spread"] = d.ask - d.bid
    d["hours"] = d.band.map({"T1": 24, "T2": 6, "T3": 1})
    d["gap"] = d.p - d.mid
    d["gap_se"] = [None if pd.isna(p) else LA.gap_se(p) for p in d.p]
    d["ladder_gap"] = ladder_gaps(d)
    return pd.concat([d, arms(d)], axis=1)


if __name__ == "__main__":
    d = build()
    d.to_csv(safe_out(HERE / "rows.csv.gz"), index=False, float_format="%.5f", compression={"method": "gzip", "mtime": 0})
    g = d.groupby(["sport", "market"])
    print(g.agg(rows=("game", "size"), games=("game", "nunique"), priced=("p", "count"), lines=("ladder_gap", "count"),
                gap=("gap", "mean"), gap_sd=("gap", "std")).to_string())
    print("our price vs result, Brier ours / mid:", d.dropna(subset=["p"]).groupby("sport").apply(
        lambda z: (round(float(((z.p - z.y) ** 2).mean()), 4), round(float(((z.mid - z.y) ** 2).mean()), 4))).to_dict())
