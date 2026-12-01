"""W134.2 (GG-2014): a new install must prove its declared peak fits before it is installed."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
import install_memory_gate as g  # noqa: E402
import runtime_registry as rr  # noqa: E402

MEM = {"min_available_7d_mb": 600.0}


def _entry(peak="150", src="stem 20261129T0524Z_box_memory_read"):
    d = {"key": "cron|x|scripts/x.py"}
    if peak is not None:
        d["peak_mb"] = peak
    if src is not None:
        d["peak_source"] = src
    return d


def test_fits_when_the_floor_survives_the_peak():
    assert g.check("k", _entry("350"), MEM) is None                     # 600 - 350 = 250 = the floor exactly
    assert "below" in (g.check("k", _entry("351"), MEM) or "") or "< 250" in g.check("k", _entry("351"), MEM)


def test_refuses_with_no_peak_or_no_source_or_no_box_reading():
    assert "no peak_mb declared" in g.check("k", _entry(None), MEM)
    assert "no peak_source" in g.check("k", _entry("100", ""), MEM)
    assert "7-day memory low is unknown" in g.check("k", _entry("100"), {})
    assert "7-day memory low is unknown" in g.check("k", _entry("100"), None)
    assert "not in RUNTIME_REGISTRY" in g.check("k", None, MEM)
    assert "no peak_mb declared" in g.check("k", _entry("abc"), MEM)


def test_the_incident_state_refuses_even_a_small_job():
    """The box's real worst reads were 39-137 MB available (stems 20261126T0452Z, 20261129T0003Z): nothing fits there."""
    assert g.check("k", _entry("20"), {"min_available_7d_mb": 137.0}) is not None


def test_enforce_names_every_failing_key():
    reg = [_entry("100") | {"key": "a"}, _entry(None) | {"key": "b"}]
    ev = {"memory": MEM}
    out = g.enforce({"a", "b", "c"}, reg, ev)
    assert len(out) == 2 and out[0].startswith("b:") and out[1].startswith("c:")
    assert g.enforce({"a"}, reg, ev) == []


def test_registry_check_rejects_a_peak_without_a_source():
    assert not rr.bad_peak({})
    assert not rr.bad_peak({"peak_mb": "150", "peak_source": "stem"})
    assert rr.bad_peak({"peak_mb": "150"})
    assert rr.bad_peak({"peak_mb": "abc", "peak_source": "s"})
    assert rr.bad_peak({"peak_source": "s"})


def test_the_gate_is_not_wired_into_the_five_approved_installs_this_wave():
    """W134.6 runs them as approved; wiring is the registered follow-up. aci.gate (shared by them) must stay untouched."""
    for f in ("archive_cron_install.py", "archive_dense_install.py", "disk_retention_install.py", "data_offload_install.py",
              "evidence_weekly_install.py"):
        p = ROOT / "scripts" / f
        if p.exists():
            assert "install_memory_gate" not in p.read_text(), f
