"""W159.5 (GG-2037): the PREPARED, NEVER-APPLIED flip patches in 12_EXPLORATORY/nfl_inplay_switch/patches/ stay applicable and safe.

The patches are the window's switch-on for the NFL in-play cells (EXP-NFLINPLAY-002 T5, EXP-NFLINPLAY-003 ARITH), one per green evening:
  flip_1_capture.patch            PM_NFL_INPLAY_SOURCE=apisports (captures only, no price)
                                  (the installer's REPLACE path and the named task landed on their own in W172.7, GG-2080)
  flip_2_timer_<unit>.patch       PM_NFL_INPLAY_TIMER=<unit> + the 4 T5 cells SHADOW (+ the pin that counts them)
  flip_3_arith_<unit>.patch       PM_NFL_INPLAY_ARITH_SOURCE=apisports
  flip_k_kalshi.patch             PM_NFL_INPLAY_SOURCE=kalshi + the 4 T5 cells SHADOW (W176.1, EXP-NFLINPLAY-004): an ALTERNATIVE to
                                  the API-Sports chain, not a stage of it; once it has landed the chain tests are skipped.
This test copies the CURRENT versions of every file the patches touch into a temp dir, applies the chain, and checks what would run:
the env the runner would read, the registry mirror, and the installer on a fake crontab (replace, never duplicate). It fails if main drifts
under a patch (regenerate it) -- that failure is the point. Nothing here touches the repo's files, the box or the crontab.

STAGE-AWARE: the repo's own cron line says how far the chain has been applied (0 none, 1 SOURCE, 2 +TIMER, 3 +ARITH). Only patches for LATER
stages are applied here; a test whose subject has already landed is skipped, so the window applies a stage, merges it, and this file stays green.
"""
from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PATCHES = ROOT / "12_EXPLORATORY" / "nfl_inplay_switch" / "patches"
CRON = "deploy/cron.nfl_inplay"
REG = "02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml"
KEY = 'key = "cron|*/2 17-23,0-6 * * *|scripts/run_nfl_inplay_shadow.py"'
CUT = "nice -n 10"
STAGE1_FILES = [REG, CRON, "scripts/box_tasks.py", "scripts/nfl_inplay_install.py", "tests/test_box_tasks.py"]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))


def _touched() -> list[str]:
    out: set[str] = set(STAGE1_FILES)
    for p in PATCHES.glob("*.patch"):
        out |= set(re.findall(r"^diff --git a/(\S+) b/", p.read_text(), re.M))
    return sorted(out)


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _apply(tree: Path, patch: Path) -> None:
    r = subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=tree, capture_output=True, text=True)
    assert r.returncode == 0, f"{patch.name} no longer applies to main: {r.stderr.strip()} -- regenerate the patch chain (W159.5 handoff)"


def _cron_line(tree: Path) -> str:
    return next(l for l in (tree / CRON).read_text().splitlines() if l.strip() and not l.startswith("#") and "run_nfl_inplay_shadow.py" in l)


def _registry_command(tree: Path) -> str:
    t = (tree / REG).read_text()
    i = t.index(KEY)
    j = t.index('\ncommand = "', i) + len('\ncommand = "')
    raw = t[j:t.index('"\n', j)]
    return raw.replace("\\\\", "\x00").replace('\\"', '"').replace("\x00", "\\")


def _cmd(line: str) -> str:
    return " ".join(line.split()[5:])


def _env(line: str) -> dict:
    from nfl_inplay_rows_read import installed_env       # the readback parses what the patches write
    e = installed_env(line)
    e.pop("_lines", None)
    return {k: next(iter(v)) for k, v in e.items()}


def _stage_of(env: dict) -> int:
    return 3 if "PM_NFL_INPLAY_ARITH_SOURCE" in env else 2 if "PM_NFL_INPLAY_TIMER" in env else 1 if "PM_NFL_INPLAY_SOURCE" in env else 0


