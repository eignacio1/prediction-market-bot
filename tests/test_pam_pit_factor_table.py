"""W131.4: the H-DEPTH-PAM-5 factor table: no training row after 2026-06-30, PREREG s4 formula, pooling, fallback, frozen-file sha."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("pam_pit_factor_table", ROOT / "scripts" / "pam_pit_factor_table.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
FROZEN = ROOT / "12_EXPLORATORY" / "pam_archetype" / "factors_frozen.json"


def _rows(arch, anchor, n, mu, y, stat="points"):
    return pd.DataFrame(dict(stat=stat, arch=arch, anchor=anchor, mu=mu, y=y), index=range(n))


def test_training_row_after_cutoff_fails():
    assert T.assert_training_window(["2025-11-01", "2026-06-30"]) == "2026-06-30"
    with pytest.raises(ValueError):
        T.assert_training_window(["2026-04-12", "2026-07-01"])
    with pytest.raises(ValueError):
        T.assert_training_window(["2026-10-21"])   # a 2026-27 game


def test_formula_matches_prereg():
    df = _rows("PRF-1", "none", 300, 10.0, 11.0)
    c = T.fit_table(df)["points"]["cells"]["PRF-1|none"]
    k = 40 * 10.0
    assert c["basis"] == "cell" and c["f"] == pytest.approx((300 * 11.0 + k) / (300 * 10.0 + k))


def test_thin_cell_pools_to_archetype_then_to_s():
    df = pd.concat([_rows("PRF-1", "none", 300, 10.0, 12.0), _rows("PRF-1", "anchor", 50, 10.0, 5.0), _rows("PRF-2", "none", 50, 10.0, 5.0)])
    t = T.fit_table(df)["points"]
    assert t["cells"]["PRF-1|anchor"]["basis"] == "pooled_to_arch"
    assert t["cells"]["PRF-1|anchor"]["f"] == pytest.approx(t["arch_only"]["PRF-1"]["f"])
    assert t["cells"]["PRF-2|none"]["basis"] == "pooled_to_s_only" and t["cells"]["PRF-2|none"]["f"] == 1.0


def test_lookup_falls_back_to_one():
    tab = {"stats": T.fit_table(_rows("PRF-1", "none", 300, 10.0, 11.0))}
    assert T.factor_for(tab, "points", "PRF-9", "anchor") == 1.0
    assert T.factor_for(tab, "points", "PRF-1", "none") != 1.0


@pytest.mark.skipif(not FROZEN.exists(), reason="frozen table not committed")
def test_frozen_file_window_and_sha_in_prereg():
    t = json.loads(FROZEN.read_text())
    assert t["training_last_date"] <= T.TRAIN_LAST_DATE and t["train_last_date_cap"] == T.TRAIN_LAST_DATE
    assert t["training_seasons"] == ["2022-23", "2023-24", "2024-25", "2025-26"]
    sha = hashlib.sha256(FROZEN.read_bytes()).hexdigest()
    assert sha in (ROOT / "12_EXPLORATORY" / "pam_archetype" / "PREREG.md").read_text()
    assert sha in (ROOT / "02_ARCHITECTURE_DESIGN" / "HYPOTHESIS_DOCTRINE.md").read_text()
