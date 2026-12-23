"""
Tests for market_type_registry.py (T-439, Market Expansion Phase 1 box 1.1/1.3).
"""

from __future__ import annotations

import pytest

from prediction_market_bot.execution_bands import ExecutionBand
from prediction_market_bot.c5_execution.market_type_registry import (
    MARKET_TYPE_REGISTRY,
    CellKillSwitchStatus,
    CellMeasurement,
    CellStatus,
    MarketType,
    MarketTypeCell,
    TickerDateParseError,
    cells_by_status,
    cells_for_market_type,
    derive_game_date,
    get_cell,
    get_measurement,
    halt_cell,
    market_type_for_series_ticker,
    market_type_for_ticker,
    parse_ticker_date,
    promote_cell_status,
    resolve_kill_switch_state,
    series_ticker_for,
    set_measurement,
)


# ---------------------------------------------------------------------------
# Legacy-constant regression guard (box 1.3's explicit requirement)
# ---------------------------------------------------------------------------


class TestLegacyAliasRegression:
    """The two pre-existing kalshi_client.py constants must keep resolving to
    their historical literal values through the registry — a value drift here
    would silently misroute every NBA/MLB market-data fetch."""

    def test_series_player_points_alias_unchanged(self):
        from prediction_market_bot.c5_execution.kalshi_client import SERIES_PLAYER_POINTS
        assert SERIES_PLAYER_POINTS == "KXNBAPTS"

    def test_series_mlb_player_hits_alias_unchanged(self):
        from prediction_market_bot.c5_execution.kalshi_client import SERIES_MLB_PLAYER_HITS
        assert SERIES_MLB_PLAYER_HITS == "KXMLBHIT"

    def test_aliases_match_registry_lookup(self):
        from prediction_market_bot.c5_execution.kalshi_client import (
            SERIES_MLB_PLAYER_HITS,
            SERIES_PLAYER_POINTS,
        )
        assert SERIES_PLAYER_POINTS == series_ticker_for(MarketType.NBA_PLAYER_POINTS)
        assert SERIES_MLB_PLAYER_HITS == series_ticker_for(MarketType.MLB_PLAYER_PROP_HITS)


# ---------------------------------------------------------------------------
# Registry shape / starting-state honesty
# ---------------------------------------------------------------------------