def _repo_line() -> str:
    return next(l for l in (ROOT / CRON).read_text().splitlines() if l.strip() and not l.startswith("#") and "run_nfl_inplay_shadow.py" in l)


STAGE = _stage_of(_env(_repo_line()))
KALSHI_LANDED = _env(_repo_line()).get("PM_NFL_INPLAY_SOURCE") == "kalshi"
if KALSHI_LANDED:
    STAGE = 0                                # 12-24: the fixture reverses that patch, so every test still runs on the pre-switch files


def _need(name: str) -> Path:
    p = PATCHES / name
    if not p.exists():
        pytest.skip(f"{name} was removed after it landed")
    return p


def _to_stage1(tree: Path) -> None:
    if STAGE == 0:
        _apply(tree, _need("flip_1_capture.patch"))


PIN = "tests/test_pregame_shadow_framework.py"


def _restore_chain_pin(tree: Path) -> None:
    """W180.6: the shadow-count pin moved for cells that have nothing to do with this chain. Put the temp copy's pin line back to the one the
    patch chain was cut against (flip_k_kalshi's added line), so the chain is still tested against every other file as it is today."""
    k = PATCHES / "flip_k_kalshi.patch"
    if not KALSHI_LANDED or not k.exists() or not (tree / PIN).exists():
        return
    was = next(l[1:] for l in k.read_text().splitlines() if l.startswith("+    assert len(cells_by_status(CellStatus.SHADOW))"))
    lines = (tree / PIN).read_text().split("\n")
    (tree / PIN).write_text("\n".join(was if l.startswith("    assert len(cells_by_status(CellStatus.SHADOW))") else l for l in lines))


