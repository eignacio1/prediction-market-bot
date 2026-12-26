"""The connection map (operator 2026-12-25 17:35 PT): an improvement must reach every cell, and nothing already joined may be cut loose."""
import json

from scripts import connection_map as cm


def test_the_map_is_current_and_no_number_fell():
    m = cm.measure()
    old = json.loads((cm.ROOT / cm.DATA).read_text(encoding="utf-8"))
    for k, (now, _of) in m["numbers"].items():
        assert now >= old["numbers"][k][0], f"{cm.SAY[k]} fell: something was disconnected"
    assert old == json.loads(json.dumps(m)), "python3 scripts/connection_map.py --write"
    assert (cm.ROOT / cm.OUT).read_text(encoding="utf-8") == cm.render(m), "python3 scripts/connection_map.py --write"


def test_quant_count_sees_both_import_forms():
    used, idle = cm.quant()
    assert {"sgp", "money", "earned_leaf"} <= set(used)      # `quant.earned_leaf` inside a dotted path was missed by the first version
    assert "tails" in idle and not set(used) & set(idle)
