"""W141.6: scripts/state_sizes_read.py lists big non-ledger state files and many-file directories; reads nothing, writes nothing."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("state_sizes_read", REPO / "scripts" / "state_sizes_read.py")
ssr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ssr)


def _tree(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "big.json").write_bytes(b"x" * 300_000)
    (tmp_path / "data" / "small.json").write_bytes(b"x" * 10)
    (tmp_path / "data" / "ledger.jsonl").write_bytes(b"x" * 900_000)      # ledgers are not state documents
    (tmp_path / "data" / "old.json.gz").write_bytes(b"x" * 900_000)
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "huge.json").write_bytes(b"x" * 900_000)         # skipped dir
    box = tmp_path / "raw" / "boxscore"
    box.mkdir(parents=True)
    for i in range(ssr.MANY_FILES + 3):
        (box / f"{i}.json").write_bytes(b"{}" * 50)
    return tmp_path


def test_lists_state_files_only_and_skips_ledgers_and_git(tmp_path):
    big, dirs, truncated = ssr.scan(_tree(tmp_path))
    assert [r for _, _, r in big] == [os.path.join("data", "big.json")]
    assert not truncated


def test_many_file_directory_is_counted(tmp_path):
    _, dirs, _ = ssr.scan(_tree(tmp_path))
    assert [(n, d) for n, _, _, d in dirs] == [(ssr.MANY_FILES + 3, os.path.join("raw", "boxscore"))]


def test_render_is_sorted_and_reports_truncation(tmp_path):
    text = ssr.render([(5, 60.0, "a.json"), (900, 7200.0, "b.json")], [], True)
    assert text.index("b.json") < text.index("a.json")
    assert "TRUNCATED" in text
    assert ssr.human(1536) == "1.5 KB" and ssr.age(7200) == "2.0h"


def test_wall_cap_truncates(tmp_path):
    _, _, truncated = ssr.scan(_tree(tmp_path), wall_cap_s=-1.0)
    assert truncated


def test_scan_changes_nothing(tmp_path):
    root = _tree(tmp_path)
    before = sorted((str(p), p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())
    ssr.scan(root)
    assert before == sorted((str(p), p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())
