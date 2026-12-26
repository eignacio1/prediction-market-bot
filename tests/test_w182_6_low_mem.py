"""W182.6: PM_BOARD_LOW_MEM is default OFF; ON writes the same rows from less memory."""
import gzip
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from prediction_market_bot.board_draws import quotes as Q
from prediction_market_bot.board_draws import store
from prediction_market_bot.board_draws.contract import GameDraws

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "scripts"))
EV = "26DEC16DALBKN"
NOW = "2026-12-16T00:20:00Z"      # 45 minutes back reaches into 12-15


def _runner():
    spec = importlib.util.spec_from_file_location("run_board_challenger", ROOT / "scripts" / "run_board_challenger.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["run_board_challenger"] = mod
    spec.loader.exec_module(mod)
    return mod


def _price(ticker, ts, bid="0.45", ask="0.47"):
    return json.dumps({"series_ticker": ticker.split("-")[0], "ticker": ticker, "run_ts": ts, "yes_bid": bid, "yes_ask": ask, "volume": "10"}) + "\n"


def _archive(root: Path):
    want = [f"KXNBATOTAL-{EV}-{k}" for k in (220, 230)]
    other = [f"KXNBATOTAL-26DEC16AAABBB-{k}" for k in (220, 230)] + ["KXNHLTOTAL-26DEC16CGYDET-6"]
    root.mkdir()
    with gzip.open(root / "prices_2026-12-15.jsonl.gz", "wt") as fh:          # compressed day, the ticker's older book
        fh.writelines(_price(t, "2026-12-15T23:50:00Z", "0.40", "0.42") for t in want + other)
    (root / "prices_2026-12-16.jsonl").write_text(
        "".join(_price(t, "2026-12-16T00:10:00Z") for t in other + want[:1]) + "not json\n" + _price(want[0], "2026-12-16T00:30:00Z", "0.60", "0.62"))
    return want, other


def test_low_mem_is_off_by_default_and_never_overrides_a_chosen_pool():
    import run_board_engines as E
    for env in ({}, {E.LOW_MEM: "off"}, {E.LOW_MEM: "1"}):
        before = dict(env)
        assert E.low_mem(env) is False and env == before
    env = {E.LOW_MEM: "on"}
    assert E.low_mem(env) is True and env["ARROW_DEFAULT_MEMORY_POOL"] == "system"
    env = {E.LOW_MEM: "on", "ARROW_DEFAULT_MEMORY_POOL": "jemalloc"}
    assert E.low_mem(env) is True and env["ARROW_DEFAULT_MEMORY_POOL"] == "jemalloc"


@pytest.mark.parametrize("script", ["run_board_challenger", "board_draws_produce"])
def test_on_the_allocator_is_chosen_before_pyarrow_loads(script):
    pytest.importorskip("pyarrow")
    env = {k: v for k, v in os.environ.items() if k != "ARROW_DEFAULT_MEMORY_POOL"}
    env.update(PM_BOARD_LOW_MEM="on", PYTHONPATH=os.pathsep.join([str(ROOT / "src"), str(ROOT / "scripts")]))
    code = f"import {script}, pyarrow; print(pyarrow.default_memory_pool().backend_name)"
    r = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    assert r.stdout.split()[-1] == "system"


def test_slate_price_root_gives_the_same_quotes_from_fewer_rows(tmp_path):
    R = _runner()
    want, other = _archive(tmp_path / "full")
    into = tmp_path / "slate"
    into.mkdir()
    R.slate_price_root(str(tmp_path / "full"), NOW, set(want), str(into))
    kept = [json.loads(l)["ticker"] for f in sorted(into.iterdir()) for l in open(f)]
    assert kept and set(kept) == set(want)
    Q.clear_cache()
    full = Q.quotes_at(want, NOW, max_age_s=2700, root=str(tmp_path / "full"))
    assert [q.ticker for q in full] == sorted(want)
    assert Q.quotes_at(want, NOW, max_age_s=2700, root=str(into)) == full


def test_board_rows_are_byte_identical_off_and_on(tmp_path, monkeypatch):
    R = _runner()
    want, _ = _archive(tmp_path / "full")
    rng = np.random.default_rng(1)
    store.save(str(tmp_path / "draws"), GameDraws(rng.integers(90, 140, 20000), rng.integers(90, 140, 20000), {}, {}, 3, "m", "nba", EV, "t", {}))
    markets = tmp_path / "mk.json"
    markets.write_text(json.dumps([{"ticker": t, "event_ticker": f"KXNBATOTAL-{EV}", "yes_bid": 0.45, "yes_ask": 0.47,
                                    "series_ticker": "KXNBATOTAL", "occurrence_datetime": "2026-12-16T03:00:00Z"} for t in want]))
    monkeypatch.setenv("PM_BOARD_CHALLENGER", "on")
    monkeypatch.delenv("PM_BOARD_PROP_SHAPES", raising=False)
    monkeypatch.delenv("PM_BOARD_FACTS", raising=False)
    monkeypatch.setenv("ARROW_DEFAULT_MEMORY_POOL", "system")     # keeps the in-process run from leaving a new value behind
    calls, real = [], R.slate_price_root
    monkeypatch.setattr(R, "slate_price_root", lambda *a: calls.append(a) or real(*a))
    out = {}
    for label, value in (("off", None), ("on", "on")):
        if value:
            monkeypatch.setenv("PM_BOARD_LOW_MEM", value)
        else:
            monkeypatch.delenv("PM_BOARD_LOW_MEM", raising=False)
        Q.clear_cache()
        path = tmp_path / f"{label}.jsonl"
        assert R.main(["--board", "--sport", "nba", "--draws-root", str(tmp_path / "draws"), "--markets", str(markets), "--now", NOW,
                       "--quote-root", str(tmp_path / "full"), "--out", str(path)]) == 0
        out[label] = path.read_bytes()
        assert len(calls) == (1 if value else 0)
    rows = [json.loads(l) for l in out["off"].splitlines()]
    assert len(rows) == 2 and not any(r.get("error") for r in rows)
    assert out["on"] == out["off"]
