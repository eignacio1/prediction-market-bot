<!-- session-meta
task_id: W153.4
tier: STANDARD
timestamp: 2026-12-09T04:00:00Z
commit: see PR
one_line_summary: W153.4: PAM WR mix x pass defence on 265 priced 2025 NFL spread games; pooled held-out routing +2.6c [-0.2, +5.5] vs detectable 4.3c, mostly rows moved to no bet; gate failed, nothing wired
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH (D5b NFL) / PROOF
gap_measure: D5(b) NFL: PAM WR mix scored per leaf per arm on a priced corpus (first time), not applied; P2 one backward read
gap_delta: none (no gap opened or closed)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (built nothing live; no flag, cron, box task or registry row; read-only public GETs from the Mac)
-->

# Handoff W153.4 - PAM NFL archetypes scored on 2025 KXNFLSPREAD

**Routing in words:** in all 12 WR-mix x pass-defence leaves the arm stays ride / no bet. Train picked ride in one leaf and no bet in eleven; held out, that routing beat ride-everything by +2.6c per row [-0.2c, +5.5c] on 110 games, but the detectable effect is 4.3c and the gain is rows not bet (1,378 of 1,523). Hypothesis closed (H-DEPTH-PAM-WR-2, parked for R&D). Nothing closes otherwise.

## Coverage
- WR mass tier: point-in-time for 2025 (records dated 2024-03 / 2025-03). 265 games, 3,891 T3 rows, 0 unknown, 8.6% norec.
- QB / RB / TE / WR PIT archetypes: start 2026-09, fit through 2025: **no 2025 table**, cannot be scored backward.
- nflverse 2024 depth chart has no `dt`; only the 2025 file is point-in-time.

## Numbers (power in RESULT_W153_4.md)
RIDE all -2.3c (265 games, detectable 2.9c); FADE all -3.3c. Per leaf-arm: 16-62 games, detectable 9-27c; none reaches it. Held-out routed per bet +2.7c on 18 games (detectable 13c).

## Not wired (step 3)
Gate declared before scoring (difference > 0, CI lower > 0, estimate >= detectable) failed, so no `filters/nfl_pam_split.py`, no ASSET_REGISTRY row, no key. PAM-WR-1 files untouched; no 2026 row read (state rebuilt from 2025 depth + 2024-25 stats; an earlier build that included the 2026 files was deleted unread).

## Not verified
Bot's real T3 instant (grid emulated, +-5 min not swept here); other seasons (2024 spreads not listed); play-level archetypes (formation, motion); effects below ~4c pooled.

## TO RUN
None. (Candles under `12_EXPLORATORY/pam_nfl_spreads_2025/data/`, gitignored, ~30 min to refetch.)
