"""wave_preflight_check flags names that do not exist and passes names that do (W104 / W105)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("wpc", ROOT / "scripts" / "wave_preflight_check.py")
wpc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wpc)


def _run(tmp_path, body):
    f = tmp_path / "draft.md"
    f.write_text("## ▶ NOW — WAVE X\n" + body + "\n## Needs your decision\n")
    return wpc.main(["--text", str(f)])


def test_real_names_pass(tmp_path, capsys):
    assert _run(tmp_path, "Read `scripts/box_tasks.py` and scripts/muse_check.py; gap GG-2073.") == 0


def test_missing_script_and_switch_fail(tmp_path, capsys):
    rc = _run(tmp_path, "Extend `scripts/no_such_reader_zz.py` behind PM_NO_SUCH_SWITCH_ZZ; task no_such_zz_read.")
    out = capsys.readouterr().out
    assert rc == 1 and "no_such_reader_zz.py" in out and "PM_NO_SUCH_SWITCH_ZZ" in out and "no_such_zz_read" in out


def test_new_files_are_allowed(tmp_path, capsys):
    assert _run(tmp_path, "Build a new `scripts/brand_new_zz.py` + tests.") == 0
