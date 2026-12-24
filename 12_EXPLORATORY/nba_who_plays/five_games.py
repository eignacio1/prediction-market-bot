"""W177.1 step 4: five 2025-26 games where a star was ruled out on the day, priced with and without the news.

Usage: PYTHONPATH=src:scripts:. python3 five_games.py <NBA_EVENTS root holding raw/> <cache dir of reproduce.py> <kalshi candles dir>
Writes FIVE_GAMES.md beside this file. Coefficients are the fold's (fitted before 2025-26), the prior is 2024-25, the report is the last one
at tip - 60 minutes, and the Kalshi quote is taken between that report and tip - 60. Both prices of a game use one seed.
The producer's own path does the work: ``parse_box`` -> C2 forecaster -> ``who_plays.compose`` -> ``build_game_draws``.
"""
from __future__ import annotations

import json
import pickle
import sys
from dataclasses import asdict
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import reproduce as R  # noqa: E402
import build_prior  # noqa: E402
from run_w93_1 import load_inj  # noqa: E402
from run_nba_engine_props_shadow import SEASON_START  # noqa: E402
from prediction_market_bot.board_draws import legs as L, price as PR  # noqa: E402
from prediction_market_bot.nba_engine import board_draws_nba as B, joint as J, who_plays as WP  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2, nba_engine_props_forecaster as F  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname  # noqa: E402

SHOTS = (("threePointFieldGoalsMade-threePointFieldGoalsAttempted", "three_pointers"), ("fieldGoalsMade-fieldGoalsAttempted", "field_goals"),
         ("freeThrowsMade-freeThrowsAttempted", "free_throws"))
KEYS = ["minutes", "points", "rebounds", "assists", "turnovers"] + [k for k, _ in SHOTS]
N_GAMES = 5
MIN_STAR = 20.0      # rotation minutes: a star long absent already barely counts, so his name on the report is not news


def code_of(name: str) -> str:
    return _initial(name) + _norm_surname(name)


def minutes(v) -> float:
    try:
        m, _, s = str(v).partition(":")
        return float(m) + float(s or 0) / 60.0
    except ValueError:
        return 0.0


def raw_box(root: Path, days: dict) -> dict:
    """The season's event-store player rows in the ESPN shape the props box store has."""
    pb = pd.read_parquet(root / "raw" / "player_box" / "player_box_2026.parquet")
    out = {}
    for gid, g in pb.groupby("game_id"):
        gid = str(gid)
        if gid not in days:
            continue
        teams, hdr = [], []
        for (tri, side), t in g.groupby(["team_tricode", "side"]):
            ath = []
            for r in t.itertuples():
                mins = minutes(r.minutes)
                st = [] if mins <= 0 else [str(mins), r.points, r.rebounds_total, r.assists, r.turnovers] + [
                    f"{int(getattr(r, c + '_made'))}-{int(getattr(r, c + '_attempted'))}" for _, c in SHOTS]
                ath.append({"athlete": {"displayName": f"{r.first_name} {r.family_name}"}, "stats": [str(x) for x in st], "didNotPlay": mins <= 0})
            teams.append({"team": {"abbreviation": tri}, "statistics": [{"keys": KEYS, "athletes": ath}]})
            hdr.append(f"{tri}:{side}:{int(t.points.sum())}")
        out[gid] = {"date": days[gid], "box": {"players": teams}, "hdr": hdr}
    return out


def quote(folder: Path, ticker: str, after: float, upto: float):
    """(mid, minutes before the cutoff) of the last two-sided candle of ``ticker`` in [after, upto], else None."""
    fp = folder / f"candles_{ticker}.json"
    if not fp.exists():
        return None
    for c in reversed(json.loads(fp.read_text())["candlesticks"]):
        ts = c["end_period_ts"]
        if after <= ts <= upto:
            bid, ask = c.get("yes_bid", {}).get("close"), c.get("yes_ask", {}).get("close")
            if bid is not None and ask is not None:
                return (float(bid) + float(ask)) / 2.0, (upto - ts) / 60.0
    return None


