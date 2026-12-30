"""GG-2197: the server backup, on made-up files. No network, no ssh, no GitHub: the uploads are a folder and the server is a local process."""
import gzip
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import server_backup as sb  # noqa: E402

NIGHT = datetime(2026, 12, 30, 6, 0, tzinfo=timezone.utc)            # 10 PM Pacific
LOG = "logs/arm_orders/orders.jsonl"


def rows(a, b):
    return "".join(json.dumps({"n": i, "p": 0.41, "t": "KXNBAGAME-X"}) + "\n" for i in range(a, b))


@pytest.fixture()
def box(tmp_path):
    r = tmp_path / "server"
    for rel, body in {LOG: rows(0, 5000), "exp_output/PREGAME_SHADOW/A.jsonl": rows(0, 300), "logs/audit.db": "x" * 5000, "logs/empty.jsonl": "",
                      "logs/cron.log": "not a record", "exp_output/PREGAME_SHADOW/settled/A.jsonl": "outcome", "exp_output/sealed/t.json": "sealed",
                      "data/.env": "KEY=1", "data/shadow/api_token.json": "secret"}.items():
        p = r / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
    with gzip.open(r / "logs/old.jsonl.gz", "wt") as z:
        z.write(rows(0, 50))
    (r / "logs/link.jsonl").symlink_to(r / LOG)
    return r


class World:
    def __init__(self, tmp_path, box):
        self.box, self.t, self.up, self.work, self.d = box, NIGHT, tmp_path / "uploads", tmp_path / "work", tmp_path / "state"
        self.work.mkdir()
        self.cmd = [sys.executable, "-c", "import sys; sys.path.insert(0, %r); import server_backup as sb; from pathlib import Path; sb.window_open = lambda *a, **k: True; "
                    "sys.exit(sb.serve(Path(%r), sys.stdin.buffer, sys.stdout.buffer))" % (str(ROOT / "scripts"), str(box))]

    def pull(self, **kw):
        kw.setdefault("clock", lambda: self.t)
        return sb.pull(self.cmd, sb.State(self.d), sb.Releases(folder=self.up), self.work, now=self.t, **kw)

    def next_day(self):
        self.t += timedelta(days=1)

    def back(self, rel, name="out"):
        out = self.work / name
        r = sb.restore(rel, sb.State(self.d), sb.Releases(folder=self.up), out, self.work / f"cache-{name}")
        return (out / rel).read_bytes(), r


@pytest.fixture()
def w(tmp_path, box):
    return World(tmp_path, box)


def append(p, text):
    with p.open("a") as f:
        f.write(text)
    os.utime(p, ns=(p.stat().st_atime_ns, p.stat().st_mtime_ns + 10**9))


def test_first_backup_holds_the_records_and_nothing_secret_or_sealed(w):
    assert w.pull() == 0
    held = set(sb.State(w.d).files)
    assert held == {LOG, "exp_output/PREGAME_SHADOW/A.jsonl", "logs/audit.db", "logs/empty.jsonl", "logs/old.jsonl.gz"}
    for i, rel in enumerate(sorted(held)):
        assert w.back(rel, f"o{i}")[0] == (w.box / rel).read_bytes()


def test_only_new_bytes_are_sent_and_the_whole_file_comes_back(w):
    w.pull()
    first = sum(p.stat().st_size for p in w.up.iterdir())
    for k in range(3):
        w.next_day()
        append(w.box / LOG, rows(5000 + k, 5001 + k))
        assert w.pull() == 0
    v = sb.State(w.d).files[LOG][-1]
    assert [s[2:4] for s in v["segs"]][0][0] == 0 and len(v["segs"]) == 4 and v["rows"] == 5003
    assert sum(p.stat().st_size for p in w.up.iterdir()) - first < 40_000            # three small tars, not three copies
    assert w.back(LOG)[0] == (w.box / LOG).read_bytes()


def test_nothing_changed_uploads_nothing(w):
    w.pull()
    n = len(list(w.up.iterdir()))
    w.next_day()
    assert w.pull() == 0 and len(list(w.up.iterdir())) == n
    assert sb.State(w.d).good["last_complete_utc"].startswith("2026-12-31")


