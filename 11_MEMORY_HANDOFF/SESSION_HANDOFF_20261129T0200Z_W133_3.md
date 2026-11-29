# Handoff W133.3 — NFL point-in-time PAM archetypes + one pre-registered split (2026-11-29)

**vision_pillar:** DEPTH D5(b) NFL (PAM as a factor class) and D3 (+1 pre-registered challenger). **surface_delta:** 0 (no cron, no service, no registry entry; one default-OFF env flag on an existing writer).
**gap_measure / gap_delta:** GG-2017 opened (LOW). **pattern_sweep:** grep of `src/ scripts/ tests/` for other PASSYDS row writers found only `passyds_prekickoff_snapshot.py` via `model_fields`; flag lives in `model_fields`, so every consumer gets it.

## What shipped
- **Classified:** QB 48, RB 86, WR 116, TE 61 distinct players across 3,058 snapshot records (one per 2026 game week, weeks 1-12; last snapshot 2026-11-19 has 311 players: QB 48, RB 86, WR 93-ish by top-archetype counts below). Volume floors QB 150 dropbacks, RB 60 touches, WR 40 targets, TE 30 targets.
- **Features per position (fixed, signed, not tuned):** QB aDOT, deep rate, short rate, sack rate, hit-or-sack rate, sack per pressure, scramble rate, designed-run rate. RB carry share, target share, explosive rate, YPC, inside rate, goal-line share, receiving aDOT. WR/TE aDOT, deep, short, target share, air-yards share, YAC over expected, middle rate.
- **Archetypes:** QB 5 (Deep, Quick, Mobile, Hold, Balanced), RB 4, WR 4, TE 4, ids prefixed `PIT-`. Balanced QB is never the top weight in the last snapshot (dead class, left in, not hidden).
- **Records:** `qualitative_data/pam_pit/nfl/records.jsonl` 3.8 MB, plus `fit_params.json`, `name_map.json`. Code `pam/nfl_pit_archetype.py`, `scripts/pam_nfl_pit_build.py`. Fit seasons 2020-2025 (2019 as prior only), hard guard raises on any fit row after 2026-06-30; test `test_fit_refuses_rows_after_cutoff`.
- **PREREG:** `12_EXPLORATORY/pam_nfl/PREREG.md` + HYPOTHESIS_DOCTRINE row H-DEPTH-PAM-6. Split: QB primary archetype x opposing pass-defense tercile (cuts `opp_dev_cuts.json`, 2020-2025 only), 12 leaves, KXNFLPASSYDS pre2h, RIDE / FADE / NO BET net after costs.
- **Judged n:** 219 QB-games per leaf at a 3c net lift (492 at 2c, 79 at 5c), 2,626 over 12 leaves, from price ladders only (`judged_n.py`: row sd 0.427, 7.25 rows per QB-game, ICC 0.042, 112 QB-games). **Not reachable in 2026** (about 190 QB-games a season, ~16 per leaf, ~14 seasons). First descriptive checkpoint end of 2027 regular season; no verdict before every leaf reaches n. n not shrunk.
- **Logging:** `PM_PAM_NFL_LOG=1` adds `pam_nfl` to PASSYDS shadow rows (default OFF; `model_p` / sha unchanged; tests for OFF identical, ON, unclassified counted). Not turned on on the box.
- **D5(b) NFL before/after:** not recomputed (`scripts/distance_to_optimum.py` not run). Claim is limited to: PAM at QB/RB/WR/TE grain now exists point-in-time and one split is pre-registered. It is **not** "applied" until judged, and not a money claim.

## What I did NOT verify
- Archetype quality against any outcome (no outcome was read, by design); the 5-way QB scores are written-down judgment, e.g. Mahomes lands Quick, Allen Mobile, Lamar Deep.
- That `player_id` in the model's `qg` equals the gsis id in the roster for every QB (tested with synthetic ids and a shipped id, not across all 33 forward QBs).
- Roster-position leakage (season roster, not as-of) and the dropped Balanced class.
- Full CI and the box (the flag is untouched there). Not run: stub scan, `session_delta.sh`, `distance_to_optimum.py`.
- Participation / FTN were not used; the pressure proxy is hit-or-sack (GG-2017).

## Next
Operator decision only if a coarser split is wanted (new PREREG, new n). Box: turn the flag on after the next deploy; run line should report classified vs unclassified QB counts.
