"""W142.4: DATA_SOURCES.toml is complete against the code (a host the bot calls with no entry fails CI)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_sources as ds  # noqa: E402


def test_registry_matches_code():
    assert ds.check() == []


def test_new_host_without_entry_fails(tmp_path):
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "new_feed.py").write_text('URL = "https://api.brand-new-feed.example.org/v1/games"\n')
    reg = tmp_path / "reg.toml"
    reg.write_text('[[source]]\nid="a"\nhosts=["x.example.net"]\nrole="data"\nfeeds="f"\nterms="not read"\nbudget="b"\n'
                   'calls_per_run="not read"\nsecond_source=""\nsingle_point_of_failure=true\n')
    probs = ds.check(tmp_path, reg)
    assert any("api.brand-new-feed.example.org" in p and "no entry" in p for p in probs)
    assert any("x.example.net" in p and "no code mentions" in p for p in probs)


def test_entry_must_state_spof_or_second_source(tmp_path):
    reg = tmp_path / "reg.toml"
    reg.write_text('[[source]]\nid="a"\nhosts=["x.example.net"]\nrole="data"\nfeeds="f"\nterms="not read"\nbudget="b"\n'
                   'calls_per_run="not read"\nsingle_point_of_failure=false\n')
    assert any("second_source" in p for p in ds.check(tmp_path, reg))


def test_ignored_namespace_hosts_need_no_entry(tmp_path):
    (tmp_path / "deploy").mkdir()
    (tmp_path / "deploy" / "x.plist").write_text('<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">')
    reg = tmp_path / "reg.toml"
    reg.write_text("")
    assert ds.check(tmp_path, reg) == []


def test_fetcher_library_import_needs_an_entry(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "m.py").write_text("from nba_api.stats.endpoints import PlayerGameLog\n")
    reg = tmp_path / "reg.toml"
    reg.write_text("")
    assert any("nba_api" in p for p in ds.check(tmp_path, reg))


def test_spof_report_names_the_known_blocked_hosts():
    out = ds.report()
    assert "SINGLE POINTS OF FAILURE:" in out and "espn" in out.split("SINGLE POINTS OF FAILURE:")[1]
