"""W174.6: the names marked dead really have no reader. Wiring one up fails this test until it leaves DEAD_KEYS."""
from pathlib import Path

from prediction_market_bot.decision_trees.logging_switches import DEAD_KEYS

REPO = Path(__file__).resolve().parents[1]
NAMERS = {"logging_switches.py", "running_inventory.py"}                    # they list the name; neither acts on it


def test_dead_switches_have_no_reader():
    files = [p for d in ("src", "scripts", "deploy", ".claude/hooks") for p in (REPO / d).rglob("*")
             if p.suffix in (".py", ".sh", ".service", ".timer") and p.name not in NAMERS]
    assert len(files) > 100
    hits = [(k, str(p.relative_to(REPO))) for p in files for k in DEAD_KEYS if k in p.read_text(errors="ignore")]
    assert not hits


def test_shipped_env_marks_each_dead_name_and_leaves_it_off():
    lines = (REPO / "deploy" / "demo_fill.env").read_text().splitlines()
    for k in DEAD_KEYS:
        assert f"#{k}=on" in lines and any(x.startswith("# DEAD") and k in x for x in lines)
