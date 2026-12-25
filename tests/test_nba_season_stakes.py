"""W178.2: season stakes. Synthetic seasons only (the event store is not in git)."""
import json
from datetime import date, timedelta
from pathlib import Path

from prediction_market_bot.nba_engine import season_stakes as SS

ROOT = Path(__file__).resolve().parents[1]
FIVE = ["Ann One", "Bob Two", "Cat Three", "Dan Four", "Eve Five"]
BENCH = ["Fay Six", "Gus Seven", "Hal Eight", "Ivy Nine", "Jon Ten"]


def inputs(benched_after="2027-03-01", games=70):
    """One game a day; WAS always loses at home to BOS. From ``benched_after`` the best five play 10 minutes, the bench 38."""
    g, rows = {}, {}
    start = date(2026, 12, 20)
    for i in range(games):
        d = (start + timedelta(days=i)).isoformat()
        sat = d >= benched_after
        g[str(i)] = dict(date=d, home="WAS", away="BOS", pts={"WAS": 100.0, "BOS": 120.0}, teams={})
        for team, prefix in (("WAS", ""), ("BOS", "Z ")):
            for n in FIVE + BENCH:
                m = (10.0 if n in FIVE else 38.0) if sat and team == "WAS" else (34.0 if n in FIVE else 14.0)
                rows.setdefault((team, prefix + n), []).append((d, {"min": m}))
    return dict(games=g, player_rows=rows, prev_season={"players": {"ann one": {"min": 100.0, "games": 3.0}}}, residuals=[])


def test_shut_down_needs_the_behaviour_not_the_record():
    day = "2027-02-26"
    playing = SS.from_inputs(inputs(benched_after="2099-01-01"), day).state("WAS", day)
    assert (playing["state"], playing["w"]) == ("PLAYING", 0)
    s = SS.from_inputs(inputs(benched_after="2027-02-12"), day).state("WAS", day)
    assert s["state"] == "SHUT DOWN"
    assert s["share"] < 0.3 < s["base"]
    assert "shut down" in SS.sentence(s)


def test_nothing_on_or_after_the_game_date_is_read():
    day = "2027-02-26"
    full = inputs(benched_after=day, games=80)          # every benched game is the game's day or later
    assert SS.from_inputs(full, day).state("WAS", day)["state"] == "PLAYING"
    cut = {**full, "games": {k: v for k, v in full["games"].items() if v["date"] < day},
           "player_rows": {k: [r for r in v if r[0] < day] for k, v in full["player_rows"].items()}}
    assert SS.from_inputs(full, day).state("WAS", day) == SS.from_inputs(cut, day).state("WAS", day)


def test_apply_off_names_the_states_and_adds_nothing(monkeypatch):
    monkeypatch.setattr(SS, "APPLY", False)
    out = SS.shift("WAS", "BOS", "2027-02-26", None, inputs(benched_after="2027-02-12"))
    assert (out["margin"], out["total"]) == (0.0, 0.0)
    assert "shut down" in out["why"] and "has not passed" in out["why"]


def test_applied_value_is_the_offline_formula():
    assert SS.APPLY
    out = SS.shift("BOS", "WAS", "2027-02-26", None, inputs(benched_after="2027-02-12"))
    m, t = SS.shift_from_states("PLAYING", "SHUT DOWN")
    assert (out["margin"], out["total"]) == (round(m, 3), round(t, 3))
    assert m > 0


def test_missing_or_broken_input_is_zero_with_a_reason():
    base = inputs()
    for bad in ({**base, "games": {}}, {**base, "player_rows": None}, {**base, "prev_season": {}},
                {**base, "games": {"x": {"date": "2027-01-01"}}}):
        out = SS.shift("WAS", "BOS", "2027-03-30", None, bad)
        assert (out["margin"], out["total"]) == (0.0, 0.0) and out["why"].startswith("no season stakes")
    assert "unknown team" in SS.shift("XXX", "BOS", "2027-03-30", None, base)["why"]
    stale = SS.shift("WAS", "BOS", "2027-04-10", None, inputs(games=70))
    assert "no box score" in stale["why"]


def test_weights_match_the_fit():
    w = json.loads((ROOT / "12_EXPLORATORY" / "nba_season_stakes" / "weights.json").read_text())
    assert w["margin"] == SS.W_MARGIN and w["total"] == SS.W_TOTAL
