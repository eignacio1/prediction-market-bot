"""W149.3 (PROOF P1) -- why a logged candidate leaf id is not in its frozen artifact, and descriptive readers that never read a
contaminated legacy arm. Counts only; no score. The frozen scorers are not touched."""
import json
import re
import subprocess
import sys

sys.path.insert(0, "scripts")
import map_leaf_cause_read as m  # noqa: E402

from prediction_market_bot.decision_trees import leaf_map as lm  # noqa: E402
from prediction_market_bot.decision_trees import shadow_route as sr  # noqa: E402
from prediction_market_bot.decision_trees.candidate_arm import OWN_OVERRIDE, artifact_arm, reader_arm  # noqa: E402

V2 = json.load(open(lm.map_path("v2")))["leaves"]
V1 = json.load(open(lm.map_path("v1")))["leaves"]


def _mk(name, version, leaf, **k):
    return {"sport": "NBA", "ts_utc": "2026-12-01T00:00:00Z", "router_candidates": {name: {"map_version": version, "leaf_id": leaf, "arm": "RIDE", **k}}}


def test_own_override_set_matches_shadow_route():
    assert tuple(OWN_OVERRIDE) == tuple(sr._OWN_OVERRIDE)


def test_every_cause_is_reachable_and_counts_reconcile():
    v2_only = next(k for k in V2 if k.startswith("NBA|") and k not in V1)           # in router v2, dropped by v1
    rows = [
        _mk("router_v2", "v2", "NBA|NBA_PLAYER_POINTS|T3|2|flat"),                    # props: by design
        _mk("router_v2", "v2", "NBA|NBA_WEIRD|T3|2|flat"),                            # other market type
        _mk("router_v2", "v2", "NBA|NBA_SPREAD|T9|2|flat"),                           # band
        _mk("router_v2", "v2", "NBA|NBA_SPREAD|" + next(k for k in V2 if "NBA_SPREAD" in k).split("|")[2] + "|7|flat"),  # bin label
        _mk("router_v2", "v2", "NBA|NBA_SPREAD|T3"),                                  # not 5 parts
        _mk("router_v2", "v2", "XXX|NBA_SPREAD|T3|2|flat"),                           # sport
        _mk("nba_depth", "v1+nba_depth", v2_only, map_arm="NO_BET"),                  # v1 dropped it
        _mk("pot_of_gold", "pot_of_gold", "KXNBAGAME/T3/b1"),                         # own table
        _mk("router_v2", "v2", next(k for k in V2 if k.startswith("NBA|"))),          # in artifact: not counted
    ]
    out = m.tally(rows)
    r2, dp, pg = out["NBA|router_v2"], out["NBA|nba_depth"], out["NBA|pot_of_gold"]
    assert r2["rows"] == 7 and r2["leaf_not_in_artifact"] == 6
    assert r2["causes"] == {"key_not_5_parts": 1, "sport_not_in_map": 1, "player_prop_market_type": 1, "market_type_not_in_map": 1,
                            "band_not_in_map": 1, "bin_or_move_not_in_vocab": 1}
    assert dp["causes"] == {"leaf_in_v2_not_in_this_map": 1} and dp["not_in_artifact_new"] == 1
    assert pg["causes"] == {"own_table_leaf_id": 1}
    for x in out.values():
        assert sum(x["causes"].values()) == x["leaf_not_in_artifact"] == x["not_in_artifact_legacy"] + x["not_in_artifact_new"]


def test_output_has_no_score_keys_and_imports_no_scorer():
    out = m.tally([_mk("router_v2", "v2", "NBA|NBA_PLAYER_POINTS|T3|2|flat")])
    keys = set()

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                keys.add(str(k))
                walk(v)
    walk(out)
    assert not {k for k in keys if re.search(r"(^|_)(mean|lo90|hi90|p|ci|pvalue|p_value|brier|net)($|_)", k)}
    src = open("scripts/map_leaf_cause_read.py").read()
    assert not re.search(r"^\s*(from|import)\s.*(score_test|cluster_bootstrap|\bdue\b|LOOKS)", src, re.M)
    assert "LOOKS.json" not in re.sub(r'""".*?"""', "", src, flags=re.S) and "open(" in src and "'w'" not in src and '"w"' not in src


