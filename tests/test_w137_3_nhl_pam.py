"""W137.3: the NHL branch of filter_supply offers the one pre-registered PAM split (H-DEPTH-PAM-8). Flag OFF changes nothing."""
import datetime as dt
import json
from pathlib import Path

from prediction_market_bot.decision_trees import filter_supply as fsup
from prediction_market_bot.decision_trees import pam_splits as ps
from prediction_market_bot.decision_trees.shadow_route import router_fields
from prediction_market_bot.pam.schema import ArchetypeWeight, Classifier, PamRecord

D = dt.date
ROOT = Path(__file__).resolve().parents[1]


def rec(pid, arch, frm, until=None, rec_at=None):
    return PamRecord(record_id=f"nhl:{pid}:{frm}", sport="nhl", player_id=str(pid),
                     archetypes=tuple(ArchetypeWeight(i, w) for i, w in arch), tier="mass",
                     classified_by=Classifier(kind="model", name="mass", version="t"), effective_from=frm,
                     effective_until=until, recorded_at=rec_at or frm, taxonomy_version="t")


RECS = [rec(1, [("PIT-NHL-G-HD", 0.6), ("PIT-NHL-G-WORK", 0.4)], D(2026, 10, 1)),      # STOP
        rec(2, [("PIT-NHL-G-CTRL", 0.5), ("PIT-NHL-G-LEAK", 0.5)], D(2026, 10, 1)),   # tie -> id order -> CTRL -> STOP
        rec(3, [("PIT-NHL-G-LEAK", 0.7), ("PIT-NHL-G-BAL", 0.3)], D(2026, 10, 1)),    # LEAK
        rec(4, [("PIT-NHL-G-BAL", 1.0)], D(2026, 10, 1)),                              # NEUTRAL
        rec(5, [("PIT-NHL-G-LEAK", 1.0)], D(2026, 11, 20))]                            # known only 11-20
ENG = ps.PamSplits(RECS)
ROW = {"sport": "NHL", "market_type": "NHL_GAME_TOTAL", "band": "T3", "event_ticker": "KXNHLTOTAL-26NOV12BOSTOR",
       "market_ticker": "KXNHLTOTAL-26NOV12BOSTOR-6", "yes_bid": 0.48, "yes_ask": 0.52, "ts_utc": "2026-11-12T20:00:00+00:00"}
NHL_FILTERS = {"nhl_rest@side": "home_rested", "nhl_goalie_sv@total": "high"}
STUB = lambda row: (dict(NHL_FILTERS), None)
AS_OF = D(2026, 11, 12)


def test_frozen_cuts_match_the_prereg_json():
    j = json.loads((ROOT / "12_EXPLORATORY/pam_nhl/danger_cuts.json").read_text())
    assert ps.NHL_DANGER_CUTS == (j["tercile_low_cut"], j["tercile_high_cut"])


def test_goalie_class_and_pair_leaf_known_answers():
    assert [ENG.goalie_class(g, AS_OF) for g in (1, 2, 3, 4)] == ["STOP", "STOP", "LEAK", "NEUTRAL"]
    assert ENG.goalie_class(5, AS_OF) == "unknown" and ENG.goalie_class(99, AS_OF) == "unknown"   # recorded_at 11-20 > 11-12
    assert ENG.goalie_class(5, D(2026, 11, 20)) == "LEAK"
    assert ENG.goalie_danger_leaf([1, 4], 0.50, AS_OF) == "STRONG|mix_mid"      # score +1
    assert ENG.goalie_danger_leaf([1, 2], 0.60, AS_OF) == "STRONG|mix_high"
    assert ENG.goalie_danger_leaf([1, 3], 0.40, AS_OF) == "NEUTRAL|mix_low"     # +1 -1 = 0
    assert ENG.goalie_danger_leaf([4, 4], 0.4946, AS_OF) == "NEUTRAL|mix_low"   # LOW is <= cut
    assert ENG.goalie_danger_leaf([4, 4], 0.5110, AS_OF) == "NEUTRAL|mix_high"  # HIGH is >= cut
    assert ENG.goalie_danger_leaf([3, 4], 0.50, AS_OF) == "WEAK|mix_mid"
    assert ENG.goalie_danger_leaf([3, 3], 0.50, AS_OF) == "WEAK|mix_mid"


