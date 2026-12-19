"""W164.3: props collector end to end on a recorded-shape fake Kalshi (no network): the pre-cutoff fallback fills quotes the batch left empty,
a rerun resumes without refetching, newest games come first, the blackout refuses, shards partition, the launcher refuses / reports correctly."""
import importlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "12_EXPLORATORY" / "props_collect"), str(ROOT / "scripts"), str(ROOT / "src")]
# The exploratory dirs reuse flat module names (ppl, engine, shape, score, collect, base_run). Another test file may already have cached
# 12_EXPLORATORY/props_parlays/ppl.py as "ppl" (CI saw: batch_candles() got an unexpected keyword argument 'settled_ts'). Import ours with those
# names cleared, then put back whatever was cached so this file neither sees nor leaks a same-named module from another directory.
_FLAT = ("ppl", "engine", "shape", "score", "collect", "base_run")
_saved = {n: sys.modules.pop(n) for n in _FLAT if n in sys.modules}
try:
    C = importlib.import_module("collect")
    BR = importlib.import_module("base_run")
finally:
    for _n in _FLAT:
        sys.modules.pop(_n, None)
    sys.modules.update(_saved)
L = importlib.import_module("props_collect_launch")
from prediction_market_bot.quant import props_candles as PC  # noqa: E402

CUT = "2026-10-21T00:00:00Z"
GAMES = [dict(sport="nfl", suffix="25DEC01NYGNE", tip="2025-12-02T01:15:00Z", season="2025", week=13),
         dict(sport="nfl", suffix="25DEC08SEAATL", tip="2025-12-09T01:15:00Z", season="2025", week=14)]
SEL = ["KXNFLPASSYDS", "KXNFLRECYDS", "KXNFLRSHYDS", "KXNFLREC", "KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL"]


class FakeKalshi:
    def __init__(self):
        self.calls = []

    def mk(self, series, suf):
        out = []
        for line in (150, 200):
            out.append(dict(ticker=f"{series}-{suf}-{suf[7:10]}JDOE-{line}", event_ticker=f"{series}-{suf}", result="yes", close_time="2025-12-03T00:00:00Z"))
        return out

    def __call__(self, path):
        self.calls.append(path)
        base, _, q = path.partition("?")
        if base == "/historical/cutoff":
            return {"market_settled_ts": CUT}
        if base in ("/markets", "/historical/markets") and "series_ticker=" in q:   # event listing for the universe filter
            s = q.split("series_ticker=")[1].split("&")[0]
            return {"markets": [m for g in GAMES for m in self.mk(s, g["suffix"])], "cursor": ""} if base == "/historical/markets" else {"markets": [], "cursor": ""}
        if base in ("/markets", "/historical/markets") and "event_ticker=" in q:
            ev = q.split("event_ticker=")[1].split("&")[0]
            s, suf = ev.split("-", 1)
            return {"markets": self.mk(s, suf)} if base == "/historical/markets" else {"markets": []}      # pre-cutoff event: only /historical lists it
        if base == "/markets/candlesticks":                      # the DEFECT: every ticker answered, all empty
            ts = q.split("market_tickers=")[1].split("&")[0].replace("%2C", ",").split(",")
            return {"markets": [{"market_ticker": t, "candlesticks": []} for t in ts]}
        if base.startswith("/historical/markets/") and base.endswith("/candlesticks"):
            end = int(q.split("end_ts=")[1].split("&")[0]) - 600
            return {"candlesticks": [{"end_period_ts": end, "yes_bid": {"close": "0.40"}, "yes_ask": {"close": "0.44"}}]}
        return None


def args(tmp, **kw):
    a = C.parser().parse_args([])
    a.cache = str(tmp); a.ignore_blackout = False
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def run(tmp, monkeypatch, fake=None, now=datetime(2026, 12, 19, 8, 0, tzinfo=timezone.utc), **kw):
    monkeypatch.setattr(C, "universe", lambda sport, fetch=None: [dict(g) for g in GAMES])
    monkeypatch.setattr(C, "safe_out", lambda p: (Path(p).parent.mkdir(parents=True, exist_ok=True), Path(p))[1])   # tmp cache is outside the fence in a test
    fake = fake or FakeKalshi()
    st = C.run(args(tmp, **kw), fetch=fake, now=lambda: now)
    return st, fake


def test_pre_cutoff_games_get_quotes_through_the_fallback_and_resume_does_not_refetch(tmp_path, monkeypatch):
    st, fake = run(tmp_path, monkeypatch)
    assert st["state"] == "done" and st["collected"] == 2 and st["not_collected"] == 0
    assert st["fallback_tried"] > 0 and st["fallback_found"] == st["fallback_tried"]
    recs = list(C.load_have(str(tmp_path), "nfl").values())
    f = recs[0]["families"]["KXNFLPASSYDS"]
    assert f["markets"] == 2 and f["quoted"] == 2 and f["two_sided"] == 2          # without the fallback this is 0 quoted
    n = len(fake.calls)
    st2, fake2 = run(tmp_path, monkeypatch)
    assert st2["collected_now"] == 0 and st2["state"] == "done"
    assert not [c for c in fake2.calls if "/candlesticks" in c]                    # nothing refetched
    assert json.load(open(tmp_path / "status_nfl.json"))["state"] == "done"


def test_newest_first_and_a_chunk_that_stops_resumes(tmp_path, monkeypatch):
    st, _ = run(tmp_path, monkeypatch, max_games=1)
    have = C.load_have(str(tmp_path), "nfl")
    assert list(have) == ["25DEC08SEAATL"] and st["state"] == "partial" and st["not_collected"] == 1       # the later game first
    st2, _ = run(tmp_path, monkeypatch)
    assert st2["state"] == "done" and st2["collected"] == 2 and st2["collected_now"] == 1


