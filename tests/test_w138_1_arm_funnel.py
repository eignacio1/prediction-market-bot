"""W138.1: the evidence-rate funnel reader (scripts/arm_funnel_read.py). Fixtures only; nothing touches a venue."""
import gzip
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import arm_funnel_read as af  # noqa: E402

EP = af.EPOCH


def row(ev, ts, tk, arm, sport="NBA", **kw):
    return {"event": ev, "ts": ts, "ticker": tk, "event_ticker": "-".join(tk.split("-")[:2]), "arm": arm, "sport": sport, **kw}


def test_game_key_and_date():
    assert af.game_key("KXNBASPREAD-26NOV12LALBOS-LAL5") == "26NOV12LALBOS"
    assert af.game_key("KXNBAGAME-26NOV12LALBOS") == "26NOV12LALBOS"
    assert af.game_date("26NOV12LALBOS") == datetime(2026, 11, 12, tzinfo=timezone.utc)
    assert af.game_date("NOGAME") is None
    assert af.week_of("26NOV06X", None) == 0 and af.week_of("26NOV13X", None) == 1 and af.week_of("26NOV12X", None) == 0


def test_reason_class_longest_prefix_and_unknown():
    assert af.reason_class("size_zero:cap binds, stake 0: day")[0] == "b"
    assert af.reason_class("size_zero:cap binds, stake 0: event,day")[0] == "b"
    assert af.reason_class("size_zero:something else")[0] == "?"
    assert af.reason_class("no_bet")[0] == "a"
    assert af.reason_class("hypothesis closed (EXP-W110.5 NFL per-leaf, parked for R&D)")[0] == "a"
    assert af.reason_class("a brand new reason")[0] == "x"


def test_funnel_counts_games_once_and_pre_epoch_dropped():
    t = "2026-11-10T12:00:00Z"
    rows = [
        row("arm_order", t, "KXNBASPREAD-26NOV12LALBOS-LAL5", "FADE", ok=True, book_caps="raised"),
        row("arm_order", t, "KXNBASPREAD-26NOV12LALBOS-LAL5", "FADE", ok=True, book_caps="raised"),   # same game: one game
        row("arm_order", t, "KXNBASPREAD-26NOV12LALBOS-BOS3", "FADE", ok=False),                       # refused
        row("arm_skip", t, "KXNBATOTAL-26NOV12LALBOS-220", "RIDE", reason="size_zero:cap binds, stake 0: day"),
        row("arm_skip", t, "KXNBATOTAL-26NOV12LALBOS-221", "NO_BET", reason="no_bet"),
        row("arm_skip", t, "KXNFLSPREAD-26NOV15AAABBB-A3", "NO_BET", sport="NFL", arm_pre_nfl_rule="RIDE",
            reason="hypothesis closed (EXP-W110.5 NFL per-leaf, parked for R&D)"),
        row("arm_skip", "2026-11-01T00:00:00Z", "KXNBATOTAL-26OCT31XXXYYY-1", "RIDE", reason="no_bet"),   # before the epoch
        {"event": "shadow_skip", "ts": t},                                                              # not an arm event
    ]
    fl = af.funnel_from_log(iter(rows))
    c = fl["cells"]
    fade = c[("NBA", "spread", "FADE")]
    assert fade["sent"] == 2 and len(fade["sent_games"]) == 1 and fade["refused"] == 1 and fade["profiles"]["raised"] == 2
    assert c[("NBA", "total", "RIDE")]["skip"]["size_zero:cap binds, stake 0: day"] == 1
    assert c[("NBA", "total", "RIDE")]["routed_rows"] == 1
    assert ("NBA", "total", "NO_BET") in c and c[("NBA", "total", "NO_BET")]["routed_rows"] == 0
    nfl = c[("NFL", "spread", "RIDE")]                      # the withheld NFL row counts as routed to the arm it had
    assert nfl["routed_rows"] == 1 and nfl["sent"] == 0
    assert fl["other_events"] == 1 and fl["rows_read"] == 8
    assert ("NBA", "total", "RIDE") in c and sum(v["rows"] for v in c.values()) == 6


