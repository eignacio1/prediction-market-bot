"""
Tests for scripts/apply_resolved_nfl_game_markets.py (T-527, T-535; W140.1 moved it onto Kalshi's own
settlement, GG-2037 item 3).

The resolver now books an OPEN NFL game-market paper position from the venue's `result`
(yes / no / scalar) through position_sweep, never from an ESPN score. These tests use a REAL
PaperTrader + AuditLogger over a pytest tmp_path portfolio (never a real ledger) and an injected
venue reader, so no network call is made anywhere in this file.

Coverage:
  - Kalshi yes -> WIN / no -> LOSS on a YES position, written only under --apply (dry run is byte-identical).
  - A moneyline tie (Kalshi scalar) is BOOKED at the venue value and flagged cancelled; the old
    score-derived path refused it.
  - A game inside its scheduled-end window is NOT_FINAL (left open, exit 0); past end + grace with no
    settlement, or an unreadable venue state, is a LOOKUP_FAILED alarm (left open, exit code 3).
  - Idempotency (T-535): a second --apply over the same ledger leaves it byte-identical.
  - The resolver no longer reaches ESPN at all.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = Path(__file__).parent.parent / "scripts" / "apply_resolved_nfl_game_markets.py"
_spec = importlib.util.spec_from_file_location("apply_resolved_nfl_game_markets", MODULE_PATH)
resolver = importlib.util.module_from_spec(_spec)
sys.modules["apply_resolved_nfl_game_markets"] = resolver
_spec.loader.exec_module(resolver)

LATE = datetime(2025, 10, 3, 12, tzinfo=timezone.utc)     # days past the 2025-09-28 game's end + grace
EARLY = datetime(2025, 9, 28, 23, tzinfo=timezone.utc)    # inside the scheduled-end window
TICKER = "KXNFLGAME-25SEP28HOUTEN-HOU"


def _position(position_id="P1", ticker=TICKER):
    return {
        "position_id": position_id,
        "kalshi_ticker": ticker,
        "market_type": "nfl_moneyline",
        "game_date": "2025-09-28",
        "kalshi_threshold": 0,
        "status": "OPEN",
        "direction": "YES",
        "size_usd": 25.0,
        "mid_price_at_entry": 0.70,
        "vig_at_entry": 0.03,
        "player_name": "HOU_vs_TEN_moneyline",
    }


def _seed(path: Path, open_positions: list) -> None:
    path.write_text(json.dumps({
        "bankroll_usd": 1000.0, "initial_bankroll_usd": 1000.0, "total_realized_pnl": 0.0,
        "current_daily_loss": 0.0, "daily_loss_date": "2025-09-28",
        "open_positions": open_positions, "closed_positions": [], "rejected_positions": [],
        "created_at": "2025-09-28T00:00:00+00:00", "last_updated": "2025-09-28T00:00:00+00:00",
    }, indent=2))


def _main(tmp_path, portfolio, argv, state, now):
    """main() with the venue reader and clock injected; returns the exit code."""
    real_run = resolver.run

    def run(pf, audit, apply, **kw):
        return real_run(pf, audit, apply, state_fn=lambda t: state, now=now, pause_s=0)

    with patch.object(resolver, "PORTFOLIO_PATH", portfolio), \
         patch.object(resolver, "AUDIT_PATH", tmp_path / "audit.jsonl"), \
         patch.object(resolver, "run", run):
        return resolver.main(argv)


def _state(p: Path) -> dict:
    return json.loads(p.read_text())


def test_kalshi_yes_books_win_only_under_apply(tmp_path):
    pf = tmp_path / "pf.json"
    _seed(pf, [_position()])
    before = pf.read_bytes()
    assert _main(tmp_path, pf, [], ("settled", {"result": "yes"}), LATE) == 0
    assert pf.read_bytes() == before                                   # dry run writes nothing
    assert _main(tmp_path, pf, ["--apply"], ("settled", {"result": "yes"}), LATE) == 0
    s = _state(pf)
    assert s["open_positions"] == [] and s["closed_positions"][0]["outcome"] == "WIN"
    assert list(tmp_path.glob("pf.pre_resolve_*.json"))                # backup taken before the write


def test_kalshi_no_books_loss(tmp_path):
    pf = tmp_path / "pf.json"
    _seed(pf, [_position()])
    assert _main(tmp_path, pf, ["--apply"], ("settled", {"result": "no"}), LATE) == 0
    assert _state(pf)["closed_positions"][0]["outcome"] == "LOSS"


def test_tie_scalar_is_booked_at_venue_value_not_refused(tmp_path):
    pf = tmp_path / "pf.json"
    _seed(pf, [_position()])
    raw = {"result": "scalar", "settlement_value_dollars": "0.5", "expiration_value": "tie"}
    assert _main(tmp_path, pf, ["--apply"], ("cancelled", raw), LATE) == 0
    s = _state(pf)
    assert s["open_positions"] == [] and len(s["closed_positions"]) == 1


def test_inside_window_is_not_final_and_exits_zero(tmp_path):
    pf = tmp_path / "pf.json"
    _seed(pf, [_position()])
    assert _main(tmp_path, pf, ["--apply"], ("not_final", {}), EARLY) == 0
    assert len(_state(pf)["open_positions"]) == 1


def test_overdue_or_unknown_is_an_alarm_exit_3_and_stays_open(tmp_path):
    pf = tmp_path / "pf.json"
    _seed(pf, [_position("A"), _position("B", "KXNFLGAME-25SEP28GBDAL-DAL")])
    assert _main(tmp_path, pf, ["--apply"], ("not_final", {}), LATE) == 3     # past end + grace, no settlement
    assert len(_state(pf)["open_positions"]) == 2
    assert _main(tmp_path, pf, ["--apply"], ("unknown", {}), EARLY) == 3      # unreadable venue state
    assert len(_state(pf)["open_positions"]) == 2


def test_apply_twice_is_idempotent_byte_identical_ledger(tmp_path):
    pf = tmp_path / "pf.json"
    _seed(pf, [_position()])
    _main(tmp_path, pf, ["--apply"], ("settled", {"result": "yes"}), LATE)
    first = pf.read_bytes()
    _main(tmp_path, pf, ["--apply"], ("settled", {"result": "yes"}), LATE)
    assert pf.read_bytes() == first


def test_missing_portfolio_returns_early(tmp_path):
    assert _main(tmp_path, tmp_path / "absent.json", ["--apply"], ("settled", {"result": "yes"}), LATE) == 0
    assert not (tmp_path / "absent.json").exists()


def test_default_portfolio_is_the_book_the_daily_sweep_settles():
    # GG-2037 item 3: the old default (paper_portfolio_nfl.json) never existed.
    assert resolver.PORTFOLIO_PATH.name == "paper_portfolio_t1_nfl_game_market.json"
    assert resolver.AUDIT_PATH.name == "audit_t1_nfl_game_market.jsonl"


def test_resolver_has_no_espn_dependency():
    src = MODULE_PATH.read_text()
    assert "nfl_espn_results" not in src and "fetch_nfl_final_score" not in src
    assert "site.api.espn.com" not in src
