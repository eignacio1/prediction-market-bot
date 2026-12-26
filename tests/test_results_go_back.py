"""W183.4: settled rows come back as lessons. Made-up rows only; no network."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "12_EXPLORATORY" / "results_back_183"))
sys.path.insert(0, str(ROOT / "scripts"))

import attribution as A  # noqa: E402
import results_back as J  # noqa: E402
from prediction_market_bot.decision_trees.one_machine import check_lesson, load_lessons  # noqa: E402

TEAMS = ("BOSWAS", "LALGSW", "NYKMIA", "DENPHX")


def row(tk, p, y, teams="BOSWAS", day=20, kind="total", line=220.0, side=None, ts="T18", band="T1", bid=0.49, ask=0.51, **kw):
    stamp = {"tip_utc": f"2026-12-{day}T23:00:00Z", "mean_margin_total": "3.0 / 220.0", "means": "v4_pam", "engine_params": "v4 sha abcdef12"}
    return {"ticker": tk, "ts": f"2026-12-{day}{ts}:00:00Z", "sport": "nba", "game_key": f"nba:26DEC{day}{teams}", "family": "KXNBATOTAL", "band": band,
            "leg": {"kind": kind, "line": line, "side": side}, "outcome": y, "yes_bid": bid, "yes_ask": ask, "engine_p": p,
            "draws": {"model_id": "v4", "inputs_stamp": stamp}, **kw}


def slate(n_games=4, p=0.7, y=0, days=(20, 21, 22)):
    return [row(f"KXNBATOTAL-26DEC{d}{t}-221", p, y, teams=t, day=d, line=221.0) for d in days for t in TEAMS[:n_games]]


def test_first_pre_start_row_is_judged_and_late_move_read():
    a, b = row("T1", 0.6, 1), row("T1", 0.6, 1, ts="T22", bid=0.69, ask=0.71)
    after = row("T1", 0.9, 1, ts="T23", bid=0.99, ask=1.0)
    judged, n = A.select([b, a, after])
    assert [r["ts"] for r in judged] == [a["ts"]] and n["not_pre_start"] == 1
    rec = A.split(judged[0])
    assert abs(rec["late_move"] - 0.2) < 1e-9 and rec["link"] == "information"


def test_sealed_rows_never_enter_and_dual_is_not_read():
    judged, n = A.select([row("T1", 0.6, 1, dual={"arm": "x"})], sealed=lambda r: False)
    assert "dual" not in judged[0]
    assert A.select([row("T1", 0.6, 1)], sealed=lambda r: True) == ([], {"sealed": 1, "judged": 0})


def test_links():
    dnp = row("P1", 0.6, 0.45, kind="player")
    assert A.split(dnp)["link"] == "information" and A.split(dnp)["did_not_play"] == 1.0
    assert A.split(row("G1", 0.6, 1), final=(3, 250))["link"] == "information+game"      # total missed by 30
    assert A.split(row("G2", 0.8, 0), final=(3, 221))["link"] == "price"                 # farther from the result than the mid
    got = A.split(row("G3", 0.4, 0), final=(3, 219))
    assert got["link"] == "unexplained" and got["choice"] == "not read" and got["fill"] == "not read"
    armed = row("G4", 0.6, 1, arm="ride", candidate_arms={"ride": {"side": "YES", "price": 0.51}})
    assert A.split(armed)["choice"] == "net +0.4700"


def test_price_version_has_model_and_switches_not_values():
    v = A.price_version(row("T1", 0.6, 1))
    assert v == "engine+v4+abcdef1+v4_pam"


def test_lessons_are_clean_clustered_and_read_by_a_cell(tmp_path):
    rows = slate() + [row(f"KXNBATOTAL-26DEC{d}{t}-231", 0.7, 0, teams=t, day=d, line=231.0) for d in (20, 21, 22) for t in TEAMS]
    res = J.analyse(rows, {})
    game = res["lessons"]["game"]
    assert game and all(not check_lesson(r) for f in res["lessons"].values() for r in f)
    top = [r for r in game if r["market"] == "*" and r["name"].startswith("price_error:")][0]
    assert top["games"] == 12 and abs(top["value"] + 0.7) < 1e-9 and top["se"] >= 0.13   # two strikes are one game
    got = A.correct(0.7, game, "nba", "KXNBASPREAD", "T1", "engine+v4+abcdef1+v4_pam")   # a market with none of its own
    assert got["from"] == ("nba", "*", "*") and got["p"] == 0.005
    assert res["moves"] and res["example"]["after"] < res["example"]["before"]
    assert J.write(res["lessons"], tmp_path) == len(load_lessons(tmp_path))
    printed = "\n".join(J.compact(res["lessons"]))
    assert J.from_result("noise\n" + printed) == res["lessons"]


def test_an_empty_answer_wipes_nothing_and_one_game_is_no_lesson(tmp_path):
    (tmp_path / "game.jsonl").write_text("kept\n")
    res = J.analyse([row("T1", 0.6, 1)], {})
    assert res["lessons"] == {"game": [], "information": []} and J.write(res["lessons"], tmp_path) == 0
    assert (tmp_path / "game.jsonl").read_text() == "kept\n"


def test_truth_check_against_final_scores_refuses_a_sport_that_differs():
    tk = "KXNBATOTAL-26DEC20BOSWAS-221"
    finals = {"nba:26DEC20BOSWAS": (3, 230)}
    assert A.truth_check({tk: 1}, finals)["nba"] == {"checked": 1, "differ": 0, "examples": []}
    assert A.truth_check({tk: 0}, finals)["nba"]["differ"] == 1
    assert A.kalshi_from_final("KXNBAGAME-26DEC20BOSWAS-BOS", 3, 230) == 0 and A.kalshi_from_final("KXNBASPREAD-26DEC20BOSWAS-WAS3", 3, 230) == 1
    res = J.analyse(slate(y=0, days=(20, 21)), {f"nba:26DEC{d}{t}": (3, 300) for d in (20, 21) for t in TEAMS})
    assert res["sports_refused"] == ["nba"] and res["lessons"] == {"game": [], "information": []}


def test_the_job_alarms_when_it_wrote_nothing(tmp_path, monkeypatch, capsys):
    import board_ledger_settle as S
    monkeypatch.setattr(S, "rows_of", lambda p: iter(()))
    monkeypatch.setattr(S, "counts", lambda p: {})
    rc = J.main(["--no-settle", "--out", str(tmp_path), "--box", str(tmp_path / "none.json"), "--nhl", str(tmp_path)])
    assert rc == 1 and "ALARM: wrote no lesson" in capsys.readouterr().out
    assert json.loads((tmp_path / "runs.jsonl").read_text())["lessons"] == 0


def test_the_installer_adds_one_line_refuses_without_memory_and_undoes_itself():
    sys.path.insert(0, str(ROOT / "scripts"))
    import box_tasks
    import results_back_install as I
    assert {"results_back_run", "results_back_install", "results_back_readback", "results_back_uninstall"} <= set(box_tasks.TASKS)
    cron = {"t": "0 1 * * * echo a\n"}
    rd, wr = (lambda: cron["t"]), (lambda t: cron.__setitem__("t", t))
    reg = [{"key": I.OWN_KEY, "kind": "cron", "status": "paused", "peak_mb": "200", "peak_source": "test"}]
    ev = lambda low: (lambda: {"budget": "GREEN", "red": [], "items": [], "memory": {"min_available_7d_mb": low}})
    I.install(live_fn=ev(300.0), read=rd, write=wr, backup=lambda c: "b", reg=reg)
    assert cron["t"] == "0 1 * * * echo a\n"
    assert I.install(live_fn=ev(600.0), read=rd, write=wr, backup=lambda c: "b", reg=reg) == 0
    assert I.wanted_line() in cron["t"].splitlines() and "MemoryMax=250M" in I.wanted_line()
    assert I.uninstall(read=rd, write=wr, backup=lambda c: "b") == 0 and cron["t"] == "0 1 * * * echo a\n"


def test_weekly_look_is_read_back_as_lessons_and_one_line(tmp_path):
    import json
    from prediction_market_bot.decision_trees.evidence import weekly as W
    from prediction_market_bot.decision_trees.one_machine import check_lesson
    def rep(cut, rows, armed):
        return {"cut_utc": cut, "rows_loaded": rows, "earned": [], "lost": [],
                "series": {"NBA|board": {"leaves_with_arm": armed, "games_total": 30}, "NHL|v1": {"leaves_with_arm": 0, "games_total": 0}}}
    (tmp_path / "2026-12-15.json").write_text(json.dumps(rep("2026-12-15T10:00:00Z", 10, 3)))
    line = W.read_back(rep("2026-12-22T10:00:00Z", 14, 2), str(tmp_path))
    assert "rows loaded 14 (+4)" in line and "arm 2 (-1)" in line and "net" not in line
    rows = [json.loads(x) for x in (tmp_path / "lessons.jsonl").read_text().splitlines()]
    assert [(r["sport"], r["name"], r["value"]) for r in rows] == [("NBA", "evidence_leaves_with_arm:board", 2)]
    assert not check_lesson(rows[0])


def test_the_job_reads_the_row_counts_in_the_shape_the_settler_returns(tmp_path):
    from scripts import board_ledger_settle as S
    ledger = tmp_path / "BOARD.jsonl"
    ledger.write_text("")
    total = S.counts(ledger)["total"]
    assert all(isinstance(v, int) for v in total.values())
    src = open("scripts/results_back.py", encoding="utf-8").read()
    assert 'S.counts(ledger)["total"]' in src
