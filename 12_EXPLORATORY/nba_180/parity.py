"""W180.1: live code against the offline judge on 50 games of 2025-26, both halves. Live gets an ESPN-shaped box built from
the store, last season's constants (2024-25) and the same injury report. Writes PARITY.json. Run: parity.py <NBA_EVENTS>.
What this does not test: ESPN's own spelling of names and its whole-number minutes."""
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
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE))
import export as EX  # noqa: E402
import export_props as EP  # noqa: E402
import team as T  # noqa: E402
import walk as WK  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import tip_table  # noqa: E402
from prediction_market_bot.nba_engine import player_credit as PC  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2  # noqa: E402

SEASON, GAMES, SEED = 2026, 50, 20261225
OUT = HERE / "cache"


def espn_box(store: Path) -> tuple:
    """box.json's shape from the store: ({game_id: ...}, {game_id: (date, home, away)})."""
    b = pd.read_parquet(store / "player_box" / f"player_box_{SEASON}.parquet")
    sch = pd.read_parquet(store / "schedule" / f"schedule_{SEASON}.parquet").drop_duplicates("game_id")
    date = dict(zip(sch.game_id, sch.game_date.astype(str).str[:10]))
    home_id = dict(zip(sch.game_id, sch.home_team_id))
    keys = ["minutes", "fieldGoalsMade-fieldGoalsAttempted", "threePointFieldGoalsMade-threePointFieldGoalsAttempted",
            "freeThrowsMade-freeThrowsAttempted", "points", "rebounds", "assists", "turnovers"]
    m = b.minutes.fillna("").astype(str).str.extract(r"^(\d+):(\d+)").astype(float)
    b["mins"] = (m[0] + m[1] / 60).fillna(0.0)
    raw, meta = {}, {}
    for gid, g in b.groupby("game_id", sort=True):
        players, hdr, code = [], [], {}
        for tid, t in g.groupby("team_id"):
            tri = t.team_tricode.iloc[0]
            side = "home" if tid == home_id[gid] else "away"
            code[side] = tri
            athletes = [dict(athlete=dict(displayName=f"{r.first_name} {r.family_name}"), didNotPlay=r.mins <= 0,
                             stats=[] if r.mins <= 0 else
                             [str(r.mins), f"{int(r.field_goals_made)}-{int(r.field_goals_attempted)}",
                              f"{int(r.three_pointers_made)}-{int(r.three_pointers_attempted)}",
                              f"{int(r.free_throws_made)}-{int(r.free_throws_attempted)}", str(int(r.points)),
                              str(int(r.rebounds_total)), str(int(r.assists)), str(int(r.turnovers))])
                        for r in t.itertuples()]
            players.append(dict(team=dict(abbreviation=tri), statistics=[dict(keys=keys, athletes=athletes)]))
            hdr.append(f"{tri}:{side}:{int(t.points.sum())}")
        raw[str(gid)] = dict(date=date[gid], box=dict(players=players), hdr=hdr)
        meta[str(gid).lstrip("0")] = (date[gid], code["home"], code["away"])
    return raw, meta