class TestRegistryStartingState:
    def test_exactly_one_active_cell(self):
        active = cells_by_status(CellStatus.ACTIVE)
        assert len(active) == 1
        cell = active[0]
        assert cell.market_type is MarketType.MLB_PLAYER_PROP_HITS
        assert cell.band is ExecutionBand.T4M_PROJ

    def test_no_cell_is_ruled_out_and_no_arm_is_closed_by_a_losing_look(self):
        """W112.2 (ADR-0077/0078; operator 2026-11-11 16:51 PT): a losing look closes a HYPOTHESIS, not an arm or a cell.
        Cells that lost a look are SHADOW with the hypothesis parked for R&D; every arm stays open. W171.1: 9 EXP-037 NFL cells (all but
        moneyline) and all 12 EXP-038 NBA game cells."""
        assert cells_by_status(CellStatus.RULED_OUT) == []
        assert not [c for c in MARKET_TYPE_REGISTRY.values() if c.closed_arms]
        closed = {(c.market_type, c.band) for c in MARKET_TYPE_REGISTRY.values() if c.closed_hypotheses}
        assert closed == {
            (mt, bd)
            for mt in (MarketType.NFL_SPREAD, MarketType.NFL_GAME_TOTAL, MarketType.NFL_TEAM_TOTAL, MarketType.NBA_MONEYLINE,
                       MarketType.NBA_SPREAD, MarketType.NBA_GAME_TOTAL, MarketType.NBA_TEAM_TOTAL)
            for bd in (ExecutionBand.T1_MULTI_DAY, ExecutionBand.T2_SAME_DAY, ExecutionBand.T3_PRE_TIP)
        }

    def test_a_losing_look_leaves_every_arm_open(self):
        from prediction_market_bot.c5_execution.market_type_registry import KNOWN_ARMS
        for band in (ExecutionBand.T1_MULTI_DAY, ExecutionBand.T2_SAME_DAY):
            cell = get_cell(MarketType.NFL_GAME_TOTAL, band)
            assert cell.closed_hypotheses and cell.closed_arm_names == ()
            assert not any(cell.arm_is_closed(a) for a in KNOWN_ARMS)

    def test_exp037_closed_hypothesis_carries_model_comparison_look_label_date_and_citation(self):
        from datetime import date
        for band in (ExecutionBand.T1_MULTI_DAY, ExecutionBand.T2_SAME_DAY):
            cell = get_cell(MarketType.NFL_GAME_TOTAL, band)
            assert cell.status is CellStatus.SHADOW and cell.closed_hypothesis_ids == ("EXP-037",)
            assert cell.measured_date == date(2026, 11, 2)
            assert "n=60" in cell.reason and "rule 5.1" in cell.reason and "parked for R&D" in cell.reason
            h = cell.closed_hypotheses[0]
            assert h.measured_date == date(2026, 11, 2) and "ADR-0077" in h.citing_decision and "16:51" in h.citing_decision
            assert h.frozen_label == "RULED_OUT"                      # the pre-registered label is unchanged
            assert h.revisit == "R&D (operator call)" and h.model and h.comparison and h.look
            assert h.text == "hypothesis closed (EXP-037, parked for R&D)"

    def test_closed_hypothesis_requires_every_field(self):
        from datetime import date
        import pytest as _pt
        from prediction_market_bot.c5_execution.market_type_registry import ClosedHypothesis
        ok = dict(exp_id="EXP-037", model="m", comparison="c", look="l", frozen_label="RULED_OUT",
                  measured_date=date(2026, 11, 2), citing_decision="d")
        ClosedHypothesis(**ok)
        for k in ("exp_id", "model", "comparison", "look", "frozen_label", "citing_decision"):
            with _pt.raises(ValueError):
                ClosedHypothesis(**{**ok, k: ""})
        assert MarketTypeCell(MarketType.NFL_GAME_TOTAL, ExecutionBand.T1_MULTI_DAY, CellStatus.SHADOW).closed_hypotheses == ()

    def test_exp037_keep_accruing_nfl_cells_stay_shadow(self):
        """The other ten NFL cells (incl. game total T3) are KEEP ACCRUING = SHADOW."""
        nfl = [MarketType.NFL_MONEYLINE, MarketType.NFL_SPREAD,
               MarketType.NFL_GAME_TOTAL, MarketType.NFL_TEAM_TOTAL]
        bands = [ExecutionBand.T1_MULTI_DAY, ExecutionBand.T2_SAME_DAY, ExecutionBand.T3_PRE_TIP]
        ruled = {(MarketType.NFL_GAME_TOTAL, ExecutionBand.T1_MULTI_DAY),
                 (MarketType.NFL_GAME_TOTAL, ExecutionBand.T2_SAME_DAY)}
        shadow = [(m, b) for m in nfl for b in bands if (m, b) not in ruled]
        assert len(shadow) == 10
        for m, b in shadow:
            assert get_cell(m, b).status is CellStatus.SHADOW, (m, b)

    def test_blocked_cells_are_the_mlb_native_t4_subbands(self):
        blocked = {cell.band for cell in cells_by_status(CellStatus.BLOCKED)}
        assert blocked == {ExecutionBand.T4M_ARITH, ExecutionBand.T4M_FLOW}

    def test_every_other_cell_is_not_implemented_or_dark(self):
        # T-597 D3: prop-hits T1/T2/T3 are SHADOW (running, kelly 0.0) -- records reality.
        allowed = {CellStatus.NOT_IMPLEMENTED, CellStatus.DARK, CellStatus.SHADOW, CellStatus.RULED_OUT}
        for cell in MARKET_TYPE_REGISTRY.values():
            if cell.status in (CellStatus.ACTIVE, CellStatus.BLOCKED):
                continue
            assert cell.status in allowed, cell

    def test_mlb_families_other_than_player_prop_have_no_active_or_blocked_cells(self):
        # W63.1 (T-763): the 12 pre-game game-market cells are SHADOW (EXP-037); every other
        # cell of these families (T4/T5 in-play, partial game) stays NOT_IMPLEMENTED.
        shadow_bands = {ExecutionBand.T1_MULTI_DAY, ExecutionBand.T2_SAME_DAY, ExecutionBand.T3_PRE_TIP}
        game_families = {MarketType.MLB_MONEYLINE, MarketType.MLB_RUN_LINE,
                         MarketType.MLB_GAME_TOTAL, MarketType.MLB_TEAM_TOTAL}
        for market_type in [*game_families, MarketType.MLB_PARTIAL_GAME]:
            for cell in cells_for_market_type(market_type):
                if market_type in game_families and cell.band in shadow_bands:
                    assert cell.status is CellStatus.SHADOW, cell
                else:
                    assert cell.status is CellStatus.NOT_IMPLEMENTED, cell


