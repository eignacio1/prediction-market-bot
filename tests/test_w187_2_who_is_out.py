"""W187.2: the who-is-out list and the named passer. Both switches default OFF. No network."""
import importlib.util
from datetime import datetime, timezone
from pathlib import Path

import pytest

from prediction_market_bot.board_draws import box_sources as BS
from prediction_market_bot.nfl_engine import game_rating as GR
from prediction_market_bot.nfl_engine import player_layer as PL
from prediction_market_bot.nfl_engine import who_is_out as W

ROOT = Path(__file__).resolve().parents[1]
BUILT = datetime(2026, 12, 19, 12, tzinfo=timezone.utc)
SUNDAY = datetime(2026, 12, 20, 14, 30, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def _off(monkeypatch):
    for k in (W.FLAG, PL.NAMED_PASSER_FLAG):
        monkeypatch.delenv(k, raising=False)


def _rows(injured=("Out",), built=BUILT, team="MIA"):
    games = [{"game_id": f"g{w}", "season": "2026", "week": str(w), "gameday": d, "home_team": team, "away_team": "BUF"}
             for w, d in ((12, "2026-11-29"), (13, "2026-12-06"), (14, "2026-12-13"), (15, "2026-12-20"))]
    players = [{"gsis_id": "wr", "pfr_id": "p1", "display_name": "Wide Receiver"}]
    snaps = [{"game_id": f"g{w}", "team": team, "pfr_player_id": "p1", "position": "WR", "offense_pct": "0.8"} for w in (12, 13, 14)]
    inj = [{"season": "2026", "week": "15", "team": team, "gsis_id": "wr", "full_name": "Wide Receiver", "position": "WR",
            "report_status": s} for s in injured]
    return W.build(inj, snaps, players, [], games, [2026], built)


def test_a_listed_man_reaches_the_margin_and_the_player_lines():
    men, state = W.for_team(_rows(), 2026, 15, "MIA", SUNDAY)
    assert state == "ok" and W.names_out(men) == ["Wide Receiver"]
    assert W.units(men) == {"SK": pytest.approx(0.8)}
    q, _ = W.for_team(_rows(("Questionable",)), 2026, 15, "MIA", SUNDAY)
    assert W.names_out(q) == [] and W.units(q)["SK"] == pytest.approx(0.8 * W.P_QUESTIONABLE_MISSES)


def test_empty_and_old_are_never_a_healthy_team():
    assert W.for_team([], 2026, 15, "MIA", SUNDAY) == ([], "EMPTY: no list")
    assert W.for_team(_rows(()), 2026, 15, "MIA", SUNDAY)[1].startswith("EMPTY: no injury designations")
    assert W.for_team(_rows(), 2026, 16, "MIA", SUNDAY)[1] == "EMPTY: week not on the list"
    assert W.for_team(_rows(), 2026, 15, "MIA", datetime(2026, 12, 28, tzinfo=timezone.utc))[1].startswith("STALE")
    assert W.verdict([], SUNDAY).startswith("RED")
    assert "over 7 days" in W.verdict(_rows(), datetime(2026, 12, 28, tzinfo=timezone.utc))
    assert "nobody" in W.verdict(_rows(()), SUNDAY)
    assert W.verdict(_rows(), SUNDAY) is None


def test_nothing_is_known_before_it_was_public():
    assert W.for_team(_rows(), 2026, 15, "MIA", datetime(2026, 12, 19, 7, tzinfo=timezone.utc))[0] == []


def test_the_scan_line(tmp_path):
    spec = importlib.util.spec_from_file_location("nfl_store_staleness_w187", ROOT / "scripts" / "nfl_store_staleness.py")
    S = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S)
    path = tmp_path / "list.csv"
    assert "none on disk" in S.who_is_out_line(SUNDAY, [path])
    W.write(_rows(), path)
    assert S.who_is_out_line(SUNDAY, [path]) is None


def test_the_server_refresh_waits_for_a_switch_and_an_old_list(tmp_path):
    switches = tmp_path / "s.env"
    switches.write_text("# PM_NFL_WHO_IS_OUT=on\n")
    assert not W.wanted(switches)
    switches.write_text(f"{W.FLAG}=on   # note\n")
    assert W.wanted(switches)
    path = tmp_path / "list.csv"
    W.write(_rows(), path)

    def no_network(url):
        raise AssertionError(url)

    assert W.refresh(2026, out=path, now=SUNDAY.replace(day=19, hour=13), fetch=no_network) == "fresh"


