"""W146.5: Kalshi `result` as NBA's second settlement source (fallback OFF by default), the cross-check, and the finals-lag alarm."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import kalshi_settlement_crosscheck as XC  # noqa: E402
import nhl_shadow_settle as NS  # noqa: E402
import run_nba_pregame_shadow_settle as S  # noqa: E402
from prediction_market_bot.pregame_shadow import finals_lag as FL  # noqa: E402
from prediction_market_bot.pregame_shadow import settled_schema as SS  # noqa: E402
from prediction_market_bot.pregame_shadow.kalshi_results import ResultCache, classify  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_settlement import join_row, join_row_kalshi  # noqa: E402

CLIM = {"home_win_rate": 0.58, "mean_margin": 2.5, "mean_total": 228.0, "sd_margin": 13.0, "sd_total": 19.0}
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)      # game 12-02 is 4 days past; game 12-06 is not overdue
EV = "KXNBAGAME-26DEC02LALDEN"
ML_LAL, ML_DEN = f"{EV}-LAL", f"{EV}-DEN"
SPREAD = "KXNBASPREAD-26DEC02LALDEN-DEN6"
TOTAL = "KXNBATOTAL-26DEC02LALDEN-225"


def _row(tkr, ts="2026-12-02T20:00:00Z", **kw):
    return {"run_id": ts, "ts_utc": ts, "sport": "NBA", "market_type": "x", "band": "T3", "market_ticker": tkr, "p_yes": 0.5, **kw}


def _mkt(result, status="settled"):
    return {"status": status, "result": result}


class Fake:
    def __init__(self, table):
        self.table, self.n = table, 0

    def __call__(self, t):
        self.n += 1
        return dict(self.table.get(t, {"_missing": True}))


def _cache(tmp_path, table, max_calls=100):
    f = Fake(table)
    return ResultCache(tmp_path / "c.jsonl", fetch=f, max_calls=max_calls, pace_s=0, sleep=lambda s: None), f


def _ledger(tmp_path, rows, name="NBA_NBA_MONEYLINE_T3.jsonl"):
    (tmp_path / name).write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return tmp_path


def _settled(tmp_path, name="NBA_NBA_MONEYLINE_T3.jsonl"):
    p = tmp_path / "settled" / name
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


# ---- fixture proof: the Kalshi-sourced row carries the same fields join_row writes ----
def test_kalshi_row_equals_finals_row_for_every_market_type():
    # LAL @ DEN final DEN 110 - LAL 100: margin +10 home
    for tkr, kalshi_y in ((ML_DEN, 1.0), (ML_LAL, 0.0), (SPREAD, 1.0), (TOTAL, 0.0)):
        a = join_row(_row(tkr), "DEN", "LAL", 110.0, 100.0, CLIM)
        b = join_row_kalshi(_row(tkr), kalshi_y, CLIM)
        assert a["y"] == b["y"] == kalshi_y, tkr
        assert a["p_clim"] == b["p_clim"] and a["game_key"] == b["game_key"] == "2026-12-02:LAL@DEN"
        assert {k: v for k, v in b.items() if k != "settle_source"} == a      # nothing else differs
        assert b["settle_source"] == "kalshi_result"


def test_kalshi_join_refuses_a_non_binary_y_and_unparseable_ticker():
    assert join_row_kalshi(_row(ML_DEN), 0.5, CLIM) is None
    assert join_row_kalshi(_row("KXJUNK-1"), 1.0, CLIM) is None


# ---- settle(): finals first, fallback only past the window, only when ON ----
def test_finals_row_is_stamped_finals_and_fallback_never_overrides(tmp_path):
    d = _ledger(tmp_path, [_row(ML_DEN)])
    fin = {("2026-12-02", frozenset(("DEN", "LAL"))): ("DEN", "LAL", 110.0, 100.0)}
    kc, f = _cache(tmp_path, {ML_DEN: _mkt("no")})            # Kalshi would DISAGREE: finals must win, Kalshi never asked
    S.settle(d, fin, CLIM, now=NOW, kalshi=kc, fallback=True)
    rows = _settled(d)
    assert len(rows) == 1 and rows[0]["y"] == 1.0 and rows[0]["settle_source"] == "finals" and f.n == 0


def test_fallback_off_leaves_overdue_row_unsettled_and_alarms(tmp_path):
    d = _ledger(tmp_path, [_row(ML_DEN)])
    alarms = []
    kc, f = _cache(tmp_path, {ML_DEN: _mkt("yes")})
    assert S.settle(d, {}, CLIM, alarms, now=NOW, kalshi=kc, fallback=False) == {"NBA_NBA_MONEYLINE_T3": 0}
    assert _settled(d) == [] and f.n == 0 and alarms[0]["reason"].startswith("no_final_past_game_end")


def test_fallback_on_settles_overdue_row_from_kalshi_and_is_idempotent(tmp_path):
    d = _ledger(tmp_path, [_row(ML_DEN), _row(ML_LAL, "2026-12-02T20:01:00Z")])
    kc, f = _cache(tmp_path, {ML_DEN: _mkt("yes"), ML_LAL: _mkt("no")})
    stats, alarms = {}, []
    assert S.settle(d, {}, CLIM, alarms, now=NOW, kalshi=kc, fallback=True, stats=stats) == {"NBA_NBA_MONEYLINE_T3": 2}
    rows = {r["market_ticker"]: r for r in _settled(d)}
    assert rows[ML_DEN]["y"] == 1.0 and rows[ML_LAL]["y"] == 0.0 and rows[ML_DEN]["settle_source"] == "kalshi_result"
    assert rows[ML_DEN]["game_key"] == "2026-12-02:LAL@DEN" and "p_clim" in rows[ML_DEN] and not alarms
    assert stats["kalshi_settled"] == 2
    assert S.settle(d, {}, CLIM, now=NOW, kalshi=kc, fallback=True) == {"NBA_NBA_MONEYLINE_T3": 0}     # append-only, once
    assert len(_settled(d)) == 2 and f.n == 2                                                          # cache: no refetch


def test_not_overdue_game_is_never_fallback_settled(tmp_path):
    t = "KXNBAGAME-26DEC06LALDEN-DEN"
    d = _ledger(tmp_path, [_row(t, "2026-12-06T01:00:00Z")])
    kc, f = _cache(tmp_path, {t: _mkt("yes")})
    S.settle(d, {}, CLIM, now=NOW, kalshi=kc, fallback=True)
    assert _settled(d) == [] and f.n == 0


def test_void_unresolved_and_cap_stay_unsettled_and_are_counted(tmp_path):
    rows = [_row(ML_DEN), _row(ML_LAL, "2026-12-02T20:01:00Z"), _row(SPREAD, "2026-12-02T20:02:00Z"), _row(TOTAL, "2026-12-02T20:03:00Z")]
    d = _ledger(tmp_path, rows)
    kc, f = _cache(tmp_path, {ML_DEN: _mkt("void"), ML_LAL: _mkt(""), SPREAD: _mkt("yes"), TOTAL: _mkt("no")}, max_calls=3)
    stats = {}
    S.settle(d, {}, CLIM, [], now=NOW, kalshi=kc, fallback=True, stats=stats)
    assert stats == {"kalshi_settled": 1, "kalshi_unresolved": 1, "kalshi_void_or_other": 1, "kalshi_capped": 1}
    assert [r["market_ticker"] for r in _settled(d)] == [SPREAD] and f.n == 3


def test_dry_run_counts_and_writes_nothing(tmp_path):
    d = _ledger(tmp_path, [_row(ML_DEN)])
    kc, _ = _cache(tmp_path, {ML_DEN: _mkt("yes")})
    stats = {}
    assert S.settle(d, {}, CLIM, now=NOW, kalshi=kc, fallback=True, dry_run=True, stats=stats) == {"NBA_NBA_MONEYLINE_T3": 1}
    assert stats["kalshi_settled"] == 1 and not (d / "settled").exists()


def test_preseason_flag_survives_the_fallback(tmp_path):
    d = _ledger(tmp_path, [_row(ML_DEN, season_phase="preseason", excluded_from_judged_n=True)])
    kc, _ = _cache(tmp_path, {ML_DEN: _mkt("yes")})
    S.settle(d, {}, CLIM, now=NOW, kalshi=kc, fallback=True)
    r = _settled(d)[0]
    assert r["excluded_from_judged_n"] is True and r["season_phase"] == "preseason" and r["settle_source"] == "kalshi_result"


def test_switch_is_off_by_default_and_reads_the_env_value():
    assert S.fallback_enabled({}) is False and S.fallback_enabled({"PM_NBA_SETTLE_KALSHI_FALLBACK": "off"}) is False
    assert S.fallback_enabled({"PM_NBA_SETTLE_KALSHI_FALLBACK": "on"}) is True
    from prediction_market_bot.decision_trees.logging_switches import LOGGING_KEYS
    assert "PM_NBA_SETTLE_KALSHI_FALLBACK" in LOGGING_KEYS
    assert "\n#PM_NBA_SETTLE_KALSHI_FALLBACK=on" in (ROOT / "deploy" / "demo_fill.env").read_text()   # commented = OFF


# ---- NHL stamp + schema ----
def test_nhl_rows_are_stamped_kalshi_result():
    r = {"run_id": "r", "market_ticker": "T", "market_type": "m", "band": "T1", "p_yes": 0.6, "mid": 0.55, "model_id": "x",
         "e_net_yes_k007": 0.0, "e_net_no_k007": 0.0, "start_time_utc": "z"}
    out = NS.settle_rows([r], {"T": {"status": "settled", "result": "yes"}})
    assert out[0]["settle_source"] == "kalshi_result" and out[0]["outcome"] == 1


def test_schema_source_defaults_and_violations():
    assert SS.settle_source_of({"y": 1.0}, "NBA") == "finals" and SS.settle_source_of({"outcome": 1}, "NHL") == "kalshi_result"
    assert SS.settle_source_of({"settle_source": "kalshi_result"}, "NBA") == "kalshi_result"
    ok = join_row_kalshi(_row(ML_DEN), 1.0, CLIM)
    assert SS.settled_row_violations(ok, "NBA") == [] and SS.normalize(ok)["y"] == 1.0
    assert SS.settled_row_violations({**ok, "settle_source": "x"}, "NBA") == ["unknown_settle_source=x"]
    assert "missing_p_clim" in SS.settled_row_violations({"y": 1.0, "game_key": "g"}, "NBA")


# ---- result cache ----
def test_cache_fetches_once_caps_and_never_stores_unresolved(tmp_path):
    kc, f = _cache(tmp_path, {"A": _mkt("yes"), "B": _mkt(""), "C": _mkt("no")}, max_calls=3)
    kc.get("A"); kc.get("A"); kc.get("B"); kc.get("B")
    assert f.n == 3 and kc.hits == 1                          # A once; B (unresolved, uncached) twice
    kc2 = ResultCache(tmp_path / "c.jsonl", fetch=f, max_calls=0, pace_s=0)
    assert kc2.get("A")["result"] == "yes" and f.n == 3       # persisted across runs
    assert kc2.get("B") == {"_capped": True} and kc2.known("B") is None and classify(kc2.get("B")) is None
    assert classify(_mkt("yes")) == 1.0 and classify(_mkt("no")) == 0.0 and classify(_mkt("void")) is None
    assert classify({"status": "active", "result": "yes"}) is None


# ---- cross-check ----
def test_crosscheck_nba_table_disagreement_void_and_player_files_skipped(tmp_path, capsys):
    sd = tmp_path / "settled"; sd.mkdir()
    ok = lambda t, y, **kw: {**_row(t), "y": y, "game_key": "2026-12-02:LAL@DEN", **kw}
    (sd / "NBA_NBA_MONEYLINE_T3.jsonl").write_text("\n".join(json.dumps(x) for x in (
        ok(ML_DEN, 1.0), ok(ML_LAL, 1.0), ok(SPREAD, 0.0), ok(TOTAL, 1.0, excluded_from_judged_n=True))) + "\n")
    (sd / "NBA_NBA_PLAYER_POINTS_T3.jsonl").write_text(json.dumps(ok("KXNBAPTS-X", 1.0)) + "\n")
    (sd / "NFL_NFL_MONEYLINE_T1.jsonl").write_text(json.dumps(ok("KXNFLGAME-26DEC02AAABBB-AAA", 1.0)) + "\n")
    tbl = {ML_DEN: _mkt("yes"), ML_LAL: _mkt("no"), SPREAD: _mkt("void"), TOTAL: _mkt("yes")}
    f = Fake(tbl)
    import kalshi_settlement_crosscheck as X
    orig = X.ResultCache
    X.ResultCache = lambda path, max_calls: ResultCache(tmp_path / "c.jsonl", fetch=f, max_calls=max_calls, pace_s=0, sleep=lambda s: None)
    try:
        assert X.main([str(sd), "--sports", "NBA", "--out", str(tmp_path / "o.json")]) == 0
    finally:
        X.ResultCache = orig
    out = capsys.readouterr().out
    assert "NBA 2026-12-02: 2/1/1/0/0" in out and "DISAGREEMENTS: 1 (target 0)" in out and "PLAYER" not in out
    rows = json.loads((tmp_path / "o.json").read_text())
    assert len(rows) == 4 and f.n == 4 and {r["cls"] for r in rows} == {"AGREE", "DISAGREE", "VOID_OR_OTHER"}
    assert [r for r in rows if r["ticker"] == TOTAL][0]["excluded_from_judged_n"] is True


# ---- finals-lag alarm ----
def test_finals_lag_alarms_on_overdue_unsettled_even_when_other_rows_settle(tmp_path):
    old, fresh = "KXNBAGAME-26NOV30LALDEN-DEN", "KXNBAGAME-26DEC06LALDEN-DEN"
    d = _ledger(tmp_path, [_row(ML_DEN), _row(old, "2026-11-30T20:00:00Z"), _row(fresh, "2026-12-06T01:00:00Z"),
                           _row("KXNBAGAME-26DEC01LALDEN-LAL", season_phase="preseason", excluded_from_judged_n=True)])
    (d / "settled").mkdir()
    (d / "settled" / "NBA_NBA_MONEYLINE_T3.jsonl").write_text(json.dumps({**_row(old), "y": 1.0}) + "\n")   # only 11-30 settled
    kc, _ = _cache(tmp_path, {ML_DEN: _mkt("yes")}); kc.get(ML_DEN)
    r = FL.sport_lag("NBA", d, NOW, kc.known)
    assert r.alarm and r.overdue_unsettled == 1 and str(r.oldest_overdue) == "2026-12-02" and r.kalshi_has_result == 1
    assert r.logged == 3 and r.settled == 1                    # fresh game not overdue; preseason row not counted
    assert "ALARM NBA" in FL.render([r])[0]


def test_finals_lag_quiet_when_settled_and_cannot_check_when_absent(tmp_path):
    d = _ledger(tmp_path, [_row(ML_DEN)])
    (d / "settled").mkdir()
    (d / "settled" / "NBA_NBA_MONEYLINE_T3.jsonl").write_text(json.dumps({**_row(ML_DEN), "y": 1.0}) + "\n")
    assert not FL.sport_lag("NBA", d, NOW).alarm
    r = FL.sport_lag("NFL", d, NOW)
    assert not r.checked and not r.alarm and "cannot check" in FL.render([r])[0]
    assert FL.ticker_date("KXMLBGAME-26OCT031600ATLLAD-LAD").isoformat() == "2026-10-03"


# ---- main(): the real entry point (the first merge shipped settle() without wiring it here) ----
def _main_fixture(tmp_path, monkeypatch, env_on):
    d = _ledger(tmp_path / "led", [_row(ML_DEN)]) if (tmp_path / "led").mkdir() is None else None
    model = tmp_path / "m.json"; model.write_text(json.dumps({"climatology": CLIM}))
    monkeypatch.setattr(S, "finals_index", lambda raw: {})
    cache_path = tmp_path / "c.jsonl"
    f = Fake({ML_DEN: _mkt("yes")})
    monkeypatch.setattr(S, "ResultCache", lambda max_calls: ResultCache(cache_path, fetch=f, max_calls=max_calls, pace_s=0, sleep=lambda s: None))
    monkeypatch.setattr("prediction_market_bot.decision_trees.logging_switches.load_logging_switches", lambda *a, **k: {})
    monkeypatch.delenv("PM_NBA_SETTLE_KALSHI_FALLBACK", raising=False)
    if env_on:
        monkeypatch.setenv("PM_NBA_SETTLE_KALSHI_FALLBACK", "on")
    return d, model, f


def test_main_default_off_dry_run_counts_and_on_appends(tmp_path, monkeypatch, capsys):
    d, model, f = _main_fixture(tmp_path, monkeypatch, env_on=False)
    argv = ["--ledger-dir", str(d), "--model", str(model), "--raw", str(tmp_path)]
    S.main(argv)                                                           # OFF: no Kalshi call, nothing settled
    assert f.n == 0 and _settled(d) == []
    S.main(argv + ["--dry-run"])                                           # dry run: counts, writes nothing
    assert "'kalshi_settled': 1" in capsys.readouterr().out.replace('"', "'") and _settled(d) == []
    monkeypatch.setenv("PM_NBA_SETTLE_KALSHI_FALLBACK", "on")
    S.main(argv)                                                           # ON: settles from Kalshi, stamped
    assert [r["settle_source"] for r in _settled(d)] == ["kalshi_result"]
