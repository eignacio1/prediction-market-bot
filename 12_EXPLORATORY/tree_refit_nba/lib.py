"""W173.1 shared pieces: game list, point-in-time box history, rung choice (SPEC departure 1). Reads no market outcome."""
import json, sys, random
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(REPO / "src")]
from _fence import safe_out  # noqa: E402
sys.path.append(str(REPO / "scripts"))
import data_store  # noqa: E402

DEPTH = data_store.path("12_EXPLORATORY/nba_depth_pool/data/starts.json").parent
FLB = data_store.path("12_EXPLORATORY/edge_location/h5_flb/data/candles_KXNBAGAME.jsonl").parent
RAW = HERE / "data" / "raw"
CODE = {"GS": "GSW", "NO": "NOP", "NY": "NYK", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"}
SERIES = {"winner": "KXNBAGAME", "spread": "KXNBASPREAD", "total": "KXNBATOTAL", "teamtotal": "KXNBATEAMTOTAL"}
SEASON0, FIT_END, SEASON1 = "2025-10-21", "2026-03-01", "2026-06-30"
SEED = 1731


def jl(p):
    with open(p) as f:
        for line in f:
            yield json.loads(line)


def iso_ts(s):
    return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def suffix(event):
    return event.split("-")[1]


def sfx_date(s):
    return datetime.strptime(s[:7], "%y%b%d").date().isoformat()


def games():
    """{suffix: dict(date, away, home, start)} for season games with a milestone start; also returns how many had none."""
    starts = json.load(open(DEPTH / "starts.json"))
    out, dropped = {}, 0
    for m in jl(DEPTH / "markets_KXNBAGAME.jsonl"):
        s = suffix(m["event_ticker"])
        d = sfx_date(s)
        if not (SEASON0 <= d <= SEASON1) or s in out:
            continue
        t = starts.get(m["event_ticker"])
        if t is None:
            dropped += 1
            continue
        out[s] = dict(date=d, away=s[7:10], home=s[10:13], start=iso_ts(t))
    return out, dropped


def box():
    """{team: [per-game dict sorted by tip]} from the sportsdataverse player box."""
    import pandas as pd
    d = pd.read_parquet(DEPTH / "nba" / "player_box_2026.parquet")
    d["team"] = d.team_abbreviation.map(lambda x: CODE.get(x, x))
    out = defaultdict(list)
    for (_g, team), t in d.groupby(["game_id", "team"]):
        tip = int(t.game_date_time.iloc[0].timestamp())
        pl = {int(r.athlete_id): (r.athlete_display_name, float(r.minutes))
              for r in t.itertuples() if not r.did_not_play and r.minutes > 0 and r.athlete_id == r.athlete_id}
        s = t.fillna(0)
        out[team].append(dict(tip=tip, game=_g, home=t.home_away.iloc[0] == "home", pf=float(t.team_score.iloc[0]),
                              pa=float(t.opponent_team_score.iloc[0]), players=pl, day=str(t.game_date.iloc[0]),
                              fga=float(s.field_goals_attempted.sum()), fg3a=float(s.three_point_field_goals_attempted.sum()),
                              fta=float(s.free_throws_attempted.sum()), orb=float(s.offensive_rebounds.sum()),
                              tov=float(s.turnovers.sum())))
    for v in out.values():
        v.sort(key=lambda x: x["tip"])
    return dict(out)


def before(hist, team, ts, n=10):
    """Team's last n games that tipped at least 4 h before ts."""
    return [g for g in hist.get(team, []) if g["tip"] < ts - 4 * 3600][-n:]


def expected(hist, g):
    """(home expected points, away expected points) from games before this one; 115 each until a team has 3 games."""
    def avg(team, key):
        h = before(hist, team, g["start"])
        return sum(x[key] for x in h) / len(h) if len(h) >= 3 else 115.0
    h = (avg(g["home"], "pf") + avg(g["away"], "pa")) / 2 + 1.25
    a = (avg(g["away"], "pf") + avg(g["home"], "pa")) / 2 - 1.25
    return h, a


def nearest(cands, targets):
    """For each target pick the unused (ticker, strike) with the nearest strike."""
    left, out = list(cands), []
    for t in targets:
        if not left:
            break
        best = min(left, key=lambda c: (abs(c[1] - t), c[1], c[0]))
        del left[left.index(best)]
        out.append(best)
    return out


def team_of(ticker):
    return ticker.rsplit("-", 1)[1].rstrip("0123456789")


def rungs(family, g, markets, eh, ea):
    """markets: [(ticker, floor_strike)] of one game and family -> chosen tickers (SPEC departure 1)."""
    if family == "winner":
        return [t for t, _ in markets if team_of(t) == g["home"]][:1]
    if family == "total":
        c = eh + ea
        return [t for t, _ in nearest([m for m in markets if m[1] is not None], [c - 15, c, c + 15])]
    if family == "spread":
        fav, m = (g["home"], eh - ea) if eh >= ea else (g["away"], ea - eh)
        side = [x for x in markets if team_of(x[0]) == fav and x[1] is not None]
        return [t for t, _ in nearest(side, [m - 9, m, m + 9])]
    out = []
    for team, e in ((g["home"], eh), (g["away"], ea)):
        side = [x for x in markets if team_of(x[0]) == team and x[1] is not None]
        out += [t for t, _ in nearest(side, [e - 9, e + 9])]
    return out


def market_lists(tt_list=None):
    """{family: {suffix: [(ticker, floor_strike)]}} and {ticker: result}. Results are only used by run.py."""
    out, res = {f: defaultdict(list) for f in SERIES}, {}
    paths = {f: DEPTH / f"markets_{s}.jsonl" for f, s in SERIES.items() if f != "teamtotal"}
    paths["teamtotal"] = Path(tt_list or RAW / "markets_KXNBATEAMTOTAL.jsonl")
    for fam, p in paths.items():
        for m in jl(p):
            out[fam][suffix(m["event_ticker"])].append((m["ticker"], m.get("floor_strike")))
            res[m["ticker"]] = m.get("result")
    return out, res


def month_round_robin(sfxs, G, seed=SEED):
    rng = random.Random(seed)
    by = defaultdict(list)
    for s in sorted(sfxs):
        by[G[s]["date"][:7]].append(s)
    for v in by.values():
        rng.shuffle(v)
    out = []
    while any(by.values()):
        out += [by[m].pop() for m in sorted(by) if by[m]]
    return out
