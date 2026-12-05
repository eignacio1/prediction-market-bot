"""W146.2: the LEAF-MAP-V2-FWD scorer as pre-registered, and POT_OF_GOLD reachable from a leaf map (GG-2051)."""
import importlib.util
import json

import pytest

from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.quant import leaf_map_v2_forward as m2
from prediction_market_bot.quant import retro_route as rr

V1 = json.load(open("src/prediction_market_bot/decision_trees/leaf_map.json"))
START = "2026-12-05T00:00:00Z"  # after DEPLOY


def _v1_leaf(arm="RIDE", sport=None):
    for k, v in sorted(V1["leaves"].items()):
        s, mt, band, b, mv = k.split("|")
        if v["arm"] == arm and not v["thin"] and mv == "na" and (sport is None or s == sport) and s in m2.SPORTS and not mt.endswith("MONEYLINE"):
            return s, mt, band, int(b)
    raise AssertionError("no leaf")


BIN_MID = {0: 0.25, 1: 0.42, 2: 0.58, 3: 0.72, 4: 0.88}


def _row(s, mt, band, b, i, y=1.0, arm="NO_BET", start=START, p=None, leaf_id="auto", sha=m2.MAP_SHA256, mid=None):
    mid = BIN_MID[b] if mid is None else mid
    lid = "|".join([s, mt, band, str(b), "na"]) if leaf_id == "auto" else leaf_id
    return {"sport": s, "market_type": mt, "band": band, "market_ticker": "KX%s-G%d-T%d" % (s, i, i), "run_id": "r1",
            "event_ticker": "KX%s-G%d" % (s, i), "mid": mid, "yes_bid": mid - 0.01, "yes_ask": mid + 0.01, "y": y,
            "ts_utc": "2026-12-04T20:00:00Z", "start_time_utc": start, "p_yes": p,
            "router_candidates": {m2.CAND: {"arm": arm, "leaf_id": lid, "map_sha256": sha}}}


# ---- GG-2051: POT_OF_GOLD in LeafMap.decide ----

def _pot_map(lid):
    return lm.LeafMap({"version": "t", "leaves": {lid: {"arm": "POT_OF_GOLD", "thin": False}}})


def _r(mid, mt="NBA_SPREAD", yb=None, ya=None):
    return lm.LeafMap.row_for("NBA", mt, "T3", mid, None, "KXNBASPREAD-X-T1", mid - 0.01 if yb is None else yb,
                              mid + 0.01 if ya is None else ya)


def test_pot_of_gold_buys_the_longshot_side():
    for mid, side in ((0.08, "yes"), (0.92, "no"), (0.12, "yes"), (0.88, "no")):
        r = _r(mid)
        d = _pot_map(lm.LeafMap({"leaves": {}}).leaf_id(r)).decide(r)
        assert (d.arm, d.side, d.reason) == ("POT_OF_GOLD", side, "leaf_arm:POT_OF_GOLD")


def test_pot_of_gold_no_longshot_price_is_no_bet():
    for mid in (0.20, 0.50, 0.80):
        r = _r(mid)
        d = _pot_map(lm.LeafMap({"leaves": {}}).leaf_id(r)).decide(r)
        assert (d.arm, d.side, d.reason) == ("NO_BET", None, "pot_needs_longshot_price")


def test_pot_side_matches_the_scorers_pot_arm():
    """The side the router would take is the side retro_route.extra_nets scores (one definition of the arm)."""
    for mid in (0.05, 0.14, 0.86, 0.95):
        r = {**_r(mid), "y": 1.0}
        d = _pot_map(lm.LeafMap({"leaves": {}}).leaf_id(r)).decide(r)
        assert rr.extra_nets(r)["POT_OF_GOLD"] == pytest.approx(rr.side_net(r, d.side.upper()))


