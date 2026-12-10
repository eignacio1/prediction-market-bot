"""W157.4 (B-149, GG-2060): memory cuts on silent_arms, demo_fill_forward_report and calibration_engine; the output of each is unchanged.
Applies when: the read paths of those three jobs change. Doesn't: measure RSS (tests/w157_4_*_harness.py do, on the box-sized fixtures).
Goldens are the pre-change code's output on the SMALL synthetic fixtures (built by tests/fixtures/mem_w157_4/); nothing here reads box data."""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "mem_w157_4"
sys.path.insert(0, str(FIX))
sys.path.insert(0, str(ROOT / "scripts"))

SILENT_GOLDEN = "9cf95f132f42fda73fb48d971035ae5af762be90903844cebbc0a6d4034570c2"
REPORT_GOLDEN = {"exp_output/FORWARD_TEST/demo_fill_forward_report.json": "7e39bd341beee5ef4267165a1f58ea24c227e8761e2b83677a1438e1f5a9c6fa",
                 "exp_output/FORWARD_TEST/demo_fill_forward_cache.json": "2baa18207faac1523fec2fe4a9768bb58408df4ee5fdf3c058860fb280187d74"}


def _harness(name, fx):
    r = subprocess.run([sys.executable, str(ROOT / "tests" / name), str(fx)], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


# ---------------------------------------------------------------- silent_arms
pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")
from prediction_market_bot.pregame_shadow import silent_arms as sa  # noqa: E402


def test_silent_arms_output_equals_the_pre_change_golden(tmp_path):
    import build_silent_fixture
    fx = build_silent_fixture.build(tmp_path / "fx", "small", link_deploy=False)
    assert _harness("w157_4_silent_harness.py", fx)["sha"] == SILENT_GOLDEN


@pytest.mark.parametrize("size,nbytes", [(0, 100), (50, 100), (100, 100), (101, 100), (5000, 100), (5000, 1_000_000)])
def test_iter_tail_lines_equals_tail_lines(tmp_path, size, nbytes):
    rows = [json.dumps({"i": i, "t": "x" * (i % 7)}) for i in range(400)]
    text = "\n".join(rows) + "\n"
    p = tmp_path / "a.jsonl"
    p.write_text(text[:size] if size else "")
    assert list(sa._iter_tail_lines(p, nbytes)) == sa._tail_lines(p, nbytes)
    q = tmp_path / "crlf.jsonl"            # no trailing newline, CRLF separators
    q.write_bytes("\r\n".join(rows).encode()[:size or 0])
    assert list(sa._iter_tail_lines(q, nbytes)) == sa._tail_lines(q, nbytes)


def test_t1_last_streams_the_same_answer_as_the_whole_tail(tmp_path):
    now = datetime(2026, 12, 9, 20, tzinfo=timezone.utc)
    (tmp_path / "audit_mlb.jsonl").write_text("".join(
        json.dumps({"timestamp": (now - timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ"), "session_id": sid}) + "\n"
        for m, sid in ((500, "PT-1"), (300, "XX-2"), (120, "PG-4"), (-30, "PT-9"), (60, "PT-7"))) + "{torn")
    assert sa._t1_last(tmp_path, now) == now - timedelta(minutes=60)


def test_each_schedule_source_is_read_once_per_pass_and_failures_reach_every_arm(tmp_path, monkeypatch):
    calls = {"nfl": 0, "eng": 0, "nhl": 0, "games": 0}
    t = datetime(2026, 12, 9, 18, tzinfo=timezone.utc)

    def stub(key, ret):
        def f(*a, **k):
            calls[key] += 1
            if isinstance(ret, Exception):
                raise ret
            return ret
        return f
    monkeypatch.setattr(sa, "_nfl_starts", stub("nfl", RuntimeError("no nfl")))
    monkeypatch.setattr(sa, "_nba_engine_starts", stub("eng", [t]))
    monkeypatch.setattr(sa, "_nhl_starts", stub("nhl", [t]))
    monkeypatch.setattr(sa, "_nba_games", stub("games", [{"season_type": 2, "start_time_utc": "2026-12-09T18:00:00Z"}]))
    ins = sa.load_inputs(tmp_path, now=datetime(2026, 12, 9, 20, tzinfo=timezone.utc))
    assert calls == {"nfl": 1, "eng": 1, "nhl": 1, "games": 1}
    by = {i.spec.key: i for i in ins}
    assert by["nfl_shadow"].game_starts is None and "schedule: RuntimeError" in by["nfl_shadow"].note   # the failure reaches every arm that reads it
    assert by["nfl_inplay_shadow"].game_starts == [] or by["nfl_inplay_shadow"].game_starts is None
    assert by["ride_board"].game_starts == [t, t]                  # NBA engine + NHL; the NFL source failed and is skipped, as before
    assert by["nba_shadow"].game_starts == [datetime(2026, 12, 9, 18, tzinfo=timezone.utc)]


def test_mlb_and_nfl_reads_keep_only_the_columns_they_use(tmp_path):
    rng = __import__("numpy").random.default_rng(1)
    n = 60
    g = pd.DataFrame({"season": [2025] * 30 + [2026] * 30, "game_type": ["R", "S", "F"] * 20,
                      "status": ["Final", "Postponed", "Final"] * 20,
                      "start_utc": pd.date_range("2026-04-01 17:05", periods=n, freq="7h", tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
                      **{f"x{i}": rng.normal(size=n) for i in range(20)}})
    d = tmp_path / "exp_output" / "MLB_GAME" / "cache_w47"
    d.mkdir(parents=True)
    g.to_parquet(d / "games.parquet")
    g[g.season == 2026].to_parquet(d / "games_current.parquet")
    got = sa._mlb_starts(tmp_path)
    full = pd.read_parquet(d / "games.parquet")        # the pre-change read: every column
    c = pd.read_parquet(d / "games_current.parquet")
    full = pd.concat([full[~full.season.isin(c.season.unique())], c], ignore_index=True)
    full = full[full.game_type.isin(["R", "F", "D", "L", "W"])]
    full = full[~full.status.astype(str).str.lower().str.contains("|".join(sa._NOT_STARTED))]
    from prediction_market_bot.pregame_shadow.mlb_forecaster import is_placeholder_start
    want = [t.to_pydatetime() for t in pd.to_datetime(full.start_utc, utc=True, errors="coerce").dropna() if not is_placeholder_start(t)]
    assert got == want and len(got) > 10
    nd = tmp_path / "exp_output" / "NFL" / "cache_w47"
    nd.mkdir(parents=True)
    pd.DataFrame({"gameday": ["2026-12-06", "2026-12-07"], "gametime": ["13:00", None], "junk": [1, 2]}).to_parquet(nd / "schedule_extended.parquet")
    assert sa._nfl_starts(tmp_path) == [datetime(2026, 12, 6, 18, tzinfo=timezone.utc)]
    pd.DataFrame({"gameday": ["2026-12-06"], "junk": [1]}).to_parquet(nd / "schedule_extended.parquet")
    assert sa._nfl_starts(tmp_path) == []                 # no gametime column: nothing, as before


# ---------------------------------------------------------------- demo_fill_forward_report
import demo_fill_forward_report as rpt  # noqa: E402

NOW = datetime(2026, 10, 12, 12, 0, tzinfo=timezone.utc)


def _ev(m, **kw):
    return {"ts": (NOW - timedelta(minutes=m)).isoformat(), **kw}


def _mixed():
    tk = "KXNHLGAME-26OCT12AAABBB-X"
    e = [_ev(300, event="shadow_order", row_id=f"run|{tk}", ok=True, order_id="o1", ticker=tk, arm="treatment", side="yes", response={"order": {"x": 1}}),
         _ev(290, event="shadow_order", row_id="run|KXNBAGAME-26OCT12-Y", ok=True, order_id="o2", arm="control", intended_side="no"),
         _ev(299, event="cancel_scheduled", order_id="o1", position_id=f"run|{tk}", ticker=tk),
         _ev(298, event="cancel_ok", order_id="o1", position_id=f"run|{tk}", ticker=tk),
         _ev(280, event="shadow_skip", reason="control_arm", row_id="run|KXNHLGAME-26OCT12-Y"),
         _ev(270, event="skip", reason="no_edge", ticker="KXMLBGAME-26OCT12-Z", position_id="p9"),
         _ev(260, event="cancel_failed", order_id="o2", ticker="KXNBAGAME-26OCT12-Y", response={"error": "HTTP 503", "body": "z" * 50}),
         _ev(250, event="cancel_failed", order_id="o3", ticker="KXNBAGAME-26OCT12-Y", response={"error": "HTTP 404"}),
         _ev(240, event="cancel_failed", order_id="o4", ticker="KXNBAGAME-26OCT12-Y", response="a plain string"),
         _ev(230, event="cancel_failed", order_id="o5", ticker="KXNBAGAME-26OCT12-Y", response={"detail": "no error key"}),
         _ev(225, event="cancel_failed", order_id="o7", ticker="KXNBAGAME-26OCT12-Y", response={"error": ["unhashable"]}),
         _ev(220, event="cancel_failed", order_id="o6", ticker="KXNBAGAME-26OCT12-Y", venue_transient=True)]
    return [{**r, "note": "n" * 40} for r in e]


def test_report_output_equals_the_pre_change_golden(tmp_path):
    import build_report_fixture
    fx = build_report_fixture.build(tmp_path / "fx", "small")
    assert _harness("w157_4_report_harness.py", fx)["files"] == REPORT_GOLDEN


def test_slot_rows_behave_like_the_slim_dict_rows():
    full = _mixed()
    dicts = [rpt.slim_policy_event(r) for r in full]
    slots = [rpt.make_compact_policy_event()(r) for r in full]
    for d, s in zip(dicts, slots):
        for k in rpt._POLICY_KEYS + ("response", "never_there"):
            assert s.get(k) == d.get(k) and s.get(k, "dflt") == d.get(k, "dflt") and ((k in s) == (k in d))
            if k in d:
                assert s[k] == d[k]
            else:
                with pytest.raises(KeyError):
                    s[k]
    fills = lambda oid, tk: {"fills": 1.0, "settled": True, "won": True, "price": 0.4, "status": "executed",  # noqa: E731
                             "last_update": (NOW - timedelta(minutes=10)).isoformat()}
    a = rpt.build_report(dicts, NOW, fills, assign=("seed", 0.5), markout_dir=Path("/nonexistent"))
    b = rpt.build_report(slots, NOW, fills, assign=("seed", 0.5), markout_dir=Path("/nonexistent"))
    assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)
    assert rpt.intended_sides(dicts) == rpt.intended_sides(slots)
    assert rpt.assignment_check(dicts, "seed", 0.5) == rpt.assignment_check(slots, "seed", 0.5)


def test_arm_skip_rows_as_slots_leave_the_arm_report_and_join_identical():
    from prediction_market_bot.c5_execution.placement import join as pj
    base = {"sport": "NBA", "leaf_id": "L1", "placement": "rest_touch", "hours_to_start": 3.0, "adr0072_assignment": "treatment"}
    rows = [{"ts": "2026-11-20T01:00:00Z", "event": "arm_order", "ok": True, "order_id": "a1", "ticker": "KXNBAGAME-26NOV20-A", "arm": "FADE", "side": "no",
             "entry_price": 0.4, **base, "book_at_submit": {"yes_bid": 0.4, "yes_ask": 0.46, "own_touch_size": 12, "x": 1}},
            {"ts": "2026-11-20T01:01:00Z", "event": "arm_order", "ok": False, "order_id": "a2", "ticker": "KXNBAGAME-26NOV20-A", "arm": "FADE", "side": "yes"},
            {"ts": "2026-11-20T01:02:00Z", "event": "arm_skip", "arm": "RIDE", "reason": "no_bet", "forecast": {"p": .5}},
            {"ts": "2026-11-20T01:03:00Z", "event": "arm_would_order", "arm": "RIDE", "reason": "dry_run_no_order", "side": "yes"}]
    d = [rpt.slim_arm_event(r) for r in rows]
    s = [rpt.slim_arm_event_compact(r) for r in rows]
    fills = lambda oid, tk: {"fills": 1.0, "settled": True, "won": True, "price": 0.4}  # noqa: E731
    assert json.dumps(rpt.arm_orders_report(d, fills), sort_keys=True) == json.dumps(rpt.arm_orders_report(s, fills), sort_keys=True)
    now = datetime(2026, 11, 21, tzinfo=timezone.utc)
    assert json.dumps(pj.records(d, [], lambda tk: None, None, now), sort_keys=True, default=str) == \
        json.dumps(pj.records(s, [], lambda tk: None, None, now), sort_keys=True, default=str)


def test_cache_reads_and_writes_are_byte_equal_to_the_whole_text_versions(tmp_path):
    cache = {f"oid-{i}": {"status": "executed" if i % 2 else "canceled", "fills": float(i % 3), "side": "yes", "price": 0.1 * i / 7, "settled": bool(i % 2),
                          "last_update": "2026-10-14T01:13:00.000Z", "terminal_ts": "2026-10-14T01:13:00.000Z", "intended_side": None,
                          "note": "é ", "won": i % 4 == 0} for i in range(200)}
    p = tmp_path / "c.json"
    rpt._write_json_atomic(p, cache)
    assert p.read_text() == json.dumps(cache)
    assert [f.name for f in tmp_path.iterdir()] == ["c.json"]            # no tmp left
    with open(p) as fh:
        got = json.load(fh, object_pairs_hook=rpt._cache_pairs)
    assert got == cache and list(got) == list(cache) and json.dumps(got) == json.dumps(cache)
    dup = json.loads('{"a": {"x": "ab", "x": "cd"}}', object_pairs_hook=rpt._cache_pairs)
    assert dup == json.loads('{"a": {"x": "ab", "x": "cd"}}')              # a repeated key: the last wins, as in json.loads
    with pytest.raises(ValueError):
        json.load(__import__("io").StringIO("{torn"), object_pairs_hook=rpt._cache_pairs)


def test_a_failed_streamed_write_leaves_the_old_cache_and_no_tmp(tmp_path):
    p = tmp_path / "c.json"
    p.write_text('{"keep": 1}')
    class Boom:
        pass
    with pytest.raises(TypeError):
        rpt._write_json_atomic(p, {"a": Boom()})
    assert p.read_text() == '{"keep": 1}' and [f.name for f in tmp_path.iterdir()] == ["c.json"]


# ---------------------------------------------------------------- calibration_engine
from prediction_market_bot.pregame_shadow import calibration_engine as ce, settled_schema  # noqa: E402

CAL_NOW = datetime(2026, 12, 9, 13, 49, tzinfo=timezone.utc)


def _old_load_settled(cell):
    """Verbatim: calibration_engine.load_settled before W157.4."""
    rows = ce._jsonl(cell["settled"])
    led = None
    if cell["sport"] == "NHL":
        need = {(s.get("run_id"), s.get("market_ticker")) for s in rows}
        led = {}
        for r in ce._iter_rows(cell["ledger"]):
            k = (r["run_id"], r["market_ticker"])
            if k in need:
                led[k] = r
    out = []
    for s in rows:
        l = led.get((s.get("run_id"), s.get("market_ticker"))) if led is not None else None
        if led is not None and l is None:
            continue
        n = settled_schema.normalize(s, l)
        if n is not None:
            out.append(n)
    return out


@pytest.fixture(scope="module")
def cal_fx(tmp_path_factory):
    import build_calib_fixture
    return build_calib_fixture.build(tmp_path_factory.mktemp("cal"), "small")


def test_settled_rows_stream_equal_to_the_whole_list_version(cal_fx):
    cells = ce.discover_cells(cal_fx)
    assert {c["sport"] for c in cells} >= {"NFL", "NHL", "NBA", "MLB"}
    for c in cells:
        old = _old_load_settled(c)
        assert ce.load_settled(c) == old
        assert list(ce.iter_settled(c)) == old
        slim = list(ce.iter_settled(c, ce.EVAL_ROW_KEYS))
        assert slim == [{k: r[k] for k in ce.EVAL_ROW_KEYS if k in r} for r in old]


def test_nhl_join_slim_keeps_last_duplicate_and_event_ticker_game_key(tmp_path):
    led = [{"run_id": "r1", "market_ticker": "M1", "ts_utc": "2026-10-01T00:00:00Z", "v": "first", "event_ticker": "E1", "p_yes": .5},
           {"run_id": "r1", "market_ticker": "M1", "ts_utc": "2026-10-01T00:01:00Z", "v": "last", "event_ticker": "E1", "p_yes": .6},
           {"run_id": "r2", "market_ticker": "M9", "ts_utc": "2026-10-01T00:02:00Z", "event_ticker": "E9", "p_yes": .7}]
    lp = tmp_path / "L.jsonl"
    lp.write_text("".join(json.dumps(r) + "\n" for r in led) + "{torn\n")
    sp = tmp_path / "S.jsonl"
    sp.write_text("".join(json.dumps(r) + "\n" for r in ({"run_id": "r1", "market_ticker": "M1", "outcome": 1}, {"run_id": "r1", "market_ticker": "NOPE", "outcome": 0})))
    cell = {"sport": "NHL", "ledger": lp, "settled": sp}
    (got,) = ce.iter_settled(cell, ce.EVAL_ROW_KEYS)
    assert got == {"y": 1.0, "game_key": "E1", "ts_utc": "2026-10-01T00:01:00Z", "market_ticker": "M1", "p_yes": .6}


class _Rec(dict):
    """A row that records every key the engine asks of it."""
    seen: set = set()

    def get(self, k, *d):
        _Rec.seen.add(k)
        return super().get(k, *d)

    def __getitem__(self, k):
        _Rec.seen.add(k)
        return super().__getitem__(k)

    def __contains__(self, k):
        _Rec.seen.add(k)
        return super().__contains__(k)


def test_every_field_the_engine_reads_from_a_settled_row_is_in_EVAL_ROW_KEYS(cal_fx):
    _Rec.seen = set()
    for c in ce.discover_cells(cal_fx):
        pol = ce.policy_for(c.get("policy", c["sport"]))
        rows = [_Rec(r) for r in ce.load_settled(c)]
        ce.compute_scores(pol, c["band"], rows, {"GG-401": False})
        ce.project_first_look(pol, rows, CAL_NOW, ["2026-12-10"] * 80, "2026-09-10T00:00:00Z")
        n = len({r["game_key"] for r in ce.first_row_per_unit(rows) if settled_schema.counts_toward_judged_n(r)})
        assert n >= 0
    assert _Rec.seen, "the recorder saw nothing"
    assert _Rec.seen <= set(ce.EVAL_ROW_KEYS), sorted(_Rec.seen - set(ce.EVAL_ROW_KEYS))
    # and the scored path really ran on at least one cell (the fixture reaches PRELIMINARY n)
    assert "p_yes" in _Rec.seen and "yes_ask" in _Rec.seen


def test_engine_result_is_identical_with_whole_rows_and_with_slim_rows(cal_fx, monkeypatch):
    slim = ce.run(cal_fx, now=CAL_NOW)
    monkeypatch.setattr(ce, "EVAL_ROW_KEYS", None)
    whole = ce.run(cal_fx, now=CAL_NOW)
    assert json.dumps(slim, sort_keys=True, default=str) == json.dumps(whole, sort_keys=True, default=str)
    assert any("scores" in c for c in slim["cells"])


def test_score_shim_equals_the_full_copy_for_everything_score_cell_reads():
    rows = [{"y": 1.0, "game_key": "g", "p_yes": .6, "mid": .5, "yes_bid": .48, "yes_ask": .52, "p_clim": .4, "extra": 1},
            {"y": 0.0, "game_key": "g", "p_yes": .3, "mid": .4, "yes_bid": .38, "yes_ask": .42, "extra": 2}]
    old = [dict(r) if "p_clim" in r else {**r, "p_clim": r["mid"]} for r in rows]
    new = [ce._score_shim(r) for r in rows]
    assert all({k: o[k] for k in ce._SCORE_FIELDS} == n for o, n in zip(old, new))
    from prediction_market_bot.pregame_shadow import scoring
    assert json.dumps(scoring.score_cell(old, 50, 1), sort_keys=True) == json.dumps(scoring.score_cell(new, 50, 1), sort_keys=True)
    with pytest.raises(KeyError):
        ce._score_shim({"y": 1.0, "p_yes": .5})              # no mid, no p_clim: raised before, raises now
