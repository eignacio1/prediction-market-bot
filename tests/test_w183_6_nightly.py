"""W183.6: the nightly demo fill line: counts only, taker books out, nothing under the memory floor, install line matches the registry."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import fills_back_install as I  # noqa: E402
import run_fills_back_nightly as R  # noqa: E402


def book(sport="NBA", family="total", filled=2, resolved=10, **kw):
    return {"sport": sport, "family": family, "filled": filled, "resolved": resolved, **kw}


def test_rows_add_up_by_sport_and_market_and_leave_the_taker_book_out():
    rows = {(r["sport"], r["market"]): r for r in R.lesson_rows(
        [book(), book(family="spread", filled=4), book(filled=9, placement="taker"), book(sport="NHL", family="spread")], "2026-12-26")}
    assert rows[("NBA", "*")]["value"] == 0.3 and rows[("NBA", "NBA_GAME_TOTAL")]["value"] == 0.2
    assert ("NHL", "NHL_PUCK_LINE") in rows
    assert all(r["name"] == "demo_rest_fill" and "DEMO" in r["source"] for r in rows.values())


def test_under_the_memory_floor_it_reads_nothing(monkeypatch, capsys):
    monkeypatch.setattr(R, "mem_available_mb", lambda: 100.0)
    assert R.main([]) == 0
    assert "skipped" in capsys.readouterr().out


def test_a_missing_order_log_is_said_not_crashed(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(R, "mem_available_mb", lambda: 999.0)
    assert R.main(["--print"], orders=tmp_path / "none.jsonl") == 1
    assert "no order log" in capsys.readouterr().out


def test_an_empty_order_log_runs_end_to_end(monkeypatch, tmp_path, capsys):
    class Client:
        def _get(self, *a, **k):
            return True, {}
    monkeypatch.setattr(R, "mem_available_mb", lambda: 999.0)
    (tmp_path / "orders.jsonl").write_text("")
    assert R.main(["--print"], client=Client(), orders=tmp_path / "orders.jsonl") == 0
    assert "rows 0" in capsys.readouterr().out


def test_the_install_line_has_its_registry_entry():
    assert I.base.wanted_lines(I.TARGET, (ROOT / "deploy" / "cron.fills_back").read_text(), I.base.aci._rr().load())