def test_slate_reads_plain_and_gz_and_skips_old_games(tmp_path):
    day = tmp_path / "prices_2026-11-10.jsonl"
    day.write_text("\n".join(json.dumps(x) for x in [
        {"ticker": "KXNBASPREAD-26NOV12LALBOS-LAL5", "series_ticker": "KXNBASPREAD"},
        {"ticker": "KXNBASPREAD-26NOV12LALBOS-BOS3", "series_ticker": "KXNBASPREAD"},
        {"ticker": "KXNBASPREAD-26NOV13NYKMIA-NYK2", "series_ticker": "KXNBASPREAD"},
        {"ticker": "KXNBASPREAD-26OCT30OLDGME-X", "series_ticker": "KXNBASPREAD"},      # game before the epoch day
        {"ticker": "KXNBAWIN-FUTURE", "series_ticker": "KXNBAWIN"}]) + "\n")
    with gzip.open(str(tmp_path / "prices_2026-11-11.jsonl.gz"), "wt") as fh:
        fh.write(json.dumps({"ticker": "KXNHLTOTAL-26NOV14BOSNYR-5", "series_ticker": "KXNHLTOTAL"}) + "\n")
    s = af.slate_from_archive(tmp_path, EP, datetime(2026, 11, 20, tzinfo=timezone.utc))
    assert len(s["games"][("NBA", "spread")]) == 2 and len(s["games"][("NHL", "total")]) == 1
    assert s["days_read"] == 2 and sum(s["undated_rows"].values()) == 1


def test_fills_by_cell_games_and_unresolved():
    recs = [{"ticker": "KXNBASPREAD-26NOV12LALBOS-LAL5", "sport": "NBA", "arm": "FADE", "filled": True, "won": True},
            {"ticker": "KXNBASPREAD-26NOV12LALBOS-BOS3", "sport": "NBA", "arm": "FADE", "filled": True, "won": None},
            {"ticker": "KXNBASPREAD-26NOV13NYKMIA-NYK2", "sport": "NBA", "arm": "FADE", "filled": False, "won": True},
            {"ticker": "KXNBASPREAD-26NOV13NYKMIA-NYK3", "sport": "NBA", "arm": "FADE", "unresolved": True}]
    f = af.fills_by_cell(recs)[("NBA", "spread", "FADE")]
    assert (f["placed"], f["unresolved"], f["filled"], f["settled"]) == (4, 1, 2, 1)
    assert len(f["filled_games"]) == 1 and len(f["settled_games"]) == 1


def test_build_and_render_end_to_end(tmp_path):
    t = "2026-11-10T12:00:00Z"
    rows = [row("arm_order", t, "KXNBASPREAD-26NOV12LALBOS-LAL5", "FADE", ok=True, book_caps="base"),
            row("arm_skip", t, "KXNBATOTAL-26NOV12LALBOS-221", "NO_BET", reason="no_bet")]
    rep = af.build(iter(rows), None, af.slate_from_archive(tmp_path, EP, datetime(2026, 11, 12, tzinfo=timezone.utc)),
                   datetime(2026, 12, 3, tzinfo=timezone.utc), "raised")
    assert rep["profile_on_rows"] == {"base": 1, "none": 1} and rep["env_arm_book_caps"] == "raised"
    assert rep["skips_by_class"]["a"]["rows"] == 1 and rep["sent_games_per_week"]["NBA/spread/FADE"] == {0: 1}
    assert "CAPS PROFILE" in af.render(rep) and len(json.dumps(rep, default=str)) < 58000


def test_box_task_registered_read_only():
    import box_tasks
    cmd = box_tasks.TASKS["arm_funnel_read"]
    assert "scripts/arm_funnel_read.py" in cmd and "install" not in cmd and ">>" not in cmd


def test_game_partition_and_matrices():
    t = "2026-11-10T12:00:00Z"
    rows = [row("arm_order", t, "KXNBASPREAD-26NOV12AAABBB-A1", "FADE", ok=True),
            row("arm_skip", t, "KXNBASPREAD-26NOV12CCCDDD-C1", "RIDE", reason="size_zero:cap binds, stake 0: day", book_caps="base"),
            row("arm_skip", t, "KXNBASPREAD-26NOV12CCCDDD-C2", "RIDE", reason="size_zero:cap binds, stake 0: day", book_caps="base"),
            row("arm_skip", t, "KXNBASPREAD-26NOV12EEEFFF-E1", "ERROR", reason="unrouted"),
            row("arm_skip", t, "KXNBASPREAD-26NOV12GGGHHH-G1", "NO_BET", reason="no_bet")]
    fl = af.funnel_from_log(iter(rows))
    p = af.game_partition(fl["games"], {"games": {("NBA", "spread"): {"a", "b", "c", "d", "e", "f"}}})["NBA/spread"]
    assert (p["slate"], p["seen"], p["sent"], p["routed_not_sent"], p["unrouted_only"], p["no_bet_only"]) == (6, 4, 1, 1, 1, 1)
    assert p["routed_not_sent_by_reason"] == {"size_zero:cap binds, stake 0: day": 1}
    m = af._matrix(fl["skip_week"])
    assert m["size_zero:cap binds, stake 0: day"] == {"0": 2}
    assert af._matrix(fl["skip_profile"])["size_zero:cap binds, stake 0: day"] == {"base": 2}
    fg = af.fill_games([{"ticker": "KXNBASPREAD-26NOV12AAABBB-A1", "sport": "NBA", "filled": True, "won": True}])
    assert fg["NBA/spread"] == {"placed": 1, "filled": 1, "settled": 1}
