"""The one-command session start and the short scan (SW-12, 2026-12-24)."""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import scan_brief  # noqa: E402
import session_start as S  # noqa: E402

Q = """# q
## NOW
**Data.** `exp_output/NBA_EVENTS`
| Block | Owns |
|---|---|
| 9.1 | new `src/a.py`, `src/gone.py`, `src/here.py` |
### W9.1 — ONE
```
PURPOSE: DEPTH D4. Do it. GG-7
END OF BLOCK
```
### W9.12 — TWELVE
```
PURPOSE: PLUMBING.
END OF BLOCK
```
"""


def test_block_is_found_exactly_with_its_owner_row(tmp_path):
    b = S.block_of(Q, "w9.1")
    assert b["id"] == "W9.1" and "ONE" in b["title"] and b["text"].endswith("END OF BLOCK") and "TWELVE" not in b["text"]
    assert S.block_of(Q, "W9.2") is None
    (tmp_path / "src").mkdir()
    (tmp_path / "src/here.py").write_text("")
    assert S.owned_missing(b["owns"], tmp_path) == ["src/gone.py"]


def _row(h, ids, text):
    return f"| {(datetime.now(timezone.utc) - timedelta(hours=h)).strftime('%Y-%m-%dT%H:%M:%SZ')} | {ids} | {text} |"


def test_running_and_finished_blocks():
    c = "\n".join([_row(5, "W9.1", "go"), _row(4, "TBD", "W9.2 go"), _row(3, "W9.1", "MERGED: NO — PR"), _row(90, "W9.3", "old")])
    assert set(S.open_claims(c)) == {"W9.2"}
    assert S.finished(c, "W9.1").endswith("MERGED: NO — PR") and S.finished(c, "W9.2") == ""


def test_data_is_looked_for_in_the_data_folder_and_an_old_copy_is_the_last_resort(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("COPIES_GH", "false")
    monkeypatch.delenv("MAC_DATA_DIR", raising=False)
    main, tree, other, data = tmp_path / "repo", tmp_path / "PM-worktrees/me", tmp_path / "PM-worktrees/other", tmp_path / "PM-data"
    for d in (main, tree, other / "exp_output/NBA_EVENTS", other / "exp_output/NHL", data / "store/exp_output/NHL"):
        d.mkdir(parents=True)
    m = {"release": "r1", "asset": "a.tar.gz", "files": [{"path": "exp_output/GONE/x.csv", "size": 1, "sha256": "0"}, {"path": "exp_output/sealed/s.csv", "size": 1, "sha256": "0"}]}
    (data / ".manifests").mkdir()
    (data / ".manifests/a.manifest.json").write_text(json.dumps(m))
    got = dict(S.data_places("see `exp_output/NBA_EVENTS`, exp_output/NHL, exp_output/GONE, exp_output/sealed and exp_output/NONE.", tree, main))
    assert got["exp_output/NHL"] == str(data / "store/exp_output/NHL")
    assert "private data repo (r1, 1 files)" in got["exp_output/GONE"] and got["exp_output/sealed"] is None and got["exp_output/NONE"] is None
    assert got["exp_output/NBA_EVENTS"].startswith(str(other)) and "going away" in got["exp_output/NBA_EVENTS"]


def test_scan_brief_keeps_alarms_and_drops_status_lines():
    t = "OPEN GAPS:\n  **Status:** OPEN\n  RED  a.md: stale\nLEDGER CHECK (x):\n  SUMMARY: 0 total violations\n  SUMMARY: 3 total violations\n  5 open / 9 total\n"
    b = scan_brief.brief(t)
    assert any("a.md" in x for x in b) and any("3 total" in x for x in b) and "gaps: 5 open / 9 total" in b and not any("0 total v" in x or "Status" in x for x in b)
    assert len(scan_brief.brief("\n".join(f"RED {i}" for i in range(99)))) == scan_brief.LIMIT + 1


def test_close_row_from_a_main_checkout_names_the_open_branch(tmp_path):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}

    def sh(cmd, cwd):
        return subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, env=env, timeout=60, check=True).stdout
    o, a = tmp_path / "o.git", tmp_path / "a"
    sh(f"git init -q --bare -b main {o} && git init -q -b main {a}", tmp_path)
    (a / "04_EXECUTION").mkdir()
    (a / "04_EXECUTION/SESSION_CLAIMS.md").write_text("| ts | ids | focus |\n")
    (a / "scripts").mkdir()
    (a / "scripts/close_session_claim.sh").write_text((ROOT / "scripts/close_session_claim.sh").read_text())
    sh(f"git remote add origin {o} && git add -A && git commit -qm s && git push -q origin main", a)
    sh("git checkout -qb session/1-w9-1-x && git commit -q --allow-empty -m w && git push -q origin HEAD && git checkout -q main", a)
    sh('bash scripts/close_session_claim.sh W9.1 done && bash scripts/close_session_claim.sh W9.12 other', a)
    rows = (a / "04_EXECUTION/SESSION_CLAIMS.md").read_text().splitlines()
    assert "MERGED: NO — branch `session/1-w9-1-x`" in rows[1] and "CLOSED" in rows[2]
