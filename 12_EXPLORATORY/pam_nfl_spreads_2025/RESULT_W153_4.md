DESCRIPTIVE / EXPLORATORY - backward, not pre-registered, no forward row read (H-DEPTH-PAM-WR-2)

# W153.4 - PAM NFL WR archetype mix x opposing pass defence on 2025 NFL spreads (2026-12-09)

## One sentence
**Routing each of the 12 PAM leaves to its best train-period arm earned +2.6c per row over riding everything on the 110 held-out games (90% interval -0.2c to +5.5c), but the detectable effect at that n is 4.3c and almost all of the gain is rows moved to no bet, so the pooled gate failed and nothing is wired.**

## 1. Coverage (counts only, read before any net)
| PAM NFL table | Point-in-time for the 2025 season? |
|---|---|
| WR mass tier `qualitative_data/pam/nfl/records.jsonl` (247 rows, `nfl_wr_mass_v1`) | **Yes.** Records are dated 2024-03-01 (2023 data) and 2025-03-01 (2024 data); a 2025 game reads the latest record effective on its day. The 2026-03-01 records (2025 data) are never visible to a 2025 game. |
| PIT archetypes `qualitative_data/pam_pit/nfl/records.jsonl` (QB 503, WR 1,139, RB 814, TE 602) | **No.** Records start 2026-09-09; the classifier is fit on 2020-2025 (`fit_params.json`, cutoff 2026-06-30), so a 2025 snapshot would be fit on its own season. QB, RB and TE archetypes have no 2025 point-in-time table. |
| nflverse depth chart | 2025 file carries a snapshot stamp `dt` (point in time). The 2024 file is a different layout with no `dt`: not usable. |

So the only table that reaches a 2025 tree point-in-time is the WR mix. Result: 265 games, 3,891 T3 rows (mid 0.10-0.90), **0 unknown**, 333 rows (8.6%) `norec` (fewer than 2 of WR1-3 have a record).

## 2. Test (spec fixed in `score.py` header before any net was read)
- Data: KXNFLSPREAD 2025, 5,852 settled markets fetched with 1-minute candles (own cache, `data/`, not committed); starts from Kalshi milestones; T3 = last quote at or before start-55 min.
- Leaf: the PAM-WR-1 machinery imported read-only (`WrState.leaf`), for the market's subject team's offence x opponent's pass defence, at the T3 instant. The state was rebuilt for 2025 from nflverse (2025 depth chart, 2024-25 player stats); no 2026 file was read.
- Arms: RIDE (taker buy of the side with mid >= 0.5), FADE (the other), NO BET (0). Net after the exact taker fee, held to settlement. Game-clustered 90% bootstrap (seed 111).
- Time split: train = first 155 games (to 2025-11-23), held out = last 110. Route per leaf = best train arm (leaf under 10 train games: no bet).

## 3. Pooled result (power beside it)
| | Net per row [90% game-clustered] | games / rows | detectable |
|---|---|---|---|
| RIDE all leaves, whole season | -0.0234 [-0.0422, -0.0045] | 265 / 3,891 | 0.029 |
| FADE all leaves, whole season | -0.0334 [-0.0534, -0.0141] | 265 / 3,891 | 0.030 |
| Held out: RIDE all | -0.0232 [-0.0516, +0.0038] | 110 / 1,523 | 0.043 |
| Held out: routed arm, per bet placed | +0.0265 [-0.0589, +0.1118] | 18 / 145 | 0.132 |
| **Held out: routed minus RIDE, per row (no bet = 0)** | **+0.0257 [-0.0022, +0.0546]** | 110 / 1,523 | **0.043** |

The train routing chose RIDE in one leaf (`vert_high|pd_mid`) and no bet in the other eleven, so 1,378 of 1,523 held-out rows are no bet. The +2.6c is the fee drag of riding avoided, not a leaf that earns: the 145 rows it did bet made +2.7c on 18 games, detectable 13c. Gate (declared before scoring): difference > 0, interval lower bound > 0 and estimate >= detectable. **Not cleared (lower bound -0.2c, estimate 2.6c < 4.3c).**

## 4. Per leaf, per arm
`results.json` holds all 12 leaves x 2 arms x (all, train, held out). Games per leaf are 16-62 (held out 8-26); detectable per leaf-arm is 9c-27c. Largest held-out moves: `vert_low|pd_soft` RIDE -12.7c / FADE +8.7c (21 games, detectable 21c), `vert_low|pd_mid` RIDE -12.4c / FADE +8.1c (14 games, detectable 23c). None reaches its detectable; with 24 leaf-arm cells one nominal interval excluding zero (that RIDE cell, upper bound -0.1c) is the chance rate. Whole-season, `vert_high|pd_mid` FADE -8.0c [-13.1, -2.3] on 51 games (detectable 8.9c) says the same direction as its train route (ride, not fade) and is not a held-out result.

## 5. What it says, and does not
- At this n (265 games, one season) the WR-mix x pass-defence split can detect a net of about 4c pooled and 9-27c per leaf. It shows nothing at those sizes. Routing: **ride / no bet in these leaves** (RIDE is -2.3c everywhere, so no-bet is the better arm in 11 of 12 leaves on train); no cell, market or arm closes.
- Not established: that the split is zero at a smaller effect, or on team totals / passing yards (PAM-WR-1 and PAM-6 own those, forward, untouched). Team-level WR mass tier is not the operator's play-level bar (formation, motion).
- The QB / RB / TE PIT archetypes have no 2025 table, so they cannot be scored backward on this corpus; they wait for forward rows (PAM-6).
- Wiring: **none.** The gate failed, so `filters/nfl_pam_split.py` is not written and no ASSET_REGISTRY consumer row is added (another OFF item would count against R1).
- Hypothesis closed (H-DEPTH-PAM-WR-2, parked for R&D).

## Reproduce
`fetch_lists.py KXNFLSPREAD`, `fetch_starts.py`, `fetch_candles.py KXNFLSPREAD 8` (about 30 min), build the 2025 state with `nfl_pam_wr_build.depth_wr` / `defence_games` (2025 depth chart, 2024-25 stats), then `score.py <state.json> results.json`. Tests: `tests/test_w153_4_pam_nfl_spreads.py`.
