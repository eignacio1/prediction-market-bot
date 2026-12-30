"""W184.1: the second copy. Made-up files only; no network, no server."""
import gzip
import importlib.util
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location("ledger_copy", Path(__file__).resolve().parents[1] / "scripts" / "ledger_copy.py")
lc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lc)

REL = "data/shadow/nba/rows.jsonl"


def _put(root: Path, rel: str, data: bytes) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return p


def _rows(n: int, tag: str = "a") -> bytes:
    return b"".join(json.dumps({"i": i, "tag": tag}).encode() + b"\n" for i in range(n))


def _kept(dest: Path) -> list:
    return sorted((dest / "files").rglob("*.kept"))


def test_pull_then_restore_matches_rows_and_checksum(tmp_path, capsys):
    root, dest, out = tmp_path / "box", tmp_path / "copy", tmp_path / "back"
    _put(root, REL, _rows(5000))
    _put(root, "logs/audit.jsonl.gz", gzip.compress(_rows(10)) + gzip.compress(_rows(7)))
    assert lc.pull(dest, None, root) == 0
    assert lc.restore(REL, dest, out) == 0
    assert (out / REL).read_bytes() == (root / REL).read_bytes()
    man = lc.load_manifest(dest)
    assert man["files"][REL]["rows"] == 5000
    assert man["files"]["logs/audit.jsonl.gz"]["rows"] == 17
    assert "MATCH" in capsys.readouterr().out
    assert lc.restore(REL, dest, out) == 1                              # never over an existing file


def test_a_damaged_copy_does_not_restore_as_match(tmp_path):
    root, dest = tmp_path / "box", tmp_path / "copy"
    _put(root, REL, _rows(100))
    lc.pull(dest, None, root)
    (dest / "files" / (REL + ".copy.gz")).write_bytes(gzip.compress(_rows(99)))
    assert lc.restore(REL, dest, tmp_path / "back") == 1


def test_only_changes_are_sent_and_an_appended_file_keeps_no_extra_version(tmp_path, capsys):
    root, dest = tmp_path / "box", tmp_path / "copy"
    p = _put(root, REL, _rows(50))
    lc.pull(dest, None, root)
    capsys.readouterr()
    lc.pull(dest, None, root)
    assert "copied 0 | unchanged 1" in capsys.readouterr().out
    with p.open("ab") as f:
        f.write(_rows(5, "b") + b'{"half')                              # a row still being written
    lc.pull(dest, None, root)
    assert lc.load_manifest(dest)["files"][REL]["rows"] == 55
    assert _kept(dest) == []
    lc.restore(REL, dest, tmp_path / "back")
    assert (tmp_path / "back" / REL).read_bytes() == _rows(50) + _rows(5, "b")


def test_a_rewritten_or_removed_source_deletes_nothing(tmp_path):
    root, dest = tmp_path / "box", tmp_path / "copy"
    p = _put(root, REL, _rows(50))
    lc.pull(dest, None, root)
    p.write_bytes(_rows(3, "z"))
    lc.pull(dest, None, root)
    (kept,) = _kept(dest)
    assert gzip.decompress(kept.read_bytes()) == _rows(50)
    p.unlink()
    lc.pull(dest, None, root)
    assert gzip.decompress((dest / "files" / (REL + ".copy.gz")).read_bytes()) == _rows(3, "z")


@pytest.mark.parametrize("rel", ["data/.env", "logs/.env.production", "data/keys/kalshi.pem", "data/kalshi.key", "logs/api_token.json",
                                 "exp_output/secrets/a.jsonl", "data/kalshi_private_key.txt", "logs/credentials.json"])
def test_secrets_are_refused(tmp_path, rel):
    _put(tmp_path, rel, b"x")
    with pytest.raises(SystemExit, match="REFUSED"):
        lc.send(tmp_path, rel, None)
    dest = tmp_path / "copy"
    lc.pull(dest, None, tmp_path)
    assert not list(dest.rglob("*.copy.gz"))


