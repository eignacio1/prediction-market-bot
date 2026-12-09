"""W152.1 (B-149): the NHL evening runner reads a per-game filter file the daily event-store refresh precomputed, so it imports neither
pandas nor pyarrow; a stale or missing file falls back to computing (counted); one runner instance at a time.
Applies when: run_nhl_shadow_staked rows reach on_row (the arm-orders feed). Doesn't: measure box RSS (tests/w152_1_import_probe.py does, on a fixture)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "mem_w151_1"
sys.path.insert(0, str(FIX))
sys.path.insert(0, str(ROOT / "scripts"))
STORE = ("exp_output", "NHL_EVENTS")
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


@pytest.fixture(scope="module")
def small(tmp_path_factory):
    import build_fixture
    out = tmp_path_factory.mktemp("fx152_small")
    build_fixture.build(out, "small")
    return out


@pytest.fixture(scope="module")
def built(small, tmp_path_factory):
    """A copy of the small fixture with the precomputed file built for EVERY game (since_days=None)."""
    from prediction_market_bot.decision_trees import filter_supply as fs
    out = tmp_path_factory.mktemp("fx152_built") / "fx"
    shutil.copytree(small, out, symlinks=True)
    store = str(out.joinpath(*STORE))
    fs._NHL_STATE.clear()
    rep = fs.build_nhl_precomputed(store, since_days=None)
    assert rep["status"] == "built" and rep["failed"] == [] and rep["games"] > 0
    return out, rep


def _probe(fx, importtime=False):
    cmd = [sys.executable] + (["-X", "importtime"] if importtime else []) + [str(ROOT / "tests" / "w152_1_import_probe.py"), str(fx)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout.strip().splitlines()[-1]), r.stderr


def test_precomputed_equals_computed_field_for_field(built):
    from prediction_market_bot.decision_trees import filter_supply as fs
    out, rep = built
    store = str(out.joinpath(*STORE))
    fs._NHL_STATE.clear()
    st = fs._nhl_state(store)
    fs._NHL_PRE.clear()
    pre = fs._nhl_precomputed(store)
    assert pre is not None
    assert pre["look"] == st["look"]                                   # the (date, away, home) -> game id table, entry for entry
    assert sorted(pre["filters"]) == sorted(st["look"].values())       # every game in the store
    for gid in st["look"].values():
        assert pre["filters"][gid] == fs._nhl_filters_computed(st, gid), gid   # the twelve leaves, exactly
        assert len(pre["filters"][gid]) == 12


def test_precomputed_depth_store_equals_what_default_store_returns(built):
    """The depth starter store is whatever nhl_depth.default_store returns (today None: see the W152.1 handoff); the file carries it as is."""
    from prediction_market_bot.decision_trees import filter_supply as fs
    from prediction_market_bot.decision_trees.filters import nhl_depth as nd
    out, _ = built
    store = str(out.joinpath(*STORE))
    nd._STORE.clear()
    fs._NHL_PRE.clear()
    via_file = nd.default_store(store)
    nd._STORE.clear()
    fs._NHL_PRE_BYPASS = True
    try:
        direct = nd.default_store(store)
    finally:
        fs._NHL_PRE_BYPASS = False
        nd._STORE.clear()
    assert (via_file is None) == (direct is None)
    if direct is not None:
        assert via_file.games == direct.games and via_file.by_team == direct.by_team


def test_runner_imports_no_pandas_or_pyarrow_on_the_precomputed_path(built):
    out, _ = built
    got, err = _probe(out, importtime=True)
    assert got["pandas"] is False and got["pyarrow"] is False
    assert [l for l in err.splitlines() if l.rstrip().endswith("| pandas") or l.rstrip().endswith("| pyarrow")] == []
    assert got["fallback_reasons"] == {} and got["precompute_counts"]["hit"] > 0 and got["on_row_n"] > 0


def test_order_replay_identical_with_and_without_the_precomputed_file(small, built):
    """Same on_row feed (whole rows, same code, same machine) and the committed pre-change golden's discrete decisions."""
    out, _ = built
    harness = str(ROOT / "tests" / "w151_1_replay_harness.py")
    res = {}
    for name, fx in (("computed", small), ("precomputed", out)):
        r = subprocess.run([sys.executable, harness, str(fx)], capture_output=True, text=True, timeout=300)
        assert r.returncode == 0, r.stderr[-2000:]
        res[name] = json.loads(r.stdout.strip().splitlines()[-1])
    a, b = res["computed"], res["precomputed"]
    assert a["on_row_sha"] == b["on_row_sha"] and a["decision_sha"] == b["decision_sha"] and a["on_row_n"] == b["on_row_n"] > 0
    assert a["files"] == b["files"]
    gold = json.loads((FIX / "order_replay_golden.json").read_text())
    assert b["decision_sha"] == gold["decision_sha"]


