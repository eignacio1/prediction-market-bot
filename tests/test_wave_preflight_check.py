"""wave_preflight_check flags names that do not exist and passes names that do (W104 / W105)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("wpc", ROOT / "scripts" / "wave_preflight_check.py")
wpc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wpc)


def _run(tmp_path, body):
    f = tmp_path / "draft.md"
    f.write_text("## ▶ NOW — WAVE X\n" + body + "\n## Needs your decision\n")
    return wpc.main(["--text", str(f)])


def test_real_names_pass(tmp_path, capsys):
    assert _run(tmp_path, "Read `scripts/box_tasks.py` and scripts/muse_check.py; gap GG-2073.") == 0


def test_missing_script_and_switch_fail(tmp_path, capsys):
    rc = _run(tmp_path, "Extend `scripts/no_such_reader_zz.py` behind PM_NO_SUCH_SWITCH_ZZ; task no_such_zz_read.")
    out = capsys.readouterr().out
    assert rc == 1 and "no_such_reader_zz.py" in out and "PM_NO_SUCH_SWITCH_ZZ" in out and "no_such_zz_read" in out


def test_new_files_are_allowed(tmp_path, capsys):
    assert _run(tmp_path, "Build a new `scripts/brand_new_zz.py` + tests.") == 0


# --- wave structure (rules cleanup 2026-12-21: checkable rules live in the checker, not in prose) ---
GOOD_HEADER = "**Dependencies:** none.\n**Already ours:** used: the rows file. Not used: the box, no need.\n**Audit:** two findings, both fixed before sending.\n**Pushback:** these blocks move rows; nothing else was ready.\n**Connector:** block 1 wires the rows into the tree.\n**Directives:** D-01, D-02, D-22 read and met.\n**Earl's list:** EL-01.\n**Rules:** Hard Rule 17; `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`.\n"


INPUTS = "Inputs:\n- the rows file in the repo. Repo read, no pull.\n"


def _blk(n, purpose="DEPTH - rows on the box", end=True, inputs=INPUTS):
    return f"### W9.{n} - block\nPURPOSE: {purpose}\nEXPERT: a specialist in rows, who would reject a stale one.\nIF IT WORKS: the leaf places orders. If it fails: the leaf is turned off.\nMETHODS: M1\n{inputs}\nwork\n" + ("END OF BLOCK\n" if end else "")


def test_well_formed_wave_passes(tmp_path, capsys):
    assert _run(tmp_path, GOOD_HEADER + _blk(1) + _blk(2, "PLUMBING - land the PRs")) == 0


def test_two_plumbing_blocks_fail(tmp_path, capsys):
    rc = _run(tmp_path, GOOD_HEADER + _blk(1, "PLUMBING - fix a") + _blk(2, "PLUMBING - fix b") + _blk(3))
    assert rc == 1 and "2 PLUMBING blocks" in capsys.readouterr().out


def test_purpose_without_kind_and_missing_end_fail(tmp_path, capsys):
    rc = _run(tmp_path, GOOD_HEADER + _blk(1, "four built results sit unmerged", end=False))
    out = capsys.readouterr().out
    assert rc == 1 and "does not open with its kind" in out and "END OF BLOCK" in out


def test_header_needs_dependencies_and_delivery(tmp_path, capsys):
    rc = _run(tmp_path, "five Opus blocks\n" + _blk(1))
    out = capsys.readouterr().out
    assert rc == 1 and "Dependencies" in out and "Hard Rule 17" in out and "Opus" in out


def test_ci_wait_and_future_time_lines_fail_unless_negated(tmp_path, capsys):
    body = GOOD_HEADER + "### W9.1 - b\nPURPOSE: PROOF - n\nMETHODS: M4\nWait until the slate settles.\nDone when merged.\n" \
        "Never wait on CI.\nEND OF BLOCK\n"
    rc = _run(tmp_path, body)
    out = capsys.readouterr().out
    assert rc == 1 and "future time" in out and "waits on CI" in out and "Never wait on CI" not in out


def test_text_without_blocks_skips_structure(tmp_path, capsys):
    assert _run(tmp_path, "Read `scripts/box_tasks.py`.") == 0


def test_new_switch_and_id_are_allowed(tmp_path, capsys):
    assert _run(tmp_path, "Add a new switch PM_BRAND_NEW_ZZ and a new hypothesis H-BRAND-NEW-ZZ-1.") == 0


def test_operator_requested_plumbing_is_not_counted(tmp_path, capsys):
    body = GOOD_HEADER + _blk(1, "PLUMBING - fix a") + _blk(2, "PLUMBING (OPERATOR-REQUESTED) - burn gaps") + _blk(3)
    assert _run(tmp_path, body) == 0


def test_block_without_methods_line_fails(tmp_path, capsys):
    body = GOOD_HEADER + "### W9.1 - b\nPURPOSE: DEPTH - n\nwork\nEND OF BLOCK\n"
    assert _run(tmp_path, body) == 1 and "METHODS" in capsys.readouterr().out


def test_block_without_inputs_or_with_an_empty_list_fails(tmp_path, capsys):
    for inputs in ("", "Inputs:\n"):
        rc = _run(tmp_path, GOOD_HEADER + _blk(1, inputs=inputs))
        assert rc == 1 and "'Inputs:'" in capsys.readouterr().out


def test_a_pull_without_a_cost_fails(tmp_path, capsys):
    for entry in ("- pull the season tape.", "- pull the season tape, 4,000 calls.", "- pulls at 8 req/s.",
                  "- no pull for the rows; then pull the tape."):
        rc = _run(tmp_path, GOOD_HEADER + _blk(1, inputs=f"Inputs:\n{entry}\n"))
        assert rc == 1 and "mentions a pull" in capsys.readouterr().out, entry


def test_a_priced_pull_and_a_no_pull_entry_pass(tmp_path, capsys):
    inputs = ("Inputs:\n- pull the tape: 4,000 calls at\n  8 req/s.\n- pull the schedule, about 20 min.\n"
              "- No data pull in this block.\n- the open pull request on this branch.\n")
    assert _run(tmp_path, GOOD_HEADER + _blk(1, inputs=inputs)) == 0


def test_an_input_that_warns_about_itself_must_be_answered(tmp_path):
    from scripts.wave_preflight_check import input_warnings, open_gaps
    (tmp_path / "q").mkdir()
    (tmp_path / "q" / "money.py").write_text("TABLE = 'fees.json'\n")
    (tmp_path / "q" / "fees.json").write_text('{"_about": "Known gap: maker 0 understates the fee"}')
    files = ["q/money.py", "q/fees.json"]
    gaps = open_gaps("### GG-1 - fee lookup\n**Status:** OPEN\n`money.py` returns 0\n### GG-2 - old\n**Status:** RESOLVED\n`money.py`\n")
    blk = "Inputs:\n- `q/money.py` fee(). Repo read.\n\nwork\n"
    out = input_warnings(blk, files, gaps, tmp_path)   # the W129 case: the module is clean, the table it loads is not
    assert len(out) == 2 and "fees.json" in out[0] + out[1] and "GG-1" in out[0] + out[1]
    ok = blk + "\nKnown limits: fees.json has maker 0 on game lines (GG-1); use the endpoint's rate.\n"
    assert input_warnings(ok, files, gaps, tmp_path) == []


def test_a_proof_block_must_be_able_to_see_what_it_looks_for():
    from scripts.wave_preflight_check import power_finding
    assert "no 'Power:" in power_finding("PURPOSE: PROOF - x\n")
    small = "Power: 200 judge games, detects 4.5c; expected 3c (W172.1).\n"   # the W133 case
    assert "add games" in power_finding(small)
    assert power_finding(small + "UNDERPOWERED ON PURPOSE: a first look, sets the next sample.\n") is None
    assert power_finding("Power: 650 judge games, detects 2.5c; expected 3c.\n") is None


def test_the_last_waves_lessons_must_be_in_the_library():
    from scripts.wave_preflight_check import library_finding
    lib = "**Lessons harvested through: Wave 172.**"
    assert library_finding("### W173.1 - x", lib) is None
    assert "Wave 173" in library_finding("### W174.1 - x", lib)
    assert library_finding("### W174.1 - x", "") and library_finding("no blocks", "") is None


def test_block_without_an_expert_line_fails(tmp_path, capsys):
    body = GOOD_HEADER + _blk(1).replace("EXPERT: a specialist in rows, who would reject a stale one.\n", "")
    assert _run(tmp_path, body) == 1 and "EXPERT" in capsys.readouterr().out


def test_wave_must_say_what_it_already_owns(tmp_path, capsys):
    body = GOOD_HEADER.replace("**Already ours:** used: the rows file. Not used: the box, no need.\n", "") + _blk(1)
    assert _run(tmp_path, body) == 1 and "Already ours" in capsys.readouterr().out


def test_a_wave_needs_an_audit_line_and_each_block_a_consequence(tmp_path, capsys):
    body = GOOD_HEADER.replace("**Audit:** two findings, both fixed before sending.\n", "") + _blk(1).replace("IF IT WORKS:", "Maybe:")
    assert _run(tmp_path, body) == 1
    out = capsys.readouterr().out
    assert "**Audit:**" in out and "IF IT WORKS:" in out


def test_the_lines_the_december_cleanup_dropped_are_required(tmp_path, capsys):
    body = "\n".join(ln for ln in GOOD_HEADER.splitlines() if not ln.startswith(("**Pushback", "**Connector", "**Directives"))) + "\n" + _blk(1)
    assert _run(tmp_path, body) == 1
    out = capsys.readouterr().out
    assert all(f"**{x}:**" in out for x in ("Pushback", "Connector", "Directives"))


def test_a_wave_must_move_a_row_of_earls_list():
    from scripts.wave_preflight_check import EARLS_LIST, earls_list_finding, earls_list_status
    t = "| EL-01 | a | b | c | SHRUNK |\n| EL-02 | a | b | c | DONE |\n"
    assert earls_list_finding("nothing", t) and earls_list_finding("**Earl's list:** EL-02 only", t)
    assert "EL-99" in earls_list_finding("**Earl's list:** EL-99", t)
    assert earls_list_finding("**Earl's list:** EL-01 (rank them)", t) is None
    real = earls_list_status(EARLS_LIST.read_text())
    assert len(real) >= 15 and all(v.startswith(("UNTOUCHED", "SHRUNK", "BUILT, NOT USED", "MOVING", "DONE", "OPEN GOAL")) for v in real.values())


def test_one_subject_one_terminal_and_no_bet_test_on_a_worse_price():
    from scripts.wave_preflight_check import shape_findings
    b = lambda n, subj, bet: f"### W180.{n} - x\nSUBJECT: {subj}\nBET TEST: {bet}\nEND OF BLOCK\n"
    ok = b(1, "NBA game price", "none") + b(2, "NHL game price", "ours 2.31 kalshi 2.33 `a.md`")
    assert shape_findings(ok) == []
    assert any("same SUBJECT as W180.1" in f for f in shape_findings(b(1, "NBA game price", "none") + b(2, "nba  Game-Price", "none")))
    assert any("fix the model first" in f for f in shape_findings(b(1, "NBA game price", "ours 14.62 kalshi 14.22 `a.md`")))
    assert any("without showing both misses" in f for f in shape_findings(b(1, "NBA game price", "yes, the tree")))
    assert shape_findings(b(1, "Whole board", "routing - every cell ships NO_BET")) == []  # W164: the tree never waits for the price
    assert len(shape_findings("### W180.1 - x\nEND OF BLOCK\n")) == 2
    assert shape_findings("### W179.1 - x\nEND OF BLOCK\n") == []


def test_from_wave_182_a_block_is_drawn_from_the_backlog():
    from scripts.wave_preflight_check import shape_findings
    b = "### W182.1 - x\n```\nW182.1 - DEPTH - MODEL: Sonnet\n{}SUBJECT: X\nBET TEST: none\nEND OF BLOCK\n```\n"
    assert any("BACKLOG" in f for f in shape_findings(b.format("")))
    assert any("not a subject" in f for f in shape_findings(b.format("BACKLOG: S-999\n")))
    assert not any("BACKLOG" in f for f in shape_findings(b.format("BACKLOG: S-01\n")))


def test_from_wave_183_a_block_names_its_answer_key_and_the_check_on_it():
    """W175: repeating a number proves the arithmetic, not the list it was graded on."""
    from scripts.wave_preflight_check import shape_findings
    b = "### W183.1 - x\n```\nW183.1 - DEPTH\nSUBJECT: NFL margin\nBACKLOG: S-01\nBET TEST: none\n{}IF IT WORKS: a. If not: b.\n```\n"
    missing = lambda t: any("TRUTH" in f for f in shape_findings(b.format(t)))  # noqa: E731
    assert missing("")
    assert missing("TRUTH: nflverse games list\n")
    assert not missing("TRUTH: starters in games.csv checked against play-by-play: 61 of 5726 differ, corrected\n")
    assert not missing("TRUTH: none - memory only, nothing is graded\n")
    assert not any("TRUTH" in f for f in shape_findings(b.replace("183", "182").format("")))


def test_from_wave_183_a_model_block_carries_the_windows_pilot_and_the_skill_chain():
    """W176: 182.2 named an expert and then asked for a straight line on old errors."""
    from scripts.wave_preflight_check import shape_findings
    b = "### W183.1 - x\n```\nW183.1 - DEPTH\nSUBJECT: X\nBET TEST: none\nPURPOSE: DEPTH D4 (NBA). x\n{}END OF BLOCK\n```\n"
    good = "CHAIN: load M2 > diagnose M3 > build M2 > calibrate M1 > judge M10\nPILOT: possessions 18.403 against 18.479 `a/pilot.py`\n"
    f = shape_findings(b.format(""))
    assert any("PILOT" in x for x in f) and any("CHAIN" in x for x in f)
    assert not any("PILOT" in x or "CHAIN" in x for x in shape_findings(b.format(good)))
    assert any("CHAIN" in x for x in shape_findings(b.format(good.replace("diagnose M3 > ", ""))))
    assert not any("PILOT" in x for x in shape_findings(b.replace("PURPOSE: DEPTH D4 (NBA)", "PURPOSE: BREADTH B4").format("")))


def test_from_wave_183_nothing_new_is_built_and_every_block_changes_a_decision():
    """Operator 12-25 17:49 PT. The 11-30 cohesion rule died as a line that accepted "none"."""
    from scripts.wave_preflight_check import shape_findings, structure_findings
    b = "### W183.1 - x\n```\nW183.1 - DEPTH\nBACKLOG: {}\n{}SUBJECT: X\nBET TEST: none\nEND OF BLOCK\n```\n"
    good = "DECIDES DIFFERENTLY: the NBA points cells at T1 and T2; shown on one game of the slate\n"
    assert any("frozen" in f for f in shape_findings(b.format("S-13", good)))
    f = shape_findings(b.format("S-20", good))
    assert not any("frozen" in x or "DECIDES" in x for x in f)
    assert any("DECIDES" in x for x in shape_findings(b.format("S-20", "")))
    none = GOOD_HEADER.replace("block 1 wires the rows into the tree.", "none this wave, nothing was ready.")
    assert any("connects nothing" in x for x in structure_findings(none + b.format("S-20", good)))
