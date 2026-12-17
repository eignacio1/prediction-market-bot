"""W153.5: Muse snapshot vendoring is built OFF, pinned, hash-verified, and cannot write outside its directory."""
import json

import pytest

from prediction_market_bot.archive_intake import snapshots as sn

PIN = "8243720dce1d669db74e37e04390ab567d52f153"
ROW = lambda t, g="A-B-2026-12-08": json.dumps({"game_id": g, "snapshot_at_utc": t}).encode() + b"\n"  # noqa: E731


def test_off_by_default(tmp_path, monkeypatch):
    monkeypatch.delenv(sn.KEY, raising=False)
    sn.write_vendor(tmp_path / "nhl", PIN, {"goalies-2026-11-10.jsonl": ROW("2026-11-10T20:00:00Z")})
    assert sn.enabled() is False
    assert sn.vendored_dir("nhl", tmp_path) is None


def test_on_returns_dir_only_when_manifest_verifies(tmp_path, monkeypatch):
    monkeypatch.setenv(sn.KEY, "on")
    d = tmp_path / "nhl"
    sn.write_vendor(d, PIN, {"goalies-2026-11-10.jsonl": ROW("2026-11-10T20:00:00Z")})
    assert sn.vendored_dir("nhl", tmp_path) == d
    (d / "goalies-2026-11-10.jsonl").write_bytes(b"tampered\n")
    assert sn.vendored_dir("nhl", tmp_path) is None and sn.verify(d) == ["hash goalies-2026-11-10.jsonl"]


def test_verify_flags_missing_manifest_and_unlisted_file(tmp_path):
    assert sn.verify(tmp_path) == ["MANIFEST.json missing"]
    sn.write_vendor(tmp_path, PIN, {"refs-2026-11-10.jsonl": ROW("2026-11-10T18:00:00Z")})
    (tmp_path / "refs-2026-11-11.jsonl").write_bytes(b"{}\n")
    assert sn.verify(tmp_path) == ["unlisted refs-2026-11-11.jsonl"]


def test_manifest_is_deterministic_and_records_pit_stamps():
    f = {"goalies-2026-11-10.jsonl": ROW("2026-11-10T20:00:00Z") + ROW("2026-11-10T22:00:00Z")}
    m = sn.build_manifest(PIN, f)
    assert m == sn.build_manifest(PIN, f)
    e = m["files"][0]
    assert (e["rows"], e["snapshot_first"], e["snapshot_last"]) == (2, "2026-11-10T20:00:00Z", "2026-11-10T22:00:00Z")


@pytest.mark.parametrize("bad", ["main", "ab9951c", PIN.upper(), PIN[:-1] + "g"])
def test_pin_must_be_a_full_lowercase_sha(bad):
    with pytest.raises(ValueError):
        sn.build_manifest(bad, {})


def test_refuses_names_that_escape_or_are_not_snapshots(tmp_path):
    for rel in ("../goalies-2026-11-10.jsonl", "sub/goalies-2026-11-10.jsonl", "notes.txt", "goalies-2026-11-10.jsonl.tmp"):
        with pytest.raises(ValueError):
            sn.write_vendor(tmp_path / "x", PIN, {rel: b"{}\n"})
    assert not (tmp_path / "goalies-2026-11-10.jsonl").exists()


def test_byte_caps(tmp_path):
    with pytest.raises(ValueError):
        sn.write_vendor(tmp_path, PIN, {"goalies-2026-11-10.jsonl": b"x" * (sn.MAX_FILE_BYTES + 1)})


def test_wanted_keeps_only_asked_kinds_files_oldest_first():
    ls = [{"name": "refs-2026-11-11.jsonl", "type": "file"}, {"name": "goalies-2026-11-10.jsonl", "type": "file"},
          {"name": "lineups-2026-11-10.jsonl", "type": "file"}, {"name": "goalies-2026-11-10.jsonl.bak", "type": "file"},
          {"name": "goalies-2026-11-12.jsonl", "type": "dir"}]
    assert [e["name"] for e in sn.wanted(ls, "nhl", ("goalies", "refs"))] == ["goalies-2026-11-10.jsonl", "refs-2026-11-11.jsonl"]


def test_latency_minutes_sign():
    assert sn.latency_minutes("2026-12-08T22:09:39Z", "2026-12-09T00:00:00Z") == 110.3
    assert sn.latency_minutes("2026-12-09T00:30:00Z", "2026-12-09T00:00:00Z") == -30.0


def test_families_name_their_reader():
    assert sn.FAMILIES[("nhl", "goalies")].reader and sn.FAMILIES[("nba", "lineups")].reader is None


def test_vendored_nhl_dir_at_the_prereg_pin_verifies_and_matches_what_nhl_depth_reads():
    d = sn.PINNED_ROOT / "H-DEPTH-NHL-1"  # W160.6: moved from snapshots/nhl/; a missing pin now fails instead of skipping
    assert d.is_dir()
    assert sn.verify(d) == []
    assert json.loads((d / sn.MANIFEST).read_text())["archive_sha"] == PIN
    from prediction_market_bot.decision_trees.filters.nhl_depth import ARCHIVE_SHA
    assert ARCHIVE_SHA == PIN
