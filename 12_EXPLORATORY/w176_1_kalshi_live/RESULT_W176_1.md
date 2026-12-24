# W176.1 RESULT: one Kalshi live-state reader; NFL in-play source and an NBA in-game recorder

**Last reviewed:** 2026-12-23. Challenger only. Nothing switched on, nothing installed, nothing run on the box. Kelly 0, no order path.
**Vision pillar:** BREADTH (B1H) / RUNNING (R1). **Measure moved:** none yet. Everything here is built OFF.

## Built
| What | Where | State |
|---|---|---|
| Reader, one `LiveState` for NFL / NBA / NHL | `src/prediction_market_bot/c1_signal_ingestion/kalshi_live.py` | tested on saved pages and finished games |
| NFL source `PM_NFL_INPLAY_SOURCE=kalshi` | `scripts/run_nfl_inplay_shadow.py` | OFF; flip patch `nfl_inplay_switch/patches/flip_k_kalshi.patch` not applied |
| NBA recorder `PM_NBA_INPLAY` | `scripts/run_nba_inplay_shadow.py`, `deploy/cron.nba_inplay` | OFF; registry row paused |
| NBA T4-FLOW / LINEUP / BOUNDARY cells | `patches/nba_t4_subband_cells.patch` | not applied (12 cells, NOT_IMPLEMENTED) |
| New NFL test | `05_RESEARCH_EXPERIMENTS/EXP-NFLINPLAY-004_..._DRAFT_2026-12-23.md` | draft, not registered |

## Is it right (`verify.py`, `verify.json`)
| | games | period scores match | final match | reference events | missing | usable play clock |
|---|---|---|---|---|---|---|
| NFL, Sep-Oct 2026 vs nflverse | 30 | 30 | 30 | 4,469 | 19 (0.4%) | 10 |
| NBA 2025-26 vs schedule / play-by-play | 30 | 30 | 30 | 15,657 | 0 | 4 |

60 of 60 games match (bar: 58). Play types: none unparsed in either sport; NFL has 126 rows with a blank type.

**The play clock on finished games is mostly unusable.** NFL games stamped `first_seen` pack most plays into under an hour and then jump
hours (SF at ATL 10-25: one 10,233 s jump). The first version of the rule (2 to 5 hours, never backwards) passed them; a replay of SF at ATL
then read 166 of 219 minutes stale. The rule now also refuses a gap over 45 minutes. Consequence: a finished-game replay is not a delay study.

## Replay (`replay.py`, `replay_summary.json`): the real recorder code, one tick a minute
| | live minutes | minutes with rows | empty, with a counted reason | silent | rows | peak memory (Mac) |
|---|---|---|---|---|---|---|
| NFL BUF at HOU 9/13 | 194 | 173 | 21 (20 break, 1 one-sided book) | 0 | 14,205 | 59 MB |
| NBA MEM at DET 3/13 | 130 | 130 | 0 | 0 | 2,834 | 37 MB |

One command: `PYTHONPATH=src python3 12_EXPLORATORY/w176_1_kalshi_live/replay.py --cache 12_EXPLORATORY/w176_1_kalshi_live/_out/cache --out 12_EXPLORATORY/w176_1_kalshi_live/_out/replay`.
Limits: quotes are minute candles; the finished NFL play list has no yard line, so the drive term is off in replay; delay is not measurable.

## Delay, measured live
Poll about every 3 s, our own fetch time. "Price vs feed" = first 3c move of the winner mid minus our first fetch showing the score;
negative means the price moved first.

| | NBA CHA at ORL, 22 min | College football UTSA at Air Force, 30 min (not NFL) |
|---|---|---|
| polls / unreadable states | 440 / 0 | 600 / 0 |
| new events seen; stamp source | 26; `last_event_created` | 17; `first_seen` |
| our first sight minus the stamp, p50 / p90 / max | 2.8 / 3.8 / 4.7 s | 3.4 / 7.6 / 8.4 s |
| score changes; with a 3c move | 11; 10 | 2; 1 |
| price vs feed, median (range) | -16 s (-52 to +14) | -28 s (one event) |

**What this does and does not say.** Both stamps are Kalshi's own first sight of the event, so the first delay row is how far our poll
trails Kalshi, **not** how far the feed trails the play: that is still unmeasured (no `provider`-stamped play was seen live). The price
moved before the feed showed the score in 6 of 10 NBA cases, but NBA scores come too fast to tie a move to one basket, and a lag scan over
the same data is weak (best correlation 0.24, two peaks). Treat the speed ADR-0068 asks for as **not shown**: rows only.

NBA recorder live, same evening (`nba_live_recorder.json`): 11 games, 11,835 rows, peak 45 MB (Mac), five on the floor on both sides in
10,571 rows. On rows while the clock was running, the newest event was 12 s old at p50, 121 s at p90, 202 s max (stale limit 300 s).
5,201 rows carry no price (no frozen total variance), with the reason in `p_note`.

Raw probes: `delay_nba.jsonl.gz`, `delay_ncaaf.jsonl.gz`; `python3 analyze_probe.py <file.jsonl>`.

## Not verified
- Live NFL: no NFL game ran during the block. The NFL path has never seen a live NFL payload (the college probe is the same feed family).
- NHL: parsed from saved pages only; no game until 12-26, and no NHL consumer was built.
- The box: nothing installed; memory figures are from this Mac, not the box.
- NBA five on the floor was empty on the replayed 2025-26 game (it fills on live games).
- True feed delay from the play, in any sport.
- The drive term on live possession / yard line has tests but no live NFL row.
- There is no installer or box task for `deploy/cron.nba_inplay`: the NBA recorder cannot be installed through `box_tasks` yet.

## What the window does, in order, for the 12-27 NFL slate
1. Merge the PR.
2. Register EXP-NFLINPLAY-004 (drop DRAFT) before any row. Pre-registration: the operator's.
3. Apply `flip_k_kalshi.patch` (instead of the API-Sports stages 1-3), run the tests in `FLIP_RUNBOOK.md`, `python3 scripts/claude_md_now.py --write`.
4. Box task `nfl_inplay_switch_install`, approved by that exact name, **before 17:00Z** (the pre-game line is read only before kickoff). Check box memory first (gate 280 MB).
5. Read back with `nfl_inplay_rows_read`. It splits rows as `apisports` vs other: Kalshi rows are in "other".
6. Rows only. No in-play arm until a live NFL delay measurement meets ADR-0068.

NBA: separate. Needs an installer first; then `PM_NBA_INPLAY=1` by approval.

## Other
- GG-2171: the ESPN and API-Sports paths can never price a Rams or Jaguars market. Registered, not fixed.
- `pattern_sweep:` the span-only clock test was in one place (`kalshi_live.clock_usable`); the team-code mismatch is GG-2171.
- `surface_delta:` +1 registry entry (NBA recorder, paused), 0 running.
- LIBRARY: M14 - finished-game `first_seen` stamps from a venue feed are not event time; test the largest gap, not only span and order.
- Sources (web search for a delay method): https://developers.statsperform.com/low-latency-sports-data-for-in-play-markets ,
  https://sbcnews.co.uk/latestnews/2026/05/20/cost-stream-delay-live-betting/