def test_a_rewritten_file_is_sent_whole_and_the_old_version_stays(w):
    w.pull()
    old = (w.box / LOG).read_bytes()
    w.next_day()
    (w.box / LOG).write_text(rows(7, 6000))
    assert w.pull() == 0
    s = sb.State(w.d)
    assert len(s.files[LOG]) == 2 and w.back(LOG)[0] == (w.box / LOG).read_bytes()
    s.files[LOG] = s.files[LOG][:1]                                  # the version before it still restores
    sb.restore(LOG, s, sb.Releases(folder=w.up), w.work / "older", w.work / "c2")
    assert (w.work / "older" / LOG).read_bytes() == old


def test_a_shorter_file_never_replaces_the_longer_one(w):
    w.pull()
    w.next_day()
    (w.box / LOG).write_text(rows(0, 10))
    w.pull()
    assert [v["rows"] for v in sb.State(w.d).files[LOG]] == [5000, 10]


def test_a_file_that_leaves_the_server_is_kept(w):
    w.pull()
    os.rename(w.box / LOG, w.box / "logs/moved.jsonl")
    body = (w.box / "logs/moved.jsonl").read_bytes()
    w.next_day()
    assert w.pull() == 0
    s = sb.State(w.d)
    assert s.good["gone_from_server"] == 1 and w.back(LOG)[0] == body


def test_half_a_last_line_waits_then_is_taken_when_nobody_finishes_it(w):
    append(w.box / LOG, '{"n": 50')
    w.pull()
    assert sb.State(w.d).files[LOG][-1]["rows"] == 5000 and w.back(LOG)[0] == rows(0, 5000).encode()
    w.next_day()
    assert w.pull() == 0
    assert w.back(LOG, "later")[0] == (w.box / LOG).read_bytes()


def test_a_long_chain_is_sent_whole_again(w, monkeypatch):
    monkeypatch.setattr(sb, "MAX_SEGS", 3)
    w.pull()
    for k in range(4):
        w.next_day()
        append(w.box / LOG, rows(k, k + 1))
        w.pull()
    s = sb.State(w.d).files[LOG]
    assert len(s[-1]["segs"]) <= 3 and w.back(LOG)[0] == (w.box / LOG).read_bytes()


def test_a_damaged_upload_records_nothing(w, monkeypatch):
    real = sb.Releases.download

    def bad(self, asset, to):
        p = real(self, asset, to)
        b = bytearray(p.read_bytes())
        b[700] ^= 1
        p.write_bytes(bytes(b))
        return p
    monkeypatch.setattr(sb.Releases, "download", bad)
    with pytest.raises(sb.Failed, match="came back different"):
        w.pull()
    assert not sb.State(w.d).files and "last_complete_utc" not in sb.State(w.d).good


def test_a_broken_connection_records_only_what_was_proven(w):
    w.cmd = [sys.executable, "-c", "import sys,subprocess; b=sys.stdin.buffer.read(); r=subprocess.run(%r, input=b, capture_output=True).stdout; "
             "sys.stdout.buffer.write(r if b'\"list\"' in b else r[:len(r)//2])" % (w.cmd,)]
    with pytest.raises((sb.Failed, ValueError)):
        w.pull()
    assert "last_complete_utc" not in sb.State(w.d).good


def test_many_parts_each_recorded_and_restorable(w):
    for i in range(12):
        (w.box / f"logs/r{i}.db").write_bytes(os.urandom(40_000))
    assert w.pull(pack_max=100_000) == 0
    assert len(list(w.up.iterdir())) > 3
    assert w.back("logs/r7.db")[0] == (w.box / "logs/r7.db").read_bytes()


def test_a_key_inside_a_record_is_held_back_and_reported(w):
    (w.box / "logs/oops.jsonl").write_text('{"a": "ghp_' + "a" * 36 + '"}\n')
    assert w.pull() == 1
    s = sb.State(w.d)
    assert "logs/oops.jsonl" not in s.files and s.good["skipped"] == ["logs/oops.jsonl"] and LOG in s.files


