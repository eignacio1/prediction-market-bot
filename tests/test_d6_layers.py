from prediction_market_bot.decision_trees import coverage


def _doc():
    full = {"arm": "RIDE", "thin": False, "fit": {"RIDE": [0.1, 80], "MODEL_FADE": [0.0, 80]}, "test": {"test_n_games": 12, "test_mean": 0.03, "test_lo": -0.01, "test_hi": 0.07}}
    thin = {"arm": "NO_BET", "thin": True, "fit": {}, "test": None}
    return {"leaves": {"NBA|NBA_SPREAD|T1|2|na": full, "NBA|NBA_TOTAL|T1|2|na": thin}}


def _rows():
    return [{"market_type": m, "band": "T1", "sport": "NBA"} for m in ("NBA_SPREAD", "NBA_TOTAL", "NBA_ML")]


def test_layers_need_evidence_and_nothing_is_wired_without_sizing_and_fills():
    cs = {c["market_type"]: c for c in coverage.d6_layers(_doc(), _rows())}
    assert cs["NBA_SPREAD"]["layers"] == [True, True, False, True, True, False, False]
    assert cs["NBA_TOTAL"]["layers"] == [False, True, False, False, False, False, False]
    assert cs["NBA_ML"]["n_layers"] == 0
    assert not any(c["wired"] for c in cs.values())


def test_summary_counts_per_layer_and_wired_requires_all_seven(monkeypatch):
    cells = [{"sport": "NBA", "layers": [True] * 7, "wired": True}, {"sport": "NBA", "layers": [True] + [False] * 6, "wired": False}]
    s = coverage.d6_summary(cells)
    assert s["wired"] == 1 and s["by_sport"]["NBA"]["per_layer"] == [2, 1, 1, 1, 1, 1, 1]


def test_real_registry_reports_a_number():
    s = coverage.d6_summary(coverage.d6_layers())
    assert s["registered"] > 0 and s["wired"] == 0


# --- W142.5: layer 5 = held-out NET per arm after costs (theoretical until fills), never games logged ---
def _leaf(arm, n, mean=None, lo=None):
    t = {"test_n_games": n}
    if mean is not None:
        t.update(test_mean=mean, test_lo=lo, test_hi=(lo or 0) + 0.1)
    return {"arm": arm, "thin": False, "fit": {}, "test": t}


def test_layer5_games_logged_never_passes_net_does():
    doc = {"leaves": {
        "NBA|NBA_SPREAD|T1|2|na": _leaf("RIDE", 40, -0.02, -0.08),        # many games, loses after costs -> NOT layer 5
        "NBA|NBA_TOTAL|T1|2|na": _leaf("FADE", 12, 0.04, -0.01),          # profitable point estimate, interval spans 0 -> layer 5
        "NBA|NBA_ML|T1|2|na": _leaf("NO_BET", 30),                        # NO_BET leaf with games -> reported, never passes
        "NBA|NBA_TEAM_TOTAL|T1|2|na": _leaf("RIDE", 9, 0.5, 0.4),         # below judged n -> not scored
    }}
    rows = [{"market_type": m, "band": "T1", "sport": "NBA"} for m in ("NBA_SPREAD", "NBA_TOTAL", "NBA_ML", "NBA_TEAM_TOTAL")]
    cs = {c["market_type"]: c for c in coverage.d6_layers(doc, rows)}
    assert [cs[m]["layers"][4] for m in ("NBA_SPREAD", "NBA_TOTAL", "NBA_ML", "NBA_TEAM_TOTAL")] == [False, True, False, False]
    assert cs["NBA_SPREAD"]["l5"] == {"games_logged": 1, "scored": 1, "profitable": 0, "best_lo": None, "basis": "theoretical"}
    assert cs["NBA_TOTAL"]["l5"]["best_lo"] == -0.01 and cs["NBA_ML"]["l5"]["games_logged"] == 1 and cs["NBA_ML"]["l5"]["scored"] == 0
    s = coverage.d6_summary(list(cs.values()))
    assert s["layer5_cells"] == {"games": 3, "scored": 2, "profitable": 1} and s["layer5_basis"] == "theoretical"
    assert s["by_sport"]["NBA"]["per_layer"][4] == 1


