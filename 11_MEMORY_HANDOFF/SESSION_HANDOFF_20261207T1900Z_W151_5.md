# Session handoff — W151.5 (PAM inside the NBA engine, held out)

**Result:** PAM changes nothing at this n for the tree. 0 of 3 routed moneyline leaves change arm. PAM moves 62 of 397 decisions (38 no bet -> bet, 20 bet -> no bet, 4 flips) with net -1.50 contracts (-0.0038 per game, 90% CI [-0.023, +0.014]) at detectable >= 0.024 per game (0.037 at sd 0.30). Brier +0.0057 worse [+0.0027, +0.0088]. Table: `12_EXPLORATORY/pam_nba_engine/RESULT_W151_5.md`. Hypothesis row EXP-NBAPAMENG-001 (exploratory) in HYPOTHESIS_DOCTRINE.

**Built OFF:** `nba_engine/engine_v4_pam.py`, flag `PM_NBA_V4_PAM`, no caller in `src/`; v4 waits on box memory (B-141). v4, nba_pam_inputs, pam_splits, pam_archetype untouched. Nothing runs on the box.

- vision_pillar: DEPTH D1 NBA (personnel / PAM in the engine) and D5b: built and scored; D5b stage "applied" for PAM-in-engine (tested path to a price), result null at this n.
- gap_measure: none moved (no GG opened or closed). gap_delta: 0.
- surface_delta: +1 module (OFF), +1 exploratory dir, +1 test file; no cron / service / box task.
- pattern_sweep: PIT-consumer check swept `asset_registry.py` (reads code references, not docstrings: the consumer needed a real `pam_pit` reference).
- Registry consumers before -> after: `pam_nba_pit_archetypes` 3 -> 4 (+ engine_v4_pam.py); `pam_nba_mass_tier` 0 -> 0 (not wired: records stamped after the 2025-26 season, so a 2025-26 score reads the future; stays on the orphan allowlist). `scripts/asset_registry.py check` GREEN.
- Look 2 freeze: files changed are new files plus ASSET_REGISTRY.toml and HYPOTHESIS_DOCTRINE.md; none is imported by the freeze list.
- TO RUN: none.

**Not verified:** v4-as-shipped (the v3 availability layer is omitted from the base; the frozen v4 artifact could not be used, it was fitted on the scored games). Only the moneyline family has 2025-26 quotes. PAM shifts fitted on 508 games (Dec-Feb). Full CI not run locally beyond tests/test_engine_v4_pam.py and test_asset_registry.py. SESSION_CLAIMS row not written (shared file, window to add). Runner needs the evidence store at ~/PredictionMarketEvidence (not in git).