def main(root: Path, cache: Path, candles: Path):
    b = pickle.loads((cache / "build.pkl").read_bytes())
    Fr, _rates, _rdf, names = pickle.loads((cache / "factors.pkl").read_bytes())
    Fr = Fr[Fr.season >= 2023].dropna(subset=R.SV.COLS)
    fr4 = pickle.loads((cache / "v4frame.pkl").read_bytes())
    fr4.index = fr4.index.astype(str)
    prior = json.loads((cache / "prior_test.json").read_text())
    prior["family"] = build_prior.families(prior["ratings"])
    table = WP.load_share_table()

    tg = R.SA.load(root / "raw")
    tg = tg[tg["season_type"] == "regular-season"]
    gt, gtr, _v1 = R.fold(Fr, tg)
    full, c_full = R.SV.train_variant(gtr, Fr, R.SV.VARIANTS["v3_all"])
    p4, c4 = R.VP.v4_params(fr4[fr4.season <= R.T - 1])
    params = R.V.V2Params(**{**full.__dict__, "shift_margin": {**full.shift_margin, **p4.shift_margin},
                             "shift_total": {**full.shift_total, **p4.shift_total}})
    centers = {**c_full.mean, **c4.mean}

    days = {str(g): r.day.isoformat() for g, r in b["gm"][b["gm"].season == R.T].iterrows()}
    box = raw_box(root, days)
    games, pl = F.parse_box(box)
    fc = C2.NBAEnginePropsC2(games, pl, {}, None, C2.parse_attempts(box))
    fc.out_lookup = lambda *_a: ()
    inj = load_inj()
    club = R.codes(b["sch"])

    found = []
    for gid in sorted(set(gt.index.astype(str)) & set(fr4.index)):
        meta, row = b["gm"].loc[gid], b["sid"].loc[gid]
        date = meta.day.isoformat()
        if date < "2026-02-10":                                                     # the repo's NBA winner candles start here
            continue
        tip = meta.tip_earliest.to_pydatetime()
        home, away = club[str(row.home_team_id)], club[str(row.away_team_id)]
        ev = meta.day.strftime("%y%b%d").upper() + away + home
        slot, rep = R.A.last_report_before_tip(inj.get(meta.day, {}), meta.day, tip, 60.0)
        cut = (tip - timedelta(minutes=60)).timestamp()
        win = next((t for t in (f"KXNBAGAME-{ev}-{home}", f"KXNBAGAME-{ev}-{away}") if slot and quote(candles, t, slot.timestamp(), cut)), None)
        totals = [f.stem[len("candles_"):] for f in candles.glob(f"candles_KXNBATOTAL-{ev}-*.json")]
        tot = next((t for t in totals if slot and quote(candles, t, slot.timestamp(), cut)), None)
        if win is None or tot is None:
            continue
        first = inj[meta.day][min(inj[meta.day], key=lambda s: R.A.slot_ts(meta.day, s))]
        for side, team in (("home", home), ("away", away)):
            got, _why = WP.side_rotation(team, date, fc.pl, prior, SEASON_START)
            if not got:
                continue
            used = WP.usage(box, team, date, R.NI.kalshi_code)
            recent = {WP.norm_name(n) for n in WP.recently_played(fc.pl, team, date)}
            out = {n for n, s in WP.match(got[0], rep).items() if s == "Out" and WP.norm_name(n) in recent}
            late = {n for n in out if WP.match([n], first).get(n) != "Out"}          # not Out on the day's first report
            for n in WP.stars({n for n in late if got[0][n] * 240.0 >= MIN_STAR}, used, table):
                found.append(dict(gid=gid, ev=ev, date=date, tip=tip, home=home, away=away, side=side, star=n, use=used[WP.norm_name(n)],
                                  slot=slot, rep=rep, win=win, tot=tot, cut=cut, score=(int(_score(games, gid, home)), int(_score(games, gid, away)))))

    picked, seen = [], set()
    for c in sorted(found, key=lambda c: (-c["use"][0] * c["use"][1], c["date"])):     # biggest stars first
        if not seen & {c["gid"], c["star"]}:                                          # five different games, five different stars
            picked.append(c)
            seen |= {c["gid"], c["star"]}
        if len(picked) == N_GAMES:
            break

    lines = ["# Five 2025-26 games: a star ruled out on the day", "",
             "**Today** = the engine as it runs now (it is told nothing). **Switch on, all play** = the new factors with nobody on the report ruled out.",
             "**Switch on, news** = the same, with tonight's report. The last two columns differ only by the news. All three use one seed.",
             "Coefficients and prior are from before 2025-26. Kalshi = mid quoted after that report and at least 60 minutes before tip.",
             "Spread and team totals: the repo has no Kalshi price for them. Five games show what moves; they do not measure accuracy.", ""]
    for c in picked:
        lines += one(c, b, gt, fr4, prior, table, fc, box, params, centers, candles)
    lines += ["## Read this with the table", "",
              "- An absence moves the **margin by minutes only**. `lineup_net` sums the whole rotation whatever the status, so a star and a role",
              "  player with equal minutes count the same. That is how the study fitted it and how the live engine carries it.",
              "- The live player layer already drops some listed-out players by itself, so live teammate changes will be smaller than these.",
              "- These are raw draws (no calibration step).", ""]
    safe_out(HERE / "FIVE_GAMES.md").write_text("\n".join(lines))
    print("\n".join(lines))
    print("candidates", len(found))


