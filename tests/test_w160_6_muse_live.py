"""W160.6: the live Muse feed (daily refresh into snapshots/live/), frozen pins kept apart, one row contract, a freshness alarm."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from prediction_market_bot.archive_intake import snapshots as sn  # noqa: E402
import muse_freshness as mf  # noqa: E402
import muse_snapshot_vendor as mv  # noqa: E402

PIN = "8243720dce1d669db74e37e04390ab567d52f153"
HEAD = "4388e703f0b5d56f691e7dd5c634d49b6103a5dd"
NOW = datetime(2026, 12, 16, 3, 40, tzinfo=timezone.utc)


def goalie(t, g="OTT-ANA-2026-12-15"):
    return {"game_id": g, "home_team": "Ottawa Senators", "away_team": "Anaheim Ducks", "home_goalie": "A", "away_goalie": "B",
            "home_confirmed": True, "away_confirmed": False, "snapshot_at_utc": t, "source_url": "https://x"}


def jl(*rows):
    return b"".join(json.dumps(r).encode() + b"\n" for r in rows)


# ---- layout: pins are separate and byte-identical ----------------------------------------------------------------------------------
def test_pinned_nhl_files_are_the_old_bytes_and_still_verify():
    d = sn.pinned_dir("H-DEPTH-NHL-1")
    assert d is not None and d == sn.PINNED_ROOT / "H-DEPTH-NHL-1"
    man = json.loads((d / sn.MANIFEST).read_text())
    assert man["archive_sha"] == PIN and len(man["files"]) == 34
    for e in man["files"]:
        assert hashlib.sha256((d / e["path"]).read_bytes()).hexdigest() == e["sha256"]
    assert not (sn.VENDOR_ROOT / "nhl").exists()


def test_pinned_dir_refuses_odd_ids_and_a_tampered_pin(tmp_path):
    assert sn.pinned_dir("../live") is None and sn.pinned_dir("") is None and sn.pinned_dir("nope", tmp_path) is None
    sn.write_vendor(tmp_path / "T-1", PIN, {"goalies-2026-11-10.jsonl": jl(goalie("2026-11-10T20:00:00Z"))})
    assert sn.pinned_dir("T-1", tmp_path) == tmp_path / "T-1"
    (tmp_path / "T-1" / "goalies-2026-11-10.jsonl").write_bytes(b"x\n")
    assert sn.pinned_dir("T-1", tmp_path) is None


def test_readers_take_live_by_default_and_only_when_on(tmp_path, monkeypatch):
    assert sn.LIVE_ROOT == sn.VENDOR_ROOT / "live"
    monkeypatch.delenv(sn.KEY, raising=False)
    sn.write_vendor(tmp_path / "nhl", HEAD, {"goalies-2026-12-15.jsonl": jl(goalie("2026-12-15T22:00:00Z"))})
    assert sn.vendored_dir("nhl", tmp_path) is None
    monkeypatch.setenv(sn.KEY, "on")
    assert sn.vendored_dir("nhl", tmp_path) == tmp_path / "nhl"
    assert sn.vendored_dir("nba", tmp_path, kind="refs") is None  # a family not named stays off even with the master key on


def test_box_env_path_that_moved_resolves_to_the_pin(monkeypatch):
    from prediction_market_bot.decision_trees.filters import nhl_depth
    monkeypatch.setenv("NHL_MUSE_DIR", str(sn.LEGACY_NHL))
    assert Path(nhl_depth.muse_dir()) == sn.PINNED_ROOT / "H-DEPTH-NHL-1"
    assert sn.resolve_legacy("/somewhere/else") == "/somewhere/else"
    monkeypatch.setenv("NHL_MUSE_DIR", str(sn.PINNED_ROOT / "H-DEPTH-NHL-1"))
    assert Path(nhl_depth.muse_dir()) == sn.PINNED_ROOT / "H-DEPTH-NHL-1"


# ---- one row contract per family ---------------------------------------------------------------------------------------------------
def test_contract_accepts_data_rows_and_muse_marker_rows():
    marker = {"status": "MISSED", "type": "nhl-goalies", "date": "2026-11-13", "reason": "fetch tool failure", "snapshot_at_utc": "2026-11-13T15:57:50Z", "source": "https://x"}
    note = {"status": "PARTIAL", "type": "nba-lineups", "date": "2026-11-24", "snapshot_at_utc": "2026-11-24T23:00:00Z", "source": "https://x"}
    assert sn.validate_rows("nhl", "goalies", jl(goalie("2026-12-15T22:00:00Z"), marker)) == []
    assert sn.validate_rows("nba", "lineups", jl(note)) == []


@pytest.mark.parametrize("mut,frag", [
    (lambda r: r.pop("snapshot_at_utc"), "snapshot_at_utc"),
    (lambda r: r.update(snapshot_at_utc="2026-12-15 22:00"), "snapshot_at_utc"),
    (lambda r: r.update(source_url=""), "source_url"),
    (lambda r: r.pop("home_goalie"), "home_goalie"),
    (lambda r: r.update(home_team=None), "home_team"),
])
def test_contract_refuses_a_data_row_missing_its_fields(mut, frag):
    r = goalie("2026-12-15T22:00:00Z")
    mut(r)
    bad = sn.validate_rows("nhl", "goalies", jl(r))
    assert bad and frag in bad[0]


def test_contract_refuses_unknown_family_unknown_marker_garbage_and_empty():
    assert "unknown family" in sn.validate_rows("nhl", "weather", jl(goalie("2026-12-15T22:00:00Z")))[0]
    assert "unknown family" in sn.validate_rows("mlb", "goalies", b"{}\n")[0]
    assert sn.validate_rows("nhl", "goalies", jl({"status": "WHATEVER", "snapshot_at_utc": "2026-12-15T22:00:00Z", "source": "x"}))
    assert sn.validate_rows("nhl", "goalies", b"not json\n")
    assert sn.validate_rows("nhl", "goalies", b"\n") == ["empty file"]


def test_every_registered_family_has_a_contract():
    assert set(sn.FAMILIES) == set(sn.FAMILY_FIELDS)


def test_vendored_pin_rows_all_satisfy_the_goalie_and_refs_contract():
    d = sn.PINNED_ROOT / "H-DEPTH-NHL-1"
    for f in sorted(d.glob("*.jsonl")):
        kind = sn.parse_name(f.name)[0]
        assert sn.validate_rows("nhl", kind, f.read_bytes()) == [], f.name


# ---- the refresh -------------------------------------------------------------------------------------------------------------------
class Archive:
    """A stub of the contents API: {sport: {name: bytes}} at HEAD, plus HEARTBEAT.md."""
    def __init__(self, files, heartbeat="2026-12-15T22:02:42Z snap-daily-104 snapshot usage=n/a\n2026-12-15T19:00:08Z queue-daily-048 queue\n"):
        self.files, self.heartbeat, self.calls = files, heartbeat, []

    def __call__(self, path, raw=False):
        self.calls.append(path)
        if path.endswith("/branches/master"):
            return json.dumps({"commit": {"sha": HEAD}}).encode()
        if "HEARTBEAT.md" in path:
            return self.heartbeat.encode()
        base = path.split("?")[0]
        sport = base.split("L3-snapshots/")[1].split("/")[0]
        if base.endswith(f"L3-snapshots/{sport}"):
            if sport not in self.files:
                raise RuntimeError("404")
            return json.dumps([{"name": n, "type": "file", "size": len(b), "sha": sn.git_blob_sha(b), "path": f"L3-snapshots/{sport}/{n}"}
                               for n, b in self.files[sport].items()]).encode()
        return self.files[sport][base.rsplit("/", 1)[1]]


def test_live_refresh_writes_a_verifying_manifest_heartbeat_and_prunes_the_window(tmp_path):
    arc = Archive({"nhl": {"goalies-2026-12-15.jsonl": jl(goalie("2026-12-15T22:00:00Z")),
                           "goalies-2026-09-01.jsonl": jl(goalie("2026-09-01T22:00:00Z")),   # outside 45 days
                           "notes.txt": b"x", "closes-2026-12-14.jsonl": jl({"status": "NO_GAMES", "snapshot_at_utc": "2026-12-15T17:00:00Z", "source": "s"})}})
    r = mv.live_refresh(["nhl:goalies"], tmp_path, NOW, fetch=arc)
    d = tmp_path / "nhl"
    assert sorted(p.name for p in d.glob("*.jsonl")) == ["goalies-2026-12-15.jsonl"]   # not closes (not asked), not the old day, not notes.txt
    assert sn.verify(d) == [] and r["refused"] == []
    man = json.loads((d / sn.MANIFEST).read_text())
    assert man["archive_sha"] == HEAD and man["mode"] == "live" and man["refreshed_at_utc"] == "2026-12-16T03:40:00Z"
    assert man["archive_newest_day"] == {"goalies": "2026-12-15"}
    hb = json.loads((tmp_path / sn.HEARTBEAT_FILE).read_text())
    assert hb["snapshot_jobs_utc"] == ["2026-12-15T22:02:42Z"]   # the queue job is not a snapshot job


def test_second_refresh_refetches_nothing_and_a_changed_file_is_replaced(tmp_path):
    f = {"nhl": {"goalies-2026-12-15.jsonl": jl(goalie("2026-12-15T22:00:00Z"))}}
    mv.live_refresh(["nhl:goalies"], tmp_path, NOW, fetch=Archive(f))
    arc2 = Archive(f)
    mv.live_refresh(["nhl:goalies"], tmp_path, NOW + timedelta(hours=1), fetch=arc2)
    assert not [c for c in arc2.calls if "contents/L3-snapshots/nhl/goalies-2026-12-15.jsonl" in c]
    f["nhl"]["goalies-2026-12-15.jsonl"] = jl(goalie("2026-12-15T22:00:00Z"), goalie("2026-12-16T01:00:00Z", "B-C-2026-12-15"))
    mv.live_refresh(["nhl:goalies"], tmp_path, NOW + timedelta(hours=2), fetch=Archive(f))
    assert json.loads((tmp_path / "nhl" / sn.MANIFEST).read_text())["files"][0]["rows"] == 2


def test_a_file_that_breaks_the_contract_is_refused_and_the_old_copy_stays(tmp_path):
    good = jl(goalie("2026-12-15T22:00:00Z"))
    mv.live_refresh(["nhl:goalies"], tmp_path, NOW, fetch=Archive({"nhl": {"goalies-2026-12-15.jsonl": good, "goalies-2026-12-14.jsonl": good}}))
    broken = jl({"game_id": "X", "snapshot_at_utc": "2026-12-15T23:00:00Z"})
    r = mv.live_refresh(["nhl:goalies"], tmp_path, NOW, fetch=Archive({"nhl": {"goalies-2026-12-15.jsonl": broken, "goalies-2026-12-14.jsonl": good,
                                                                              "goalies-2026-12-16.jsonl": broken}}))
    assert len(r["refused"]) == 2
    assert (tmp_path / "nhl" / "goalies-2026-12-15.jsonl").read_bytes() == good   # previous good copy kept
    assert not (tmp_path / "nhl" / "goalies-2026-12-16.jsonl").exists()           # a new broken file is not written at all
    assert sn.verify(tmp_path / "nhl") == []


def test_unknown_family_is_refused_not_guessed(tmp_path):
    with pytest.raises(SystemExit):
        mv.live_refresh(["nhl:weather"], tmp_path, NOW, fetch=Archive({"nhl": {}}))
    with pytest.raises(SystemExit):
        mv.live_refresh(["mlb:lineups"], tmp_path, NOW, fetch=Archive({"nhl": {}}))
    assert not list(tmp_path.glob("*"))


def test_live_refresh_never_touches_a_pin(tmp_path):
    before = {p.name: p.read_bytes() for p in (sn.PINNED_ROOT / "H-DEPTH-NHL-1").glob("*")}
    mv.live_refresh(["nhl:goalies"], tmp_path, NOW, fetch=Archive({"nhl": {"goalies-2026-12-15.jsonl": jl(goalie("2026-12-15T22:00:00Z"))}}))
    assert before == {p.name: p.read_bytes() for p in (sn.PINNED_ROOT / "H-DEPTH-NHL-1").glob("*")}


def test_sport_with_nothing_in_the_window_writes_nothing(tmp_path):
    r = mv.live_refresh(["nfl:inactives"], tmp_path, NOW, fetch=Archive({"nfl": {"inactives-2026-01-01.jsonl": b"{}\n"}}))
    assert r["skipped_sports"] and not (tmp_path / "nfl").exists()


def test_heartbeat_parse_ignores_queue_lines_garbage_and_the_future():
    t = "2026-12-15T22:02:42Z a snapshot\n2026-12-15T19:00:08Z b queue\ngarbage\n2026-12-20T00:00:00Z c snapshot\n2026-11-01T00:00:00Z d snapshot\n"
    assert sn.parse_heartbeat(t, NOW) == ["2026-12-15T22:02:42Z"]


# ---- the freshness alarm -----------------------------------------------------------------------------------------------------------
def make_live(root, files, fetched, jobs, newest=None):
    """files: {(sport, kind): snapshot_last}"""
    for sport in {s for s, _ in files}:
        ents = [{"path": f"{k}-{v[:10]}.jsonl", "snapshot_last": v} for (s, k), v in files.items() if s == sport]
        (root / sport).mkdir(parents=True, exist_ok=True)
        (root / sport / sn.MANIFEST).write_text(json.dumps({"files": ents, "archive_newest_day": (newest or {}).get(sport, {})}))
    (root / sn.HEARTBEAT_FILE).write_text(json.dumps({"fetched_at_utc": fetched, "snapshot_jobs_utc": jobs}))


def test_no_live_dir_is_amber_not_red(tmp_path):
    assert mf.check(tmp_path / "live", NOW)[0][0] == "AMBER"


def test_all_fresh_is_ok(tmp_path):
    make_live(tmp_path, {("nhl", "goalies"): "2026-12-15T22:00:48Z", ("nhl", "refs"): "2026-12-15T17:59:00Z"}, "2026-12-16T03:30:00Z", ["2026-12-15T22:02:42Z"])
    assert mf.check(tmp_path, NOW)[0][0] == "OK"


def test_pipeline_older_than_36h_is_red(tmp_path):
    make_live(tmp_path, {("nhl", "goalies"): "2026-12-13T22:00:00Z"}, "2026-12-14T10:00:00Z", [])
    assert mf.check(tmp_path, NOW)[0][0] == "RED" and "refresh" in mf.check(tmp_path, NOW)[0][1]


def test_family_stale_while_muse_ran_and_archive_has_newer_day_is_red(tmp_path):
    make_live(tmp_path, {("nhl", "goalies"): "2026-12-13T22:00:00Z", ("nhl", "refs"): "2026-12-15T17:59:00Z"}, "2026-12-16T03:30:00Z",
              ["2026-12-15T22:02:42Z"], newest={"nhl": {"goalies": "2026-12-15"}})
    lv, msg = mf.check(tmp_path, NOW)[0]
    assert lv == "RED" and "nhl:goalies" in msg and "2026-12-15" in msg


def test_family_stale_but_sibling_fresh_and_muse_ran_is_red_without_archive_info(tmp_path):
    make_live(tmp_path, {("nba", "lineups"): "2026-12-13T22:00:00Z", ("nba", "refs"): "2026-12-15T17:59:00Z"}, "2026-12-16T03:30:00Z", ["2026-12-15T22:02:42Z"])
    assert mf.check(tmp_path, NOW)[0][0] == "RED"


def test_stale_when_muse_heartbeat_shows_no_jobs_is_amber(tmp_path):
    make_live(tmp_path, {("nhl", "goalies"): "2026-12-13T22:00:00Z"}, "2026-12-16T03:30:00Z", ["2026-12-10T22:02:42Z"])
    r = mf.check(tmp_path, NOW)
    assert r[0][0] == "AMBER" and "no snapshot job" in r[0][1]


def test_off_season_sport_alone_is_amber_and_game_day_family_is_never_red(tmp_path):
    make_live(tmp_path, {("nfl", "inactives"): "2026-12-08T23:00:00Z", ("nhl", "goalies"): "2026-12-01T22:00:00Z"}, "2026-12-16T03:30:00Z", ["2026-12-15T22:02:42Z"])
    r = mf.check(tmp_path, NOW)
    assert all(lv == "AMBER" for lv, _ in r) and len(r) == 2


# ---- plumbing: workflow, registry, deploy allowance ---------------------------------------------------------------------------------
def test_workflow_fails_red_without_the_secret_never_writes_outside_live_and_names_the_secret_only_via_secrets():   # was exits_zero: 3de573b made a missing token red (green for 5 days while the bot got none of Muse's week)
    text = (ROOT / ".github/workflows/muse_live_refresh.yml").read_text()
    wf = yaml.safe_load(text)
    steps = wf["jobs"]["refresh"]["steps"]
    gate = steps[0]
    assert "ARCHIVE_READ_TOKEN is not set" in gate["run"] and "exit 1" in gate["run"] and gate["id"] == "gate"
    assert all(s.get("if", "").startswith("steps.gate.outputs.active == 'true'") for s in steps[1:])
    assert wf["permissions"] == {"contents": "write", "actions": "write"}     # actions: a run starts its successor (poller ON 12-30)
    assert "git add -A \"$LIVE_DIR\"" in text and "refusing: staged paths outside live/" in text
    # W181.7: the third use is the poll step (OFF), which reads the archive the same way
    assert text.count("secrets.ARCHIVE_READ_TOKEN") == 3 and "ghp_" not in text and "github_pat_" not in text


def test_workflow_gate_script_really_fails_with_an_empty_secret():
    run = yaml.safe_load((ROOT / ".github/workflows/muse_live_refresh.yml").read_text())["jobs"]["refresh"]["steps"][0]["run"]
    p = subprocess.run(["bash", "-c", run], env={"ARCHIVE_READ_TOKEN": "", "GITHUB_OUTPUT": "/dev/stdout", "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    assert p.returncode == 1 and "active=true" not in p.stdout and "ARCHIVE_READ_TOKEN is not set" in p.stdout     # a skip must not look like a success


def test_registry_entry_and_data_only_allowance_are_in_place():
    reg = (ROOT / "02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml").read_text()
    assert 'key = "workflow|muse_live_refresh.yml"' in reg
    sh = (ROOT / "scripts/ops/vps_deploy.sh").read_text()
    assert "qualitative_data/archive_vendor/snapshots/live/" in sh
    docs = (ROOT / ".github/workflows/docs_guard.yml").read_text()
    assert "muse_snapshot_vendor.py --verify" in docs


def test_verify_cli_is_clean_on_the_repo():
    p = subprocess.run([sys.executable, str(ROOT / "scripts/muse_snapshot_vendor.py"), "--verify"], capture_output=True, text=True)
    assert p.returncode == 0 and "clean" in p.stdout


def test_snapshot_jsonl_is_not_gitignored_so_the_workflows_plain_git_add_takes_it():
    for rel in ("live/nhl/goalies-2026-12-15.jsonl", "pinned/H-DEPTH-NHL-1/goalies-2026-11-10.jsonl"):
        p = subprocess.run(["git", "check-ignore", "-q", f"qualitative_data/archive_vendor/snapshots/{rel}"], cwd=ROOT)
        assert p.returncode == 1, rel   # 1 = not ignored


def test_every_workflow_this_block_touched_parses_as_yaml():
    for name in ("docs_guard", "tests", "muse_live_refresh"):
        assert yaml.safe_load((ROOT / f".github/workflows/{name}.yml").read_text())["jobs"], name


# ------------------------------------------------------------------ W181.7: news by game day, and the NHL scratches reader
def _sched(url):
    return {"gameWeek": [{"date": "2026-12-23", "games": [{"startTimeUTC": "2026-12-24T00:00:00Z"}]}]}


def _news(tmp_path, now):
    got = mf.news_check(datetime.fromisoformat(now), live_root=tmp_path / "live", day="2026-12-23", fetch=_sched,
                        draws_root=tmp_path / "draws", scratch_dir=tmp_path / "scratch")
    return {msg.split()[0]: (lv, msg) for lv, msg in got}


def test_news_alarm_on_an_empty_folder_is_red(tmp_path):
    got = _news(tmp_path, "2026-12-23T23:00:00+00:00")
    assert {s: lv for s, (lv, _) in got.items()} == {"nba": "RED", "nfl": "OK", "nhl": "RED"}
    assert "NO NEWS" in got["nhl"][1]


def test_news_alarm_waits_until_two_hours_out_and_counts_only_news_known_before_the_start(tmp_path):
    d = tmp_path / "live" / "nhl"
    d.mkdir(parents=True)
    assert _news(tmp_path, "2026-12-23T15:00:00+00:00")["nhl"][0] == "AMBER"
    (d / "goalies-2026-12-23.jsonl").write_bytes(jl(goalie("2026-12-24T01:00:00Z", "OTT-ANA-2026-12-23")))
    late = _news(tmp_path, "2026-12-24T02:00:00+00:00")["nhl"]
    assert late[0] == "RED" and "late" in late[1]
    (d / "goalies-2026-12-23.jsonl").write_bytes(jl(goalie("2026-12-23T22:00:00Z", "OTT-ANA-2026-12-23")))
    ok = _news(tmp_path, "2026-12-24T02:00:00+00:00")["nhl"]
    assert ok[0] == "OK" and "2.0 h before first start, on 1/1 games" in ok[1] and "never delivered" in ok[1]


def test_news_alarm_says_so_when_a_schedule_cannot_be_read(tmp_path):
    def down(url):
        raise OSError("down")
    got = mf.news_check(datetime(2026, 12, 23, 23, tzinfo=timezone.utc), live_root=tmp_path, day="2026-12-23", fetch=down,
                        draws_root=tmp_path, scratch_dir=tmp_path)
    assert [lv for lv, msg in got if msg.startswith("nhl")] == ["AMBER"]


def _nhl_api(url):
    if "/score/" in url:
        return {"games": [{"id": 1, "gameState": "FUT", "homeTeam": {"abbrev": "OTT"}, "awayTeam": {"abbrev": "ANA"}}]}
    man = {"id": 7, "firstName": {"default": "Test"}, "lastName": {"default": "Skater"}}
    return {"gameInfo": {"homeTeam": {"scratches": [man]}, "awayTeam": {"scratches": []}}}


def test_nhl_scratches_off_reads_nothing_and_on_keeps_the_first_time_seen(tmp_path, monkeypatch):
    from prediction_market_bot.nhl_engine import who_plays_nhl as W
    first = datetime(2026, 12, 23, 22, 0, tzinfo=timezone.utc)
    assert W.collect_scratches("2026-12-23", first, directory=tmp_path, fetch=_nhl_api) == 1
    assert W.collect_scratches("2026-12-23", first.replace(hour=23), directory=tmp_path, fetch=_nhl_api) == 0
    muse = tmp_path / "muse"
    muse.mkdir()
    monkeypatch.delenv("PM_NHL_SCRATCHES", raising=False)
    off = W.injury_rows("2026-12-23", directory=muse, scratch_dir=tmp_path)
    assert off == W.injury_rows("2026-12-23", directory=muse, scratch_dir=tmp_path / "absent") == []
    monkeypatch.setenv("PM_NHL_SCRATCHES", "on")
    on = W.injury_rows("2026-12-23", directory=muse, scratch_dir=tmp_path)
    assert [(r["player"], r["status"], r["snapshot_at_utc"]) for r in on] == [("Test Skater", "scratch", "2026-12-23T22:00:00Z")]


def test_the_poller_is_on_as_one_piece():     # ON since 2026-12-30 (SW-12, W187.3): the four lines move together
    import yaml
    text = (ROOT / ".github" / "workflows" / "muse_live_refresh.yml").read_text()
    wf = yaml.safe_load(text)
    on = wf.get("on") or wf.get(True)
    assert [c["cron"] for c in on["schedule"]] == ["7 8 * * *", "7 14 * * *"]
    assert wf["permissions"] == {"contents": "write", "actions": "write"} and wf["env"]["SCHEDULE_POLL"] == "10"
    assert on["workflow_dispatch"]["inputs"]["poll_minutes"]["default"] == "0"
    assert wf["jobs"]["refresh"]["timeout-minutes"] == 360 and text.count("POLLER ON (") == 4


def test_nba_lineup_rows_reads_full_team_names():
    """GG-2176: Muse's player rows name the team in full; the shared reader dropped every row."""
    from prediction_market_bot.nba_engine import availability as AV
    base = {"snapshot_at_utc": "2026-12-25T18:58:00Z", "away_team": "Miami Heat", "home_team": "Boston Celtics", "game_id": "2026-12-25_x"}
    rows = [{**base, "team": "Miami Heat", "player": "A B", "status": "out"},
            {**base, "team": "Boston Celtics", "player": "C D", "status": "projected"}]
    [g] = AV.games_from_player_rows(rows, "2026-12-25")
    assert (g["out_list"]["away"], g["home_starters"]) == (["A B"], ["C D"])
