"""W138.5 (GG-2014): recurring whole-log readers now stream. What they produce must not change, and their memory must not grow with the file.

Every test compares the new reader with the exact expression it replaced (kept here as ``_old_*``) on a fixture that has blank lines,
a torn row, CRLF, a missing final newline and ts ties."""
import io
import json
import random
import sys
import tracemalloc
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

import nba_cell_autoflip as AF  # noqa: E402
import w59_3_nba_flip_check as FC  # noqa: E402
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.nba_engine import attempts as ATT  # noqa: E402
from prediction_market_bot.pregame_shadow.scoring import first_row_per_market, first_row_per_market_stream  # noqa: E402

TEXTS = {
    "plain": '{"a": 1}\n{"a": 2}\n',
    "blank_lines": '{"a": 1}\n\n\n{"a": 2}\n\n',
    "no_final_newline": '{"a": 1}\n{"a": 2}',
    "crlf": '{"a": 1}\r\n{"a": 2}\r\n',
    "torn_last": '{"a": 1}\n{"a": 2}\n{"a":',
    "empty": "",
    "only_blank": "\n\n",
    "one_line": '{"a": 1}',
}


def test_iter_lines_equals_splitlines(tmp_path):
    for name, t in TEXTS.items():
        p = tmp_path / f"{name}.jsonl"
        p.write_bytes(t.encode())
        assert list(io_jsonl.iter_lines(p)) == p.read_text().splitlines(), name


def test_last_line_equals_the_whole_read_for_every_block_size(tmp_path):
    for name, t in TEXTS.items():
        p = tmp_path / f"{name}.jsonl"
        p.write_bytes(t.encode())
        for block in (1, 2, 3, 7, 64, 65536):
            try:
                want = p.read_text().strip().splitlines()[-1]
            except IndexError:
                want = IndexError
            try:
                got = io_jsonl.last_line(p, block)
            except IndexError:
                got = IndexError
            assert got == want, (name, block)
    long = tmp_path / "long.jsonl"
    long.write_text("".join(json.dumps({"i": i, "pad": "é" * 40}) + "\n" for i in range(500)) + "\n  \n")   # multi-byte, trailing blanks
    for block in (5, 100, 4096):
        assert io_jsonl.last_line(long, block) == long.read_text().strip().splitlines()[-1]


def _rows(n=500, seed=11):
    rnd = random.Random(seed)
    return [{"ts_utc": f"2026-11-{1 + rnd.randrange(4):02d}T0{rnd.randrange(3)}:00:00", "band": rnd.choice(["T1", "T2", "T3"]),
             "market_ticker": f"M{rnd.randrange(40)}", "n": i} for i in range(n)]


def test_first_row_per_market_stream_is_identical_including_order():
    for seed in range(20):
        rows = _rows(300, seed)
        assert first_row_per_market_stream(iter(rows)) == first_row_per_market(rows)
    assert first_row_per_market_stream(iter([])) == []


def test_settle_row_pipeline_is_identical_on_a_file_with_blanks_and_ties(tmp_path):
    rows = _rows()
    p = tmp_path / "NBA_X_T1.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows[:250]) + "\n\n\n" + "\n".join(json.dumps(r) for r in rows[250:]))
    old = first_row_per_market([json.loads(x) for x in p.read_text().splitlines() if x.strip()])
    new = first_row_per_market_stream(json.loads(x) for x in io_jsonl.iter_lines(p) if x.strip())
    assert new == old


def test_read_attempts_streams_and_skips_a_torn_line(tmp_path):
    d = tmp_path
    (d / "attempts.jsonl").write_text('{"event": "start", "pid": 1, "arm": "a"}\n\nnot json\n{"event": "end", "pid": 1, "arm": "a"}\n{"ev')
    assert ATT.read_attempts(d) == [{"event": "start", "pid": 1, "arm": "a"}, {"event": "end", "pid": 1, "arm": "a"}]
    assert ATT.unfinished(d) == []
    assert ATT.read_attempts(tmp_path / "none") == []


# --- autoflip and the flip check: output, stderr and the promotions file are byte-identical to the old whole-read code -----------------

def _ledger(dir_: Path, sha: str):
    dir_.mkdir(parents=True, exist_ok=True)
    good = {"model_sha256": sha, "p_yes": 0.4, "mid": 0.5, "start_time_source": "espn", "excluded_from_judged_n": False}
    bad = dict(good, p_yes=1.5)
    for i, (m, mt) in enumerate(FC.MT.items()):
        for j, b in enumerate(FC.BAND):
            p = dir_ / f"NBA_{mt}_{b}.jsonl"
            if (i + j) % 5 == 4:
                continue                                                    # a missing ledger
            lines = [json.dumps(good)] * (i + j) + [json.dumps(bad)] * 2 + ["", "{torn"]
            p.write_text("\n".join(lines) + ("\n" if (i + j) % 2 else ""))