def _score(games, gid, team):
    return games[gid]["pts"][team]


def one(c, b, gt, fr4, prior, table, fc, box, params, centers, candles):
    gid, home, away, date = c["gid"], c["home"], c["away"], c["date"]
    as_of = c["tip"] - timedelta(minutes=60)
    stamp = (c["slot"] - timedelta(hours=1)).isoformat()
    row = {k: float(gt.loc[gt.index.astype(str) == gid, k].iloc[0]) for k in ("mu_poss", "ppp_h", "ppp_a")}
    row.update({k: float(fr4.loc[gid, k]) for k in R.VP.V4_NAMES})
    rec = dict(game_key=f"nba:{c['ev']}", away=away, home=home, date=date, tip=c["tip"].isoformat(), row=row, params=asdict(params),
               centers=centers, base={}, weights={}, through={}, why={}, redistribute={}, star={},
               stamps={k: ["event store", stamp] for k in ("team_game_store", "v3_v4_frozen", "rosters")})
    parsed = {"game_date": date, "home": home, "away": away}
    for side, team in (("home", home), ("away", away)):
        ros, mu = fc.team_means(team, date, parsed, as_of)
        gone = WP.moved_on(fc.pl, team, date)
        keep = [i for i, (_m, n, _r) in enumerate(ros) if WP.norm_name(n) not in gone]
        nm = [ros[i][1] for i in keep]
        rec["base"][side] = {"players": nm, "mpg": [float(ros[i][0]) for i in keep], "mu": {s: [float(mu[s][i]) for i in keep] for s in J.STATS}}
        got, rec["why"][side] = WP.side_rotation(team, date, fc.pl, prior, SEASON_START)
        rec["weights"][side], rec["through"][side] = got
        rec["redistribute"][side] = sorted(WP.recently_played(fc.pl, team, date))
        rec["star"][side] = sorted(WP.stars(nm, WP.usage(box, team, date, R.NI.kalshi_code), table))
    tonight = {"official": c["rep"], "official_at": c["slot"], "lineup": {"home": None, "away": None}, "lineup_at": None}
    inp, model, meta = WP.compose(rec, prior, tonight, as_of, table)
    seed = int(gid[-6:])
    rec["seed"] = seed
    inp, model, meta = WP.compose(rec, prior, tonight, as_of, table)
    healthy = {**tonight, "official": {n: s for n, s in c["rep"].items() if s not in ("Out", "Doubtful", "Questionable")}}
    hinp, hmodel, _hm = WP.compose(rec, prior, healthy, as_of, table)
    plain_rosters = [J.JointRoster(tuple(rec["base"][s]["players"]), rec["base"][s]["mpg"], rec["base"][s]["mu"], 0.0) for s in ("home", "away")]
    plain = B.GameInputs(inp.game_id, inp.tip_utc, as_of, B.MeansInput(row, {}, "no_pam_artifact"), plain_rosters[0], plain_rosters[1],
                         plain_rosters[0].players, plain_rosters[1].players,
                         {k: v for k, v in inp.stamps.items() if not k.startswith("who")}, seed)
    today, before, after = B.build_game_draws(plain, model), B.build_game_draws(hinp, hmodel), B.build_game_draws(inp, model)

    side, team = c["side"], home if c["side"] == "home" else away
    win_team = c["win"].rsplit("-", 1)[1]
    kw = quote(candles, c["win"], c["slot"].timestamp(), c["cut"])
    kt = quote(candles, c["tot"], c["slot"].timestamp(), c["cut"])
    pts = lambda g, s: float(np.mean(g.home if s == "home" else g.away))
    p = lambda g, tk: PR.price_leg(g, L.parse_ticker(tk))["p"]
    margin = lambda g: pts(g, "home") - pts(g, "away")
    line = lambda m: f"{home} {-m:+.1f}"
    who = "; ".join(f"{(home if s == 'home' else away)}: " + ", ".join(f"{w['name'].title()} ({w['minutes']:.0f} min, {w['status']})" for w in v)
                    for s, v in meta["who_out"].items() if v)
    opp = "away" if side == "home" else "home"
    out = [f"## {date} {away} at {home}: {c['star'].title()} out ({team})", "",
           f"Out or more likely out than not: {who}. Report {c['slot']:%H:%M}Z, tip {c['tip']:%H:%M}Z. Final {away} {c['score'][1]}, {home} {c['score'][0]}.",
           "", "| Line | Today | Switch on, all play | Switch on, news | Kalshi |", "|---|---|---|---|---|",
           ]
    cols = (today, before, after)
    row3 = lambda label, fn, k="": "| " + " | ".join([label] + [fn(g) for g in cols] + [k]) + " |"
    out += [row3(f"Winner, {win_team}", lambda g: f"{p(g, c['win']):.3f}", f"{kw[0]:.3f}"),
            row3("Spread (fair line)", lambda g: line(margin(g))),
            row3("Total (fair line)", lambda g: f"{pts(g, 'home') + pts(g, 'away'):.1f}"),
            row3(f"Total, over at Kalshi's strike {c['tot'].rsplit('-', 1)[1]}", lambda g: f"{p(g, c['tot']):.3f}", f"{kt[0]:.3f}"),
            row3(f"Team total, {team}", lambda g: f"{pts(g, side):.1f}"),
            row3(f"Team total, {home if opp == 'home' else away}", lambda g: f"{pts(g, opp):.1f}")]
    gains = []
    for n in inp.home_names if side == "home" else inp.away_names:
        k = (side, code_of(n), "points")
        if k in today.players and k in before.players and k in after.players:
            gains.append((float(after.players[k].mean() - before.players[k].mean()), n, k))
    for _g, n, k in sorted(gains, reverse=True)[:3]:
        out.append(row3(f"{n}, points", lambda g: f"{g.players[k].mean():.1f}"))
    return out + [""]


if __name__ == "__main__":
    main(*(Path(a) for a in sys.argv[1:4]))