def test_real_map_before_after_layer5():
    cs = coverage.d6_layers()
    s = coverage.d6_summary(cs)
    assert sum(c["layers"][4] for c in cs) == s["layer5_cells"]["profitable"] <= s["layer5_cells"]["scored"] <= s["layer5_cells"]["games"]
    assert s["layer5_cells"]["games"] == 23   # the old games rule's count on the frozen map; it no longer decides layer 5


# --- W143.1: the props arm-order log credits layers 2 / 7 for cells with no leaves ---
def _props_rows_cells():
    return [{"market_type": m, "band": b, "sport": "NBA"} for m in ("NBA_PLAYER_REBOUNDS", "NBA_PLAYER_ASSISTS") for b in ("T2", "T3")]


def _po(mt, band, ts="2026-12-05T01:00:00Z", **kw):
    return {"event": "arm_order", "ok": True, "order_id": f"{mt}{band}", "market_type": mt, "band": band, "ts": ts, "price_yes": 0.4, **kw}


def test_props_orders_credit_layer2_and_layer7_only_where_rows_exist():
    doc = {"leaves": {}}
    rows = _props_rows_cells()
    before = {(c["market_type"], c["band"]): c["layers"] for c in coverage.d6_layers(doc, rows)}
    assert all(not any(v) for v in before.values())                      # no leaves, no orders: layer 2 is absent (the old stop)
    props = [_po("NBA_PLAYER_REBOUNDS", "T2"), _po("NBA_PLAYER_ASSISTS", "T3", price_yes=None),   # no price -> no layer 2
             {"event": "arm_order_skip", "market_type": "NBA_PLAYER_ASSISTS", "band": "T2", "ts": "2026-12-05T01:00:00Z"}]
    cs = {(c["market_type"], c["band"]): c for c in coverage.d6_layers(doc, rows, props_orders=props, fills_for=lambda oid, tk: {"fills": 0})}
    assert cs[("NBA_PLAYER_REBOUNDS", "T2")]["layers"] == [False, True, False, False, False, False, True]   # fill measured, a no-fill counts
    assert cs[("NBA_PLAYER_REBOUNDS", "T2")]["l2_props"] is True
    assert cs[("NBA_PLAYER_ASSISTS", "T3")]["layers"][1] is False        # an unpriced row credits nothing for layer 2
    assert cs[("NBA_PLAYER_ASSISTS", "T2")]["n_layers"] == 0             # a skip is not evidence
    assert cs[("NBA_PLAYER_REBOUNDS", "T3")]["n_layers"] == 0
    assert not any(c["wired"] for c in cs.values())                      # still needs layers 1, 3-6


def test_props_orders_before_epoch_and_unmeasured_fills_are_not_layer7():
    rows = _props_rows_cells()[:1]
    cs = coverage.d6_layers({"leaves": {}}, rows, props_orders=[_po("NBA_PLAYER_REBOUNDS", "T2", ts="2026-11-01T00:00:00Z")],
                            fills_for=lambda oid, tk: {"fills": 1})
    assert cs[0]["layers"][6] is False and cs[0]["layers"][1] is True
    cs = coverage.d6_layers({"leaves": {}}, rows, props_orders=[_po("NBA_PLAYER_REBOUNDS", "T2")], fills_for=lambda oid, tk: None)
    assert cs[0]["layers"][6] is False


def test_props_orders_leave_cells_without_props_rows_unchanged():
    a = coverage.d6_layers()
    b = coverage.d6_layers(props_orders=[_po("NBA_PLAYER_REBOUNDS", "T2")])
    changed = [(x["market_type"], x["band"]) for x, y in zip(a, b) if x["layers"] != y["layers"]]
    assert changed in ([], [("NBA_PLAYER_REBOUNDS", "T2")])
