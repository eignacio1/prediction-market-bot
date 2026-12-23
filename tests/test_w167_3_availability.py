"""W167.3: NFL inactives enter the player layer as a versioned, point-in-time input; the Dec 23 NBA lineup rows pass intake."""
import json
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from prediction_market_bot.archive_intake import snapshots as sn
from prediction_market_bot.nfl_engine import player_layer as PL

PRICE = datetime(2026, 11, 22, 17, 55, tzinfo=timezone.utc)


def _rec(pid, name, **rates):
    return dict(pid=pid, name=name, n=10, last=(2026, 10), rates={**{s: 0.0 for s in PL.STATS}, **rates})


def _roster():
    ro = PL.Roster.__new__(PL.Roster)
    ro.layer, ro.now_idx, ro.out = None, 2026 * 18 + 10, set()
    ro.by_key = {("DET", "AONE"): [_rec("a", "Al One", REC=6.0, RECYDS=80.0)], ("DET", "BTWO"): [_rec("b", "Bo Two", REC=3.0, RECYDS=30.0)],
                 ("DET", "CTHREE"): [_rec("c", "Cy Three", REC=1.0, RECYDS=10.0)], ("DET", "QSTART"): [_rec("q", "Q Start", PASSATT=34.0, PASSYDS=270.0)],
                 ("DET", "QBACK"): [_rec("k", "Q Back", PASSATT=10.0, PASSYDS=60.0)]}
    return ro


def test_vacated_rate_goes_down_the_depth_order_and_base_is_untouched():
    ro = _roster()
    new, rep = PL.apply_inactives(ro, {"DET": ["Al One Jr.", "Q Start", "Nobody Here"]})
    assert new.out == {("DET", "AONE"), ("DET", "QSTART")}
    assert rep["unmatched"] == ["DET:Nobody Here"]
    b, c = new.by_key[("DET", "BTWO")][0]["rates"], new.by_key[("DET", "CTHREE")][0]["rates"]
    assert b["REC"] + c["REC"] == pytest.approx(10.0) and b["REC"] / c["REC"] == pytest.approx(3.0)
    k = new.by_key[("DET", "QBACK")][0]["rates"]
    assert k["PASSATT"] == pytest.approx(34.0) and k["PASSYDS"] == pytest.approx(34.0 * 6.0)
    assert ro.out == set() and ro.by_key[("DET", "BTWO")][0]["rates"]["REC"] == 3.0 and len(ro.by_key) == 5


def test_accents_and_a_stale_namesake_still_match():
    ro = _roster()
    ro.by_key[("DET", "AONE")].append(dict(_rec("old", "Al One", REC=1.0), last=(2021, 16)))
    new, rep = PL.apply_inactives(ro, {"DET": ["Al Oné"]})
    assert rep["matched"] == ["DET:Al Oné"] and ("DET", "AONE") in new.out


def test_listed_player_prices_at_zero_snaps():
    new, _ = PL.apply_inactives(_roster(), {"DET": ["Al One"]})
    layer = SimpleNamespace(enabled=lambda s: True)
    board = SimpleNamespace(t=PL.np.array([44.0, 50.0]), m=PL.np.array([3.0, -3.0]))
    leg = SimpleNamespace(stat="REC", player="DETAONE1", ticker="x", yes=True, lo=3)
    vec, why = PL.PlayerPricer(layer, new).leg_prob(leg, board, "DET", "CHI", lambda t: t)
    assert why is None and list(vec) == [0.0, 0.0]


def _row(at, away_out):
    return json.dumps({"snapshot_at_utc": at, "game_id": "TB@DET", "home_team": "Detroit Lions", "away_team": "Tampa Bay Buccaneers",
                       "home_inactives": ["Al One"], "away_inactives": away_out})


def test_only_snapshots_before_the_price_time_are_read(tmp_path):
    f = tmp_path / "inactives-2026-11-22.jsonl"
    f.write_text(_row("2026-11-22T16:00:00Z", None) + "\n" + _row("2026-11-22T23:59:00Z", ["Later Man"]) + "\n")
    got, stamp = PL.inactives_as_of(tmp_path, PRICE, "DET", "TB")
    assert got == {"DET": ["Al One"]} and stamp.endswith("16:00:00Z")          # the null list is unknown; the post-kickoff row is not read
    f.write_text(_row("2026-11-22T17:55:00Z", []) + "\n")
    assert PL.inactives_as_of(tmp_path, PRICE, "DET", "TB") == ({}, None)


def test_dec23_nba_lineup_rows_pass_intake_and_the_old_shape_still_does():
    new = [{"snapshot_at_utc": "2026-12-23T23:45:00Z", "game_id": "CHA@ATL-2026-12-23", "status": s} for s in ("confirmed", "projected", "out")]
    old = {"snapshot_at_utc": "2026-11-20T23:45:00Z", "game_id": "CHA@ATL-2026-11-20", "home_team": "Atlanta Hawks", "away_team": "Charlotte Hornets",
           "source_url": "u", "tipoff_utc": "2026-11-21T00:00:00Z", "home_starters": [], "away_starters": []}
    body = lambda rows: "\n".join(json.dumps(r) for r in rows).encode()
    assert sn.validate_rows("nba", "lineups", body(new + [old])) == []
    assert sn.validate_rows("nba", "lineups", body([{**new[0], "status": "maybe"}]))           # unknown status, no starters
    assert sn.validate_rows("nba", "lineups", body([{**new[0], "game_id": ""}]))               # no game_id


