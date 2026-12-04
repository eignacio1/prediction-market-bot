"""W141.1 power calendar for every built depth split that now logs its leaf: when does EACH leaf reach its pre-registered judged n at today's rate?

Run: PYTHONPATH=src python3 scripts/w141_1_split_calendar.py [--asof 2026-12-04] [--out DIR]   (same family as w137_1_split_calendar.py)
Method (prices only, no outcome read): judged n per leaf = quant.variance.games_needed(sd 0.5 ceiling, rows/game, icc, effect 3c primary,
alpha 0.05, power 0.80), the grids the PREREGs pin. Rate = regular-season games (or priced player-games) per week from the league calendar
(NBA 1,230 games Oct 21 - Apr 12; NHL 1,312 games Oct 7 - Apr 16), times the share of rows whose leaf is KNOWN, split evenly over the leaves
(the BEST case: real leaf shares are lopsided, so the smallest leaf is later than the date printed). Regular season only (playoffs not counted).
Rates are calendar arithmetic, NOT a measured box yield: the box was not read for this calendar. Verdict words stay NOT YET JUDGED until every
leaf reaches n; nothing here changes a PREREG parameter."""
import argparse
import json
import os
from datetime import date, timedelta

from prediction_market_bot.quant import variance as V

SD, ALPHA, POWER, EFFECT = 0.5, 0.05, 0.80, 0.03
SEASONS = {  # games per regular season, first game, last game
    "NBA": (1230, date(2026, 10, 21), date(2027, 4, 12)), "NHL": (1312, date(2026, 10, 7), date(2027, 4, 16))}
PLAYER_GAMES_PER_GAME = 10   # PREREG assumption (priced player-games per NBA game)

# name, sport, prereg, unit, rows/game, icc, leaves, known share today, how the known share is sourced
SPLITS = [
    ("NBA PAM side (H-DEPTH-PAM-7)", "NBA", "12_EXPLORATORY/pam_splits/PREREG.md", "game", 1.0, 0.0, 16, 0.0,
     "0%: no NBA rotation provider on the box (default_supply passes pam_inputs only for NHL); every leaf logs unknown"),
    ("NBA PAM total (H-DEPTH-PAM-7)", "NBA", "12_EXPLORATORY/pam_splits/PREREG.md", "game", 4.0, 0.5, 5, 0.0, "0%: same missing provider"),
    ("NBA PAM player (H-DEPTH-PAM-7)", "NBA", "12_EXPLORATORY/pam_splits/PREREG.md", "player-game", 6.0, 0.3, 16, 0.0, "0%: same missing provider"),
    ("NBA archive side (H-DEPTH-ARCH-1)", "NBA", "12_EXPLORATORY/archive_intake/PREREG.md", "game", 1.0, 0.0, 9, 0.0,
     "0%: no roster provider (archive_inputs is None in default_supply)"),
    ("NBA archive total (H-DEPTH-ARCH-1)", "NBA", "12_EXPLORATORY/archive_intake/PREREG.md", "game", 4.0, 0.5, 3, 0.0, "0%: same missing provider"),
    ("NBA archive player (H-DEPTH-ARCH-1)", "NBA", "12_EXPLORATORY/archive_intake/PREREG.md", "player-game", 6.0, 0.3, 3, 0.0, "0%: same missing provider"),
    ("NHL PAM goalie x danger (H-DEPTH-PAM-8)", "NHL", "12_EXPLORATORY/pam_nhl/PREREG.md", "game", 4.0, 0.5, 9, 0.835,
     "83.5% known on 91 local games (W138.2); 100% on the last 60 local games (this wave's probe, store dated 11-02)"),
    ("NHL goalie / refs (EXP-NHLDEPTH-001, already logging)", "NHL", "12_EXPLORATORY/nhl_depth/PREREG.md", "game", 2.0, 0.2, 3, 1.0,
     "logging since W129.1 (default on); share known not measured here"),
    ("NBA props splits (EXP-NBAPROPS-001, already logging)", "NBA", "12_EXPLORATORY/nba_props_splits/PREREG.md", "player-game", 6.0, 0.3, 3, 1.0,
     "logging since W121.2 on the nba_props candidate; share known not measured here"),
]


def run(asof: date) -> list:
    out = []
    for name, sport, prereg, unit, rpg, icc, leaves, known, src in SPLITS:
        games_season, first, last = SEASONS[sport]
        season_weeks = (last - first).days / 7
        per_wk = games_season / season_weeks * (PLAYER_GAMES_PER_GAME if unit == "player-game" else 1)
        n_leaf = round(V.games_needed(SD, rpg, icc, EFFECT, alpha=ALPHA, power=POWER))
        weeks_left = max(0.0, (last - asof).days / 7)
        per_leaf_wk = per_wk * known / leaves
        have = per_leaf_wk * weeks_left
        row = {"split": name, "sport": sport, "prereg": prereg, "unit": unit, "leaves": leaves, "judged_n_per_leaf_3c": n_leaf,
               "known_share_today": known, "known_share_source": src, "units_per_week_all": round(per_wk, 1),
               "units_per_leaf_per_week": round(per_leaf_wk, 2), "weeks_left_in_regular_season": round(weeks_left, 1),
               "units_per_leaf_by_season_end": round(have, 1), "share_of_judged_n_by_season_end": round(have / n_leaf, 3) if n_leaf else None}
        if per_leaf_wk <= 0:
            row["leaf_reaches_n"] = "never: no leaf is known today (needs a roster provider first)"
        else:
            wk = n_leaf / per_leaf_wk
            row["leaf_reaches_n"] = (asof + timedelta(days=round(wk * 7))).isoformat() + (" (in the 2026-27 regular season)" if wk <= weeks_left else
                                    f" ({wk / (season_weeks):.1f} regular seasons at this rate; not reachable in 2026-27)")
            row["weeks_to_n"] = round(wk, 1)
        if per_leaf_wk <= 0 and known == 0:   # what the calendar would be the week a provider lands, at the PREREG's own 60% coverage floor
            alt = per_wk * 0.6 / leaves
            wk = n_leaf / alt
            row["if_provider_at_60pct_known"] = (asof + timedelta(days=round(wk * 7))).isoformat() + f" ({wk / season_weeks:.1f} regular seasons)"
        out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asof", default="2026-12-04")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    rows = run(date.fromisoformat(a.asof))
    doc = {"asof": a.asof, "primary_effect": EFFECT, "sd_ceiling": SD, "alpha": ALPHA, "power": POWER,
           "caveat": "rates are league-calendar arithmetic and even leaf shares (best case), not a measured box yield; regular season only",
           "rows": rows}
    print(json.dumps(doc, indent=1))
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        with open(os.path.join(a.out, "calendar.json"), "w") as fh:
            json.dump(doc, fh, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
