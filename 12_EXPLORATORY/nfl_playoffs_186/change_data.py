"""W186.1 steps 4-5: one row per game 2018-2026 (2026 through week 16) with three starters in the same rating, and one per starter change.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_playoffs_186/change_data.py
today = what runs (W181.2 start model); known = the dated new man if public before game day, else today; true = who started."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "src", HERE.parent / "nfl_rating_180", HERE.parent / "nfl_passer_181", HERE.parent):
    sys.path.append(str(p))
import common as C  # noqa: E402
import picks as P  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine import passer as PQ  # noqa: E402

B = C.B
B.PREP = HERE / "_cache" / "prep.pkl"
B.SEAL = "2027-01-01"          # the block judges 2026 through week 16; SPEC.md reports the earlier 2026-11-01 cut beside it
SEASONS = tuple(range(2017, 2027))     # 2017 only feeds the size fitted for 2018


def main(d: Path) -> None:
    data, prm, coef, p_q = C.load(d)
    src = PQ.Sources(d, data.games, B.SS.code)
    P.Named(data, src)
    truth = pd.read_csv(ROOT / "12_EXPLORATORY" / "muse_qb_182" / "true_starters.csv")
    truth["team"] = truth.team.map(B.SS.code)
    truth = truth.merge(data.games[["game_id", "day"]], on="game_id").sort_values(["team", "day"])
    truth["prev"] = truth.groupby("team").id_true.shift()
    true_id = {(r.game_id, r.team): r.id_true for r in truth.itertuples()}
    prev_id = {(r.game_id, r.team): r.prev for r in truth.itertuples()}
    dates = pd.read_csv(ROOT / "data" / "reference" / "nfl_qb_change_dates.csv")
    dates = dates[dates.verdict == "CONFIRMED"]
    dated = {(int(r.season), int(r.week), B.SS.code(r.team)): (str(r.first_date), r.reason) for r in dates.itertuples()}

    g = data.games[data.games.season.isin(SEASONS) & data.games.home_score.notna()]
    g = g[(g.season < 2026) | (g.week <= 16)]
    games, changes = [], []
    for (season, week), wk in g.groupby(["season", "week"]):
        day = wk.day.min()
        vals, unk = data.passer_values(day, prm["prior_n"], prm["hl_q"])
        st = data.state(season, day, prm, coef, (vals, unk))
        for r in wk.itertuples():
            base = data.inputs(r, p_q)
            known, true, meta = dict(base), dict(base), []
            for side, sign in (("home", 1), ("away", -1)):
                team = getattr(r, f"{side}_team")
                new, old = true_id.get((r.game_id, team)), prev_id.get((r.game_id, team))
                if not isinstance(new, str):
                    continue
                true[f"{side}_qb"] = new
                if not isinstance(old, str) or old == new:
                    continue
                first, reason = dated.get((season, week, team), ("nan", "undated"))
                lead = None if first == "nan" else (r.day - pd.Timestamp(first)).days
                is_known = lead is not None and lead >= 1
                if is_known:
                    known[f"{side}_qb"] = new
                before = data.qb[(data.qb.pid == new) & (data.qb.day < r.day)]["size"].sum()
                meta.append({"game_id": r.game_id, "season": season, "week": week, "team": team, "sign": sign, "old": old, "new": new,
                             "named_today": base[f"{side}_qb"], "lead_days": lead, "is_known": int(is_known), "reason": reason,
                             "new_dropbacks": int(before), "v_old": vals.get(old, unk), "v_new": vals.get(new, unk),
                             "v_named": vals.get(base[f"{side}_qb"] or "", unk)})
            res = {k: B.GR.rate(st, x)["margin"] for k, x in (("today", base), ("known", known), ("true", true))}
            games.append({"game_id": r.game_id, "season": season, "week": week, "gameday": r.gameday, "y": r.home_score - r.away_score,
                          "close": r.spread_line, "changes": len(meta), "known_changes": sum(m["is_known"] for m in meta),
                          "drop_known": sum(m["sign"] * (m["v_old"] - m["v_new"]) for m in meta if m["is_known"]),
                          "n_known_signed": sum(m["sign"] for m in meta if m["is_known"]), **res})
            changes += [{**m, "y": r.home_score - r.away_score, "close": r.spread_line, **res} for m in meta]
        print(season, week, flush=True) if week == 1 else None
    pd.DataFrame(games).to_csv(safe_out(HERE / "_cache" / "games.csv"), index=False, float_format="%.4f")
    pd.DataFrame(changes).to_csv(safe_out(HERE / "_cache" / "changes.csv"), index=False, float_format="%.4f")


if __name__ == "__main__":
    d = HERE / "_raw" / "nflverse"
    if not B.PREP.exists():
        B.prep(d)
    main(d)
