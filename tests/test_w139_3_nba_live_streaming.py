"""W139.3 (GG-2030): the NBA live runners stream the price archive and read only the columns they use; results equal the old code's.

The oracle below is the per-day block the three runners carried before (arch list -> by_event -> quote_at over a filtered copy), verbatim.
"""
import gzip
import json
import random
from datetime import datetime, timedelta, timezone

import pandas as pd

from prediction_market_bot.c1_signal_ingestion import nba_factors as F, nba_point_in_time as P
from prediction_market_bot.nba_engine import live as L
from prediction_market_bot.pregame_shadow.nba_forecaster import parse_market_ticker

NOW = datetime(2026, 12, 4, 0, 0, tzinfo=timezone.utc)


def _oracle(days, archive_dir, done, tips, now, seen):
    arch = L.read_archive(days[0], archive_dir) + L.read_archive(days[1], archive_dir)
    by_event = {}
    for r in arch:
        p = parse_market_ticker(r["ticker"])
        if p:
            by_event.setdefault(p["event_ticker"], {})[r["ticker"]] = p
    out = []
    for ev, parsed in by_event.items():
        seen.setdefault(ev, next(iter(parsed.values())))
        if ev in done:
            continue
        p0 = next(iter(parsed.values()))
        tip = tips.get((p0["game_date"], p0["home"], p0["away"]))
        if tip is None or now < tip - L.LEAD or now >= tip:
            continue
        q = L.quote_at([r for r in arch if r["ticker"] in parsed], tip - L.LEAD)
        out.append((ev, parsed, tip, {t: v for t, v in q.items() if t in parsed}))
    return out


def _archive(tmp_path, seed, gz=False):
    rng = random.Random(seed)
    evs = [("26DEC03", "NYK", "BOS"), ("26DEC03", "OKC", "DAL"), ("26DEC04", "ORL", "MIA"), ("26DEC03", "DAL", "NYK")]
    tickers = []
    for ds, a, h in evs:
        tickers += [f"KXNBASPREAD-{ds}{a}{h}-{h}3", f"KXNBASPREAD-{ds}{a}{h}-{a}5", f"KXNBAGAME-{ds}{a}{h}-{h}", f"KXNBATOTAL-{ds}{a}{h}-220"]
    files = {}
    for day in ("2026-12-03", "2026-12-04"):
        lines = []
        for _ in range(400):
            t = rng.choice(tickers + ["KXNBASPREAD-NOPE", "KXNBAGAME-26DEC03XXXYYY-XXX"])
            ts = (NOW - timedelta(minutes=rng.choice([5, 14, 20, 32, 32, 40, 44, 50, 70, -5, -40]))).strftime("%Y-%m-%dT%H:%M:%SZ")
            lines.append(json.dumps(dict(series_ticker=rng.choice(["KXNBASPREAD", "KXNBAGAME", "KXNBATOTAL", "KXMLBGAME"]), ticker=t, run_ts=ts,
                                         yes_mid=round(rng.random(), 3))))
        lines.insert(7, "{broken")
        lines.insert(9, "")
        blob = ("\n".join(lines) + "\n").encode()
        f = tmp_path / (f"prices_{day}.jsonl.gz" if gz else f"prices_{day}.jsonl")
        (f.write_bytes(gzip.compress(blob)) if gz else f.write_bytes(blob))
        files[day] = f
    return tmp_path


def _tips():
    return {("2026-12-03", "BOS", "NYK"): NOW + timedelta(minutes=30), ("2026-12-03", "DAL", "OKC"): NOW + timedelta(minutes=45),
            ("2026-12-04", "MIA", "ORL"): NOW + timedelta(hours=9), ("2026-12-03", "NYK", "DAL"): NOW - timedelta(minutes=20)}


def test_pending_quotes_equals_the_old_block_on_random_archives(tmp_path):
    for seed in range(6):
        d = tmp_path / f"s{seed}"
        d.mkdir()
        _archive(d, seed, gz=bool(seed % 2))
        for done in (set(), {"KXNBASPREAD-26DEC03NYKBOS"}):
            s_old, s_new = {}, {}
            old = _oracle(["2026-12-04", "2026-12-03"], d, set(done), _tips(), NOW, s_old)
            new = L.pending_quotes(["2026-12-04", "2026-12-03"], d, parse_market_ticker, set(done), _tips(), NOW, s_new)
            assert new == old and s_new == s_old and list(s_new) == list(s_old)
            assert old and any(q for *_, q in old), "fixture must produce quotes"


