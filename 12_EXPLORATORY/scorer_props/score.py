"""W174.2 score: build rows.csv from the cached pull, then the one primary look and the described cuts (SPEC.md).

usage: score.py <NHL_EVENTS dir>     (build rows.csv from cache/, then score)
       score.py                      (score the committed rows.csv)
"""
import csv
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent / "src"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402
from prediction_market_bot.quant.variance import clustered_mean  # noqa: E402

CACHE = HERE / "cache"
ROWS = HERE / "rows.csv"
FIELDS = ("sport", "season", "game", "start", "series", "ticker", "player", "team", "bid", "ask", "quote_ts", "first_bid",
          "first_ask", "settle", "played", "share", "team_games", "fav")


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"[^a-z]", "", s)


# names the market lists differently from the snap file
NFL_NAMES = {"hollywoodbrown": "marquisebrown", "bamknight": "zonovanknight"}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def norm_words(s):
    return [w for w in (norm(x) for x in s.split()) if w]


class Nhl:
    """Who dressed and played, scoring share before the game, and which side had the better record."""

    def __init__(self, store):
        import pandas as pd

        from scorer_pull import NHL_ALIAS
        self.games, self.roster, self.box = {}, defaultdict(list), {}
        played = defaultdict(list)   # (season, team_id) -> [(start, game_id)]
        points = defaultdict(list)   # (season, team_id) -> [(start, points)]
        for y in (2025, 2026):
            for g in pd.read_parquet(Path(store) / f"games_{y}.parquet").itertuples():
                if g.game_type not in (2, 3):
                    continue
                gid = int(g.game_id)
                self.games[gid] = {"start": g.start_time_utc, "season": y, "teams": {
                    NHL_ALIAS.get(g.home, g.home): int(g.home_team_id), NHL_ALIAS.get(g.away, g.away): int(g.away_team_id)}}
                if pd.isna(g.home_score):
                    continue
                for t, us, them in ((g.home_team_id, g.home_score, g.away_score), (g.away_team_id, g.away_score, g.home_score)):
                    played[(y, int(t))].append((g.start_time_utc, gid))
                    points[(y, int(t))].append((g.start_time_utc, 2 if us > them else (0 if g.last_period_type == "REG" else 1)))
            for r in pd.read_parquet(Path(store) / f"rosters_{y}.parquet").itertuples():
                self.roster[(int(r.game_id), int(r.team_id))].append((int(r.sweater), norm(r.last), int(r.player_id)))
            for r in pd.read_parquet(Path(store) / f"box_players_{y}.parquet").itertuples():
                self.box[(int(r.game_id), int(r.player_id))] = (num(r.toi_s), num(r.goals) if r.goals == r.goals else 0.0)
        self.played, self.points = played, points

    def facts(self, game, m):
        gid = int(game["game"])
        g = self.games[gid]
        tail = m["ticker"].split("-")[2]
        code = next((c for c in sorted(g["teams"], key=len, reverse=True) if tail.startswith(c)), None)
        name, jersey = norm(m["yes_sub_title"].split(":")[0]), re.search(r"(\d+)$", tail)
        pid = None
        if code and jersey:
            hits = [p for sw, last, p in self.roster[(gid, g["teams"][code])] if sw == int(jersey.group(1)) and last in name]
            if len(hits) != 1:   # the roster file's sweater can differ from the ticker's: a last name alone on the team decides
                hits = [p for _, last, p in self.roster[(gid, g["teams"][code])] if name.endswith(last)]
            pid = hits[0] if len(hits) == 1 else None
        if code is None:
            return {"team": "", "played": 0, "share": "", "team_games": "", "fav": ""}
        tid, other = g["teams"][code], next(t for c, t in g["teams"].items() if c != code)
        before = [x for s, x in self.played[(g["season"], tid)] if s < g["start"]]
        share = ""
        if pid and len(before) >= 5:
            share = sum(self.box.get((x, pid), (0, 0))[1] > 0 for x in before) / len(before)
        pct = []
        for t in (tid, other):
            v = [p for s, p in self.points[(g["season"], t)] if s < g["start"]]
            pct.append(sum(v) / (2 * len(v)) if len(v) >= 5 else None)
        fav = "" if None in pct or pct[0] == pct[1] else int(pct[0] > pct[1])
        return {"team": code, "played": int(bool(pid) and self.box.get((gid, pid), (0, 0))[0] > 0), "share": share,
                "team_games": len(before), "fav": fav}


