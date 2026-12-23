"""W175.3: the memory fixes keep each job's output identical."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # the w175_3 fixture modules beside this file

from prediction_market_bot.c4_risk_engine import exposure_gate as xg


def _log(tmp_path, n=50):
    p = tmp_path / "orders.jsonl"
    rows = [{"event": "shadow_order", "ok": i % 7 != 0, "order_id": f"o{i}", "ticker": f"KX-{i % 9}",
             "stake_usd": 0.1 + i / 3} for i in range(n)]
    p.write_text("".join(json.dumps(r) + "\n" for r in rows) + "torn{\n")
    return p


def test_lazy_shadow_state_gives_the_same_book(tmp_path):
    p, settled = _log(tmp_path), {"KX-1", "KX-4"}
    eager = xg.book_exposure(xg.shadow_state(p), settled)
    lazy = xg.book_exposure(xg.shadow_state(p, lazy=True), settled)
    assert lazy == eager and eager["open_stake_usd"] > 0 and eager["settled_unresolved_stake_usd"] > 0


def test_lazy_shadow_state_missing_log_is_empty(tmp_path):
    assert xg.book_exposure(xg.shadow_state(tmp_path / "none.jsonl", lazy=True))["open_stake_usd"] == 0.0


def test_weekly_by_market_type_writes_the_same_files_as_one_load(tmp_path, monkeypatch):
    import w175_3_weekly_fixture as F
    from prediction_market_bot.decision_trees.evidence import weekly as W

    sh, nh = F.build(tmp_path, weeks=8, per_week=20)
    groups = W.sport_groups(sh, nh)
    assert sorted(groups) == ["MLB", "NBA", "NFL", "NHL"] and len(groups["NBA"]) == 2
    rep = W.run(sh, nh, str(tmp_path / "split"), now=F.NOW)
    # one group holding every ledger is the old single load of everything
    monkeypatch.setattr(W, "sport_groups", lambda a, b: {"ALL": [W._sources(a, b)]})
    W.run(sh, nh, str(tmp_path / "whole"), now=F.NOW)
    names = sorted(p.name for p in (tmp_path / "split").iterdir())
    assert names == sorted(p.name for p in (tmp_path / "whole").iterdir()) and len(names) == 3
    for n in names:
        assert (tmp_path / "split" / n).read_bytes() == (tmp_path / "whole" / n).read_bytes(), n
    assert rep["rows_loaded"] > 0 and len(rep["series"]) >= 8 and rep["earned"]


def _forward(monkeypatch, root, out, extra=()):
    import importlib.util
    import shutil
    from datetime import datetime

    import w175_3_forward_fixture as F
    from prediction_market_bot.c5_execution import kalshi_client, shadow_flat_stake

    spec = importlib.util.spec_from_file_location(
        "fwd175", Path(__file__).resolve().parents[1] / "scripts" / "demo_fill_forward_report.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)

    class Frozen(datetime):
        @classmethod
        def now(cls, tz=None):
            return F.NOW
    monkeypatch.setattr(m, "datetime", Frozen)
    monkeypatch.setattr(m, "MARKOUT_DIR", root / "mk")
    monkeypatch.setattr(kalshi_client.KalshiMarketClient, "from_env", classmethod(lambda c: F.StubClient()))
    monkeypatch.setattr(shadow_flat_stake, "demo_host_ok", lambda *a: True)
    shutil.copytree(root / "out", out)
    args = ["--log", str(root / "policy.jsonl"), "--out", str(out / "r.json"), "--env-file", str(root / "env"), "--no-act", *extra]
    return m, args


def test_forward_report_packed_cache_and_streamed_sides_write_the_same_files(tmp_path, monkeypatch):
    import w175_3_forward_fixture as F

    monkeypatch.setenv("BOT_ENV", "paper")
    F.build(tmp_path, orders=300, skips=900, arm_orders=150, arm_skips=300)
    for extra in ((), ("--rescore-cache",)):
        tag = "r" if extra else "n"
        m, args = _forward(monkeypatch, tmp_path, tmp_path / f"new{tag}", extra)
        m.main(args)
        m, args = _forward(monkeypatch, tmp_path, tmp_path / f"old{tag}", extra)
        # the old reading: plain dict entries, every policy row kept, sides taken from the held rows
        monkeypatch.setattr(m, "_load_cache", lambda p: json.loads(p.read_text()))

        def keep_all(sides, floor, m=m):
            compact = m.make_compact_policy_event()

            def keep(r):
                sides.update(m.intended_sides((r,)))
                return compact(r)
            return keep
        monkeypatch.setattr(m, "policy_keep", keep_all)
        monkeypatch.setattr(m, "_cache_chunks", lambda c: json.JSONEncoder().iterencode(c))
        m.main(args)
        names = sorted(p.name for p in (tmp_path / f"new{tag}").iterdir())
        assert names == sorted(p.name for p in (tmp_path / f"old{tag}").iterdir()) and len(names) == 2
        for n in names:
            assert (tmp_path / f"new{tag}" / n).read_bytes() == (tmp_path / f"old{tag}" / n).read_bytes(), (tag, n)
    cells = json.loads((tmp_path / "newn" / "r.json").read_text())["cells"]
    assert sum(c["fills"] for c in cells) > 0
