"""The hook that stops terminals sitting and waiting: CI polling (12-18) and tests in the background or a monitor (12-29)."""
import json
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude/hooks/no_ci_wait.sh"


def run(cmd, tool="Bash", bg=None):
    ti = {"command": cmd}
    if bg is not None:
        ti["run_in_background"] = bg
    return subprocess.run(["bash", str(HOOK)], input=json.dumps({"tool_name": tool, "tool_input": ti}), text=True, capture_output=True).returncode


@pytest.mark.parametrize("cmd,tool,bg,code", [
    ("python3 -m pytest -q tests/test_x.py", "Bash", True, 2),
    ("cd a && pytest tests/test_x.py", "Bash", True, 2),
    ("python3 scripts/prepush_check.py > /tmp/p.txt 2>&1", "Bash", True, 2),
    ("until python3 -m pytest -q; do sleep 5; done", "Monitor", None, 2),
    ("python3 -m pytest -q tests/test_x.py", "Bash", None, 0),
    ("python3 scripts/prepush_check.py", "Bash", False, 0),
    ("rsync -a host:/data/ /tmp/data/", "Bash", True, 0),
    ("tail -f pull.log", "Monitor", None, 0),
    ("gh run watch 1", "Bash", None, 2),
    ("gh pr checks 5", "Bash", None, 2),
    ("while true; do gh run list; sleep 9; done", "Bash", None, 2),
    ("ls", "Bash", None, 0),
])
def test_hook(cmd, tool, bg, code):
    assert run(cmd, tool, bg) == code
