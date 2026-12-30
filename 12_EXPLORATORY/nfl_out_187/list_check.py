"""The committed list against snap counts: did the listed-out play, and who sat that was on no list (W187.2)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "src"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine import who_is_out as W  # noqa: E402

RAW = HERE / "_raw"
SEASON = 2026


def main() -> None:
    rows = W.load([W.COMMITTED])
    games = [g for g in W.read_csv(RAW / "games.csv") if g["season"] == str(SEASON) and g["home_score"] not in ("", "NA")]
    pfr = {p["pfr_id"]: p["gsis_id"] for p in W.read_csv(RAW / "players.csv") if p["pfr_id"]}
    played, offence_regulars = {}, {}
    for r in W.read_csv(RAW / f"snap_counts_{SEASON}.csv"):
        gsis = pfr.get(r["pfr_player_id"])
        key = (int(r["week"]), W.code(r["team"]))
        if gsis and (W._f(r["offense_snaps"]) + W._f(r["defense_snaps"]) + W._f(r["st_snaps"])) > 0:
            played.setdefault(key, set()).add(gsis)
    # regulars by the list's own rule: every man, listed or not, from the games before
    status = {(int(r["week"]), W.code(r["team"]), r["gsis_id"]): r["status"] for r in W.read_csv(RAW / f"roster_weekly_{SEASON}.csv")}
    hist: dict = {}
    for y in (SEASON - 1, SEASON):
        for r in W.read_csv(RAW / f"snap_counts_{y}.csv"):
            unit, gsis = W.POS_UNIT.get(r["position"]), pfr.get(r["pfr_player_id"])
            if not unit or unit == "QB" or not gsis:
                continue
            share = W._f(r["offense_pct"] if unit in W.OFFENCE else r["defense_pct"])
            game = hist.setdefault(W.code(r["team"]), {}).setdefault((y, int(r["week"])), {})
            if share > 0:
                game[gsis] = share
    out: dict = {"by_week": {}}
    tot = {k: 0 for k in ("games", "games_filled", "sure_out", "sure_out_played", "questionable", "questionable_played",
                          "regulars_sat", "regulars_sat_unlisted")}
    for g in games:
        week = int(g["week"])
        tot["games"] += 1
        filled = True
        for team in (W.code(g["home_team"]), W.code(g["away_team"])):
            mine = [r for r in rows if int(r["season"]) == SEASON and int(r["week"]) == week and r["team"] == team]
            filled &= any(r["status"] == "REPORT" for r in mine)
            men = {r["gsis"]: r for r in mine if r["status"] not in W.MARKERS}
            on_field = played.get((week, team), set())
            for gsis, r in men.items():
                if r["status"] in W.SURE_OUT:
                    tot["sure_out"] += 1
                    tot["sure_out_played"] += gsis in on_field
                else:
                    tot["questionable"] += 1
                    tot["questionable_played"] += gsis in on_field
            before = [v for k, v in sorted(hist.get(team, {}).items()) if k < (SEASON, week)][-W.LOOKBACK:]
            for gsis in {x for game in before for x in game}:
                seen = [game[gsis] for game in before if gsis in game]
                if len(seen) >= W.MIN_PLAYED and sum(seen) / len(seen) >= W.SHARE_MIN and gsis not in on_field:
                    tot["regulars_sat"] += 1
                    tot["regulars_sat_unlisted"] += gsis not in men
                    if gsis not in men:
                        where = status.get((week, team, gsis), "not on this team's roster")
                        why = out.setdefault("unlisted_roster_status", {})
                        why[where] = why.get(where, 0) + 1
        tot["games_filled"] += filled
        w = out["by_week"].setdefault(week, {"games": 0, "filled": 0})
        w["games"] += 1
        w["filled"] += filled
    out.update(tot)
    out["week_listed"] = {}
    for r in rows:
        if r["status"] not in W.MARKERS:
            out["week_listed"][r["week"]] = out["week_listed"].get(r["week"], 0) + 1
    json.dump(out, open(safe_out(HERE / "list_check.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
