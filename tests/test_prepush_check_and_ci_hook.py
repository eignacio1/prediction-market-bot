"""Hard Rule 17 (operator 2026-12-18): the pre-push check reads the Docs Guard steps from the workflow, and the hook blocks CI waiting."""
import importlib.util
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".claude" / "hooks" / "no_ci_wait.sh"


def _load():
    spec = importlib.util.spec_from_file_location("prepush_check", ROOT / "scripts" / "prepush_check.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_guard_steps_come_from_the_workflow():
    steps = _load().guard_steps()
    assert any("gg_id_uniqueness_check" in s for s in steps)
    assert any("runtime_registry.py check" in s for s in steps)
    assert len(steps) >= 5


def _hook(cmd):
    return subprocess.run(["bash", str(HOOK)], input=json.dumps({"tool_input": {"command": cmd}}), text=True,
                          capture_output=True).returncode


def test_hook_blocks_ci_waiting():
    for cmd in ("gh run watch 1", "gh pr checks 9 --watch",
                "for i in 1 2; do sleep 30; gh api repos/a/b/commits/c/check-runs; done",
                "until gh run list | grep completed; do sleep 9; done"):
        assert _hook(cmd) == 2, cmd


def test_hook_allows_normal_work():
    for cmd in ("python3 scripts/prepush_check.py", "gh pr create --title x --body y", "sleep 2; ls", "git push origin HEAD"):
        assert _hook(cmd) == 0, cmd


def test_settings_wire_the_hook():
    s = json.loads((ROOT / ".claude" / "settings.json").read_text())
    cmds = [h["command"] for m in s["hooks"]["PreToolUse"] for h in m["hooks"]]
    assert any("no_ci_wait.sh" in c for c in cmds)