def test_v1_decisions_are_unchanged_and_other_unknown_arms_still_refused():
    v1 = lm.LeafMap(V1)
    assert all(rec["arm"] in ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM", "NO_BET") for rec in V1["leaves"].values())
    r = _r(0.5)
    d = lm.LeafMap({"leaves": {v1.leaf_id(r): {"arm": "WAT", "thin": False}}}).decide(r)
    assert d.reason == "unknown_arm:WAT"


# ---- the scorer ----

def test_population_rules_erratum_sha_and_forward_boundary():
    s, mt, band, b = _v1_leaf()
    rows = [_row(s, mt, band, b, 1),
            _row(s, mt, band, b, 2, start="2026-12-04T15:05:40Z"),            # not strictly after DEPLOY
            _row(s, mt, band, b, 3, start="2026-12-04T15:05:41Z"),            # forward
            _row(s, mt, band, b, 4, leaf_id=None, arm="RIDE"),                # Erratum 1: pre-fix RIDE with null leaf
            _row(s, mt, band, b, 5, sha="0" * 64),                            # wrong map
            {**_row(s, mt, band, b, 6), "router_candidates": {}},             # no challenger block
            _row("MLB", "MLB_SPREAD", band, b, 7)]                            # out of scope
    sk = {}
    out = m2.forward_rows(rows, sk)
    assert sorted(r["event_ticker"] for r in out) == ["KX%s-G1" % s, "KX%s-G3" % s]
    assert sk["challenger_leaf_id_null"] == 1 and sk["challenger_sha_mismatch"] == 1 and sk["no_challenger_block"] == 1
    assert sk["not_forward"] == 2  # the boundary row and the MLB row
    assert all(r["cl"] == "|".join([s, mt, band, str(b), "na"]) for r in out)


def test_streaming_dedupe_equals_retro_route_dedupe():
    import random
    rnd = random.Random(7)
    raw = []
    for i in range(300):
        s, mt, band, b = _v1_leaf()
        mt = rnd.choice([mt, "NBA_MONEYLINE", "NFL_MONEYLINE"])
        r = _row(s, mt, band, b, rnd.randrange(40), mid=rnd.choice([0.3, 0.45, 0.55, 0.7]))
        r["market_ticker"] = "KX%s-G%d-T%d" % (s, rnd.randrange(40), rnd.randrange(3))
        r["run_id"] = "r%d" % rnd.randrange(4)
        if rnd.random() < 0.1:
            r["yes_bid"], r["yes_ask"] = r["yes_ask"], r["yes_bid"]  # crossed: dropped
        raw.append(r)
    got = m2.forward_rows(raw)
    slimmed = [m2.slim(r) for r in raw]
    want = rr.dedupe([x for x in slimmed if x is not None])
    key = lambda r: (r["market_ticker"], r["run_id"], r["mid"])
    assert [key(r) for r in got] == [key(r) for r in want] and len(got) > 20


def test_arm_is_the_maps_arm_not_a_split_override_in_the_log():
    s, mt, band, b = _v1_leaf()
    lid = "|".join([s, mt, band, str(b), "na"])
    arms = {lid: "NO_BET"}
    rows = [_row(s, mt, band, b, 1, arm="RIDE"), _row(s, mt, band, b, 2, arm="NO_BET"),
            _row(s, mt, band, b, 3, leaf_id="NBA|NOT|A|LEAF|na", arm="NO_BET")]
    sk = {}
    out = m2.forward_rows(rows, sk, arms)
    assert [r["ca"] for r in out] == ["NO_BET", "NO_BET"]
    assert sk["logged_arm_differs_from_map_arm_split_override"] == 1 and sk["challenger_leaf_not_in_frozen_map"] == 1
    assert [r["ca"] for r in m2.forward_rows(rows[:1])] == ["RIDE"]  # without the map, the logged arm (unit tests only)
    # a logged RIDE equal to v1's arm would have hidden the leaf from T-A; the map's NO_BET does not
    v1arm = V1["leaves"][lid]["arm"]
    over = m2.forward_rows([_row(s, mt, band, b, i, arm=v1arm) for i in range(16)], {}, arms)
    assert m2.tabulate(over, V1)["A|" + lid]["games"] == 16


def test_counts_only_below_n_then_scored_once_at_n():
    s, mt, band, b = _v1_leaf()
    lid = "|".join([s, mt, band, str(b), "na"])
    rows = m2.forward_rows([_row(s, mt, band, b, i, y=1.0 if i % 3 else 0.0) for i in range(14)])
    res = m2.look(rows, V1)
    assert res["new_looks"] == {} and res["tests"]["E|%s|RIDE" % lid]["games"] == 14
    rows = m2.forward_rows([_row(s, mt, band, b, i, y=1.0 if i % 3 else 0.0) for i in range(15)])
    res = m2.look(rows, V1, now="2026-12-06T00:00Z")
    v = res["new_looks"]["E|%s|RIDE" % lid]
    assert v["scored"] and v["lo90"] <= v["mean"] <= v["hi90"] and v["family"] == "E"
    assert v["mean"] == pytest.approx(sum(rr.arm_nets(r)["RIDE"] for r in rows) / len(rows))
    assert m2.look(rows, V1, {"E|%s|RIDE" % lid: v})["new_looks"].get("E|%s|RIDE" % lid) is None  # never re-scored


def test_arm_table_has_all_four_arms_plus_pot_and_reports_earned():
    s, mt, band, b = _v1_leaf()
    lid = "|".join([s, mt, band, str(b), "na"])
    rows = m2.forward_rows([_row(s, mt, band, b, i, y=1.0, mid=0.88, start=POT_GAME) for i in range(20)])  # favourite always wins: RIDE earns
    res = m2.look(rows, V1)
    for arm in ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM"):
        assert "E|%s|%s" % (lid, arm) in res["new_looks"]
    assert "EP|%s|POT_OF_GOLD" % lid in res["new_looks"]
    t = m2.arm_table(rows, res["tests"], {}, res["new_looks"])[lid]
    assert t["best_by_mean"] == "RIDE" and t["earned"] == ["RIDE"]
    ride = res["new_looks"]["E|%s|RIDE" % lid]
    assert ride["lo90"] > 0 and ride["bh"] and ride["reading"].startswith("EARNED") and "switches nothing" in ride["reading"]


def test_losing_pair_reads_routed_parked_never_no_edge():
    s, mt, band, b = _v1_leaf()
    lid = "|".join([s, mt, band, str(b), "na"])
    rows = m2.forward_rows([_row(s, mt, band, b, i, y=0.0) for i in range(20)])
    v = m2.look(rows, V1)["new_looks"]["E|%s|RIDE" % lid]
    assert v["lo90"] < 0 and "parked for R&D" in v["reading"] and "no edge" not in v["reading"].lower()


POT_GAME = "2026-12-06T00:00:00Z"  # after the addendum's cut


def test_pot_population_starts_at_the_addendums_cut_not_the_challengers_deploy():
    s, mt, band, b = _v1_leaf()
    lid = "|".join([s, mt, band, str(b), "na"])
    early = [_row(s, mt, band, b, i, y=0.0, mid=0.88, start="2026-12-05T17:59:59Z") for i in range(20)]
    rows = m2.forward_rows(early)
    t = m2.tabulate(rows, V1)
    assert t["E|%s|RIDE" % lid]["games"] == 20 and t["EP|%s|POT_OF_GOLD" % lid]["games"] == 0  # E sees them, POT does not
    late = m2.forward_rows(early + [_row(s, mt, band, b, 100 + i, y=0.0, mid=0.88, start=POT_GAME) for i in range(15)])
    t = m2.tabulate(late, V1)
    assert t["EP|%s|POT_OF_GOLD" % lid]["games"] == 15
    v = m2.look(late, V1)["new_looks"]["EP|%s|POT_OF_GOLD" % lid]
    assert v["rows"] == 15  # only the post-cut rows are scored


def test_pot_pair_only_has_a_position_in_pot_buckets_and_is_its_own_bh_family():
    s, mt, band, b = _v1_leaf()
    lid = "|".join([s, mt, band, str(b), "na"])
    rows = m2.forward_rows([_row(s, mt, band, b, i, y=0.0, mid=0.88, start=POT_GAME) for i in range(15)])  # 88c: pot buys NO at 1 - bid
    v = m2.look(rows, V1)["new_looks"]["EP|%s|POT_OF_GOLD" % lid]
    assert v["scored"] and v["family"] == "EP" and v["mean"] > 0
    rows = m2.forward_rows([_row(s, mt, band, b, i, mid=0.58, start=POT_GAME) for i in range(15)])
    v = m2.look(rows, V1)["new_looks"]["EP|%s|POT_OF_GOLD" % lid]
    assert v["scored"] is False and "no position" in v["reading"]


def test_ta_is_defined_only_where_arms_differ_and_no_bet_is_zero():
    s, mt, band, b = _v1_leaf("RIDE")
    lid = "|".join([s, mt, band, str(b), "na"])
    # challenger NO_BET vs v1's RIDE; the favourite loses every time, so RIDE nets < 0 and no bet beats it (d = -net > 0)
    rows = m2.forward_rows([_row(s, mt, band, b, i, y=0.0) for i in range(16)])
    res = m2.look(rows, V1)
    a = res["new_looks"]["A|" + lid]
    assert a["family"] == "A" and a["lo90"] > 0 and a["bh"] and "no bet beats v1's arm" in a["reading"]
    assert a["mean"] == pytest.approx(-sum(rr.arm_nets(r)["RIDE"] for r in rows) / len(rows))
    # a leaf where both are NO_BET (v1 not routed) has no T-A test at all
    assert not any(t.startswith("A|") and t != "A|" + lid for t in res["tests"] if res["tests"][t]["games"] > 0)
    # where the challenger arm equals v1's, nothing is paired
    same = m2.forward_rows([_row(s, mt, band, b, i, arm="RIDE") for i in range(16)])
    assert m2.tabulate(same, V1)["A|" + lid]["games"] == 0


def test_ta_pooled_runs_at_60_games_and_is_outside_bh():
    s, mt, band, b = _v1_leaf("RIDE")
    rows = m2.forward_rows([_row(s, mt, band, b, i, y=0.0) for i in range(60)])
    res = m2.look(rows, V1)
    p = res["new_looks"]["APOOL|" + s]
    assert p["bh"] is None and p["family"] is None and p["games"] == 60
    assert "APOOL|" + s not in {k for k, v in res["new_looks"].items() if v.get("bh")}


def test_bh_families_are_separate_and_pre_registered_constants():
    assert (m2.BOOT_N, m2.BOOT_SEED, m2.ALPHA, m2.BH_Q, m2.N_LEAF, m2.N_POOLED) == (2000, 141, 0.10, 0.10, 15, 60)
    assert m2.MAP_SHA256 == "c9817e45262dd7467c8c025e464429283c2150bcff620c91ee9bf829aff0134b"
    s, mt, band, b = _v1_leaf()
    rows = m2.forward_rows([_row(s, mt, band, b, i, y=1.0, start=POT_GAME) for i in range(15)])
    pools = m2.look(rows, V1)["bh_pools"]
    pot = rows[0]["mid"] < 0.15 or rows[0]["mid"] >= 0.85
    assert pools["E"] == 2 and pools["EP"] == int(pot) and pools["A"] == 1  # first-row ticker has no move and no model p: only RIDE and FADE take a position


def test_frozen_challenger_artifact_matches_the_pinned_sha():
    import hashlib
    sha = hashlib.sha256(open("src/prediction_market_bot/decision_trees/leaf_maps/leaf_map_challenger_w141.json", "rb").read()).hexdigest()
    assert sha == m2.MAP_SHA256


# ---- the script ----

def _script():
    spec = importlib.util.spec_from_file_location("lm2_read", "scripts/leaf_map_v2_forward_read.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_script_writes_full_result_prints_bounded_and_carries_recorded_looks(tmp_path, capsys):
    mod = _script()
    (tmp_path / "sh" / "settled").mkdir(parents=True)
    (tmp_path / "nhl").mkdir()
    s, mt, band, b = _v1_leaf()
    with open(tmp_path / "sh" / "settled" / "X.jsonl", "w") as f:
        for i in range(16):
            f.write(json.dumps(_row(s, mt, band, b, i, y=0.0)) + "\n")
        f.write(json.dumps(_row(s, mt, band, b, 99, start="2026-11-01T00:00:00Z")) + "\n")  # before deploy: not forward
    lid = "|".join([s, mt, band, str(b), "na"])
    looks = tmp_path / "looks.json"
    looks.write_text(json.dumps({"looks": {"E|%s|FADE" % lid: {"scored": True, "family": "E", "p_gt0": 0.5}}}))
    out = tmp_path / "res" / "result.json"
    assert mod.main(["--shadow", str(tmp_path / "sh"), "--nhl", str(tmp_path / "nhl"), "--looks", str(looks), "--out", str(out)]) == 0
    text = capsys.readouterr().out
    assert len(text.encode()) < 60_000
    assert "RECORDED LOOKS CARRIED (never re-scored): 1" in text and "EP|%s|POT_OF_GOLD" % lid not in text  # pre-cut rows: pot not judged
    assert "E|%s|FADE" % lid not in text.split("T-A / T-E LOOKS")[1]  # recorded, so not re-scored
    full = json.load(open(out))
    assert "A|" + lid in full["new_looks"] and full["skipped"]["after_dedupe_rows"] == 16  # the pre-deploy row is dropped at the stream
    assert full["arm_table"][lid]["games"] == 16


def test_script_output_stays_under_the_box_cap_with_many_looks(tmp_path, capsys):
    mod = _script()
    (tmp_path / "sh" / "settled").mkdir(parents=True)
    (tmp_path / "nhl").mkdir()
    n_leaves = 0
    with open(tmp_path / "sh" / "settled" / "X.jsonl", "w") as f:
        for k, v in sorted(V1["leaves"].items()):
            sp, mt, band, b, mv = k.split("|")
            if sp != "NBA" or mv != "na" or v["thin"]:
                continue
            n_leaves += 1
            for i in range(15):
                r = _row(sp, mt, band, int(b), 1000 * n_leaves + i, y=float(i % 2))
                f.write(json.dumps(r) + "\n")
    assert n_leaves > 3
    assert mod.main(["--shadow", str(tmp_path / "sh"), "--nhl", str(tmp_path / "nhl"), "--looks", str(tmp_path / "none.json"),
                     "--out", str(tmp_path / "r.json")]) == 0
    text = capsys.readouterr().out
    assert len(text.encode()) <= mod.STDOUT_BUDGET + 4_000
    assert json.load(open(tmp_path / "r.json"))["new_looks"]