class Nfl:
    def __init__(self):
        d = CACHE / "nfl"
        self.games = {g["game_id"]: g for g in csv.DictReader((d / "games.csv").open())}
        self.snaps, self.tds = defaultdict(set), defaultdict(set)
        for y in (2025, 2026):
            for r in csv.DictReader((d / f"snap_counts_{y}.csv").open()):
                if num(r["offense_snaps"]) + num(r["defense_snaps"]) + num(r["st_snaps"]) > 0:
                    self.snaps[r["game_id"]].add((r["team"], norm(r["player"])))
            for r in csv.DictReader((d / f"stats_player_week_{y}.csv").open()):
                if sum(num(r[k]) for k in ("rushing_tds", "receiving_tds", "special_teams_tds")) > 0:
                    self.tds[(y, r["team"], norm(r["player_display_name"]))].add(int(r["week"]))

    def facts(self, game, m):
        from scorer_pull import NFL_ALIAS
        g = self.games[game["game"]]
        tail = m["ticker"].split("-")[2]
        code, team = None, None
        for side in ("home_team", "away_team"):
            for c in NFL_ALIAS.get(g[side], (g[side],)):
                if tail.startswith(c) and (code is None or len(c) > len(code)):
                    code, team = c, g[side]
        name = norm(m["yes_sub_title"].split(":")[0])
        if team is None:
            return {"team": "", "played": 0, "share": "", "team_games": "", "fav": ""}
        dressed = {n for t, n in self.snaps[game["game"]] if t == team}
        name = NFL_NAMES.get(name, name)
        if name not in dressed:   # "Josh"/"Joshua", "Chig"/"Chigoziem": first initial and last name, only when one player fits
            words = norm_words(m["yes_sub_title"].split(":")[0])
            hits = [n for n in dressed if len(words) > 1 and n[0] == words[0][0] and n.endswith(words[-1])]
            name = hits[0] if len(hits) == 1 else name
        weeks = [int(x["week"]) for x in self.games.values()
                 if x["season"] == g["season"] and int(x["week"]) < int(g["week"]) and team in (x["home_team"], x["away_team"])]
        share = ""
        if len(weeks) >= 5:
            share = len(self.tds.get((int(g["season"]), team, name), set()) & set(weeks)) / len(weeks)
        spread = g.get("spread_line")
        fav = "" if not spread or float(spread) == 0 else int((float(spread) > 0) == (team == g["home_team"]))
        return {"team": team, "played": int((team, name) in self.snaps[game["game"]]), "share": share,
                "team_games": len(weeks), "fav": fav}