def test_a_private_key_under_a_dull_name_is_refused(tmp_path):
    _put(tmp_path, "data/notes.txt", b"-----BEGIN RSA PRIVATE KEY-----\nabc\n")
    with pytest.raises(SystemExit, match="private key"):
        lc.send(tmp_path, "data/notes.txt", None)


def test_symlinks_and_escapes_are_refused(tmp_path):
    (tmp_path / "outside").write_text("x")
    (tmp_path / "box" / "data").mkdir(parents=True)
    (tmp_path / "box" / "data" / "link.jsonl").symlink_to(tmp_path / "outside")
    for rel in ("data/link.jsonl", "data/../../outside", "src/a.py", "/etc/passwd"):
        with pytest.raises(SystemExit, match="REFUSED"):
            lc.send(tmp_path / "box", rel, None)


def test_outcomes_and_sealed_tables_never_leave(tmp_path):
    for rel in ("exp_output/sealed/net.json", "data/shadow/nhl/settled/s.jsonl", "exp_output/KALSHI_HISTORY/c.jsonl", "logs/cron.log"):
        _put(tmp_path, rel, b"x\n")
    _put(tmp_path, "exp_output/SOMETHING_NEW/rows.jsonl", b"x\n")
    dest = tmp_path / "copy"
    lc.pull(dest, None, tmp_path)
    assert list(lc.load_manifest(dest)["files"]) == ["exp_output/SOMETHING_NEW/rows.jsonl"]     # unknown folder = copied


@pytest.mark.parametrize("rel,sealed", [
    ("data/shadow/nhl_settled/a.jsonl", True), ("exp_output/X/settled/a.jsonl", True), ("exp_output/Sealed_x/a.json", True),
    ("exp_output/X/x_settled.jsonl", True), ("exp_output/X/SETTLED.JSONL", True),
    ("logs/arm_orders/orders.jsonl", False), ("exp_output/PREGAME_SHADOW/NFL.jsonl", False), ("logs/settle_run.jsonl", False)])
def test_one_sealed_rule(rel, sealed):
    assert lc.is_sealed(rel) is sealed
    assert lc.classify(rel) == ("sealed" if sealed else "copy")


def test_the_rule_is_written_once():
    import ast
    d = Path(__file__).resolve().parents[1] / "scripts"
    made = {n: [f.name for f in ast.walk(ast.parse((d / n).read_text())) if isinstance(f, ast.FunctionDef) and f.name == "is_sealed"]
            for n in ("ledger_copy.py", "data_store.py", "server_backup.py", "copies.py", "price_keep.py")}
    assert {n for n, f in made.items() if f} == {"ledger_copy.py"}


def test_a_missed_copy_is_an_alarm(tmp_path):
    root, dest = tmp_path / "box", tmp_path / "copy"
    assert lc.status(dest)[0] is False
    _put(root, REL, _rows(1))
    lc.pull(dest, None, root)
    now = datetime.now(timezone.utc)
    assert lc.status(dest, now)[0] is True
    ok, line = lc.status(dest, now + timedelta(days=9))
    assert not ok and line.startswith("ALARM")


def test_one_file_pull_does_not_count_as_a_complete_copy(tmp_path):
    root, dest = tmp_path / "box", tmp_path / "copy"
    _put(root, REL, _rows(1))
    assert lc.pull(dest, None, root, only=REL) == 0
    assert lc.status(dest)[0] is False


def test_check_round_trips_without_writing(tmp_path):
    _put(tmp_path, REL, _rows(1000))
    before = sorted(tmp_path.rglob("*"))
    res = lc.check(tmp_path, REL)
    assert res["round_trip"] == "MATCH" and res["rows"] == 1000
    assert sorted(tmp_path.rglob("*")) == before


def test_remote_command_quotes_the_name():
    cmd = lc.command("box", None, ["send", "data/a b;rm.jsonl"])
    assert cmd[:2] == ["ssh", "box"] and "'data/a b;rm.jsonl'" in cmd[2]
