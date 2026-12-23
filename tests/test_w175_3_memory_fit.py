"""W175.3: the memory fixes keep each job's output identical."""
import json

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