def test_missing_input_is_unknown_never_a_leaf():
    assert ENG.goalie_danger_leaf([1, None], 0.5, AS_OF) == "unknown"          # unconfirmed / unmatched starter
    assert ENG.goalie_danger_leaf([1, 99], 0.5, AS_OF) == "unknown"            # no record
    assert ENG.goalie_danger_leaf([1], 0.5, AS_OF) == "unknown" and ENG.goalie_danger_leaf(None, 0.5, AS_OF) == "unknown"
    assert ENG.goalie_danger_leaf([1, 4], None, AS_OF) == "unknown"
    assert ENG.goalie_danger_leaf([1, 5], 0.5, AS_OF) == "unknown"             # the later record is invisible on 11-12


def test_only_the_one_nhl_cell_is_registered():
    assert ps.PAM_CELLS["NHL"] == {"KXNHLTOTAL": ("pam_goalie_danger@total",)}
    assert ENG.candidates("NHL", "KXNHLGAME", AS_OF, {}) == {} and ENG.candidates("NHL", "KXNHLSPREAD", AS_OF, {}) == {}
    assert ENG.candidates("NHL", "KXNHLTOTAL", AS_OF, {"goalies": [1, 4], "danger_mix": 0.5}) == {"pam_goalie_danger@total": "STRONG|mix_mid"}
    assert ENG.candidates("NHL", "KXNHLTOTAL", AS_OF, None) == {"pam_goalie_danger@total": "unknown"}
    assert ENG.candidates("NBA", "KXNHLTOTAL", AS_OF, {"goalies": [1, 4], "danger_mix": 0.5}) == {}


def _supply(**kw):
    return fsup.FilterSupply(nhl=STUB, **kw)


def test_flag_off_nhl_routing_is_byte_identical(monkeypatch):
    inputs = lambda r: {"goalies": [1, 4], "danger_mix": 0.5}
    for v in (None, "0", "off", ""):
        monkeypatch.delenv("PM_PAM_SPLITS", raising=False) if v is None else monkeypatch.setenv("PM_PAM_SPLITS", v)
        got = _supply(pam=ENG, pam_inputs=inputs).for_row(ROW)
        assert json.dumps(got, sort_keys=True) == json.dumps(STUB(ROW), sort_keys=True)
        assert not any(k.startswith("pam_") for k in got[0])
        pre = router_fields(ROW, "KXNHLTOTAL", filters=STUB(ROW)[0], filters_note=None, prev_mid=0.5)
        assert json.dumps(router_fields(ROW, "KXNHLTOTAL", filters=got[0], filters_note=got[1], prev_mid=0.5), sort_keys=True, default=str) \
            == json.dumps(pre, sort_keys=True, default=str)


def test_flag_on_adds_only_the_pam_key_and_keeps_the_arm(monkeypatch):
    monkeypatch.setenv("PM_PAM_SPLITS", "1")
    f, note = _supply(pam=ENG, pam_inputs=lambda r: {"goalies": [1, 4], "danger_mix": 0.5}).for_row(ROW)
    assert note is None and f["pam_goalie_danger@total"] == "STRONG|mix_mid"
    assert {k: v for k, v in f.items() if not k.startswith("pam_")} == NHL_FILTERS            # existing filters untouched
    base = router_fields(ROW, "KXNHLTOTAL", filters=dict(NHL_FILTERS), filters_note=None, prev_mid=0.5)["router"]
    on = router_fields(ROW, "KXNHLTOTAL", filters=f, filters_note=note, prev_mid=0.5)["router"]
    assert on.get("arm") == base.get("arm") and on.get("branch") == base.get("branch")        # untested leaf cannot move an arm


def test_flag_on_failures_and_missing_filters_return_nhl_output_unchanged(monkeypatch):
    monkeypatch.setenv("PM_PAM_SPLITS", "1")
    assert _supply(pam=ENG, pam_inputs=lambda r: 1 / 0).for_row(ROW) == STUB(ROW)              # broken provider
    none_supply = fsup.FilterSupply(nhl=lambda r: (None, "filters_unavailable:nhl_game_not_in_store"), pam=ENG)
    assert none_supply.for_row(ROW) == (None, "filters_unavailable:nhl_game_not_in_store")     # no store game: reason kept, no leaf
    other = {**ROW, "event_ticker": "KXNHLGAME-26NOV12BOSTOR"}
    assert _supply(pam=ENG, pam_inputs=lambda r: {"goalies": [1, 4], "danger_mix": 0.5}).for_row(other) == STUB(other)   # unregistered series


def test_no_provider_gives_explicit_unknown(monkeypatch):
    monkeypatch.setenv("PM_PAM_SPLITS", "1")
    f, _ = _supply(pam=ENG).for_row(ROW)
    assert f["pam_goalie_danger@total"] == "unknown"
