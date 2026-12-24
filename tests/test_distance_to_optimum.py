"""W63.3: distance_to_optimum.py with a fixture registry, fixture sidecars/ledgers, fixture model metadata."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))
import distance_to_optimum as d  # noqa: E402

MANIFEST = json.loads((REPO / d.MANIFEST_REL).read_text())

CELLS = [("A_ML", "T1", "shadow"), ("A_ML", "T2", "shadow"), ("A_ML", "T3", "not_implemented"),
         ("B_PLAYER_PROP", "T4", "active"), ("B_PLAYER_PROP", "T5", "not_implemented"), ("C_PARLAY", "T1", "blocked")]
FAMS = {"A_ML", "B_PLAYER_PROP", "C_PARLAY", "D_NONE"}


def by_id(ms):
    return {m["id"]: m for m in ms}


def test_breadth_counts_from_fixture_registry(tmp_path):
    m = by_id(d.breadth(tmp_path, (CELLS, FAMS)))
    assert m["B1"]["value"] == "3 / 6"
    assert m["B2"]["value"] == "2 / 4"
    assert m["B3"]["value"].startswith("3 of 5") and "T5" in m["B3"]["value"]
    assert m["B4"]["value"] == "1 · 0"


def test_breadth_real_registry_has_five_band_denominator():
    m = by_id(d.breadth(REPO))
    assert m["B1"]["status"] == "OK" and " / " in m["B1"]["value"]
    assert m["B3"]["value"].split()[2] == "5"


def _repo_with_models(tmp_path, feats, declared):
    (tmp_path / "scripts").mkdir()
    man = {**MANIFEST, "models": [{"id": "m1", "arm": "x", "meta": "models/m1.json", "features_key": "feature_names",
                                   "declared_classes": declared}]}
    (tmp_path / d.MANIFEST_REL).write_text(json.dumps(man))
    (tmp_path / "models").mkdir()
    (tmp_path / "models/m1.json").write_text(json.dumps({"feature_names": feats}))
    return tmp_path


def test_d1_match_ok(tmp_path):
    r = _repo_with_models(tmp_path, ["home_rs", "home_sp_ra", "is_home"], ["personnel", "team", "venue"])
    row = d.depth_models(r)[0]
    assert row["status"] == "OK" and row["qualitative"] == 0 and row["features"] == 3


def test_d1_undeclared_class_is_error(tmp_path):
    r = _repo_with_models(tmp_path, ["home_rs", "qual_scouting_grade"], ["team"])
    row = d.depth_models(r)[0]
    assert row["status"] == "ERROR" and "undeclared" in row["reason"] and row["qualitative"] == 1


def test_d1_declared_but_absent_is_error(tmp_path):
    r = _repo_with_models(tmp_path, ["home_rs"], ["team", "weather"])
    assert d.depth_models(r)[0]["status"] == "ERROR"


def test_d1_unclassifiable_feature_is_error(tmp_path):
    r = _repo_with_models(tmp_path, ["home_rs", "zzz"], ["team"])
    assert "unclassifiable" in d.depth_models(r)[0]["reason"]


def test_d1_missing_meta_is_unavailable_not_guess(tmp_path):
    r = _repo_with_models(tmp_path, ["home_rs"], ["team"])
    (r / "models/m1.json").unlink()
    assert d.depth_models(r)[0]["status"] == "UNAVAILABLE"


def test_d1_error_propagates_to_measure(tmp_path):
    r = _repo_with_models(tmp_path, ["home_rs", "qual_x"], ["team"])
    assert by_id(d.depth(r))["D1"]["status"] == "ERROR"


def test_d3_counts_only_proposed_or_accepted_challengers(tmp_path):
    (tmp_path / "12_EXPLORATORY").mkdir()
    (tmp_path / "03_DECISIONS").mkdir()
    (tmp_path / "12_EXPLORATORY/nfl_challenger_prereg.md").write_text("# x\n**Status:** PROPOSED\n**Arm:** NFL\n")
    (tmp_path / "03_DECISIONS/nhl_challenger.md").write_text("**Status:** ACCEPTED\n")
    (tmp_path / "03_DECISIONS/old_challenger.md").write_text("**Status:** DRAFT\n")
    (tmp_path / "03_DECISIONS/unrelated.md").write_text("**Status:** PROPOSED\n")
    r = d.d3(tmp_path)
    assert r["value"].startswith("2 ") and "NFL: 1" in r["value"] and "unspecified: 1" in r["value"]


def test_d3_reads_prereg_files_frozen_and_title_status(tmp_path):
    """GG-1100: EXP-041 (05_RESEARCH_EXPERIMENTS, Status FROZEN, 'challenger' only in the title) and EXP-040 (status only in the title) count."""
    (tmp_path / "05_RESEARCH_EXPERIMENTS").mkdir()
    (tmp_path / "05_RESEARCH_EXPERIMENTS/EXP041_X_PREREGISTRATION.md").write_text(
        "# EXP-041 - NFL market-anchored price (challenger) - PRE-REGISTRATION (FROZEN, NOT WIRED)\n**Status:** FROZEN at the commit\n")
    (tmp_path / "05_RESEARCH_EXPERIMENTS/EXP040_X_PREREGISTRATION.md").write_text(
        "# EXP-040 - NBA points, minutes challenger - PRE-REGISTRATION (ACCEPTED)\n**Accepted by operator:** x\n")
    (tmp_path / "05_RESEARCH_EXPERIMENTS/EXP036_X_PREREGISTRATION.md").write_text(
        "# EXP-036 - NHL shadow\n**Status:** FROZEN\n")  # no challenger
    (tmp_path / "05_RESEARCH_EXPERIMENTS/EXP099_challenger.md").write_text(
        "# EXP-099\n**Status:** DRAFT\n")
    r = d.d3(tmp_path)
    assert r["value"].startswith("2 ")
    assert sorted(r["files"]) == ["05_RESEARCH_EXPERIMENTS/EXP040_X_PREREGISTRATION.md", "05_RESEARCH_EXPERIMENTS/EXP041_X_PREREGISTRATION.md"]


def test_d3_on_this_repo_counts_exp041():
    r = d.d3(Path(__file__).resolve().parents[1])
    assert any("EXP041" in f for f in r["files"])


# ---- W136.4: E1 / E2 / E3 from the complete fill join (newest box fill_join_read result), STALE after 7 days ----
from datetime import datetime, timezone  # noqa: E402

NOW = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)

FJ_BODY = """fill join 2026-11-28T23:53:32Z  epoch 2026-11-06T01:03:42Z  post-epoch all sides (pre-epoch YES-only is not joined here)
orders joined 3715 (placed pre-epoch, not joined: 0)
venue fills pulled 49637 in 50 pages complete=True; settlements 10169 complete=True
OLDEST FILL RETURNED 2026-05-19T01:09:00Z  newest 2026-11-28T19:27:19Z  newer-than-epoch=False  orders before that horizon (unresolvable) 0
market results: {'from_settlements': 279, 'market_gets': 3182, 'market_get_failed': 0}