def test_tied_timestamps_first_row_wins_and_late_rows_are_ignored(tmp_path):
    t = "KXNBASPREAD-26DEC03NYKBOS-BOS3"
    ts = (NOW - timedelta(minutes=32)).strftime("%Y-%m-%dT%H:%M:%SZ")
    late = (NOW + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = [dict(series_ticker="KXNBASPREAD", ticker=t, run_ts=ts, yes_mid=v) for v in (0.1, 0.2)] + [dict(series_ticker="KXNBASPREAD", ticker=t, run_ts=late, yes_mid=0.9)]
    (tmp_path / "prices_2026-12-04.jsonl").write_text("\n".join(map(json.dumps, rows)) + "\n")
    (tmp_path / "prices_2026-12-03.jsonl").write_text("")
    (_, _, _, q), = L.pending_quotes(["2026-12-04", "2026-12-03"], tmp_path, parse_market_ticker, set(), _tips(), NOW, {})
    assert q[t]["yes_mid"] == 0.1


def test_iter_archive_is_lazy_and_read_archive_matches(tmp_path):
    _archive(tmp_path, 1)
    g = L.iter_archive("2026-12-04", tmp_path)
    assert iter(g) is g and next(g)["series_ticker"] in L.SERIES
    assert L.read_archive("2026-12-04", tmp_path) == list(L.iter_archive("2026-12-04", tmp_path))


def _store(tmp_path, with_shot=True):
    rng = random.Random(3)
    for n in ("schedule", "espn_schedule", "team_box"):
        (tmp_path / n).mkdir()
    ab = {"BOS": 1, "NYK": 2, "DAL": 3}
    g, e, b = [], [], []
    for i in range(30):
        h, a = rng.sample(list(ab), 2)
        gid = f"2026{i:04d}"
        g.append(dict(game_id=gid, season=2026, season_type="regular-season", game_date=f"2025-11-{1 + i % 28:02d}", home_team_id=ab[h], home_team_abbreviation=h,
                      away_team_id=ab[a], away_team_abbreviation=a, junk=rng.random()))
        e.append(dict(date=f"2025-11-{2 + i % 28:02d}T00:30Z", home_abbreviation=h, away_abbreviation=a, junk=rng.random()))
        for side, t in (("home", h), ("away", a)):
            r = dict(game_id=gid, team_id=ab[t], side=side, points=rng.randint(90, 130), minutes="240:00", field_goals_attempted=rng.randint(80, 95),
                     free_throws_attempted=rng.randint(15, 30), rebounds_offensive=rng.randint(6, 14), turnovers=rng.randint(9, 17), junk1=rng.random(), junk2="x")
            if with_shot:
                r.update(field_goals_made=rng.randint(35, 48), three_pointers_made=rng.randint(8, 18), three_pointers_attempted=rng.randint(28, 45))
            b.append(r)
    pd.DataFrame(g).to_parquet(tmp_path / "schedule" / "0.parquet")
    pd.DataFrame(e).to_parquet(tmp_path / "espn_schedule" / "0.parquet")
    pd.DataFrame(b).to_parquet(tmp_path / "team_box" / "0.parquet")
    return tmp_path


def _full_history(raw):
    import glob
    rd = lambda n: pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{raw}/{n}/*.parquet"))], ignore_index=True)
    sch, esp, tb = rd("schedule"), rd("espn_schedule"), rd("team_box")
    tg = F.team_game_table(sch, tb, P.tip_table(sch, esp))
    return tg[tg["season_type"] == "regular-season"].reset_index(drop=True)


def test_load_history_reads_fewer_columns_and_returns_the_same_frame(tmp_path):
    for shot in (True, False):   # the shot-profile columns are optional in the box store
        d = tmp_path / ("with_shot" if shot else "no_shot")
        d.mkdir()
        raw = _store(d, shot)
        pd.testing.assert_frame_equal(L.load_history(str(raw)), _full_history(raw))
    cols = L._present(str(raw / "team_box" / "0.parquet"), L.TEAM_BOX_COLS + tuple(F.SHOT_COLS))
    assert "junk1" not in cols and "junk2" not in cols and len(cols) == len(set(cols))


def test_abbr_id_map_equals_the_old_loop(tmp_path):
    raw = _store(tmp_path)
    sched = pd.read_parquet(raw / "schedule" / "0.parquet")
    old = {}
    for side in ("home", "away"):
        for _, r in sched.drop_duplicates(f"{side}_team_id").iterrows():
            old[r[f"{side}_team_abbreviation"]] = r[f"{side}_team_id"]
    new = L.abbr_id_map(str(raw))
    assert new == old and list(new) == list(old)


def test_live_v3_snapshot_reads_stream_and_equal_the_old_expressions(tmp_path):
    from prediction_market_bot.nba_engine import live_v3 as L3
    p = tmp_path / "injury_snapshots.jsonl"
    snaps = [dict(slot_et=f"2026-12-03 {h:02d}:03", captured_utc="x", rows={"a": "Out", "b": "Available"}) for h in range(9, 15)]
    p.write_bytes(("\n\n".join(json.dumps(s) for s in snaps) + "\r\n   \n").encode())
    assert L3.read_snapshots(p) == [json.loads(l) for l in p.read_text().splitlines() if l.strip()] == snaps
    st = tmp_path / "state.json"
    now = datetime(2026, 12, 3, 20, 0, tzinfo=timezone.utc)
    st.write_text(json.dumps(dict(slot_et="2026-12-03 11:03", rows={"x": dict(name="A B", status="Out")})))
    assert L3.append_snapshot(st, p, now) is False          # the slot is already logged: found by the streamed scan
    st.write_text(json.dumps(dict(slot_et="2026-12-03 16:03", rows={"x": dict(name="A B", status="Out")})))
    assert L3.append_snapshot(st, p, now) is True and len(L3.read_snapshots(p)) == 7
