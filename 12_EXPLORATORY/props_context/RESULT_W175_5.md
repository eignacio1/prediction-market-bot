# W175.5: player context leaves on props rows (2026-12-23)

**Label: EXPLORATORY, description only.** Nothing is wired, nothing is switched on, no order, Kelly 0. Spec written before code: `SPEC.md`.

## Answer
- **The reader works.** `decision_trees/props_context.py` returns six leaves, or a named reason for each unknown, from rows dated before the decision.
- **No leaf separates anything.** On the 2,016 scorer contracts, no leaf value is kept at 10% false discovery, on all rows or on cheap rows. Every scored leaf is routed to **no split** and its hypothesis is parked (this test only).
- **Which cheap scorers should a resting bid be on?** This data says: cheap scorers as one group. At mid 20c or less, bid+1c after the maker fee, **if filled**, returns +3.8c [+2.2, +5.4] (1,242 rows, 618 games; NHL +4.8c, NFL +3.1c). No leaf narrows that reliably. It restates W174.2; fills are not measured.
- **Availability (the new leaf) is unscored.** Muse's files start 11-10, after every row in `rows.csv`.

## Coverage
Full table and unknown reasons: `coverage.md`. Share of `rows.csv` rows with the leaf known:

| sport, season | rows | type | role | opp defence | favourite | mate out | usage trend |
|---|---|---|---|---|---|---|---|
| NFL 2025 | 846 | 80% | 72% | 94% | 71% | 0% | 54% |
| NFL 2026 | 324 | 53% | 26% | 85% | 25% | 0% | 3% |
| NHL 2025 | 567 | 100% | 100% | 100% | 99% | 0% | 100% |
| NHL 2026 | 279 | 87% | 62% | 91% | 60% | 0% | 49% |

Availability leaf on the current Muse slates (team-games): NFL 54 of 82 (66%; the other 28 files were written after kickoff), NBA 211 of 214 (99%), NHL none (no file exists). NBA has type and availability only: no NBA game log is loaded, so role, opponent defence, favourite and usage trend are `no_game_log`.

- Early 2026 is low by design: role and favourite need 5 games, usage trend 6.
- `no_pam_record` is the PAM volume floor (QB 150, RB 60, WR 40, TE 30), so rookies and low-touch players are unknown, never "average".
- Names: the whole run had 2 misses (the block asked for ten; there were two). Both are aliased (Drew/Andrew Ogletree, Yegor/Egor Chinakhov). 0 misses now.

## What stands out (candidates only, none passes)
| cut | value, bid+1c if filled | against the rest | p | note |
|---|---|---|---|---|
| NFL cheap star | +13.8c (53 rows) | +13.6c | 0.019 | repeat of a W174.2 cut, and the opposite direction to its pooled star/depth result |
| NFL cheap underdog | +5.0c (214) | +6.4c | 0.045 | repeat |
| NHL cheap volume shooter (F-VOL) | +9.3c (92) | +5.1c | 0.27 | new, weak |
| NFL cheap YAC receiver | +9.1c (55) | +6.2c | 0.29 | new, weak |

Sample to see them again (80% power, one-sided 5%, one value on its own): NFL cheap star 110 games at 10c, 439 at 5c; NFL cheap underdog 57 / 229; F-VOL 102 / 406; YAC 106 / 423.

**Forward test worth running:** the availability leaf (`PREREG_DRAFT.md`), because it has never been scored and was not picked from these rows. It needs about 640 cheap rows (about 320 games at 2 rows a game, more with unknowns) to see an 8c difference.

## Muse files that gained a reader
- `lineups-*.jsonl` (NBA): read by `props_context` for `mate_out`, 99% of 214 team-games. Before this, nothing read it at run time (GG-2070). Not wired yet, so `MUSE_CONSUMERS.toml` keeps it "R&D" and names the reader.
- `inactives-*.jsonl` (NFL): `player_layer.inactives_as_of` already read it; the map said "none". Row corrected to "consumer exists"; `props_context` is a second reader.

## Method
M9 (a fact counts only if the game started 4 h before the quote; Muse rows only if stamped before the decision), M2 (PAM types, games-based availability), M1 (cluster by game; each value shrunk toward its sport's average using the leaf's between-value spread), Benjamini-Hochberg at 10% per table. Differences are against the same sport's other known rows.

## Not verified / limits
- PAM boundaries were fitted on seasons that include the scored ones (NFL 2020-2025; NHL through 2026-06-30). The type of a row is point in time; the definition of the type is not. `data.py` rebuilds earlier snapshots in memory with those frozen parameters; nothing is committed to `pam_pit`.
- NBA types in December 2026 resolve to the May 2026 record: there is no newer one.
- Usage trend counts touches, shots and scores, not snaps or minutes, and only games where the player has a line.
- The bid+1c column assumes every bid fills. Adverse selection is not measured.
- `rows.csv` has been cut many times; role and favourite are repeats and are labelled.
- `props_context` has not run on the box. The loaders in `data.py` read files on this Mac; the window needs a box source for `SportData` (see `HOOK.md`).
- No outcome of a game on or after 2026-11-01 was read.

## Reproduce
`cd 12_EXPLORATORY/props_context && /usr/bin/python3 coverage.py && /usr/bin/python3 look.py` (writes `leaves.csv`, `coverage.md`, `leaf_table.md`).

LIBRARY: nothing new