def main(store: Path) -> None:
    raw, meta = espn_box(store)
    last = SEASON - 1
    EP.main(store, last, OUT / "parity_props.json")
    EX.main(store, last, OUT / "parity_worth.npz", OUT / "parity_credit.json")
    consts = PC.load_consts(OUT / "parity_credit.json")
    pj = json.loads((OUT / "parity_props.json").read_text())
    pj["family"] = json.loads((ROOT / "data/reference/nba_props_v2_2025_26.json").read_text())["family"]   # the judged season's
    safe_out(OUT / "parity_props.json").write_text(json.dumps(pj))

    rd = lambda k: pd.concat([pd.read_parquet(f) for f in sorted((store / k).glob("*.parquet"))], ignore_index=True)
    sched = rd("schedule")
    sched["game_id"] = sched.game_id.astype(str)
    tt = tip_table(sched, rd("espn_schedule"))
    if "game_id" in tt.columns:
        tt = tt.drop_duplicates("game_id").set_index("game_id")
    tip_of = {str(g).lstrip("0"): t.to_pydatetime() for g, t in tt.tip_earliest.items()}
    tips = {(d, frozenset((h, a))): tip_of[g] for g, (d, h, a) in meta.items() if g in tip_of}
    reports = WK.reports(store)
    key_of = {(d, h, a): g for g, (d, h, a) in meta.items()}
    feeds = lambda lead: (lambda rec, _as_of: (reports.get((key_of[(rec["date"], rec["home"], rec["away"])], lead)), {}))

    # ---- players: Kalshi's own tickers from 50 games
    rows = pd.read_pickle(OUT / "rows180.pkl")
    rows = rows[rows.season == SEASON].reset_index(drop=True)
    quotes = json.loads(gzip.open(HERE.parent / "nba_props_179" / "quotes.json.gz", "rt").read())["quotes"]
    by_game = collections.defaultdict(list)
    for q in quotes:
        by_game[str(q["game"])].append(q)
    rng = np.random.default_rng(SEED)
    picked = sorted(rng.choice(sorted(by_game), size=GAMES, replace=False))
    live = V2.NBAEnginePropsV2(raw, tips, feeds(240), OUT / "parity_props.json", credit=consts)
    diff, unpriced, compared = collections.defaultdict(list), [], 0
    r_fit = json.loads((HERE / "PROPS.json").read_text())["r"]
    for gid in picked:
        for q in by_game[gid]:
            i, s = q["row"], q["stat"]
            tip = tip_of[str(gid).lstrip("0")]
            x = live.explain(q["ticker"], tip - timedelta(minutes=240))
            if x is None:
                pp = V2.parse_market_ticker(q["ticker"])
                c = None if pp is None else live.context(pp, tip - timedelta(minutes=240))
                why = "ticker not parsed" if pp is None else "no report or lineup, or no tip" if c is None else None
                if why is None:
                    hits = [n for n in c["ros"] if V2._initial(c["shown"][n]) == pp["initial"]
                            and V2._norm_surname(c["shown"][n]) == pp["surname"]]
                    r = c["players"].get(hits[0]) if len(hits) == 1 else None
                    why = ("not one rotation name" if len(hits) != 1 else "listed out" if r and r["p"] == 0.0 else "other")
                unpriced.append((why, q["ticker"]))
                continue
            compared += 1
            size = EP.V.size(r_fit[s]["v2"], rows.sd_min.iat[i], rows.min_if.iat[i])
            p = EP.V.at_least(float(rows[f"v2_{s}"].iat[i]), size, int(q["strike"] + 0.5))
            diff["p"].append(abs(x["p_yes"] - p))
            diff["minutes"].append(abs(x["minutes"] - rows.min_if.iat[i]))
            diff["mean"].append(abs(x["mean"] - rows[f"v2_{s}"].iat[i]))

    # ---- players against teams: the credit term on 50 games
    PC.STATE_PATH, PC.load_consts = OUT / "parity_worth.npz", lambda *_a: consts
    table = T.table()
    d = table[table.season == SEASON].reset_index(drop=True)
    d["key"] = d.game_id.astype(str).str.lstrip("0")
    offline = table.copy()
    T.walk(offline, pickle.loads((OUT / "minutes.pkl").read_bytes()))
    off = dict(zip(offline.game_id.astype(str).str.lstrip("0"), offline.worth_players))
    residuals = [dict(home=r.home, away=r.away, date=str(r.date)[:10], margin=r.margin, eng_margin=r.eng_margin)
                 for r in d.itertuples()]
    _g, pl = V2.parse_box(raw)
    usable = [k for k in d.key if off.get(k) and (k, 60) in reports and k in meta]
    term, dark = [], 0
    for k in sorted(rng.choice(usable, size=GAMES, replace=False)):
        date, home, away = meta[k]
        got = PC.shift(home, away, date, None, dict(player_rows=pl, official=reports[(k, 60)], lineup={},
                                                    residuals=residuals))
        if "no player credit" in got["why"]:
            dark += 1
            continue
        term.append((got["margin"], off[k]))
    t = np.array(term)

    pct = lambda v: dict(median=round(float(np.median(v)), 4), p95=round(float(np.quantile(v, 0.95)), 4),
                         max=round(float(np.max(v)), 4), within_001=round(float(np.mean(np.array(v) <= 0.01)), 3))
    out = dict(players=dict(games=GAMES, compared=compared, unpriced=len(unpriced), why_unpriced=dict(collections.Counter(w for w, _t in unpriced)),
                            unpriced_first={w: [t for x, t in unpriced if x == w][:3] for w, _t in unpriced},
                            **{k: pct(v) for k, v in diff.items()}),
               teams=dict(games=len(term), dark=dark, abs_diff=pct(np.abs(t[:, 0] - t[:, 1])),
                          corr=round(float(np.corrcoef(t[:, 0], t[:, 1])[0, 1]), 4)))
    safe_out(HERE / "PARITY.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
