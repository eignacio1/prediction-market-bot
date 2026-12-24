"""W176.4: the props context loader and its two writer hooks. Context is logged only and never costs a row."""
from __future__ import annotations

import json

import pytest

from prediction_market_bot.decision_trees import props_context_data as D
from prediction_market_bot.decision_trees.logging_switches import LOGGING_KEYS

from . import test_w160_1_board_challenger as B

NOW = "2026-12-23T23:00:00Z"
TICKER = "KXNBAPTS-26DEC23ORLBOS-BOSPPRITCHARD11-15"


def test_off_by_default_and_classified(monkeypatch):
    monkeypatch.delenv(D.SWITCH, raising=False)
    assert D.context_fn() is None and D.SWITCH in LOGGING_KEYS


FULL = ["minutes", "fieldGoalsMade-fieldGoalsAttempted", "points", "rebounds", "assists",
        "threePointFieldGoalsMade-threePointFieldGoalsAttempted", "freeThrowsMade-freeThrowsAttempted", "turnovers"]
SQUADS = {"BOS": ["Jayson Star", "Payton Pritchard", "Al Big", "Sam Wing", "Luke Bench", "Derrick Guard", "Neemy Center"],
          "ORL": ["Paolo One", "Franz Two", "Wendell Three", "Jalen Four", "Cole Five", "Anthony Six", "Moe Seven"]}
MINS = [36, 30, 30, 30, 36, 39, 39]
SHOTS = [24, 14, 10, 10, 9, 9, 9]


def _store(root, keys, star_sits_tonight=True):
    games = {}
    for n in range(8):
        players = []
        for code, names in SQUADS.items():
            ath = [{"athlete": {"displayName": nm}, "didNotPlay": False,
                    "stats": [str(m), f"{a // 2}-{a}", str(a + 4), "5", "4", "2-6", "3-4", "2"][:len(keys)]}
                   for nm, m, a in zip(names, MINS, SHOTS)]
            players.append({"team": {"abbreviation": code}, "statistics": [{"keys": keys, "athletes": ath}]})
        games[f"g{n}"] = {"date": f"2026-12-{n + 1:02d}", "box": {"players": players}, "hdr": ["BOS:home:110", "ORL:away:100"]}
    d = root / "data" / "raw" / "nba_props"
    d.mkdir(parents=True)
    (d / "box.json").write_text(json.dumps(games))
    (d / "tips.json").write_text(json.dumps({"2026-12-23|BOS|ORL": "2026-12-24T00:00:00Z"}))
    live = root / "qualitative_data" / "archive_vendor" / "snapshots" / "live" / "nba"
    live.mkdir(parents=True)
    rows = [{"player": nm, "team": "Boston Celtics", "status": "out" if nm == "Jayson Star" else "available",
             "report_at_utc": "2026-12-23T18:00:00Z"} for nm in SQUADS["BOS"][:3]]
    (live / "injuries-2026-12-23.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


@pytest.mark.parametrize("keys,basis", [(FULL, "full"), (FULL[:6], "shots")])
def test_who_is_out_and_the_expected_change(tmp_path, keys, basis):
    _store(tmp_path, keys)
    out = D.context_fn(tmp_path, force=True)(TICKER, NOW)
    assert out["out"] == ["Jayson Star"] and out["mate_out"] == "key_out" and out["usg_basis"] == basis
    assert out["role"] != "unknown" and out["minutes_role"] == "starter"
    assert out["vacated_points"] == 28.0 and out["table_shift"] > 0
    assert out["star_out"] and out["arm"] == "NO_BET" and out["candidate_arms"]["model"] == "yes"


def test_a_cached_official_report_inside_four_hours_of_tip_is_read(tmp_path):
    _store(tmp_path, FULL)
    cache = tmp_path / "data" / "raw" / "nba_injury"
    cache.mkdir(parents=True)
    (cache / "inj_2026-12-23_1730.json").write_text(json.dumps({"sam wing": "Out"}))  # 17:30 ET; tip is 19:00 ET
    out = D.context_fn(tmp_path, force=True)(TICKER, "2026-12-23T22:45:00Z")
    assert "Sam Wing" in out["out"]
    early = D.context_fn(tmp_path, force=True)(TICKER, "2026-12-23T22:00:00Z")  # 17:00 ET: not yet published
    assert "Sam Wing" not in (early["out"] or [])


def test_news_after_the_decision_is_not_used(tmp_path):
    _store(tmp_path, FULL)
    out = D.context_fn(tmp_path, force=True)(TICKER, "2026-12-23T17:00:00Z")
    assert out["out"] is None and out["why"]["mate_out"] == "team_not_in_report_or_lineups"


def test_no_store_is_a_value_not_an_exception(tmp_path):
    assert D.context_fn(tmp_path, force=True)(TICKER, NOW) == {"error": "no_nba_box_store"}


def test_not_a_player_prop_is_none(tmp_path):
    fn = D.context_fn(tmp_path, force=True)
    assert fn("KXNBATOTAL-26DEC23ORLBOS-222", NOW) is None and fn("nonsense", NOW) is None


def test_board_challenger_logs_context_on_player_rows_and_never_drops_a_row():
    rows = [B._row(f"KXNBATOTAL-{B.EV_SUF}-222"), B._row(f"KXNBAPTS-{B.EV_SUF}-BKNXPLAYER1-20", mt="NBA_PLAYER_POINTS")]
    out, _ = B._run(rows, B._draws(), force=True, context_fn=lambda t, now: {"out": []})
    assert [r["context"] for r in out] == [None, {"out": []}]

    def boom(t, now):
        raise RuntimeError("x")

    out, _ = B._run(rows, B._draws(), force=True, context_fn=boom)
    assert len(out) == 2 and out[1]["context"] == {"error": "RuntimeError"} and "error" not in out[1]
