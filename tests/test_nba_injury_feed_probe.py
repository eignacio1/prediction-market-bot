"""The probe asks only for slots already published and reports a refusal as such."""
from datetime import datetime, timezone

from scripts.nba_injury_feed_probe import probe


def test_only_published_slots_and_the_error_is_kept(tmp_path):
    (tmp_path / "inj_2026-12-20_1130.json").write_text("{}")
    seen = []

    def refuse(url):
        seen.append(url)
        raise OSError("403")

    r = probe(datetime(2026, 12, 25, 19, 0, tzinfo=timezone.utc), tmp_path, refuse)      # 14:00 ET: 11:30 and 13:30 are out
    assert len(seen) == 2 and all("403" in x["error"] for x in r["today"])
    assert r["cached_last_days"] == {"2026-12-20": 1}
