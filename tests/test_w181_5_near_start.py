"""W181.5: the near-start board run. Draws are synthetic; the quote pass is faked; the challenger steps are the real subprocesses."""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from prediction_market_bot.board_draws import store
from prediction_market_bot.board_draws.contract import GameDraws

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import run_board_near_start as N  # noqa: E402

A, B = "26DEC23CHAORL", "26DEC23CHIMIA"
NOW = datetime(2026, 12, 23, 19, 0, tzinfo=timezone.utc)


def _draws(root, event, tip, sport="nba", as_of="2026-12-23T14:40:00Z"):
    r = np.random.default_rng(3)
    z = r.standard_normal(4000)
    store.save(str(root), GameDraws(np.rint(112 + 11 * z + 9 * r.standard_normal(4000)), np.rint(110 + 11 * z + 9 * r.standard_normal(4000)),
                                    {}, None, 3, "t", sport, event, as_of, {"tip_utc": tip}))


def _quote_row(ticker, mid, at):
    return {"run_ts": at, "series_ticker": ticker.split("-")[0], "ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0], "status": "active",
            "yes_bid": f"{mid - 0.01:.4f}", "yes_ask": f"{mid + 0.01:.4f}", "yes_mid": mid, "half_spread": 0.01, "volume": "10.00"}