def build(store):
    from scorer_pull import load, quote
    order = load(CACHE / "order.json.gz")["games"]
    who = {"NHL": Nhl(store), "NFL": Nfl()}
    rows, dropped = [], defaultdict(int)
    for g in order:
        f = CACHE / "games" / f"{g['sport']}_{g['game']}.json.gz"
        if not f.exists():
            continue
        dropped[f"{g['sport']}_games_pulled"] += 1
        markets = {m["ticker"]: m for m in g["markets"]}
        for p in load(f)["probes"]:
            dropped[f"{g['sport']}_probes"] += 1
            if not p["take"]:
                continue
            m = markets[p["ticker"]]
            c = load(CACHE / "candles" / f"{p['ticker']}.json.gz")
            bid, ask, ts = quote(c, g["start"])
            first = next((x for x in c if x[0] <= g["start"] - 300 and x[1] is not None and x[2] is not None
                          and x[1] >= 0.01 and x[2] <= 0.99 and x[2] >= x[1]), (ts, bid, ask))
            sv = m.get("settlement_value_dollars")
            if sv in (None, ""):
                dropped[f"{g['sport']}_no_settlement"] += 1
                continue
            rows.append({"sport": g["sport"], "season": g["season"], "game": g["game"], "start": g["start"], "series": g["series"],
                         "ticker": p["ticker"], "player": m["yes_sub_title"].split(":")[0], "bid": bid, "ask": ask,
                         "quote_ts": ts, "first_bid": first[1], "first_ask": first[2], "settle": float(sv),
                         **who[g["sport"]].facts(g, m)})
    with safe_out(ROWS).open("w", newline="") as out:
        w = csv.DictWriter(out, FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("build:", dict(dropped), "rows", len(rows))


def fee(r, price, side="taker"):
    return fee_rate(r["series"], price, side, "prelive")


def resting(r):
    return max(r["bid"], min(r["bid"] + 0.01, r["ask"] - 0.01))


NET = {
    "touch": lambda r: r["settle"] - r["ask"] - fee(r, r["ask"]),
    "mid, no fee": lambda r: r["settle"] - (r["bid"] + r["ask"]) / 2,
    "mid + taker fee": lambda r: r["settle"] - (r["bid"] + r["ask"]) / 2 - fee(r, (r["bid"] + r["ask"]) / 2),
    "bid+1c, maker fee": lambda r: r["settle"] - resting(r) - fee(r, resting(r), "maker"),
    "NO at touch": lambda r: r["bid"] - r["settle"] - fee(r, 1 - r["bid"]),
}


def cell(rows, price="touch"):
    if not rows:
        return {"n_rows": 0}
    y = [NET[price](r) for r in rows]
    c = clustered_mean(y, [r["sport"] + r["game"] for r in rows])
    return {"n_rows": c["n_rows"], "games": c["n_clusters"], "cents": round(100 * c["mean"], 2), "lo": round(100 * c["lo"], 2),
            "hi": round(100 * c["hi"], 2), "se": round(100 * c["se"], 3),
            "paid": round(100 * sum(r["settle"] for r in rows) / len(rows), 2),
            "mid": round(100 * sum((r["bid"] + r["ask"]) / 2 for r in rows) / len(rows), 2),
            "ask": round(100 * sum(r["ask"] for r in rows) / len(rows), 2),
            "spread": round(100 * sum(r["ask"] - r["bid"] for r in rows) / len(rows), 2)}


def without_best(rows, price="touch", k=3):
    by = defaultdict(float)
    for r in rows:
        by[r["sport"] + r["game"]] += NET[price](r)
    best = set(sorted(by, key=by.get, reverse=True)[:k])
    return cell([r for r in rows if r["sport"] + r["game"] not in best], price)


def score():
    rows = list(csv.DictReader(ROWS.open()))
    for r in rows:
        for k in ("bid", "ask", "first_bid", "first_ask", "settle"):
            r[k] = float(r[k])
        r["share"] = None if r["share"] == "" else float(r["share"])
    mid = lambda r: (r["bid"] + r["ask"]) / 2  # noqa: E731
    by = defaultdict(list)
    for r in rows:
        by[r["sport"] + r["game"]].append(NET["touch"](r))
    boot = cluster_bootstrap(by, alpha=0.10)
    out = {"PRIMARY": cell(rows), "bootstrap90": [round(100 * v, 2) for v in boot], "without_best_3": without_best(rows)}
    groups = {"all": rows}
    for s in ("NHL", "NFL"):
        groups[s] = [r for r in rows if r["sport"] == s]
    for s, season in (("NHL", "2025"), ("NHL", "2026"), ("NFL", "2025"), ("NFL", "2026")):
        groups[f"{s} {season}"] = [r for r in rows if r["sport"] == s and r["season"] == season]
    for label, lo, hi in (("mid 3-10c", 0.0, 0.10), ("mid 10-20c", 0.10, 0.20), ("mid 20-40c", 0.20, 1.0)):
        for s in ("all", "NHL", "NFL"):
            groups[f"{s} {label}"] = [r for r in groups[s] if lo < mid(r) + 1e-9 and mid(r) + 1e-9 <= hi + 2e-9 * (hi == 1.0)]
    out["cells"] = {g: {p: cell(v, p) for p in NET} for g, v in groups.items()}
    cuts = {}
    for s in ("all", "NHL", "NFL"):
        v = groups[s]
        cuts[f"{s} played"] = [r for r in v if r["played"] == "1"]
        cuts[f"{s} did not play"] = [r for r in v if r["played"] == "0"]
        cuts[f"{s} spread<=10c"] = [r for r in v if r["ask"] - r["bid"] <= 0.10 + 1e-9]
        shares = sorted(r["share"] for r in v if r["share"] is not None)
        cut = shares[len(shares) // 2] if shares else 0
        cuts[f"{s} star (share > {cut:.2f})"] = [r for r in v if r["share"] is not None and r["share"] > cut]
        cuts[f"{s} depth"] = [r for r in v if r["share"] is not None and r["share"] <= cut]
        cuts[f"{s} favourite team"] = [r for r in v if r["fav"] == "1"]
        cuts[f"{s} underdog team"] = [r for r in v if r["fav"] == "0"]
        cuts[f"{s} first quote"] = [{**r, "bid": r["first_bid"], "ask": r["first_ask"]} for r in v]
    out["cuts"] = {g: {p: cell(v, p) for p in ("touch", "mid, no fee")} for g, v in cuts.items()}
    dnp = [r for r in rows if r["played"] == "0"]
    out["dnp_settlement"] = {"rows": len(dnp), "settled_0": sum(r["settle"] == 0 for r in dnp),
                             "settled_1": sum(r["settle"] == 1 for r in dnp),
                             "settled_at_price": sum(0 < r["settle"] < 1 for r in dnp)}
    out["non_binary_settlement_rows"] = sum(0 < r["settle"] < 1 for r in rows)
    (safe_out(HERE / "scores.json")).write_text(json.dumps(out, indent=1))
    print("PRIMARY", out["PRIMARY"], "\nbootstrap90", out["bootstrap90"], "\nwithout best 3", out["without_best_3"])
    for name in ("cells", "cuts"):
        print(f"\n{name}: cents a contract [90%]")
        for g, v in out[name].items():
            if not v["touch"]["n_rows"]:
                continue
            t = v["touch"]
            print(f"{g:28s} n={t['n_rows']:5d} paid={t['paid']:5.1f} mid={t['mid']:5.1f} spr={t['spread']:4.1f} | " +
                  " | ".join(f"{p} {c['cents']:+.2f} [{c['lo']:+.2f},{c['hi']:+.2f}]" for p, c in v.items()))
    print(out["dnp_settlement"], "non-binary rows", out["non_binary_settlement_rows"])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        build(sys.argv[1])
    score()