def _roster():
    def rec(name, pid, att, n=10):
        rates = {s: 0.0 for s in PL.STATS}
        rates.update(PASSATT=att, PASSYDS=att * 7.0, PASSTD=att * 0.04)
        return dict(name=name, pid=pid, n=n, last=(2026, 14), rates=rates)

    class Layer:
        priors = {s: {"QB": {"PASSATT": 20.0, "PASSYDS": 120.0}.get(s, 0.5), "_all": 0.5} for s in PL.STATS}

    r = PL.Roster.__new__(PL.Roster)
    r.layer, r.now_idx, r.out = Layer(), 2026 * 18 + 15, set()
    r.by_key = {("MIA", PL.norm_code("KMcCord")): [rec("Kyle McCord", "a", 34.0)],
                ("MIA", PL.norm_code("MWillis")): [rec("Malik Willis", "b", 2.0)]}
    return r


def test_the_named_man_takes_the_passing_lines_and_the_benched_man_none():
    before = _roster()
    new, rep = PL.name_passer(before, {"MIA": ("Malik Willis", "Kyle McCord")})
    named = new.by_key[("MIA", PL.norm_code("MWillis"))][0]
    benched = new.by_key[("MIA", PL.norm_code("KMcCord"))][0]
    assert named["rates"]["PASSATT"] == pytest.approx(34.0) and benched["rates"]["PASSATT"] == 0.0
    assert new.named == {"MIA": "b"} and ("MIA", PL.norm_code("KMcCord")) in new.no_pass
    assert before.by_key[("MIA", PL.norm_code("KMcCord"))][0]["rates"]["PASSATT"] == 34.0
    assert "Willis for Kyle McCord" in rep["MIA"]


def test_a_change_from_an_earlier_week_still_moves_the_lines():
    """No new date: the ratings file's starter differs from the season's attempts leader."""
    wk = dict(season=2026, week=16, state=dict(as_of_utc="2026-12-24T00:00:00Z"),
              games=[dict(home="MIA", away="LAC", home_qb_name="Malik Willis", away_qb_name="Justin Herbert")])
    as_of = datetime(2026, 12, 27, 15, tzinfo=timezone.utc)
    got = GR.file_starters(2026, 16, ("MIA", "LAC"), as_of, {"weeks": [wk]})
    assert got == {"MIA": "Malik Willis", "LAC": "Justin Herbert"}
    assert GR.file_starters(2026, 16, ("MIA",), datetime(2027, 1, 20, tzinfo=timezone.utc), {"weeks": [wk]}) == {}
    man = lambda name, att: dict(name=name, n=20, last=(2026, 15), rates={"PASSATT": att})

    class R:
        now_idx = 2026 * 18 + 16
        by_key = {("MIA", "KMCCORD"): [man("Kyle McCord", 34.0)], ("MIA", "MWILLIS"): [man("Malik Willis", 20.0)]}
    assert PL.passer_changes(R(), got) == {"MIA": ("Malik Willis", "Kyle McCord")}
    R.by_key[("MIA", "MWILLIS")][0]["rates"]["PASSATT"] = 40.0
    assert PL.passer_changes(R(), got) == {}


def test_off_changes_nothing_and_reads_nothing(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("read while off")

    monkeypatch.setattr(W, "load", boom)
    monkeypatch.setattr(GR, "load_changes", boom)
    roster = _roster()
    got, stamps = BS.nfl_who_plays(roster, SUNDAY, "MIA", "BUF", 2026, 15, "2026-12-20")
    assert got is roster and stamps == {}


def test_a_change_counts_only_before_game_day_and_once_public():
    rows = [{"season": "2026", "week": "15", "team": "MIA", "qb_claimed": "Malik Willis", "qb_before": "Kyle McCord", "first_date": "2026-12-19"}]
    assert GR.named_passers(2026, 15, ("MIA", "BUF"), "2026-12-20", SUNDAY, rows) == {"MIA": ("Malik Willis", "Kyle McCord")}
    assert GR.named_passers(2026, 15, ("MIA", "BUF"), "2026-12-20", datetime(2026, 12, 18, tzinfo=timezone.utc), rows) == {}
    assert GR.named_passers(2026, 15, ("MIA", "BUF"), "2026-12-19", SUNDAY, rows) == {}


def test_the_margin_takes_the_list_only_when_on(monkeypatch):
    rows = [r for r in W.load((W.COMMITTED,))]
    assert rows, "the committed list"
    monkeypatch.setattr(W, "load", lambda *a, **k: rows)
    wk = {"season": 2026, "week": 16}
    game = {"home": "MIA", "away": "BUF", "home_out": {}, "away_out": {}}
    out, said = GR.listed_out(wk, game, datetime(2026, 12, 30, 23, tzinfo=timezone.utc))
    assert "home" in said and "list built" in said and isinstance(out["home_out"], dict)


def test_the_bundle_turns_both_on():
    text = (ROOT / "deploy" / "board_switches_184.env").read_text()
    assert f"{W.FLAG}=on" in text and f"{PL.NAMED_PASSER_FLAG}=on" in text