ALL        all                                placed  3715 unres    0 filled  258 (full 253/part 5) rate +0.069 n3715 | settled 253 E2 +0.085/+0.075 (n706.0) | E3 win fills +0.545 n253 vs non-fills +0.479 n3362
NBA                                placed  2998 unres    0 filled  239 (full 234/part 5) rate +0.080 n2998 | settled 234 E2 +0.089/+0.079 (n674.0) | E3 win fills +0.534 n234 vs non-fills +0.436 n2696
NHL                                placed   654 unres    0 filled    3 (full 3/part 0) rate +0.005 n654 | settled 3 E2 -0.223/-0.239 (n6.0) | E3 win fills +0.333 n3 vs non-fills +0.651 n619

TOP 10 BOOKS (sport/family/arm/side) by placed; E2 = before/after fees per filled contract
NBA/spread/FADE/yes                placed   393 unres    0 filled   38 (full 34/part 4) rate +0.097 n393 | settled 38 E2 +0.102/+0.095 (n215.0) | E3 win fills +0.210 n38 vs non-fills +0.144 n354
NHL/total/RIDE/yes                 placed   200 unres    0 filled    0 (full 0/part 0) rate +0.000 n200 | settled 0 E2 -/- (n0.0) | E3 win fills - n0 vs non-fills +0.900 n190
books total 51"""


def _fj_md(ran="2026-11-28T23:57:21Z", exit_code=0, body=FJ_BODY):
    return (f"# Box task `fill_join_read` - x\n\n- ran: {ran} on root@box:/opt/x\n- exit code: {exit_code}\n- command: `fill_join_read.py`\n\n```\n"
            + body + "\n```\n")


def _fj_repo(tmp_path, **kw):
    res = tmp_path / d.BOX_D6_DIR
    res.mkdir(parents=True, exist_ok=True)
    (res / "20261128T235303Z_fill_join_read.md").write_text(_fj_md(**kw))
    return tmp_path


def test_parse_fill_join_reads_all_sports_and_books():
    r = d.parse_fill_join(_fj_md())
    assert r["ran"] == "2026-11-28T23:57:21Z" and r["joined"] == 3715 and r["books_total"] == 51
    assert (r["all"]["placed"], r["all"]["filled"], r["all"]["fill_rate"]) == (3715, 258, 0.069)
    assert set(r["sports"]) == {"NBA", "NHL"} and r["sports"]["NHL"]["E2_after_fees"] == -0.239
    assert [b["book"] for b in r["books"]] == ["NBA/spread/FADE/yes", "NHL/total/RIDE/yes"]
    assert r["books"][1]["E2_before_fees"] is None and r["books"][1]["E3_win_fills"] is None and r["books"][1]["E3_n_fills"] == 0
    assert r["fills_complete"] is True and r["settlements_complete"] is True


def test_parse_fill_join_rejects_failed_error_or_foreign_files():
    assert d.parse_fill_join(_fj_md(exit_code=1)) is None
    assert d.parse_fill_join(_fj_md(body="fill_join_read: demo client refused")) is None
    assert d.parse_fill_join(_fj_md(body=FJ_BODY.split("ALL ")[0])) is None          # cut before the ALL line
    assert d.parse_fill_join("# Box task `x`\n- ran: 2026-11-28T23:57:21Z\n- exit code: 0\n```\nhello\n```\n") is None


def test_execution_reads_fill_join_per_sport_and_book(tmp_path):
    m = by_id(d.execution(_fj_repo(tmp_path), now=NOW))
    assert m["E1"]["value"].startswith("ALL: 258 / 3715 filled = 6.9% (n=3715, 0 unresolved) · NBA: 239 / 2998 filled = 8.0%")
    assert "NHL: $-0.223 before / $-0.239 after fees per filled contract (n=6 contracts, 3 settled orders)" in m["E2"]["value"]
    assert "ALL: fills 54.5% (n=253) vs non-fills 47.9% (n=3362)" in m["E3"]["value"]
    for k in ("E1", "E2", "E3"):
        assert m[k]["source"].endswith("20261128T235303Z_fill_join_read.md") and m[k]["as_of"] == "2026-11-28T23:57:21Z"
        assert not m[k]["value"].startswith("STALE") and len(m[k]["books"]) == 2
    assert any(x.startswith("book NBA/spread/FADE/yes: 38 / 393 filled") for x in m["E1"]["books_detail"])
    assert m["E1"]["books_detail"][-1].startswith("... 41 more books")


def test_execution_stale_after_seven_days(tmp_path):
    repo = _fj_repo(tmp_path)
    fresh = by_id(d.execution(repo, now=datetime(2026, 12, 5, 23, 57, tzinfo=timezone.utc)))   # 7 d old: not stale
    stale = by_id(d.execution(repo, now=datetime(2026, 12, 6, 23, 58, tzinfo=timezone.utc)))   # 8 d old
    assert not fresh["E1"]["value"].startswith("STALE")
    for k in ("E1", "E2", "E3"):
        assert stale[k]["value"].startswith("STALE (source ran 2026-11-28T23:57:21Z, 8 d old > 7 d) - ALL:") and stale[k]["stale"]


def test_execution_flags_incomplete_join_and_unresolvable(tmp_path):
    body = FJ_BODY.replace("complete=True; settlements 10169 complete=True", "complete=False; settlements 10169 complete=True") \
                  .replace("unresolvable) 0", "unresolvable) 12")
    m = by_id(d.execution(_fj_repo(tmp_path, body=body), now=NOW))
    assert "INCOMPLETE JOIN" in m["E1"]["value"] and "12 orders predate the venue's fill horizon" in m["E1"]["value"]


def test_execution_takes_newest_ran_not_newest_name(tmp_path):
    repo = _fj_repo(tmp_path)
    (repo / d.BOX_D6_DIR / "20261130T000000Z_zzz_fill_join_read.md").write_text(_fj_md(ran="2026-11-20T00:00:00Z"))
    (repo / d.BOX_D6_DIR / "20261130T010000Z_fill_join_read.md").write_text(_fj_md(ran="2026-11-30T01:00:00Z", exit_code=2))
    m = by_id(d.execution(repo, now=NOW))
    assert m["E1"]["as_of"] == "2026-11-28T23:57:21Z"


def test_execution_missing_everything_is_unavailable(tmp_path):
    m = by_id(d.execution(tmp_path, now=NOW))
    assert all(m[k]["status"] == "UNAVAILABLE" and "fill_join_read" in m[k]["reason"] for k in ("E1", "E2", "E3"))


def test_render_prints_book_lines_and_stale(tmp_path):
    repo = _fj_repo(tmp_path)
    out = d.render({"generated": "x", "measures": d.execution(repo, now=datetime(2026, 12, 20, tzinfo=timezone.utc))})
    assert "STALE (source ran" in out and "      book NBA/spread/FADE/yes: " in out and "as of 2026-11-28T23:57:21Z" in out


def test_real_box_result_in_repo_parses():
    """The committed real box output (not a fixture) must parse - guards the render format against drifting from this reader."""
    box = d.newest_box_result(d.REPO, d.FILL_JOIN_GLOB, d.parse_fill_join)
    assert box is not None, "no committed fill_join_read result parses"
    r = box[1]
    assert r["all"]["placed"] > 0 and r["sports"] and r["books"]
    assert sum(s["placed"] for s in r["sports"].values()) == r["all"]["placed"]


def test_proof_unavailable_without_engine(tmp_path):
    assert all(x["status"] == "UNAVAILABLE" for x in d.proof(tmp_path))


def test_proof_from_fixture_engine(tmp_path):
    (tmp_path / "exp_output/CALIBRATION").mkdir(parents=True)
    cells = [{"cell": "a", "release": True, "verdict": "KEEP", "projection": {"date": "2026-11-02"}},
             {"cell": "b", "projection": {"date": "2026-11-09"}}, {"cell": "c", "projection": {"date": None}}]
    (tmp_path / "exp_output/CALIBRATION/engine_1.json").write_text(json.dumps({"generated": "2026-10-09T00:00:00Z", "cells": cells}))
    (tmp_path / "12_EXPLORATORY").mkdir()
    (tmp_path / d.EXPECT_REL).write_text("- **Vs market, every cell:** KEEP ACCRUING ≈ 91%. RULED_OUT ≈ 9%\n")
    m = by_id(d.proof(tmp_path))
    assert m["P1"]["value"] == "1 / 3" and m["P2"]["value"].startswith("1 verdicts, routed")
    assert m["P3"]["value"].startswith("2026-11-02") and "KEEP ACCRUING ~91%" in m["P3"]["value"]


def test_every_value_has_source_and_asof_key():
    for m in d.compute(REPO)["measures"]:
        assert m["source"] and "as_of" in m and (m["status"] == "OK" or m.get("reason"))


def test_exit_zero_unless_strict(tmp_path, capsys):
    assert d.main(["--repo", str(REPO)]) == 0


# --------------------------------------------------------------------------- D4 / D5 (W75.3)
def _arch_repo(tmp_path, comp_toml, seats=None, files=()):
    (tmp_path / "02_ARCHITECTURE_DESIGN/SEATS").mkdir(parents=True)
    (tmp_path / d.COMPONENTS_REL).write_text(comp_toml)
    for sport, text in (seats or {}).items():
        (tmp_path / f"02_ARCHITECTURE_DESIGN/SEATS/{sport}.toml").write_text(text)
    for f in files:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_text("x")
    return tmp_path


COMP = '''
[[component]]
sport = "nfl"
component = "decision_trees"
scaffold = "eng.py"
test = "test_eng.py"
[[component]]
sport = "nfl"
component = "seat_interface"
scaffold = "seat.toml"
test = "pending_test.py"
[[engine]]
sport = "nfl"
data_layer = "manifest.json"
engine = "eng.py"
engine_test = "none"
'''


def test_d5a_counts_only_when_scaffold_and_test_both_exist(tmp_path):
    repo = _arch_repo(tmp_path, COMP, files=["eng.py", "test_eng.py", "seat.toml"])  # pending_test.py absent
    m = by_id(d.d5(repo))["D5a"]
    assert m["status"] == "OK" and "NFL 1/8 (decision_trees)" in m["value"] and "seat_interface" not in m["value"]


def test_d5a_does_not_count_a_pending_entry_or_none(tmp_path):
    repo = _arch_repo(tmp_path, COMP, files=[])
    assert "NFL 0/8" in by_id(d.d5(repo))["D5a"]["value"]


def test_d4_reads_artifacts_on_disk_only(tmp_path):
    repo = _arch_repo(tmp_path, COMP, files=["manifest.json", "eng.py"])
    v = by_id(d.d4(repo))["D4"]["value"]
    assert "NFL: data layer + engine scaffold" in v and "scaffold test" not in v and "NBA: none" in v


def test_d5b_counts_stages_and_ignores_stub_and_missing_evidence(tmp_path):
    seat = '''
[[factor]]
id = "a"
stage = "applied"
evidence = "e1.py"
[[factor]]
id = "b"
stage = "aggregated"
evidence = "e1.py"
[[factor]]
id = "c"
stage = "applied"
evidence = "missing.py"
[[factor]]
id = "d"
stage = "none"
evidence = "n/a"
'''
    repo = _arch_repo(tmp_path, COMP, seats={"nfl": seat, "mlb": "[meta]\nsport='mlb'\n"}, files=["e1.py"])
    v = by_id(d.d5(repo))["D5b"]["value"]
    assert "NFL 1 aggregated/0 interpreted/1 applied of 4" in v   # 'c' cites a file that does not exist -> not counted
    assert "MLB stub (no factors)" in v and "NBA no seat file" in v


def test_d4_d5_unavailable_not_guessed_when_components_missing(tmp_path):
    assert d.d4(tmp_path)[0]["status"] == "UNAVAILABLE"
    assert d.d5(tmp_path)[0]["status"] == "UNAVAILABLE"


def test_compute_includes_d4_d5_on_this_repo():
    ids = {m["id"] for m in d.compute(d.REPO)["measures"]}
    assert {"D4", "D5a", "D5b"} <= ids


# --- W81.1: the three inputs that read UNAVAILABLE/ERROR while the artifacts existed ------------------------------
def test_d1_classifies_nba_player_points_features_by_exact_name():
    ids = {r["id"]: r for r in d.depth_models(REPO) if r["id"].startswith("nba_player_points")}
    assert ids and all(r["status"] == "OK" for r in ids.values()), ids
    assert MANIFEST["models"]  # exact names must not capture prefixed team features
    assert d.classify_feature("home", MANIFEST) == "venue" and d.classify_feature("home_rest", MANIFEST) == "team"


def test_d4_reports_nba_data_layer_from_the_repo():
    v = by_id(d.d4(REPO))["D4"]["value"]
    assert "NBA: data layer" in v and "NBA: none" not in v


def test_p3_modal_regex_parses_the_registered_expectations_file():
    mm = d.MODAL_RE.search((REPO / d.EXPECT_REL).read_text())
    assert mm and mm.group(1).strip() == "KEEP ACCRUING" and mm.group(2) == "91"
    assert d.MODAL_RE.search("**Vs market, every cell:** RULED OUT ≈ 9%")  # the older bold-closing form still parses


def test_b1_counts_ruled_out_but_logging_arms(tmp_path):
    cells = [("A_ML", "T1", "ruled_out"), ("A_ML", "T2", "shadow"), ("A_ML", "T3", "blocked")]
    m = by_id(d.breadth(tmp_path, (cells, {"A_ML"})))
    assert m["B1"]["value"] == "2 / 3" and "1 of the logging cells are RULED_OUT" in m["B1"]["note"]
    assert m["B3"]["value"].startswith("2 of 5")


def test_p2_reads_verdicts_routed_with_closed_hypotheses_not_closed_arms(tmp_path):
    (tmp_path / "exp_output/CALIBRATION").mkdir(parents=True)
    cells = [{"cell": "a", "release": True, "verdict": {"verdict": "RULED_OUT", "routing": {"closed_arms": [], "closed_hypotheses": ["EXP-037"]}},
              "projection": {"date": "2026-11-02"}}]
    (tmp_path / "exp_output/CALIBRATION/engine_1.json").write_text(json.dumps({"generated": "2026-11-12T00:00:00Z", "cells": cells}))
    v = by_id(d.proof(tmp_path))["P2"]["value"]
    assert v.startswith("1 verdicts, routed (1 closed hypotheses, 0 closed arms")


def test_b1_counts_the_two_nfl_game_total_cells_as_logging():
    cells, fams = d.registry_cells(d.REPO)
    nfl = [c for c in cells if c[0] == "NFL_GAME_TOTAL" and c[1] in ("T1", "T2")]
    assert nfl and all(c[2] == "shadow" for c in nfl)
    assert d.registry_closed_cells(d.REPO) == 0


# ---- W129.5: D6 from ONE source (the newest box d6_read), the repo-static count beside it, labelled ----
def _box_d6_md(ran: str, wired: int, registered: int, exit_code: int = 0, trailing: str = "\n") -> str:
    doc = {"arm_order_rows": 10, "ledger_rows": 20, "read_utc": ran,
           "d6": {"wired": wired, "registered": registered,
                  "by_sport": {"nba": {"wired": wired, "registered": registered, "per_layer": [1, 2, 3, 4, 5, 6, 7]}}}}
    return (f"# Box task `d6_read` - x\n\n- ran: {ran} on root@box:/opt/x\n- exit code: {exit_code}\n- command: `d6_read.py`\n\n```\n"
            + json.dumps(doc, indent=1) + trailing + "\n```\n")


def test_parse_box_d6_reads_wired_registered_and_ran():
    r = d.parse_box_d6(_box_d6_md("2026-11-25T04:34:57Z", 18, 129))
    assert (r["ran"], r["summary"]["wired"], r["summary"]["registered"]) == ("2026-11-25T04:34:57Z", 18, 129)


def test_parse_box_d6_rejects_failed_truncated_or_foreign_files():
    assert d.parse_box_d6(_box_d6_md("2026-11-25T04:34:57Z", 18, 129, exit_code=1)) is None
    cut = _box_d6_md("2026-11-25T04:34:57Z", 18, 129)
    assert d.parse_box_d6(cut[: len(cut) // 2]) is None            # output cap cut the JSON
    assert d.parse_box_d6("# Box task `d6_trace_read`\n- ran: 2026-11-25T04:34:57Z\n- exit code: 0\n```\n{}\n```\n") is None


def test_newest_box_d6_goes_by_ran_time_not_file_name(tmp_path):
    res = tmp_path / d.BOX_D6_DIR
    res.mkdir(parents=True)
    (res / "20261124T0025Z_c_d6_read.md").write_text(_box_d6_md("2026-11-24T00:26:50Z", 17, 117))
    (res / "20261125T0500Z_w1271_d6_read.md").write_text(_box_d6_md("2026-11-25T04:34:57Z", 18, 129))
    (res / "20261125T0300Z_zzz_d6_read.md").write_text(_box_d6_md("2026-11-20T00:00:00Z", 13, 117))   # name sorts late, ran early
    (res / "20261126T0000Z_d6_read.md").write_text(_box_d6_md("2026-11-26T00:00:00Z", 99, 129, exit_code=2))  # failed: skipped
    (res / "20261126T0100Z_d6_trace_read.md").write_text(_box_d6_md("2026-11-26T01:00:00Z", 77, 129))        # other task: skipped
    rel, r = d.newest_box_d6(tmp_path)
    assert rel.endswith("20261125T0500Z_w1271_d6_read.md") and r["summary"]["wired"] == 18


def test_d6_headline_is_box_number_with_static_labelled(tmp_path):
    res = tmp_path / d.BOX_D6_DIR
    res.mkdir(parents=True)
    (res / "20261125T0500Z_d6_read.md").write_text(_box_d6_md("2026-11-25T04:34:57Z", 18, 129))
    (m,) = d.d6(tmp_path, now=datetime(2026, 11, 27, tzinfo=timezone.utc))
    assert m["id"] == "D6" and m["value"].startswith("18 / 129 cells wired (box d6_read ran 2026-11-25T04:34:57Z")
    assert "repo-static" in m["value"] and "NOT the D6 number" in m["value"]
    assert m["source"].endswith("d6_read.md") and m["as_of"] == "2026-11-25T04:34:57Z"


def test_d6_without_box_read_says_static_only(tmp_path):
    (m,) = d.d6(tmp_path)
    assert m["value"].startswith("NO BOX READ - repo-static only")


def test_d6_stale_after_seven_days(tmp_path):
    res = tmp_path / d.BOX_D6_DIR
    res.mkdir(parents=True)
    (res / "20261125T0500Z_d6_read.md").write_text(_box_d6_md("2026-11-25T04:34:57Z", 18, 129))
    (m,) = d.d6(tmp_path, now=datetime(2026, 12, 4, tzinfo=timezone.utc))
    assert m["value"].startswith("STALE (source ran 2026-11-25T04:34:57Z, 8 d old > 7 d) - 18 / 129 cells wired")


# ---- W137.6: PRIZE row -----------------------------------------------------------------------------------------------
def _cap_md(ran="2026-12-02T01:00:00Z", fills=True):
    cell = {"cell": "NBA|S|T1|FADE", "sport": "NBA", "market_type": "S", "band": "T1", "arm": "FADE", "n_orders": 50,
            "cross_touch_contracts": {"n": 50, "p25": 20, "median": 100, "p75": 200}, "entry_price": {"median": 0.5},
            "opportunities_per_day": 10.0}
    cap = {"as_of_utc": ran, "orders": {"cells": [cell]}}
    if fills:
        cap["fills"] = {"cells_judged": 0, "cells_total": 1, "cells": {},
                        "arm_sport": {"FADE|NBA": {"net": 0.1, "lo": -0.05, "hi": 0.25, "fill_rate": 0.1, "n_fills": 40, "n_games": 12}}}
    return f"# Box task `capacity_read` - x\n\n- ran: {ran} on root@box:/opt/x\n- exit code: 0\n\n```\n{json.dumps(cap)}\n\n```\n"


def test_prize_row_point_interval_and_judged_count(tmp_path):
    res = tmp_path / d.BOX_D6_DIR
    res.mkdir(parents=True)
    (res / "20261202T010000Z_capacity_read.md").write_text(_cap_md())
    m = d.prize(tmp_path, NOW)[0]
    assert m["id"] == "PRIZE" and m["status"] == "OK"
    # $10k wants 200 contracts, event cap $25 = 50, depth 100 -> 50; 10 opps x 0.1 fill = 1/day -> 50 contracts/day
    assert m["usd_per_day"] == 5.0 and m["low"] == -2.5 and m["high"] == 12.5 and m["cells_judged"] == 0
    assert "spans 0" in m["value"] and "scenario knobs" in m["value"]


def test_prize_is_unavailable_without_fills_or_file(tmp_path):
    assert d.prize(tmp_path, NOW)[0]["status"] != "OK"
    res = tmp_path / d.BOX_D6_DIR
    res.mkdir(parents=True)
    (res / "20261202T010000Z_capacity_read.md").write_text(_cap_md(fills=False))
    assert d.prize(tmp_path, NOW)[0]["status"] != "OK"


def test_other_rows_are_unchanged_by_the_prize_row(tmp_path):
    """Fixed fixture: every non-PRIZE measure in compute() equals what the pre-W137.6 functions return, byte for byte."""
    _fj_repo(tmp_path)
    got = [m for m in d.compute(tmp_path)["measures"] if m["id"] not in ("PRIZE", "THRU", "POWER", "R1", "R2", "CF")]   # W147.3: THRU is a new row; W153.3: R1 / R2 (RUNNING) likewise; W155.2: CF (COUNTERFACTUAL, outside E1-E3)
    want = []
    for fn in (d.breadth, d.breadth_honest, d.depth, d.d4, d.d5, d.d6, d.execution, d.proof):
        try:
            want.extend(fn(tmp_path))
        except Exception as e:  # same fallback compute() uses
            want.append(d.m_err(fn.__name__, f"{type(e).__name__}: {e}", fn.__name__))
    assert json.dumps(got, sort_keys=True) == json.dumps(want, sort_keys=True)
    assert [m["id"] for m in got].count("PRIZE") == 0


def test_d6_reads_past_a_mem_wait_line_and_counts_built_apart_from_winning():
    import json as _j, importlib.util, pathlib
    sp = importlib.util.spec_from_file_location("dto_built", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "distance_to_optimum.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    doc = {"d6": {"wired": 2, "registered": 10}, "missing_exactly_one_layer": [{"missing": "5 held-out net"}, {"missing": "7 fills"}]}
    text = "- ran: 2026-12-23T06:56:12Z on x\n- exit code: 0\n\n```\n[mem-wait] waited 0s; MemAvailable=496MB\n" + _j.dumps(doc) + "\n\n```\n"
    r = m.parse_box_d6(text)
    assert r and r["summary"]["built"] == 3 and r["summary"]["wired"] == 2


def test_a_finished_cell_that_loses_is_built_not_wired():
    from prediction_market_bot.decision_trees import coverage
    cell = {"market_type": "X", "band": "T3", "sport": "nba", "layers": [True, True, True, True, False, True, True], "wired": False, "l5": {}}
    s = coverage.d6_summary([cell])
    assert (s["built"], s["wired"]) == (1, 0)