def test_sw12_v2_file_replaces_the_day_and_new_nfl_families():
    from prediction_market_bot.archive_intake import snapshots as sn
    ls = [{"name": n, "type": "file"} for n in ("lineups-2026-12-19.jsonl", "lineups-2026-12-19-v2.jsonl", "lineups-2026-12-20.jsonl")]
    assert [e["name"] for e in sn.wanted(ls, "nba", ("lineups",))] == ["lineups-2026-12-19-v2.jsonl", "lineups-2026-12-20.jsonl"]
    base = {"snapshot_at_utc": "2026-12-23T23:45:00Z", "game_id": "g", "home_team": "h", "away_team": "a", "source_url": "u"}

    def ok(sport, kind, **kw):
        return sn.validate_rows(sport, kind, json.dumps({**base, **kw}).encode()) == []
    assert ok("nba", "lineups", status="Out") and not ok("nba", "lineups", status="Questionable")
    nfl = dict(team="KC", player="p", position="WR")
    assert ok("nfl", "practice", **nfl, injury="knee", practice_status="DNP", game_status=None, posted_at_utc=None)
    assert ok("nfl", "roles", **nfl, depth_rank=1, role_change=None) and not ok("nfl", "roles", **nfl)
    # a list not posted yet is a null key, never a missing one
    assert ok("nfl", "inactives", announced_at_utc=None, home_inactives=["x"], away_inactives=None, status="not_posted")
    assert not ok("nfl", "inactives", announced_at_utc=None, home_inactives=["x"], status="not_posted")


def test_sw12_goalie_id_must_be_the_one_the_reader_joins_on():
    from prediction_market_bot.archive_intake import snapshots as sn
    from prediction_market_bot.decision_trees.filters.nhl_depth import _same_game
    row = {"snapshot_at_utc": "2026-12-23T23:30:00Z", "home_team": "New York Rangers", "away_team": "New Jersey Devils", "source_url": "u",
           "home_goalie": "a", "away_goalie": "b", "home_confirmed": True, "away_confirmed": False}
    good, wrong = "NYR-NJD-2026-12-23", "2026-12-23_New-Jersey-Devils-at-New-York-Rangers"
    assert _same_game(good, "NJDNYR") and not _same_game(wrong, "NJDNYR")
    assert sn.validate_rows("nhl", "goalies", json.dumps({**row, "game_id": good}).encode()) == []
    assert sn.validate_rows("nhl", "goalies", json.dumps({**row, "game_id": wrong}).encode())


def test_sw12_v2_is_stored_under_the_plain_day_name(tmp_path):
    from datetime import datetime, timezone
    from scripts.muse_snapshot_vendor import live_refresh
    body = json.dumps({"snapshot_at_utc": "2026-12-19T23:27:00Z", "game_id": "g", "status": "out"}).encode()

    def fetch(path, raw=False):
        if "HEARTBEAT" in path:
            return b""
        if raw:
            assert "-v2" in path
            return body
        return json.dumps([{"name": n, "type": "file", "path": n, "size": len(body), "sha": "x"}
                           for n in ("lineups-2026-12-19.jsonl", "lineups-2026-12-19-v2.jsonl")]).encode()
    r = live_refresh(["nba:lineups"], tmp_path, datetime(2026, 12, 23, tzinfo=timezone.utc), head="a" * 40, fetch=fetch)
    assert r["refused"] == [] and [f.name for f in (tmp_path / "nba").glob("*.jsonl")] == ["lineups-2026-12-19.jsonl"]


def test_sw12_player_rows_reach_the_nba_lineup_reader_for_every_team():
    from datetime import datetime
    from prediction_market_bot.archive_intake.nba_refs import TEAM_CODE
    from prediction_market_bot.nba_engine import availability as AV
    names = sorted(TEAM_CODE)
    as_of = datetime.fromisoformat("2026-12-24T00:00:00+00:00")
    for a, h in zip(names, names[1:] + names[:1]):
        if TEAM_CODE[a] == TEAM_CODE[h]:
            continue  # two spellings of one team
        base = {"snapshot_at_utc": "2026-12-23T23:45:00Z", "game_id": f"2026-12-23_{a}-at-{h}".replace(" ", "-"), "away_team": a, "home_team": h}
        rows = [{**base, "team": TEAM_CODE[a], "player": "A One", "status": "confirmed"}, {**base, "team": TEAM_CODE[h], "player": "H One", "status": "projected"},
                {**base, "team": TEAM_CODE[h], "player": "H Two", "status": "Out"}]
        s = AV.game_snapshot(AV.games_from_player_rows(rows, "2026-12-23"), TEAM_CODE[a], TEAM_CODE[h], "2026-12-23", as_of)
        assert s, (a, h)
        assert AV.statuses(s, "away", as_of) == {"A One": "confirmed"} and AV.statuses(s, "home", as_of) == {"H One": "projected", "H Two": "out"}
