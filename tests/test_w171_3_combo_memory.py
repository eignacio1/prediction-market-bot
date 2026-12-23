"""W171.3: the combo writer filters while paging, streams box.json and frees each game's draws. Its ledger is unchanged: the golden was
written by the pre-W171.3 writer (origin/main 2f290a9) from the same fixture."""
import importlib
import json
import sys
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in ("scripts", "tests"):
    sys.path.insert(0, str(ROOT / p))
import nba_combo_shadow as W  # noqa: E402
import run_nba_engine_props_shadow as R  # noqa: E402
import w171_3_combo_fixture as FX  # noqa: E402

GOLDEN = ROOT / "tests" / "fixtures" / "w171_3_combo_rows_golden.jsonl"


def run_writer(module, tmp: Path, monkeypatch) -> bytes:
    FX.write_store(tmp / "raw", n_games=120)
    monkeypatch.setenv("PM_COMBO_SHADOW", "on")
    monkeypatch.setattr(urllib.request, "urlopen", FX.urlopen(12))
    monkeypatch.setattr(R, "_c1_out_lookup", lambda fc: (lambda parsed, as_of: set()))
    assert module.main(["--raw", str(tmp / "raw"), "--out", str(tmp / "out"), "--no-refresh", "--now", FX.NOW.isoformat()]) == 0
    return (tmp / "out" / "NBA_SAME_GAME_COMBO.jsonl").read_bytes()


@pytest.mark.parametrize("multi", ["off", "on"])
def test_same_game_ledger_is_byte_identical_to_the_pre_w171_3_writer(tmp_path, monkeypatch, capsys, multi):
    monkeypatch.setenv("PM_MULTIGAME_COMBO", multi)
    got = run_writer(W, tmp_path, monkeypatch)
    assert got == GOLDEN.read_bytes()
    ev = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert ev["rows"] == got.count(b"\n") > 10 and set(ev["peak_rss_mb"]) == {"pages", "box_store", "rows"}
    if multi == "on":   # the pass's counts still cover every combo fetched, same-game ones as non-members
        seen = W.fetch_open_combos(project=lambda m: m if W.same_game(m) else W.multigame_project(m, FX.NOW))
        assert ev["multigame"]["seen"] == len(seen) and ev["multigame"]["not_member"] == sum(1 for m in seen if W.multigame_games(m) is None)


def test_streamed_store_parses_as_the_whole_file(tmp_path):
    FX.write_store(tmp_path, n_games=30)
    assert list(W.store_games(tmp_path / "box.json")) == list(json.loads((tmp_path / "box.json").read_text()).items())
    (tmp_path / "empty.json").write_text("{}")
    assert list(W.store_games(tmp_path / "empty.json")) == []


def test_draws_are_released_game_by_game():
    combos = [{"ticker": f"C{i}", "yes_ask_dollars": "0.2", "yes_ask_size_fp": "1",
               "mve_selected_legs": [{"event_ticker": f"KXNBAGAME-{s}", "market_ticker": f"KXNBAGAME-{s}-BOS", "side": "yes"}]}
              for i, s in enumerate(["26DEC22BOSWAS", "26DEC22LALDEN", "26DEC22BOSWAS"])]
    log = []
    lines, n = W.price_by_game(list(combos), lambda s: log.append(s), lambda: log.append("free"),
                               lambda s: FX.NOW.replace(hour=23), FX.NOW, "r")
    assert log == ["26DEC22BOSWAS", "free", "26DEC22LALDEN", "free"] and n == 2
    assert [json.loads(x)["market_ticker"] for x in lines] == ["C0", "C1", "C2"]   # ledger order = fetch order