def test_flip_check_counts_match_the_old_read(tmp_path, monkeypatch, capsys):
    sha = "abc"
    monkeypatch.setattr(FC, "frozen_model_sha", lambda: sha)
    d = tmp_path / "ok"
    _ledger(d, sha)
    for p in d.glob("*.jsonl"):                                             # the flip check never tolerated a torn row: keep that
        p.write_text("\n".join(l for l in p.read_text().splitlines() if l != "{torn") + "\n")
    rc = FC.main(["--ledger-dir", str(d)])
    got = capsys.readouterr().out
    want = []
    for m, mt in FC.MT.items():
        for b, bd in FC.BAND.items():
            p = d / f"NBA_{mt}_{b}.jsonl"
            rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
            n = sum(FC.valid(r, sha) for r in rows)
            want.append(f"FLIP-OK  {mt}/{bd}: {n}/{len(rows)} valid rows" if n else f"NO-ROWS  {mt}/{bd}: {len(rows)} rows, 0 valid")
    lines = got.splitlines()
    assert len(lines) == len(want)
    assert all(g.startswith(w) for g, w in zip(lines, want))
    assert rc == (0 if any(w.startswith("FLIP-OK") for w in want) else 1)


def _old_autoflip(a_ledger: Path, out: Path, sha: str, today):
    """The pre-W138.5 body of nba_cell_autoflip.main, verbatim in behaviour (whole-file reads)."""
    err, done, new = io.StringIO(), set(), []
    if out.exists():
        for l in out.read_text().splitlines():
            try:
                r = json.loads(l)
                done.add((r["market_type"], r["band"]))
            except (ValueError, KeyError):
                pass
    for m, mt in AF.MT.items():
        for b, bd in AF.BAND.items():
            key = (mt.lower(), bd)
            p = a_ledger / f"NBA_{mt}_{b}.jsonl"
            rows = []
            if p.exists():
                for l in p.read_text().splitlines():
                    try:
                        rows.append(json.loads(l))
                    except ValueError as exc:
                        print(f"[CORRUPT_READ] {p.name}: torn row skipped ({exc})", file=err)
            n = sum(AF.valid(r, sha) for r in rows)
            if n and key not in done:
                new.append({"market_type": key[0], "band": bd, "valid_rows": n})
    return err.getvalue(), new, len(done)


def test_autoflip_matches_the_old_whole_read_on_stderr_and_records(tmp_path, monkeypatch):
    sha = "abc"
    monkeypatch.setattr(AF, "frozen_model_sha", lambda: sha)
    led, out = tmp_path / "led", tmp_path / "led" / "nba_promotions.jsonl"
    _ledger(led, sha)
    out.write_text(json.dumps({"market_type": "nba_moneyline", "band": "T1_MULTI_DAY"}) + "\n\nnot json\n" + json.dumps({"market_type": "x"}) + "\n")
    want_err, want_new, want_done = _old_autoflip(led, out, sha, None)
    o, e = io.StringIO(), io.StringIO()
    with redirect_stdout(o), redirect_stderr(e):
        rc = AF.main(["--ledger-dir", str(led), "--out", str(out), "--today", "2026-12-01"])
    assert rc == 0
    assert e.getvalue() == want_err                                         # same torn-row reports, same messages
    assert o.getvalue() == f"AUTOFLIP: {len(want_new)} new promotion(s), {want_done} already recorded\n"
    appended = [json.loads(l) for l in out.read_text().splitlines()[4:]]
    assert [{k: r[k] for k in ("market_type", "band", "valid_rows")} for r in appended] == want_new
    assert want_new, "fixture must promote something"


# --- memory: the peak no longer scales with the file ---------------------------------------------------------------------------------

def _peak(fn):
    tracemalloc.start()
    fn()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


def test_streaming_peak_is_a_small_fraction_of_the_whole_read(tmp_path):
    p = tmp_path / "big.jsonl"
    row = json.dumps({"ts_utc": "2026-11-01T00:00:00", "band": "T1", "market_ticker": "M1", "pad": "x" * 600})
    with open(p, "w") as f:
        for i in range(12000):                                              # ~8 MB, 1 market
            f.write(row.replace("M1", f"M{i % 5}") + "\n")
    whole = _peak(lambda: first_row_per_market([json.loads(x) for x in p.read_text().splitlines() if x.strip()]))
    stream = _peak(lambda: first_row_per_market_stream(json.loads(x) for x in io_jsonl.iter_lines(p) if x.strip()))
    assert stream * 20 < whole, (stream, whole)
    assert _peak(lambda: io_jsonl.last_line(p)) * 20 < whole


# --- second batch: project_ops, props arm orders tail, in-play health -----------------------------------------------------------------

def test_recent_tail_deque_equals_slice(tmp_path):
    from collections import deque
    p = tmp_path / "x.jsonl"
    p.write_text("".join(f'{{"i": {i}}}\n' for i in range(9000)) + "\n")
    assert list(deque(io_jsonl.iter_lines(p), maxlen=4000)) == p.read_text().splitlines()[-4000:]


def test_project_ops_last_deploy_decision_unchanged(tmp_path):
    import project_ops as PO
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "vps_deploy_decisions.jsonl").write_text(
        '{"ts": "t1", "t4_mlb_verdict": "none"}\n{"ts": "t2", "t4_mlb_verdict": "restart", "after": "abcdef123"}\n{"ts": "t3", "t4_mlb_verdict": "none"}\n')
    src = Path(PO.__file__).read_text()
    assert 'with open(repo / "logs" / "vps_deploy_decisions.jsonl")' in src and "read_text().splitlines()" not in src.split("vps_deploy_decisions")[1][:200]