def test_box_task_is_allowlisted_read_only():
    import box_tasks as bt
    assert bt.TASKS["map_leaf_cause_read"].endswith("scripts/map_leaf_cause_read.py")


def test_reader_arm_rules():
    lid = next(k for k, v in V2.items() if not v.get("thin"))
    art = artifact_arm("v2", lid)
    assert art == V2[lid]["arm"]
    # new row: its map_arm, whatever the post-split arm says
    assert reader_arm("router_v2", {"arm": "RIDE", "map_arm": "NO_BET"}) == ("NO_BET", "own")
    # legacy map-pure row: the artifact's arm for the leaf, not the (possibly overridden) logged arm
    assert reader_arm("router_v2", {"arm": "ZZZ", "map_version": "v2", "leaf_id": lid}) == (art, "recovered")
    # legacy depth / props row: unknown, excluded, NEVER rescored from the router_v2 artifact
    for n in ("nba_depth", "nba_props"):
        assert reader_arm(n, {"arm": "RIDE", "map_version": "v2", "leaf_id": lid}) == (None, "excluded_own_override_unknown")
    # legacy row whose leaf the artifact does not hold: excluded
    assert reader_arm("router_v2", {"arm": "RIDE", "map_version": "v2", "leaf_id": "NBA|NBA_PLAYER_POINTS|T3|2|flat"}) == (None, "excluded_leaf_not_in_artifact")
    assert reader_arm("router_v2", {"arm": "ERROR"}) == ("ERROR", "error")


def test_weekly_slim_counts_exclusions_and_emits_no_arm():
    from prediction_market_bot.decision_trees.evidence import weekly as w
    w.EXCLUDED_OWN_ARM.clear()
    lid = next(k for k, v in V2.items() if not v.get("thin"))
    r = {"sport": "NBA", "router_candidates": {"nba_depth": {"arm": "RIDE", "map_version": "v1+nba_depth", "leaf_id": lid},
                                                "router_v2": {"arm": "RIDE", "map_arm": "NO_BET"}}}
    out = w._slim(r)["router_candidates"]
    assert out["nba_depth"] == {"arm": None} and out["router_v2"] == {"arm": "NO_BET"}
    assert dict(w.EXCLUDED_OWN_ARM) == {"NBA|nba_depth|excluded_own_override_unknown": 1}


def test_dashboard_tally_excludes_unknown_own_arm():
    import web_dashboard as wd
    acc = {}
    wd._candidate_tally({"sport": "NBA", "router": {"arm": "NO_BET"}, "router_candidates": {
        "nba_depth": {"arm": "RIDE", "map_version": "v1+nba_depth", "leaf_id": "x"}, "router_v2": {"arm": "RIDE", "map_arm": "NO_BET"}}}, acc)
    s = {(r["sport"], r["candidate"]): r for r in wd._candidate_summary(acc)["rows"]}
    assert s[("NBA", "nba_depth")]["rows"] == 0 and s[("NBA", "nba_depth")]["excluded_own_arm_unknown"] == 1
    assert s[("NBA", "router_v2")]["rows"] == 1 and s[("NBA", "router_v2")]["same_as_v1"] == 1


def test_frozen_scorers_untouched():
    out = subprocess.run(["git", "diff", "--name-only", "origin/main", "--", "src/prediction_market_bot/quant/leaf_map_v2_forward.py",
                          "src/prediction_market_bot/quant/leaf_map_forward.py", "src/prediction_market_bot/quant/leaf_key_fav.py"],
                         capture_output=True, text=True).stdout.strip()
    assert out == ""
