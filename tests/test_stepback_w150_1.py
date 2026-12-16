"""W150.1 step-back: arithmetic, blob handling and a smoke run on fixtures (no forward outcomes are read)."""
import importlib.util
import json
import os
from datetime import date

P = os.path.join(os.path.dirname(__file__), "..", "12_EXPLORATORY", "edge_location", "power_ledger", "stepback_w150_1.py")
spec = importlib.util.spec_from_file_location("stepback_w150_1", P)
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


def test_n_fixed_matches_prereg_values():
    assert round(S.n_fixed(0.5, 0.05)) == 618          # H-DEPTH-NFL-V3-1 side 5c (PREREG 619)
    assert round(S.n_fixed(0.5, 0.10)) == 155          # H-EXEC-4 lead, independent fills
    assert abs(S.n_fixed(0.1126, 0.0448) - 39.04) < 0.1  # earned-leaf qualification draft
    assert S.n_fixed(0.5, 0) != S.n_fixed(0.5, 0)       # nan


def test_reach_rate_and_season_end():
    d, ok, by_end = S.reach(date(2026, 12, 6), 0, 14, 7.0, date(2027, 1, 10))
    assert d == "2026-12-20" and ok and by_end == 35.0
    d, ok, _ = S.reach(date(2026, 12, 6), 0, 100, 7.0, date(2027, 1, 10))
    assert not ok
    assert S.reach(date(2026, 12, 6), 0, 5, 0, None)[0] is None


def test_post_rule_pooling_is_not_faster_for_a_large_effect():
    n_pool, fp = S.post_rule(0.30, 0.05, 0.023)
    assert n_pool > S.n_fixed(0.30, 0.05) and fp < 0.05
    n_loose, _ = S.post_rule(0.30, 0.03, 0.023)
    assert n_loose < S.n_fixed(0.30, 0.03)              # small effect inside the prior: pooling helps


def test_dersimonian_laird_homogeneous_is_tau_zero():
    k, mu, tau, _ = S.dersimonian_laird([(0.01, 0.03), (0.0, 0.03), (0.02, 0.03), (0.01, 0.03)])
    assert tau == 0.0 and k == 4 and abs(mu - 0.01) < 1e-9
    assert S.dersimonian_laird([(0.3, 0.01), (-0.3, 0.01), (0.0, 0.01)])[2] > 0.1


def test_sequential_factors_bounds():
    f = S.sequential_factors(paths=1500)
    assert abs(f["fixed"] - 6.18) < 0.01
    assert 0.9 < f["obf"]["inflation"] < 1.15 and f["obf"]["asn_at_2theta"] < f["obf"]["asn_at_theta"]
    assert f["msprt"]["false_claim_at_0"] < 0.06 and f["msprt"]["asn_at_2theta"] < f["msprt"]["asn_at_theta"]
    assert f["msprt"]["inflation"] > 1.2


def test_load_blob_recovers_cells_when_the_middle_is_cut(tmp_path):
    cells = [{"cell": "X", "sport": "NFL", "market_type": "SPREAD", "settle_dates": {"2026-12-01": 3}}]
    full = '{"generated": "g", "cells": %s, "archive_games_per_day": {"2026-09-13": {"A": 1}, "2026-09-14": {"A": 2}}}' % json.dumps(cells)
    head = full[:full.index('"2026-09-13"')]
    tail = '"2026-09-14": {"A": 2}}}'
    f = tmp_path / "r.md"
    f.write_text("hdr\n" + head + "\n\n[... 9 bytes cut ...]\n\n" + tail + "\n```\n")
    blob, note = S.load_blob(str(f))
    assert blob["cells"][0]["cell"] == "X" and "cut" in note and "2026-09-14" in blob["archive_games_per_day"]
    assert S.games_per_week(blob, date(2026, 12, 5)) == {"NFL": 1.5}


def test_smoke_build_and_render_on_repo_files():
    repo = os.path.abspath(os.path.join(os.path.dirname(P), "..", "..", ".."))
    blob_path = os.path.join(repo, "04_EXECUTION/BOX_TASKS/results/20261205T222021Z_proof_calendar_read.md")
    if not os.path.exists(blob_path):
        return
    asof = date(2026, 12, 6)
    blob, note = S.load_blob(blob_path)
    looks = S.leaf_look_stats(os.path.join(repo, "12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json"))
    reach, ratios = S.leaf_reach(os.path.join(repo, "12_EXPLORATORY/evidence_design/power_calendar.json"), asof)
    ex4 = S.exec4_counts(os.path.join(repo, "12_EXPLORATORY/edge_location/exec_fills/look_1_obf.json"))
    tbl = S.build(asof, blob, note, looks, reach, ratios, ex4, S.sequential_factors(paths=800))
    tbl["designs"] = S.designs(tbl)
    md = S.render_md(tbl)
    assert "Three designs" in md and "H-DEPTH-NFL-V3-1" in md and "What the numbers rest on" in md
    assert looks["looks"] == 112 and 0.2 < looks["sd_med"] < 0.4  # W157.1: 83 printed + 29 transcribed from the JSON tail
    assert "net" not in json.dumps(ex4)                 # counts only
