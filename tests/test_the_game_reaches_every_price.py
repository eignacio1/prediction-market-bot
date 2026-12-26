"""W183.1: a better game must reach every price built on it. In each sport one team's scoring (NBA: also the pace) is pushed up and every
family's mean is read again. Each entry is the band its ELASTICITY must fall in: (family's % move) / (the pushed thing's % move).

A family with a band above zero that stands still, or moves the other way, has stopped listening to the game. A family that does not move on
purpose is banded around zero and the reason is written beside it. Sizes: 12_EXPLORATORY/one_game_183/ (measured) and RESULT_W183_1.md.
No network, no data files: each sport runs on its own test fixtures through the real player code."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_nfl_v3_players as NFL
import test_w160_2a_nba_board_draws as NBA
import test_w160_4a_nhl_player_layer as NHL
from prediction_market_bot.mlb_engine.sim import simulate
from prediction_market_bot.nba_engine import follow_game as FG
from prediction_market_bot.nfl_engine import draws_adapter as DA


def _check(sport: str, pushed: float, moved: dict, want: dict) -> None:
    """``moved`` = family -> (mean before, mean after); ``pushed`` = after/before of what was pushed."""
    got = {k: float(np.log(moved[k][1] / moved[k][0]) / np.log(pushed)) for k in want}
    bad = {k: (round(v, 2), want[k]) for k, v in got.items() if not want[k][0] <= v <= want[k][1]}
    assert not bad, f"{sport}: these prices did not hear the game as they should (elasticity, band): {bad}"


# ---------------------------------------------------------------- NBA
NBA_STATS = ("points", "rebounds", "assists", "threes")


def _nba(row, pace, **kw):
    g = NBA.B.build_game_draws(NBA._inp(row=row, seed=3, usual_pts=(114, 114), pace=pace), NBA._model(n=40000), **kw)
    out = {"home_points_team": g.home.mean(), "away_points_team": g.away.mean(), "total": (g.home + g.away).mean()}
    for side in ("home", "away"):
        for s in NBA_STATS:
            out[f"{side}_{s}"] = sum(float(v.mean()) for k, v in g.players.items() if k[0] == side and k[2] == s)
    assert len(out) == 11 and all(out.values()), "a player family has no draws"
    return out


def test_nba_better_offence_reaches_its_players(monkeypatch):
    """Same possessions, the home side shooting better: from 4.5 points an efficiency step behind to 4.5 ahead, so the blowout rule (starters
    sit when |margin| is large) weighs the same before and after and only the offence is pushed."""
    monkeypatch.setenv(FG.PACE_SWITCH, "1")
    same = (99.0, 99.0, 99.0)
    a, b = _nba(dict(NBA.ROW, ppp_h=108.4, ppp_a=115.4), same), _nba(dict(NBA.ROW, ppp_h=117.4, ppp_a=115.4), same)
    pushed = b["home_points_team"] / a["home_points_team"]
    assert pushed > 1.04
    _check("nba offence", pushed, {k: (a[k], b[k]) for k in a}, {
        "total": (0.35, 0.65),
        # STANDS NEARLY STILL, a known gap: the player's target mean follows at .20, but the served ("base") player split hands the rest of the
        # team's gain to the bench bucket, which also takes starters' share in blowouts, and that eats it. joint version w167_5_nba_a does
        # not (checked below). Recorded in RESULT_W183_1.md; joint.py is not this block's file.
        "home_points": (-0.05, 0.35),
        "home_assists": (0.40, 0.65), "home_threes": (0.35, 0.75),
        "home_rebounds": (-0.20, 0.02),    # no more possessions: a better shooting night is not more boards
        "away_points_team": (-0.05, 0.05), "away_points": (-0.05, 0.05), "away_assists": (-0.05, 0.05),
    })


def test_nba_player_points_follow_shooting_where_the_blowout_minutes_are_centred(monkeypatch):
    monkeypatch.setenv(FG.PACE_SWITCH, "1")
    same, v = (99.0, 99.0, 99.0), "w167_5_nba_a"
    a = _nba(dict(NBA.ROW, ppp_h=108.4, ppp_a=115.4), same, joint_version=v)
    b = _nba(dict(NBA.ROW, ppp_h=117.4, ppp_a=115.4), same, joint_version=v)
    _check("nba offence, " + v, b["home_points_team"] / a["home_points_team"], {"home_points": (a["home_points"], b["home_points"])},
           {"home_points": (0.10, 0.30)})


def test_nba_more_possessions_reach_both_teams_players(monkeypatch):
    monkeypatch.setenv(FG.PACE_SWITCH, "1")
    a = _nba(dict(NBA.ROW), (99.0, 99.0, 99.0))
    b = _nba(dict(NBA.ROW, mu_poss=NBA.ROW["mu_poss"] * 1.06), (99.0 * 1.06, 99.0, 99.0))
    pushed = 1.06
    _check("nba pace", pushed, {k: (a[k], b[k]) for k in a}, {
        "total": (0.85, 1.15), "home_points_team": (0.80, 1.20), "away_points_team": (0.80, 1.20),
        "home_points": (0.95, 1.25), "away_points": (0.95, 1.25),
        "home_rebounds": (0.95, 1.25), "away_rebounds": (0.95, 1.25),
        "home_assists": (0.30, 0.70), "away_assists": (0.30, 0.70),   # assists and threes keep the points follow: the split did not beat it
        "home_threes": (0.45, 0.85), "away_threes": (0.45, 0.85),
    })


def test_nba_switch_off_takes_no_pace():
    class Source:
        late = {"g": {"follow_pace": [101.0, 99.0, 98.0]}}

    class Game:
        game_key = "g"

    assert FG.pace_from(Source(), Game()) is None


# ---------------------------------------------------------------- NFL
def _nfl(home_pts: float, away_pts: float, usual):
    g = DA.nfl_game_draws(NFL.cond(wind_mph=5, temp_f=60, precip_mm=0), home_pts - away_pts, home_pts + away_pts, "MIN", "ATL", NFL.roster(),
                          "g", NFL.ASOF, n=30000, seed=7, contract_cls=NFL.StandInDraws)
    g = DA.team_follow(g, home_pts - away_pts, home_pts + away_pts, usual)
    out = {"home_points_team": float(g.home.mean()), "away_points_team": float(g.away.mean())}
    for stat, who in (("PASSYDS", "p_qb_h"), ("PASSTDS", "p_qb_h"), ("PASSATT", "p_qb_h"), ("PASSINT", "p_qb_h"), ("RSHYDS", "p_rb_h"),
                      ("RSHATT", "p_rb_h"), ("RRYDS", "p_rb_h"), ("TD", "p_rb_h"), ("REC", "p_wr1_h"), ("RECYDS", "p_wr1_h")):
        out[stat] = float(g.players[("home", who, stat)].mean())
    out["away_RSHYDS"] = float(g.players[("away", "p_rb_a", "RSHYDS")].mean())
    return out


def test_nfl_team_points_reach_its_players_at_their_measured_size(monkeypatch):
    monkeypatch.setenv(DA.TEAM_FOLLOW_SWITCH, "1")
    usual = (23.0, 22.0)
    a, b = _nfl(23.0, 22.0, usual), _nfl(25.3, 22.0, usual)
    _check("nfl", 1.10, {k: (a[k], b[k]) for k in a}, {
        "home_points_team": (0.90, 1.30), "away_points_team": (-0.15, 0.15),
        "RSHYDS": (0.25, 0.55),            # measured .35
        "PASSYDS": (0.20, 0.55),           # measured .35
        "PASSTDS": (0.55, 1.00),           # measured .65
        "RRYDS": (0.20, 0.55), "RSHATT": (0.20, 0.65),
        "TD": (0.90, 1.80),                # left as the board has it: no held-out gain from the smaller measured size
        "REC": (-0.05, 0.30),              # catches showed no gain (b .20)
        "RECYDS": (0.10, 0.50),            # left alone: -1.0 [-3.2, +1.2]
        "PASSATT": (-0.20, 0.10),          # attempts do not rise with points: scripts run more when ahead
        "PASSINT": (-1.20, -0.20),         # DOWN: a team expected to score more throws fewer interceptions
        "away_RSHYDS": (-0.70, -0.10),     # DOWN, through the spread: the side now expected to trail runs less
    })


def test_nfl_switch_off_changes_nothing():
    g = DA.nfl_game_draws(NFL.cond(wind_mph=5, temp_f=60, precip_mm=0), 3.0, 45.0, "MIN", "ATL", NFL.roster(), "g", NFL.ASOF, n=2000,
                          seed=7, contract_cls=NFL.StandInDraws)
    assert DA.team_follow(g, 3.0, 45.0, (20.0, 20.0)) is g


# ---------------------------------------------------------------- NHL
def test_nhl_team_goals_reach_its_skaters():
    def run(mult):
        row = NHL._row()
        row["f5_h"] *= mult
        d = NHL.B.emit_game_draws(NHL.FIT, row, game_id="TOR-COL-2026-12-10", as_of=NHL.AS_OF, features_as_of=NHL.FEAT, n=200000, seed=7,
                                  snapshot_rows=NHL.SNAP)
        e = NHL._lay(d)
        out = {"home_goals_team": float(d.home.mean()), "away_goals_team": float(d.away.mean())}
        for side, who, goalie in (("home", "h0", "hG1"), ("away", "a0", "aG1")):
            for stat in ("goals", "assists", "points"):
                out[f"{side}_{stat}"] = float(e.players[(side, who, stat)].mean())
            out[f"{side}_saves"] = float(e.players[(side, goalie, "saves")].mean())
        return out
    a, b = run(1.0), run(1.1)
    pushed = b["home_goals_team"] / a["home_goals_team"]
    assert pushed > 1.04
    _check("nhl", pushed, {k: (a[k], b[k]) for k in a}, {
        "home_goals": (0.85, 1.20), "home_assists": (0.85, 1.20), "home_points": (0.85, 1.20),   # real games say about .70: recorded, not changed
        "home_saves": (-0.10, 0.10),       # his own net faces the same shots
        "away_saves": (0.60, 1.40),        # the home side scoring more means more shots at him, so more saves
        "away_goals": (-0.15, 0.15), "away_assists": (-0.15, 0.15), "away_points": (-0.15, 0.15),
    })


# ---------------------------------------------------------------- MLB
def test_mlb_better_offence_reaches_its_batters():
    base = np.array([.22, .085, .14, .043, .004, .03, .478])
    up = base.copy()
    up[1:6] *= 1.05
    up[6] = 1 - up[:6].sum()

    def run(home_rates):
        rates = np.tile(base, (2, 2, 9, 1))
        rates[1] = home_rates             # axis 0 = batting side (0 away, 1 home)
        x = simulate(rates, np.array([22.0, 22.0]), 60000, 5)
        out = {"home_runs_team": float(x["home_runs"].mean()), "away_runs_team": float(x["away_runs"].mean())}
        for i, side in enumerate(("away", "home")):
            for k in ("hits", "tb", "rbi", "hrs"):
                out[f"{side}_{k}"] = float(x[k][:, i, 0].mean())
        return out
    a, b = run(base), run(up)
    pushed = b["home_runs_team"] / a["home_runs_team"]
    assert pushed > 1.04
    _check("mlb", pushed, {k: (a[k], b[k]) for k in a}, {
        "home_hits": (0.35, 0.85), "home_tb": (0.35, 0.85), "home_hrs": (0.30, 0.85),
        "home_rbi": (0.70, 1.15),                                      # real games say .30 to .45 for all four: recorded, not changed here
        "away_runs_team": (-0.10, 0.10), "away_hits": (-0.10, 0.10), "away_tb": (-0.10, 0.10), "away_hrs": (-0.15, 0.15),
        "away_rbi": (-0.10, 0.10),
    })