def test_missing_stale_and_corrupt_files_fall_back_counted(built, tmp_path):
    from prediction_market_bot.decision_trees import filter_supply as fs
    src, _ = built
    fx = tmp_path / "fx"
    shutil.copytree(src, fx, symlinks=True)
    store = str(fx.joinpath(*STORE))
    fs._NHL_STATE.clear()
    st = fs._nhl_state(store)
    (date, away, home), gid = sorted(st["look"].items(), key=lambda kv: kv[1])[-1]
    y, m, d = date.split("-")
    tick = "KXNHLGAME-%s%s%s%s%s" % (y[2:], MONTHS[int(m) - 1], d, away, home)
    want = fs._nhl_filters_computed(st, gid)
    f = Path(store) / fs.NHL_PRECOMPUTE_FILE
    saved = f.read_bytes()

    def reset():
        fs._NHL_PRE.clear()
        fs.NHL_PRECOMPUTE_COUNTS.update(hit=0, fallback=0)
        fs.NHL_PRECOMPUTE_REASONS.clear()
    reset()
    assert fs.nhl_filters_for_row({"event_ticker": tick}, store) == want and fs.NHL_PRECOMPUTE_COUNTS == {"hit": 1, "fallback": 0}
    f.unlink()                                           # missing
    reset()
    assert fs.nhl_filters_for_row({"event_ticker": tick}, store) == want
    assert fs.NHL_PRECOMPUTE_REASONS == {"file_missing": 1} and fs.NHL_PRECOMPUTE_COUNTS["fallback"] == 1
    f.write_bytes(saved)
    ev = Path(store) / "events_2025.parquet"             # stale: a table changed after the file was built
    os.utime(ev, ns=(ev.stat().st_atime_ns, ev.stat().st_mtime_ns + 10 ** 9))
    reset()
    assert fs.nhl_filters_for_row({"event_ticker": tick}, store) == want
    assert fs.NHL_PRECOMPUTE_REASONS == {"stamp_mismatch": 1}
    f.write_text("{not json")                            # corrupt
    reset()
    assert fs.nhl_filters_for_row({"event_ticker": tick}, store) == want
    assert fs.NHL_PRECOMPUTE_REASONS == {"unreadable": 1}


def test_a_leaf_module_change_invalidates_the_stamp(built, monkeypatch):
    from prediction_market_bot.decision_trees import filter_supply as fs
    out, _ = built
    store = str(out.joinpath(*STORE))
    fs._NHL_PRE.clear()
    assert fs._nhl_precomputed(store) is not None
    monkeypatch.setattr(fs, "_NHL_CODE_FILES", fs._NHL_CODE_FILES[:-1])   # the stamp now hashes different bytes
    fs._NHL_PRE.clear()
    assert fs._nhl_precomputed(store) is None


def test_default_window_keeps_upcoming_and_recent_games_only(small, tmp_path):
    from prediction_market_bot.decision_trees import filter_supply as fs
    import build_fixture
    store = str(small.joinpath(*STORE))
    fs._NHL_STATE.clear()
    st = fs._nhl_state(store)
    win = tmp_path / "win.json"
    rep = fs.build_nhl_precomputed(store, out_path=str(win), now=build_fixture.NOW)
    doc = json.loads(win.read_text())
    cut = pd.Timestamp(build_fixture.NOW) - pd.Timedelta(days=fs.NHL_PRECOMPUTE_SINCE_DAYS)
    for g in doc["filters"]:
        t = pd.Timestamp(st["g"].loc[int(g)]["start_time_utc"])
        assert (t.tz_localize("UTC") if t.tzinfo is None else t) >= cut
    assert rep["games"] == len(doc["filters"]) > 0
    assert len(doc["look"]) == len(st["look"]) > len(doc["filters"])   # look carries every game


def test_refresh_step_builds_the_file_after_the_compile_and_never_fails(tmp_path, capsys):
    import run_nhl_event_store_refresh as rf
    order = []
    rc = rf.main(tmp_path, fetch=lambda *a: order.append("fetch") or {"fetched": 0}, compile_=lambda *a: order.append("compile") or {},
                 precompute=lambda root: order.append("precompute") or {"status": "built", "games": 3})
    out = json.loads(capsys.readouterr().out)
    assert rc == 0 and order == ["fetch", "compile", "precompute"] and out["precomputed"]["games"] == 3
    rc = rf.main(tmp_path, fetch=lambda *a: {}, compile_=lambda *a: {})          # real precompute on an empty store: skipped, not an error
    assert rc == 0 and json.loads(capsys.readouterr().out)["precomputed"]["status"].startswith("skipped")


def test_second_runner_instance_exits_zero_with_one_counted_line(tmp_path, monkeypatch):
    import fcntl
    import run_nhl_shadow_staked as rn
    lock, skips = tmp_path / "l.lock", tmp_path / "skips.jsonl"
    monkeypatch.setenv("NHL_STAKED_LOCK", str(lock))
    monkeypatch.setenv("NHL_STAKED_SKIP_LOG", str(skips))
    monkeypatch.setattr(rn.ev, "main", lambda *a, **k: (_ for _ in ()).throw(AssertionError("must not run")))
    holder = open(lock, "a+")
    fcntl.flock(holder, fcntl.LOCK_EX | fcntl.LOCK_NB)
    assert rn.main(["--band", "T3", "--run-id", "x"]) == 0
    rows = [json.loads(l) for l in skips.read_text().splitlines()]
    assert len(rows) == 1 and rows[0]["runner"] == "nhl_shadow_staked" and rows[0]["event"] == "SKIP_LOCKED" and rows[0]["band"] == "T3"
    holder.close()                                            # released: the next instance runs (and releases when it returns)
    ran = []
    monkeypatch.setattr(rn.ev, "main", lambda *a, **k: ran.append(1) or 0)
    monkeypatch.setattr(rn, "make_adapter", lambda: None)
    monkeypatch.setattr(rn, "make_on_row", lambda a: None)
    assert rn.main(["--band", "T3"]) == 0 and rn.main(["--band", "T3"]) == 0 and len(ran) == 2
    assert len(skips.read_text().splitlines()) == 1