def test_the_server_is_read_only_at_night(box):
    import io
    day = datetime(2026, 12, 30, 18, 0, tzinfo=timezone.utc)         # 10 AM Pacific
    out = io.BytesIO()
    assert sb.serve(box, io.BytesIO(b'{"op":"list"}\n'), out, now=day) == 1 and b"closed" in out.getvalue() and b"orders" not in out.getvalue()
    for h, ok in ((3, False), (4, True), (15, True), (16, False)):   # 7 PM, 8 PM, 7 AM, 8 AM in winter
        assert sb.window_open(datetime(2026, 12, 30, h, 0, tzinfo=timezone.utc)) is ok
    assert sb.window_open(datetime(2027, 7, 1, 3, 0, tzinfo=timezone.utc)) and not sb.window_open(datetime(2027, 7, 1, 15, 0, tzinfo=timezone.utc))      # summer time
    assert not sb.window_open(datetime(2026, 12, 30, 15, 50, tzinfo=timezone.utc), sb.STOP_MARGIN)


def test_a_late_start_reads_nothing(w):
    w.t = datetime(2026, 12, 30, 17, 0, tzinfo=timezone.utc)
    w.cmd = ["false"]
    assert w.pull() == 1 and not w.d.exists()


def test_stops_at_eight_and_is_not_called_complete(w, monkeypatch):
    monkeypatch.setattr(sb, "BATCH_FILES", 1)
    assert w.pull(clock=lambda: datetime(2026, 12, 30, 15, 55, tzinfo=timezone.utc)) == 1
    s = sb.State(w.d)
    assert list(s.files) == [LOG] and "last_complete_utc" not in s.good             # the order log goes first
    w.next_day()
    assert w.pull() == 0 and len(sb.State(w.d).files) == 5


def test_the_server_side_runs_nothing_else_and_leaves_the_folder(box):
    import io
    out = io.BytesIO()
    sb.serve(box, io.BytesIO(b'{"op":"rm -rf /"}\n'), out, now=NIGHT)
    assert b"only list and send" in out.getvalue()
    for rel in ("../../etc/passwd", "data/.env", "exp_output/sealed/t.json", "logs/link.jsonl", "exp_output/PREGAME_SHADOW/settled/A.jsonl", "src/x.py"):
        out = io.BytesIO()
        sb.serve(box, io.BytesIO(b'{"op":"send"}\n' + json.dumps({"rel": rel, "size": 9}).encode() + b"\n"), out, now=NIGHT)
        assert json.loads(out.getvalue().splitlines()[0])["ok"] is False


def test_serve_writes_nothing_on_the_server(w):
    def look():
        return {str(p): (p.lstat().st_size, p.lstat().st_mtime_ns) for p in w.box.rglob("*")}
    before = look()
    w.pull()
    assert look() == before


def test_restore_test_passes_then_fails_when_an_upload_is_lost(w):
    w.pull()
    assert sb.restore_test(sb.State(w.d), sb.Releases(folder=w.up), w.work, now=w.t) == 0
    assert LOG in sb.State(w.d).good["last_restore_files"]
    for p in w.up.iterdir():
        p.unlink()
    was = sb.State(w.d).good["last_restore_utc"]
    assert sb.restore_test(sb.State(w.d), sb.Releases(folder=w.up), w.work, now=w.t + timedelta(days=7)) == 1
    assert sb.State(w.d).good["last_restore_utc"] == was


def test_the_alarm():
    now = NIGHT
    good = {"last_complete_utc": (now - timedelta(hours=20)).isoformat(), "last_restore_utc": (now - timedelta(days=3)).isoformat(), "files": 5}
    assert sb.judge(good, now)[0]
    assert sb.judge({}, now) == (False, sb.judge({}, now)[1]) and "never" in sb.judge({}, now)[1]
    assert not sb.judge({**good, "last_complete_utc": (now - timedelta(hours=49)).isoformat()}, now)[0]
    assert not sb.judge({**good, "last_restore_utc": (now - timedelta(days=10)).isoformat()}, now)[0]
    assert not sb.judge({**good, "skipped": ["logs/x"]}, now)[0]


