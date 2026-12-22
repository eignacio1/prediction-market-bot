"""W169.3: the NBA level correction and the availability wiring in the box producer."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from prediction_market_bot.board_draws import box_sources as BS
from prediction_market_bot.board_draws.producers import parse_game
from prediction_market_bot.nba_engine import availability as AV, joint as J, level_correction as LC

ROOT = Path(__file__).resolve().parents[1]
AS_OF = datetime(2026, 12, 22, 0, 0, tzinfo=timezone.utc)


def test_level_offsets_match_the_scored_file_and_default_is_unchanged():
    d = json.loads((ROOT / "12_EXPLORATORY/nba_level/level_w169_3.json").read_text())
    for k, v in LC.OFFSETS[LC.VERSION].items():
        assert f"{v:.4f}" in json.dumps(d), k
    assert set(LC.OFFSETS[LC.VERSION]) == {"points", "rebounds", "assists", "threes"}
    assert LC.apply(0.3, "points") == 0.3
    assert LC.apply(0.3, "points", LC.VERSION) > 0.3
    assert LC.apply(0.3, "spread", LC.VERSION) == 0.3


def test_frozen_availability_constants_match_the_w168_4_result():
    d = json.loads((ROOT / "12_EXPLORATORY/availability_pit/w168_4_nba.json").read_text())
    for k, v in AV.LAMBDA.items():
        assert abs(v - d["lam"][k]) < 1e-5, k
    n, obs = d["snapshot_rates"]["projected"]["n"], d["snapshot_rates"]["projected"]["observed"]
    assert abs(AV.RATES["projected"] - (n * obs + 20 * d["projected_prior"]["rate"]) / (n + 20)) < 1e-4
    n, obs = d["snapshot_rates"]["day_to_day"]["n"], d["snapshot_rates"]["day_to_day"]["observed"]
    assert abs(AV.RATES["day_to_day"] - (n * obs + 20 * J.PLAY_RATE_BY_MISSED[0]) / (n + 20)) < 1e-4


class _Fc:
    def __init__(self, out=()):
        names = ["Al Aa", "Bo Bb", "Cy Cc"]
        self.pl = {(t, n): [("2026-12-18", {}), ("2026-12-20", {})] for t in ("LAL", "DEN") for n in names}
        self.out_lookup = lambda p, as_of: out if p["team"] == "DEN" else ()


def _rosters():
    r = J.JointRoster(("Al Aa", "Bo Bb", "Cy Cc"), [30.0, 20.0, 10.0], {s: [10.0, 6.0, 3.0] for s in J.STATS}, 0.0)
    return {"home": r, "away": r}


def _snap(at):
    return {"snapshot_at_utc": at, "game_id": "LAL@DEN-2026-12-21", "home_status": "Confirmed", "away_status": "Expected",
            "home_starters": [], "away_starters": [], "out_list": {"home": ["Al Aa"], "away": []}}


def _run(monkeypatch, rows, switch="on", out=()):
    monkeypatch.setenv(AV.SWITCH, switch)
    monkeypatch.setattr(AV, "lineup_rows", lambda date, root=None: rows)
    game = parse_game("nba", "26DEC21LALDEN", None)
    ros = _rosters()
    stamp = BS.NbaBoxSource("x", "y")._availability(game, AS_OF, "2026-12-21", _Fc(out), ros)
    return stamp, ros


def test_switch_off_touches_nothing(monkeypatch):
    stamp, ros = _run(monkeypatch, [_snap("2026-12-21T20:00:00Z")], switch="")
    assert stamp is None and ros == _rosters()


def test_snapshot_before_as_of_moves_the_minutes_and_is_stamped(monkeypatch):
    stamp, ros = _run(monkeypatch, [_snap("2026-12-21T20:00:00Z")])
    assert ros["home"].mpg[0] < 1e-3 and ros["home"].mpg[1] > 20.0
    assert ros["away"] == _rosters()["away"]
    assert stamp[1] == datetime(2026, 12, 21, 20, tzinfo=timezone.utc)


def test_a_snapshot_at_or_after_as_of_is_never_read(monkeypatch):
    stamp, ros = _run(monkeypatch, [_snap((AS_OF + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ"))])
    assert ros == _rosters() and "no pre-game lineup snapshot" in stamp[0]


def test_an_officially_out_player_vacates_nothing_a_second_time(monkeypatch):
    snap = dict(_snap("2026-12-21T20:00:00Z"), out_list={"home": ["Al Aa"], "away": []})
    _, ros = _run(monkeypatch, [snap], out=("Al Aa",))
    assert ros["home"].mpg[0] < 1e-3 and ros["home"].mpg[1:] == [20.0, 10.0]


def test_vendored_read_off_is_said_in_the_stamp(monkeypatch):
    stamp, ros = _run(monkeypatch, None)
    assert ros == _rosters() and "off or unverified" in stamp[0]