# ---------------------------------------------------------------------------
# Key shape — pair, not market_type alone
# ---------------------------------------------------------------------------


class TestRegistryKeyedOnPair:
    def test_get_cell_requires_both_market_type_and_band(self):
        active_cell = get_cell(MarketType.MLB_PLAYER_PROP_HITS, ExecutionBand.T4M_PROJ)
        assert active_cell.status is CellStatus.ACTIVE

        # Same market type, different band -> different status. Proves the
        # band is part of the key, not an incidental attribute.
        pregame_cell = get_cell(MarketType.MLB_PLAYER_PROP_HITS, ExecutionBand.T1_MULTI_DAY)
        # T-597 D3: records reality (cron runs T1 daily at kelly 0), not promotion.
        assert pregame_cell.status is CellStatus.SHADOW

    def test_unseeded_pair_raises_keyerror(self):
        with pytest.raises(KeyError):
            get_cell(MarketType.MLB_MONEYLINE, ExecutionBand.T4M_PROJ)

    def test_series_ticker_constant_across_bands_for_same_family(self):
        tickers = {
            cell.series_ticker
            for cell in cells_for_market_type(MarketType.MLB_PLAYER_PROP_HITS)
        }
        assert tickers == {"KXMLBHIT"}


# ---------------------------------------------------------------------------
# RULED_OUT is a first-class state — schema enforces its evidence fields
# ---------------------------------------------------------------------------


class TestRuledOutRequiresEvidence:
    def test_ruled_out_without_reason_raises(self):
        import datetime
        with pytest.raises(ValueError):
            MarketTypeCell(
                MarketType.MLB_GAME_TOTAL,
                ExecutionBand.T1_MULTI_DAY,
                CellStatus.RULED_OUT,
                measured_date=datetime.date(2026, 8, 11),
            )

    def test_ruled_out_without_measured_date_raises(self):
        with pytest.raises(ValueError):
            MarketTypeCell(
                MarketType.MLB_GAME_TOTAL,
                ExecutionBand.T1_MULTI_DAY,
                CellStatus.RULED_OUT,
                reason="depth gate failed 3/3 pre-slate",
            )

    def test_ruled_out_with_both_fields_succeeds(self):
        import datetime
        cell = MarketTypeCell(
            MarketType.MLB_GAME_TOTAL,
            ExecutionBand.T1_MULTI_DAY,
            CellStatus.RULED_OUT,
            reason="depth gate failed 3/3 pre-slate",
            measured_date=datetime.date(2026, 8, 11),
        )
        assert cell.status is CellStatus.RULED_OUT

    def test_active_cell_does_not_require_reason_or_date(self):
        cell = MarketTypeCell(
            MarketType.MLB_PLAYER_PROP_HITS, ExecutionBand.T4M_PROJ, CellStatus.ACTIVE,
        )
        assert cell.reason is None
        assert cell.measured_date is None


# ---------------------------------------------------------------------------
# T-466 — ACTIVE cells require formula-assertion coverage
# ---------------------------------------------------------------------------


class TestActiveRequiresFormulaCoverage:
    def test_active_cell_without_formula_coverage_raises(self):
        with pytest.raises(ValueError):
            MarketTypeCell(
                MarketType.MLB_MONEYLINE, ExecutionBand.T2_SAME_DAY, CellStatus.ACTIVE,
            )

    def test_active_cell_with_formula_coverage_succeeds(self):
        cell = MarketTypeCell(
            MarketType.MLB_PLAYER_PROP_HITS, ExecutionBand.T1_MULTI_DAY, CellStatus.ACTIVE,
        )
        assert cell.status is CellStatus.ACTIVE

    def test_shadow_cell_without_formula_coverage_still_succeeds(self):
        cell = MarketTypeCell(
            MarketType.MLB_GAME_TOTAL, ExecutionBand.T5_LATE_GAME, CellStatus.SHADOW,
        )
        assert cell.status is CellStatus.SHADOW

    def test_promote_to_active_on_uncovered_band_raises(self):
        with pytest.raises(ValueError):
            promote_cell_status(
                MarketType.MLB_TEAM_TOTAL, ExecutionBand.T3_PRE_TIP, CellStatus.ACTIVE,
            )