@pytest.fixture()
def tree(tmp_path):
    for rel in _touched():
        dst = tmp_path / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / rel, dst)
    _restore_chain_pin(tmp_path)
    if KALSHI_LANDED:
        r = subprocess.run(["git", "apply", "-R", "--whitespace=nowarn", str(PATCHES / "flip_k_kalshi.patch")], cwd=tmp_path,
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
    return tmp_path


def test_the_patch_set_is_a_subset_of_the_chain():
    names = {p.name for p in PATCHES.glob("*.patch")}
    assert names <= {"flip_1_capture.patch", "flip_2_timer_elapsed.patch", "flip_2_timer_remaining.patch",
                     "flip_3_arith_elapsed.patch", "flip_3_arith_remaining.patch", "flip_k_kalshi.patch"}
    if STAGE == 0:
        assert names == {"flip_k_kalshi.patch", "flip_1_capture.patch", "flip_2_timer_elapsed.patch", "flip_2_timer_remaining.patch",
                         "flip_3_arith_elapsed.patch", "flip_3_arith_remaining.patch"}


def test_the_registry_mirrors_the_cron_line_at_every_stage(tree):
    c = _cmd(_cron_line(tree))
    assert _registry_command(tree) == c[:c.index(CUT) + len(CUT)]
    if STAGE == 0:
        assert "PM_NFL_INPLAY=1 BOT_ENV=paper" in c and "PM_NFL_INPLAY_SOURCE" not in c        # nothing is switched on yet


@pytest.mark.parametrize("unit", ["remaining", "elapsed"])
def test_each_stage_changes_exactly_one_token_run_in_the_expected_order(tree, unit):
    runner = _load("run_nfl_inplay_shadow_w159_5", ROOT / "scripts" / "run_nfl_inplay_shadow.py")
    if STAGE >= 2 and _env(_repo_line())["PM_NFL_INPLAY_TIMER"] != unit:
        pytest.skip("the repo already declared the other unit")
    chain = [(1, "flip_1_capture.patch", {"PM_NFL_INPLAY_SOURCE": "apisports"}, "PM_NFL_INPLAY_SOURCE=apisports "),
             (2, f"flip_2_timer_{unit}.patch", {"PM_NFL_INPLAY_TIMER": unit}, f"PM_NFL_INPLAY_TIMER={unit} "),
             (3, f"flip_3_arith_{unit}.patch", {"PM_NFL_INPLAY_ARITH_SOURCE": "apisports"}, "PM_NFL_INPLAY_ARITH_SOURCE=apisports ")]
    todo = [c for c in chain if c[0] > STAGE]
    if not todo:
        pytest.skip("the chain is fully applied")
    prev = _cron_line(tree)
    want = {**_env(prev), "BOT_ENV": "paper"}
    for _, name, add, token in todo:
        _apply(tree, _need(name))
        line = _cron_line(tree)
        assert line.count(token) == 1 and line.replace(token, "", 1) == prev, f"{name}: more than the one token changed"
        want = {**want, **add}
        assert {**_env(line), "BOT_ENV": "paper"} == want
        c = _cmd(line)
        assert _registry_command(tree) == c[:c.index(CUT) + len(CUT)], f"{name}: registry command no longer mirrors the cron line"
        assert sum(1 for l in (tree / CRON).read_text().splitlines() if "run_nfl_inplay_shadow.py" in l and not l.startswith("#")) == 1
        prev = line
    if todo[-1][0] == 3:
        env = _env(_cron_line(tree))
        assert runner.enabled(env) and runner.source(env) == "apisports" and runner.arith_on(env) is True
        assert env["PM_NFL_INPLAY_TIMER"] == unit


def test_stage_by_stage_what_the_runner_reads(tree):
    if STAGE != 0:
        pytest.skip("stage 1 has landed")
    runner = _load("run_nfl_inplay_shadow_w159_5b", ROOT / "scripts" / "run_nfl_inplay_shadow.py")
    _apply(tree, _need("flip_1_capture.patch"))
    e1 = _env(_cron_line(tree))
    assert runner.source(e1) == "apisports" and not runner.arith_on(e1) and "PM_NFL_INPLAY_TIMER" not in e1   # captures, no price
    _apply(tree, _need("flip_2_timer_remaining.patch"))
    e2 = _env(_cron_line(tree))
    assert e2["PM_NFL_INPLAY_TIMER"] == "remaining" and not runner.arith_on(e2)
    _apply(tree, _need("flip_3_arith_remaining.patch"))
    assert runner.arith_on(_env(_cron_line(tree)))


def test_stage_2_promotes_the_four_t5_cells_and_moves_the_pin(tree):
    if STAGE >= 2:
        pytest.skip("stage 2 has landed")
    _to_stage1(tree)
    _apply(tree, _need("flip_2_timer_remaining.patch"))
    s = (tree / "src/prediction_market_bot/c5_execution/market_type_registry.py").read_text()
    assert re.search(r"^for _mt in _NFL_FAMILIES:\n    promote_cell_status\(_mt, ExecutionBand\.T5_LATE_GAME, CellStatus\.SHADOW, "
                     r'superseding_reference="EXP-NFLINPLAY-002"\)', s, re.M)
    pin = (tree / "tests/test_pregame_shadow_framework.py").read_text()
    assert "assert len(cells_by_status(CellStatus.SHADOW)) == 80  # W159.5: +4 NFL T5" in pin


def test_the_named_task_runs_the_installer_and_is_listed_as_install_class(tree):
    _to_stage1(tree)
    bt = _load("box_tasks_w159_5", tree / "scripts" / "box_tasks.py")
    assert bt.TASKS["nfl_inplay_switch_install"] == bt.TASKS["nfl_inplay_install"]       # same code, a different NAME to approve
    assert '"nfl_inplay_install", "nfl_inplay_switch_install", "nfl_inplay_uninstall"' in (tree / "tests/test_box_tasks.py").read_text()


def test_installer_replaces_the_block_never_duplicates(tree, capsys):
    rr = pytest.importorskip("runtime_registry")
    _to_stage1(tree)
    inst = _load("nfl_inplay_install_w159_5", tree / "scripts" / "nfl_inplay_install.py")
    new_conf = (tree / CRON).read_text()
    new_line = _cron_line(tree)
    old_line = new_line.replace("PM_NFL_INPLAY_SOURCE=apisports ", "", 1)                # the stage-0 line, as installed 11-26
    old_conf = new_conf.replace(new_line, old_line)
    assert old_line != new_line and "PM_NFL_INPLAY_SOURCE=apisports" in new_line
    other = ["MAILTO=ops", "*/5 * * * * echo keep-one", "0 3 * * * echo keep-two"]
    box = {"tab": "\n".join(other[:2] + [inst.BEGIN, old_line, inst.END] + other[2:]) + "\n"}
    green = lambda: {"budget": "GREEN", "head": "h", "as_of": "t"}                                  # noqa: E731
    reg = rr.load()

    def run(conf):
        return inst.install(live_fn=green, read=lambda: box["tab"], write=lambda t: box.__setitem__("tab", t),
                            backup=lambda c: "/tmp/backup", conf_text=conf, reg=reg)

    assert run(old_conf) == 0 and "ALREADY INSTALLED" in capsys.readouterr().out and box["tab"].count(old_line) == 1
    assert run(new_conf) == 0
    out = capsys.readouterr().out
    assert "REPLACED" in out and "ERROR" not in out
    tab = box["tab"].splitlines()
    assert sum("run_nfl_inplay_shadow.py" in l for l in tab) == 1 and old_line not in tab and new_line in tab
    assert all(o in tab for o in other) and tab.count(inst.BEGIN) == 1 and tab.count(inst.END) == 1
    assert run(new_conf) == 0 and "ALREADY INSTALLED" in capsys.readouterr().out                    # idempotent
    # a RED budget still refuses a replace (Hard Rule 14: the flip changes a live component)
    box["tab"] = "\n".join([inst.BEGIN, old_line, inst.END]) + "\n"
    red = lambda: {"budget": "RED", "reasons": ["STALE something_else: no write found"], "head": "h", "as_of": "t"}   # noqa: E731
    before = box["tab"]
    assert inst.install(live_fn=red, read=lambda: box["tab"], write=lambda t: box.__setitem__("tab", t),
                        backup=lambda c: "/tmp/backup", conf_text=new_conf, reg=reg) == 0
    assert "REFUSED" in capsys.readouterr().out and box["tab"] == before
    # the install path with no block at all is unchanged (first install)
    box["tab"] = "\n".join(other) + "\n"
    assert run(new_conf) == 0 and "INSTALLED: 1 in-play line(s) appended" in capsys.readouterr().out


def test_the_kalshi_patch_is_one_token_and_the_runner_reads_it(tree):
    if STAGE != 0:
        pytest.skip("a source has already landed")
    runner = _load("run_nfl_inplay_shadow_w176_1", ROOT / "scripts" / "run_nfl_inplay_shadow.py")
    prev = _cron_line(tree)
    _apply(tree, _need("flip_k_kalshi.patch"))
    line = _cron_line(tree)
    assert line.count("PM_NFL_INPLAY_SOURCE=kalshi ") == 1 and line.replace("PM_NFL_INPLAY_SOURCE=kalshi ", "", 1) == prev
    c = _cmd(line)
    assert _registry_command(tree) == c[:c.index(CUT) + len(CUT)]
    env = _env(line)
    assert runner.enabled(env) and runner.source(env) == "kalshi" and not runner.arith_on(env)


def test_the_landed_line_is_the_kalshi_line_and_its_registry_mirror():
    if not KALSHI_LANDED:
        assert "PM_NFL_INPLAY_SOURCE" not in _repo_line() or STAGE >= 1
        return
    c = _cmd(_repo_line())
    assert c.count("PM_NFL_INPLAY_SOURCE=kalshi ") == 1 and _registry_command(ROOT) == c[:c.index(CUT) + len(CUT)]