def test_shards_partition_and_resume_reads_every_shard_file(tmp_path, monkeypatch):
    run(tmp_path, monkeypatch, shard="0/2"); run(tmp_path, monkeypatch, shard="1/2")
    assert sorted(os.path.basename(p) for p in map(str, tmp_path.glob("nfl_*of*.jsonl"))) == ["nfl_0of2.jsonl", "nfl_1of2.jsonl"]
    assert set(C.load_have(str(tmp_path), "nfl")) == {g["suffix"] for g in GAMES}


def test_blackout_and_lock_refuse(tmp_path, monkeypatch):
    st, fake = run(tmp_path, monkeypatch, now=datetime(2026, 12, 19, 17, 0, tzinfo=timezone.utc))
    assert st == dict(blackout=True) and not any("candlesticks" in c for c in fake.calls)
    assert C.in_blackout(datetime(2026, 12, 19, 6, 59, tzinfo=timezone.utc)) and not C.in_blackout(datetime(2026, 12, 19, 7, 0, tzinfo=timezone.utc))
    assert C.in_blackout(datetime(2026, 12, 19, 16, 0, tzinfo=timezone.utc))
    import fcntl
    held = open(tmp_path / ".lock_nfl", "w"); fcntl.flock(held, fcntl.LOCK_EX)
    st, _ = run(tmp_path, monkeypatch)
    assert st == dict(locked=True)


def test_stops_at_the_deadline(tmp_path, monkeypatch):
    t = [datetime(2026, 12, 19, 15, 59, 59, tzinfo=timezone.utc)]
    monkeypatch.setattr(C, "universe", lambda sport, fetch=None: [dict(g) for g in GAMES])
    monkeypatch.setattr(C, "safe_out", lambda p: (Path(p).parent.mkdir(parents=True, exist_ok=True), Path(p))[1])
    seen = []
    def now():
        seen.append(1)
        return t[0] if len(seen) < 5 else datetime(2026, 12, 19, 16, 0, 1, tzinfo=timezone.utc)
    st = C.run(args(tmp_path), fetch=FakeKalshi(), now=now)
    assert st["state"] == "partial"                                                      # not done: it stopped at 16:00Z, resumable
    assert C.deadline_utc(datetime(2026, 12, 19, 6, 0, tzinfo=timezone.utc), "16:00") == datetime(2026, 12, 19, 16, 0, tzinfo=timezone.utc)


def test_nfl_universe_has_no_floor_and_only_finished_games():
    u = C.universe_nfl()
    seasons = {g["season"] for g in u}
    assert seasons == {"2025", "2026"} and all(isinstance(g["week"], int) for g in u)
    assert sum(g["season"] == "2025" for g in u) == 272                       # the whole 2025 regular season
    assert any(g["tip"] > "2026-11-06T01:03:00Z" for g in u)                  # operator addendum: games after the old floor are in
    import time
    assert all(PC.parse_ts(g["tip"]) + 8 * 3600 < time.time() for g in u)    # a settlement is read only for a finished game
    assert not BR.ppl.admissible("2999-01-01T00:00:00Z")


# ---- the launcher -------------------------------------------------------------------------------------------------
class R:
    def __init__(self, out="", rc=0, err=""):
        self.stdout, self.returncode, self.stderr = out, rc, err


def test_launch_refuses_in_blackout_and_reports_active_and_done(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "OUT", tmp_path)
    calls = []
    def runner(cmd, **kw):
        calls.append(cmd); return R("inactive") if cmd[0] == "systemctl" else R()
    assert L.launch("nfl_2025", datetime(2026, 12, 19, 20, 0, tzinfo=timezone.utc), runner).startswith("BLACKOUT")
    assert [c[0] for c in calls] == ["systemctl"]                                           # nothing started
    out = L.launch("nfl_2025", datetime(2026, 12, 19, 8, 0, tzinfo=timezone.utc), runner)
    assert out.startswith("STARTED") and calls[-1][0] == "systemd-run"
    cmd = calls[-1]
    assert "MemoryMax=250M" in cmd and "MemorySwapMax=0" in cmd and cmd[cmd.index("nice") + 1:cmd.index("nice") + 3] == ["-n", "10"]
    assert "--sport" in cmd and cmd[cmd.index("--sport") + 1] == "nfl" and cmd[cmd.index("--chunk-s") + 1] == "3300" and int(cmd[cmd.index("--chunk-s") + 1]) <= 3600
    out = L.launch("nfl_2025", datetime(2026, 12, 19, 8, 0, tzinfo=timezone.utc), lambda c, **k: R("active"))
    assert out.startswith("RUNNING")
    (tmp_path / "status_nfl.json").write_text(json.dumps({"state": "done"}))
    assert L.launch("nfl_2025", datetime(2026, 12, 19, 8, 0, tzinfo=timezone.utc), runner).startswith("DONE")


def test_box_keys_are_argument_free_and_capped():
    bt = importlib.import_module("box_tasks")
    assert bt.TASKS["props_collect_nfl_2025"].endswith("scripts/props_collect_launch.py launch nfl_2025")
    s = bt.TASKS["props_score_nfl"]
    assert "MemoryMax=450M" in s and "nice -n 10" in s and "12_EXPLORATORY/props_collect/score.py" in s


def test_prefloor_recount_counts_only(tmp_path, monkeypatch):
    st, _ = run(tmp_path, monkeypatch)
    r = st["recount_162_2_population"]
    assert r["universe_prefloor"] == 2 and r["collected_prefloor"] == 2 and r["with_quoted_prop_market"] == 2 and r["with_scoreable_ladder"] == 2
    assert r["scoreable_share_of_universe"] == 1.0