# ---------------------------------------------------------------------------
# ADR-0053 §6.3 item 1 — reverse ticker -> market_type lookup
# ---------------------------------------------------------------------------


class TestReverseTickerLookup:
    def test_round_trips_for_every_market_type(self):
        for market_type in MarketType:
            ticker = series_ticker_for(market_type)
            assert market_type_for_series_ticker(ticker) is market_type

    def test_unknown_ticker_raises_keyerror(self):
        with pytest.raises(KeyError):
            market_type_for_series_ticker("KXNOTAREALSERIES")


# ---------------------------------------------------------------------------
# ADR-0053 §6.3 item 5 — SHADOW status + citing_decision + promotion guard
# ---------------------------------------------------------------------------


class TestShadowStatus:
    def test_shadow_cell_constructs_without_reason_or_date(self):
        cell = MarketTypeCell(
            MarketType.MLB_GAME_TOTAL, ExecutionBand.T1_MULTI_DAY, CellStatus.SHADOW,
        )
        assert cell.status is CellStatus.SHADOW


class TestCitingDecisionField:
    def test_citing_decision_optional_and_settable(self):
        import datetime
        cell = MarketTypeCell(
            MarketType.MLB_GAME_TOTAL,
            ExecutionBand.T1_MULTI_DAY,
            CellStatus.RULED_OUT,
            reason="depth gate failed 3/3 pre-slate",
            measured_date=datetime.date(2026, 8, 11),
        )
        assert cell.citing_decision is None

        cited = MarketTypeCell(
            MarketType.MLB_GAME_TOTAL,
            ExecutionBand.T1_MULTI_DAY,
            CellStatus.RULED_OUT,
            reason="depth gate failed 3/3 pre-slate",
            measured_date=datetime.date(2026, 8, 11),
            citing_decision="GG-999",
        )
        assert cited.citing_decision == "GG-999"


class TestPromoteCellStatus:
    def _seed_ruled_out(self):
        import datetime
        key = (MarketType.MLB_TEAM_TOTAL, ExecutionBand.T3_PRE_TIP)
        # W63.1: this cell is a real (SHADOW) registry entry now; keep the original so teardown
        # restores it instead of deleting it for every later test in the session.
        self._original = MARKET_TYPE_REGISTRY.get(key)
        MARKET_TYPE_REGISTRY[key] = MarketTypeCell(
            MarketType.MLB_TEAM_TOTAL,
            ExecutionBand.T3_PRE_TIP,
            CellStatus.RULED_OUT,
            reason="test fixture",
            measured_date=datetime.date(2026, 8, 11),
        )
        return key

    def test_promotion_without_guard_condition_succeeds(self):
        key = (MarketType.MLB_PARTIAL_GAME, ExecutionBand.T5_LATE_GAME)
        original = MARKET_TYPE_REGISTRY[key]
        try:
            promoted = promote_cell_status(
                MarketType.MLB_PARTIAL_GAME, ExecutionBand.T5_LATE_GAME, CellStatus.SHADOW,
            )
            assert promoted.status is CellStatus.SHADOW
            assert MARKET_TYPE_REGISTRY[key].status is CellStatus.SHADOW
        finally:
            MARKET_TYPE_REGISTRY[key] = original

    def test_ruled_out_to_active_without_superseding_reference_raises(self):
        key = self._seed_ruled_out()
        try:
            with pytest.raises(ValueError):
                promote_cell_status(
                    MarketType.MLB_TEAM_TOTAL, ExecutionBand.T3_PRE_TIP, CellStatus.ACTIVE,
                )
        finally:
            MARKET_TYPE_REGISTRY[key] = self._original

    def test_ruled_out_to_shadow_with_superseding_reference_succeeds(self):
        key = self._seed_ruled_out()
        try:
            promoted = promote_cell_status(
                MarketType.MLB_TEAM_TOTAL,
                ExecutionBand.T3_PRE_TIP,
                CellStatus.SHADOW,
                superseding_reference="GG-999",
            )
            assert promoted.status is CellStatus.SHADOW
            assert promoted.citing_decision == "GG-999"
        finally:
            MARKET_TYPE_REGISTRY[key] = self._original

    def test_unseeded_pair_raises_keyerror(self):
        with pytest.raises(KeyError):
            promote_cell_status(
                MarketType.MLB_MONEYLINE, ExecutionBand.T4M_PROJ, CellStatus.SHADOW,
            )