def test_the_second_start_of_the_night_does_nothing(w):
    w.pull()
    w.t += timedelta(hours=6)
    w.cmd = ["false"]
    assert w.pull() == 0


def test_uploads_are_never_replaced_or_deleted():
    text = (ROOT / "scripts/server_backup.py").read_text()
    assert '"delete"' not in text and '"upload", t, str(p)' in text and 'upload", t, str(p), "--clobber' not in text
    s = sb.Releases()
    assert s.repo == "eignacio1/prediction-market-data" and s.tag("server-20261230T060000Z-part01.tar") == "server-2026-12"


def test_every_piece_is_checked_on_restore(w):
    w.pull()
    s = sb.State(w.d)
    s.files[LOG][-1]["sha256"] = hashlib.sha256(b"other").hexdigest()
    with pytest.raises(sb.Failed, match="does not match"):
        sb.restore(LOG, s, sb.Releases(folder=w.up), w.work / "o", w.work / "c")
    assert not (w.work / "o" / LOG).exists()


def test_index_is_pushed_after_every_proven_upload(w, tmp_path):
    origin, clone = tmp_path / "o.git", tmp_path / "clone"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
    subprocess.run(["git", "clone", "-q", str(origin), str(clone)], check=True, capture_output=True)
    for k, v in (("user.name", "t"), ("user.email", "t@t"), ("push.default", "current")):
        subprocess.run(["git", "-C", str(clone), "config", k, v], check=True)
    subprocess.run(["git", "-C", str(clone), "checkout", "-q", "-B", "main"], check=True)
    w.d = clone / "server_backup"
    w.d.mkdir()
    assert w.pull(commit=True) == 0
    shown = subprocess.run(["git", "-C", str(origin), "show", "main:server_backup/last_good.json"], capture_output=True, text=True).stdout
    assert json.loads(shown)["last_complete_utc"]


# --------------------------------------------------------------------------------------------------------------- sealed, held back out loud
SEALED = ("data/shadow/nhl_settled/a.jsonl", "exp_output/X/settled/b.jsonl", "exp_output/Sealed_x/c.json", "exp_output/X/x_settled.jsonl")


def put_sealed(box):
    for rel in SEALED:
        (box / rel).parent.mkdir(parents=True, exist_ok=True)
        (box / rel).write_text("SECRET-RESULT\n")


def test_sealed_names_are_held_back_and_counted_and_the_order_log_is_still_copied(w, capsys):
    put_sealed(w.box)
    assert w.pull() == 0
    state, out = sb.State(w.d), capsys.readouterr().out
    assert LOG in state.files and w.back(LOG)[0] == (w.box / LOG).read_bytes()
    assert not [r for r in state.files if sb.lc.is_sealed(r)]
    assert "HELD BACK, sealed: 6 files in 6 folder(s)" in out                         # these four and the two the made-up server always has
    for rel in SEALED:
        assert f"     1  {os.path.dirname(rel)}/\n" in out
    assert "SECRET-RESULT" not in out and "x_settled.jsonl" not in out
    assert "compute_again 1, secret 2, symlink 1" in out                               # nothing is left out without a number
    assert state.good["held_back"]["held"] == {"sealed": 6, "compute_again": 1, "secret": 2, "symlink": 1}


def test_a_sealed_file_is_refused_even_when_asked_for_by_name(w):
    put_sealed(w.box)
    for rel in SEALED:
        with pytest.raises(SystemExit, match="REFUSED"):
            sb.lc.resolve(w.box, rel)


def test_an_older_reader_on_the_server_cannot_get_a_sealed_file_past_us(w, monkeypatch, capsys):
    rows_ = [{"rel": r, "size": 1, "mtime_ns": 1} for r in (*SEALED, LOG)]
    old = "import sys, json; [print(json.dumps(x)) for x in %r]" % (rows_ + [{"end": len(rows_)}])
    got, held = sb.listing([sys.executable, "-c", old])
    sb.say_held(held)
    out = capsys.readouterr().out
    assert [x["rel"] for x in got] == [LOG] and "sealed: 4 files" in out and "older" in out