class Runner:
    """``subprocess.run`` with the quote pass answered from a price table; every other step is run for real."""

    def __init__(self, events, mid=0.55, fail_quotes=False):
        self.events, self.mid, self.fail_quotes, self.now, self.steps = events, mid, fail_quotes, NOW, []

    def __call__(self, cmd, **kw):
        if cmd[0] == "systemd-run":                       # the server's memory cap; CI and this container have the program but no systemd behind it
            cmd = cmd[cmd.index("MemorySwapMax=0") + 1:]
        script = next((c for c in cmd if str(c).endswith(".py") and "run_board_engines" not in str(c)), "")
        self.steps.append(Path(script).name)
        if not script.endswith("archive_market_prices.py"):
            return subprocess.run(cmd, **kw)
        if self.fail_quotes:
            return subprocess.CompletedProcess(cmd, 2, "", "no markets")
        out = Path(cmd[cmd.index("--out") + 1])
        out.mkdir(parents=True, exist_ok=True)
        at = N.stamp(self.now)
        rows = [_quote_row(f"KXNBATOTAL-{e}-{line}", self.mid, at) for e in self.events for line in (219, 225)]
        (out / f"prices_{at[:10]}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        return subprocess.CompletedProcess(cmd, 0, '{"event": "BOARD_QUOTES"}\n', "")


def _run(tmp, runner, now, free=None):
    runner.now = now
    return N.main(["--sports", "nba", "--draws-root", str(tmp / "d"), "--state-root", str(tmp / "s"), "--ledger", str(tmp / "ledger.jsonl"),
                   "--log", str(tmp / "runs.jsonl"), "--now", N.stamp(now)], runner=runner, available=lambda: free)


def _lines(path):
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def test_meta_reads_without_numpy_and_matches_the_store(tmp_path):
    _draws(tmp_path, A, "2026-12-24T00:00:00Z")
    assert N.draws_meta(tmp_path / "nba" / f"{A}.npz")["inputs_stamp"] == store.load(str(tmp_path), f"nba:{A}").inputs_stamp
    code = f"import sys; sys.path[:0]=['scripts','src']; import run_board_near_start as N, run_nba_late_reprice; " \
           f"N.look('nba', {str(tmp_path)!r}, {str(tmp_path / 's')!r}, N.parse_ts('2026-12-23T19:00:00Z')); print('numpy' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT).stdout.strip() == "False"


def test_two_looks_give_a_row_per_band_and_the_move(tmp_path):
    _draws(tmp_path / "d", A, "2026-12-24T00:00:00Z")
    r = Runner([A])
    assert _run(tmp_path, r, NOW) == 0                         # 300 minutes out: T2
    first = _lines(tmp_path / "ledger.jsonl")
    assert {x["ticker"] for x in first} == {f"KXNBATOTAL-{A}-219", f"KXNBATOTAL-{A}-225"}
    assert all(x["band"] == "T2" and x["orders"] is False and x["kelly_fraction"] == 0 and x["near"]["move"] is None for x in first)
    assert first[0]["near"]["news"] == "NEWS_UNKNOWN" and first[0]["near"]["news_detail"] == "no_inputs_record"
    assert first[0]["near"]["draws_age_min"] == 260
    n = len(r.steps)
    _run(tmp_path, r, NOW + timedelta(minutes=10))             # already has its T2 row: nothing starts
    assert len(r.steps) == n and len(_lines(tmp_path / "ledger.jsonl")) == 2
    r.mid = 0.60
    _run(tmp_path, r, datetime(2026, 12, 23, 23, 20, tzinfo=timezone.utc))      # 40 minutes out: T3
    later = _lines(tmp_path / "ledger.jsonl")[2:]
    assert [x["band"] for x in later] == ["T3", "T3"]
    assert later[0]["near"]["move"] == {"from": 0.55, "to": 0.6, "minutes": 260, "spread": 0.02, "from_spread": 0.02}
    state = json.loads((tmp_path / "s" / "nba" / f"{A}.json").read_text())
    assert set(state["done"]) == {"T2", "T3"} and state["missed"] == {}


def test_full_machine_starts_nothing_and_leaves_the_reason(tmp_path):
    _draws(tmp_path / "d", A, "2026-12-24T00:00:00Z")
    r = Runner([A])
    _run(tmp_path, r, NOW, free=279)
    assert r.steps == [] and not (tmp_path / "ledger.jsonl").exists()
    assert [x["status"] for x in _lines(tmp_path / "runs.jsonl")] == ["failed:no_memory_room"]
    _run(tmp_path, r, NOW + timedelta(minutes=70), free=279)   # 230 minutes out: the T2 window has closed
    assert json.loads((tmp_path / "s" / "nba" / f"{A}.json").read_text())["missed"] == {"T2": "no_memory_room"}


def test_a_torn_file_is_that_game_only_and_a_failed_pass_writes_no_row(tmp_path):
    _draws(tmp_path / "d", A, "2026-12-24T00:00:00Z")
    _draws(tmp_path / "d", B, "2026-12-24T00:00:00Z")
    bad = Runner([A, B], fail_quotes=True)
    _run(tmp_path, bad, NOW)
    assert not (tmp_path / "ledger.jsonl").exists()
    (tmp_path / "d" / "nba" / f"{B}.npz").write_bytes(b"not a zip")
    _run(tmp_path, Runner([A, B]), NOW + timedelta(minutes=10))
    assert {x["event"].rsplit("-", 1)[-1] for x in _lines(tmp_path / "ledger.jsonl")} == {A}
    state = json.loads((tmp_path / "s" / "nba" / f"{B}.json").read_text())
    assert state["done"] == {} and state["last_fail"] == {"T2": "draws_unreadable:BadZipFile"}


def test_a_game_that_lost_its_file_keeps_a_written_reason(tmp_path):
    _draws(tmp_path / "d", A, "2026-12-24T00:00:00Z")
    r = Runner([A])
    _run(tmp_path, r, NOW)
    (tmp_path / "d" / "nba" / f"{A}.npz").unlink()
    _run(tmp_path, r, datetime(2026, 12, 23, 23, 20, tzinfo=timezone.utc))
    _run(tmp_path, r, datetime(2026, 12, 23, 23, 50, tzinfo=timezone.utc))
    assert json.loads((tmp_path / "s" / "nba" / f"{A}.json").read_text())["missed"] == {"T3": "draws_missing"}


def _news(tmp, kind, rows):
    (tmp / f"{kind}-2026-12-23.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_news_is_never_none_without_a_recent_read(tmp_path):
    now = N.parse_ts("2026-12-23T23:30:00Z")
    base = {"game_id": "NJD-NYR-2026-12-23", "home_goalie": "a", "away_goalie": "b", "home_status": "expected", "away_status": "expected"}
    ev = "26DEC23NYRNJ"
    since = lambda: N.news_since("nhl", ev, "2026-12-23T14:40:00Z", now, tmp_path)[0]  # noqa: E731
    assert N.news_since("nhl", ev, "2026-12-23T14:40:00Z", now, None) == ("NEWS_UNKNOWN", "feed_off")
    assert since() == "NEWS_UNKNOWN"                                                          # nothing captured
    _news(tmp_path, "goalies", [dict(base, snapshot_at_utc="2026-12-23T14:00:00Z")])
    assert since() == "NEWS_UNKNOWN"                                                          # only before the draws
    _news(tmp_path, "goalies", [dict(base, snapshot_at_utc="2026-12-23T14:00:00Z"), dict(base, snapshot_at_utc="2026-12-23T23:00:00Z")])
    assert since() == "NONE_SINCE_DRAWS"
    _news(tmp_path, "goalies", [dict(base, snapshot_at_utc="2026-12-23T14:00:00Z"),
                                dict(base, home_goalie="c", snapshot_at_utc="2026-12-23T23:00:00Z")])
    assert since() == "STALE_NEWS"
    nfl = {"game_id": "LAR@JAX 2026-12-23 20:15", "home_inactives": ["x"], "away_inactives": [], "snapshot_at_utc": "2026-12-23T23:00:00Z"}
    _news(tmp_path, "inactives", [nfl])
    assert N.news_since("nfl", "26DEC23LAJAC", "2026-12-23T14:40:00Z", now, tmp_path)[0] == "STALE_NEWS"   # inactives posted after the draws


def test_morning_quotes_are_written_only_with_the_switch_and_rows_are_untouched(tmp_path):
    import run_board_engines as E
    ledger = tmp_path / "ledger.jsonl"
    row = {"game_key": f"nba:{A}", "ticker": f"KXNBATOTAL-{A}-219", "yes_bid": 0.5, "yes_ask": 0.52, "ts": "2026-12-23T14:40:00Z",
           "draws": {"inputs_stamp": {"tip_utc": "2026-12-24T00:00:00Z"}}}
    ledger.write_text(json.dumps({"game_key": "nba:OLD", "ticker": "x"}) + "\n")
    offset = ledger.stat().st_size
    ledger.write_text(ledger.read_text() + json.dumps(row) + "\n")
    before = ledger.read_bytes()
    assert N.save_quotes(str(ledger), offset, tmp_path / "s") == 1 and ledger.read_bytes() == before
    st = json.loads((tmp_path / "s" / "nba" / f"{A}.json").read_text())
    assert st["quotes"][row["ticker"]] == {"mid": 0.51, "spread": 0.02, "at": "2026-12-23T14:40:00Z"} and st["tip_utc"] == "2026-12-24T00:00:00Z"
    assert E.step_env({}).get(E.GAME_QUOTES_SWITCH) is None      # default OFF


def test_nba_news_comes_from_the_late_reprice(tmp_path):
    (tmp_path / "nba").mkdir()
    (tmp_path / "nba" / f"{A}.inputs.json").write_text("{}")
    a = type("Args", (), {"draws_root": str(tmp_path)})
    games = [{"game": f"nba:{A}", "status": "repriced"}, {"game": f"nba:{B}", "status": "no_change"}]
    run = lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, json.dumps({"event": "BOARD_NBA_LATE_PRICE", "games": games}) + "\n", "")  # noqa: E731
    due = {A: {}, B: {}, "26DEC23DENLAL": {}}
    got = {e: s for e, (s, _) in N.nba_news(due, a, {"PM_NBA_WHO_PLAYS": "on"}, lambda r: None, run).items()}
    assert got == {A: "REPRICED", B: "NONE_SINCE_DRAWS", "26DEC23DENLAL": "NEWS_UNKNOWN"}
    failed = lambda cmd, **kw: subprocess.CompletedProcess(cmd, 1, "", "boom")  # noqa: E731
    assert {s for s, _ in N.nba_news(due, a, {"PM_NBA_WHO_PLAYS": "on"}, lambda r: None, failed).values()} == {"NEWS_UNKNOWN"}
    assert {d for _, d in N.nba_news(due, a, {}, lambda r: None, failed).values()} == {"late_reprice_off"}


def test_quiet_before_the_morning_runs_so_the_shared_lock_is_free():
    import run_board_near_start as N
    at = lambda h, m: datetime(2026, 12, 28, h, m, tzinfo=timezone.utc)
    assert [N.before_morning_run(at(*x)) for x in ((6, 49), (6, 50), (7, 5), (7, 6), (14, 19), (14, 29), (14, 31))] == [False, True, True, False, True, True, False]
    assert N.MAX_RUN_S < N.QUIET_MIN * 60


def test_the_morning_run_writes_quote_files_only_with_the_switch_on(tmp_path, monkeypatch):
    import run_board_engines as R

    summaries = {"quotes": {}, "produce": {"event": "BOARD_DRAWS_PRODUCE", "written": 1, "games": 1, "slate_dates": ["26DEC23"], "skipped": {}},
                 "challenge": {"event": "BOARD_CHALLENGER_RUN", "rows": 2}}
    steps, calls = [], []

    def runner(cmd, **kw):
        step = cmd[cmd.index("--child") + 1]
        steps.append((step, cmd[cmd.index("--child") + 3:]))
        return subprocess.CompletedProcess(cmd, 0, json.dumps(summaries[step]) + "\n", "")

    monkeypatch.setattr(N, "save_quotes", lambda *a: calls.append(a) or 1)
    args = ["--sports", "nba", "--log", str(tmp_path / "RUNS.jsonl"), "--draws-root", str(tmp_path / "d"), "--ledger", str(tmp_path / "l.jsonl"),
            "--state-root", str(tmp_path / "s")]
    monkeypatch.delenv("PM_BOARD_GAME_QUOTES", raising=False)
    R.main(args, runner=runner)
    off = [(s, len(a)) for s, a in steps]
    assert calls == [] and not (tmp_path / "s").exists()
    steps.clear()
    monkeypatch.setenv("PM_BOARD_GAME_QUOTES", "on")
    R.main(args, runner=runner)
    assert [(s, len(a)) for s, a in steps] == off and calls == [(str(tmp_path / "l.jsonl"), 0, str(tmp_path / "s"))]


def test_install_refuses_on_a_red_memory_gate(tmp_path, capsys):
    import importlib.util

    spec = importlib.util.spec_from_file_location("near_install", ROOT / "scripts" / "w181_5_near_start_install.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    log = tmp_path / "mem.log"

    def samples(low):
        log.write_text("".join(f"{N.stamp(NOW - timedelta(minutes=i))} {low if i == 7 else 400} 900 0.1 120 python\n" for i in range(1440)))

    wrote = []
    samples(185)
    assert mod.main(["install"], now=NOW, sample_log=log, write=wrote.append) == 0
    assert "low of 185 MB" in capsys.readouterr().out and wrote == []
    samples(280)
    assert mod.memory_red(log, NOW) == ""
    log.write_text("")
    assert "only 0 memory samples" in mod.memory_red(log, NOW)
    assert mod.base.wanted_lines(mod.TARGET, (ROOT / "deploy" / "cron.board_near_start").read_text(), mod.base.aci._rr().load()) != []


def test_nba_reprice_child_reads_muse_lineups_as_the_installed_line_does(tmp_path, monkeypatch):
    import run_board_near_start as N
    (tmp_path / "nba").mkdir()
    (tmp_path / "nba" / "x.inputs.json").write_text("{}")
    seen = {}
    monkeypatch.setattr(N.E, "run_step", lambda *a: seen.update(a[4]) or {"status": "ok", "out": {"games": []}})
    N.nba_news({"x": {}}, type("A", (), {"draws_root": str(tmp_path)}), {"PM_NBA_WHO_PLAYS": "on"}, lambda r: None, None)
    assert seen["PM_MUSE_SNAPSHOT_VENDOR"] == "on" and seen["PM_MUSE_SNAPSHOT_FAMILIES"] == "nba:lineups"