# ---------------------------------------------------------------------------
# ADR-0053 §6.3 item 3 — per-cell measurement state
# ---------------------------------------------------------------------------


class TestCellMeasurement:
    def test_unmeasured_cell_returns_safe_default(self):
        m = get_measurement(MarketType.MLB_MONEYLINE, ExecutionBand.T4M_PROJ)
        assert m.clean_n == 0
        assert m.n_star is None

    def test_set_then_get_round_trips(self):
        key_args = (MarketType.MLB_RUN_LINE, ExecutionBand.T1_MULTI_DAY)
        try:
            set_measurement(*key_args, CellMeasurement(clean_n=42, n_star=100))
            m = get_measurement(*key_args)
            assert m.clean_n == 42
            assert m.n_star == 100
        finally:
            from prediction_market_bot.c5_execution import market_type_registry as _m
            _m._CELL_MEASUREMENTS.pop(key_args, None)


# ---------------------------------------------------------------------------
# ADR-0053 §6.3 item 4 — per-cell kill-switch state (seam only, not wired)
# ---------------------------------------------------------------------------


class TestCellKillSwitchState:
    def test_unhalted_cell_defaults_to_active(self):
        state = resolve_kill_switch_state(MarketType.MLB_MONEYLINE, ExecutionBand.T4M_PROJ)
        assert state.status is CellKillSwitchStatus.ACTIVE

    def test_halt_then_resolve_round_trips(self):
        key_args = (MarketType.MLB_GAME_TOTAL, ExecutionBand.T4M_ARITH)
        try:
            halt_cell(*key_args, "test halt")
            state = resolve_kill_switch_state(*key_args)
            assert state.status is CellKillSwitchStatus.HALTED
            assert state.reason == "test halt"
            assert state.halted_at is not None
        finally:
            from prediction_market_bot.c5_execution import market_type_registry as _m
            _m._CELL_KILL_SWITCH_STATE.pop(key_args, None)


# ---------------------------------------------------------------------------
# T-472/GG-191 — series-agnostic ticker date grammar, refusal-only contract
# ---------------------------------------------------------------------------


class TestTickerDateGrammar:
    def test_mlb_ticker_parses_date_and_teams(self):
        parsed = parse_ticker_date("KXMLBHIT-26AUG011610MIANYM-T1.5")
        assert parsed.game_date == "2026-08-01"
        assert parsed.teams_raw == "MIANYM"

    def test_nba_ticker_parses_date_without_hhmm(self):
        parsed = parse_ticker_date("KXNBAPTS-26JUN05NYKSAS-T25.5")
        assert parsed.game_date == "2026-06-05"
        assert parsed.teams_raw == "NYKSAS"

    def test_mlb_doubleheader_suffix_does_not_break_parse(self):
        # 21/2948 real tickers failed here before the team-code class was
        # widened from [A-Z]+ to [A-Z0-9]+ (see module docstring).
        parsed = parse_ticker_date("KXMLBHIT-26JUL041900TBBOSG1-T1.5")
        assert parsed.game_date == "2026-07-04"
        assert parsed.teams_raw == "TBBOSG1"

    def test_derive_game_date_matches_parse_ticker_date(self):
        assert derive_game_date("KXMLBHIT-26AUG011610MIANYM-T1.5") == "2026-08-01"

    def test_f5_and_f7_aliases_resolve_to_mlb_partial_game_grammar(self):
        for series in ("KXMLBF5", "KXMLBF7"):
            ticker = f"{series}-26AUG011610MIANYM-T1.5"
            assert market_type_for_ticker(ticker) is MarketType.MLB_PARTIAL_GAME
            parsed = parse_ticker_date(ticker)
            assert parsed.game_date == "2026-08-01"

    def test_unregistered_series_raises_keyerror_not_fallback(self):
        with pytest.raises(KeyError):
            parse_ticker_date("KXMLBUNKNOWNSERIES-26AUG011610MIANYM-T1.5")

    def test_malformed_tail_raises_ticker_date_parse_error_not_fallback(self):
        with pytest.raises(TickerDateParseError):
            parse_ticker_date("KXMLBHIT-NOT-A-VALID-TAIL")

    def test_unrecognized_month_token_raises(self):
        with pytest.raises(TickerDateParseError):
            parse_ticker_date("KXMLBHIT-26XXX011610MIANYM-T1.5")

    def test_ticker_with_no_series_separator_raises(self):
        # Registered series prefix (so market_type_for_ticker succeeds) but no
        # '-' anywhere in the ticker -- TickerGrammar.parse's own separator
        # check must fire, not a KeyError from the series lookup.
        with pytest.raises(TickerDateParseError):
            parse_ticker_date("KXMLBHIT")


