"""The stamps reader names the switches a saved game was built with and skips old files."""
import json
import os

import numpy as np

from scripts.board_draws_stamps_read import read


def test_reads_only_recent_switch_stamps(tmp_path):
    d = tmp_path / "nba"
    d.mkdir()
    for name in ("NEW", "OLD"):
        meta = {"sport": "nba", "model_id": "m", "as_of": "t", "inputs_stamp": {"season_shifts": ["margin +1", "t"], "schedule": ["x", "t"]}}
        np.savez_compressed(d / f"{name}.npz", __meta__=np.array(json.dumps(meta)), home=np.zeros(3))
    os.utime(d / "OLD.npz", (0, 0))
    rows = read(tmp_path, 12)
    assert [r["game"] for r in rows] == ["NEW"]
    assert list(rows[0]["stamps"]) == ["season_shifts"]
