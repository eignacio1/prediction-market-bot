<!-- session-meta
task_id: W151.5
tier: STANDARD
timestamp: 2026-12-08T04:30:00Z
commit: 1492e59
one_line_summary: W151.5: PAM inside the NBA engine (built OFF); held out on 397 priced moneylines it changes 0 of 3 leaf arms and 62 of 397 decisions, net -1.50 contracts, interval spans 0 at detectable >= 0.024
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1 NBA personnel / PAM in the engine; D5b NBA
gap_delta: D5b PAM-in-engine built and scored (null at n 397); source 12_EXPLORATORY/pam_nba_engine/result_w151_5.json
pattern_sweep: asset_registry.py counts code references only (not docstrings); checked the two PAM assets, both fixed in this PR
surface_delta: +1 module built OFF (PM_NBA_V4_PAM), no cron / service / workflow
-->

# Handoff W151.5: PAM inside the NBA engine, held out

Result: changes nothing at this n. 0 of 3 routed moneyline leaves change arm; 62 of 397 decisions change (38 into a bet, 20 out, 4 flips), net -1.50 contracts, CI spans 0 at detectable >= 0.024/game; Brier +0.0057 worse. Table: 12_EXPLORATORY/pam_nba_engine/RESULT_W151_5.md.
Built OFF: nba_engine/engine_v4_pam.py, PM_NBA_V4_PAM; v4 waits on box memory (B-141). v4, nba_pam_inputs, pam_splits, pam_archetype untouched. Nothing on the box.
Registry consumers: pam_nba_pit_archetypes 3 -> 4; pam_nba_mass_tier 0 -> 0 (not wired: post-season stamp = look-ahead). asset_registry check GREEN.
Look 2 freeze: only new files + ASSET_REGISTRY.toml + HYPOTHESIS_DOCTRINE.md changed; none imported by the freeze list.
Not verified: v4-as-shipped (v3 availability layer omitted; frozen v4 artifact was fitted on the scored games); only moneyline has 2025-26 quotes; PAM shifts fit on 508 games; runner needs ~/PredictionMarketEvidence.

## Strategic Decisions This Session
None from the operator. Window: hypothesis closed in this form (EXP-NBAPAMENG-001, parked for R&D).

TO RUN: none. One thing pending: PR #754 CI, then merge. Resume: gh pr checks 754.