# ---------------------------------------------------------------------------
# T-504/GG-226 — T4 sub-bucket integration across the twelve game-market
# families. Pure additive registry scaffolding: T4M_ARITH/T4M_FLOW extended
# to MLB's five non-prop families (namespace-valid reuse within MLB, ADR-0056
# D2); T4M_PROJ deliberately left declined for those families (player-scoped,
# no game-level analogue); NFL/NHL sub-band decomposition was left unbuilt at
# T-504 time (no namespace-valid ExecutionBand member existed yet for those
# sports -- see GG-226) and has since been built by T-524/GG-251 (ADR-0062):
# T4NFL_ARITH/T4NFL_FLOW and T4NHL_ARITH/T4NHL_FLOW only (BOUNDARY and EVENT
# remain scoped but not built -- see the tests below and DECISION_LOG.md's
# T-524 entry for the conservative reading that produced this roster).
# ---------------------------------------------------------------------------


class TestGameMarketT4SubbandIntegration:
    _NON_PROP_MLB_FAMILIES = [
        MarketType.MLB_MONEYLINE,
        MarketType.MLB_RUN_LINE,
        MarketType.MLB_GAME_TOTAL,
        MarketType.MLB_TEAM_TOTAL,
        MarketType.MLB_PARTIAL_GAME,
    ]

    _NFL_FAMILIES = [
        MarketType.NFL_MONEYLINE,
        MarketType.NFL_SPREAD,
        MarketType.NFL_GAME_TOTAL,
        MarketType.NFL_TEAM_TOTAL,
    ]

    _NHL_FAMILIES = [
        MarketType.NHL_MONEYLINE,
        MarketType.NHL_PUCK_LINE,
        MarketType.NHL_GAME_TOTAL,
    ]

    def test_t4m_arith_and_flow_seeded_not_implemented_for_every_non_prop_mlb_family(self):
        for market_type in self._NON_PROP_MLB_FAMILIES:
            for band in (ExecutionBand.T4M_ARITH, ExecutionBand.T4M_FLOW):
                cell = get_cell(market_type, band)
                assert cell.status is CellStatus.NOT_IMPLEMENTED, cell

    def test_t4m_proj_still_declined_for_every_non_prop_mlb_family(self):
        # Player-at-bat projection has no game-level analogue -- must remain
        # unseeded (KeyError), not silently promoted alongside ARITH/FLOW.
        for market_type in self._NON_PROP_MLB_FAMILIES:
            with pytest.raises(KeyError):
                get_cell(market_type, ExecutionBand.T4M_PROJ)

    def test_no_nfl_family_has_any_nba_or_mlb_native_subband_cell(self):
        # Cross-namespace guard: NFL families must never pick up an NBA- or
        # MLB-native T4 sub-band (namespace bleed), only their own T4NFL-*.
        foreign_subbands = {
            ExecutionBand.T4M_PROJ, ExecutionBand.T4M_ARITH, ExecutionBand.T4M_FLOW,
            ExecutionBand.T4_STAGED, ExecutionBand.T4_EVENT, ExecutionBand.T4_LINEUP,
            ExecutionBand.T4_FLOW, ExecutionBand.T4_SENTIMENT, ExecutionBand.T4_PROJ,
            ExecutionBand.T4_ARITH, ExecutionBand.T4_BOUNDARY, ExecutionBand.T4_CORR,
            ExecutionBand.T4_EXIT,
        }
        for market_type in self._NFL_FAMILIES:
            seeded_bands = {cell.band for cell in cells_for_market_type(market_type)}
            assert seeded_bands.isdisjoint(foreign_subbands), (market_type, seeded_bands)

    def test_no_nhl_family_has_any_nba_or_mlb_native_subband_cell(self):
        # Cross-namespace guard: NHL families must never pick up an NBA- or
        # MLB-native T4 sub-band (namespace bleed), only their own T4NHL-*.
        foreign_subbands = {
            ExecutionBand.T4M_PROJ, ExecutionBand.T4M_ARITH, ExecutionBand.T4M_FLOW,
            ExecutionBand.T4_STAGED, ExecutionBand.T4_EVENT, ExecutionBand.T4_LINEUP,
            ExecutionBand.T4_FLOW, ExecutionBand.T4_SENTIMENT, ExecutionBand.T4_PROJ,
            ExecutionBand.T4_ARITH, ExecutionBand.T4_BOUNDARY, ExecutionBand.T4_CORR,
            ExecutionBand.T4_EXIT,
        }
        for market_type in self._NHL_FAMILIES:
            seeded_bands = {cell.band for cell in cells_for_market_type(market_type)}
            assert seeded_bands.isdisjoint(foreign_subbands), (market_type, seeded_bands)

    def test_t4nfl_arith_and_flow_shadow_for_every_nfl_family(self):
        # T-524/GG-251 (ADR-0062) seeded both sub-bands NOT_IMPLEMENTED. W130.1
        # (EXP-NFLINPLAY-001) promoted all 8 (4 families x ARITH/FLOW) to SHADOW:
        # evaluate-and-log, no orders; FLOW logs the same price (flow_identity).
        for market_type in self._NFL_FAMILIES:
            for band in (ExecutionBand.T4NFL_ARITH, ExecutionBand.T4NFL_FLOW):
                cell = get_cell(market_type, band)
                assert cell.status is CellStatus.SHADOW, cell
                assert cell.citing_decision == "EXP-NFLINPLAY-001", cell

    def test_t4nhl_arith_shadow_and_flow_not_implemented_for_every_nhl_family(self):
        # T-524/GG-251 (ADR-0062) seeded both sub-bands NOT_IMPLEMENTED. W129.7
        # (EXP-NHLINPLAY-001) promoted ARITH to SHADOW (in-play pricer, no orders);
        # FLOW has no feed and stays NOT_IMPLEMENTED.
        for market_type in self._NHL_FAMILIES:
            arith = get_cell(market_type, ExecutionBand.T4NHL_ARITH)
            assert arith.status is CellStatus.SHADOW, arith
            assert arith.citing_decision == "EXP-NHLINPLAY-001", arith
            flow = get_cell(market_type, ExecutionBand.T4NHL_FLOW)
            assert flow.status is CellStatus.NOT_IMPLEMENTED, flow

    def test_no_nfl_family_has_boundary_or_event_cell(self):
        # ADR-0062 §4's conservative reading: BOUNDARY and EVENT are scoped
        # but not built. There is no ExecutionBand.T4NFL_BOUNDARY/EVENT member
        # to seed a cell with -- this test guards against one being added to
        # this registry without a corresponding, deliberate enum addition.
        for market_type in self._NFL_FAMILIES:
            seeded_bands = {cell.band for cell in cells_for_market_type(market_type)}
            seeded_values = {b.value for b in seeded_bands}
            assert "T4NFL-BOUNDARY" not in seeded_values
            assert "T4NFL-EVENT" not in seeded_values

    def test_no_nhl_family_has_boundary_or_event_cell(self):
        # ADR-0062 §4's conservative reading: BOUNDARY and EVENT are scoped
        # but not built. Same guard as the NFL test above, NHL side.
        for market_type in self._NHL_FAMILIES:
            seeded_bands = {cell.band for cell in cells_for_market_type(market_type)}
            seeded_values = {b.value for b in seeded_bands}
            assert "T4NHL-BOUNDARY" not in seeded_values
            assert "T4NHL-EVENT" not in seeded_values

    # NOTE (T-504): an absolute `len(MARKET_TYPE_REGISTRY) == 78` assertion was
    # deliberately NOT added here. TestPromoteCellStatus's two RULED_OUT
    # fixtures (`_seed_ruled_out`, above) `del` the (MLB_TEAM_TOTAL,
    # T3_PRE_TIP) key in their `finally` blocks instead of restoring its
    # original NOT_IMPLEMENTED cell, permanently shrinking the in-process
    # registry by one key for the rest of the pytest session once those tests
    # run first (order-dependent leak, pre-existing, unrelated to this
    # change). A total-count test in this file would be order-fragile against
    # that leak. See GG-229 (registered, not fixed here per Hard Rule 11 --
    # discovered outside T-504's scope). The live-imported before/after
    # counts in the session report are the authoritative count check.
