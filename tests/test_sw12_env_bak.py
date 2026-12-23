"""The old .env copy is deleted only when the live file holds all of it, and no value is ever printed."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "ops"))
import env_bak as eb  # noqa: E402


def _rig(tmp_path, old, live):
    (tmp_path / eb.NAME).write_text(old)
    (tmp_path / ".env").write_text(live)
    (tmp_path / ".env.bak_other").write_text("X=1\n")
    return tmp_path


def test_contained_copy_is_removed_and_nothing_else(tmp_path, capsys):
    r = _rig(tmp_path, "# c\nA_NAME=sekret1\n", "A_NAME=sekret1\nB_NAME=2\n")
    assert eb.main(["check"], r) == 0 and (r / eb.NAME).exists()
    assert eb.main(["remove"], r) == 0 and not (r / eb.NAME).exists()
    assert (r / ".env").exists() and (r / ".env.bak_other").exists() and "sekret1" not in capsys.readouterr().out


def test_a_missing_or_changed_setting_refuses(tmp_path, capsys):
    for live in ("B_NAME=2\n", "A_NAME=changed\n"):
        r = _rig(tmp_path, "A_NAME=sekret1\n", live)
        assert eb.main(["remove"], r) == 1 and (r / eb.NAME).exists()
    out = capsys.readouterr().out
    assert "A_NAME" in out and "sekret1" not in out and "changed" not in out
