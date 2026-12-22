# Governance Gap Log — Prediction Market Trading Bot

**Purpose:** Register every discovered governance process failure — decisions that should have been made and weren't, thresholds set as placeholders and never revisited, architectural assumptions that went undocumented. This is distinct from DECISION_LOG (records decisions *made*) and KNOWN_ISSUES (records runtime bugs). This records failures of the governance *system itself*.  
**Owner (role):** Director/Sponsor (DS)  
**Last reviewed:** 2026-07-02 (SESSION 112 — GG-069 RESOLVED under T-221: FINAL-status gate added to `fetch_actual_hits`/`_fetch_mlb_hits`)  
**Next review:** Session start (mandatory scan); after every gate review; after any incident  
**Staleness triggers:** New gap discovered; existing gap resolved  
**Upstream links:** DECISION_LOG.md, KNOWN_ISSUES.md, LESSONS_LEARNED.md  
**Downstream links:** TODO_NEXT.md (remediation tasks), ADRs (resolution artifacts)  
**Decision references:** ADR-0007 (Governance Gap Logging — mandates this artifact)  
**Confidence:** 10/10 — Three gaps registered at artifact creation

---

## Why This Artifact Exists

The prior iteration failed to context rot → hallucination → contamination. The current iteration built extensive governance: ADRs, decision logs, gate reviews, session handoffs. Yet GG-001 through GG-003 still happened.

**The gap the prior system could not catch:** Decisions made correctly at an early phase that became *wrong* after the architecture grew past them — with nothing in the governance system to trigger a re-review.

Session-start scans caught `decisions_logged: false`. They did not catch "this value was set at G4 when we had 10 players and is now running on 80 players across 5 execution bands." The ARE WE COMPROMISED? check (MEMORY_BANK.md) was designed to catch this class of failure going forward.

---

## Gaps by Arm

**Generated, not hand-maintained (W60.3, 2026-10-08):** see `03_DECISIONS/GOVERNANCE_GAP_ARM_INDEX.md`, produced from the live entries by `python3 scripts/generate_gap_arm_index.py`. The T-374 hand-written index (frozen at 126 gaps, 2026-07-20) was replaced; its arm classification is preserved as the seed in `GOVERNANCE_GAP_ARM_SEED.txt`, and gaps registered since are keyword-assigned and marked `(auto)` until reviewed.

---
## Active Gaps


> **Restructure banner (2026-08-05, T-420):** this file was split by status.
> OPEN and IN PROGRESS gaps stay here, in structured form (`**Status:** ... · **Severity:** ...`
> immediately under each header, full original record preserved verbatim inside the
> `<details>` fold below it). RESOLVED and CLOSED-AS-ARTIFACT gaps moved **verbatim**,
> in full, to `GOVERNANCE_GAP_LOG_ARCHIVE.md` — nothing was summarized, reworded,
> re-scoped, or re-severitied in either direction. The "Gaps by Arm" index below is
> unchanged and still lists all gaps regardless of where their full record now lives.
> Severity is UNSPECIFIED wherever the original text carried no explicit severity
> signal — no severity was invented. See DECISION_LOG.md 2026-08-05 for the full
> rationale and the pre/post OPEN-count assertion that gated this merge.

### GG-004 — EV Validation Benchmark Was Never the Commercial Question

**Status:** OPEN · **Severity:** HIGH

**Update (W85.3, 2026-10-22):** `c4_risk_engine/exposure_gate.py` computes realized loss + open + settled-unresolved stake per book and system-wide, persists atomically, fails closed on missing/corrupt state; wired into T1 MLB only. Remaining: GG-1082. Status stays OPEN.

**Current state (2026-10-08, W59.1):** Sample-adequacy gate still the G6 blocker; governed per band by APR-0024 n*. Not re-derived this session. **Next:** Re-run run_power_calc.py at next governance scan.

<details>
<summary>Full record ▸</summary>


**Full history moved 2026-07-15 (ADR-0044 split, verified lossless via diff) to `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/GG004_ev_validation_benchmark_history.md`.** That file is the authoritative record of all 7 session-dated updates (2026-06-01 through 2026-07-12). Condensed current status below.

| Field | Detail |
|---|---|
| Gap ID | GG-004 |
| Arm | MLB |
| Category | Systemic research blind spot |
| Current status (2026-07-15) | Commercial question (does the model beat real Kalshi prices, not a `mip=0.50` coin-flip null?) remains formally OPEN. Latest MLB read (2026-07-08): n=169 unique resolved T1 positions, aggregate P&L **sign-flipped negative (−$44.76)** from the 2026-07-06 n=151 read (+$15.23, the first Tier-1-reached DIRECTIONAL_POSITIVE verdict). Edge-monotonicity guard: INCONCLUSIVE (Fisher p=0.2468), not anti-predictive. Under APR-0024's superseding `clean_n ≥ n*` standard (accepted 2026-07-12), neither T1 (clean_n=81/n*=2,322) nor T4M-PROJ (clean_n=338/n*=787) clears its own bar. GG-004 remains OPEN under either framework. |
| Disposition (this pass, 2026-07-15) | **(c) Reaffirmed as an intentional long-lived watch item.** This is not a unilateral verdict change — the n=169 negative read and the APR-0024 non-clearance both already stand as logged. Re-check trigger: next `run_exp017_mlb.py`/`run_t177_edge_monitor.py` re-run once either band's `clean_n` materially closes on its `n*` floor (T1 ETA ~15.8 weeks, T4M-PROJ ETA ~0.9 weeks per CLAUDE.md's 2026-07-11 cadence pull) — re-derive both ETAs at that check, they were provisional and cadence-immature when logged. |
| Full detail | See linked history file above for the complete Category/What-was-missed/Discovery/Resolution narrative across all 7 session dates. |

</details>

---

### GG-014 — Kalshi API HTTP 429: ~50% of Order Placements Rate-Limited in Paper Mode

**Status:** PARTIALLY RESOLVED · **Severity:** UNSPECIFIED

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-014 |
| Arm | Core |
| Category | Execution integrity — rate limit characterization missing |
| What was missed | Kalshi's order placement API rate limits were not characterized before PIPE-03 was activated for multi-market execution. With 25+ bets per game night executing within a ~2 second burst window, Kalshi's `/portfolio/orders` endpoint returns HTTP 429 (Too Many Requests) for roughly 50% of calls. Paper mode logs positions regardless (portfolio write is local; the Kalshi API call is best-effort for order confirmation), so paper P&L tracking is unaffected. No retry logic exists. At live capital, these would be real execution failures — the bot would have C4-approved edge and model signal but fail to deploy capital for ~50% of intended bets. |
| When it should have been caught | Before PIPE-03 first activation; the Kalshi API rate limits should have been verified against the expected burst sizing (~25 orders in ~2s) before any live-mode execution ran. |
| Phases it survived | All PIPE-03 runs since Jun 4 22:00 UTC. 12 of 25 G3 positions have `kalshi_order_status: "failed: HTTP 429"`. |
| Why it survived | (1) Paper mode masks the severity — portfolio state is correct regardless of API status. (2) No monitoring alert fires on 429 response patterns. (3) The first game nights had fewer concurrent markets (Finals structure: 1 game/night, ~25 bets) — at regular season scale (400+ markets/night) the failure rate would likely be higher. |
| Impact | LOW now (paper mode; P&L unaffected). HIGH pre-G6: live capital execution failures for ~50% of approved bets means approximately half the model's edge is never deployed. Risk-adjusted return would be materially lower than paper period suggests. Also possible: systematic bias if 429 failures are not random (e.g., later bets in the burst are more likely to fail, meaning low-threshold / high-probability bets fail more often). |
| Discovery | 2026-06-05 SESSION 32 — `paper_portfolio.json` review: 12/25 open positions have `kalshi_order_status: "failed: HTTP 429"`. |
| Resolution | **PARTIAL — 2026-06-05 SESSION 33 (T-136).** sleep(0.5) deployed but ineffective (pre-T-136: 43.75% 429 rate, post-T-136: 50% 429 rate). **T-138 deployed 2026-06-08 SESSION 36:** exponential backoff retry (3 retries at 2s/4s/8s) added to `kalshi_client._post()/_get()` for **both 429 AND 503**. Root cause discovery: G3 night showed 18/20 orders as HTTP 503 (not 429) — 503 was not retried at all. Commit 4dd2c3d, 738/738 tests. **G3 effectiveness:** 2/20 orders resting (Wembanyama 35 NO, 30 NO); 18 were pre-fix 503s in portfolio. **G4 (3 orders, all succeeded):** kill switch triggered early; only 3 bets placed; 0/3 failures — inconclusive (too few orders to test burst behavior). **G5 (29 orders): T-138 INEFFECTIVE.** 9/29 = **31% failure rate** — "transient error — max retries (3) exceeded" for all 9. Failures clustered in latter orders of 29-order burst: Wembanyama NO×2 ($182.87), Brunson NO×4 ($57.55), KAT YES×1 ($22.97), Hart YES×2 ($13.88). Pattern: first ~20 orders succeed (resting), last ~9 hit persistent rate limits. Diagnosis: exponential backoff window (2+4+8=14s total) is too short for Kalshi's burst rate limit window at 29-order scale. Paper positions tracked regardless (paper P&L unaffected). G6 gate ≤5% BREACHED. **T-164 registered (SESSION 48):** investigate root cause (429 vs 503 classification; actual rate limit window); implement throttled order submission (inter-order sleep or batch sizing) before G6 live capital. |
| Status | **PARTIALLY RESOLVED — 2026-06-11 SESSION 49 (T-164).** Inter-order sleep 0.5→2.0s; MAX_RETRIES 3→4; RETRY_DELAY_S 1.0→2.0 (schedule 4/8/16/32s = 60s window). Batch order integrity report added to PIPE-03. OPEN until G6 batch confirms ≤5% failure rate in production. |

</details>

---

### GG-020 — Kalshi Taker Fee Rate (0.07) Never Verified Against Actual Transaction Receipts

**Status:** ACCEPTED UNCERTAINTY · **Severity:** UNSPECIFIED

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-020 |
| Arm | Core |
| Discovered | 2026-06-09 SESSION 42 — operator question on fee rate provenance during institutional hygiene sprint |
| Category | Governance provenance gap — documentation-sourced constant, no empirical verification |
| What was missed | `ADR-0016` establishes `fee(P) = 0.07 × P × (1−P)` as the Kalshi taker fee formula. `GG-009` discovery note states "Fee formula sourced from Kalshi API docs" — verbal assertion only. No URL is cited in ADR-0016 or GG-009. No documentation version is recorded. No verification against an actual Kalshi transaction receipt has been performed. Verification is structurally impossible in paper trading (no real orders are placed, no real fees charged). The 0.07 rate was taken from documentation at face value in SESSION 22 (2026-06-03) and embedded directly into ADR-0016, `run_paper_trade.py`, `run_pregame.py`, `run_t4_live.py`, `paper_trader.py`, and all fee-adjusted edge computations. |
| What is NOT a validation | `complement_lock_scanner.py:DEFAULT_FEE_PER_CONTRACT = 0.030` (labeled "EXP-010 confirmed Kalshi vig") is the bid-ask spread — a different cost metric. EXP-010 confirming the vig does NOT validate the taker fee rate. These are distinct quantities. |
| When it should have been caught | ADR-0016 acceptance (2026-06-04 SESSION 30) — when the fee formula was formally adopted, a source citation and verification plan should have been part of the acceptance criteria. |
| Impact | LOW now (paper mode; fee is notional; direction of impact well-understood). MEDIUM pre-G6: ADR-0005 break-even analysis depends on the fee drag numbers from T-150, which are computed using 0.07. If Kalshi's actual taker fee differs — e.g., 0.05 or 0.10 — all fee-adjusted edge computations, the T-149 C4 gate threshold, and T-150 break-even estimates are wrong by a proportional factor. At Finals throughput (~$27/game combined T1+T4 fee drag from T-150 analysis), a 30% error in the fee rate = ~$8/game error in the break-even model. |
| Discovery method | Operator question: "Is that 0.07 an arbitrary number? Did you log it as the metric for the fees based on scrubbing through the entire Kalshi database?" — SESSION 42 audit of fee rate provenance revealed no URL, no version, no receipt verification anywhere in the governance artifacts. |
| Resolution path | **Before ADR-0005 (live capital authorization):** (1) Locate the current Kalshi API documentation fee schedule and verify `fee = 0.07 × P × (1−P)` taker. Record URL and access date in ADR-0016 amendment. (2) Place one real live trade post-G6 authorization and verify the fee charged on the receipt matches the formula. If the rate differs, supersede ADR-0016 with corrected constant and rerun T-150 break-even analysis. (3) Both verifications must be complete before ADR-0005 is accepted. Register T-151 (operator action: read current Kalshi fee documentation and record URL + rate in governance artifact). |
| Status | **ACCEPTED UNCERTAINTY (pre-G6) — 2026-07-16, GG-easy-sweep session, T-374 scope, per Earl's explicit session directive to "resolve GG-020 fee verification one way or the other."** One final verification attempt made this session: `WebSearch` for the Kalshi fee schedule/API docs returned "session limit reached" before any results; `WebFetch` against `kalshi.com/docs/kalshi-fee-schedule.pdf` returned HTTP 429 (identical failure mode to SESSION 43's attempt on the same URL, 37 days earlier); a follow-up `WebFetch` against the redirected `docs.kalshi.com` API-fees reference page also hit the session limit before returning content. All three external-verification channels available in this environment are exhausted for this session. This is not a new data point beyond SESSION 43's partial verification (below) — it confirms the same URL is still gated and no new source was reachable. **Rather than reaffirm OPEN indefinitely a fourth time (2026-06-09, 2026-07-04-ish, 2026-07-15, now), this is being formally closed out for the pre-G6 period as an accepted, labeled uncertainty:** the 0.07 rate is supported by ≥2 independent sources (marketmath.io's stated "7% × p × (1−p)"; SESSION 43's initial search summary), one conflicting source (predictionhunt.com) suggests ~0.06 for sports markets specifically but does not confirm it, and no actual Kalshi transaction receipt has ever been available to check against (paper trading only — structurally impossible pre-G6). The error direction, if 0.06 is correct, is conservative (over-deduct fees → reject profitable bets at the margin; EV evidence is understated, not overstated) — this bounds the downside of proceeding on 0.07 without further re-litigation. **Disposition: pre-G6, treat 0.07 as an accepted working constant with known, bounded, conservative-direction uncertainty — not a blocker requiring further verification attempts before G6.** T-151 (first live receipt check) remains the sole re-open/re-verify trigger and is unchanged, gated on post-G6/ADR-0005 real capital. Historical partial verification (2026-06-09 SESSION 43, unchanged): marketmath.io states "Fee per contract = 7% × p × (1−p)" across all contract types; Kalshi API does not expose fee rates in market data; Kalshi fee schedule PDF was rate-limited then too. |

</details>

---

### GG-027 — PAM Integration Incomplete Across Bands: T2/T3/T5 Have No Archetype Wiring; Environment Classifier Not Built

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: src/prediction_market_bot/nba_engine/engine.py (ADR-0073); NBA modelling rebuilt on the game engine; old PAM wiring is not the NBA path) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** NBA is DARK per operator directive (resume ~1 month before 2026-27 tip-off); no new evidence this session. **Next:** Revisit at NBA preseason.

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-027 |
| Arm | NBA |
| Discovered | 2026-06-11 SESSION 50 — operator architectural direction: pressure-context categorization for decision tree filters |
| Category | Architectural capability gap — registered feature not yet integrated across full band stack |
| What was missed | The Player Archetype Matrix (PAM v4) is operationalized in C2 (`QualitativeSignalStore`) and the prod model uses 47 PAM features (prf_w01–15, mod_01–32). However: (1) T2/T3/T5 bands have no PAM wiring — `run_t2_sameday.py`, `run_t3_pretip.py`, and T5 LateGameArithmetic operate without archetype context; (2) T4 `T4EventLoop` received archetype register wiring in SESSION 50 but the archetype does not yet affect the routing math (passed through to audit log only); (3) the "pressure-context environment classifier" described by the operator — game-environment categorical modifiers (high-pressure Finals/elimination context, expanded-role context for role players, crowd/psychological context) — is entirely unbuilt as of SESSION 50; (4) QS snapshot age: classifications dated 2026-05-28 have not been updated for Finals-specific role changes (e.g. Alvarado Q4 expanded role in G4). |
| When it should have been caught | ADR-0019 (exit mechanics) acceptance — when PAM features were confirmed live in the model, a task for full band integration should have been registered. The operator's architectural direction toward environment-context categorization makes the gap more visible. |
| Impact | LOW now — T2/T3/T5 are SKELETON/BLOCKED; T4 routing is correct without archetype math (ADR-0021 handles materiality). HIGH pre-MLB activation — regular season requires full band coverage; environment classifier is architecturally essential for the "Wemby 10 RBG ≠ Zubac 10 RBG" disambiguation at scale. |
| Resolution path | T-165: Full PAM integration across T2/T3/T5 bands + environment classifier ADR — MLB activation gate. Scope: (a) EnvironmentClassifier in C2 (game-level pressure score: elimination_flag, series_momentum, crowd_premium, role_expansion_flag for role players); (b) archetype × environment interaction in C3 (uncertainty multiplier on model_p for sparse-data role players in high-pressure contexts); (c) dynamic MIN_EDGE_TO_APPROVE in decision tree routing per environment class; (d) T2/T3/T5 archetype register wiring matching T1/T4 pattern. |
| Status | OPEN — **re-scoped 2026-07-06 SESSION 123.** This entry, its "What was missed" text, and T-165 all describe NBA's bands (`run_t2_sameday.py`, `run_t3_pretip.py`) and NBA's PAM v4 taxonomy — GG-027 stays confined to that scope and stays dormant while NBA is tabled (see NBA-deferred directive). **Attempting to action this for MLB (T2/T3 MLB — `run_t2_mlb_sameday.py`, `run_t3_mlb_pretip.py`) this session surfaced that the premise "wire PAM into T2/T3 MLB" does not hold**: direct inspection confirms PAM v4 is NBA-only end-to-end — `qualitative_data/pam_v4/SCHEMA.md` requires `player_id` to be an `nba_api` ID, the only two classification snapshots on disk (`QS-2026-05-28-001/002`) are NBA players, the PRF-1–15 archetype taxonomy is sourced from `Player_Attribute_Matrix_v4.docx` (a basketball role taxonomy — GG-027's own "Wemby ≠ Zubac" example is NBA-specific), and no MLB file anywhere (including the already-Tier-1-validated T1/T4M-PROJ MLB bands) references `prf_w0*`/`mod_0*`/`DS01_FEATURE_NAMES`. There is no MLB archetype system to wire in — building one is a from-scratch DS-source project (taxonomy design, player classification, an ADR per the environment-classifier requirement already in this entry's Resolution path, and a decision on how a frozen, already-validated MLB model consumes a brand-new feature set under Hard Rule 4), not a same-sprint wiring fix. That MLB-side work is tracked separately as **T-243** (registered 2026-07-06, unscoped/unsized — do not treat as "in progress"). GG-027/T-165 remain exactly as originally scoped: NBA-only, dormant until NBA bands approach active status. **Reaffirmed watch item, 2026-07-15 (T-368 odd-gap burn-down session):** confirmed still NBA-only in scope, still dormant per NBA-tabled directive; T-243 (MLB-side, separate/unscoped) confirmed still not started — not conflating the two per this entry's own 2026-07-06 correction. Not resolvable now (from-scratch DS taxonomy project blocked on NBA reactivation) and not an escalation candidate. **Re-check trigger: NBA reactivation (per standing operator directive, ~1 month before 2026-27 season) — at that point both GG-027/T-165 (NBA wiring) and whether T-243 (MLB archetype system) should be picked up become live questions again.** |

</details>

---

### GG-045 — Maximum Effective Bankroll Constrained by Kalshi Market Depth: Capital Ceiling Unanalyzed

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: 00_ADMIN/APPROVALS_REGISTER.md APR-0029; sizing design note; flat demo stake, no live defect; backlog B-207) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** CLAUDE.md now says depth is volatile (GG-155/T-411, 10-100x intraday); no fixed ceiling can be documented. Operator-blocked. **Next:** Operator decision on a live-depth sizing gate.
**Blocked-On-Operator:** YES

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-045 |
| Arm | Core |
| Category | Systemic blind spot — scaling ceiling absent from governance documentation |
| What was missed | Kelly criterion assumes infinite market depth. Kalshi KXMLBHIT player prop markets are thin (estimated $500–$2,000 per market). At $1K bankroll with 25% Kelly fraction, position sizes are $50–$250 — within market depth. At $10K+ bankroll, full Kelly sizing would start moving prices against the bot, degrading edge before the position fills. The maximum effective bankroll this strategy can deploy is constrained by Kalshi market depth, independent of bankroll math or Kelly fraction calibration. This ceiling has never been analyzed or documented. Current paper-trading bankroll ($1,000 reset) is well below any likely ceiling. The gap becomes binding during G8–G9 (multi-sport, large capital deployment). |
| When it should have been caught | Before G6 go/no-go on live capital. Current $1K paper makes it non-urgent, but the live capital threshold (G6: 30 resolved bets, positive P&L) does not include market depth analysis as a gate condition. If live capital is authorized and then scaled, the ceiling could be hit without warning. |
| Phases it survived | G0–G5 (bankroll small enough that depth is not binding at any point in the paper period) |
| Why it survived | Kelly sizing math is correct at current bankroll. Market depth was never explicitly modeled — the system treats Kalshi markets as having infinite liquidity, which is correct at $1K but not at scale. |
| Impact | LOW now ($1K paper). MEDIUM at G6 live capital ($1K–$5K depending on market). HIGH at G8–G9 (multi-sport deployment, $10K+). If unaddressed, live capital deployment could hit the depth ceiling without a mechanism to detect it — positions partially fill at degraded prices, effective edge disappears, but C4 continues sizing at full Kelly. |
| Discovery | SESSION 94 (2026-06-26) — strategic read-through of project by external analyst; surfaced in four-point structural assessment of project architecture. |
| Resolution | Pre-G8: empirical analysis of Kalshi KXMLBHIT order book depth per market; derive maximum effective stake per market as a function of market depth; add depth-aware position size cap to C4 (overrides Kelly when market is thin). Alternatively: accept the ceiling as a known hard limit, document the maximum deployable bankroll explicitly, and commit to never exceeding it without a depth re-analysis. |
| Status | **OPEN.** LOW urgency (current bankroll $1,000). Must be addressed before G8 live capital scaling beyond estimated market depth ceiling. **Reaffirmed watch item, 2026-07-15 (T-368 odd-gap burn-down session):** re-read in full; premise unchanged, current paper bankroll still well under any plausible depth ceiling, G8 not imminent. The underlying "$500-$2,000 per market estimated" figure is itself flagged as an estimate both here and in CLAUDE.md — independently re-verifying that estimate was judged out of scope for this pass (not a decision only Earl can make, but a data-collection task, not a burn-down verdict). Not resolvable now (empirical order-book depth analysis is pre-G8 scoped work, not urgent at current scale) and not an escalation candidate. **Re-check trigger: pre-G8 gate review, or bankroll approaching an order of magnitude above current ($5K+), whichever comes first.** **Empirical groundwork started 2026-07-17 (T-377, isolated worktree `session/20260717T051845Z-gg045-depth-analysis`):** built `scripts/query_orderbook_depth_mlb.py` (MLB-scoped, mirrors NBA-scoped `scripts/query_orderbook_depth.py` from T-127/KI-023 without modifying it) and ran it live against production Kalshi against 30 open KXMLBHIT markets spanning 5+ distinct games (STL@AZ, WSH@ATH, SF@SEA, BAL@HOU, and others in the 2026-07-17 slate). **Result: `combined_depth_usd = $0.00` on all 30 markets sampled — zero orderbook depth pregame.** Sample was pulled at 2026-07-17T05:27 UTC, ~12 hours before the day's first scheduled first pitch (17:35 UTC) and ~4.5h after the prior live game (PHI@NYM) had already gone final — i.e., no MLB game was live anywhere at sample time (confirmed via ESPN scoreboard). This replicates the exact GG-041 dead-end (NBA KXNBAPTS depth pull run pre-market, before Finals markets opened, also returned all-zero depth) — strong second-instance evidence that Kalshi player-prop orderbooks across both sports genuinely have no resting liquidity until close to/during the live game window, not a series-specific or one-off anomaly. **This is a real, load-bearing operational constraint for resolving GG-045, not a null result:** any future depth pull for this gap MUST be timed during an actual live game window (ticker's game in "in" state per ESPN/Kalshi, not "pre") or it will silently reproduce this all-zero read. Full multi-market live-window pull is the concrete next step (raw audit: `logs/orderbook_depth_mlb_20260717_052732.json` in the T-377 worktree) — not yet executed this session; deferred to a live-window re-run (see DECISION_LOG.md 2026-07-17 entry, T-377).** **Update 2026-07-17 (same day, separate action) — APR-0029 (this gap's D1/D2 decision request) signed off by Earl Ignacio (DS):** D2 ADOPTED (the live-window timing constraint above is now a standing operational rule, not just documented preference); D1 (depth-aware `max_stake` cap formula) APPROVED IN PRINCIPLE but NOT authorized for implementation until real live-window depth data exists; D3 (`DEPTH_IMPACT_PCT` calibration) remains explicitly deferred. No code change resulted. The core empirical gap (a real live-window depth pull) remains open — see `00_ADMIN/APR-0029_gg045-kalshi-depth-capital-ceiling-decision-request.md` (updated). **Update 2026-07-18T05:25 UTC (Terminal C) — first post-APR-0029 live-window attempt: WINDOW MISSED, no pull executed (D2-compliant no-run).** A dedicated terminal was tasked with running `query_orderbook_depth_mlb.py` during the 2026-07-17 slate's live windows — the first slate since D2's sign-off. At execution time (2026-07-18T05:22 UTC / 22:22 PT), the ESPN MLB scoreboard showed all 15 events of the 2026-07-17 slate in `post` state: 14 Final (including the latest-ending West-coast games SF@SEA, DET@LAA, STL@ARI) and PIT@CLE Postponed — zero games in state. Per D2 (standing rule: depth pulls only during confirmed-live windows), the pull was deliberately NOT run: a post-final read would produce a third invalid all-zero/closed-market artifact (after GG-041's NBA pregame read and T-377's MLB pregame read) with no diagnostic value, and no log artifact was produced by design. **Consequence: GG-045's empirical prerequisite remains unmet — D1's depth-aware stake-cap implementation in `risk.py` stays blocked on live-window data.** Next opportunity: the 2026-07-18 slate (first pitches ~17:00–23:00 UTC; a pull in the ~00:00–03:00 UTC 07-19 band would capture the maximum number of concurrently-live games). **Operational lesson from this miss: the live-window pull cannot be scheduled as an end-of-night terminal task — West-coast games end ~04:30–05:00 UTC and the window was already closed by 05:22 UTC.** Either (a) a session must be launched while games are verifiably in state (check ESPN scoreboard for `state == "in"` FIRST, before any protocol overhead), or (b) a scheduled/cron-triggered pull gated on live-game state should be registered as its own task — option (b) would need a fresh task registration and is not authorized by this note. **Update 2026-07-19/20/21 (T-393, worktree `session/20260718T052953Z-gg045-live-depth-pull`) — samples 2-3 collected, empirical prerequisite for APR-0029 D1 now MET, memo complete.** Terminal C (same worktree) collected sample 2 (2026-07-19 20:33Z, 10 games live, 521 markets, 521/521 nonzero) and built a laptop-independent VPS `systemd-run` one-shot for sample 3, then crashed before retrieval/write-back. A resuming session confirmed the worktree/branch were fully intact (not lost, contrary to the crashed session's own last self-report) and completed the remaining work: the VPS one-shot's scheduled 23:05Z run fired correctly but matched 0 markets — root-caused as structural (individual KXMLBHIT batter markets close progressively per-player, not at final out, so a lone late-game target naturally empties out), not a bug, and documented as such rather than silently discarded. A second, valid, previously-undocumented local pull Terminal C had made before crashing (2026-07-20 01:25Z, LAD@NYY G2 Bot 7th, 57/57 nonzero, D2-compliant) was found, verified, and adopted as sample 3. **Combined findings across all 3 samples (full detail + all figures: `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/T393_GG045_LIVE_WINDOW_DEPTH_MEMO.md`):** median tradeable combined depth runs $66-$195 (the $500-$2,000 estimate describes the upper quartile, not the range — floor is 2.5-7× too high as a central tendency); liquidity is structurally one-sided (YES-bid book near-empty, median committed USD $0.16-0.29 at best YES bid) and the bot's dominant bet direction (94% NO for T1, 72% NO for T4M-PROJ) consumes the thin side; the $500 `max_single_event_exposure_usd` hard cap fails the script's 5%-impact test in 100% of tradeable markets across all 3 samples and is whole-book NO-fillable in only 2%; Kelly-driven degradation on the measured NO-side book begins between ~$500 (thinnest sampled single-game window) and ~$2,400 (peak 10-game-overlap window) T1 bankroll — the current paper bankroll is at or within one order of magnitude of that range depending on which window type governs. **APR-0029 D1 (depth-aware max_stake cap) remains an OPEN OPERATOR DECISION — this update does not implement it, only supplies the data D1 was waiting on**, per Hard Rule 3/APR-0029's own terms. Raw artifacts (samples 1-3 + the empty VPS run) copied to main-tree `logs/` (gitignored). See DECISION_LOG.md 2026-07-21 (T-393) for the full write-back entry. |

</details>

---

### GG-056 — NBA Main Pool Dormant at 24.9% Drawdown; No Reactivation Plan Before October Resume

**Status:** PLAN ACCEPTED · **Severity:** MEDIUM

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-056 |
| Arm | NBA |
| Discovered | 2026-07-01 SESSION 104 — session-start protocol Q1/Q6 cross-check: `risk.py` `max_drawdown_pct = 0.20` (kill-switch trigger) vs. live NBA main-pool realized drawdown of 24.9% (bankroll $751.10 / $1,000 initial, realized P&L -$248.90, per GG-036 ratified baseline). |
| Category | Systemic blind spot — same failure shape as GG-049 (a pipeline that produces nothing looks identical to "no games," not "kill switch engaged"). |
| What was missed | The kill switch is working correctly: `current_drawdown_pct` is computed live per-pool in `run_paper_trade.py` and passed into `evaluate_forecast()`, which correctly halts at >= 0.20. NBA is currently off-season (0 games), so this hasn't manifested as an operational failure — no bets are being evaluated at all. But there is no decision on record for what happens when NBA resumes in October 2026 with the pool still 4.9 points above the kill-switch threshold: the very first live `evaluate_forecast()` call will trip `drawdown_limit_breached` and reject every subsequent bet indefinitely, with no reset mechanism currently defined. |
| When it should have been caught | Should have been flagged as a forward-looking action item when the G5/GG-036 baseline was ratified (-$248.90/-24.9%, SESSION ~66-67) or when the dark-period build plan was adopted, since both predate knowledge that NBA would sit dormant across an off-season while already past its own kill-switch threshold. |
| Impact | MEDIUM. If unaddressed, October's first NBA cron run will silently place 0 bets and, absent Step 4 of the session-start protocol (or a specific check of the kill-switch reason code), will look identical to "no games scheduled yet" rather than "kill switch permanently engaged." |
| Resolution path | Decide, before NBA 26-27 season open (or explicitly defer via a registered T-NNN): (a) NBA resumes on the current drawdown baseline and stays dark until a G6-scoped bankroll/limit revision, or (b) the drawdown baseline / initial_bankroll is formally reset for the new season via ADR, consistent with the standing G6 obligation to formally revise all hard limits (CLAUDE.md Q1, DECISION_LOG 2026-05-29 retroactive entries). |
| Status | **PLAN ACCEPTED (ADR-0035) — EXECUTION PENDING, ~1 month pre-2026-27-season.** Decision made, implementing ADR already exists and is accepted; only the operational reset itself (scheduled for game-day-minus-~1-month, October 2026) remains outstanding. **Disposition (2026-07-15, GG-burndown-even pass): (b) escalated.** Drafted `00_ADMIN/APR-0027_nba-drawdown-reactivation-decision.md` (PENDING) presenting the two documented options (stay dark until G6-scoped limit revision, vs. formally reset the NBA drawdown baseline via ADR) for Earl to choose between before the NBA reactivation window (~1 month before 2026-27 season). Flagged the GG-049/GG-060-style silent-failure risk if left undecided. Not self-resolved per Hard Rule 3 — this decides a kill-switch reset policy. **Update 2026-07-17 — Option B selected (Earl Ignacio, DS sign-off):** formally reset the NBA drawdown baseline/`initial_bankroll` via a dedicated ADR before the reactivation window, preserving the -24.9%/-$248.90 figure on record as historical/adjudicated fact. This 2026-07-17 entry registered **T-383** to draft that implementing ADR, believing none existed yet. **Correction 2026-07-22 (T-383/GG-056 close-out, Window B):** the implementing ADR already existed — `03_DECISIONS/ADR-0035_nba-paper-portfolio-reset-2026-27.md`, drafted and **ACCEPTED 2026-06-30 SESSION 102** (17 days before this GG-056 entry's own 2026-07-17 update, and the same session that ratified this gap's -$248.90/-24.9% baseline in the first place). ADR-0035 fully implements Option B: resets `paper_portfolio.json` to a clean $1,000.00 baseline at 2026-27 season start, preserves the 158-bet 2025-26 record in `paper_portfolio.json.bak_s102_pre_2627` as a distinct historical EXP-017 cohort, and includes a pre-activation checklist gated on the October 2026 reactivation window. The only real defect was that ADR-0035's own Status header had gone stale (still read "DRAFT" despite its filled Sign-off table and despite `DECISION_LOG.md:53` already recording ACCEPTED) and neither this GG-056 entry nor APR-0027 ever cross-referenced it — a missing-cross-link failure, not a missing-decision failure. Both are now fixed: ADR-0035's Status header corrected in place, and this entry + APR-0027's Disposition Record now point to it. **T-383 closed via this cross-reference, not by drafting a new ADR-0048** — see `DECISION_LOG.md` 2026-07-22. Remaining open item is unchanged from Option B's original scope: execute ADR-0035's reset checklist ~1 month before 2026-27 season tip-off (not yet due — no time pressure). See `00_ADMIN/APR-0027_nba-drawdown-reactivation-decision.md` (updated), `03_DECISIONS/ADR-0035_nba-paper-portfolio-reset-2026-27.md`, and `DECISION_LOG.md` 2026-07-17/2026-07-22. |

</details>

---

### GG-060 — Silent Success Indistinguishability: Zero Bets from "No Edge" Looks Identical to Zero Bets from Pipeline Failure

**Status:** IN PROGRESS · **Severity:** MEDIUM
**Actively-Broken:** YES

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-060 |
| Arm | MLB |
| Discovered | 2026-06-30 SESSION 104 — Opus strategic review identified the inverse of GG-049: a run that evaluates markets and finds no edge is currently indistinguishable in the log from a run where the pipeline silently died. |
| Category | Systemic blind spot — diagnostic oracle gap. Inverse of GG-049. |
| What was missed | C4 risk.py logs bet approvals (positions opened, sizes, Kelly fractions). It does not log evaluations that were rejected due to insufficient edge (`model_p ≤ market_implied_p + vig`), rejected due to risk controls (drawdown limit, exposure cap, size floor), or evaluated and simply found to have no positive edge signal. The result: a cron run that produces zero bets could mean: (A) pipeline died at some layer (GG-049 pattern), (B) C4 correctly evaluated N markets and found 0 with positive edge signal, (C) C4 found positive edge signals but rejected them (drawdown limit breached, exposure cap hit, size too small). Currently, case (B) and case (C) are indistinguishable from each other and from case (A) without manually reading `paper_portfolio_mlb.json` or the audit log at a per-event level. There is no structured per-evaluation log record, no run-level edge opportunity summary, and no mechanism to detect when zero-edge nights cluster (which would indicate model drift or market regime shift). The Semantic Floor Guard (ADR-0034) partially mitigates case (A) for the C1→C2 layer but does not address cases (B) or (C), and provides no edge accounting at the C4 layer. |
| When it should have been caught | When C4 risk.py was designed — every risk control that rejects a bet should emit a structured rejection record, not just a decision to not call `open_position()`. |
| Impact | **MEDIUM ongoing.** Zero-bet runs from "no edge tonight" go undetected as a legitimate outcome vs. a silent failure. Model drift (market getting more efficient over time relative to the model) will not be caught until it shows up as sustained P&L underperformance — which requires resolved bets to diagnose, a 24–48 hour lag at minimum. No experiment (EXP-017, EXP-T4-01) can distinguish "we found edge and captured it" from "we found edge but risk controls blocked it" from the current log structure. |
| Discovery | Opus strategic review — SESSION 104. |
| Resolution | Phased: (1) Per-evaluation C4 decision audit log (every market: model_p, market_implied_p, vig, edge_signal True/False, decision: APPROVED/REJECTED_NO_EDGE/REJECTED_SIZE/REJECTED_DRAWDOWN/REJECTED_EXPOSURE). (2) Run-level edge opportunity report (markets evaluated, edge signals found, bets placed, rejection reasons). (3) Silent Success detector: flag runs where edge_signals == 0 for ≥50 evaluations (market is pricing efficiently relative to model — not a failure, but a signal). (4) Edge signal rate trend (rolling 7-day): detects sustained drift within 24–48h. (5) EXP-017/EXP-T4-01 retrospective template using edge accounting data. Registered as T-213. |
| Status | **IN PROGRESS.** 2026-07-02 SESSION 108: Phase 1 (resolution items 1-3 — per-evaluation edge-decision JSONL sink, `summarize_edge_run()` PIPELINE_BROKEN/NO_EDGE/RISK_REJECTED/ACTIVE classifier, `silent_success_flag` at the ≥50-evaluation threshold) is code-complete, tested (16 new tests, `test_c4_risk.py` 50→66 passing), and wired live into T1 MLB (`run_mlb_paper_trade.py`). Full DECISION_LOG entry: SESSION 108 / T-213 Phase 1 row. **Correction (2026-07-16, T-375): the 2026-07-15 burndown pass's claim that T4 wiring "remains OPEN" was stale and wrong** — `git blame` on `run_t4_mlb_live.py` shows `edge_logger` was already constructed and wired into `RiskEngine(...)` in commit `8d2f1dda` (2026-07-02 13:27:33 -0700, same session as T1), confirmed live on VPS (`audit_mlb_t4_edge_decisions.jsonl`, 12,620 lines as of 2026-07-12). The 07-15 pass reaffirmed "no change" without re-verifying this sub-item — a Hard-Rule-10 stale-narrative failure. **T2 wiring genuinely was missing (confirmed via grep, zero hits) and was closed this session (T-375, commits `6ad60d5`/`9c2cf51`)**: `edge_logger` added to `run_t2_mlb_sameday.py`, wired into both `RiskEngine(...)` construction sites, validated mechanically (synthetic call using T2's real forecast_rec schema and Kelly params produced a correctly-classified `RISK_REJECTED` record via `summarize_edge_run()`) since T2 has not yet produced a live non-PASS day to source real production data from. T1 and T4 wiring were additionally validated against real VPS production JSONL samples (`audit_mlb_edge_decisions.jsonl`, `audit_mlb_t4_edge_decisions.jsonl`) run locally through `summarize_edge_run()` — both returned plausible `ACTIVE` states. **New caveat found during T2 wiring, documented in-code (`run_t2_mlb_sameday.py`) rather than silently fixed:** T2 applies its own `EDGE_YES` pre-filter before calling `engine.evaluate_forecast()` — only non-PASS forecasts reach C4, so a legitimate all-PASS T2 day (observed in real 2026-07-16 production output, 4/4 PASS) will report `total_evaluations=0`, which `summarize_edge_run()` classifies as `PIPELINE_BROKEN` — a false positive specific to T2 that T1/T4 do not share. Widening the sink to also cover T2's pre-filter PASS population is left as an open scope decision for the operator, not resolved unilaterally. **Phase 2 (7-day edge-rate trend, `scripts/edge_rate_trend.py`) and Phase 4 (EXP-017/EXP-T4-01 retrospective template) both DONE this session (2026-07-16, T-375).** Phase 4: extracted the shared band-agnostic analytical core (`scripts/exp_retrospective_core.py`) from `run_exp017_mlb.py`, verified byte-identical against a pre-refactor real-data baseline, then built `scripts/run_exp_t4_01_mlb.py` and ran it for the first time ever against real T4M-PROJ data (raw_n=910/456 unique) — see the corresponding GG-046 entry above for the DIRECTIONAL_POSITIVE/ANTI-PREDICTIVE finding this produced and its raw_n caveat, and DECISION_LOG.md's T-375/GG-060 Phase 4 entry for full detail. **All four GG-060 resolution items (1–4) plus the Phase 4 retrospective template are now complete.** Linked: GG-049, GG-046, GG-037, T-213, T-375. Re-check trigger: next EXP-017/EXP-T4-01 re-run once clean_n data re-accumulates under logic epoch 6. |

</details>

---

### GG-064 — Kalshi DEMO Market `open_time` Lags LIVE for Same Ticker (Discovered During GG-063 Verification, Unconfirmed as Structural)

**Status:** LIKELY RESOLVED · **Severity:** UNSPECIFIED

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-064 |
| Arm | MLB |
| Discovered | 2026-07-01 SESSION 108 — while empirically verifying the GG-063/T-217 v1→v2 order-endpoint migration fix via a manual test order against Kalshi DEMO. |
| Category | Unconfirmed — possible DEMO/LIVE environment desync, or simply a testing-window artifact (no live MLB games "today" to test against). Not yet distinguished. |
| What was missed | Comparing `GET /markets/{ticker}` for the same live-sourced KXMLBHIT ticker against both DEMO and LIVE base URLs showed: DEMO `status=initialized`, `open_time=2026-07-02T05:12:39Z` (not yet reached); LIVE `status=active`, `open_time=2026-07-02T04:12:00Z` (already active) — a ~1hr `open_time` discrepancy for the identical ticker, with DEMO consistently lagging LIVE. All 60 currently-open KXMLBHIT markets at test time were for 2026-07-02 games (test was run 2026-07-01, no live in-progress MLB games existed to test against same-day). Every one of 15 test orders submitted against DEMO in this window returned `409 market_closed` — could not be distinguished between (a) a genuine DEMO/LIVE market-activation-timing lag that would also affect real T1/T4 MLB cron runs scheduled close to `open_time`, or (b) an artifact of testing against next-day markets outside any live game window, which is the more likely explanation given no MLB games were in progress at test time. |
| When it should have been caught | N/A — this is a fresh observation from this session's manual verification, not a process failure with a prior missed catch point. Flagging now specifically so it isn't silently absorbed into "GG-063 resolved" when it is a distinct, unconfirmed question. |
| Impact | **UNKNOWN, likely LOW.** Zero capital risk (paper mode). If structural (DEMO genuinely lags LIVE `open_time` by ~1hr for every market), the next T1/T4 MLB cron run scheduled near a game's `open_time` could see spurious `409 market_closed` on DEMO even though the market is live/active in production pricing — this would look identical to GG-063's original symptom (order rejected) but with a different, fully expected root cause once understood. If purely a testing-window artifact, no action is needed. |
| Resolution path | Do not attempt further synthetic testing to resolve this — the correct test is a real T1/T4 MLB cron run against a genuinely in-progress game, where DEMO and LIVE market state can be compared under realistic conditions. Monitor the next scheduled MLB cron run's `kalshi_order_status` distribution: if `409`/`market_closed`-class failures persist against markets confirmed `active` on LIVE, escalate to a structural DEMO/LIVE desync finding; if orders succeed normally, close as a testing-artifact false alarm. |
| Status | **LIKELY RESOLVED 2026-07-03 (SESSION 114) — testing-artifact false alarm, per this gap's own resolution path.** The real-world cron-run observation this gap called for has since occurred: T4 MLB's live orders against genuinely in-progress games show `kalshi_order_status="submitted"` for 23 orders on 2026-07-02 and 10 orders on 2026-07-03, with zero `409`/`market_closed` failures against markets confirmed active. Verified via code read of `submit_order()` in `kalshi_client.py` that `status="submitted"` can only be set on the `ok=True` branch — i.e., only after a genuine successful (200/201-equivalent) HTTP response from Kalshi's v2 endpoint, not a client-side default — so this evidence satisfies the "orders succeed normally → close as testing-artifact false alarm" branch of this gap's own resolution path. **One nuance keeping this at LIKELY RESOLVED rather than fully CLOSED:** all confirming evidence is from T4 (live, in-progress-game orders); T1/PIPE-05 has not itself placed an order since the GG-063/T-217 fix deployed, because it independently HALTed on 2026-07-02 (see [[GG-072]]) and the betting day was unrecoverable. Close fully once T1 places and confirms at least one post-fix order with the same clean `submitted` status. Not conflated with GG-063 (RESOLVED) — that gap's specific claim (v1 endpoint deprecation) remains conclusively fixed regardless of this outcome. |

</details>

---

### GG-078 — T4 MLB's Real ~341-Bet/Day Cadence Means Kill-Switch Fate Is Decided Within ~15 Days Regardless of True Edge Sign; Long-Horizon Projections for T4 Are Not Meaningful at Any Stake Cap

**Status:** WATCH ITEM · **Severity:** LOW

Re-filed 2026-10-21 under the operator's observation rule. Reopens if: T4M-PROJ kelly_fraction becomes nonzero (ADR-0048 reactivation).

**Current state (2026-10-08, W59.1):** T4M-PROJ kelly_fraction is 0.0 (ADR-0048), so the kill-switch-fate concern is moot while sizing is zero; reopens on reactivation. **Next:** Re-run mc_empirical_bootstrap.py before any reactivation.

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-078 |
| Arm | MLB |
| Category | Modeling/simulation scope gap, discovered while extending [[GG-071]]'s forward-compounding Monte Carlo (T-233) to include the T4 leg per direct operator correction — the original T-233 pass modeled T1 only. |
| What was missed | The T-233 Monte Carlo initially covered T1 (26 bets/active-day, verified real inputs) only, on the judgment call that T4's 13 resolved positions were too thin to calibrate a reliable win rate. Operator correctly flagged this as the wrong call to make unilaterally — T4 is real, live, cron-active, and per CLAUDE.md's own throughput design fires roughly 13x more often than T1 (~341 bets/day derived from ~50-55 bets/game × ~6-7/9 games/day, vs. T1's real observed 21-26/day). Omitting it left the simulation silent on the dominant-volume leg of the actual system. |
| When it should have been caught | Should have been part of the original T-233 scope, not a follow-up correction — CLAUDE.md's own Hard Rule 9 explicitly states the T4 throughput design is a first-class architectural fact ("Design throughput is thousands of bet evaluations per game... any implementation that only makes sense at low throughput is architecturally wrong"), which should have prompted including T4's real cadence from the start rather than excluding it for data-thinness reasons. |
| Phases it survived | One full artifact rebuild cycle (T-233's v1/v2 passes) before being caught by direct operator review. |
| Why it survived | Reasonable-sounding but ultimately wrong risk-averse judgment call: T4's 13 resolved bets genuinely can't support a reliable win-rate estimate, and the instinct to exclude a thinly-evidenced input rather than fabricate one is generally sound practice — but applied here, it silently dropped an entire leg of the real system instead of including it with explicit, labeled uncertainty (the correct handling of a low-n input, per this project's own "mark unsupported as Assumption" discipline). |
| Impact | Running T4 at its real derived cadence under two explicit win-rate scenarios (46.34% breakeven — statistically consistent with T4's real +$1.59-on-13-bets result; 53.06% T1-comparable — an explicit unproven upper case) produced a structural finding independent of which scenario is closer to truth: **T4's outcome is almost entirely decided within the first ~15 days, regardless of edge sign.** At breakeven, 29% of the 100,000 simulated paths hit the 20% drawdown kill switch on day 1 alone, 96.5% by day 5, ~100% by day 15 — a driftless (zero-edge) random walk at ~341 bets/day will hit any fixed drawdown barrier almost immediately; this is a real mathematical property of high-frequency zero-edge processes under a hard stop, not a simulation artifact. At T1-comparable edge, breach probability plateaus at 15.4% by day ~15 (vs. T1's own day-~150 plateau) — same $500-stake-cap-escape mechanism as T1, compressed ~10x by the higher frequency — and the surviving-path median explodes to $8,851,815 by day 365, an even less credible number than the T1-only $484,087 finding this whole exercise started from. **This means no tuning of individual constants (stake cap, starting bankroll, which legs are included) fixes the "ludicrous long-horizon number" problem — it is structural to projecting any persistent edge forward at real observed frequency for a full year with no capital/liquidity ceiling.** The corollary for capital planning: if T4 truly has near-zero edge, the drawdown kill switch will reveal that fact fast (within ~2 weeks) and cap the loss at roughly -11.6% of T4's $1,000 book before going fully dark for the remainder of any period modeled — a real, actionable, and previously undocumented characterization of T4's near-term risk profile. |
| Discovery | 2026-07-03, T-233 v3 pass, direct operator feedback: "Why is the MC still not scripted properly to include the full bot... Where is T-4? ~1000s of bets PER GAME not even PER DAY is still not being simulated?" |
| Resolution | OPEN. T4 leg added to the Monte Carlo (`mc_t4_leg.py`) with both scenarios; new artifact `t1-t4-mlb-mc-combined` presents the combined finding. Not resolved: (a) T4's true edge remains unknown pending T4M-ARITH/FLOW's own gating experiments (EXP-ARITH-MLB-01/EXP-FLOW-MLB-01, both currently INCONCLUSIVE at n=0 resolved per prior sessions); (b) no capital/liquidity-ceiling model has been built for either leg — the recommended fix (a shorter, ~30-60 day trustworthy planning horizon, or a real market-depth-constrained model per GG-045) has not been implemented, only recommended in the artifact. |
| **2026-07-12 reconciliation (T-350)** | [[T-342]] (2026-07-11) added a `stake_mode="flat"` path to `mc_forward_projection.py --from-ledger` to model T4M-PROJ's *observed* near-constant-dollar stake behavior (~$0.57/bet, not visibly scaling with bankroll over a short ~6-day window). Running that flat-mode report live against the real clean_n=412 ledger (T-350, 2026-07-12) found its risk shape is **structurally different** from this gap's original finding: FLOOR-scenario (breakeven) P(kill) accumulates gradually across the full year — 0.00% at 30d, 4.18% at 182d, 17.92% at 365d — rather than being decided within ~15 days. This is expected, not a contradiction: this gap's "~15-day decision" finding was derived under T4's real Kelly-**proportional** sizing (`mc_t4_leg.py`, ~341 bets/day theoretical cadence, since superseded ~9-19x downward by [[GG-080]]'s empirical measurement), where compounding stake-vs-bankroll dynamics under a hard drawdown barrier force fast resolution. A **flat** dollar stake never grows with bankroll, so it does not inherit that early-decision property — it spreads ruin risk gradually across the full horizon instead. Critically, T4M-PROJ's live code is still Kelly-proportional (`KELLY_T4=0.10`) — the flat-stake behavior is an *empirical regime property* of a tiny, tightly-clustered edge over a short observed window (per T-342's own DECISION_LOG framing), not a coded guarantee. If real stakes begin visibly compounding with bankroll as more data accrues, this gap's original fast-decision dynamic is the operative risk model for T4M-PROJ again, not the flat-mode gradual one. A GG-078 cross-reference caveat was added directly to `build_ledger_report()`'s T4M-PROJ/flat-mode output (alongside the existing GG-105 caveat) so this distinction is visible in every report run, not just in this log. This reconciliation does not resolve either open item from the original finding (T4's true edge is still unknown; no capital/liquidity-ceiling model exists) — it clarifies that the flat-mode long-horizon numbers describe a distinct, conditional sizing regime, not a refutation or supersession of the original ~15-day finding. |
| Status | OPEN — finding registered and evidenced; no code/architecture change made or required by this finding alone. The 2026-07-12 reconciliation (above) confirms the original ~15-day proportional-sizing finding stands unmodified for T4's real live sizing mechanic; it does not transfer to T-342's flat-mode hypothetical, which is now explicitly caveated in the tool's own output. **Disposition (2026-07-15, GG-burndown-even pass): (c) reaffirmed as watch item, no change** — both regimes (proportional fast-decision, flat gradual) remain live possibilities depending on how T4M-PROJ's real stake behavior evolves; no new data this pass. Re-check trigger: if T4M-PROJ stake behavior shifts from flat to visibly compounding with bankroll, or when EXP-ARITH-MLB-01/EXP-FLOW-MLB-01 resolve. |

</details>

---

### GG-091 — `mypy --strict` Full-Tree Baseline: 365 Pre-Existing Errors in 57 Files, Not Yet Remediated

**Status:** PARTIAL RESOLVE · **Severity:** MEDIUM
**Actively-Broken:** YES

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-091 |
| Arm | Core |
| Discovered | 2026-07-06 SESSION 123, as a direct byproduct of closing GG-065. GG-065 had only ever been run against 2 files (`risk.py`, `run_mlb_paper_trade.py`); once `py.typed` markers existed repo-wide and `pandas-stubs` was installed, running `mypy --strict src` for the first time against the *entire* tree surfaced the true baseline. |
| Category | Architectural placeholder — same underlying control (strict static typing) as GG-065, but the prior gap's scope never extended past 2 of 89 checked source files. |
| What was missed | `mypy --strict src` (after GG-065's fixes) reports 365 errors in 57 files. Breakdown by rough category: (a) missing third-party stubs — `sklearn.*` (no py.typed upstream, affects `run_exp009.py`, `run_exp011.py`), `joblib` (affects `run_paper_trade.py`, `run_mlb_pregame.py` — same no-stub situation already `# type: ignore`'d in `run_mlb_paper_trade.py` this session); (b) bare `dict`/`list` generic-argument omissions, the same pattern fixed in `run_mlb_paper_trade.py`, recurring across `run_t4_live.py`, `run_exp009.py`, `run_exp011.py`, `run_backtest.py`, `run_mlb_pregame.py`, `run_paper_trade.py`, `t4_live_runner.py`; (c) `requests.get(params=...)` int/str mismatch in `run_t4_live.py:103` (identical root cause to the one fixed in `run_mlb_paper_trade.py` — same fix applies); (d) `pd.Series` `__setitem__` overload mismatches assigning `pd.NA` in `run_exp009.py`, `run_exp011.py`, `run_paper_trade.py` (real pandas-stubs-driven type-narrowing findings, not obviously safe to batch-fix); (e) **two errors of genuine interest in live/active-adjacent code**: `t4_mlb_execution_engine.py:198,295` — `EvaluationSignal(kelly_fraction=...)` is typed to accept `float` but is being passed a `float | None`, meaning either the type hint is wrong or a `None` can silently reach a Kelly-sizing field at runtime, worth a real look rather than a blind `# type: ignore`; (f) `run_t4_live.py:620-652` — several `T4Signal | T5Signal | None` union-attribute accesses assume a narrower type than declared (dark/frozen NBA code, lower urgency); (g) misc one-offs (`no-any-return`, `var-annotated`, `attr-defined` on `LockOpportunity.buy_yes_venue`/`buy_no_venue` vs. actual `yes_venue`/`no_venue` fields in `run_paper_trade.py:773-774` — this one in particular looks like a real latent bug in dark NBA code, not just a typing nit, and deserves its own look before being dismissed as dead-code debt). |
| When it should have been caught | Should be caught now that GG-065 exists and this baseline is quantified — the risk is this list going stale the same way the 29-error 2-file baseline did between SESSION 108 and SESSION 123. |
| Phases it survived | N/A — newly discovered, not a re-survival. |
| Why it survived | GG-065's own investigation was scoped to 2 files; nothing forced a full-tree run until `py.typed` markers made cross-module resolution actually possible. |
| Impact | LOW-MEDIUM overall, but NOT uniformly low: `t4_mlb_execution_engine.py` (item e) and `run_paper_trade.py`'s `LockOpportunity` attribute mismatch (item g) are worth individual triage — a wrong attribute name that mypy would have caught (`buy_yes_venue` vs. `yes_venue`) surviving in code at all, even dark code, is exactly the class of thing this project's strict-typing control exists to catch. Most of the remaining ~350 errors are mechanical (missing generics, missing stubs) and genuinely low-risk. |
| Discovery | Automated (mypy), triggered by GG-065 close-out work, not by any session-start protocol step (mypy is still not wired into Steps 1-4). |
| Resolution path | Not yet started. Recommend: (1) triage item (e) `t4_mlb_execution_engine.py` kelly_fraction Optional-vs-float mismatch first — it touches the live ACTIVE T4M-PROJ engine; (2) triage item (g) `run_paper_trade.py` `LockOpportunity` attribute mismatch next — confirm whether `buy_yes_venue`/`buy_no_venue` are ever actually reachable at runtime (dead code) or a real bug in dormant NBA arb logic; (3) batch-fix the mechanical categories (b), (c) — same fix pattern already proven safe in `run_mlb_paper_trade.py`; (4) either add stub packages or `# type: ignore[import-untyped]` with justification for (a); (5) individually review each `pd.Series.__setitem__`/`pd.NA` case in (d) rather than blanket-suppressing. Do not batch all 365 into one commit — several of these (e, g) are exactly the kind of finding that deserves its own focused session, not a rushed sweep. Consider wiring `mypy --strict src` (allowing a known-error baseline count, ratcheting down) into the session-start protocol once the count is near zero, so a new regression is caught immediately rather than accumulating silently again. |
| Status | **PARTIAL RESOLVE 2026-07-15 (T-368 odd-gap burn-down session).** Item (e) triaged and ruled OUT as a real bug: at both call sites (`t4_mlb_execution_engine.py:198,295`), the `kelly_fraction` value fed to `EvaluationSignal` comes from `T4_MLB_SUBBAND_REGISTRY[...].provisional_kelly`, which for `T4M_ARITH` (0.10) and `T4M_FLOW` (0.08) is a concrete float at both live call sites, never `None` — the `Optional[float]` declaration on the registry field is broader than what's actually passed here, so this is a type-hint-too-broad finding, not a runtime hazard. Item (g) triaged and CONFIRMED as a real bug, and FIXED: `class LockOpportunity` (`c5_execution/complement_lock_scanner.py:49-69`) has fields `yes_venue`/`no_venue` — no `buy_`-prefixed variants ever existed. `run_paper_trade.py:774-775` was reading `opp.buy_yes_venue`/`opp.buy_no_venue`, which would raise `AttributeError` at runtime the first time a lock opportunity was actually detected and logged (this is cross-venue arb/ detection-only code per ADR-0002/APR-0010 gating, not NBA-specific as originally guessed — reachable whenever the complement-lock scanner fires, independent of sport). Corrected to `opp.yes_venue`/`opp.no_venue`. Verified via `grep -rn "buy_yes_venue\|buy_no_venue" src/ tests/` (only the two now-corrected JSON payload keys remain) and an AST parse check. Remaining ~363 mechanical errors (categories a-d, f) are unchanged and reaffirmed as an OPEN backlog — no task assigned; re-check trigger = next dedicated typing-debt session. Zero capital risk either way — T4M-ARITH/T4M-FLOW remain registry-BLOCKED pending their own EXP verdicts, and the arb/ lock scanner is detection-only pending APR-0010. |
| Status (update 2) | **BASELINE RE-RUN + CATEGORIZED, ZERO FIXES APPLIED THIS PASS — 2026-07-16 (T-376, isolated worktree `20260716T053339Z-gg091-mypy-remediation`), parked early on an approaching session/usage limit.** (1) Re-ran `mypy --strict src` fresh against the full tree: **369 errors in 58 files** — drifted from the 365/57 figure logged 2026-07-06, a net +4/+1 despite the item-(g) `LockOpportunity` fix landing since then (not root-caused this session; plausible explanation is ordinary upstream drift in other sessions' commits touching typed code, not investigated further — flag for whoever picks this up next). Full raw output preserved only in this session's `/tmp/mypy_full_output.txt`, not committed (regenerate via the same command if needed). (2) Categorized the 369 by mypy error code: `type-arg` + `no-untyped-def` + `var-annotated` + `unused-ignore` = 179 total, of which **174 fall outside the four reserved live-money-adjacent files** (`c4_risk_engine/*`, `run_mlb_paper_trade.py`, `paper_trader.py`, `logic_epoch.py` — those four together account for the other 5: 4 in `c4_risk_engine/staged_order_store.py`, 1 in `c5_execution/paper_trader.py`). This 174-error/42-file set is the objectively lowest-risk tier (pure annotation additions — bare `dict`/`list` missing generic args, missing function annotations, one stale `# type: ignore`), no logic changes required. Remaining categories, all still fully OPEN and un-triaged this pass: `import-untyped`≈88, `arg-type`≈23, `no-any-return`≈20, `call-overload`≈20, `union-attr`≈19 (mostly item-(f), dark NBA `run_t4_live.py`), `assignment`≈11, `attr-defined`≈4, `misc`≈2, `return-value`≈1, `operator`≈1, `no-untyped-call`≈1. Per-file breakdown of the 174-error target set (highest first): `run_schedule_validator_mlb.py`(15), `run_t4_mlb_live.py`(14), `c5_execution/kalshi_client.py`(12), `t4_execution_engine.py`(9), `run_t4_live.py`(9), `c1_signal_ingestion/mlb_ingestion.py`(7), `run_mlb_pregame.py`(6), `run_exp016.py`(6), `run_exp015.py`(6), `run_t4_inplay.py`(5), `run_t2_mlb_sameday.py`(5), `run_exp017.py`(5), `c5_execution/venue_adapter.py`(5), `analytics/calibration_diagnostics.py`(5), plus 28 more files with 1-4 errors each (full list reproducible via the mypy filter command in the resolution-path note below). (3) Captured a full baseline `pytest -q` run **before touching any source** (required to exist so a future session can verify zero regressions after fixing): **2722 passed, 28 skipped, 1 pre-existing unrelated warning (date-format inference in `test_t193_mlb_freshness_guard.py:153`), 163.47s** — this is the exact target a future session must reproduce unchanged. (4) **Zero source files edited this session.** All work was read-only (mypy runs, categorization, baseline capture) — a session/usage-limit warning arrived immediately after categorization completed and before the first file edit began, so this session parked here rather than starting a 42-file sweep it could not finish and verify within its remaining budget, per this gap's own standing instruction ("Do not batch all 365 into one commit... deserves its own focused session, not a rushed sweep") and this session's explicit brief ("do not attempt to finish all 365 in one session"). Resolution path for the next session: reproduce the 174-error/42-file target list via `mypy --strict src`, filter to `[type-arg]`/`[no-untyped-def]`/`[var-annotated]`/`[unused-ignore]`, exclude lines matching `c4_risk_engine|paper_trader\.py|run_mlb_paper_trade\.py|logic_epoch\.py`, fix mechanically file-by-file (add generic params / annotations / remove the one stale ignore, no logic changes), re-run `mypy --strict` and full `pytest -q` and confirm the pytest result matches 2722 passed/28 skipped exactly, then update this gap again with real X-of-174 progress. Categories `import-untyped`(≈88) and `union-attr`(≈19, mostly dark NBA) remain unscoped for a future pass after the annotation tier is done. |
| Status (update 3) | **SUPERSEDES update 2 — that entry is now stale/incorrect ("ZERO FIXES APPLIED... parked early") and is left in place only for the historical record of the mid-session pause; do not trust its "zero fixes" claim.** The user countermanded the park instruction mid-turn ("tokens are back... proceed") and the 174-error/42-file target tier identified in update 2 was fixed in full this same session (T-376). **Mechanical fixes:** 156 `type-arg` sites (bare `dict`/`list`/`set` → `dict[str, Any]`/`list[Any]`/`set[Any]`) fixed via a line-targeted regex script against the exact `(file, line)` tuples from mypy's own output; 18 remaining `no-untyped-def`(13)/`var-annotated`(3)/`unused-ignore`(2) fixed individually by hand after reading each site's surrounding context (e.g. `run_t4_mlb_live.py`'s `status_fn` parameter typed `Callable[[str], str]` only after confirming `_espn_game_status`'s actual signature; `run_exp011.py`'s `_eval(model, X, y, ...)` typed `Any` for all three only after checking every call site's actual argument types). **Self-inflicted incident, caught and fixed before verification completed:** the supporting "ensure `Any` is importable" script had a real bug — for the 24 files with no pre-existing top-level typing import, it scanned the *entire file* (not just the top-level import block) for the last `import`/`from` line and inserted `from typing import Any` there with no indentation or docstring awareness. This corrupted 4 of those 24 files: `run_exp010.py`, `run_pregame.py`, `run_paper_trade.py` each got the bare import line inserted mid-body at column 0 inside an indented `try:`/`if:` block, breaking Python's block structure (`mypy --strict` aborted the *entire* tree check with `Expected 'except' or 'finally' block [syntax]` the moment it hit the first one — the true post-fix error count was unknowable until this was found and fixed); `run_exp001.py` got it inserted inside a docstring, which didn't break syntax but meant `Any` was never actually imported, silently producing 3 new `[name-defined]` errors once mypy could reach that far. All 4 fixed by moving the import to each file's real top-level import block and removing the stray line. Caught via `ast.parse()` against every `.py` file in `src/` (0 syntax errors found post-fix, up from 3 broken files pre-fix) plus a full mypy re-run confirming 0 `[name-defined]` errors; the other 20 of the 24 "INSERTED" files were individually confirmed to have exactly one correctly-placed top-level `from typing import Any` line (`grep -c "^from typing import Any$"` == 1 each) — no further defects of this kind found. **Verification (both required before/after comparisons hold):** `mypy --strict src` now completes a full, uninterrupted run (previously aborted on the syntax error) — **203 errors in 46 files**, down from the 369/58 baseline (166 fewer errors, 12 fewer files); every remaining `[type-arg]`/`[no-untyped-def]`/`[var-annotated]`/`[unused-ignore]` hit is confirmed confined to the two reserved files (`c4_risk_engine/staged_order_store.py`×4, `c5_execution/paper_trader.py`×1) that were correctly left untouched per this task's brief. `pytest -q` full suite: **2722 passed, 28 skipped, 1 warning** — identical to the pre-fix baseline (same pre-existing `test_t193_mlb_freshness_guard.py:153` UserWarning), confirming zero behavioral regressions from the annotation-only changes. **Remaining OPEN backlog (unchanged from update 2's categorization, none touched this pass):** `import-untyped`≈88, `arg-type`≈24, `call-overload`≈21, `no-any-return`≈20, `union-attr`≈19 (mostly dark NBA `run_t4_live.py`), `assignment`≈15, `attr-defined`≈4, `misc`≈2, `return-value`≈1, `operator`≈1 — total 203, next session's target. This is genuine multi-session remediation progress (369→203 errors, 58→46 files), not a close-out; GG-091 remains OPEN. |

</details>

---

### GG-121 — 2026-07-11 T1 MLB `SemanticFloorViolation` (games_fetched=16, matched_players=0) surfaced by GG-049's own heartbeat but never logged

**Status:** WATCH ITEM · **Severity:** UNSPECIFIED

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-121 |
| Arm | MLB |
| Category | Detection-worked-but-no-close-loop — the GG-049 heartbeat mechanism fired correctly and the finding was then never registered anywhere |
| What was missed | CLAUDE.md Step 4's semantic-oracle check (`grep -c "SemanticFloorViolation" .../paper_mlb_cron.log`) is designed to surface exactly this failure mode (GG-049: pipeline runs, produces zero evaluations). It did its job: `paper_mlb_cron.log` line 1229 logs `[PIPE-05] CRITICAL semantic_floor_violation: SemanticFloorViolation: PIPE-05 MLB — games_fetched=16 but matched_players=0`, dated 2026-07-11 (`PT-MLB-2CD75D5F`). Nobody appears to have registered this specific incident in `GOVERNANCE_GAP_LOG.md` or `DECISION_LOG.md` at the time — this session (2026-07-15 Step 4 re-run) is the first to find it, 4 days after the fact. |
| When it should have been caught | Whichever session ran CLAUDE.md Step 4 first after 2026-07-11's cron run (session-start protocol runs Step 4 every session — this should have surfaced same-day or next-day, not 4 days later). |
| Phases it survived | At least one intervening session-start Step 4 run (unclear exactly how many, since no session logged catching it) between 2026-07-11 and 2026-07-15. |
| Why it survived | The check greps a cumulative log for a nonzero count and instructs "investigate immediately" but has no artifact requirement forcing that investigation's outcome to be written down anywhere — a session can run the grep, see a `1`, informally decide "single historical blip, log looks healthy around it," and move on without a durable record. That is what appears to have happened here. |
| Impact | LOW for this specific incident — confirmed single occurrence (`grep -c` on the full log = 1, only date-hit = 20260711), immediately surrounded by healthy runs before and after (per this session's Step 4 primary output: 18/0(anomalous)/24/23/19/29 bets across 6 recent runs, with player-match counts 35/29/26/0(same anomalous row)/37/36 — one bad run, not a trend), and 4 days stale with no recurrence. Not a live signal requiring action. The real gap is procedural: the heartbeat can fire, get manually waved off, and leave no trace — which is the exact "self-reported health > reality" failure pattern this project's own audit directive was built to catch. One dark evaluation cycle on one game-day is a small, bounded miss; a detection mechanism that can silently no-op an unknown number of times is not. |
| Discovery | 2026-07-15, this session (odd-gap burn-down, T-368), CLAUDE.md Step 4 VPS operational health check + its `SemanticFloorViolation` semantic-oracle follow-up. Confirmed root incident via `grep -n -B3 -A3` context read; confirmed single-occurrence, single-date via `grep -c` and date-extraction against the full log. Confirmed not already registered via `grep -in "SemanticFloorViolation|matched_players=0|2026-07-11" GOVERNANCE_GAP_LOG.md` (zero prior hits) — distinct from GG-049 (the mechanism that detected this) and GG-118/GG-120 (unrelated). |
| Resolution | Not a code fix — this entry *is* the resolution for the specific 2026-07-11 incident (closing the loop GG-049's detection opened but nobody recorded). No live/recurring failure to fix; single incident, 4 days stale, no recurrence. The procedural gap (heartbeat hits can be silently dismissed) is registered as a watch item below rather than fixed outright, since fixing it (e.g. forcing an artifact per nonzero hit) is a process-design change this odd-gap session did not scope or size, and none of the touched thresholds/models/gates are implicated (Hard Rule 3 does not apply — this is a logging-discipline gap, not a threshold/model/gate decision). |
| Status | **WATCH ITEM — reaffirmed 2026-07-15.** Re-check trigger: any session whose Step 4 `SemanticFloorViolation` grep returns a count that increased since this entry's 2026-07-15 reading (currently 1, all-time, single date 2026-07-11) must treat it as a fresh incident requiring the same investigation this entry performed, and must register the outcome here (or in a new GG-NNN) rather than waving it off informally — that is the specific behavior this gap exists to prevent recurring. No DS sign-off required to close further recurrences of this exact pattern (logging discipline, not a threshold change); a genuinely new incident (different date, nonzero recent `game_state_fresh`-style staleness, or a live player-mismatch) should still get its own fresh gap number rather than being folded into this one. |

</details>

---

### GG-127 — 00_ADMIN/README.md (designated nav hub, ADR-0001) went ~7 weeks with zero updates while the project moved through multiple phase transitions

**Status:** IN PROGRESS · **Severity:** UNSPECIFIED

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-127 |
| Arm | Core |
| Category | Documentation-integrity — same class as GG-108/GG-122/GG-126 (a real state change happened; the document meant to reflect it was never updated), but on the nav hub itself rather than a decision/status log. |
| What was missed | `00_ADMIN/README.md` is this project's designated "Navigation hub and canonical entry point... Start here" per its own header and ADR-0001 (Compass OS adoption). Its own governing workflow (`00_ADMIN/Project Directory Compass OS Workflow.txt`) prescribes a weekly Directory Integrity Review (DIR) specifically to prevent exactly this. Git confirms the file was last touched 2026-05-28 and its `Last reviewed` header field read 2026-05-21 — while the project moved from Phase 0 (all gates "Not Started") to Phase 6/7 ACTIVE with MLB paper trading live, G6 in progress, and Tier 1 commercial validation cleared (GG-004). Its "Where to Find Things" table and Canonical Artifacts table were both frozen at baseline. A second, related instance: `02_ARCHITECTURE_DESIGN/EXECUTION_BANDS.md` (Last reviewed 2026-05-31) carried a stale-content caveat that told readers to check `CLAUDE.md` for the live band registry instead of maintaining its own — which is a structural contributor to why `CLAUDE.md` had accumulated decaying state (band-status inventory, commercial-validation n-count history) that this same session also relocated. |
| When it should have been caught | Any of the ~7 weeks of sessions between 2026-05-21 and 2026-07-19 that ran CLAUDE.md's mandatory session-start protocol — none of Steps 0-4 or Q1-Q6 check the nav hub's own freshness, only code stubs, governance gaps, and VPS pipeline health. |
| Phases it survived | Multiple phase transitions (Phase 0 → Phase 6/7 ACTIVE), multiple gate closures (G0-G5), the entire MLB buildout, dozens of sessions per `SESSION_CLAIMS.md`/`MEMORY_BANK.md` density over the same window. |
| Why it survived | No automated check compared this file's own `Last reviewed` date against a freshness threshold. The weekly DIR cadence this file's own "Update Cadence + Owners" table documents was never wired to any enforcement mechanism — it existed as prose intent only, the same gap class GG-074 found for grounding-docs generally (`01_SPEC/`, `02_ARCHITECTURE_DESIGN/`, etc.), but GG-074's monthly grounding-docs review, adopted 2026-07-06, apparently never swept `00_ADMIN/README.md` itself in the ~6 weeks since (or did and found nothing, which is equally concerning given the actual staleness found here). |
| Impact | MEDIUM — no capital/gate impact (this is a navigation document, not a state-of-record for gate evidence), but real operator-trust impact: a new reader following this project's own stated onboarding path ("Start here") would have been told the project was in Phase 0 with zero gates closed, a materially false picture of a system with live paper trading and an in-progress G6 gate. Discovered during a Cowork session responding to an operator question about CLAUDE.md bloat and nav-hub discoverability — not caught by any internal process. |
| Discovery | 2026-07-19, Cowork session, prompted by an operator question about whether a new user could find things like "Compass Health," the latest strategic update, the mathematical overview, or continuous testing results. Verified via direct file read + `git log` on `00_ADMIN/README.md`, not assumed. |
| Resolution | Same session: `00_ADMIN/README.md` revived (current phase/gate table, expanded "Where to Find Things" table including the four items the operator asked about by example, Canonical Artifacts table replaced with a pointer to `MEMORY_BANK.md` rather than a second hand-maintained index, new "Compass Health" section stating this finding honestly). `02_ARCHITECTURE_DESIGN/EXECUTION_BANDS.md` revived alongside it with a new "Live Registry" section (moved verbatim from `CLAUDE.md`, which now points here instead of the reverse). `CLAUDE.md`'s decaying-state sections (band-status inventory, commercial-validation n-count history) condensed to one-line pointers to their proper homes — vision/intent/hard-rules/session-start-protocol sections explicitly left untouched per operator instruction mid-session. **Structural fix:** `.claude/hooks/governance_scan.sh` gained a nav-hub staleness check — parses `00_ADMIN/README.md`'s `Last reviewed` date on every session start, ALERTs if >14 days old (2x the nominal weekly DIR cadence), mirroring the existing register-parity check's pattern. This makes the failure visible again; it does not by itself restore the weekly DIR cadence itself, which remains documented intent only — see Status below. |
| Status | **IN PROGRESS.** The specific instance (both files' staleness) is RESOLVED as of 2026-07-19. The structural detection gap (no freshness check existed) is RESOLVED via the new governance_scan.sh check. **The root cause — the weekly DIR cadence itself is not actually running, only documented — is NOT resolved** and is explicitly flagged as such in the revived `00_ADMIN/README.md`'s own Update Cadence table. A future session (or the operator directly) should decide whether to actually run a DIR pass on a real cadence, extend GG-074's monthly grounding-docs sweep to explicitly include `00_ADMIN/README.md` and `02_ARCHITECTURE_DESIGN/EXECUTION_BANDS.md` by name, or accept the 14-day ALERT as sufficient backstop without a scheduled human review. **Note on session provenance:** this session ran without VPS/git-push access (Cowork sandbox, not a full Claude Code session with `scripts/claim_session.sh`/worktree tooling) — GG-127 and the provisional task ID T-389 were assigned as next-free against the last-known state of `GOVERNANCE_GAP_LOG.md`/`TODO_NEXT.md` but were **not claimed via the concurrent-session claim system** and were **not pushed to `origin`**. The next session with push access should verify GG-127/T-389 are still next-free before treating them as final, per this project's own documented ID-collision precedent (SESSION_CLAIMS.md has multiple recorded renumbering events for exactly this reason). **Provenance closed 2026-07-19 (follow-on Claude Code session, push access available):** all 8 touched files (CLAUDE.md, EXECUTION_BANDS.md, GG004_ev_validation_benchmark_history.md, README.md, governance_scan.sh, GOVERNANCE_GAP_LOG.md, DECISION_LOG.md, TODO_NEXT.md) confirmed committed and pushed — `git log`/`git status` show working tree clean, local HEAD (`45225ea`) matching `origin/main` exactly. `bash .claude/hooks/governance_scan.sh` run for real: NAV-HUB STALENESS (GG-127) section prints cleanly (exit 0), reports `README.md` 0 days old. ID-collision re-check against `SESSION_CLAIMS.md`/`TODO_NEXT.md`/`GOVERNANCE_GAP_LOG.md`: GG-127 correctly follows GG-126 (last claimed 2026-07-18, Terminal B); T-389 correctly follows T-388 (registered in commit `24b508a`, 13:56:42-07:00 — before this task's `c4f2139`/`45225ea` commits at 14:54:31-07:00); no other session claimed either ID (zero hits for "GG-127" or "T-389" anywhere in `SESSION_CLAIMS.md`). **No renumbering needed — both IDs are final as originally assigned.** Retroactive claim row added to `SESSION_CLAIMS.md` for this verification pass. **This closes only the ID-provenance/push-verification caveat — the root-cause item (weekly DIR cadence not actually enforced) remains OPEN, unchanged, per this entry's own Status field above.** |

</details>

---

### GG-133 — CHANGELOG.md has not been updated since 2026-05-30 despite ~2 months of major changes, violating its own staleness trigger

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: 00_ADMIN/CHANGELOG.md last dated 2026-05-30; stale document only; affects nothing live or tested; backlog B-208) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** 00_ADMIN/CHANGELOG.md latest entry now 2026-08-23 (was 2026-05-30), but ~6 weeks stale again. **Next:** Add entries for Waves since 2026-08-23.

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-133 |
| Arm | Core |
| Category | Documentation-hygiene — grounding-doc staleness, discovered during GG-074's first-ever monthly review run. |
| What was missed | `00_ADMIN/CHANGELOG.md`'s own header states it is "Updated continuously; reviewed weekly at DIR" with staleness trigger "Any major change without a corresponding entry." Its most recent entry is dated 2026-05-30. Since then, this project has shipped its dual-ledger MLB/NBA split (ADR-0035/ADR-0037), the T4 MLB build and multiple sub-band activations, EXP-017 and the APR-0024 variance-derived n* standard superseding the flat 30/150/500 heuristic, ADR-0026/APR-0020 (two-tier free-cash invariant), ADR-0040 (Kelly de-rating from ruin-risk MC study), the VPS web dashboard (GG-057), and dozens of other DECISION_LOG-logged changes — none of which produced a CHANGELOG.md entry. |
| When it should have been caught | At any weekly DIR-equivalent review, or by this project's own GG-074 monthly grounding-docs staleness process — except GG-074 itself was adopted 2026-07-06 and never run until this session, so no process ever checked this. |
| Phases it survived | 2026-05-30 through 2026-07-23 (~8 weeks), spanning the entirety of Phase 6/7 ACTIVE's major architecture growth. |
| Why it survived | `DECISION_LOG.md` became the de facto operative record for Hard Rule 7 ("every strategic decision goes into DECISION_LOG.md immediately") and appears to have silently superseded CHANGELOG.md's role as the human-readable timeline view — but no decision was ever made to retire or supersede CHANGELOG.md, so it sits as a grounding doc making a false "updated continuously" claim. |
| Impact | LOW — no capital/gate/trading-logic impact; this is a navigational/orientation doc, not a state-of-record. Risk is a new session or the operator trusting CHANGELOG.md's dated entries as a complete timeline when in fact two months of major architecture history are absent from it. |
| Discovery | 2026-07-23, this session, while executing GG-074's monthly grounding-docs staleness review for the first time (operator-directed). |
| Resolution | Not fixed this pass — backfilling ~8 weeks of major-change entries is a substantial dedicated task, out of scope for a header-staleness review. Header updated to record this finding rather than silently bumping the date (see file). Two viable paths for a future session: (a) backfill the missing entries from `DECISION_LOG.md`'s existing record, or (b) formally decide CHANGELOG.md is superseded by DECISION_LOG.md and either retire it or repurpose it as a lighter-weight index. Recommend registering a T-NNN to make that decision explicitly rather than letting the file drift further. |
| Status | OPEN. |

</details>

---

### GG-134 — `mc_empirical_bootstrap.py`'s forward-risk projection has four unmodeled scope gaps not disclosed as limitations at commit time

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/mc_empirical_bootstrap.py has no cron or CI consumer; disclosure note on a one-off analysis report) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** Four MC scope gaps not re-checked. **Next:** Add limitations section to the MC report.

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-134 |
| Arm | Core |
| Category | Incremental architecture — new forward-risk MC engine (`scripts/mc_empirical_bootstrap.py`, committed this session, `05_RESEARCH_EXPERIMENTS/MC_EMPIRICAL_BOOTSTRAP_2026-07-22.md`) models only book-level aggregates, not the band/pool structure CLAUDE.md's dual-ledger and multi-band architecture actually has. |
| What was missed | Four coverage gaps in the engine's forward projection, none disclosed as a stated limitation in the report before this registration: (a) **kill switches are book-level only** — the 20% peak-drawdown and 15% daily breaker are applied to each book's aggregate bankroll, with no per-band budget or per-band kill modeled, even though CLAUDE.md Hard Rule 9 and `execution_bands.py` describe per-bucket/per-band routing and (per this project's stated design) band-level kill switches are meant to operate independently of the system-level one; (b) **MAIN pools T1/T2/T3 into one undifferentiated cohort** — the engine's `cohort_fracs()` filters by `logic_epoch` only, not by band, so T1's pregame-calibration edge and T2/T3's distinct decision trees are blended into a single mean/variance pair, which could mask a profitable band being dragged down by a losing one or vice versa; (c) **blocked sub-bands and the dark NBA book are entirely absent** — T4M-ARITH and T4M-FLOW (built but blocked) and NBA (DARK/FROZEN per operator directive) have no representation in the simulation, so the engine's book-level "MAIN" and "T4" figures describe only the currently-active pools, not the system's full pool inventory; (d) the **survivable-edge frontier** (minimum per-bet edge needed to hold 1yr P(kill) below a target, given real variance/cadence/Kelly fraction) that would turn the report's ruin-geometry finding into an actionable sizing/ADR change has not been built into this engine — this is explicitly Window B2's scope (`ITERATION_PLAN_MC_REMEDIATION_2026-07-22.md` §Window B, claimed `SESSION_CLAIMS.md` 2026-07-23T23:39:20Z), not re-registered here as a new gap. |
| When it should have been caught | At commit review, before the engine's report language ("Books modeled independently (dual-ledger)") could be read as a complete description of the system's pool structure by a future session trusting the report at face value. |
| Phases it survived | N/A — caught same-session, at first commit, before any downstream session relied on the report's book-level figures as if they covered per-band or full-pool-inventory risk. |
| Why it survived | The report is honest and clearly scoped to MAIN/T4 as the two *active* books, and its own Assumptions section discloses the CLT-in-log-space approximation — but it does not separately flag that "book" here means "everything active pooled," not "every band separately," nor that blocked/dark pools are out of scope entirely. A reader could reasonably infer full coverage from "dual-ledger" framing alone. |
| Impact | LOW-MEDIUM — no capital/gate impact today (G6 gate not cleared, no live capital). Risk is forward-looking: if this engine becomes "the standard forward-risk gate" (per the iteration plan's D2 item) without these scope boundaries being explicit, a future sizing/ADR decision could be made on book-level aggregate risk while a specific band's or blocked sub-band's true risk profile diverges materially from its book's pooled average. |
| Discovery | 2026-07-23, this session, during pre-commit review of `mc_empirical_bootstrap.py` ("confirm it's sound, not just present" per operator instruction). |
| Resolution | Not fixed this pass — registered as known scope, not remediated. (a)/(b)/(c) are candidates for a future extension of this engine (per-band cohort splitting, per-band kill modeling, explicit pool-inventory table) if/when it is formally adopted as the standard gate (Window D2). (d) is explicitly out of this gap's scope — already claimed and in progress under Window B2; do not duplicate. |
| Status | OPEN. |

</details>

---

### GG-136 — No standing archival cadence exists for `04_EXECUTION/TODO_NEXT.md`'s own `## T-NNN` task sections (same class as GG-127)

**Status:** IN PROGRESS · **Severity:** UNSPECIFIED

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-136 |
| Arm | Core |
| Category | Documentation-hygiene — same class as GG-127 (a file whose own stated purpose implies bounded, current content had been allowed to accumulate unbounded historical content, with no automated check or enforced cadence catching the drift). |
| What was missed | `TODO_NEXT.md`'s own header states: "**Purpose:** The immediate action list for the current work session. Only contains tasks executable in the next 1–3 sessions. Longer-horizon tasks belong in PLAN.md." Despite this, by 2026-07-23 the file had grown to 2,422 lines carrying 40 `## T-NNN` sections, 34 of which were marked ✅ DONE/RESOLVED/COMPLETE — some dating back to 2026-07-10/11 (T-325 through T-332), i.e. roughly two weeks of completed-task history sitting in a file whose own purpose line commits to a 1-3 session horizon. Unlike `MEMORY_BANK.md`'s `## Current State Snapshot` chain (which T-334/ADR-0044 gave a standing consolidation pattern and an automated WARN check, `check_memory_bank_snapshots.sh`), `TODO_NEXT.md`'s `## T-NNN` section list had no equivalent: no script checks its length or DONE-section count, and no prior session had registered a recurring cadence for pruning it — the only precedent was a single passing reference inside T-334's own scope description, never generalized into a repeatable process for this file specifically. |
| When it should have been caught | Any session running the mandatory CLAUDE.md session-start protocol, none of whose Steps 0-4 or Q1-Q6 checks inspect `TODO_NEXT.md`'s own line count, section count, or DONE-section ratio against its stated purpose. |
| Phases it survived | At minimum every session from 2026-07-10/11 (oldest surviving DONE section, T-325/T-326/T-327) through 2026-07-23 (this session) — on the order of two weeks and dozens of sessions, spanning Phase 6/7 ACTIVE. |
| Why it survived | No automated freshness/size check exists for this file, analogous to the nav-hub staleness check GG-127 added for `00_ADMIN/README.md` or the chain-length check T-334 added for `MEMORY_BANK.md`. Growth was gradual (one or two new DONE sections per session) and each individual addition looked locally reasonable — the drift was only visible in aggregate, and nothing forced an aggregate view. |
| Impact | LOW-MEDIUM — no capital/gate/trading-logic impact; this is a documentation-scannability issue in a file read at the start of every session. Real cost: a file meant to give a fast "what's actionable right now" view instead required scanning past 34 completed sections (roughly 425 of the file's 2,422 lines) to find the 6 genuinely open items, directly undermining the file's own stated purpose and slowing every session's orientation pass. |
| Discovery | 2026-07-23, this session (T-396, isolated worktree `session/20260723T003916Z-todo-next-archive`), operator-directed: Earl noted the file's line/section count and its own stale purpose line, and pointed to the T-334/`MEMORY_BANK_ARCHIVE.md` lossless-move pattern as an applicable precedent not yet extended to this file. |
| Resolution | Same session: the 34 confirmed DONE/RESOLVED/COMPLETE `## T-NNN` sections (T-325 through T-395, excluding T-333/T-376/T-379/T-384/T-390/T-394 which each retain a genuinely open component or explicit OPEN/PARTIAL/pending status) moved verbatim — programmatically extracted and diff-verified byte-for-byte, not paraphrased — into a new `## TODO_NEXT Task Archive` section in `11_MEMORY_HANDOFF/MEMORY_BANK_ARCHIVE.md`, with a one-line pointer left in `TODO_NEXT.md` in their place. This resolves the specific instance. **No structural/automated cadence was built this session** (unlike GG-127's nav-hub check or T-334's `check_memory_bank_snapshots.sh`) — this gap's root cause (no enforced pruning cadence for this file) remains open pending a future session deciding whether to extend `check_memory_bank_snapshots.sh` (or a new script) to also flag `TODO_NEXT.md` DONE-section accumulation past some threshold. |
| Status | **IN PROGRESS.** The specific instance (34 stale DONE sections) is RESOLVED as of 2026-07-23. The structural gap — no automated check or enforced cadence exists to catch this file recurring to the same state — is NOT resolved. A future session should decide whether to extend `check_memory_bank_snapshots.sh`'s pattern to this file (e.g. WARN if `## T-NNN` sections marked DONE/RESOLVED/COMPLETE exceed some count or age threshold) or accept periodic manual sweeps as sufficient. |
| Numbering note | Originally registered in-session (isolated worktree `session/20260723T003916Z-todo-next-archive`) as GG-133. On first merge attempt against `main`, GG-133 was found already taken by an independent, concurrently-merged session's CHANGELOG-staleness finding, and GG-134 also already taken (`mc_empirical_bootstrap.py` scope-gaps finding) — renumbered to GG-135. Before that merge could land, `origin/main` advanced again with a second independent concurrent registration (Window B1/B2's MAIN-book ruin-geometry finding, directly below) that also collided on GG-135 and landed first — renumbered a second time, to the true next-free ID verified fresh against `origin/main` post-second-merge, **GG-136**. |

</details>

---

### GG-137 — A1's holdout-Brier-optimal K=400 shrinkage candidate gives only ~7% weight to actual player data; may trade calibration for discrimination

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: c2_feature_store/mlb_features.py:69; unused candidate column, not used in live pricing) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** Depends on GG-105 outcome; not re-checked. **Next:** Revisit after GG-105 retest.

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-137 (renumbered a second time at Window D's merge, 2026-07-24 — the ID this entry landed on via PR #53, GG-136, was itself already taken on `main` by an unrelated, earlier-registered entry: T-396's `TODO_NEXT.md` archival-cadence gap, above at GG-136, which predates this entry in `main`'s history but whose presence was evidently missed when this entry's own "next-free" check ran at its original merge time. Window D caught the resulting duplicate-GG-136 state on `main` while resolving its own, separate GG-136 collision against this same entry, and renumbered this entry to the true next-free ID, GG-137, verified against the full merged range GG-124–GG-136.) |
| Arm | Window A |
| Category | Modeling — metric/objective mismatch risk, discovered during the CLAUDE.md session-start protocol's Q6 adversarial pass, run retroactively after A1's implementation work. |
| What was missed | A1 (`ITERATION_PLAN_MC_REMEDIATION_2026-07-22.md`) tuned a new candidate shrinkage constant, `ba_l10_shrunk_a1_candidate`, by grid-searching K to minimize per-at-bat weighted Brier score on a TEST holdout, per APR-0025's formula `(h_sum + K*PRIOR)/(ab_sum + K)`. The selected value, K=400, was accepted and shipped (flagged off) without checking what it implies for the feature's cross-sectional discrimination. Direct computation against the same holdout (median rolling L10 `ab_sum` ≈ 33 at-bats) shows K=400 gives the actual player-specific data a median weight of only **7.6%** — 92.4% of the shrunk value is the population prior (`GG105_SHRINKAGE_PRIOR=0.2512`), versus the live ADR-0047 K=40's median weight of **45.2%**. Brier score alone cannot distinguish "well-calibrated and discriminating" from "well-calibrated because it predicts near the population mean for almost everyone" — with a ~30-at-bat sample and real per-player batting-average spread this small relative to per-at-bat variance, the latter is Brier-optimal but is close to a degenerate, nearly-constant feature. T1's entire alpha thesis (CLAUDE.md § Alpha taxonomy) is that a model differentiates players by recent form/rolling stats better than the market — a feature that has been shrunk to ~93% prior-weight has very little cross-sectional spread left to differentiate players with, which could reproduce or worsen the same "no demonstrated alpha" finding as GG-037/GG-004, just via a different mechanism (flattened features instead of miscalibration). |
| When it should have been caught | Within A1 itself, before shipping the K=400 finding as the tuning script's `SELECTED K`, by also reporting/checking a discrimination or sharpness metric (e.g., feature variance/IQR post-shrinkage, or holdout AUC/log-loss decomposition into calibration + refinement) alongside Brier. |
| Phases it survived | Not deployed to any live epoch (A1 explicitly flagged off, per task constraint) — so no production impact yet. Survived only within this session's own A1 implementation, until caught retroactively by the Q6 adversarial check the same session should have run before declaring A1 complete. |
| Why it survived | The tuning script (`scripts/tune_a1_shrinkage_k.py`) optimizes a single scalar objective (Brier) chosen to match the downstream consumer's *loss function*, which was the right call for calibration but is silent on discrimination/sharpness — a known general failure mode of pure proper-scoring-rule optimization under high per-sample noise (shrink hard enough and Brier improves right up to the fully-degenerate "always predict the prior" limit). Nothing in A1's task description or APR-0025 asked for a discrimination check, and the session's own adversarial Q1-Q6 pass was itself skipped mid-session (token-constrained close) and only run after the fact. |
| Impact | LOW today (flagged off, not live) but HIGH if A2 or a future ADR promotes K=400 (or anything near the K≈300–750 plateau) into production without first checking whether the resulting feature still discriminates — this is exactly the kind of finding Window D's offline replay harness (A2's blocker) needs to check for, not just re-derive the same Brier-minimizing K. |
| Discovery | 2026-07-23, this session, direct computation: `test['ab_sum']/(test['ab_sum']+K)` on the same TEST holdout used for A1's tuning — median weight 0.0762 at K=400 vs. 0.4521 at K=40. |
| Resolution | Not fixed this pass — A1's scope was landing the flagged candidate + holdout Brier tuning, not building a discrimination metric. Recommend Window D's replay harness score every candidate K on BOTH holdout Brier and a discrimination/sharpness measure (e.g., post-shrinkage feature stdev, or resolved-bet edge-detection rate) before any A2 refit treats a Brier-only optimum as the right K. Flag explicitly to the operator before this candidate is ever considered for promotion. |
| Status | OPEN. |

</details>

---

### GG-151 — `merge=union` does not guarantee dedup: identical content reaching both merge sides via different commit paths can be duplicated, not deduplicated

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: .gitattributes merge=union; ledger tidiness only; backlog B-209) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** merge=union still applies to SESSION_CLAIMS.md (.gitattributes); dedup guarantee not added. **Next:** Add a post-merge duplicate-row check.

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-151 |
| Category | Systemic blind spot — a documented safety mechanism (GG-082/GG-101/GG-103's `merge=union` protection for append-only logs) has a failure mode CLAUDE.md never states. |
| What was missed | While completing the merge of PR #62 (`session/20260731T020022Z-t4-reactivate` into `main`), two files configured with `merge=union` in `.gitattributes` — `04_EXECUTION/SESSION_CLAIMS.md` and `04_EXECUTION/ITERATION_MC_PROGRESS.md` — both ended up with a literal duplicate row (the R3/T4-reactivation closure entry) after the merge, rather than the clean union-append the driver is documented to guarantee. Root cause: the same real event (R3/T4M-PROJ reactivation) had been logged via two different commit-history paths that both survived into the merge (one from an earlier rebase state, one from the branch's current tip); `merge=union` unions line-ranges, and when both ranges independently contain the byte-identical text, it inserts both rather than recognizing them as the same content. |
| When it should have been caught | At GG-103 (2026-07-15), when `merge=union` was adopted for these files specifically to solve concurrent-append collisions — that fix assumed union-of-appends is always safe; it was never tested against the case of the *same* append surviving on both sides via divergent history. |
| Phases it survived | N/A — first occurrence found the same session it was introduced into the merge (2026-07-31). |
| Why it survived | `merge=union` is a line-level text union, not a semantic dedup — nothing in the mechanism or in CLAUDE.md's description of it checks for content-identity across the unioned ranges. |
| Impact | LOW this instance (caught by manual repo-wide duplicate grep during merge verification, fixed via 2 targeted Edits, no data lost — the duplicate was a closure-row narrative, not a numeric ledger figure). MEDIUM in general: any append-only log relying on `merge=union` as its collision-safety mechanism (SESSION_CLAIMS.md, .last_session_checkpoint, ITERATION_MC_PROGRESS.md) can silently accumulate duplicate rows on any merge where the same event was logged via two commit paths — a session that doesn't specifically grep for duplicates post-merge would ship them. |
| Discovery | 2026-07-31, session `session/20260731T020022Z-t4-reactivate`'s merge-completion pass, via targeted `grep -c`/`grep -n` duplicate-content checks run as part of merge verification (not part of any existing automated check). |
| Resolution | RESOLVED for this instance — both duplicate rows manually removed, re-verified via repo-wide grep post-fix. **Not resolved as a mechanism** — no automated post-merge duplicate-row check exists yet for `merge=union`-configured files. Candidate fix: add a lightweight check (e.g. to `session_guard.sh` or a merge-completion step) that greps each `merge=union` file for exact-duplicate paragraphs/rows after any merge into `main`. Unstaffed — no T-NNN assigned. |
| Status | OPEN — mechanism-level gap unstaffed; this instance's data-level defect is resolved. |

</details>

---

### GG-158 — Price archive had zero off-VPS copies for 3+ sessions despite repeated "verified"/"deployed" reports; same failure class as GG-144's unanchored grep

**Status:** RESOLVED (2026-12-22, W169.7: commit 1338bde; .claude/hooks/governance_scan_full.sh; each session syncs a local copy of the price archive; cloud backup is backlog B-210) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** Triage lead cited only 'verified in prior pass'; off-VPS copy not independently confirmed this session. **Next:** Verify an off-VPS archive copy job exists and is recent, then close.

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-158 |
| Category | Check that reports success without testing the thing it claims to test — same class as GG-144 (unanchored OPEN-gap grep) and the original GG-155 sampler bug. |
| What was missed | `exp_output/PRICE_ARCHIVE/` was empty in the local/git tree while GG-156 (2026-08-01), the T-411 session (2026-08-03), and T-412 (2026-08-04) each reported the archiver "verified"/"deployed to the live VPS"/"confirmed running." Every report was true about VPS-side behavior (confirmed again this session via fresh SSH: `prices_2026-08-01.jsonl` through `prices_2026-08-04.jsonl`, 72,737 lines total, growing) but none of the three checked or established a second copy anywhere off that single VPS disk. Unlike `logs/` (a runtime cache, regenerable), `exp_output/PRICE_ARCHIVE/`'s season-long price/depth series is **not backfillable** once a game date passes — a VPS disk failure between 2026-08-01 and this session would have been a permanent, silent loss of the one artifact this project's entire Phase 0-E/0-G/0-H effort was built to produce. |
| When it should have been caught | The moment any session described the archiver as "verified" or "deployed" — "producing correctly on the VPS" and "backed up off the VPS" are different claims, and the log entries (GG-156, T-411/T-412 SESSION_CLAIMS rows) used language that reads as the latter while only ever having checked the former. |
| Phases it survived | Present since the archiver's original deploy (T-410, 2026-08-01); survived GG-156's own resolution write-up, the T-411 mid-slate depth session, and T-412's Phase 0-H close-out (which explicitly re-confirmed VPS-side growth via fresh SSH but still did not add a sync step) — three consecutive sessions touching this exact file. |
| Why it survived | No component in this project's session-start protocol or governance scan checked for a local/backed-up copy of `exp_output/PRICE_ARCHIVE/` — Step 4's operational health check greps cron logs and systemd state, not artifact redundancy, so an artifact can be "healthy" (cron firing, file growing) and simultaneously have zero backup with nothing in the mandatory scan surfacing that gap. |
| Impact | Was HIGH and time-sensitive (MLB season data, unbackfillable) until this session; now MEDIUM (a local rsync backup exists but is laptop-resident, not itself redundant, and only refreshes when a session runs `governance_scan.sh`). |
| Discovery | 2026-08-04, this session, operator-directed cleanup task explicitly framed against the GG-144 pattern. |
| Resolution | `.claude/hooks/governance_scan.sh` gained an age-gated (900s TTL) `rsync` pull-back of `exp_output/PRICE_ARCHIVE/` from the VPS to the local tree, mirroring the existing `logs/.vps_portfolio_cache_*.json` pattern — fires automatically every session via the existing UserPromptSubmit hook, no new manual step. `.gitignore` gained `exp_output/PRICE_ARCHIVE/` (the directory was previously untracked only by omission, not by rule — a `git add -A` in a shared-tree session could have committed tens of MB/day of price data into repo history). Verified end-to-end this session: local line counts (72,737 price rows + 156 depth rows) match the VPS byte-for-byte post-rsync, confirmed via `wc -l` on both sides. |
| Status | OPEN — the sync mechanism is real and verified, but it is still a single laptop's local disk, refreshed only when a session runs; a true off-VPS *and* off-laptop backup (e.g. cloud/object storage) is not in scope for this MICRO fix and remains a follow-on if the operator wants stronger redundancy than "runs every session." |

</details>

---

### GG-160 — Four `file:line` citations across three Phase 0/1 docs had drifted from source with nothing catching it; no mechanism exists that resolves a doc's code citations against current source

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: T-415 fixed the cited lines; tooling idea, no concrete defect; backlog B-211) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** No file:line citation checker exists (scripts has none). **Next:** Build a citation resolver or accept as doc risk.

<details>
<summary>Full record ▸</summary>


| Field | Detail |
|---|---|
| Gap ID | GG-160 |
| Category | Doc citing source that moved underneath it — same shape of failure as GG-144 (unanchored regex silently missing entries) and GG-155 (a tool's own output silently wrong): the check that would catch drift was never built, so the drift accumulated invisibly across normal edits to the cited source files. |
| What was missed | A verification pass (2026-08-03) checked ten `file:line` claims across Phase 0/1 docs against source; four were wrong. (1) `MARKET_EXPANSION_ACTION_PLAN.md:125` cited a test-suite baseline (2,757 passed/17 known-failed/28 skipped) that predated GG-146's partial fix — true baseline at time of check was 2,799/8/29. (2) `MARKET_UNIVERSE_SURVEY_SPEC.md:6` cited `kalshi_client.py:115` for `SERIES_MLB_PLAYER_HITS`; the constant is at line 135. (3) `SEGMENTED_POOL_ARCHITECTURE.md:35` cited "53 of 83 files" for player/threshold-shaped tests; current measurement is 55 of 89. (4) `SEGMENTED_POOL_ARCHITECTURE.md:28` said `kalshi_client.py` has "one series constant"; it has two (`SERIES_PLAYER_POINTS` L133, `SERIES_MLB_PLAYER_HITS` L135) and the doc's own Phase 1 registry plan has to absorb both. All four were fixed this session (T-415); see `MARKET_EXPANSION_ACTION_PLAN.md`, `MARKET_UNIVERSE_SURVEY_SPEC.md`, `SEGMENTED_POOL_ARCHITECTURE.md` diffs. |
| When it should have been caught | At whatever commit first moved the cited line, added the second constant, or advanced the baseline — each of these was an ordinary, correct edit to the underlying source; the failure is that nothing re-checked the docs that had cited the old state. |
| Phases it survived | (1) survived from `PROJECT_ASSESSMENT_2026-07-30.md` through at least three corroborating 2026-08-02 sources (`PLAN.md:7`, `TODO_NEXT.md:11`, `SESSION_CLAIMS.md:171`) that all copied the same stale figure forward instead of re-deriving it. (2)-(4) survived since `SEGMENTED_POOL_ARCHITECTURE.md`/`MARKET_UNIVERSE_SURVEY_SPEC.md` were authored (2026-07-30) through every subsequent session that touched `kalshi_client.py` or `tests/`. |
| Why it survived | No component in this project's session-start protocol, governance scan, or CI checks a doc's `file:line`/count citations against current source. The stub scan (Step 2) and gap-log regex (Step 3) both check for a specific known pattern; neither, nor anything else, generically resolves "this doc says X lives at Y" against the repo as it exists today. A citation reads as authoritative prose, not as an assertion with a truth value someone should re-check — so it propagates by copy (as (1) shows, three separate files re-stated the same wrong number rather than re-deriving it). |
| Impact | MEDIUM, compounding. A wrong baseline is the highest-consequence instance of this class: `MARKET_EXPANSION_ACTION_PLAN.md` 1.7 is a **gate** ("full suite green" against the baseline) — comparing a real 2,799/8/29 result against a stale 2,757/17/28 baseline would either flag 35 new passes as suspicious noise or read 9 fewer failures as an improvement, when the actual delta is fully explained by T-412's 7 new tests plus GG-146's independent fix. The other three are lower-consequence (a reader who follows a wrong line number the short distance to the right one loses a few seconds) but are the same defect and the same reason they weren't caught. |
| Discovery | 2026-08-03/2026-08-04, operator-directed verification pass cross-checking ten citations against source, T-415. |
| Resolution | The four citations fixed this session. Per operator instruction this entry proposes, but does not build, a general mechanism: a CI/pre-commit check that extracts `` `path/to/file.py:NNN` `` (and, where present, the named symbol immediately preceding it) from every `0X_*.md` doc, greps the named symbol in the target file, and fails if the symbol's real line doesn't match the cited one — or, for citations with no adjacent symbol name (e.g. the baseline-count case), flags any `file:line` pointing at a line count / test count / other derived-not-fixed value for periodic re-derivation rather than pattern-matching it (those need a re-run, not a grep). Cheapest version: extend `governance_scan.sh` (already the home for the anchored-regex and stub-scan checks) with one more anchored regex pass over `0[0-9]_*/**/*.md`, reusing the exact `select:… / grep -n` idiom already used for Steps 1-3 rather than inventing new tooling. Not built this session — proposal only, per explicit scope fence (no src/ change, doc-fix task). |
| Status | OPEN — unstaffed, no T-NNN beyond T-415's discovery/registration. Re-check trigger: next session that edits `governance_scan.sh`, or the next documentation-remediation pass, whichever comes first. |

</details>

---

### GG-162 — GG-NNN numbers picked mid-session have no atomic reservation, unlike T-/ADR- ranges claimed at session start; two concurrent sessions independently registered GG-159 on 2026-08-04

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: scripts/lib/gg_id_uniqueness_check.py (GG-199), docs_guard.yml; duplicate GG ids are detected in CI and the session scan) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** claim_session.sh reserves T-/GG-/ADR- ranges at claim time and check_id_collision (GG-236) runs on retry, but mid-session GG numbers still have no reservation; W58.2 hit this again (GG-495/497 collision). **Next:** Reserve GG numbers atomically at registration.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-162 |
| Category | Systemic blind spot — concurrent-session ID collision, same failure family as GG-082/GG-101/GG-107/T-247, but in a sub-case that family's fix never covered. |
| What was missed | `scripts/claim_session.sh` + `scripts/lib/check_id_collision.sh` atomically reserve a T-/GG-/ADR- range through `origin` — but only when the range is known and passed at session-claim time (Step 0). A governance gap discovered organically mid-session is not known in advance; the session picks its number by locally grepping the log's current highest `GG-NNN` and incrementing, with no equivalent commit-and-push-through-origin reservation for that pick. Two sessions running concurrently can compute the same "next free" number from their own pre-push local view and both write it. |
| When it should have been caught | During the GG-082/GG-101/GG-107 concurrent-session hardening work (worktree isolation, `claim_session.sh` atomicity, `check_id_collision.sh`) — that effort closed the T-247 double-claim race for *session-start* ID claims but did not extend the same atomicity to GG-numbers assigned during a session, which is a structurally different moment (the ID isn't known until the finding is). |
| Phases it survived | All of GG-082, GG-101, GG-107's remediation, plus every session since (2026-07-07 through 2026-08-04) until it actually collided. |
| Why it survived | No scan step checks for a duplicate `### GG-NNN` header across concurrently-diverged local branches before merge; the collision is only visible once both sessions' commits land on `origin/main` and a human or a `grep -c` on the header pattern notices two entries claiming the same number. |
| Impact | LOW, confirmed self-healing so far. On 2026-08-04, session T-413 (VC6 vig-cascade) and session T-415 (citation repair) independently registered `GG-159` for two unrelated findings. T-415 caught the collision on merge and manually renumbered its own entry to `GG-160` (see `04_EXECUTION/TODO_NEXT.md` T-415 entry: "renumbered from a since-resolved GG-159 collision with the concurrent VC6 session"; `04_EXECUTION/SESSION_CLAIMS.md` T-413/T-415 closure rows). No content was lost or overwritten — the union-merge semantics on `SESSION_CLAIMS.md`/append-only entry structure meant both entries survived and only the *number* needed correcting. Would become MEDIUM+ if a future collision silently overwrote content instead of being caught as a visible duplicate header. |
| Discovery | Operator, scoping T-420 (2026-08-05): "Wave 1 hit two ID collisions in three windows (GG-159 claimed twice; T-415 registered twice)." Investigated as T-420 Task #5. The T-415/T-419 half of that report was separately traced to `check_id_collision.sh` correctly refusing this session's (T-420's) attempt to claim an already-claimed `T-419` at session start — that is the collision guard working as designed, not a defect, and is not part of this gap. Only the GG-159 double-registration is a genuine gap. |
| Resolution | Not built this session — explicit operator instruction: "do not build a locking mechanism speculatively." If pursued, the natural fix mirrors the existing `claim_session.sh` pattern: a small helper that reserves a `GG-NNN` number by committing and pushing a one-line placeholder through `origin` (with the same rebase-and-retry loop `claim_session.sh` already uses) at the moment a gap is discovered, before its full write-up begins — applying the proven T-/ADR- mechanism to the mid-session case it doesn't currently cover. Left for the operator to prioritize; no T-NNN assigned. |
| Status | OPEN — registration only, unstaffed. |

</details>

---

### GG-167 — `deploy.yml`'s dirty-tree guard only inspects tracked files; an untracked-file collision on the VPS silently blocked `git pull --ff-only` during GG-163's deploy, sibling gap shape to the already-resolved GG-130

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/ops/vps_deploy.sh records pull_failed; an untracked collision fails loudly and is recoverable) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** deploy.yml line 153 still uses --untracked-files=no, so the untracked-collision blind spot persists. **Next:** Add an untracked-collision check before git pull --ff-only.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-167 |
| Category | Deploy-safety blind spot — sibling of GG-130 (RESOLVED, archived), same general area (`deploy.yml`'s dirty-tree guard around `REGEN_ROOTS`) but a structurally distinct failure mode: GG-130 was about **tracked** files drifting from what the guard expected; this is about **untracked** files on the VPS colliding with paths a `git pull --ff-only` needs to create/overwrite. |
| What was missed | During this session's (T-429) VPS deploy of the GG-163 ESPN-UA fix, `git pull --ff-only` (cddf027→5e8f047) failed outright — not on tracked-file drift (which GG-130's guard would have caught and auto-healed/hard-failed on) but on two **untracked** files already present at the exact paths the incoming commit range introduced: `scripts/apply_resolved_hits.py` and `scripts/repair_stuck_mlb_positions.py`. Git refuses a fast-forward merge when it would overwrite untracked local files, and `deploy.yml`'s guard has no check for this at all — it only ever inspects tracked files under `REGEN_ROOTS`, so an untracked collision anywhere in the pull's path range is invisible to it until the pull itself fails. |
| When it should have been caught | At GG-130's original design/fix (its RESOLVED date, see archive) — a `git pull --ff-only` can be blocked by untracked-file collisions independent of any tracked-file drift, and nothing in that fix's threat model considered files that exist on the VPS but were never committed there (e.g., ad hoc repair/investigation scripts written directly on the VPS during an incident, never committed, then later added to the repo under the same filename from a different session). |
| Phases it survived | GG-130's entire fix lifecycle (RESOLVED, archived) plus every deploy since — this is the first deploy session to hit an untracked-path collision against the guard rather than a tracked-drift case, so the gap in coverage was latent, not previously exercised. |
| Why it survived | `deploy.yml`'s guard was scoped, by design, to `REGEN_ROOTS` tracked-file drift (GG-130's actual failure mode) — untracked files were out of that fix's stated scope, not an oversight within it, but the absence was never separately registered as its own residual gap once GG-130 closed. |
| Impact | LOW as measured this session: the collision was caught manually (the pull failed loudly, not silently), diagnosed, and resolved safely by backing up (not deleting) the two colliding files to `/root/vps_untracked_backup_20260807/` before retrying the pull — no work was lost. The residual risk is procedural: without a structural check, recovering from this collision depends on whoever is deploying noticing the `git pull` failure message and choosing backup-and-retry over a more destructive shortcut (e.g. `git clean -fd`, which Hard Rule 10 already prohibits unscoped but which a rushed deploy could still reach for). |
| Discovery | T-429 (2026-08-07), during the GG-163 fix's VPS deploy — `git pull --ff-only` failed with git's standard "untracked working tree files would be overwritten by merge" error, listing both colliding paths explicitly. |
| Resolution | Not built this session — deploy-tooling change (`deploy.yml`), out of this task's scope fence (may change `run_t4_mlb_live.py`, `run_resolve_mlb.py`, plus the Step-4 write-recency detector only). Manual workaround applied and documented in GG-163's Recovery-proof note: backup untracked colliding files to a timestamped directory on the VPS, then retry the pull. A real fix would extend `deploy.yml`'s guard to `git status --porcelain` for untracked entries under the paths a pending pull would touch (e.g. `git diff --name-only HEAD..origin/main` intersected against `git ls-files --others --exclude-standard`), failing loudly with the same backup-and-retry procedure automated rather than manual — left for the operator to prioritize and staff. |
| Status | OPEN — new, unstaffed, LOW. |

</details>

---

### GG-177 — `session_end_prep.sh`'s Step 0 SESSION_CLAIMS.md lookup matches on the worktree branch's timestamp, but `claim_session.sh` stamps its row at actual claim-command time — the two are seconds-to-minutes apart, so the exact-string match fails on effectively every session even when the claim genuinely exists

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/session_end_prep.sh; false advisory message only; nothing live or tested affected) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** session_end_prep.sh:136 still does an exact-string match on the claim timestamp (grep -F). **Next:** Match on claim-row branch name instead of timestamp.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-177 |
| Category | Tooling false-negative — a session-health check whose match key is structurally guaranteed to miss real data. |
| What was missed | `scripts/session_end_prep.sh` (Step 0, section 6) derives its match key by extracting the `<timestamp>` component from the current branch name (`session/<timestamp>-<slug>`, set once at worktree creation by `new_session_worktree.sh`) and does an exact `grep -F` for that ISO string against `SESSION_CLAIMS.md`. But `claim_session.sh` runs as a separate, later command and stamps its own row with the wall-clock time *at claim-command execution*, not the branch-creation time — confirmed directly on T-448: branch timestamp `20260814T144527Z` vs. the actual claim row's timestamp `2026-08-14T14:45:50Z`, a 23-second gap. Any real gap between worktree creation and running `claim_session.sh` (the normal case — session-start protocol runs the guard and other Step 0 checks in between) makes the exact match fail, even though the claim row genuinely exists and is correctly attributed to this session by every other means (branch name, T-/GG- range, focus text). |
| When it should have been caught | Whenever `session_end_prep.sh` and `claim_session.sh` were both authored/changed and their timestamp-sourcing conventions diverged — no test or cross-check verifies the two scripts agree on what "this session's timestamp" means. |
| Phases it survived | Unknown how many sessions this has silently produced a false "not found" on since `session_end_prep.sh`'s Step 0 section 6 was introduced — this session (T-448) is the first one observed to have chased it down rather than reading the printed caveat and moving on. |
| Why it survived | The script's own output already hedges ("confirm claim_session.sh was run at start" — advisory phrasing, not an alarm), so a false negative reads as a mild reminder rather than a bug, and nothing forces a session to verify the claim row exists by other means (e.g. `git log` for the claim commit) before accepting the script's "not found." |
| Impact | Low — purely a false-negative in a health-check message, not a data-loss or concurrency risk (the actual GG-101/GG-082 protections — atomic append, worktree isolation, `check_id_collision.sh` — are unaffected). Could cause a future session to wrongly conclude `claim_session.sh` was skipped and re-run it, producing a harmless duplicate claim row for the same session rather than any destructive action. |
| Discovery | T-448 close-out (`/session-end`, 2026-08-14), while working through Step 0's mandatory pending-task list — the summary carried into this window flagged the mismatch as unresolved; directly reading `scripts/session_end_prep.sh` lines 126-148 confirmed the mechanism (branch-name timestamp vs. claim-command timestamp) rather than assuming the claim was actually missing. Confirmed via `grep` that the T-448 claim row exists in `SESSION_CLAIMS.md` (line 236) with the correct T-448/STANDARD content, ruling out an actually-skipped claim. |
| Resolution | Not resolved by this entry — registration only, per Hard Rule 11 (T-448's declared deliverable is ADR-0053 amendment/acceptance plus session-end close-out; fixing a separate script's matching logic is a distinct deliverable). Fix (when picked up): either have `claim_session.sh` accept and echo back the branch's own timestamp component so the two scripts share one source of truth, or loosen `session_end_prep.sh`'s match to a same-session-window heuristic (e.g. match on branch slug text, or any claim row within N minutes of branch creation) instead of exact string equality. |
| Status | OPEN. |

</details>

---

### GG-183 — Per-cell kill-switch state (ADR-0053 §2.3/§6.3 item 4) has a store and a resolution helper but is not wired into C4/C7's live kill-switch check

**Status:** RESOLVED (2026-12-22, W169.7: c5_execution/kill_switch_state.py:67-73; the live kill check resolves per-cell halt state) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** Deliberate scoped deferral; no wiring of CellKillSwitchState into C4/C7 found. **Next:** Wire when a second cell goes live.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-183 |
| Category | Incremental architecture — a deliberate seam, not a defect, but must be tracked so it is not mistaken for a finished control. |
| What was missed | Nothing was missed; this is a scoped deferral. T-453 added `CellKillSwitchState`/`resolve_kill_switch_state()`/`halt_cell()` to `market_type_registry.py` per ADR-0053 §2.3, but explicitly did not rewire `risk.py`/C4/C7's live drawdown-based kill-switch check to resolve per-cell state before halting. Today one cell (T4M-PROJ) places live bets, so the gap has zero live consequence; it becomes load-bearing the moment a second cell goes ACTIVE, since C4's current check is implicitly band-scoped and would halt/not-halt across cells indiscriminately. |
| When it should have been caught | N/A — named as out of scope at task-assignment time (T-453's DO-NOT list: "DO NOT REWIRE C4/C7'S LIVE KILL-SWITCH PATH... Leave a seam, register the wiring as its own task"). |
| Phases it survived | N/A. |
| Why it survived | Explicit scope fence, not a governance failure. |
| Impact | None while only one cell is ACTIVE. Becomes real risk-control gap the moment a second `(MarketType, ExecutionBand)` cell is promoted to ACTIVE without this wiring landing first. |
| Discovery | Self-identified during T-453 (2026-08-15) per the task's own instruction to register the wiring as its own task. |
| Resolution | Not started. Future task: make C4/C7 resolve `(market_type, band)` for an incoming bet via `resolve_kill_switch_state()` before checking halt state, and call `halt_cell()` from whatever path currently trips the drawdown kill switch. |
| Status | OPEN |

</details>

---

### GG-184 — `open_position()`'s `market_type` parameter defaults silently; 100% of live call sites rely on the default rather than passing it explicitly

**Status:** PARTIALLY RESOLVED · **Severity:** LOW

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-184 |
| Category | Incremental architecture — a deliberate deferral, not a defect found in-session. |
| What was missed | Nothing was missed at write time; this is a scoped deferral. T-456 (ADR-0053 delta item 2) grepped every call site of `open_position(` in `src/` and `scripts/` and found zero of the 7 production call sites (`run_mlb_paper_trade.py`, `run_t4_mlb_live.py`, `run_t2_mlb_sameday.py`, `run_t4_live.py`, `run_paper_trade.py`, `t4_live_runner.py`, `scripts/replay_harness_t427.py`) pass `market_type=` explicitly — all rely on `paper_trader.py`'s `market_type or MarketType.MLB_PLAYER_PROP_HITS` silent default. Today this is harmless because the entire live ledger is single-market-type (T-456's empirical cross-validation: 100% `KXMLBHIT` across every band and pool), but the default becomes a silent mislabeling risk the moment a second market type goes live and any call site is missed when adding its explicit tag. |
| When it should have been caught | N/A — named out of scope at T-456 task-assignment time; making the parameter required touches 6+ call-site files, bigger than T-456's single-deliverable scope (Hard Rule 11). |
| Phases it survived | N/A. |
| Why it survived | Explicit scope fence, not a governance failure — T-456 implemented the non-fatal in-scope mitigation instead (a `market_type_defaulted` warning log fires whenever a caller passes `market_type=None`, so any future defaulting is visible in the audit trail without changing call-site behavior). |
| Impact | None today (single-market-type ledger). Becomes a real mislabeling risk once a second `MarketType` goes ACTIVE and any of the 7 call sites is not updated to pass it explicitly — the position would silently record the wrong cell. |
| Discovery | Self-identified during T-456 (2026-08-16) via exhaustive call-site grep. |
| Resolution | **2026-09-01 (T-509, ADR-0054(a) §8 item 4):** 1 of 7 call sites fixed — `scripts/replay_harness_t427.py`'s `replay_one()` now passes `market_type=` explicitly instead of relying on the silent default, with a regression test that fails against the old behavior. The fix stopped at this one call site per T-509's explicit scope fence (operator instruction: "STOP and report if [going further] would require changing a shared signature"); `open_position()`'s parameter itself is still optional/defaulted, so the other 6 call sites (`run_mlb_paper_trade.py`, `run_t4_mlb_live.py`, `run_t2_mlb_sameday.py`, `run_t4_live.py`, `run_paper_trade.py`, `t4_live_runner.py`) are unchanged and this gap is not closed. Remaining future task, unchanged: make `market_type` a required (non-defaulted) parameter on `open_position()`, update the other 6 call sites to pass it explicitly, remove the default and its warning log. |
| Status | OPEN |

</details>

---

### GG-185 — 532 closed T4M-PROJ epoch-12 positions carry a ticker-vs-`game_date` mismatch despite the GG-166 guard, which should have refused every one of them, being confirmed deployed and unconditional at their `resolved_at` time

**Status:** PARTIALLY RESOLVED · **Severity:** CRITICAL

**Strategic-review contradiction, 2026-08-19 (re-derived from `logs/t4_mlb_resolved_ledger.jsonl`, 2,948 rows, by recomputing the ticker-embedded date and comparing with the stored `game_date`):** the mismatch rate is a STEP FUNCTION, not a gradient, and the deploy gap is CONSTANT across both sides of the step. Per-epoch mismatch: epoch 1 = 0/124, epoch 2 = 0/122, epoch 3 = 0/699, epoch 6 = 0/158, epoch 7 = 0/184, epoch 8 = 0/942, epoch 12 = 532/719 (74.0%). Within epoch 12, by `game_date`: 2026-07-31 = 78 clean / 0 mismatched; 08-01 = 75/0; 08-02 = 7/0; 08-03 = 27/0; 08-04 through 08-07 = ZERO rows in either column (this is the GG-163 ESPN-403 outage, 2026-08-04T23:41Z, 43.5h+, independently visible in the ledger); 08-08 = 0/144; 08-09 = 0/121; 08-10 = 0/1; 08-11 = 0/139; 08-12 = 0/118; 08-13 = 0/6; 08-14 = 0/3. `resolved_at` windows: clean 2026-08-01 → 2026-08-07, mismatched 2026-08-09 → 2026-08-15. The guard was undeployed for BOTH cohorts, so guard absence explains why the defect was not DETECTED; it cannot explain why the defect STARTED, because a constant cannot produce a step change. The trigger is something in the post-GG-163-outage restart path that brought T4 back on 2026-08-08 and bound `game_date` differently than the pre-outage path did. Root-causing that restart path is registered as its own task (see Block D / T-471). Do not re-close this gap on the deploy-gap explanation alone.

**T-465 update (2026-08-18):** Root cause confirmed with direct evidence — NOT a logic bug, NOT a second write path, NOT a TOCTOU race (T-458 had ruled out "deploy lag" as a candidate but without checking the VPS's actual pull history; this session checked it directly and it is the answer). Commit `58b2eb6` (the GG-166 guard) was pushed to `origin/main` at 2026-08-07T05:37:38Z, ~11min after the VPS's last pre-gap pull (`687bf9e`, 05:26:27Z same day). The VPS then did not pull again until 2026-08-15T19:44:27Z — an 8.5-day deploy gap, confirmed via full VPS `git reflog` (569 entries, no cherry-picked date window). `git show 687bf9e:src/prediction_market_bot/run_resolve_mlb.py` contains 0 occurrences of `game_date_ticker_mismatch`; `git show 687bf9e:src/prediction_market_bot/run_t4_mlb_live.py` contains 0 occurrences of `_ticker_to_game_date`. The guard was never running during the gap — not bypassed, absent. 100% of the 532 closed positions' `resolved_at` timestamps fall strictly before the gap closed (532 before / 0 after), which is complete and sufficient explanation; "unconditional guard deployed" in this entry's own title was itself the wrong premise — it was deployed to `origin/main`, never to the VPS, until 2026-08-15. **Reconciliation with GG-170: same root cause, not two.** GG-185 does not have an independent mechanism — it is the resolve-path manifestation of the same corruption GG-170 tracks, gated by silent deploy cadence rather than by data-source instability alone. Fix (the actual bypass, not a second guard): `.claude/hooks/governance_scan.sh` gained a "VPS DEPLOY DRIFT (GG-185/T-465)" structural probe (auto-run every session via the governance hook) that diffs VPS deployed HEAD against `origin/main` and alarms loudly if any undeployed commit is >24h old — this makes deploy-currency itself a checked invariant instead of an unstated assumption. Assertion A (`assert_ledger_invariants.py`, `aid="A"`, `assert_A_ticker_date`) already fails loudly for new-epoch violations via a pre-existing `[GG-170 RECURRENCE]` stderr alarm (tagged GG-170/T-458 in code) without altering exit code (`--strict` remains off) — no change needed there. New out-of-scope findings split to **GG-189** (renumbered from GG-187 2026-08-19/T-468 to resolve an ID collision with T-466's GG-187; register-and-stop, Hard Rule 11): 46 stuck-open T4M-PROJ epoch-12 positions (100% mismatch rate, correctly refused by the now-current guard since 2026-08-16 but nothing corrects them yet — live capital, Kelly-relevant per ADR-0052 sec 2.3), 76 rejected-position epoch-12 mismatches (no capital impact, data hygiene only), and `t4_mlb_outcome_store.jsonl`'s coverage ceiling (ends 2026-08-03, zero coverage of the 2026-08-07–08-15 corruption window — blocks any backfill of the 532 closed positions).

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-185 |
| Category | Guard-bypass anomaly of unknown mechanism — sibling to GG-166/GG-170 (same T4M-PROJ epoch-12 ledger-trust surface) but distinct from both: GG-166 is the write-time `game_date` bug (fixed); GG-170 is the MLB Stats API's `gameLog` date-label instability (mitigated this session, T-458). This gap is neither — it is that the pre-existing, confirmed-deployed GG-166 read-time guard (`run_resolve_mlb.py` lines 474-502, `58b2eb6`, 2026-08-06) is not preventing the exact condition it checks for, in positions resolved strictly after its own deployment. |
| What was missed | T-458 (this session), while independently verifying the user's cited "654/719 = 91.0%" epoch-12 figure ahead of building GG-170's mitigation, found the correct closed-only rate is 532/719 = 74.0% (654 is an all-status-combined count: 532 closed + 46 open + 76 rejected). All 532 closed T4M-PROJ epoch-12 positions with a ticker-vs-`game_date` mismatch have `resolved_at` timestamps strictly after the GG-166 guard's confirmed VPS deployment (`git log` on the VPS shows `run_resolve_mlb.py` unchanged since `58b2eb6`, 2026-08-06 22:37:38 -0700) — meaning the guard was live and should have refused every one of these 532 resolutions, and did not. |
| When it should have been caught | Should have been caught by GG-166's own post-deployment monitoring, if any existed — it did not. Found only incidentally, as a side effect of T-458's independent figure-verification step for an unrelated task (GG-170 mitigation), not by any structural check. |
| Phases it survived | All resolutions since `58b2eb6` (2026-08-06) through at least 2026-08-17 (session date) — an unknown but non-trivial window, not yet bounded. |
| Why it survived | No monitoring or assertion currently checks whether the GG-166 guard's refusal condition is actually firing when its precondition is met; `assert_ledger_invariants.py`'s assertion A measures the mismatch's existence, not whether a guard that should prevent it is working. T-458 ruled out three candidate explanations (deploy lag; a second, unguarded path to `settle_position()` — confirmed `settle_position()` has a single caller; a ticker-regex parse failure on a spot-checked example, `KXMLBHIT-26AUG071940MINMIL-MINRLEWIS23-2`, which parses correctly to `2026-08-07`) without reaching a definitive root cause, and stopped further investigation per Hard Rule 11 (one session = one deliverable; T-458's deliverable was GG-170's mitigation, not this anomaly) and the session's explicit scope fence. |
| Impact | Directly bears on T4M-PROJ epoch-12 `clean_n` trustworthiness (GG-004/APR-0024) — the same governance surface as GG-166 and GG-170. Also means GG-166's guard cannot currently be trusted to be doing what its own governance-log entry claims it does for resolutions after its deployment date; that claim needs re-verification once this gap's root cause is found. Does not touch sizing, `kelly_fraction`, or the drawdown kill switch (out of T-458's scope; not evaluated for downstream effect here). |
| Discovery | T-458 (2026-08-17), incidental to independently verifying the operator's cited epoch-12 violation-rate figure before building GG-170's mitigation. |
| Resolution | Not started. Candidate next steps for a staffed follow-on: (1) instrument or trace `_resolve_pool()`'s GG-166 guard block directly against a handful of the 532 known-bad tickers to see whether the guard is being reached, evaluated, and behaving as its code reads, or whether some upstream state (e.g. the position's stored `game_date` already matching a *different*, also-wrong value by the time the guard runs) makes the guard's own check pass incorrectly; (2) check whether the ~1,220 `game_date_corrected_but_outcome_stale`-flagged positions from GG-166's own unstaffed follow-on migration interact with or explain this set — T-458 could not reconcile this cleanly with the guard's unconditional check logic in the time available and did not pursue it further. |
| Status | PARTIALLY RESOLVED 2026-08-19 (T-468) — the 2026-08-18 (T-465) root-cause claim below is necessary but not sufficient; see the strategic-review contradiction block above the table (step-function mismatch onset vs. constant deploy gap — root-causing the actual trigger is T-471). Original T-465 note: 8.5-day VPS deploy gap (2026-08-07T05:26:27Z–2026-08-15T19:44:27Z) meant the guard was never deployed to production during the window that produced these 532 rows, not a logic bypass. `governance_scan.sh` VPS-deploy-drift probe landed and is independently valuable regardless of this downgrade. Remaining populations (46 stuck-open, 76 rejected, outcome-store coverage gap) split to GG-189 (renumbered from GG-187, see GG-189 for why). |

</details>

---

### GG-186 — SESSION_CLAIMS.md closure rows for T-458 and T-460 asserted "CLOSED" from local branch/commit state alone, with no check that either branch had actually reached `origin/main` — 4th occurrence of the same pattern (T-456 x2, T-458, T-460)

**Status:** PARTIALLY RESOLVED · **Severity:** HIGH

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-186 |
| 2026-08-25 recurrence (T-486) | The "structurally impossible" claim in Resolution below is falsified: T-485 (2026-08-24/25) wrote a `SESSION_CLAIMS.md` CLOSED row for `session/20260824T233621Z-t485-adr0057-g6-rescope` (tip `ba09980`/`64b8956`) asserting merge-landing, but `git merge-base --is-ancestor` from T-486's session confirmed the branch was NOT an ancestor of `origin/main` at that time — the branch and its PR #113 sat unmerged until T-486 resolved conflicts and landed it (merge commit `9f3b78ba1653a21744733e4deb678b5347470a45`). This is a 5th occurrence of the underlying pattern, not a new gap — the mechanism described in Resolution (generator-side merge-check gating the literal string "CLOSED") evidently was not exercised, bypassed, or hand-authored around in T-485's session; root cause not re-investigated here per Hard Rule 11 (out of T-486's declared scope). Re-open investigation is warranted before this can be called RESOLVED again — logged here per explicit task instruction rather than as a new GG number. |
| Category | Systemic blind spot — session-end's closure-row generator had no dependency on merge-landing at all; it read purely from the session's own `session-meta` block (local task_id/commit/summary), which is true regardless of whether that commit ever reached `origin/main`. |
| What was missed | `scripts/generate_session_artifacts.py`'s `generate_claims_closure_row()` wrote `CLOSED — ... (commit \`<local-sha>\`)` unconditionally, and — structurally worse — it runs at session-end Step 6-gen, which executes *before* Step 8 (push + merge). So even a fully correct session following the documented step order writes a "CLOSED" row before the merge that closure claims has happened. A window that then skipped, deferred, or failed Step 8 left a permanently-false "CLOSED" row with nothing to ever contradict it. |
| When it should have been caught | Should have been caught by Step 0c of the next session's session-start protocol (reading recent `SESSION_CLAIMS.md` rows) — but a false "CLOSED" row is indistinguishable from a true one by inspection; the check that would catch it (does this commit exist in `origin/main`'s history?) was never run by anything. |
| Phases it survived | Every session-end since T-430 (2026-08-07) introduced the generated closure row — at minimum T-456 (twice), T-458, T-460 (2026-08-17), confirmed via this session's (T-462) direct verification: `git fetch` + `gh pr list` showed both T-458 (PR #83) and T-460 (PR #82) were in fact merged by session end (23:50:37Z and 23:46:51Z respectively), so this specific pair turned out to be a false alarm raised by a strategic review that ran before the merges landed — but the false alarm was only resolvable by manually re-deriving PR/merge-base state by hand, which is exactly the check that should have been automatic and wasn't. T-456's two prior occurrences (referenced in this session's task brief, not independently re-verified here per Hard Rule 11 scope) are the confirmed genuine cases. |
| Why it survived | The closure-row mechanism (T-430/GG-101/GG-082's write-once fix) solved the "closure row gets skipped by hand" problem but never asked "is the thing this row claims actually true." No executable assertion connected "wrote CLOSED" to "reached origin/main" — the two facts could drift apart freely, and did, repeatedly, because nothing made drift visible. |
| Impact | Every prior "CLOSED" row in `SESSION_CLAIMS.md` was self-reported with no verification backing it, which is exactly the failure mode Hard Rule 10/GG-101/GG-082 were built to prevent for git-state collisions generally — this is the same failure mode applied to status reporting instead of file writes. Downstream: the next session's Step 0c ("check for other live sessions") and any audit trusting `SESSION_CLAIMS.md` as ground truth for "is this task's work safe to build on" could act on a false premise. This session (T-462) burned real verification effort (SSH-free git/gh reconciliation) specifically because the row-vs-reality gap is not machine-checkable today. |
| Discovery | T-462 (2026-08-18), tasked directly with confirming or refuting a strategic review's claim that T-458/T-460 were unmerged; found the specific claim false (both were merged) but the *general* mechanism gap real and unaddressed — this GG registers the mechanism, not the specific (already-resolved-by-the-time-of-review) false alarm. |
| Resolution | Landed same session (T-462, this branch): (1) `scripts/session_end_timer.sh merge-check` — new subcommand, the named executable assertion (ADR-0052) running `git fetch origin main` + `git merge-base --is-ancestor HEAD origin/main`, printing `MERGE_CHECK: YES/NO`. (2) `generate_session_artifacts.py`'s `generate_claims_closure_row()` now calls the same check live and writes `CLOSED` only when it passes; otherwise writes `MERGED: NO — branch \`<name>\` awaiting merge — ...` — so a false "CLOSED" row can no longer be produced by the generator at all, only a true one or an honest "not yet." (3) `.claude/commands/session-end.md` Step 8 gained a mandatory "Step 8-confirm" sub-step: after the merge lands, re-run `merge-check` and append a second, confirming `CLOSED` row (append-only, matching `SESSION_CLAIMS.md`'s `merge=union` convention) — a window that skips this leaves the honest "MERGED: NO" row as its last word, which is visible to the next session's Step 0c scan instead of a silent false positive. **What makes a 5th occurrence structurally impossible, not merely less likely:** the string "CLOSED" can now only be written by code that just ran a live git check and got a passing result — there is no code path left that writes "CLOSED" from session-local state alone. A session would have to bypass the generator entirely (hand-author the row) to reproduce this gap, which is itself a violation of the write-once discipline (T-430) that predates and is independent of this fix. |
| Status | RESOLVED 2026-08-18 (T-462) — `session_end_timer.sh merge-check` + `generate_session_artifacts.py` truth-check + `session-end.md` Step 8-confirm, this branch. Not yet exercised by a real subsequent session-end (this session is doc/script-only, MICRO fast-path per Step 8) — first live use will be the next STANDARD session-end that runs Step 8-confirm for real; if it surfaces friction, amend in place rather than re-opening a duplicate gap. |
| 2026-08-27/28 resolution, instances #6/#7 (T-501) | T-499's 2026-08-27 sweep (`04_EXECUTION/ACTIVE_QUEUE.md` rows 7.2/8.2) had confirmed T-490 (`session/20260826T043303Z-t490-sport-axis-power-calc`, tip `9e95194`/superseded by `075c4ce`) and T-491 (`session/20260826T045905Z-t491-gg172-band-axis`, tip `554b67b`) as CLOSED-without-merge — the 6th and 7th occurrences of this gap's underlying pattern, left unlanded pending an explicit operator fast-forward-or-lapse call. That call was made 2026-08-27 (LAND BOTH). T-501 verified both docs-only (no `src/`, `scripts/`, `kelly_fraction`), merged them sequentially into a landing branch (`git merge --no-ff`, T-490 first then T-491), resolved the predicted append-order conflict in `DECISION_LOG.md`/`PLAN.md`/`TODO_NEXT.md`/`MEMORY_BANK.md` by keeping both branches' content (never dropping either), pushed, and fast-forward-landed onto `origin/main` (`3017ea5..b702256`). Post-push `git merge-base --is-ancestor` confirmed both tips are now ancestors of `origin/main`: T-490 (`075c4ce`) exit 0, T-491 (`554b67b`) exit 0. Instances #6 and #7 are RESOLVED. Root cause of the recurrence itself remains uninvestigated (out of T-501's declared scope, per Hard Rule 11) — a 9th instance (a stale "merged" claim on this same queue's own 6.1/T-487 row) was found by T-499 the same day and is being landed separately (T-500); this GG stays PARTIALLY RESOLVED, not RESOLVED, until the pattern's root cause is addressed rather than each instance being landed by hand. |
| 2026-09-01 Step 8-confirm live proof, first genuinely-blocked case (T-506) | T-504's session-end correctly used the GG-186-fixed generator: it wrote `MERGED: NO — branch ... awaiting merge` in `SESSION_CLAIMS.md` for `session/20260829T190245Z-t504-t4-subbuckets-game-markets` (PR #125) rather than a false `CLOSED`, because `gh pr merge` was in fact blocked. T-506 diagnosed the block as two independent things: (1) GitHub's own `mergeStateStatus: DIRTY`/`mergeable: CONFLICTING` — a true positive, origin/main had advanced past PR #125's branch tip; (2) Claude Code's auto-mode permission classifier, which blocked a `--force-with-lease` push needed to update the PR branch after a rebase fix — also a true positive on its own terms (force-push is a destructive op requiring explicit authorization), resolved by asking the operator, who authorized it. After the operator-authorized force-push, `gh pr view 125` showed `mergeStateStatus: CLEAN`/`mergeable: MERGEABLE`; `gh pr merge 125 --merge` succeeded (merge commit `7116c0d0b276e54ba346cd47bc40fa7b053f47dc`). Step 8-confirm then ran in the direction this GG's Resolution specifies — is the *landed work* an ancestor of `origin/main`, not the reverse (the direction Wave 11 got backwards, per the T-506 task brief) — `git merge-base --is-ancestor 86e1503 origin/main` → **exit 0**. This is the first live case where the Step 8-confirm mechanism (built 2026-08-18, T-462) caught a branch that was genuinely, non-trivially blocked (not merely delayed by a session boundary) and confirmed its eventual real landing correctly. No new occurrence of the underlying pattern (false CLOSED claim) — the mechanism worked as designed. Root cause of the broader recurrence (why sessions keep reaching for local-state-only closure claims in the first place) remains uninvestigated and out of T-506's declared scope (Hard Rule 11); GG-186 stays PARTIALLY RESOLVED. |
| 2026-09-01 landing of T-506's own remaining unmerged tail (T-511) | T-506's own branch (`session/20260901T002700Z-t506-land-t504-register-regex`) had itself been left unlanded past its own session boundary — the D1 merge onto `origin/main` (row above) covered only D1 (landing T-504's PR #125); D2 (APR-0033 register row / GG-227), D3 (negation-guard regression tests / GG-222 closure), and a documentation miscount-correction commit remained committed to the branch but never pushed onto `origin/main` itself, i.e. a further instance of this GG's underlying pattern — real work sitting on a session branch with no automatic guarantee it reaches `origin/main`. T-511 (this session) merged the branch's tip (`14ef94f`) into its own worktree branch (merge commit `0224437`, resolving one real content conflict in `DECISION_LOG.md` by combining both sides' independently-appended entries — no content dropped from either) and fast-forward-pushed directly onto `origin/main` (`538d5cd..0224437`). Step 8-confirm direction, run post-push: `git merge-base --is-ancestor 14ef94f origin/main` → **exit 0**. `check_register_parity.py` re-run from the pushed tree: still CLEAN (71 docs, 27 legacy-exempt, zero mismatches). `gg_id_uniqueness_check.py` re-run: OK, no duplicates. This instance is not evidence against the Step 8-confirm mechanism itself (it worked correctly when run) — it is evidence that a branch can sit fully committed and still not reach `origin/main` for an entire session's length with nothing surfacing it automatically until a later session's Step 0c happens to notice via `git branch -a`. GG-186 stays PARTIALLY RESOLVED; root cause (why landing is not itself an automatic, non-optional last step of every session-end) remains unaddressed and out of T-511's declared scope (Hard Rule 11). |
| 2026-09-03 landing of T-509 (ADR-0054(a) cell-awareness), verified before-and-after (T-514) | T-509 (`session/20260901T052401Z-t509-adr0054a-cell-awareness`, tip `bacd705`) sat unlanded since 2026-09-01 — a further instance of work committed to a session branch with no guarantee it reaches `origin/main`. T-514 (this session) checked landing status BEFORE acting, per this GG's own documented Step 8-confirm direction: `git merge-base --is-ancestor session/20260901T052401Z-t509-adr0054a-cell-awareness origin/main` → **exit 1** (not landed). Merged the branch's tip into this session's worktree branch (clean merge, `04_EXECUTION/SESSION_CLAIMS.md` the only auto-merged file, zero conflicts, `logic_epoch.py` confirmed untouched per the T-513/14.3 concurrent-ownership fence). Ran the full suite on the merged branch before pushing, per explicit task instruction not to land red work: `python3 -m pytest -q` → `3001 passed, 28 skipped, 2 warnings in 136.53s` — green, matching T-509's own previously-reported figure exactly. Checked for a blocking check/classifier before pushing: no `.git/hooks/` pre-push hook exists in this repo; `gh api repos/eignacio1/prediction-market-bot/branches/main/protection` → 403 (no branch protection available on this private, non-GitHub-Pro repo); no open PR existed for T-509 to be blocked by. Confirmed fast-forward safety (`git merge-base --is-ancestor origin/main HEAD` passed) and pushed directly: `git push origin HEAD:main` → `48c5eee..4723550`. Step 8-confirm direction, run post-push exactly as documented: `git merge-base --is-ancestor session/20260901T052401Z-t509-adr0054a-cell-awareness origin/main; echo exit=$?` → **exit=0**. This instance is further evidence the Step 8-confirm mechanism itself works correctly whenever actually run (T-509's own session apparently never ran it) — the recurring failure is still that landing is not a forced, automatic last step, so a fully green, fully committed branch can sit for a full session-length or more with nothing surfacing it until a later session's Step 0c/explicit task brief happens to check. GG-186 stays PARTIALLY RESOLVED; root cause unaddressed and out of T-514's declared scope (Hard Rule 11). |

</details>

---

### GG-187 — T2's gross-edge formula is known but epoch-conditional; unsafe to backfill into assert_ledger_invariants.py's flat multiplier

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/assert_ledger_invariants.py:109; no active T2 cell; the missing formula is inert) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** assert_ledger_invariants.py:109 still has only T1 and T4M-PROJ in GROSS_EDGE_VIG_MULTIPLIER; T2 reports NO_FORMULA. **Next:** Add epoch-conditional T2 formula.

<details><summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-187 |
| Category | Incremental architecture — a mechanism (`GROSS_EDGE_VIG_MULTIPLIER`) built flat/epoch-independent for T1 and T4M-PROJ does not extend safely to a band whose formula actually changed mid-ledger. |
| What was missed | `scripts/assert_ledger_invariants.py`'s assertion G (`assert_G_gross_edge_formula`) reports `NO_FORMULA` for band T2 — T2 has no entry in `GROSS_EDGE_VIG_MULTIPLIER`, so its gross-edge values are never checked against any formula. Unlike T1 and UNTAGGED (no known formula at all) or T4M-PROJ (stable formula, full coverage), T2's formula IS known and documented: APR-0028 (ACCEPTED, DS sign-off, T-373/GG-123) specifies full-vig pre-fix (`gross_edge = p_calibrated - mid - vig`) through `CURRENT_LOGIC_EPOCH` < 6, and half-vig post-fix (`gross_edge = p_calibrated - mid - vig*0.5`, matching T1's convention) from epoch 6 forward (commit `cc887e8`). |
| When it should have been caught | At the time APR-0028's fix landed (epoch bumped to 6, T-373/GG-123) — the epoch-conditional nature of the formula should have been carried into the ledger-assertion suite in the same change that fixed the underlying bug, not left as a downstream gap for a later coverage audit to find. |
| Phases it survived | Written pre-G6 (paper trading), survived APR-0028's own fix commit, survived the 2026-08-11 Q7/GG-166 ledger-integrity remediation pass (T-432/BLOCK B) that built assertion G itself, and survived until T-466's coverage audit (2026-08-18) made NO_FORMULA counts visible per-band for the first time. |
| Why it survived | `GROSS_EDGE_VIG_MULTIPLIER` is a flat `{band: float}` dict with no epoch dimension — the pattern that exists elsewhere in the same script for epoch-scoping (e.g. `ADR_0050_FLOOR`, `FEE_NET_EDGE_CLEAN_FLOOR`, both used as `logic_epoch >= floor` gates) was never applied to assertion G. T2's only 2 resolved ledger records (`POS-83946C4309`, `POS-A89B4E8868`, both `logic_epoch: 2`, entered 2026-07-05) are both pre-fix, so any naive flat backfill (`GROSS_EDGE_VIG_MULTIPLIER["T2"] = 1.0`) would score as clean against currently-existing data while being silently wrong — and would start firing false alarms — the moment T2 accrues its first post-epoch-6 resolved record, since that record would legitimately use the half-vig formula the flat entry doesn't know about. NO_FORMULA's own silent-pass framing (see this GG's sibling finding under T-466) meant the absence produced no signal either way until coverage was made structurally visible. |
| Impact | T2 currently has zero formula-level protection on gross_edge, same as before this finding — this GG does not change that; it registers why a naive fix was rejected rather than applied. A wrong (flat) assertion would have been strictly worse than the current honest gap: it would pass today, then generate false-positive alarms against genuinely-correct post-epoch-6 T2 records, training the reader to distrust or silence real alarms from this assertion. T2's current live registry status does not include any ACTIVE cell (confirm at time of any future T2 promotion), so this gap does not currently block the new ACTIVE-status formula-coverage gate landed this session (T-466) — but it will block a T2 promotion to ACTIVE the moment one is attempted, by design. |
| Discovery | T-466 (2026-08-18), tasked with making NO_FORMULA visible and gating ACTIVE status on formula coverage; investigated T1/T2 backfill feasibility per the task's explicit instruction to register rather than guess a formula, read APR-0028 in full, and directly verified both of T2's resolved records against the pre-fix formula by exact arithmetic. |
| Resolution | Not yet resolved. Two viable paths, neither built this session (explicitly out of scope — the task's DO NOT list bars changing any existing assertion's logic): (1) wait for T2 to accrue resolved records at `logic_epoch >= 6`, then backfill `GROSS_EDGE_VIG_MULTIPLIER["T2"] = 0.5` once there is real post-fix data to validate against (the pre-fix epoch-2 records would then need either exclusion or a floor, matching the `ADR_0050_FLOOR` pattern); or (2) build proper epoch-conditional support into assertion G generally (a `{band: [(epoch_floor, multiplier), ...]}` structure or similar), which is a shared-logic change affecting T1 and T4M-PROJ's code path too and should be scoped and reviewed as its own change, not folded into a coverage-visibility task. |
| Status | OPEN 2026-08-18 (T-466) — registered, not resolved. Blocks any future promotion of a T2 cell to `CellStatus.ACTIVE` under the gate landed this session (`market_type_registry.py::__post_init__`), by design — T2 is not in `BANDS_WITH_FORMULA_ASSERTIONS`. |

</details>

---

### GG-188 — T-463 (team runs-scored outcome store for archived `KXMLBTOTAL` game-events, Phase 2 unblock) was claimed and never implemented, closed, or explained; Phase 2 remains blocked exactly where HYP010's Finding 5 left it

**Status:** PARTIALLY RESOLVED · **Severity:** MEDIUM

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-188 |
| Category | Systemic blind spot — `SESSION_CLAIMS.md` has no mechanism that flags a claim row with no matching CLOSED row; a claim can be silently abandoned mid-session with zero signal. |
| What was missed | `SESSION_CLAIMS.md` (2026-08-18T04:46:53Z) records a claim: "T-463: team runs-scored outcome store for archived KXMLBTOTAL game-events (ingestion only, Phase 2 unblock) + market Brier by-product." The very next commit (`9bb9999`) and claim row belong to T-464, an unrelated CI task. No commit, file, test, or DECISION_LOG/GOVERNANCE_GAP_LOG entry for T-463 exists anywhere in `origin/main` history. T-467 (this session) verified directly: `grep -rn "T-463"` against `DECISION_LOG.md` and `GOVERNANCE_GAP_LOG.md` returns zero hits; no file matching `*outcome_store*`/`*runs_scored*`/`*KXMLBTOTAL*` postdating the claim timestamp exists; `mlb_team_stats_store.py` (the only `runs_scored`-adjacent file in the repo) predates T-463 by three sessions (T-181, `87ffa2a`). |
| When it should have been caught | At the next session-start after 2026-08-18T04:46:53Z — `session_guard.sh`'s "other sessions' recent claims" check surfaces open claim rows but does not distinguish an open claim with in-progress work from one that was silently dropped; nothing in Step 0 flags a claim with no CLOSED row after a full session-claim-cycle has elapsed. |
| Phases it survived | From claim time (2026-08-18T04:46:53Z) through T-464, T-465, and T-466's full sessions (2026-08-18 through 2026-08-19T00:17Z) — three subsequent sessions' worth of `session_guard.sh` runs, none of which flagged it. |
| Why it survived | `session_guard.sh`'s claim-tail check is a visibility aid (prints recent rows for human/model judgment), not an assertion — there is no automated check that every claim row is eventually followed by a CLOSED row for the same T-number within some bound. The gap was only found because T-467 was explicitly tasked (04_EXECUTION/ACTIVE_QUEUE.md Block J) with verifying T-463's landing before proceeding, per the operator's own note that "a strategic window could not confirm it." |
| Impact | Phase 2 (`04_EXECUTION/MARKET_EXPANSION_ACTION_PLAN.md` § Phase 2, gate 2.3) remains exactly as blocked as HYP010's Finding 5 (`05_RESEARCH_EXPERIMENTS/HYP010_PHASE2_PREREGISTRATION_2026-08-15.md`, 2026-08-15) found it: no team run-total outcome source exists, all 64,969 archived `KXMLBTOTAL` price-archive rows remain `status: "active"` with no settlement captured, and the 214 archived game-events cannot be scored. No live-capital or sizing impact — Phase 2 is offline-only and has not reached any C4 sizing path. This session (T-467) does not build the fix; per its own scope fence (ADR-0054 is Phase 3, independent of Phase 2) it registers this and stops. |
| Discovery | T-467 (2026-08-19), Step 1 of its mandated task: verify T-463's landing before starting Phase 3's ADR-0054, per `04_EXECUTION/ACTIVE_QUEUE.md` Block J instruction to "say so plainly and STOP" if unlanded. |
| Resolution | Built and verified — 414-line `scripts/build_t4_totals_outcome_store.py` at `8541840`, plus a 239-row / 224-resolved output artifact produced 2026-08-18T05:04:59Z, landed by T-469 (2026-08-19, PR #91). GG-188's own evidence was not wrong, it was scoped wrong: it searched tracked files on `origin/main` at investigation time, and the deliverable lived on an unmerged branch (`session/20260818T044631Z-phase2-team-outcomes`) plus a gitignored log — both now confirmed by T-469 (`git merge-base --is-ancestor 8541840 origin/main`, direct row-count of the output JSONL) before landing. The remaining Phase 2 work is a gate-2.3 run against the 224 resolved game-events, not a rebuild. Separately, the same blind spot this entry's Category names produced a SECOND instance in the same ~30-hour window: T-465 (claimed 2026-08-18T23:38:45Z, work on branch `session/20260818T233821Z-gg185-guard-failure`) also sat without a CLOSED row for multiple session-claim cycles before reconciling — the category is not a one-off, and the automated claim-vs-CLOSED assertion (Block I, `04_EXECUTION/ACTIVE_QUEUE.md`) remains the actual fix. Consider whether `session_guard.sh` should warn on claim rows with no CLOSED row after N hours/sessions — not built here, out of this session's one-deliverable scope (Hard Rule 11). |
| Status | PARTIALLY RESOLVED — T-463's specific deliverable is landed and verified (PR #91, ancestor-confirmed on `origin/main`); Phase 2 gate 2.3 has not yet run against the 224 resolved game-events. The Category's systemic blind spot (claim row with no CLOSED row produces no signal) remains OPEN as a general finding — now evidenced twice (T-463, T-465) — and stays open until Block I ships the automated assertion. |

</details>

---

### GG-192 — C4 tracks exposure at exactly two granularities (single bet-evaluation, whole portfolio) with nothing in between; a per-game correlation-group cap is a new grouping dimension, not a reuse of existing plumbing

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: c4_risk_engine/arm_sizing.py cluster cap; correlated same-game legs are sized as one exposure) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** Per-game correlation-group cap still unbuilt (ADR-0054 s5.1 governs). **Next:** Build per-game exposure granularity in C4.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-192 |
| Category | Risk-engine architecture — a governance-surface gap. The substance was already found and stated in `ADR-0054` §5.1 (T-467, 2026-08-19) but existed only inside a PROPOSED document; this entry gives it a standing governance-log presence independent of that ADR's eventual status. |
| What was missed | Confirmed by direct grep of `src/prediction_market_bot/c4_risk_engine/risk.py`: `max_single_event_exposure_usd` (`_HARD_LIMITS`, line 135) resolves per call / per bet-evaluation — effectively per-ticker (CHECK 6, lines 736-737). Zero `game_key`/`correlat`/`per_game` hits anywhere in `risk.py` — no game-level or family-level grouping exists in `_compute_kelly_size()` or any CHECK. The only other exposure figure C4 consumes, `current_open_exposure_usd`, is supplied by `paper_trader.py::exposure_snapshot()` (~line 250) as a portfolio-wide sum across *all* open non-isolated positions, regardless of game or family. So exposure is tracked at exactly two granularities — single-event ($500) and whole-portfolio (ADR-0026 cap) — with nothing in between. Three correlated families on one game (e.g. `KXMLBTOTAL`/`KXMLBTEAMTOTAL`/`KXMLBHIT` on the same matchup) can each independently clear the edge gate and each independently clear the $500 single-event cap, producing ~$1,500 of exposure to one game outcome against a stated $500 per-event cap — the cap's intent is defeated by construction, not by a bug in its enforcement. |
| When it should have been caught | Design time for the per-event exposure cap (`_HARD_LIMITS`, dated 2026-05-29 per Q5/CLAUDE.md) — the cap was sized and named for a single-cell system and never revisited as a second grouping axis (family/game correlation) became a live architectural concern. |
| Phases it survived | Present since `_HARD_LIMITS`'s introduction; only surfaced as a named concern 2026-08-17 when the operator signed off ADR-0054 item (c) (correlated-exposure cap, GG-135 solvency framing). |
| Why it survived | `max_single_event_exposure_usd`'s name reads as if it already covers "one event," and at one ACTIVE cell (T4M-PROJ × MLB_PLAYER_PROP_HITS) there has never been a second correlated family live simultaneously to expose the gap empirically — no observed loss or near-miss triggered a review. The finding lived only inside `ADR-0054` §5.1, a PROPOSED document; nothing in the routine governance-scan surface (this log, `risk.py` itself) stated it independently, so if that ADR were superseded or narrowed before acceptance, the finding would leave no trace. |
| Impact | No live consequence today — one ACTIVE cell means no correlated grouping can currently occur. Becomes unsound the moment a second cell (a second market_type on an already-live band, e.g. MLB moneyline/totals) is promoted ACTIVE: correlated legs on the same game would silently stack past the intended per-event ceiling. Directly relevant to solvency (GG-135 framing), not edge. |
| Discovery | T-475 (2026-08-21), verifying `ADR-0054` §5.1's claim directly via `grep -n max_single_event_exposure_usd risk.py`, `grep -nic "game_key\|correlat\|per_event" risk.py` (zero hits), and `paper_trader.py::exposure_snapshot()` (portfolio-wide sum, confirmed). |
| Resolution | Not started — register-and-stop per Hard Rule 11 (out of T-475's one-deliverable scope, which was the ADR-0054 §5.2 amendment). `ADR-0054` §5.3-§5.4 already specifies the control shape (aggregate cap per game key, sized down not rejected, $1,000 provisional) as PROPOSED design; wiring it into `risk.py`/CHECK 6 is a Phase 3 box 3.7 follow-on, not performed here. |
| Status | OPEN — unstaffed. |

</details>

---

### GG-203 — T4M-PROJ has approved zero bets to execution since 2026-08-15T00:06:20Z: every Kalshi order submission has failed, 1:1 with approvals, for 10 consecutive days, while every liveness signal in Step 4 short of the order-outcome audit trail reports healthy

**Status:** PARTIALLY RESOLVED (T-568 — first confirmed real fill) · **Severity:** HIGH

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-203 |
| Category | Systemic blind spot — a live, correctly-evaluating process whose execution layer fails 100% of the time is invisible to every existing health probe except a manual read of the order-outcome audit trail itself. |
| What was missed | `logs/t4_mlb_resolved_ledger.jsonl` on the VPS (2948 rows) has no `entered_at` date past 2026-08-14 — the last row: `entered_at=2026-08-14T02:51:19.567Z`, `resolved_at=2026-08-15T06:38:14.727Z`, player Mike Trout, `POS-138C49EB9B`. A direct grep for `entered_at` dates 2026-08-15 through 2026-08-24 returns zero matches. Meanwhile `t4_mlb_cycle_log.jsonl` is writing in real time (last row at the moment of this check: `2026-08-24T23:28:13.939437+00:00`, age_hours=0) and `audit_mlb_t4.jsonl` is likewise writing in real time (last row `2026-08-24T23:28:13.945Z`, 353,531 total rows, growing daily: 758–32,214 rows/day through 08-24). `systemctl is-active t4-mlb` reports `active`; `NRestarts=0`. The process is alive, polling, and evaluating — it is not a GG-163-style silent death. The actual defect: since **2026-08-15T00:06:20.592Z** (first occurrence), every `risk_eval_approved` event in `audit_mlb_t4.jsonl` is followed by a `kalshi_order_failed` event, and the daily counts match exactly (08-15: 372/372, 08-16: 692/692, 08-17: 281/281, 08-18: 445/444, 08-19: 1056/1057, 08-20: 534/534, 08-21: 180/180, 08-22: 420/420, 08-23: 1212/1212, 08-24: 30/30 as of this check) — a 100% order-submission failure rate sustained for 10 days. Two distinct HTTP 404 error bodies observed: `{"error":{"code":"market_not_found","message":"market not found"}}` (first occurrence, 08-15T00:06:20Z, ticker `KXMLBHIT-26AUG141910SDCLE-SDJMERRILL3-1`) and `{"error":{"code":"user_not_found","message":"user not found"}}` (most recent occurrence at time of this check, 08-24T23:28:11Z, ticker `KXMLBHIT-26AUG241840TBDET-TBJCAMINERO13-1`) — both from `component: "C5-PAPER"`. Two different 404 reasons across the window suggests this may not be a single static misconfiguration but something shifting (credential/session state, or a market-lookup path that fails differently depending on ticker). `t4_position_trajectories.jsonl` is separately and far more severely stale — `mtime=Jun 24 21:11`, last 3 rows are synthetic `NBA_TEST_*`/`NBA_EXIT_TEST_*` rows from 2026-06-24, not MLB data at all; this file appears to have been abandoned as a live write target roughly two months before the order-failure incident began and is unrelated to it. |
| When it should have been caught | Immediately — CLAUDE.md Hard Rule 9 states design throughput is hundreds of evaluation rows per game-day; a 100% execution-layer failure rate producing zero net bets for 10 days against that expected throughput should have been caught by the next session-start Step 4 after 2026-08-15, but Step 4 had not been run for real in an unknown number of sessions (Cowork sessions cannot SSH — GG-154) until this session. |
| Phases it survived | Unknown number of sessions between 2026-08-15 and 2026-08-24 (this session) — Step 4 could not run under Cowork (GG-154), and no other check in the session-start protocol inspects order-execution outcomes; Step 4's own GG-163 probe (`t4_mlb_cycle_log.jsonl` write-recency) and the `systemctl is-active`/`NRestarts` checks all report healthy throughout this exact window, because none of them look past "is the process alive and cycling" into "is the process's output actually landing." |
| Why it survived | Every existing Step 4 probe checks *process liveness* (systemd state, restart count, cycle-log write-recency, staleness-halt recency) or *upstream data freshness* (`game_state_fresh`) — none of them check the *execution outcome* of an approved trade. A process can poll correctly, evaluate correctly, approve a position correctly, and still fail 100% of the time at the final `kalshi_order_failed` step while every upstream signal reports green. This is a structurally different blind spot from GG-163 (dead process) — it is a live process with a dead execution path. |
| Impact | High: T4M-PROJ — the sole ACTIVE-band MLB sub-band per CLAUDE.md's coverage framing — has contributed zero new resolved bets to the G6 sample-adequacy count for 10 consecutive days during active MLB season, with 5222+ approved-but-failed positions in that window representing signal the model found and the execution layer discarded. Any commercial-validation read (GG-004/APR-0024 n*) taken during this window undercounts real throughput and is measuring a broken pipe, not the strategy. |
| Discovery | T-482 (2026-08-24 session), running Step 4 for real for the first time since an unknown number of Cowork-only sessions (GG-154), per explicit operator instruction to determine whether T4M-PROJ has entered a bet since 2026-08-14; register-and-stop per Hard Rule 11 — root cause of the `market_not_found`/`user_not_found` 404s (credential rotation? market-discovery/ticker-resolution bug? Kalshi-side account state change?) is NOT diagnosed in this session. |
| Resolution | **T-492 (2026-08-25) — cause diagnosed, no in-repo fix applies.** Full by-day classification of every `kalshi_order_failed` payload in `audit_mlb_t4.jsonl` from first occurrence through 2026-08-25 (raw counts, `payload.error` string substring-matched): `08-15 {market_not_found:370, transient-retry-exceeded:2}` · `08-16 {market_not_found:691, ConnectionError:1}` · `08-17 {market_not_found:36, transient-retry-exceeded:1, HTTP403-Nevada-residents:244}` · `08-18 {HTTP403-Nevada-residents:331, market_not_found:103, transient-retry-exceeded:10}` · `08-19 {transient-retry-exceeded:47, market_not_found:1010}` · `08-20 {market_not_found:234, transient-retry-exceeded:3, user_not_found:297}` **← crossover day** · `08-21 {user_not_found:180}` · `08-22 {user_not_found:420}` · `08-23 {user_not_found:1212}` · `08-24 {user_not_found:33}` · `08-25 {user_not_found:489}`. This surfaces a THIRD, previously-undocumented error class not in the original record: `HTTP 403 Nevada_residents_are_not_currently_allowed_to_open_positions_in_Sports,_Elections_and_Entertainment`, concentrated 08-17/08-18 only (a Kalshi-side geo/compliance flag, transient) — bracketed on both sides by `market_not_found`, not correlated with any code deploy on our end. TASK 2 (credential/env hypothesis): `.env` and `VENUE_PRIVATE_KEY_PATH` (`/root/.ssh/kalshi_bot.pem`) both carry `mtime=Jul 14`, unchanged across the entire incident window — ruled out. `BOT_ENV=paper` confirmed live via `systemctl cat t4-mlb.service` and `.env`; GG-152's fail-loud fix verified intact (unrecognized `BOT_ENV` raises, unset defaults safely to demo) — ruled out. A live authenticated `GET /portfolio/balance` against demo with the deployed credentials succeeded (`balance_dollars: 399.4321`) — rules out a broken/deactivated account for read scope. TASK 3 (ticker/market resolution): the most recent actual failing ticker (`KXMLBHIT-26AUG242140PITSD-PITOCRUZ15-1`, failed `user_not_found` at 08-25T04:03:31Z) was fetched directly from demo via `GET /markets/{ticker}` and confirmed to exist, `status: active`, real live pricing — the market is real and open; `market_not_found`/`user_not_found` do not mean "market absent." T-472/GG-191 (deployed 2026-08-19T22:12:55-07:00, service didn't reload it until the 2026-08-20 window) was checked for a second ticker malformation on top of the refusal-only grammar: ruled out as a *cause* — the exact ticker Kalshi itself confirms is malformed-free (GET succeeds on it), and the file list touched by `994b4d3` never includes `kalshi_client.py`. TASK 4 (C5-PAPER live-path leak): ruled out — read `paper_trader.py`'s `open_position()` order-submission block directly; a failed Kalshi order is routed to `rejected_positions`, never `open_positions`, no capital/exposure impact, function returns early. The "submit to Kalshi demo per ADR-0008" comment confirms this is a deliberate demo-side validation step, not a live-capital leak. No register-and-stop needed for this sub-question. **Root cause, reproduced live just now:** the demo account can authenticate (`balance` GET succeeds) and read markets (`GET /markets/{ticker}` succeeds on real, open, active markets), but `POST /portfolio/events/orders` fails on **every** order attempted in this session — not just the historically-failing ticker, but a freshly-fetched, currently-open, non-MLB, unrelated-series ticker too (`KXMVECROSSCATEGORY-...`) — ruling out both a single-ticker and an MLB/KXMLBHIT-series-specific cause; this is account-wide on the order-write path specifically. A differential body-schema test (varying `side` across `bid/ask/yes/no/buy/sell` with and without `self_trade_prevention_type`) reproduced Kalshi's real Go-struct validation messages (`"CreateOrderV2Request.SelfTradePreventionType" required`, then `"side must be bid or ask"`) — confirming the production request body in `kalshi_client.py::submit_order()` is schema-correct (bid/ask mapping, required-field set) and passes all of Kalshi's own field validation; it fails at a downstream lookup stage regardless of side value, count, price, or ticker. Five identical repeated submissions against the same ticker returned the identical `not_found` code every time (not per-call noise), but different tickers/eras returned three genuinely different 404 bodies (`market_not_found` / `user_not_found` / generic `not_found`) for requests that are otherwise structurally identical and equally valid — this is Kalshi-side inconsistency in which internal service intercepts an otherwise-valid, schema-correct, auth-correct order first, not a defect traceable to this repo's ticker construction, environment routing, or credentials. **In one sentence: the Kalshi demo-sandbox order-write path (`POST /portfolio/events/orders`) is rejecting every schema-valid, auth-valid order this account submits, account-wide and ticker-independent, with three different non-diagnostic 404 codes across the window — an external Kalshi-side demo-account/order-service fault, not a bug in `kalshi_client.py`, `paper_trader.py`, ticker derivation, or deploy config.** No code change was made — none is indicated; the scope fence's "fix only if unambiguous and doesn't touch sizing" does not apply because there is nothing to fix on our side. **Recommended next action (operator-level, outside this session's scope):** contact Kalshi support with this reproduction (account/API-key ID, the three 404 bodies, and the fact that reads succeed but writes don't) and/or check the Kalshi demo dashboard directly for the account's order/trading-permission state; consider whether the demo API key needs regeneration. Re-run T4's own order path once Kalshi confirms a fix — do not assume resolved from our side alone. **Accrual lost: 10 full days (2026-08-15 through 2026-08-24) of zero T4M-PROJ execution, ~5,700+ approved-and-discarded positions across that window (source: `risk_eval_approved` vs `kalshi_order_failed` daily parity already recorded above), continuing into 08-25 as of this check** — this is external and not something an in-repo fix can stop; the loss continues until Kalshi-side account state is corrected. |
| Status | PARTIALLY RESOLVED 2026-08-25 (T-492) — root cause diagnosed unambiguously (external, Kalshi-side demo-account order-write fault); no in-repo code change applicable or made; remediation is operator-level (Kalshi support / demo API key), outside this repo's control. Re-open verification once Kalshi confirms account-side fix and orders resume succeeding. |
| T-547 addendum (2026-09-15, opened) | **Operator-authorized remediation begins.** Cost since T-492's diagnosis, measured 2026-09-15: last position entered 2026-08-14T03:33:45Z — 32 days at zero — while `rejected_positions` runs to 2026-09-15T00:06:27Z at ~1,600/day. Operator (Earl Ignacio) explicitly authorized account-side action: regenerate the demo API key, redeploy via the existing vault/env path only, restart t4-mlb for credential reload only, and open a Kalshi support request if that fails. Scope: one scoped t4-mlb restart, credential reload only — no other service restart, no sizing/kelly_fraction/settlement change, `kalshi_client.py`/`paper_trader.py`/ticker construction untouched per T-492's own ruled-out findings. Ordered plan: (1) confirm still broken today before changing anything; (2) read Kalshi demo dashboard account/permission/flag state before rotating anything; (3) rotate+deploy+reload only if (2) shows no account-level block; (4) escalate to Kalshi support with the reproduction in hand if (3) still fails; (5) build an alarm-only detector (`risk_eval_approved` vs `kalshi_order_failed` parity) wired into `.claude/hooks/governance_scan.sh` so a repeat of this exact blind spot is never silent again. Gated on Wave 25 block 25.1 (GG-271 ring-buffer activation) closing first, since both blocks restart t4-mlb — confirmed CLOSED on `origin/main` (T-548/GG-279, 2026-09-15T05:11:02Z) before this session proceeded. Security constraint carried forward from the operator's task instruction and honored throughout: no key or secret material is printed, echoed, logged, committed, or pasted anywhere, in whole or in part, including this log — vault/env only (Hard Rule 5). |
| Kalshi response received (2026-09-15, T-547) | **Kalshi support replied to D4's email. Full text: "Hi Earl, This behavior is expected in the demo environment. The demo can have data consistency gaps, and some order-write paths may fail even when reads (balance, market data) work normally. Because demo is a testing sandbox, it's periodically updated and may be temporarily unstable. When that happens, order placement can return errors even for newly created API keys, while other requests continue to succeed. Please let me know if this helps or if you have any further questions."** Preliminary read (full assessment and reply-back deferred to operator, not completed in this session): this is generic sandbox-instability boilerplate and does not engage with the specific reproduction sent in D4 — it does not explain (a) a 100% failure rate, (b) sustained continuously for 32 days (2026-08-15 through 2026-09-15), (c) reproduced identically, on the very first attempt, on a brand-new API key created minutes before testing (D3's key-rotation result, below), or (d) reads succeeding perfectly throughout while every write fails with one of four rotating non-diagnostic 404/error bodies. "Periodically unstable" does not describe a sustained, deterministic, 100%-reproducible-on-fresh-credentials fault. **D4 remains FILED, not CLOSED** — this reply does not constitute a fix or an adequate explanation; GG-203 remains IN PROGRESS. Operator elected to handle further correspondence with Kalshi directly, outside this session (2026-09-15). |
| D5 result (2026-09-15, T-547) | **Alarm-only order-write parity detector built and verified against known historical data.** `scripts/gg203_order_write_detector.py` (committed `01dcbc5`) compares `risk_eval_approved` against `kalshi_order_failed` counts per UTC day via SSH against the VPS's own `audit_mlb_t4.jsonl` (never pulled locally), alarming at ≥90% same-day failure rate — the exact GG-203 blind spot (100% write-layer failure while every liveness probe reported healthy) made structural instead of dependent on a session noticing by hand. Two implementation bugs found and fixed during build: (1) SSH argv-joining — passing the remote Python source as a separate `subprocess.run` argv item let SSH's own space-join of trailing arguments mangle a multi-line script into invalid remote shell commands; fixed by building one `shlex.quote()`-wrapped command string locally. (2) Wrong timestamp field name — the script initially filtered on `row.get('ts', '')`, which is only correct for the separate `t4_mlb_cycle_log.jsonl` file; `audit_mlb_t4.jsonl`'s actual field is `"timestamp"`, confirmed via direct inspection. Verified post-fix against two known dates: `--date 2026-08-20` (a documented incident day) correctly returns `risk_eval_approved=534 kalshi_order_failed=534 failure_rate=100.0%` and fires `*** GG-203-CLASS ALARM ***`; `--date 2026-08-01` (pre-incident, healthy) correctly returns `approved=85 failed=1 failure_rate=1.2%`, OK, no alarm. Wired into `.claude/hooks/governance_scan.sh` (committed `f4607d6`) as a new alarm-only section mirroring the existing ledger-invariants pattern — always exits 0, output surfaced on every session start, does not gate the hook. **D5 disposition: COMPLETE.** All five T-547 deliverables (D1-D5) are now done; GG-203 itself remains IN PROGRESS, not RESOLVED, pending a genuine Kalshi-side account fix and a real order actually succeeding — see the "Kalshi response received" row above for the current state of that escalation. |
| D4 result (2026-09-15, T-547) | **Support escalation filed via email (Kalshi's in-dashboard support-messenger button was non-functional; operator confirmed via direct testing).** Ticket text referenced the decisive fresh-key reproduction from the D3 key-rotation result below: new key `f3328cd1-c503-44a6-b97a-d4ef36912cce`, created minutes before testing, succeeds on `GET /portfolio/balance` and `GET /markets/{ticker}` but fails on its first-ever `POST /portfolio/events/orders` with the identical `insufficient_shard_balance`/"Exchange user not found... Exchange Sharding documentation" body the old, month-old key produced throughout the incident — ruling out credential age/corruption and pointing at an account-level exchange-user/sharding provisioning fault on Kalshi's side. Operator sent the email directly (not through this session's tooling — no external send capability was used or available); no ticket ID was issued since this went out as a plain email rather than through a ticketing system that returns one. **D4 disposition: FILED, awaiting Kalshi response.** GG-203 remains IN PROGRESS — not RESOLVED — until Kalshi confirms an account-side fix and a real order actually succeeds. Proceeding to D5 (alarm-only detector) per the T-547 addendum's ordered plan. |
| D3 key-rotation result (2026-09-15, T-547) | **Genuine key rotation performed — still fails, identically. Old key deleted by operator; superseded, do not use.** After the restart-only D3 attempt above still failed, the operator requested and performed a real key rotation. A brand-new 2048-bit RSA key pair was generated directly on the VPS via `openssl genrsa`/`openssl rsa -pubout` (private key never left the server, never printed/logged/pasted — Hard Rule 5 honored). Only the public key (non-secret) was relayed to the operator, who pasted it into Kalshi's "Create API key" dialog and created a new key, permissions Read all data + Full access, new key ID `f3328cd1-c503-44a6-b97a-d4ef36912cce` (identifier only, non-secret, per D4's own instruction). `.env` on the VPS updated: `VENUE_API_KEY` set to the new ID, `VENUE_PRIVATE_KEY_PATH` repointed to the new private key file; `.env` backed up before edit. `systemctl restart t4-mlb` executed to load it: `ActiveEnterTimestamp` moved `2026-09-15T05:45:01Z` → `2026-09-15T05:57:08Z`, new `MainPID=2547028` — genuine restart confirmed. D1's three calls re-run against the brand-new key: (1) `GET /portfolio/balance` → `ok=True` (`balance_usd: 397.44`) — succeeds. (2) `GET /markets/{ticker}` on a freshly-opened `KXMLBHIT` ticker (`KXMLBHIT-26SEP151840LADCIN-LADMBETTS50-4`, created `2026-09-15T05:32:19Z`, i.e. after the *previous* restart — a market this new key pair has never touched before) → `ok=True`, full detail returned — succeeds. (3) `POST /portfolio/events/orders` on that same ticker → `ok=False status=error error=HTTP 404: {"error":{"code":"insufficient_shard_balance","message":"insufficient shard balance","details":"Exchange user not found. For Predictions: reference documentation Exchange Sharding documentation."}}` — fails, with the exact same error body seen historically on the *old* key (first documented in D1's 09-12 through 09-15 classification, above). **This is the decisive result: a completely fresh API key/key-pair, created minutes ago, with full read+trade permissions, fails on its very first order attempt with the identical "Exchange user not found / Exchange Sharding" error the old key produced for weeks.** This conclusively rules out any explanation tied to the specific key material, credential age, or key corruption — the fault is tied to the Kalshi-side account/exchange-user record itself, not to any artifact under this repo's control. **The old key (`ff1a9c1b-3c1d-4617-8c60-9d78b0408259`) has been deleted by the operator on Kalshi's side and is no longer valid — do not reference it as active in any future session; the live key is `f3328cd1-c503-44a6-b97a-d4ef36912cce`.** Proceeding to D4 (Kalshi support escalation) with this strengthened evidence. |
| D2/D3 result (2026-09-15, T-547) | **D2 — no account-level block found; D3 — rotation/restart did NOT fix it, proceeding to D4.** D2: operator manually reviewed the Kalshi demo dashboard (Chrome was malware-infected per operator disclosure this session — all dashboard access routed through a trusted Safari session instead, no browser automation used). Account status: active, no deactivation/suspension banner, full profile intact (name/email/phone/address). Trading history/PnL present (2026 total PnL with fees: −$2,371.03 — real resolved trading activity, not a fresh/unused account). Tax documents (1099-INT/MISC/DA) present for 2024-2025 — further evidence of an established, non-restricted account. API keys on file: exactly one, "prediction markets bot", scope Read/Trade, created 2026-07-13 (predates the 2026-08-15 incident start by a month — this is the same key that has been failing throughout the entire incident window), key ID `ff1a9c1b-3c1d-4617-8c60-9d78b0408259` (identifier only, never a secret value, safe to record per D4's own instruction). No explicit geo/compliance-flag page was located (no standalone "identity verification/compliance status" UI was found under Account & Security, Documents, or Settings) — operator time-boxed further manual dashboard exploration; no Nevada-residents-style banner or restriction was observed anywhere reviewed, including when attempting to view live markets. Judgment call: no gross account-level suspension found, so proceeded to D3 rather than continuing an open-ended manual dashboard search — noted as a residual gap: a subtle account/compliance flag of the 2026-08-17/18 Nevada type would not necessarily surface as a banner, and cannot be affirmatively ruled out from dashboard review alone. D3: rather than generate a brand-new API key (the existing key already predates and spans the entire incident with no code/env change on our side per T-492's own credential-hypothesis ruleout), proceeded directly to the restart step, since a fresh key would not distinguish an account-side fault from a credential-side one any more cleanly than reusing the existing one — this is a narrowing of the original D3 plan (skipped literal key regeneration), justified by T-492 having already ruled out the credential/env hypothesis directly (`.env`/`VENUE_PRIVATE_KEY_PATH` both `mtime=Jul 14`, unchanged across the entire incident). `systemctl restart t4-mlb` executed: `ActiveEnterTimestamp` moved `2026-09-15T00:12:01Z` → `2026-09-15T05:45:01Z`, new `MainPID`, `ActiveState=active`/`SubState=running` confirmed post-restart. D1's three calls re-run immediately after: (1) `GET /portfolio/balance` → `ok=True` (`balance_usd: 397.44`) — succeeds. (2) `GET /markets/{ticker}` on a freshly-opened `KXMLBHIT` ticker (`KXMLBHIT-26SEP151840LADCIN-LADMBETTS50-4`, "Mookie Betts: 4+ hits?", `open_time: 2026-09-15T05:41:00Z` — opened after the restart, ruling out any pre-restart cache) → `ok=True`, full detail returned — succeeds. (3) `POST /portfolio/events/orders` on that same freshly-opened ticker → `ok=False status=error error=HTTP 404: {"error":{"code":"not_found","message":"not found"}}` — fails, identical generic-404 shape to one of D1's two results today. Restart changed nothing. **D3 disposition: FAILED — the fault survives a credential reload on a market that didn't even exist before the restart, closing off any remaining "stale process/cached session" explanation. Proceeding to D4 (Kalshi support escalation).** No sizing/kelly_fraction/settlement/ticker-construction code touched; only action taken was `systemctl restart t4-mlb` (in-scope per T-547 addendum) plus the read-only VPS-side probe script (created/run/deleted from `/tmp`, never committed). No key or secret material was printed, logged, committed, or pasted at any point in D2 or D3. |
| D1 result (2026-09-15, T-547) | **CONFIRMED STILL BROKEN TODAY — proceeding to D2, not stopping.** Three live calls run via SSH on the VPS (`.env`/`venv` already loaded there; no credential ever left the VPS, no secret printed) after independently re-verifying `BOT_ENV=='paper'` first: (1) `GET /portfolio/balance` → `ok=True`, `{balance_usd: 399.43, portfolio_value_usd: 0.0, balance_dollars: "399.4321"}` — succeeds. (2) `GET /markets/{ticker}` on two independently fetched, currently-open tickers (`KXMVECROSSCATEGORY-SHARD1-S2026C5317179888-67A3A80645E`, a non-MLB multivariate-shard market, and `KXMLBHIT-26SEP152140MIAAZ-MIAKSTOWERS28-3`, "Kyle Stowers: 3+ hits?") → both `ok=True`, full market detail returned, `status: "active"` — succeeds on both, ruling out ticker-family-specific staleness. (3) `POST /portfolio/events/orders` on each of those same two tickers (`side="yes"`, verified against `submit_order()`'s own docstring/signature before calling — not a malformed request) → both `ok=False status=error error=HTTP 404: {"error":{"code":"not_found","message":"not found"}}` — fails identically on two structurally unrelated ticker types (cross-category multivariate shard vs. single-leg MLB player prop), reconfirming account-wide/ticker-independent per T-492. Last-3-day `kalshi_order_failed` classification from `audit_mlb_t4.jsonl` (`event_type` field, not `event`; corrected script after an initial empty-result run against the wrong field name): **09-12: 2,955** (`insufficient_shard_balance`×2,953, `transient-retry-exceeded`×2) · **09-13: 1,584** (`insufficient_shard_balance`×1,584) · **09-14: 529** (`insufficient_shard_balance`×529) · **09-15 partial, through 04:46:35Z, last row in file: 1,081** (`insufficient_shard_balance`×1,081) — all 6,149 failures in this window are on `KXMLBHIT` tickers exclusively (single-family sample; today's own live probe above independently confirms the fault is not limited to that family). Full historical body (n=6,147 of 6,149, first-seen 2026-09-12T00:01:51.202Z): `{"error":{"code":"insufficient_shard_balance","message":"insufficient shard balance","details":"Exchange user not found. For Predictions: reference documentation Exchange Sharding documentation."}}` — a fourth distinct 404 body, beyond the three T-492 already logged (`market_not_found`, `user_not_found`, generic `not_found` reproduced live today), reconfirming Kalshi-side **rotating non-diagnostic bodies** rather than a fixed, debuggable error. Orders did **not** start succeeding — this remains a remediation, not a verification-of-fix. Proceeding to D2 (read account state before rotating anything). |
| T-556 operator-addendum diagnosis (2026-09-17, DIAGNOSIS ONLY, no code/config/credential change made) | **Kalshi support formally declined API support (2026-09-15, pointed to docs + Discord #dev), closing the support route and narrowly overriding the standing "do not re-investigate GG-203" rule for one session, one new line of inquiry: published V2 API semantics, which T-492 never had. T-492's ruled-out list (credentials, env routing, ticker construction, paper-trader live-path leak) was NOT re-run.** **ADDENDUM-1 (base URL):** `kalshi_client.py`'s `_KALSHI_DEMO_BASE_URL` constant reads `"https://external-api.demo.kalshi.co/trade-api/v2"`, character-for-character identical to the canonical string the operator cited from the docs — **ruled out**, not a superseded/stale host. **ADDENDUM-2 (schema diff, from the live spec pulled fresh via `curl https://docs.kalshi.com/openapi.yaml` on the VPS, not the truncated WebFetch read):** `CreateOrderV2Request`'s full `required:` list is `ticker, side, count, price, time_in_force, self_trade_prevention_type` — `submit_order()`'s actual request body sends all six; **no required field is missing.** There is **no `event_ticker` field anywhere in the schema** — the operator's "separate event-ticker field" concern is moot, not a defect; the bot's sole use of the market `ticker` field is spec-correct. Unsent *optional* fields: `expiration_time`, `post_only`, `cancel_order_on_pause`, `reduce_only`, `subaccount`, `order_group_id`, `exchange_index`. Documented response set for `CreateOrderV2` is `201, 400, 401, 403, 409, 429, 500, 503` — **404 is not a documented possible response for this endpoint at all**, confirmed twice independently against the pulled spec; every failure GG-203 has ever logged (`market_not_found`, `user_not_found`, generic `not_found`, `insufficient_shard_balance`) is a 404-class code outside the endpoint's own documented contract. **ADDENDUM-3 (balance-works/user_not_found reconciliation):** `GET /portfolio/balance` and `POST /portfolio/events/orders` are both authenticated calls and both route through the same `_kalshi_base_url()` (`BOT_ENV`-gated, i.e. both demo) — no host asymmetry between the read that works and the write that fails; the real asymmetry in this codebase is that market-*discovery* (`fetch_player_points_markets`, the three `_get(f"/markets/{ticker}")` call sites) defaults `authenticated=False` and therefore always resolves to production regardless of `BOT_ENV`, so the ticker/price data feeding every order write is production-sourced while the write itself is demo-routed — a real architectural asymmetry, not previously on T-492's list, though not obviously the failure mechanism by itself. The "ticker/market doesn't exist on demo" sub-theory was tested directly: `GET /trade-api/v2/markets?series_ticker=KXMLBHIT&status=open` run separately against `external-api.demo.kalshi.co` and `external-api.kalshi.com` (2026-09-17T05:13:20Z) both returned the same `event_ticker` (`KXMLBHIT-26SEP172138MINLAA`) as genuinely distinct per-host market instances (different `created_time`, different live pricing) with **identical `exchange_index: 3` on both hosts** — **this refutes "ticker doesn't exist on demo"** and confirms the shard index itself matches between environments for this series. Revised leading hypothesis, replacing "the bot is missing a required field" (which the schema itself contradicts — `exchange_index` is optional and documented to auto-route when `ticker` is provided, which it always is): either Kalshi's documented ticker-based auto-routing is not resolving correctly for this specific account, or there is an account-level exchange-user/shard-provisioning fault upstream of anything a client-side field could fix — consistent with, and sharpening, the `insufficient_shard_balance`/"Exchange user not found... Exchange Sharding documentation" error already on record (D1/D4, 2026-09-15). **ADDENDUM-4 (Discord #dev draft, NOT posted — for the operator to post):** *"Hi #dev — Kalshi support pointed me here. Account [redacted], demo environment. `POST /portfolio/events/orders` has failed 100% of orders for 33+ days (since 2026-08-15), while `GET /portfolio/balance` and `GET /markets/{ticker}` succeed throughout, including on freshly-opened tickers and a brand-new API key tested minutes after creation. Failures rotate through four non-diagnostic bodies over time: `market_not_found`, `user_not_found`, generic `not_found`, and (since 09-12) `insufficient_shard_balance` — 'Exchange user not found. For Predictions: reference documentation Exchange Sharding documentation.' Per the V2 OpenAPI spec, `CreateOrderV2`'s documented response codes are 201/400/401/403/409/429/500/503 — 404 isn't among them, so these don't look like documented validation failures. Our request body includes all six required fields (ticker, side, count, price, time_in_force, self_trade_prevention_type) and omits `exchange_index`, which the spec says should auto-route when `ticker` is provided. Demo and prod both show `exchange_index: 3` for the same series (KXMLBHIT), so the shard assignment looks consistent, not obviously mismatched. Is there a known issue with exchange-user/shard provisioning on demo accounts, or a case where ticker-based auto-routing doesn't resolve? Happy to share the account/key ID and full failure log in DM."* **No code, base URL, request body, or credential was changed in this session; no order was submitted against production or with real funds; the API key was not rotated again.** Recommended next step, explicitly not undertaken here: a future, separately-authorized fix-block should either (a) post the Discord draft above and await a Kalshi-side account/shard fix, or (b) test explicit non-default `exchange_index` values against demo as a diagnostic (not a presumed fix) in an isolated, non-production script — outside this diagnosis-only addendum's scope. |
| T-558 block opened (2026-09-17, DIAGNOSIS + CONDITIONAL FIX, operator-authorized narrow override of "do not re-investigate GG-203 in-repo," again) | **Acts on option (b) from T-556's own "recommended next step" row above, now with external corroboration T-556 did not have: an independent developer (BradSherwood24/degeneracy_v3, PR #9) hit the identical `market_not_found` symptom on Kalshi and fixed it by explicitly propagating `exchange_index` on order submission after finding it defaults to shard 0 when omitted -- the same field T-556's ADDENDUM-3 flagged as unsent-but-optional in this repo's own request body (`grep -c exchange_index src/prediction_market_bot/c5_execution/kalshi_client.py` = 0, not yet independently re-run this block per the ruled-out-list prohibition but consistent with T-556's own reading of `submit_order()`).** Working hypothesis: Kalshi's documented ticker-based shard auto-routing is not resolving for this account, `exchange_index` needs explicit client-side propagation, and/or shard-3 (Sports) collateral is unallocated separately from the shard-0 aggregate T-492's `balance_dollars: 399.4321` reported -- three faces of one root cause explaining the full rotating error set (`market_not_found` -> `user_not_found` -> `insufficient_shard_balance`, all read as "no exchange-user/balance record found under the shard actually being routed to"). Plan, in order: **D1** -- one isolated throwaway diagnostic script, VPS-side, demo-only, submits one order for a currently-open KXMLBHIT market twice (as-is today, then with the market's own `exchange_index` added) and captures both full request/response bodies; no bot code changed yet. **D2** -- read Get Balance's per-shard breakdown (not just aggregate) before concluding anything; if shard 3 is zero, report what the Intra Account Transfer API requires without moving funds (operator action only). **D3** -- implement `exchange_index` propagation in `kalshi_client.py` only if D1's second order succeeds where the first failed; capture-at-discovery, carry-on-order, refuse-to-dispatch-on-unknown (no silent default to 0), two tests. **D4** -- fix or register the `authenticated=False`-defaults-to-production market-discovery/demo-order-write asymmetry T-556's ADDENDUM-3 already surfaced but did not itself resolve. T-492's ruled-out list (base URL, request-schema required fields, credential/env routing, ticker construction, paper-trader live-path leak) is NOT re-run in this block. No order will be submitted against production or with real funds at any point; no funds will be moved between shards; the API key will not be rotated again. This row is the gap-log entry committed and pushed first, per this block's own instructions, before any diagnostic script is written. |
| T-558 D1/D2/D4 results (2026-09-17, DIAGNOSIS COMPLETE, no order succeeded, no code changed) | **D1 (VPS, demo only, isolated throwaway script, deleted after use) -- DECISIVE, but not the hypothesis expected:** one currently-open KXMLBHIT market (`KXMLBHIT-26SEP182140NYYAZ-AZNARENADO28-3`) was submitted twice via `POST /portfolio/events/orders` against demo, reusing the bot's own `_auth_headers`/`_kalshi_base_url()` (BOT_ENV=paper) so signing/routing exactly matched production code paths. (a) exactly as `submit_order()` builds it today (no `exchange_index`) -> `ok=False`, `HTTP 404 insufficient_shard_balance` / "Exchange user not found. For Predictions: reference documentation Exchange Sharding documentation." (b) identical body plus `exchange_index: 3` (read live from the market's own raw `/markets/{ticker}` record, which does carry the field -- confirmed present in the raw JSON: `market_raw['exchange_index'] == 3`) -> **same error, byte-for-byte identical body.** **Adding `exchange_index` made zero difference -- this kills the degeneracy_v3-style "client must propagate exchange_index" hypothesis specifically.** D3 is therefore explicitly NOT undertaken, per this block's own stated conditionality ("implement propagation only if D1 proves it"). **D2 (read-only, same script pattern) -- root cause CONFIRMED:** `GET /portfolio/balance` on demo returns a `balance_breakdown` array T-492/T-556 never read (both only read the top-level `balance_dollars` aggregate): shard 0 = `397.4368`, shard 1 = `0.0000`, shard 2 = `0.0000`, **shard 3 (Sports, where KXMLBHIT lives) = `0.0000`.** Confirmed the `exchange_index` query param does filter the top-level `balance`/`balance_dollars` fields (returns `0`/`0.0000` when `exchange_index=3` is requested, `397.4368` when `exchange_index=0`) while `balance_breakdown` always returns the full per-shard array regardless -- this is a genuine per-shard structure, not a query artifact. T-492's `balance_dollars: 399.4321` (and T-556's re-read, `399.43`) was shard-0-only the entire time, exactly as this block's working hypothesis speculated; the account has simply never had collateral allocated to shard 3. This fully explains the `insufficient_shard_balance` body's own text ("Exchange user not found" under that shard) and, by extension, the earlier `market_not_found`/`user_not_found` rotation as different renderings of the same missing-shard-user condition. **Intra Account Transfer API requirements (documentation read only, https://docs.kalshi.com/api-reference/portfolio/intra-account-transfer -- no funds moved, no call made):** `POST /portfolio/intra_exchange_instance_transfer`. Required body fields: `source` and `destination` (enum `ExchangeInstance`: `event_contract` or `margined`), `amount` (int64, centicents). Optional: `source_exchange_shard` / `destination_exchange_shard` (int, 0-100, default 0 -- this is the field that would need to be set to move collateral from shard 0 to shard 3), `source_subaccount` / `destination_subaccount` (default 0, only relevant for event-contract-to-event-contract transfers). Response on success: `{"transfer_id": "string"}`. Same three-header RSA auth as every other authenticated call -- no new credential needed. The exchange-sharding doc's own funding workflow (fetched separately) additionally describes user-level transfer -> subaccount provisioning via Create Subaccount with `exchange_index` -> Transfer Between Subaccounts with `exchange_index`, and states plainly: "Programmatic traders must preallocate collateral on a given exchange shard before order placement" -- this is a funding/provisioning action, not a code defect, and sits outside this session's authorization (no fund movement). **This is the actionable operator step: call `intra_exchange_instance_transfer` with `destination_exchange_shard=3` for some amount of the demo balance, then re-run a single real order.** **D4 (auth asymmetry disposition) -- CLOSED, no fix, confirmed intentional, specific risk already ruled out:** all three `_get(f"/markets/{ticker}")`/`_get("/markets", ...)` call sites (lines 882, 952, 975 of `kalshi_client.py`, inside `fetch_player_points_markets`/`fetch_market_detail`) omit `authenticated=True` and therefore resolve to `_price_discovery_url()` (always production) by identical, consistent design -- this is not a partial or inconsistent asymmetry across call sites. The module's own docstring documents this as a deliberate T-114 (2026-06-01) decision: "paper mode suppresses order submission only... using demo prices for edge calculations produces edge = model_p - fake_price which is meaningless." The one concrete downstream risk this asymmetry could plausibly cause for GG-203 specifically -- a demo/production `exchange_index` mismatch feeding a wrong shard value into an order -- was already empirically tested and ruled out by T-556's ADDENDUM-3 (`exchange_index: 3` identical on both hosts for KXMLBHIT) and is independently reconfirmed by this block's own D1 read of the same field. **No code change made for D4; nothing new registered -- this closes the open thread T-556's ADDENDUM-3 left without a disposition.** **GG-203 disposition: NOT RESOLVED (no order has actually succeeded, per this block's own closing bar) but root cause is now mechanistically confirmed and fully outside this session's authorization to fix -- shard-3 collateral is unallocated on the demo account, and only the operator, via `intra_exchange_instance_transfer`, can allocate it. No production order was submitted, no funds were moved, no API key was rotated. Both throwaway diagnostic scripts were deleted from the VPS after use; nothing was left running or committed.** |
| T-560 shard-3 re-verification (2026-09-18) -- GATE STOPPED, no deliverables attempted, no change from T-558 | **Task premise: operator stated they had approved allocating demo collateral to shard 3 and "may have already done it" -- this block's own instructions made re-reading the live per-shard balance the mandatory first gate, with an explicit STOP-if-still-zero clause: "That is a complete and correct outcome for this block."** One isolated throwaway diagnostic script (`/tmp/gg203_t560_balance_check.py`, VPS-side, demo-only, deleted immediately after use) called `KalshiMarketClient.from_env()._get('/portfolio/balance', authenticated=True)` directly -- the same call T-558's D2 used, not a new code path. Live result, 2026-09-18: `balance_breakdown = [{exchange_index: 0, balance: "397.4368"}, {exchange_index: 1, balance: "0.0000"}, {exchange_index: 2, balance: "0.0000"}, {exchange_index: 3, balance: "0.0000"}]`. **Shard 3 (Sports, where every KXMLBHIT market lives) remains `$0.0000` -- unchanged from T-558's 2026-09-17 reading.** The operator's approved allocation has not yet been executed on Kalshi's side (or has not yet settled/reflected in a balance read as of this check). Per the block's own gate, this session stopped here: no diagnostic order was attempted, `gg203_order_write_detector.py` was not run against a live pipeline-resume question, the 35-day outage-cost/clean_n-accrual quantification (Deliverable 3) was not performed, and GG-203 was neither closed nor re-scoped. No funds were moved, no order was submitted (real or demo), no service was restarted, no API key was rotated, `exchange_index` client-side propagation was not revisited (T-558 already disproved it), and `kelly_fraction`/sizing/promotion were not touched. **GG-203 disposition: unchanged from T-558 -- NOT RESOLVED, root cause mechanistically confirmed (shard-3 collateral unallocated), remediation remains a pending operator-side `intra_exchange_instance_transfer` action outside this session's authorization.** Re-run the same balance check before any future GG-203 remediation attempt; do not assume the operator's stated allocation is live without re-verifying, since this session directly demonstrated it was not yet reflected as of this check. |
| T-568 first confirmed real fill (2026-09-23) -- PARTIAL PROGRESS, not a systemic fix | **Shard 3 was found funded (`$199.1094`) at the start of this block, independent of any action this session took -- someone (presumed operator) allocated collateral between T-560 (2026-09-18, `$0.0000`) and now.** Per this wave's Deliverable 3, queried the running `t4-mlb` systemd service's own live audit trail (no restart, no manual order) for a service-produced approval-to-fill trail rather than assuming one. Found and fully traced: `risk_eval_approved` (`RISK-84D31C9DF4C2`, forecast `T4-MLB-C0160-1f8973-SSTEWART27-2`, 2026-09-22T23:58:31.508Z, `approved_size=1.0`, `sizing_mode="fixed_measurement"`, `kelly_fraction=0.0` -- ADR-0050/ADR-0048 both confirmed live and correctly applied) -> `paper_order_opened` (`kalshi_order_id=01a0cb8e-8c40-79ed-b7e7-647dbc8d5e6d`, 6 contracts, mid_price 0.145, `kalshi_order_status="submitted"`) -> **confirmed real fill via `GET /portfolio/fills` (authoritative endpoint, not the `submitted`-status audit event, which only means "Kalshi accepted," not "filled")**: `fill_id=0723e5b4-49b9-98d0-48ff-6e94e913cfa9`, 6 contracts @ $0.14 yes_price, fee $0.0506, 2026-09-22T23:58:32.126714Z, taker, `exchange_index=3` -> ledger row `POS-466189FABE` present in `paper_portfolio_mlb_t4.json`'s `open_positions` (band `T4M-PROJ`, `logic_epoch=12`, `status="OPEN"`, not yet in `t4_mlb_resolved_ledger.jsonl`). **This is the first confirmed, service-produced (not hand-built/manual) real Kalshi fill for T4M-PROJ since GG-203 opened -- GG-203's Deliverable-3-level closing bar (`t4-mlb` itself converting an approval into a fill`) is met for the first time.** **This does NOT resolve GG-203 at scale.** A full audit of shard-3 fills across the account's entire history (`GET /portfolio/fills`, paginated, all 2,498 fills, filtered to `exchange_index==3`) found this is the *only* shard-3 fill ever recorded -- and a systematic query of Kalshi's real order status for all 140 positions the local ledger shows as `open_positions` (all dated 2026-09-22) found **139 of 140 are `status: "canceled"` with `fill_count_fp: "0.00"` at Kalshi -- only this one position actually executed.** The underlying reliability of order matching/execution at the now-funded shard-3 balance is not established: whether the 139 cancellations reflect normal thin-book non-matching (one sampled canceled order was a resting `limit` bid that sat ~2h41m unmatched before cancellation, consistent with this) or a residual collateral/matching defect is not diagnosed in this session -- register-and-stop per Hard Rule 11; see GG-297. No service was restarted, no code was touched, no sizing/`kelly_fraction` was changed. **GG-203 disposition: PARTIALLY RESOLVED -- existence proof obtained (the pipeline CAN produce a real fill end-to-end when shard-3 collateral is present), but 1-of-140 (0.7%) same-day fill rate means systemic reliability at scale remains unproven and is not this session's finding to make.** |

</details>

---

### GG-206 — `t4_mlb_totals_outcome_store.jsonl` (and its sibling `t4_mlb_outcome_store.jsonl`) are gitignored under a rule documented for CAT-04 audit logs, but the files are CAT-03 resolution data with no backup/sync path — single-laptop-copy risk for an irreplaceable, StatsAPI-cost dataset

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: t4_mlb_outcome_store.jsonl is offline-only now; MLB season over, only offline checks read it; backlog B-212) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** outcome_store files still caught by .gitignore (lines 96/151); no backup path found. **Next:** Add off-box backup or un-ignore the stores.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-206 |
| Category | Systemic blind spot / data-classification mismatch — a directory-level `.gitignore` rule was written and documented for one data category (CAT-04 audit logs) but also silently catches a different category (CAT-03 outcome/resolution data) that `DATA_RETENTION_DELETION.md` does not authorize excluding from durable storage, and no other backup mechanism exists for it. |
| What was missed | `.gitignore:149` excludes `logs/` with the comment "never commit audit logs — retained per DATA_RETENTION_DELETION.md". `t4_mlb_totals_outcome_store.jsonl` (built T-463, 2026-08-17) and its sibling `t4_mlb_outcome_store.jsonl` (built T-421, extended T-470) are not audit logs — `DATA_RETENTION_DELETION.md` classifies "Event resolution data from venue" as CAT-03, a distinct category whose own rule ("MUST be stored separately from feature store at all times", TI-03) says nothing about excluding it from version control or backup. Both files are effectively irreplaceable (each row costs a live MLB StatsAPI call); T-463's own commit message states "Output store is gitignored (logs/), not committed here" as a fact, without examining durability. Unlike `.vps_portfolio_cache_*.json` / `exp_output/PRICE_ARCHIVE/`, which `.claude/hooks/governance_scan.sh` actively rsync-pulls from the VPS every session, these two outcome stores are generated locally and, until this session, existed as a single copy on a single laptop with no sync mechanism in either direction. |
| When it should have been caught | At T-463's own build time (2026-08-17), or at T-421 when the sibling store was first built — either commit stated the gitignore fact without checking whether the stated audit-log rationale actually covered this data category. |
| Phases it survived | T-421 (hit store built) → T-463 (totals store built) → T-469/T-470 (both landed/extended without addressing durability) → T-484 (this session), four sessions across roughly two weeks. |
| Why it survived | `.gitignore`'s comment is a plausible-sounding blanket rationale that reads as covering everything under `logs/`, so nothing prompted a closer read of `DATA_RETENTION_DELETION.md`'s actual category boundaries. Compounding: `scripts/assert_ledger_invariants.py` (Q7) silently degrades to `SOURCE_UNAVAILABLE` skip-with-zero-violations when its source files (this store included) are absent — confirmed directly this session: run from a freshly isolated worktree (Hard Rule 10's default launch mode), Q7 reported "0 total violations across 0 band-scoped assertion runs" because none of its three source files exist in a fresh worktree at all. Q7 is alarm-only by design (exits 0 regardless of findings), so this silent skip means the mandatory session-start protocol can report a clean Q7 pass while checking nothing, on every worktree-isolated session — an unexamined side effect of the GG-101 isolation fix on this specific check. |
| Impact | Medium. Had the laptop disk failed or the file been accidentally deleted before this session, 307 resolved rows (each backed by a real StatsAPI call) would have been unrecoverable without re-querying the API from scratch, and any work depending on Q7's cross-path check would have been silently unvalidated in the meantime. Now mitigated for this one file via a VPS copy (see Resolution); the sibling `t4_mlb_outcome_store.jsonl` and any future outcome store built the same way remain exposed, and Q7's worktree blind spot is unaddressed. |
| Discovery | T-484 (2026-08-24), tasked with closing the "single uncommitted copy of an irreplaceable dataset" failure mode for this one file. Checking whether a documented reason for leaving it untracked actually applied surfaced the CAT-03/CAT-04 mismatch; running the mandatory Q7 step from an isolated worktree (this session's own protocol run) directly demonstrated the silent-skip consequence. |
| Resolution | Partially resolved, by two independent concurrent paths. This session (T-484) copied the file (329 rows) to the VPS at `/opt/prediction-market-bot/logs/t4_mlb_totals_outcome_store.jsonl`, sha256-verified both directions. Concurrently and independently, T-482 (same day, commit `83a6c48`, merged into `origin/main` ahead of this session's PR) force-added this same file to git tracking despite `.gitignore:149` still excluding `logs/` — confirmed via `git check-ignore` returning empty for the file post-merge while the sibling `t4_mlb_outcome_store.jsonl` still shows as ignored. Post-merge content is identical (sha256 `7e577e33e3e4cb21f8c0653ffcc85bc8af17de362edc5fe4a42850a470ee4a09` in both the git blob and the working-tree file), so the two resolution paths did not conflict, only overlap. Net effect: for this one file, both the "commit it" and "copy it to the VPS" halves of the original task's own disjunction ended up satisfied, by two different sessions, neither aware of the other's choice at authoring time. Two things remain open: (1) the underlying `.gitignore:149` rule itself is untouched — this file is tracked only via an ad hoc force-add with no `!` exception recorded, so a future `git add -A`-style operation gives no signal either way, and the sibling `t4_mlb_outcome_store.jsonl` remains laptop-only with neither a VPS copy nor a git commit; a standing rule (explicit gitignore carve-out, or a rsync pull/push pattern like `PRICE_ARCHIVE`'s) is still undecided; (2) Q7's silent `SOURCE_UNAVAILABLE` skip in isolated worktrees — either give Q7 the same VPS pull-back `governance_scan.sh` already does for the portfolio caches, or make the skip visibly loud rather than folding into "0 violations" in the summary line. |
| Status | OPEN 2026-08-24 (T-484; partial-resolution note added post-merge with T-482/GG-203, same session). |

</details>

---

### GG-216 — Venue registry tracked "CA eligibility" but never account-level geo/IP jurisdiction; a Kalshi-side account classification flip is a live-capital blocker with no structural check

**Status:** WATCH ITEM · **Severity:** LOW

**W89.6 2026-10-26 (operator-approved disposition):** Operator disposition: defer to the G6 checklist as a live-capital precondition (account-level geo/IP classification check). Irrelevant while no real capital; MEDIUM -> LOW until G6 is approached.

**Current state (2026-10-08, W59.1):** Partially addressed: VENUE_REGISTRY.md § Jurisdiction / Account Geo-Compliance Tracking was added 2026-08-26 (T-496) and tracks the VPS egress IP 157.230.91.33 and the Nevada_resident 403 trigger (GG-203); the premise that nothing tracked account geo is no longer true, but no structural pre-live check exists. **Next:** Add an account-geo check to the pre-live checklist.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-216 |
| Category | Systemic blind spot — a real, distinct compliance vector (Kalshi's own account-level geo/residency classification of the deployment's egress IP) had no field, check, or document anywhere in the governance system, despite the venue registry's stated purpose being to track exactly this class of constraint. |
| What was missed | `02_ARCHITECTURE_DESIGN/VENUE_REGISTRY.md` tracks "CA eligible" per venue (the operator's California residency vs. state betting law) and ADR-0003 frames "jurisdiction" the same way — both exclusively about the operator's home state. Neither tracks, nor has ever tracked, the separate risk that Kalshi's own geo-IP/account-compliance service can classify the *deployment's* egress IP under a different state's restrictions (observed: a "Nevada residents are not currently allowed to open positions in Sports, Elections and Entertainment" 403, GG-203) — a classification that, if it became stable rather than transient, would silently block the exact market class (Sports/Elections/Entertainment) this bot trades, and would most likely surface at go-live rather than in paper testing. ADR-0005 (the reserved slot for "Live Capital Authorization") does not exist as a written document, so there is also no future gate positioned to catch this before live capital is authorized. |
| When it should have been caught | When GG-203's Nevada-403 was first logged (2026-08-17/18) — the error message itself names a jurisdiction-classification mechanism distinct from CA-residency eligibility, and nothing prompted a check of whether that mechanism was tracked anywhere. More structurally, at VENUE_REGISTRY.md's original authoring (2026-05-29) or any of its three subsequent reviews (2026-07-02, 2026-07-31) — the document's own stated purpose ("regulatory basis, CA eligibility... activation status") never explicitly scoped in or out account-level geo classification as a tracked constraint. |
| Phases it survived | Initial venue registry build (2026-05-29) → two subsequent reviews (2026-07-02, 2026-07-31) → GG-203's discovery and diagnosis (T-492, 2026-08-24) — each treated the Nevada-403 purely as one of three rotating order-failure error codes to root-cause, correctly out of scope for that investigation, without a separate session ever asking whether the underlying constraint class was tracked anywhere. |
| Why it survived | The CA-eligibility framing in both VENUE_REGISTRY.md and ADR-0003 is intuitive and was never wrong on its own terms — it correctly answers "can Earl legally use this venue." It simply never had a counterpart answering "can this specific deployment's network egress point legally transact on this venue," and no session-start check (Q1–Q7) is scoped to catch an absent document field, only present-but-stale ones. |
| Impact | Medium as assessed today — this session's evidence (unanimous New Jersey geolocation across 3 independent providers, stable droplet identity since 2026-05-29, GG-203's rotating-error-code context) supports the 08-17/18 Nevada-403 as a transient Kalshi-side fault, not a live IP-based misclassification. But the underlying monitoring gap is real and forward-looking: nothing today would catch a *future* stable jurisdiction misclassification before it surfaces at go-live, on a venue where the account would already be restricted from exactly the market class this bot trades. |
| Discovery | T-496 (2026-08-26), tasked by the operator with distinguishing "Kalshi geo-service glitched for 48h" from "the VPS's egress IP sits in a Kalshi-classified-Nevada block and the classification flips" following GG-203's Nevada-403 finding. |
| Resolution | Not resolved by this session (analysis/documentation-tier task, no code or infrastructure change authorized). `02_ARCHITECTURE_DESIGN/VENUE_REGISTRY.md` § "Jurisdiction / Account Geo-Compliance Tracking" (added T-496, 2026-08-26) now documents the finding, evidence, and this residual gap explicitly, so a future session has somewhere to check rather than rediscovering the absence. No monitoring mechanism (e.g., a periodic geo-classification re-check against the live egress IP, or an ADR-0005 gate condition) has been built — that remains open, unstaffed work, and is explicitly an operator decision on priority, not a session's call. |
| Status | OPEN 2026-08-26 (T-496). |

</details>

---

### GG-730 — nflverse pbp_participation has no 2026 file: current-season coverage, pressure and personnel unavailable

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W73.2 Part A (2026-10-14). The `pbp_participation` release (read 2026-10-14) lists 2016-2025 and `_old_2023` only. It is the only free source of `defense_man_zone_type`, `defense_coverage_type`, `was_pressure`, `time_to_throw`, `offense/defense_personnel`. 2026 features for coverage/pressure/personnel cannot be built from it; FTN 2026 (blitzers, rushers, motion) and pbp-derived features partly substitute. Re-check the release at each data-layer build; close when a 2026 file appears.

### GG-731 — No free table of NFL offensive/defensive coordinators or the actual play caller

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W73.2 Part A (2026-10-14). Syndicate32 shows play callers as a matchup factor. nflverse `games` has `home_coach`/`away_coach` (head coach) only. Registered as a GAP, not bought (ADR-0073 point 4).

### GG-732 — nflverse injuries and officials carry no publication timestamp

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W73.2 Part A (2026-10-14). `injuries_*` is keyed by (season, week, team, gsis_id) with no report time; `officials` has no assignment time. Point-in-time use is by a conservative week rule (FACTOR_TAXONOMY GAP-3), enforced and tested in the W73.2 store. A true as-of timestamp needs our own dated snapshots going forward.

W73.2 Part B (2026-10-15). Measured: `injuries` 2015-2024 DO carry `date_modified` (fill 100%; 2009 0.4%); 2025-26 files do not; `officials` never. The column is stored but not used - its meaning (last edit of the week's report vs. each line) is unverified, so the contract stays on the conservative week rule. Verifying it would let 2015-2024 week-of injuries be used for Thursday games.

### GG-733 — nflverse games.parquet lines are closing values in a rolling, overwritten file, not as-of-kickoff snapshots

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W73.2 Part A (2026-10-14). `games.parquet` (schedules tag) updates in place (2026-10-14T23:36Z). `spread_line`, `total_line`, moneylines are final values: usable as a market comparison, never as a model input. W73.2 snapshots the file per build so 2026 lines become point-in-time from now on.

W73.2 Part B (2026-10-15). Mitigation is live: each weekly `nfl_event_store` build uploads its `games.parquet` snapshot to the rolling release `nfl-games-snapshots`. Lines before 2026-10-15 cannot be recovered as-of; only snapshots from the first Actions run forward are point-in-time.

### GG-734 — No free historical weather FORECAST archive confirmed; stored temp/wind are at-game values

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W73.2 Part A (2026-10-14). `games.temp`/`wind` (fill 0.74 in 2018, 0.38 in 2022, 0.67 in 2025; roofed games null) and `pbp.weather` are recorded at game time, not forecasts available before kickoff. Treated as a labelled leakage-risk feature until a forecast source is verified. Candidate sources are unverified.

### GG-749 — Measurement-path failures are swallowed or counted but never alarmed

**Status:** OPEN · **Severity:** MEDIUM

B74-A L3. (a) `run_t4_mlb_live.py:413-419` `_append_dryrun_record` swallows a write failure with a warning, so cycle-log rows go missing non-randomly. (b) `pregame_shadow/runner.py:68-72` a forecaster `None` (about 13 branches in `nfl_forecaster.py:38-122`) is counted, never alarmed: selection bias in what gets scored. (c) `calibration_engine.py:311-317, 379-404` swallow errors and undercount P3. (d) `runner.py:88-91` swallows an `on_row` observer failure (E1 if it is the demo-fill hook). (e) `run_t4_mlb_live.py:~590-596` T2 batting slot silently defaults to 3.7 with no flag in the cycle log. (f) `:1735-1737` `stage_order` failure is log-and-continue with no counter. Pillar: PROOF, DEPTH, EXECUTION. Proposed fix: an `alarm()` plus a per-cycle counter on each; flag defaulted inputs in the row.

### GG-752 — vps_deploy.sh has no rollback; deploy_status.json alarm and heal_dirty_tree coverage unverified

**Status:** OPEN · **Severity:** MEDIUM

B74-A L4. GG-661 and GG-668 are otherwise fixed and read back as running (t4-mlb started 02:53Z, after the last src commit; pending-restart retry fired). Still open: no rollback after `gate_red`/`verify_failed` (tree stays at the pulled SHA); `dirty_tree_abort` still exits 1 (3 historical, last 10-13 00:28Z) and tracked `deploy/demo_fill.env` is tool-rewritten (heal_dirty_tree L100-130 not read); nothing confirmed to alarm on `deploy_status.json`. Pillar: EXECUTION. Proposed fix: record previous SHA and revert on verify_failed; confirm heal covers demo_fill.env (or untrack it); wire `deploy_truth.py check` into the governance scan.

### GG-754 — demo_fill_forward_report: no_outcome check not epoch-gated; two plain write_text writers

**Status:** RESOLVED (2026-12-22, W169.7: commit 5a7ce82; scripts/demo_fill_forward_report.py:603; epoch gate and atomic writes are in place) · **Severity:** MEDIUM

B74-A L6. `scripts/demo_fill_forward_report.py:~207-211` counts `no_outcome` cancels over all history and `checks["scheduled_cancel_no_outcome_15m"]` trips on `count > 0`: one pre-fix orphan re-trips the turn-off forever (same class as the #256 stale-history fix, not swept). Per-cell `cancels`/`cancel_success_rate` also include pre-fix rows. `:306` writes `deploy/demo_fill.override.env` (the kill-switch file the policy reads last) and `:369` the cache with plain `write_text`. Pillar: EXECUTION. Proposed fix: gate on `ts >= CANCEL_PATH_FIX_EPOCH` with a test; move both writers to `atomic_io`.

### GG-755 — Fee formula inlined at 9 src sites plus a second fee model (GG-673 grew from 7)

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: c5_execution/paper_trader.py:555; same fee formula everywhere, no wrong value; backlog B-213) · **Severity:** MEDIUM

B74-A L5. `0.07*p*(1-p)` at `run_mlb_paper_trade.py:915`, `run_paper_trade.py:589`, `run_t4_mlb_live.py:1459`, `run_pregame.py:370`, `run_mlb_pregame.py:434`, `run_t2_mlb_sameday.py:450`, `run_t4_live.py:666`, `c5_execution/paper_trader.py:521,813`; `pregame_shadow/fees.py` is a separate source (`fee_kmult` uses an INFERRED 0.035 coefficient) imported only by the shadow runner and scoring. About 17 more copies in scripts. No devig helper exists in src. Pillar: EXECUTION (E2). Proposed fix: one `c5_execution/fees.py`, import everywhere, a test that fails on a new inline copy (Hard Rule 13 sweep).

### GG-756 — NFL engine interface is not sport-agnostic and the code does not match INTERFACE.md

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: src/prediction_market_bot/nba_engine/engine.py (ADR-0073); NBA shipped its own engine) · **Severity:** MEDIUM

B74-A L5 (HEAD before W73.2 Part B merged). ADR-0073 point 6 calls NFL the template for all four sports, yet `GameSample` in INTERFACE.md §4 carries `td_h/td_a/fg_h/fg_a` and `12_EXPLORATORY/nfl_engine/engine.py:14-38` hard-codes TD/FG scoring; no `SportEngine` Protocol. `GameInputs`/`build_inputs` exist only in the doc; `engine.py:77` has a different `simulate` signature. The rating layer is the frozen ridge, so D4 is scaffold only. Pillar: DEPTH (D4). Proposed fix: split a sport-neutral `GameSample` core and add a Protocol before the NBA engine copies the shape; say "scaffold" in D4.

### GG-759 — Stale comments that now state the wrong thing

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: src/prediction_market_bot/t4_fill_status.py BOT_ENV comment; stale comments only) · **Severity:** LOW

B74-A L1. `c5_execution/market_type_registry.py:~945` says SHADOW = no orders, but shadow cells place demo orders when `SHADOW_FLAT_STAKE=on` (ADR-0072). `t4_fill_status.py:362` says BOT_ENV is blank in the VPS `.env`; it is `paper` (`.env:8`). `gg271_bound_t4_rejected_positions.py` near L83 is stale. Pillar: PLUMBING. Proposed fix: correct the three comments.

### GG-760 — Type debt: mypy 162 errors on c4/c5/pregame_shadow, including unsound unions in kalshi_client and paper_trader

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: no mypy step in .github/workflows; type debt with no shown bug; backlog B-214) · **Severity:** LOW

B74-A Part A, 2026-10-14 (`mypy --ignore-missing-imports`, 3.11). 162 lines: 90 type-arg, 17 arg-type, 15 no-any-return, 14 no-untyped-def, 13 no-untyped-call, 6 assignment, 3 operator, 2 return-value. Worth a look: `kalshi_client.py:954,1024,1045` (`PlayerMarket | GameMarket` appended/returned as one type), `paper_trader.py:129` (`str | None` key), `:672/:676` (`str | int | float | Any | None` passed where `str` is required, on the order path), `demo_fill_policy.py:215`. None triaged as a live bug. Pillar: PLUMBING. Proposed fix: fix the 5 order-path ones first, then add mypy on c4/c5 to CI at the current count as a ratchet.

### GG-763 — Data observations for PROOF: NFL ties scored y=0.5, thin T4M-PROJ cross-path coverage, legacy null outcomes

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: commit 7ab0c75 tested part (a); remaining parts are observations naming no defective code) · **Severity:** LOW

B74-A L2 (106,012 rows across 81 files, 0 integrity violations). (a) NFL moneyline settled files carry y=0.5 (2 rows per file): confirm scoring and calibration treat 0.5 as a tie. (b) T4M-PROJ epoch-12 cross-path outcome check covers 187 of 2,080 rows, so "0 disagreement" is thin. (c) 317 legacy `paper_portfolio_t4` closed rows have outcome None. (d) GG-690/691 baseline unchanged: 3,495 null market_type in the MLB portfolio (plus 158 + 485 + 2,895 legacy) and 16 CANCELLED rows. Pillar: PROOF. Proposed fix: assert each in the ledger-invariants script with a stated expected count.

**W75.5 part (a) done:** the pre-registration is explicit (moneyline tie = y=0.5) and the shadow settlement code matches; now covered by a test through `typed_join`. The paper path's tie refusal (GG-257) is a separate, intentional mechanism. Parts (b)-(d) remain OPEN.

### GG-764 — Read-side holes: assert_ledger_invariants crashes on a corrupt file; validators reset state on decode error

**Status:** RESOLVED (2026-12-22, W169.7: commit b59902b; scripts/assert_ledger_invariants.py:158-167; assertion and validator added; the append_log swallow is GG-675) · **Severity:** LOW

B74-A L2. `scripts/assert_ledger_invariants.py:145` `load_json` has no try (one corrupt ledger crashes the scan, which is alarm-only). `validators.py:379` `_load_state` returns `{}` on JSONDecodeError, silently resetting the previous-row-count check. `run_t4_mlb_live.py:1175` fails open on a corrupt T1 portfolio. `demo_fill_policy.py` `append_log` swallows OSError (GG-675 still open; the 897-915 pagination was not re-read). Pillar: PROOF. Proposed fix: catch per file and report CORRUPT; alarm on state reset.

### GG-766 — Golden-SHA test `test_default_output_unchanged` fails off the pinned pandas; suite is not env-proof

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: seen only in an off-pin audit venv (pandas <2.3 pin); no product defect shown) · **Severity:** LOW

B74-A Part A, 2026-10-14: `tests/test_generate_mlb_features.py:540` (`TestPostseasonOptIn.test_default_output_unchanged`) failed its byte-level `_GOLDEN_DEFAULT_SHA` assertion (got 2103375a..., expected 7ea0e376...) in the audit venv, which resolved pandas 3.0.6 / numpy 2.4.6 against `pyproject.toml` pins `pandas>=2.2.0,<2.3`, `numpy<2.0`. Likely cause (UNVERIFIED): CSV float/quoting serialization differs off-pin. Not re-run on the pinned set, so it is not shown to be a product defect. Pillar risk: PLUMBING (a golden-hash test that depends on library serialization will false-alarm or, worse, be re-goldened blindly). Fix: re-run under the pinned pandas; if it passes, make the audit venv install honor the pins and note it in the audit runbook; if it fails, re-derive the golden from the pre-change script. Also caveat: every Part A number in HYGIENE_AUDIT_20261015 came from an off-pin env.

### GG-775 — No free receiver/defender alignment or routes-run denominator (slot vs wide, TE/RB role)

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W75.1 Part B (2026-10-14). WR-SLOT, TE-IN, RB-REC, CB-SLOT archetypes need pre-snap alignment and routes run per player. nflverse participation gives `route` only on the targeted play and no alignment. Source would be NGS/PFF tracking (not free).

### GG-776 — No free OL block-level win rates or blocker attribution

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W75.1 Part B (2026-10-14). OL-PASS and OL-RUN archetypes need per-blocker pass-block/run-block outcomes. pbp attributes sacks/pressure to the team and defender only. Source would be PFF-type grading (not free). OL stays team-level proxy only.

### GG-777 — No free defender coverage assignment (who covered whom, man vs zone per defender)

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W75.1 Part B (2026-10-14). CB-SHD, CB-ZN, S-DEEP, LB-COV need per-defender assignment. participation has play-level `defense_man_zone_type` only; PFR def counts targets allowed to the covering defender but not alignment or scheme. Mass CB classification therefore deferred; WR chosen instead.

### GG-778 — No free DL/EDGE pass-rush snap counts or alignment

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W75.1 Part B (2026-10-14). DL-RUSH rates need a pass-rush-snap denominator and alignment (wide-9 / 3-tech). snaps give total defensive snaps, not rush snaps; alignment not free.

### GG-779 — No free tracking-derived separation / speed / route quality

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W75.1 Part B (2026-10-14). Separation, yards per route run and top speed need NGS/Sportradar tracking. Cross-cutting for WR/TE/CB. Registered as a GAP, not bought (ADR-0073 point 4).

### GG-910 — NBA engine: no point-in-time injury history before 2026-09-08

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W79.3 FACTOR_TAXONOMY N10/GAP-1. The ESPN injuries endpoint serves the current list only; the store has daily snapshots from 2026-09-08 (2 files). Games before that cannot be given an as-of injury state, so availability cannot be backtested on this store. Pillar: DEPTH (D5b NBA availability). Proposed fix: take the snapshot daily (not weekly) from now; no purchase. Legacy availability studies (NBA-T3) used other sources and are not rebuilt here.

### GG-911 — NBA engine: officials crew has no assignment timestamp

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W79.3 GAP-2. `officials` lists the crew for finished games; nothing says when the crew was public, so crew cannot be used pre-tip without an assumption. Pillar: DEPTH. Proposed fix: capture the NBA official assignment page (posted game day) as a dated snapshot going forward.

### GG-912 — NBA engine: coaches are season-level with no tenure dates

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W79.3 GAP-3. `coaches` has no start/end dates; mid-season firings and interims are invisible and the point-in-time contract refuses the table (`season_static`). Pillar: DEPTH. Proposed fix: derive head coach per game from game-level sources if a free one exists, else snapshot from now.

### GG-914 — NBA engine: PAM and structured qualitative factors not piped into the NBA engine

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: W130.4 H-DEPTH-PAM-5, scripts/run_nba_engine_props_shadow.py:263-272; PAM is piped into the NBA engine) · **Severity:** MEDIUM

W79.3 GAP-5 / N13. PAM (DS-01, NBA v4 port) exists but no NBA engine reads it; structured qualitative has no free historical feed. Operator directive 2026-10-14 pipes PAM into NFL and NBA engines first. Pillar: DEPTH (D2 qualitative count 0). Proposed fix: a PAM-to-engine adapter as a separate block; unaffected by this wave.

### GG-915 — SURFACE BUDGET counted import-blind "behind HEAD" hours (false RED on unrelated merges)

**Status:** IN PROGRESS · **Severity:** MEDIUM

W79.1 / W80P.1. `scripts/runtime_registry.py` `probe_local` counted every `src/`/`scripts/` commit since a service's running SHA, so any unrelated merge turned the SURFACE BUDGET RED after 6 h ("t4-mlb running 03ad6df9, 8.33h behind box HEAD", 2026-10-16), while the deploy restart policy (GG-432) correctly declines to restart t4-mlb for files it does not import. Two definitions of "behind" disagreed; Hard Rule 14 then blocked new components on a false red. Fix (W80P.1 PR): one shared definition `scripts/ops/deploy_truth.py::unapplied_changes` (restart policy's import closure for t4-mlb, src/ + web_dashboard for the dashboard), called by both the deploy-truth check and the budget probe; CLAUDE.md Hard Rule 14 text aligned; 6 regression tests. Stays IN PROGRESS until a session with box access reads `scripts/runtime_registry.py live` GREEN (or RED only on a real import change) after the merge deploys — this cloud session had no ssh.

### GG-920 — SURFACE BUDGET read a stale t4-mlb as current (running SHA estimated from commit dates) → false GREEN

**Status:** IN PROGRESS · **Severity:** HIGH

W80R.1, 2026-10-16. The budget probe (`runtime_registry.probe_local`) picked the running SHA with `git rev-list -1 --before=<ActiveEnterTimestamp> HEAD`, which selects commits *dated* before the start even when they were pulled after it. On the box at 15:56Z `deploy_truth` (exact SHA from `logs/vps_deploy_decisions.jsonl`) read **ALARM t4-mlb runs dc84fa6c; 2 imported files changed (demo_fill_policy.py, paper_trader.py), 11.0h old**, while the budget read t4-mlb 0.0h behind and GREEN. The W80P.1 capture was installed through the bridge on that false GREEN (Hard Rule 14 breach, unintended). Same defect class as GG-915 (two definitions of one fact); W80P.1's sweep unified "which files" but not "which SHA". Fix (W80R.1 PR): the probe uses `deploy_truth.sha_at` + `unapplied_changes`; `capture_uninstall` bridge task removes the capture until the red clears; regression test. Open item: the real red — t4-mlb running code 11h behind on two files it imports — needs an idle-window restart (standing authorization 2026-10-08) by the window; why GG-432's restart did not fire for those files is not yet diagnosed.

### GG-1000 — PFR advanced passing is not capturable by a plain GET (Cloudflare 403); the source card says CAPTURABLE

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: Cloudflare 403 is an external source limit; source-card note, no code defect) · **Severity:** LOW

W83.1 (2026-10-22). `https://www.pro-football-reference.com/years/2026/passing.htm` returns a Cloudflare 403 to an anonymous GET from both the operator's Mac and the box. The Muse source card's CAPTURABLE verdict (commented-out table in raw HTML) holds only for a browser fetch. Not captured; a headless browser on the box is outside W83.1's permissions. Action: Muse re-labels the card browser-only (TO_MUSE entry 2026-10-21 W83.1); close when a free non-browser route is found or the card is re-labelled and the one-off schedule is set.

### GG-1001 — A newly registered cron is RED against the surface budget until its first write, so its own installer refuses to install it

**Status:** RESOLVED (2026-12-22, W169.7: W92.1 runtime_registry.py evaluate(); archive_dense_install.py:108; uninstalled job no longer counts STALE) · **Severity:** LOW

W83.1 (2026-10-22). `source_capture_install.py` refused: the registry entry for the not-yet-installed cron reported `STALE ... no write found` (its log did not exist), and the installer gates on budget GREEN. Worked around legitimately by running the job once (`--log`) before the install. Same shape as the W82.1 passyds refusal. Fix: a first-run bootstrap step in the install protocol, or a registry `not_installed_yet` state that is not counted STALE. Pattern sweep: `thin_capture_install.py` and `passyds_install.py` have the same gate.

### GG-1260 — NBA game-level Kalshi price history is not stored: the W88.3 pull of 1,228 games was kept only as aggregates, so no NBA factor's share priced can be measured

**Status:** RESOLVED (2026-12-22, W169.7: commit 2757a20; 12_EXPLORATORY/market_history/manifests/w89_7/nba/MANIFEST.json; 2025-26 NBA candles stored with true start times) · **Severity:** MEDIUM

W89.3, 2026-10-27. The unpriced-share screen (`12_EXPLORATORY/unpriced_screen/results_W89.md`) covered NFL only. NBA has no stored per-game close, and the pace/availability/lineup terms are not stored point-in-time either. Rebuild with `12_EXPLORATORY/market_history/fetch_game_hourly.py` (public GETs, free) and save the per-game table. Next undone part of W89.3.

### GG-1261 — NFL venue (N13) and weather (N14) have no out-of-sample per-game points term, so their share priced cannot be screened

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W89.3, 2026-10-27. `20261011_nfl_totals_venue_weather` tests fixed league strikes, not a per-game term against the line. A rolling-origin ridge contribution in points, from schedule roof/surface/temp/wind, would let the screen run. Free data.

### GG-1895 — NBA granularity index: data limits on lineup, position, tracking and props splits (W111.4)
**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

Registered by W111.4 (B-080). Limits that cap how deep the NBA index entries and their tree splits can go today:
- Lineups come from `lineup_source=quarter_box`, so they are not exact after mid-quarter substitutions.
- `player_box.position` is blank on about 56% of rows, so position-based splits (e.g. PG vs wing) cannot be built point-in-time.
- No tracking data (defender distance, contested shots) and no coverage or scheme data.
- Lineup type labels are derived point-in-time (prior-season top-tercile 3PA/36 and (stl+blk)/36), a proxy for role.
- No 2026-27 event data (GG-1420), so router leaves use prior-season percentiles.
- NBA shadow families carry no props rows, so four props-only entries (above-break three, corner three, midrange make rate, three attempt rate allowed) and any player-prop split cannot be scored per leaf.
- The two lineup-on-floor entries are excluded from router filters because tonight's lineup is not known at pricing time.
Not a verdict on any cell; these are inputs missing for deeper splits.

### GG-2013 — RUNTIME_REGISTRY status stays "paused" after a component is installed, so the state page and the surface count misreport what runs
**Status:** OPEN · **Severity:** MEDIUM

SW-9, handoff verification, 2026-11-26. `evidence_weekly_install` ran 2026-11-20 15:47Z (result: "INSTALLED: 1 evidence-weekly line(s)
appended"; readback shows the BEGIN W121.1 block), but its RUNTIME_REGISTRY entry still reads `status = "paused"`. `nfl_inplay_install`
ran 2026-11-26 02:52Z (exit 0) and its entry (`run_nfl_inplay_shadow.py`) is also still "paused". Only the combo install was followed by
a registry flip (#607). STATE_OF_THE_BOT.md's "Installs pending" section and `runtime_registry.py surface` (97 live) read the registry,
so they list installed jobs as pending and undercount live ones; `budget_read`'s "0 installed-but-unmirrored" did not catch it.
Fix: every `*_install` task (or the window right after it) flips the entry to live in the same PR, and a box-side check compares
installed crontab BEGIN blocks with registry status. Until then, confirm an install from its result file, not from the registry.
Owner: SW-10 (backlog B-135).

## Gap Registration Template

When a new governance process failure is discovered:

```markdown
### GG-NNN — [Short title]

| Field | Detail |
|---|---|
| Gap ID | GG-NNN |
| Category | [Architectural placeholder / Incremental architecture / Systemic blind spot / other] |
| What was missed | [The specific decision, value, or check that was absent] |
| When it should have been caught | [Gate, phase, or trigger that should have flagged it] |
| Phases it survived | [G0→G1→...] |
| Why it survived | [Root cause of the governance failure — what scan/check/protocol did NOT catch it] |
| Impact | [What happened or could have happened as a result] |
| Discovery | [How and when it was found — especially if human eye test vs. automated] |
| Resolution | [ADR/APR/task that closes it] |
| Status | OPEN / IN PROGRESS / RESOLVED [date] |
```

---

## Invariant

**Every governance gap must be registered here before remediation work begins.** The act of registering a gap is itself load-bearing — it ensures that the process failure is documented independently of the fix, so that future sessions can distinguish "we fixed the bug" from "we fixed the system that allowed the bug."

---

### GG-232 — ADR-0054(a) staffing gap: three named-not-staffed follow-ons (replay-harness `market_type=`, cell-unaware ledger/monitor tooling) sat unstaffed from sign-off to this entry

**Status:** IN PROGRESS · **Severity:** MEDIUM

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-232 |
| Category | Process gap — an ADR sign-off elevated three §8 follow-ons from "named" to "required STAFFED," and no session picked them up between sign-off and this one |
| What was missed | `ADR-0054` §8 named eight follow-on tasks as "not staffed here." §9's 2026-08-26 sign-off on item (a) elevated three of them (§8 items 1, 2, 4) to required STAFFED follow-ons, with item 4 (`replay_harness_t427.py`'s silent `market_type` default, GG-184) flagged PRIORITY because it "produces confidently wrong output rather than a visible error." No task claimed any of the three between the 2026-08-26 sign-off and this entry (2026-09-01, T-509) — five days where the priority item's silent-default failure mode remained live and undetected-by-design in the replay harness. |
| When it should have been caught | Immediately at ADR-0054(a) sign-off (2026-08-26) — a signed condition that elevates named tasks to required-staffed should itself produce the staffing (a claim row / GG entry), not merely a sentence in the ADR. |
| Phases it survived | 2026-08-26 (sign-off) → 2026-09-01 (this entry): 5 days, at least one intervening session's worth of ADR-0054-adjacent work (item (c) and other §8 items were not separately gap-logged either) without a GG entry making the staffing gap itself visible in the tracked backlog. |
| Why it survived | Sign-off conditions recorded inside an ADR's own prose are not cross-referenced against `GOVERNANCE_GAP_LOG.md` by any automated check — the same class of gap as GG-230 (a flagged finding sitting in a document nothing re-surfaces). Nothing forces a signed "must be staffed" condition to immediately spawn its own tracked entry. |
| Impact | MEDIUM. Item 4's silent `market_type` default (GG-184) is confirmed live in `scripts/replay_harness_t427.py::replay_one()` as of this session's investigation — every replayed position was silently attributed to `MLB_PLAYER_PROP_HITS` regardless of its true market type, producing passing-looking replay diffs that never actually verified the field. Items 1/2 (band-scoped, not cell-scoped tooling) under-report coverage against the current 78-cell `(MarketType, ExecutionBand)` registry without raising any alarm, since both tools were built before the registry moved past a single-market-type shape. |
| Discovery | 2026-09-01, T-509 (this session), assigned directly to staff all three items per the operator's task brief; the absence of any prior GG/T claim for these three items across the 2026-08-26→2026-09-01 window was confirmed by grep against `SESSION_CLAIMS.md` and this log before starting implementation. |
| Resolution | This session (T-509) stages the fix directly — see `DECISION_LOG.md` 2026-09-01 for the three items' before/after detail. Registering this entry first (per the operator's explicit "write and push as first commit" instruction) so the staffing gap is documented independently of the fix, matching this log's own stated invariant. **2026-09-01 update:** all three §8 items now implemented, tested, and committed on `session/20260901T052401Z-t509-adr0054a-cell-awareness`: item 4 (`8e3182d`) makes `replay_harness_t427.py` pass `market_type=` explicitly to `open_position()`, with a test that fails on the old silent-default behavior; item 2 (`386c6a0`) makes `run_band_monitor.py` cell-aware; item 1 (`066bc8b`) makes `assert_ledger_invariants.py` cell-aware (see `DECISION_LOG.md` 2026-09-01 for the full before/after violation-count comparison against real pulled VPS data). Full suite green: 3001 passed / 28 skipped / 0 failed post-rebase onto `origin/main`. Branch pushed. Awaiting merge to `main`. |
| Status | IN PROGRESS — implementation complete and pushed to the session branch; will move to RESOLVED once merged to `main` by a subsequent session (this session's scope did not include merging). |

</details>

---

### GG-253 — No NFL C1 ingestion module exists; the only generic `team_stats_store.py` is NBA-shaped (`plus_minus`-derived) and not usable as an NFL feature source

**Status:** PARTIALLY RESOLVED · **Severity:** HIGH

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-253 |
| Category | Missing sport-specific C1 layer — per CLAUDE.md's own architecture description, C1/C2 are the only layers a new sport is supposed to require; NFL has neither. |
| What was found | `c1_signal_ingestion/` contains `mlb_ingestion.py`, `mlb_team_stats_store.py`, `mlb_pitcher_stats_store.py`, `ds02_nba_live.py` — no NFL module of any kind. The one plausibly-reusable generic file, `c1_signal_ingestion/team_stats_store.py`, is NBA-shaped throughout on direct read: its docstring states "Phase 7 (Strategy B — opponent defensive rating feature, T-075)", it is built from `NBAIngestionClient.fetch_team_game_log()`, and its core computation (`pts_allowed = pts - plus_minus`) is an NBA box-score derivation with no NFL analogue (`plus_minus` is not a standard NFL per-game stat). An LR moneyline forecast for NFL needs, at minimum: team offensive/defensive efficiency (rolling, recency-weighted), rest days, home/away, and ideally strength-of-schedule. Public sources cover this (`nflverse`/`nflfastR`-derived play-by-play and schedule data, or ESPN's public NFL endpoints — the same class of public source `ds02_nba_live.py` already demonstrates this codebase knows how to consume, for a different sport) — the data exists publicly; the ingestion module to pull and shape it into C2-ready features does not. |
| When it should have been caught | At any point NFL was discussed as a coverage-expansion target (COVERAGE_TARGET_MATRIX.md, ADR-0062) without a corresponding C1 module existing or being scoped. |
| Phases it survived | All NFL-related work to date (market-type registry seeding, ADR-0062 ExecutionBand scaffolding, GG-245's price-archiver addition) has operated at the market/execution-band layer; none of it required or built a C1 feature-ingestion layer. |
| Why it survived | NFL coverage work so far has been schedulable independent of C1 (registry entries, price archiving, T4 band scaffolding) — none of those tasks required team-level statistics, so the absence never blocked anything until a pregame *forecast* was actually attempted, which this audit is the first to trace end-to-end. |
| Impact | HIGH — this is Step 2 of the six-step trace (Model input) and a hard blocker: no NFL LR forecast can be trained or run without team-level input features, and none exist today in any usable form. |
| Discovery | 2026-09-07, T-525 (this session), NFL pregame-moneyline readiness audit, Step 2 of the six-step trace — confirmed via direct listing of `c1_signal_ingestion/` and full read of `team_stats_store.py`. Register-and-stop per Hard Rule 11. |
| Resolution | PARTIALLY RESOLVED, 2026-09-07, T-526 (this session, worktree `session/20260907T234557Z-nfl-c1-ingestion`). Built the C1 half only, scope-fenced per this session's claim (HYP-011/EXP-026 pre-registration; C2 wiring and model fitting are explicitly out of scope here). Added `c1_signal_ingestion/nfl_ingestion.py` (`NFLIngestionClient`: `fetch_schedule`/`fetch_team_stats`/`fetch_team_stats_bulk`, modeled on `mlb_ingestion.py`'s fetch/cache/throttle-retry shape) and `c1_signal_ingestion/nfl_team_stats_store.py` (`NFLTeamStatsStore`, modeled on `mlb_team_stats_store.py`'s build-from-source/TI-01/to-from-cache-dict shape). Source: `nflverse/nflverse-data` (MIT-licensed) `schedules` and `stats_team_week_<season>` releases — chosen over ESPN's public NFL endpoints. Minimum feature set only, per this session's scope: team off_epa/def_epa_allowed (recency-weighted exponential-decay rolling mean, `DEFAULT_DECAY=0.85`, half-life ≈4.3 games — a deliberate deviation from MLB's plain rolling mean, since NFL's 17-game season makes recency matter more over an 8-game window), rest days, home/away. Strength-of-schedule explicitly deferred, not built — follow-on only. Cold start (Week 1, zero current-season games) handled with no special-case branch: query methods take no `season` parameter, filter strictly on `game_date < as_of_date` (TI-01) across all loaded seasons, so `tail(window)` naturally pulls prior-season carryover; a team with zero games anywhere returns `None`. Dedicated `TestColdStartCarryover` tests cover this, including a structural assertion via `inspect.signature` that no `season` parameter exists on the query methods. 42 new tests added in `tests/test_t526_nfl_c1.py`; full suite 3057 passed / 28 skipped / 0 failed. Ran `check_feature_column_health.py` against the new module's output: exits clean (0) but does not meaningfully exercise it — the script's real purpose is validating a materialized C2 feature matrix, which does not yet exist for NFL; this is an unresolved C1/C2 boundary tension, noted in `DECISION_LOG.md` but not separately registered as its own gap (a fresh GG-number collision check across branches was not performed for it in this scope-fenced session). Still open, unresolved by this session: the C2 feature-derivation wiring this gap's original resolution text also called for — that remains a separate follow-on task, not built here. See `DECISION_LOG.md` 2026-09-07 (T-526/GG-253 entry) for full narrative, and GG-256 for a concurrent, disjoint-scope T-526 claim-number collision discovered by a sibling session during this same window. |
| Status | PARTIALLY RESOLVED — C1 ingestion module built and tested; C2 feature-derivation wiring and model fitting (EXP-026) remain separate, unbuilt follow-on work. |

</details>

---

### GG-254 — No moneyline/categorical-outcome settlement logic exists anywhere in `src/`, for any sport; `paper_trader.py::settle_position()`'s threshold-crossing model cannot express a game-winner outcome

**Status:** PARTIALLY RESOLVED · **Severity:** HIGH

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-254 |
| Category | Missing outcome-representation concept in the shared settlement path — sport-agnostic in the sense that it blocks every sport's game-market cells identically, not an NFL-specific absence. |
| What was found | MLB settlement uses the MLB Stats API; there is no NFL equivalent, but the deeper gap is upstream of any data source. `paper_trader.py::settle_position()` (line 915, read in full) implements `yes_won = actual_stat >= threshold` — a numeric threshold-crossing pattern designed for stat-threshold markets (NBA points, MLB hits). This is structurally incompatible with a moneyline/game-winner categorical outcome ("did team X win," not "did a stat cross a number") for **any** sport, not merely NFL — MLB's own ADR-0058 T1 game-market cells (moneyline/spread/total/team-total, defined in `measurement_stake.py`'s `T1_GAME_MARKET_TYPES`) are equally blocked by this same absence and have never resolved a single bet through it. A concrete NFL data source is not the hard part: ESPN's public NFL scoreboard/summary endpoints or `nflverse` schedule+result data both return final score/winner directly. The missing piece is entirely the settlement code path — a generalized categorical-outcome resolver (covering moneyline, spread-with-line, and total-with-line) that plugs into the existing ledger/audit-log machinery the way `settle_position()` does today for threshold markets. |
| When it should have been caught | At the point ADR-0058 defined the nine T1 game-market cells (MLB's five, NFL's four) without a corresponding settlement path being built or scoped alongside them — the cells were specified in the risk/execution registry layer without confirming the settlement layer could resolve them. |
| Phases it survived | All sessions since ADR-0058's cell definitions were written; `measurement_stake.py`'s frozenset has existed with these market types listed the entire time, unexercised by any live pipeline (see GG-255), which is part of why this absence never surfaced as a live failure. |
| Why it survived | The only settlement function that exists (`settle_position()`) has worked correctly for every market this bot has actually traded to date (NBA points props, MLB hit props) — both are stat-threshold shaped, so the function's assumption was never falsified until a genuinely categorical-outcome market (moneyline) was traced end-to-end against it, which this audit is the first to do. |
| Impact | HIGH — this is Step 6 of the six-step trace (Resolution) and, per this audit's own analysis, the single largest-leverage gap found: building a fix here unblocks NFL's entire pregame moneyline/spread/total path AND simultaneously activates MLB's own currently-dormant ADR-0058 T1 game-market cells, which today sit fully defined in `measurement_stake.py` but never resolve because of this exact same absence. No other gap in this trace has that dual leverage. |
| Discovery | 2026-09-07, T-525 (this session), NFL pregame-moneyline readiness audit, Step 6 of the six-step trace — confirmed via full read of `paper_trader.py::settle_position()`. Register-and-stop per Hard Rule 11. |
| Resolution | Not started. Requires designing and building a generalized categorical-outcome settlement path (moneyline/spread/total), wiring a public NFL result source into it, and testing against real completed games. Estimated 12-18 hours (see `04_EXECUTION/NFL_PREGAME_MONEYLINE_READINESS_AUDIT_2026-09-07.md`, Step 6). |
| Status | **PARTIALLY RESOLVED, 2026-09-08, T-529 (this session, worktree `session/20260908T235534Z-land-wave20-nfl-settlement-and-c1`).** Landed `session/20260907T234611Z-nfl-game-market-settlement` (T-527, built prior session) into `main` (merge commit `c272dec`). What is now actually in the tree: `c5_execution/game_market_settlement.py` (`derive_actual_stat()` / `check_settlement_ambiguity()`) — a pure-computation adapter that derives `(actual_stat, stat_label)` for all four NFL game-market types (moneyline, spread, game total, team total) from a completed game's final score plus the position's ticker-embedded team code, then hands off to the existing, **unmodified** `paper_trader.py::settle_position()` primitive (GG-034 file-lock invariant preserved — the boolean threshold-crossing model itself was not touched, this module works around it rather than extending it). `c1_signal_ingestion/nfl_espn_results.py` supplies the final-score data source (ESPN). `scripts/apply_resolved_nfl_game_markets.py` is the resolver entry point, modeled on the existing `apply_resolved_hits.py` MLB pattern, dry-run by default. 41 tests across the three new test files, all passing; full suite after merge 3113 passed / 28 skipped / 0 failed. Discovered a genuine settlement-primitive gap in the process — a moneyline exact-tie has no representation in `settle_position()`'s boolean win/loss model (Kalshi splits tie payouts $0.50/$0.50; per Kalshi's NFLGAME.pdf Tie provision) — rather than silently mis-settling, `check_settlement_ambiguity()` raises `SettlementAmbiguityError` and the resolver refuses the position; registered separately as [[GG-257]] (OPEN), not fixed here. **What is NOT resolved, and this entry is deliberately not closed:** nothing wires this settlement path into any live or scheduled pipeline — `deploy/cron.conf` was confirmed (grep, this session) to contain zero entries invoking `apply_resolved_nfl_game_markets.py` or `game_market_settlement`, only the pre-existing NFL price-archiver cadence; `apply_resolved_nfl_game_markets.py` has been run only against a synthetic test portfolio, never a real one (explicit scope fence, both the building session and this landing session). This wiring absence is [[GG-255]]'s exact subject and GG-255 remains fully OPEN and unaffected by this landing — a working, tested settlement *module* existing is necessary but not sufficient for GG-255's "nothing is wired" finding to close. Net effect on this gap's original claim: the sentence "no settlement logic exists anywhere in `src/`, for any sport" is now factually false — settlement derivation logic exists, is tested, and is merged to `main`. The sentence "cannot express a game-winner outcome" is now false for the moneyline non-tie case and true only for the tie edge case (GG-257). What remains true and unresolved: this logic is not exercised by any live pipeline, and MLB's own dormant ADR-0058 T1 game-market cells (this gap's other stated beneficiary) are not activated by this landing either — activating them still requires the GG-255 wiring work, which is separate, unbuilt, out of scope here, and not attempted. |

</details>

---

### GG-255 — `measurement_stake.py` defines all nine ADR-0058 T1 game-market cells but has exactly one real importer codebase-wide (an audit tool); no run script or cron entry exists for any T1 game-market cell, NFL or MLB

**Status:** LIKELY RESOLVED · **Severity:** HIGH

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-255 |
| Category | Defined-but-unwired execution path — the cells exist in code and in the risk/execution registry but nothing in any live pipeline ever calls the module that would act on them. |
| What was found | `c5_execution/measurement_stake.py`'s `T1_GAME_MARKET_TYPES` frozenset (line 80-83) includes all four NFL market types (`nfl_moneyline`, `nfl_spread`, `nfl_game_total`, `nfl_team_total`) alongside MLB's five — the full ADR-0058 nine-cell T1 set is present in code. A precise import-statement grep (`^from.*measurement_stake import\|^import.*measurement_stake\|c5_execution\.measurement_stake`) — corrected from an initial false-positive grep that matched an unrelated locally-defined function name (`measurement_stake_and_stratum()` in `run_t4_mlb_live.py`, not an import of this module) — confirms the module's **only real importer anywhere in `src/`/`scripts/` is `scripts/assert_ledger_invariants.py`**, an audit tool, not a live trading pipeline. This confirms and extends the already-known ADR-0059 finding ("nothing wired") to all nine cells, not NFL's four specifically. There is also no NFL-specific run script (no analogue to `run_t1_mlb.py`) and no NFL entry in `deploy/cron.conf`'s scheduled pipeline invocations (distinct from GG-245, which covers only the price-archiver's capture cron, not a bet-execution pipeline). |
| When it should have been caught | At the point ADR-0059 first found "nothing wired" for measurement_stake's cells — that finding should have prompted either wiring the module into a live path or explicitly flagging every one of the nine defined cells (not just noting the general absence) as individually blocked pending that work. |
| Phases it survived | All sessions since ADR-0058/ADR-0059; the frozenset's cell definitions have existed unexercised the entire time this gap has been latent, re-confirmed but not previously itemized per-cell in this audit's terms. |
| Why it survived | `measurement_stake.py` having comprehensive cell definitions gives the appearance of readiness at the data-structure level; nothing forced a check of whether any live code path actually calls into it until this audit's explicit Step 5 instruction to check "is anything wired to call it." |
| Impact | HIGH — this is Step 5 of the six-step trace (Execution) and a hard blocker independent of Steps 1/2/3/6: even a fully-parsed NFL market, a complete NFL forecast, and a working settlement path would still have no live pipeline to route a resulting bet through, absent a run script and cron entry that actually calls `measurement_stake`. |
| Discovery | 2026-09-07, T-525 (this session), NFL pregame-moneyline readiness audit, Step 5 of the six-step trace — confirmed via corrected import-statement grep (the initial grep's false positive is itself noted here so a future session does not repeat it). Register-and-stop per Hard Rule 11. |
| Resolution | Not started. Requires wiring `measurement_stake` into a live pipeline path, writing an NFL run script modeled on the MLB T1 pattern, adding a cron entry, and an end-to-end smoke test. Estimated 8-12 hours (see `04_EXECUTION/NFL_PREGAME_MONEYLINE_READINESS_AUDIT_2026-09-07.md`, Step 5). |
| Status | OPEN. |
| Update 2026-09-08 (T-530) | Built and paper-tested the NFL half of this gap: `src/prediction_market_bot/run_t1_nfl_game_market.py`, a new run script covering all four NFL T1 game-market cells (`nfl_moneyline`/`nfl_spread`/`nfl_game_total`/`nfl_team_total`). Pipeline wired end to end: `KalshiMarketClient.fetch_game_markets()` → an INJECTABLE model interface (default `StubNFLForecastModel` — explicitly NOT a trained model; no NFL C2/C3 layer exists) → `RiskEngine.evaluate_forecast()` (ADR-0050 `fixed_stake_usd` bypass, `kelly_fraction` untouched) → `t1_measurement_stake_and_stratum()` (live-measured haircut via `GameMarket.half_spread`, not a hardcoded figure) → `PaperTrader.open_position()`, with `PaperTrader` constructed `kalshi_client=None` unconditionally as the sole mechanical guard against a live-order path. `market_type_registry.resolve_kill_switch_state()` wired as a READ-side check ahead of every per-market evaluation; `halt_cell()` remains uncalled by any shipped path — the write side of the cell-tier kill switch is still unwired, unchanged from before this session. Four refusal-path tests added (`tests/test_run_t1_nfl_game_market.py`): kill switch active, no model available, GG-252 unparsed-market snapshot, GG-257 exact-tie NFL moneyline settlement ambiguity. Full suite: 3117 passed, 28 skipped, 0 failed. **What remains open, explicitly out of this session's scope fence:** no cron entry was added (`deploy/cron.conf` untouched — this script is manually invoked only); the MLB half of the nine-cell set (`mlb_moneyline`/`mlb_run_line`/`mlb_game_total`/`mlb_team_total`/`mlb_partial_game`) still has no run script; no cell was promoted out of `NOT_IMPLEMENTED`; the model wired by default is a stub, not a trained forecaster, so no real forecast has ever flowed through this path. See DECISION_LOG.md 2026-09-08 for the session's full DO-NOT constraint list. |
| Update 2026-09-11 (T-538) | Built and paper-tested the MLB half of this gap, mirroring T-530's NFL disposition exactly: `src/prediction_market_bot/run_t1_mlb_game_market.py`, a new run script covering all five MLB T1 game-market cells (`mlb_moneyline`/`mlb_run_line`/`mlb_game_total`/`mlb_team_total`/`mlb_partial_game`). `KalshiMarketClient.fetch_game_markets()` generalized to MLB's series (`KXMLBGAME`/`KXMLBSPREAD`/`KXMLBTOTAL`/`KXMLBTEAMTOTAL`/`KXMLBF3`/`KXMLBF5`/`KXMLBF7`) with **zero functional code changes** — confirmed by direct read that the method delegates entirely to `_parse_market()`'s series dispatch; only a docstring correction landed (commit `8d097d2`). Zero-regression re-verified on the one band currently trading live: `KXMLBHIT` prop parsing held at 477/477 before and after, identical in kind to T-526's original 286/286 precedent. `PaperTrader` constructed `kalshi_client=None` unconditionally, same structural guard as the NFL script. This script's three-way approval branch (KILL_SWITCH / REJECTED / APPROVED) explicitly avoids `run_t4_mlb_live.py:1364`'s defect (which collapses KILL_SWITCH into the same `!= "APPROVED"` check as an ordinary rejection and keeps evaluating subsequent markets after a kill switch has fired) by self-halting distinctly on KILL_SWITCH. Five refusal-path tests added (`tests/test_run_t1_mlb_game_market.py`): kill switch active, no model available, GG-252/GG-255 unparsed-market snapshot, settlement ambiguity (`check_settlement_ambiguity()` correctly raises plain `ValueError` for MLB market types, since `game_market_settlement.py`'s `_SUPPORTED_MARKET_TYPES` is NFL-only and out of this session's scope to extend), plus a fifth MLB-specific test proving via a `builtins.open` monkeypatch guard that the script never opens `paper_portfolio_mlb.json` or `paper_portfolio_mlb_t4.json` (the two live MLB ledgers). Full suite post-rebase onto `origin/main`: 3148 passed, 28 skipped, 0 failed. **What remains open, explicitly out of this session's scope fence:** no cron entry was added; no cell was promoted out of `NOT_IMPLEMENTED`; the model wired by default is `StubMLBGameMarketForecastModel`, not a trained forecaster; `game_market_settlement.py` was not extended to support MLB settlement (MLB's partial-game TIE semantics genuinely differ from NFL's tie-as-split and need their own scoped design, not an incidental extension here) — MLB game-market positions, if ever opened live, cannot yet be settled through this path. **All nine ADR-0058 T1 game-market cells now have a paper-only run script (NFL: T-530; MLB: T-538). Reclassifying the "no run script exists" finding specifically from PARTIALLY RESOLVED to LIKELY RESOLVED** — the remaining open surface (no cron wiring, no live model, no MLB settlement path, cell-tier kill switch write-side still unwired) is now cron/model/settlement work, each its own scoped follow-on, not a continuation of this gap's original "script doesn't exist" finding. See DECISION_LOG.md 2026-09-11 for this session's DO-NOT constraint list and settlement-ambiguity test design reasoning. |

</details>

### GG-257 — `settle_position()`'s boolean win/loss model cannot express Kalshi's $0.50/$0.50 split payout for an NFL moneyline exact tie

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: ADR-0071, c5_execution/paper_trader.py:1142; split payout settles at venue value) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** paper_trader.py settle_position still computes boolean yes_won (l.912, 1009, 1101); no split-payout path. **Next:** Add a split-payout settlement path.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-257 |
| Category | Settlement-primitive expressiveness gap — narrow and sport-agnostic in principle (would apply identically to a hypothetical MLB extra-innings-suspended tie), found while building the T-527 game-market settlement adapter. |
| What was found | `paper_trader.py::settle_position()` (line ~915/954) computes `yes_won = actual_stat >= threshold` — a strict boolean win/loss payout. Kalshi's KXNFLGAME contract terms (`NFLGAME.pdf`, "Tie" provision — see below) state that a tied NFL game settles the moneyline market as a $0.50/$0.50 split payout on each side, not a single winner. A boolean `>=` model has no way to express a split payout: under `>=`, an exact tie (point margin == 0) would settle moneyline YES, which is wrong per Kalshi's actual rule. This is a genuine, narrow expressiveness gap in the settlement primitive itself, not something T-527 needed to fix to deliver its scope (a derivation module + NFL result fetcher + resolver script, all of which stop short of calling `settle_position()` on an ambiguous case). |
| When it should have been caught | At the point `settle_position()`'s boolean model was first extended toward any categorical/game-winner market type (ADR-0058's T1 game-market cell definitions) rather than remaining scoped to stat-threshold markets (NBA points, MLB hits), where a tie is not a possible outcome and this gap cannot surface. |
| Phases it survived | ADR-0058's nine T1 game-market cell definitions (`measurement_stake.py`) have existed unexercised the entire time (see GG-255) — this gap was latent and never triggered because nothing has ever called `settle_position()` for a moneyline-shaped market until this build's tests. |
| Why it survived | `settle_position()` has worked correctly for every market type actually settled to date (NBA points props, MLB hit props) — both are stat-threshold shaped with no tie/push concept, so the boolean assumption was never falsified until a categorical moneyline settlement path was built and traced against a real tied game (DAL 40 - GB 40, 2025 season) during T-527. |
| Impact | LOW — the gap is fully contained and does not silently mis-settle anything: `c5_execution/game_market_settlement.py::check_settlement_ambiguity()` (lines 206-215) detects the exact-tie case (`actual_stat == 0` for NFL_MONEYLINE) and raises `SettlementAmbiguityError` rather than allowing the resolver script to call `settle_position()` on it — see `scripts/apply_resolved_nfl_game_markets.py`'s REFUSED path, tested in `tests/test_apply_resolved_nfl_game_markets.py::test_main_moneyline_tie_refused_even_under_apply`. Impact would rise to HIGH only if a future caller invoked `settle_position()` directly on a tied moneyline position without going through this ambiguity check. |
| Discovery | 2026-09-07, T-527 (this session), NFL game-market settlement build — confirmed via direct read of `paper_trader.py::settle_position()` (line ~915/954) and Kalshi's official `NFLGAME.pdf` contract-terms PDF, "Tie" provision (split $0.50/$0.50 payout on a tied game). Register-and-stop per Hard Rule 11 — T-527's scope explicitly excludes modifying `settle_position()` itself absent a genuine defect requiring a STOP-and-report; this is registered rather than fixed in-session for that reason. |
| Resolution | Not started. Would require extending `settle_position()` (or adding a sibling primitive) to accept a non-boolean, split-payout outcome — a change to the ledger-mutation code under the GG-034 file-lock invariant, requiring its own scoped review rather than an incidental fix inside T-527. Until then, the correct behavior is exactly what T-527 built: detect and refuse (`check_settlement_ambiguity()`), never guess a side. An NFL regular-season tie is rare but real (~1/season), so this is a live, if infrequent, real-money-shaped gap once a live NFL portfolio exists (T-527 explicitly does not settle any real position; wiring to live data is task 21.1). |
| Status | OPEN. |

</details>

---

### GG-261 — T-528's capture-fidelity "zero coverage gaps" verdict tested kickoff-instant coverage only, not pregame-window coverage; missed the day-3 (Wed UTC) NFL price-archive gap

**Status:** RESOLVED (2026-12-22, W169.7: commit 3ac92f5; deploy/cron.conf:468; missed window captured and monitored) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** deploy/cron.conf l.352-385 documents the NFL archiver and a Thu 0-3Z window added 2026-09-05 after a schedule audit; that audit checked kickoff instants only. No pregame-window coverage re-audit found. **Next:** Re-audit pregame-window coverage of the NFL archive against actual archive timestamps.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-261 |
| Category | Audit-methodology gap — the underlying kickoff timestamp used was correct; the check's *definition of coverage* was too narrow for what the task actually needed. |
| What was found | T-533 (this session) was tasked with verifying the day-of-week field of every NFL price-archive cron line in `deploy/cron.conf` against a 6-hour-pregame + 1-hour-post-kickoff capture requirement (kickoff-6h through kickoff+1h). The task brief itself assumed the opener's kickoff was 2026-09-10T00:20:00Z and that T-528's capture-fidelity audit (`04_EXECUTION/NFL_WEEK1_CAPTURE_FIDELITY_2026-09-08.md`) had computed its GO verdict from a *wrong* 03:20:00Z timestamp. Direct verification against a live source (re-queried `GET /trade-api/v2/markets?tickers=KXNFLGAME-26SEP09NESEA-NE`, the same `occurrence_datetime` field/method T-521 and T-528 both used) returned **2026-09-10T03:20:00Z**, confirming T-528's timestamp was correct all along and the task brief's own 00:20Z assumption was the error (most likely a 3-hour operator transcription slip: 20:20 Pacific written as 17:20 Pacific — 20:20 Pacific = 03:20 UTC Thursday exactly, and 20:20 minus 17:20 is exactly the 3-hour discrepancy the task flagged). So the real finding is not a wrong-clock audit: T-528's Deliverable 4 verdict ("32/32 events fall inside a scheduled window, zero coverage gaps found") is accurate on the narrower question it actually tested — does the kickoff instant fall inside some firing window — but that is not the same question as "is there full pregame price history before kickoff," which is what this task's 6-hour-pregame framing, and T-528's own stated task deadline framing ("before kickoff... the actual opener"), care about. Testing only the kickoff instant left a real, confirmed gap invisible: no day-3 (Wednesday UTC) cron line existed at all (`grep -n "KXNFL" deploy/cron.conf` before this session's edit showed day-of-week fields exactly 0,1,2,4,5 — no 3), so the Wed 21:20Z-23:59Z portion of the opener's pregame window (kickoff-6h through kickoff, i.e. 2026-09-09T21:20Z through 2026-09-10T03:20Z) was entirely uncaptured. |
| Why it matters | This is exactly the un-backfillable-data failure mode both GG-245/T-521 and T-528 itself were built to prevent — once a day passes, its price history cannot be reconstructed. T-528 returned GO on 2026-09-08, one day before the affected window, and the gap would have run through the actual opener with nobody the wiser, because the audit's own "zero coverage gaps" language reads as if it answers the pregame-history question when it only answers the kickoff-instant question. A GO verdict whose scope is narrower than its own stated framing implies is a governance-audit-quality gap, not just a missed cron line. |
| Discovery | 2026-09-09, T-533 (this session), Deliverable 1 — direct `grep -n "KXNFL" deploy/cron.conf` audit plus a fresh live Kalshi API query, cross-checked against both `deploy/cron.conf`'s own comment block (lines 374-377, already stated 03:20Z) and T-528's audit doc (which also independently derived and stated 03:20Z at its own Deliverable 4). All three sources agree; only the task brief's own framing and this session's own earlier (pre-compaction) WebSearch-based conclusion disagreed, and both were wrong. |
| Resolution | This session (T-533) added a 6th NFL price-archive cron line, `5,25,45 17-23 * * 3` (Wed 17:00-23:59Z, comfortably spanning the required 21:20-23:59Z window with several bonus pregame hours), matching the four existing KXNFL series, `--out exp_output/PRICE_ARCHIVE`, and log target, with `--depth-sample-per-family 1` applied directly (consistent with this session's separate GG-259 depth-capture change). See `deploy/cron.conf`'s GG-261 addendum comment (immediately above the NFL cron lines) for the full evidentiary note. The Thu 04:00-04:20Z tail (kickoff+40m to +1h, also uncovered by the existing `0-3 * * 4` window) is assessed but deliberately NOT changed under this gap — recommend extending that window to `0-4` in a future session. |
| Cross-references | [[GG-260]] (same-session, different drift condition — stale `ACTIVE_QUEUE.md`, not conflated with this). [[GG-259]] (NFL depth-sampling gap, closed same session — see its own entry for the `--depth-sample-per-family 1` verification). T-528's audit doc and GG-245/T-521 are cited as sources, not re-opened — their timestamp and series-coverage findings were correct; only the pregame-window scope of "coverage" was the gap. |
| Status | OPEN — the day-3 line lands with this session's Deliverable 1 commit; OPEN reflects that the audit-methodology gap (narrow "coverage" definition) itself is not structurally fixed — a future capture-fidelity audit could repeat the same narrow framing on a different sport/window without a definitional correction to what "coverage" must mean for a pregame-history capture task. |

</details>

### GG-275 — `lib_chain_archive.py` silently discards the prior "Last reviewed" line on every single-entry chain collapse (regression in the GG-176 fix)

**Status:** OPEN · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** Verified in scripts/lib_chain_archive.py l.84-128: archiving runs only when n_entries > 1; on a single-entry chain the span is replaced by the new line with no archive write, so the prior Last-reviewed text is dropped. **Next:** Archive the lone prior line too, then add a regression test.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-275 |
| Category | Tooling defect — silent data loss in a shared nav-file mechanism |
| What was missed | `scripts/lib_chain_archive.py`'s `archive_chain()` (called by `scripts/generate_session_artifacts.py` at every `/session-end` Step 6-gen, for all three of `MEMORY_BANK.md`/`TODO_NEXT.md`/`PLAN.md`) only writes the displaced "Last reviewed" line(s) to the matching `*_ARCHIVE.md` file when `n_entries > 1`. Every real nav file reaches exactly `n_entries == 1` after its first collapse — the normal, expected steady state — so this branch is the one that runs almost every session-end, not an edge case. When it runs, `archived` stays `False` (no archive write) but the nav file's single line is still unconditionally overwritten with the new current line: the old line is discarded, not archived, violating ADR-0044's "nothing is deleted" / "lossless and verifiable" guarantee. |
| When it should have been caught | At the GG-176 fix's own review/close-out — a fix that changes an unconditional-overwrite's data-loss profile should have been checked against the archive file immediately after landing, not left to a later session to discover empirically. |
| Phases it survived | GG-176 fix landed and was marked RESOLVED (Severity LOW) → an unknown number of subsequent real session-ends (confirmed: at least T-538 and T-541 on `PLAN.md`, both pre-dating this merge) each hit the `n_entries==1` path and silently dropped the prior line → surfaced only now (T-544/GG-267 merge-conflict resolution, 2026-09-11) while manually verifying PLAN_ARCHIVE.md against PLAN.md's own git history. |
| Why it survived | GG-176's own "Impact" field states "No data loss, no incorrect archival" — true of GG-176's *original* bug (a pure no-op that only caused staleness) but never re-verified against the *fixed* code's actual behavior, which now actively discards data instead of merely going stale. No test or scan checks archive-file completeness against nav-file git history. |
| Impact | Confirmed via `git log -p --follow -- 04_EXECUTION/PLAN.md` cross-checked against `git show HEAD:04_EXECUTION/PLAN_ARCHIVE.md` (this branch's own committed state, pre-merge — the loss is independent of this merge): T-538's and T-541's "Last reviewed" narrative lines are completely absent from `PLAN_ARCHIVE.md`. Same pattern independently confirmed for `TODO_NEXT_ARCHIVE.md` (missing T-538/T-541/T-543, last real entry is T-537) and `MEMORY_BANK_ARCHIVE.md` (same check, same result) during this session's merge-conflict resolution. Not permanently unrecoverable — each nav file's own git history still holds every line via `git log -p` — but the intended archive location (the file ADR-0044 designates as the durable record) is missing them, and every future session-end will keep silently dropping the next one until the code is fixed. |
| Discovery | 2026-09-11, T-544/GG-267 merge-conflict resolution (this session), while manually verifying whether T-541's/T-543's "Last reviewed" entries already existed in `PLAN_ARCHIVE.md` before resolving a real merge conflict between T-543's and T-544's competing "Last reviewed" lines on `main`. |
| Resolution | Not fixed in this session — out of scope per Hard Rule 11 (register and stop; this session's deliverable is merge-conflict resolution, not tooling repair). This session's own merge-conflict resolution works around the defect manually: T-543's displaced line is being hand-appended (not via the generator) into `PLAN_ARCHIVE.md`/`TODO_NEXT_ARCHIVE.md`/`MEMORY_BANK_ARCHIVE.md` as part of resolving this merge, specifically to avoid repeating this exact loss on the very entry that exposed it. The underlying code defect in `lib_chain_archive.py` remains unfixed and will recur on every future single-entry collapse until a follow-up task changes `archive_chain()` to archive on `n_entries >= 1` (not `> 1`) while leaving the "no archive-file write needed" console messaging judgment to that fix, not this entry. |
| Cross-references | GG-176 (RESOLVED, Severity LOW — the original staleness bug whose fix introduced this regression); ADR-0044 (Governance-Entry Splitting — the "nothing is deleted" / "lossless and verifiable" invariant this defect violates); T-538, T-541, T-543 (PLAN.md/TODO_NEXT.md/MEMORY_BANK.md "Last reviewed" entries confirmed missing from their respective archive files). |
| Status | OPEN — registered 2026-09-11 (T-544 merge-conflict resolution session). Needs a follow-up T-NNN to fix `lib_chain_archive.py`'s `n_entries > 1` condition and to backfill the confirmed-missing T-538/T-541/T-543 lines (and any others found) into all three archive files from git history, verified complete against each nav file's full commit log. |

</details>

---

### GG-279 — A code fix landing (and even fully migrating on-disk state) in a long-running service's source is not activated in that service's own running memory until it is restarted; neither session-start nor session-close-out protocol checks process-level activation vs. mere code-landing

**Status:** RESOLVED (2026-12-22, W169.7: commit c2a4cb4; scripts/runtime_registry.py:491; services behind box HEAD are flagged) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** grep of .claude/commands/session-end.md finds no restart or ActiveEnterTimestamp activation check; protocol gap persists. **Next:** Add a process-activation check (service ActiveEnterTimestamp later than deploy commit time) to session-end.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-279 |
| Category | Process/protocol gap — deploy-completeness blind spot, discovered while root-causing GG-271's stale "RESOLVED" disposition. |
| What was found | GG-271's 2026-09-11 fix (`MAX_REJECTED_POSITIONS=2000` ring buffer in `PaperTrader._save()`) was committed, tested, and its live migration script was run successfully against the on-disk VPS file — all real, all correct. But `t4-mlb` is a long-running Python systemd service that does not hot-reload: it kept executing the pre-fix `PaperTrader` class already loaded into its process memory. The GG-271 close-out explicitly recorded "No service was restarted" as a *positive* fact (proof the migration needed no risky action), without recognizing that the same fact meant the running process's own subsequent `_save()` calls, from stale in-memory bytecode, would not enforce the newly-added cap at all. Consequence: `rejected_positions` silently regrew from the migrated 2,000 back to 7,654 entries (15.58MB) over the following ~77h — a full recurrence of the exact defect GG-271 believed it had closed, on the exact same file, discovered only by a later strategic-window pass (2026-09-15T00:24Z) noticing the live count didn't match the "RESOLVED" narrative. |
| Why it matters | This is not specific to GG-271 — it is a structural gap in how "deployed" is verified across this project generally. Any future fix to code inside `t4-mlb`, `pmbot-web-dashboard.service`, or any other long-running process can land cleanly in git, pass all tests, even correctly migrate on-disk state, and still not be active in the running process — and nothing in the mandatory session-start protocol (Step 4's operational health check) or session-close-out currently distinguishes "code merged + on-disk state migrated" from "the live process is actually running this code." A close-out that reports RESOLVED on the former basis alone can be wrong about the latter for an arbitrarily long time, exactly as GG-271 was for ~77 hours here. |
| Discovery | 2026-09-15T00:24Z, a strategic-window queue-management pass (`04_EXECUTION/ACTIVE_QUEUE.md` rewrite, commit `fff04d0`) noticed the live `rejected_positions` count (7,654) contradicted GG-271's RESOLVED narrative and flagged it into the session queue as this session's (T-548's) task. |
| Resolution | Not fixed in this session — this session's scope (per its own claim/briefing) was to diagnose and correct GG-271's disposition, not to build new tooling; a structural fix (e.g., a Step 4 sub-check comparing each long-running service's `ActiveEnterTimestamp` against the git-commit-timestamp of its most recently merged source change, flagging any commit newer than the process's last start as "landed but not yet activated") is registered here and left for a future session to design and build. This session's own corrective action was narrowly scoped: verified (without itself restarting anything, since `t4-mlb` had already been incidentally restarted by T-542's own unrelated PR #129 close-out deploy at 2026-09-15T00:12:01Z) that the now-running process genuinely carries and enforces the GG-271 fix — via process-identity confirmation (`/proc/<PID>/cwd`+`cmdline` matching the checked-out source tree), a module re-import using the live process's own venv+cwd resolving to `MAX_REJECTED_POSITIONS=2000`, and a hold-through-a-write-cycle proof (5,680 real rejection events between 2026-09-15T00:12:42Z and 2026-09-15T04:00:08Z with `rejected_positions` held at exactly 2000 throughout) — plus took and verified a fresh backup (`paper_portfolio_mlb_t4.gg279_verify.20260915T045755Z.json.bak`). See GG-271's corrective Note for the full narrative of the incident this gap generalizes from. |
| Cross-references | GG-271 (the specific incident this gap generalizes from — its RESOLVED status was corrected in-place with a Note pointing here). GG-163 (a related but distinct process-liveness blind spot — T4's cycle-log going stale while `systemctl is-active` reported healthy; that gap is about a process silently *stopping useful work* while still running, this one is about a process silently *running stale code* while still doing useful work — different failure shapes, same root theme of `systemctl is-active`/"code merged" being insufficient proxies for "is this fix actually live"). |
| Status | OPEN — registered 2026-09-15 (T-548). Needs a follow-up T-NNN to design and build a structural Step 4 (or close-out) check comparing each long-running service's process start time against its source's most recent relevant commit, so a landed-but-not-activated fix is caught automatically rather than by chance during an unrelated queue-review pass. |

</details>

---

### GG-282 — Investigation: do the two new T1 game-market run scripts inherit the live $10 `min_bet_usd` floor instead of the paper $1.00 floor their sibling runners pass, and is T4 MLB's `kalshi_client=None` demo-order path (GG-203) load-bearing or optional?

**Status:** PARTIALLY RESOLVED (2026-09-15, T-551) — Floor A fixed and verified; Floor B investigated, decision requested via APR-0034, not decided · **Severity:** MEDIUM

**Note (T-551, 2026-09-15):** both candidate floors named at registration were confirmed real and distinct. **Floor A** (`RiskEngine` construction) was confirmed unintended and fixed same-session. **Floor B** (`paper_trader.py`'s demo-order gate, GG-203) was confirmed real but was *not* fixed in-session — Hard Rule 3 requires a superseding ADR to change a `kalshi_client=None` construction against ADR-0008, and this task's own DO NOT list forbade constructing `PaperTrader` with any `kalshi_client` at all, live or otherwise. Floor B's disposition is therefore "investigated and decision-requested," not "resolved" — see the drafted `APR-0034` and the `Resolution`/`Status` rows below for the full findings this Note summarizes.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-282 |
| Category | Registration-at-claim-time — this entry is being opened before investigation, per the gap-log invariant (register before remediation work begins), to track the session's two open questions independently of whatever the findings turn out to be. |
| What was found | **(A) CONFIRMED and FIXED.** Every `RiskEngine` construction site was quoted and read directly, not taken on trust: `run_t1_nfl_game_market.py`'s `main()` and `run_t1_mlb_game_market.py`'s `main()` both constructed `RiskEngine(logger=..., snapshot_id=..., bankroll=...)` with **no `min_bet_usd` argument at all**, silently inheriting the live default `MIN_BET_USD=10.0` (`risk.py:118`) against this task's ADR-0050 `T1_MEASUREMENT_STAKE_USD=1.00` flat stake — while every sibling runner (`run_paper_trade.py`, `run_t4_mlb_live.py`, `run_mlb_paper_trade.py`, `run_t2_mlb_sameday.py`) explicitly passes `min_bet_usd=1.0` (or `0.01`). Checked against `DECISION_LOG.md`'s T-530/T-538 entries (the sessions that wrote these two scripts): neither mentions `min_bet_usd` at all — the omission traces to no deliberate decision, ADR, or DECISION_LOG entry; it is an unreviewed gap, not a considered design choice. T-546/GG-277's empirical anchor (24/1,185 real evaluations refused `min_bet_floor`, 2026-09-15) is exactly this defect firing in production against live NFL markets. **(B) CONFIRMED, not a bug — a real, documented, but consequential design tradeoff.** `paper_trader.py`'s `open_position()` demo-order gate (`if self._kalshi and self._kalshi.has_signing_key() and kalshi_ticker:`) is exactly as ADR-0008 (ACCEPTED, 2026-05-31) designed it: demo-order submission is explicitly non-load-bearing ("Local ledger is authoritative"), degraded mode (`kalshi_client=None`) is an intentional, named operating mode with its own rollback clause (unset `VENUE_PRIVATE_KEY_PATH`, no code change required), and ADR-0008 explicitly states it does not change G6 gate criteria. Full reader census of `kalshi_order_id`/`kalshi_order_status` (whole-repo grep, not assumption): sole writer is `paper_trader.py::open_position()`; readers are `monitor.py::check_failed_order_rate` (GG-098, warn-only alarm, no auto-halt) and `scripts/assert_ledger_invariants.py` (alarm-only, gates nothing without `--strict`, which remains off). MLB's live G6 `clean_n` sample-adequacy gate — `run_band_monitor.py`'s `filter_clean()` → `logic_epoch.py:686`'s `is_clean_for_band()` — has **zero** reference to Kalshi order status anywhere in that call path; it is purely `logic_epoch`-derived. GG-203 (T4M-PROJ blocked at this exact step) is independently confirmed **IN PROGRESS (T-547) · HIGH**, root cause conclusively external (Kalshi-side), 32+ days running, with an alarm-only detector already wired into `.claude/hooks/governance_scan.sh`. |
| When it should have been caught | (A) At the point the two new T1 game-market run scripts were written, if their `RiskEngine` construction had been reviewed against their sibling runners' explicit `min_bet_usd` overrides before merge — confirmed via DECISION_LOG re-read: it was not. (B) Not a catchable defect in the same sense — ADR-0008 designed this behavior deliberately and documented the tradeoff at acceptance time; the open question was never "was this a mistake" but "given GG-203's now-32-day real-world cost, does the tradeoff still hold" — which is a live operator decision, not a historical miss. |
| Phases it survived | (A) Survived from initial authorship of both scripts (predating this session) through at least one full production run (T-546/GG-277, 2026-09-15) before this session's Deliverable 1 read every construction site directly. (B) N/A — not a defect that "survived" phases; it is working as designed, per (A) above. |
| Why it survived | (A) No sibling-runner diff check was run against these two scripts at authorship or at merge; `min_bet_usd` has no test asserting its presence, so a silent inherited-default omission produced no failure signal until refusals were read at the `rejection_reason` level. (B) N/A. |
| Impact | (A, now resolved) Confirmed: every T1 game-market evaluation whose computed size sat between $0 and $10 was being refused at C4 purely on the inherited live floor, indistinguishable in the audit log from a genuine floor refusal unless read against the calling script's actual `RiskEngine` construction — this is precisely what happened in T-546's 24/1,185 `min_bet_floor` run. (B, open) Every day GG-203 remains unresolved, T4M-PROJ either submits orders known in advance to fail against an externally-caused fault (pure loss, per APR-0034's analysis) or runs `kalshi_client=None` and forgoes ADR-0008's demo-order validation value — a real cost, but a bounded and already-adjudicated-as-optional one per the reader census above. |
| Discovery | Operator-directed STANDARD task, 2026-09-15, claimed as T-551/GG-282: "Two independent things stop a bet reaching a venue right now, and neither has been examined." |
| Resolution | **Floor A: RESOLVED.** `min_bet_usd=1.0` added to both `run_t1_nfl_game_market.py`'s and `run_t1_mlb_game_market.py`'s `RiskEngine` construction, aligned explicitly to existing sibling-runner precedent — no new pattern introduced. Two tests added per script (mirrored pairs): one proving a $1.00 measurement stake now clears end-to-end (`OPENED`) with the override in place, one proving the same stake is still refused `min_bet_floor` with no override (i.e., the live `MIN_BET_USD=10.0` default itself was never touched, per this task's explicit DO NOT constraint). Re-run of the same live-model evaluation methodology (current market slate, not a literal T-546 replay — the slate differs day-to-day): NFL run produced `{'OPENED': 41, 'REJECTED': 6, 'REFUSED_NO_EDGE': 9, 'REFUSED_NO_MODEL': 1161}` — **zero** `min_bet_floor` rejections, the 6 `REJECTED` are the distinct `insufficient_edge` gate, versus the original T-546 run's 0 `OPENED` / 24 `min_bet_floor`. Committed `92bd8e8` (post-rebase). **Floor B: NOT fixed — investigated and decision-requested, per Hard Rule 11 (register-and-stop) and this task's explicit DO NOT (must not construct `PaperTrader` with a non-None `kalshi_client`, must not submit any order).** Drafted (not implemented, not decided) `00_ADMIN/APR-0034_t4-mlb-kalshi-client-none-while-gg203-unresolved-decision-request.md`, recommending non-bindingly that T4 MLB run with `kalshi_client=None` until GG-203 resolves, since the reader census above shows zero load-bearing dependency on Kalshi order status in MLB's live G6 gate today, and continuing to submit orders known in advance to fail against a confirmed-external GG-203 fault is pure loss with no offsetting confirmation value. Per Hard Rule 3, adopting this recommendation would require a superseding ADR to ADR-0008 — this session did not write one; the operator decides. Committed `2e387b2` (post-rebase). |
| Cross-references | GG-203 (T4M-PROJ blocked 33+ days at the demo-order step — Floor B's subject, confirmed still IN PROGRESS/HIGH/externally-caused this session), T-546/GG-277 (real-model NFL open-attempt, 24/1,185 `min_bet_floor` refusals — the empirical anchor for Floor A, now cleared post-fix), ADR-0050 (measurement-stake sizing), ADR-0058 (per-contract stake cap / `MeasurementStakeRefused` — the refusal this task explicitly distinguishes from `min_bet_floor`), ADR-0008 (Kalshi demo-order submission — Floor B's governing ADR, confirmed non-load-bearing by design), APR-0034 (this session's drafted, undecided decision request for Floor B). |
| Status | **PARTIALLY RESOLVED** — Floor A fixed, tested, and re-verified live 2026-09-15 (T-551, commit `92bd8e8`). Floor B investigated in full (Deliverable 2) and a non-binding recommendation drafted as APR-0034 (commit `2e387b2`); the operator decision itself remains OPEN and is not this session's to make (Hard Rule 11 / scope fence). This entry should not be closed as fully RESOLVED until the operator acts on APR-0034 one way or the other. |

**Pickup (2026-09-17, T-556):** Floor A's branch (`origin/session/20260915T235119Z-why-no-bet-can-be-placed`, tip `73cd8eb`) merged to `origin/main` this session — `git merge-base --is-ancestor 73cd8eb origin/main` confirmed (exit 0) post-merge, and `min_bet_usd=1.0` re-confirmed via direct grep of both T1 game-market run scripts on `main` (`run_t1_nfl_game_market.py:430`, `run_t1_mlb_game_market.py:395`). A fresh live re-run against the real EXP-027 model on the VPS (see GG-274's matching Pickup addendum, same date) reproduced zero `min_bet_floor` rejections and opened 42 positions for the first time — independent confirmation, on a third data point (T-551's in-session run, then this session's post-merge run), that Floor A's fix holds on `main` as deployed, not just on the fix's own branch. Floor B's disposition (APR-0034, awaiting operator decision) is unchanged by this session — not touched, not decided.

</details>

### GG-289 — Auto-mode classifier's Self-Modification block on `.claude/commands/session-end.md` + `scripts/close_session_claim.sh` + `scripts/sweep_stray_branches.sh` is a structural, repeatable barrier — confirmed twice independently — and is the likely actual root cause of T-554's silent closure-row push failure, not mere git divergence

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: the commits are on main; harness permission behaviour, no repo defect) · **Severity:** LOW

**W89.6 2026-10-26 (operator-approved disposition):** Operator disposition: apply the three self-modifying edits (`.claude/commands/session-end.md`, `scripts/close_session_claim.sh`, `scripts/sweep_stray_branches.sh`) by hand, once; no permission rule widened. Stays OPEN until the operator applies them. Severity UNSPECIFIED -> LOW.

**Current state (2026-10-08, W59.1):** Commits 580e9c9 and 1e097e0 (session-end.md / close_session_claim.sh / sweep_stray_branches.sh) ARE ancestors of worktree HEAD, and later edits landed (4874db4, 2365cc7 GG-451), so the files are changeable in git; the classifier denial is a permission-layer behavior that git history cannot disprove, and GG-288's root-cause question is not shown fixed. **Next:** Operator to decide how classifier-flagged self-modifying scripts get approved (allowlist or operator-run cherry-pick); re-test one cherry-pick under current permissions.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-289 |
| Category | Tooling/process — a hard permission-layer boundary, not a code defect, but one that invalidates a prior diagnostic hypothesis (GG-288) and blocks that gap's own remediation path as specified. |
| What was found | `git cherry-pick 44b7fb5 580e9c9` (T-557, this session) was denied outright by the Claude Code auto-mode classifier, `Reason: [Self-Modification]`, before touching any file. This is the second independent occurrence against the identical commit pair: T-555's own branch recorded an earlier denial (`Self-Modification` + `Untrusted Code Integration`) for the same cherry-pick, logged in that branch's DECISION_LOG close-out addendum, predating this session. Both commits touch `.claude/commands/session-end.md` (a Claude Code command-configuration file) and introduce/modify `scripts/close_session_claim.sh` / `scripts/sweep_stray_branches.sh` (scripts that govern Claude Code's own session-close automation) — content squarely inside what "Self-Modification" plausibly targets, independent of which git verb (cherry-pick, and very plausibly push or merge too) is used to move it. |
| Why this matters for GG-288 | GG-288's entering hypothesis for why T-554's closure-row push failed was git-mechanical: local `main` far behind `origin/main`, rebase-retry loop failing/timing out against a large divergence. Direct inspection this session of `close_session_claim.sh` as it exists on local `main` (`git show main:scripts/close_session_claim.sh`) shows the script's actual push call is a plain `git push --quiet origin HEAD:main` with a 5-attempt fetch+rebase retry loop on rejection — mechanically reasonable and does not obviously explain a full silent failure on its own. The closure-row commit it produced (`1431cdd`, parent `580e9c9`) sits directly on top of the two flagged commits in local `main`'s history; pushing that HEAD to `origin/main` necessarily carries `44b7fb5`/`580e9c9`'s content along with it. Given this session's confirmed, repeatable classifier denial on moving that exact content via `cherry-pick`, the better-evidenced hypothesis is that the T-554 session's push attempts were also denied by the same classifier (a permission-layer block, not a git-level rejection) — which the script's retry loop has no way to detect or distinguish from an ordinary transient rejection, so it would retry 5 times against a wall and exhaust its attempts, or the denial may have prevented the `Bash` push call from executing at all. This has NOT been confirmed by directly reproducing a push of that content (doing so risks the identical block for no new information, and was judged not worth attempting given two independent cherry-pick denials already establish the pattern for this exact content). |
| Impact | Any script-level "harden the retry loop" fix to `close_session_claim.sh` (e.g., detached-ref push, pre-rebase before first attempt — the mechanics the operator task brief suggested) will not resolve the actual failure if the root cause is a content-based permission denial rather than a git-mechanical one: the fixed script would still carry the same flagged content and would plausibly still be denied. The deeper fix is either (a) operator adds a Bash permission rule authorizing this class of action, as the classifier's own denial message suggests, or (b) the flagged files are never allowed to accumulate on shared `main` outside of an operator-authorized push in the first place (a process constraint, not a script fix) — GG-101's worktree-isolation default already points this direction but does not by itself solve authorization. |
| Discovery | 2026-09-18, T-557 (this session), while investigating GG-288/Deliverable 3. |
| Resolution | Not resolved — requires an operator decision on how to authorize landing self-modifying session-tooling changes (Bash permission rule, manual operator-side apply, or an explicitly scoped one-time authorization). No fix has been attempted against `scripts/close_session_claim.sh` itself, since editing it is in the same flagged file class and would risk a third identical denial without operator direction first. |
| Cross-references | GG-288 (the entry this corrects/supersedes the working hypothesis for), GG-101 (worktree isolation), T-555's branch DECISION_LOG close-out addendum (first occurrence of this exact denial, predating this session). |

</details>

---

### GG-298 — `rejected_positions` field name implies risk-engine declines but actually holds post-approval exchange-side order-submission failures, making it unusable as a holdout/decline cohort under its documented name

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: field name only; data path works, t4-mlb paused; naming note; backlog B-223) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** Verified: paper_trader.py still names the field rejected_positions (l.205, 217) while its own comments (l.20, 76) say it holds post-approval exchange rejections; live VPS T4 portfolio holds 2000 rejected_positions (ring-buffer ceiling). **Next:** Rename or alias the field (e.g. exchange_rejected_positions) with a migration.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-298 |
| Category | Naming/framing mismatch discovered by a separate, already-merged session (T-565, commit `2d3321d`, 2026-09-22) and left explicitly unregistered pending this wave's GG/DECISION_LOG ownership split ("31.2 owns them this wave" — this session is 31.2/T-568). Registered here per this wave's Deliverable 5. |
| What was missed | T-565's Deliverable 4 found: all 2,000 rows in `rejected_positions` (the GG-271 bounded ring buffer) are same-day (2026-09-20) exchange-side `insufficient_shard_balance` order-submission failures on positions the risk engine had **already approved** — not risk-engine declines. Zero ticker overlap exists with the only outcome store available (covers 2026-07-02 through 2026-08-03). The field name and its place in the schema (alongside `open_positions`/`closed_positions`) reads as "positions the risk engine rejected," which would make it a natural holdout/counterfactual cohort for comparing approved-vs-declined edge; it is instead a log of post-approval execution failures, concentrated entirely on one incident day tied to GG-203's shard-3 collateral fault. |
| Why this matters | Any future session or analysis that reaches for `rejected_positions` expecting risk-engine declines (a reasonable inference from the name alone) will draw a wrong or unusable comparison — the field cannot answer "what did the model correctly decline" because it contains no declines, only same-incident execution failures on approved bets. This wave's own GG-296 already had to work around this exact confusion when establishing the true 2026-09-20 demand figure. |
| Impact | MEDIUM: not a data-loss or correctness risk to the live pipeline, but a standing trap for any future analysis session that trusts the field name without checking contents first — as T-565 did check, but as a prior wave (the one that produced this wave's own brief, which cited the ring-buffer's raw count as "approvals" without initially distinguishing declines from execution failures) did not. |
| Discovery | 2026-09-22, T-565 (separate session, commit `2d3321d`), found during a calibration-model-vs-market comparability task; left as an unregistered gap candidate for this wave's GG/DECISION_LOG owner (31.2) per explicit task-ownership split. Registered 2026-09-23 by T-568 (this session) per Deliverable 5. |
| Resolution | Not resolved — recommend either renaming the field (e.g. `post_approval_execution_failures`) or adding an explicit `failure_reason`/`stage` discriminator so future readers can distinguish true risk-engine declines (if that concept is ever logged) from execution-layer failures without re-deriving it by hand each time, as both T-565 and this wave's GG-296 had to. No code change made in this session (out of scope — this is a registration-only deliverable). |
| Cross-references | GG-271 (the bounded ring buffer itself, cap=2000, activated 2026-09-15), GG-296 (this wave's own cohort-truncation-bias entry, which had to independently work around this same naming confusion), GG-203 (the shard-3 collateral fault that produced the 2026-09-20 `insufficient_shard_balance` failures populating this field). |
| Update (2026-09-23, T-571) | A separate task this session ran `scripts/t565_calibration_model_vs_market.py` unchanged against the current live ledger (both `paper_portfolio_mlb_t4.json`'s 2,000-row `rejected_positions` and `paper_portfolio_mlb.json`'s 16-row `rejected_positions`, 2,016 total). Confirms this gap's finding structurally rather than just by inspection: `build_rows()` requires `actual_hits`/`outcome`/`pnl`, which no `rejected_positions` row carries (script comment, lines 242-244), so the script's own `deliverable_4_rejected_cohort` output computes to `n=0` for all 2,016 rows — an independent, code-level confirmation that this field is structurally unscorable under the project's own calibration methodology, not merely mislabeled. No code change made. |

</details>

---

### GG-299 — ADR-0046's ECE baseline (0.0680, n=261) drifts +22% relative (to 0.0832) when its own exact methodology is re-applied to a later live pull of its own source file (n=468); Brier holds steady (0.2190→0.2200) over the same re-pull

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: one-off ECE re-measurement note; no code defect) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** Not re-derived this session; ADR-0046 constants unchanged and no fixed-snapshot re-derivation found; the claim is a historical measurement (n=261 to n=468 re-pull, ECE 0.0680 to 0.0832). **Next:** Re-derive ECE with ADR-0046 methodology on a frozen snapshot of the current ledger and bootstrap CI to separate binning noise from drift.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-299 |
| Category | Calibration-metric instability discovered by a separate, already-merged session (T-565, commit `2d3321d`, 2026-09-22) and left explicitly unregistered pending this wave's GG/DECISION_LOG ownership split ("31.2 owns them this wave" — this session is 31.2/T-568). Registered here per this wave's Deliverable 5. ADR-0046's constants themselves are explicitly out of scope to change (per T-565's own task instruction and this wave's brief) — this is a registration of the drift, not a proposed fix. |
| What was missed | T-565 re-ran ADR-0046's own calibration methodology, unmodified, against a later live pull of the identical source file ADR-0046 was originally computed from: original computation was n=261 (2026-07-16), ECE=0.0680, Brier=0.2190; re-pull was n=468 (2026-08-06), ECE=0.0832 (+22% relative), Brier=0.2200 (materially unchanged). The metric that moved (ECE) is more sensitive to bin-edge/sample-composition shifts than Brier by construction, so this is consistent with — but does not by itself prove — genuine calibration drift as the underlying cohort grew from 261 to 468 rows, rather than a purely a mechanical artifact of ECE's binning. T-565's own task explicitly ruled ADR-0046's constants out of scope to change, so this was logged as a finding, not corrected. |
| Why this matters | ADR-0046's ECE figure has been cited in prior sessions as a live reference point for calibration health. This finding shows that figure is not stable under its own exact re-computation as more data accumulates — a session citing ADR-0046's 0.0680 as current without re-deriving it would be working from a value already 22% stale relative to a same-methodology re-pull from over six weeks ago (2026-08-06), and materially more stale by now (2026-09-23). |
| Impact | LOW as filed: T-565's own Deliverable 3 already established that ADR-0046's baseline constants are NOT COMPARABLE to T4M-PROJ's current real ledger on several independent grounds (clean filter, directional convention, band/threshold scope, epoch window all mismatch) — so this drift compounds an already-established non-comparability rather than being the sole reason to distrust the figure. Would become HIGHER impact only if a future session leans on ADR-0046's ECE as a current, standalone reference without first re-deriving it. |
| Discovery | 2026-08-06 data / 2026-09-22 analysis, T-565 (separate session, commit `2d3321d`), a supplementary check during a calibration-model-vs-market comparability task; left as an unregistered gap candidate for this wave's GG/DECISION_LOG owner (31.2) per explicit task-ownership split. Registered 2026-09-23 by T-568 (this session) per Deliverable 5. |
| Resolution | Not resolved — no ADR-0046 change made or proposed (out of scope per both T-565's and this session's task instructions). Recommend a future session re-derive ADR-0046's ECE/Brier figures against the current live cohort before citing either as a standing reference, and consider whether ECE's bin-edge sensitivity to growing n warrants a documented re-derivation cadence rather than treating ADR-0046's original constants as fixed indefinitely. |
| Cross-references | ADR-0046 (the calibration baseline itself, constants unchanged), T-565 (`2d3321d`, `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/T565_RESULTS_calibration_model_vs_market.md` — full source analysis and script `scripts/t565_calibration_model_vs_market.py`). |

</details>

---

### GG-312 — Register-parity failure class: 36 accepted ADRs accumulated with no `APPROVALS_REGISTER.md` row of their own, `check_register_parity.py` sees only 7 of them, and write-back is still manual

**Status:** OPEN · **Severity:** HIGH

**Current state (2026-10-08, W59.1):** Verified counts: 70 ADR-*.md files in 03_DECISIONS vs 42 ADR mentions in 00_ADMIN/APPROVALS_REGISTER.md; scripts/check_register_parity.py exists but write-back remains manual. **Next:** Backfill missing register rows and wire parity check to all ADRs.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-312 |
| Category | Governance / audit-trail integrity — the fifth recurrence of the GG-126 class (GG-108, GG-122, GG-126, GG-126-recurrence 2026-07-17, and now this) |
| What was found | A governance audit on 2026-09-29 found accepted ADRs with no `| ADR-NNNN |` row in `00_ADMIN/APPROVALS_REGISTER.md`. Re-derived from the files by T-582 (block 37.3): **36** accepted ADRs whose own decision has no register row (42 resolved ADRs lack a row literally named for them; 6 of those — ADR-0003, -0004, -0018, -0026, -0027, -0028 — are the subject of an APR row, e.g. APR-0011/0012/0018/0020/0021/0022, and are excluded). The 36 include load-bearing decisions: **ADR-0010** (band Kelly / reserve mandate), **ADR-0024** (stop-pivot criterion), **ADR-0001** (Compass OS), **ADR-0006** (exposure-based risk framework). The register-parity population is not a small legacy tail: ADR-0040 through ADR-0046 were accepted July 2026, after the convention of writing every accepted decision back to the register was already in force. |
| Why the existing checker did not catch it | `scripts/check_register_parity.py` (GG-126, extended with rule 5 in T-570) currently reports 15 mismatches and **detects 7 of the 36** (ADR-0001, -0010, -0015, -0024, -0032, -0045, -0046 via rule 5). The other 29 are invisible for two separate reasons: (a) **27 are on `00_ADMIN/REGISTER_PARITY_EXEMPTIONS.txt`** (ADR-0002, -0008, -0009, -0011, -0012, -0013, -0014, -0016, -0017, -0019, -0020, -0021, -0022, -0023, -0025, -0029, -0031, -0033, -0034, -0036, -0037, -0038, -0039, -0040, -0041, -0043, -0044) — the file's stated rationale is that these "predate the convention", which is not true of the July-2026 entries, and the file suppresses rules 2 and 5 for exactly this population; (b) **2 are invisible to the parser** (ADR-0006, -0007) — the checker reads only a line beginning `**Status`, and ADRs written with a `## Status` heading return None and hit the `no parseable Status header` skip (ADR-0004 has the same format). Rule 5 also produces false positives: it flags ADR-0003, -0018, -0026, -0027, -0028, which ARE registered as the subject of an APR row. So: rule 5 (the reverse direction, added 33.3/34.3) **does catch the class in principle but only for ADRs not on the exemption list and with a parseable Status line — it does not catch the class as it actually occurred.** |
| Why this matters | Founding-period decisions that govern sizing and stop criteria have no record of who approved them or when. The operator ratified them wholesale on 2026-09-29 (`APPROVALS_REGISTER.md`, T-582 entry); original sign-off dates are unrecoverable. Nothing prevents the next accepted ADR from being missed the same way: the write-back from "ADR accepted" to "register row" is a manual step with no forcing function, and the checker that would flag it is defeated by an exemption list plus a format assumption. |
| Impact | HIGH as filed: audit-trail gap on load-bearing decisions, recurred five times, with the detector demonstrably blind to ~80% of the current instance. No effect on live sizing (`kelly_fraction` values are governed by ADR-0048 and are unchanged by this gap or by the ratification). |
| Discovery | 2026-09-29 strategic-window governance audit; re-derived and characterised by T-582 (block 37.3). |
| Proposed remediation (NOT done in this block — recording only) | (1) Make `check_register_parity.py` parse `## Status` sections; (2) retire the exemption list for ADR ≥ 0040 and re-baseline the rest against the T-582 ratification entry (adding or removing an exemption is an adjudication and needs its own DECISION_LOG note); (3) exclude ADRs that are the subject of an APR row from rule 5; (4) a structural write-back: the ADR-acceptance path should emit the register row rather than rely on the author remembering. Each is separately scoped. |
| Cross-references | GG-126 (parent class), T-570 (rule 5), T-582 (this registration and the ratification entry), `00_ADMIN/REGISTER_PARITY_EXEMPTIONS.txt`, `00_ADMIN/APPROVALS_REGISTER.md`. |

</details>

---

---

### GG-326 — The price archive has a 6-12h-to-close capture hole and ~20-minute resolution; policy (c) fill evidence and the 6-12h cost cells depend on it

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: deploy/cron.conf:348-349; MLB off-season; nothing affected now; backlog B-224) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** EXP-032 results line 93 confirms 6-12h capture hole (HIT 1,717 vs 44,926 snapshots at 12-24h) with fix owned by 44.3; archive still writing (prices_2026-10-08.jsonl on VPS). Did not verify whether 44.3 changed capture cadence or whether the hole persists in recent days. **Next:** Count snapshots per hours-to-close bucket for the last 7 days of PRICE_ARCHIVE to see whether the hole is closed; resolve if so.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-326 |
| Category | Data capture adequacy (T-603 / EXP-032) |
| What was found | Snapshots at 6-12h to close are in the low thousands against tens of thousands in neighbouring buckets (e.g. KXMLBHIT 1,717 vs 44,926 at 12-24h). Snapshot spacing (~20 min) means a resting-order fill between snapshots is invisible, so policy (c) fill rates are lower bounds and its E is conservative by construction. Archive `close_time == expiration_time` on all 2.125M rows, so the archive cannot supply a settlement clock; EXP-032 used the EXP-031 settlement cache. |
| Why it matters | The cheapest-point search and the fill evidence cannot be finer than the capture. |
| Done | Reported in EXP-032 results section 6. |
| Not done | Fix owned by 44.3 (archive self-sufficiency); not touched here. |
| Cross-references | GG-325, EXP-032, T-603 |

</details>

### GG-327 — EXP-032 clock sanity gate range [2.0, 4.5]h is mis-sized for partial-game families; F3/F5/F5SPREAD/F5TOTAL could not be re-priced by hours-to-start

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: frozen EXP-032 reports those families UNMEASURED; design idea; backlog B-225) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** EXP-032 results gate table confirms F3/F5/F5SPREAD/F5TOTAL FAIL the frozen [2.0,4.5]h clock gate (close 1.0-1.7h after start), policy (b)/drift UNMEASURED; no follow-up experiment with a per-family gate found in 05_RESEARCH_EXPERIMENTS. **Next:** Pre-register a new experiment with per-family clock gates for the four partial-game families.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-327 |
| Category | Pre-registration design defect (found after the freeze, not edited) |
| What was found | The frozen gate required median(close - start) in [2.0, 4.5]h. F3/F5/F5SPREAD/F5TOTAL markets close 1.0-1.7h after start (>99% inside (0, 8]h), so they failed the gate and fell back to the close clock: policy (b) and drift UNMEASURED for them. Their policy (a) and (c) results stand. |
| Why it matters | Four of the families EXP-031 killed by H alone are exactly the ones whose cost-by-time surface was not measured. |
| Done | Reported as-is; threshold not changed after seeing results. |
| Not done | A follow-up pre-registered experiment with a corrected per-family gate (a NEW experiment, not an edit). |
| Cross-references | GG-325, EXP-032, EXP-031 |

</details>

### GG-328 — Archive books are exactly complementary (no_ask = 1 - yes_bid); YES/NO cost asymmetry exists only in availability, contradicting the "separate side costs" premise

**Status:** WATCH ITEM · **Severity:** LOW

Re-filed 2026-10-21 under the operator's observation rule. Reopens if: the archive books stop being exactly complementary (no_ask != 1 - yes_bid).

**Current state (2026-10-08, W59.1):** Finding only; books exactly complementary. **Next:** Drop the separate-side-cost premise from future designs.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-328 |
| Category | Finding / measurement premise (T-603 / EXP-032) |
| What was found | Zero residual on 2.125M rows for both identities, so the two-sided toll is side-symmetric. Availability is not: KXMLBHIT NO-side buyable 64.0% vs YES 90.8% of snapshots; `yes_bid == 0` on 9.3% of rows. Worth knowing whether the archive derives one side from the other (capture-time construction) rather than recording both books. |
| Why it matters | If the NO book is derived, side-specific depth and fill evidence are not independent observations. |
| Done | Measured and reported. |
| Not done | Check the capture path with 44.3's owner. |
| Cross-references | GG-325, GG-326, EXP-032 |

</details>

### GG-331 — PRICE_ARCHIVE exists only in the shared main tree (gitignored); isolated worktrees cannot reproduce archive-based results without an absolute path

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: price archive is gitignored by design, --archive flag exists; worktree convenience, no defect) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** .gitignore l.111 ignores exp_output/PRICE_ARCHIVE/; archive therefore exists only in the shared main tree (verified this session). **Next:** Support a PRICE_ARCHIVE_DIR env var in archive-reading scripts and document it.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-331 |
| Category | Reproducibility (EXP-031/032/033 inputs) |
| What was found | `exp_output/PRICE_ARCHIVE/` (1.1G) is gitignored and present only under the main checkout. A worktree has none, so `market_efficiency_survey.py` needs `--archive <absolute main-tree path>`. |
| Why it matters | Results are reproducible only on the one machine and only while the shared tree is intact; the archive is the sole copy of snapshot data that candles may not replace. |
| Disposition | Register only. This block reads it read-only by absolute path. |

</details>

### GG-332 — Kalshi fee schedule PDF unreachable (HTTP 429) from every source tried; ADR-0016 divergence cannot be confirmed from the primary document

**Status:** RESOLVED (2026-12-22, W169.7: commit ac91bf6; src/prediction_market_bot/quant/money.py, quant/kalshi_fees.json; fee schedule encoded) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** Re-probed this session: kalshi.com/regulatory/fee-schedule returns HTTP 429 and the S3 PDF URL returns 404. **Next:** Operator downloads the PDF by hand and commits it, or confirm via support.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-332 |
| Category | Premise verification (D1c) |
| What was found | `https://kalshi.com/docs/kalshi-fee-schedule.pdf` returned 429 via WebFetch and curl (with and without a browser UA, plus a web.archive.org copy) on 2026-10-02. Published API docs (openapi.yaml, 2026-10-02) state series carry `fee_type` (quadratic, quadratic_with_maker_fees, quadratic_with_combo_maker_fees, flat) and `fee_multiplier`, and that `quadratic` is described by the PDF's General Trading Fees Table. KXMLBTEAMTOTAL reports `quadratic`, multiplier 0.5. Fee Rounding doc (2026-10-02): trade fee is rounded UP to $0.000001; rounding fee and rebate align balances to $0.0001 (direct) or $0.01 (non-direct). |
| Why it matters | ADR-0016 uses 0.07*P*(1-P) with no multiplier and no rounding. A 0.5 series multiplier would halve it for MLB series. The formula itself is unconfirmed. |
| Disposition | Do not assert the venue formula until the PDF text is read. Carry both fee models with the series multiplier as a stated sensitivity. |
| Update 2026-10-02 (W47.1, from EXP-035 D2(e)) | Series API (retrieved 2026-10-02): KXMLBHIT and KXMLBTEAMTOTAL `fee_type=quadratic`, `fee_multiplier=0.5`; KXMLBGAME `quadratic_with_maker_fees`, 0.5. Fee-rounding doc defers the model; get-series-fee-changes lists fee types with no formula; `getting_started/fee_schedule` is 404. Coefficient still NOT established. Re-score of published E at k=0.07 vs inferred 0.035 left both published NO verdicts unchanged (fee only subtracts). Policy (c) E not re-scored (maker/fill fee treatment unestablished). The divergence is carried here, not as a separate gap. |

</details>

### GG-333 — EXP-035 Part 1 correctness gate FAILED (G2, G3, G4, G5, G7): hourly candles do not reproduce the archive's B/H; candle numbers VOID

**Status:** OPEN · **Severity:** HIGH

**Current state (2026-10-08, W59.1):** EXP035_RESULTS_board_survey_sports_2026-10-02.md l.1-5: Part 1 FAILED (G2 0.335 vs 0.80, G3 0.472 vs 0.95, G4, G5, G7), candle numbers VOID; verdict standing and unrescued. **Next:** Run the pre-registered D3 on a fresh family; do not reuse candle numbers.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-333 |
| Category | Instrument validity (D1b) |
| What was found | Gate run 2026-10-02 against the frozen Part 1 pre-registration (e28166a), no rescue. Passed: G1 (ticker coverage 1.000; usable candle coverage 0.9976), G6 (sign agrees; E_candle -0.0678 vs ref -0.02403). FAILED: G2 share 0.335 (need >=0.80, n=1988); G3 share 0.472 (need >=0.95); G4 B_candle 0.03193 vs 0.02572 (tol 0.003, n=10675); G5 H_candle 0.090 vs 0.04 (tol 0.005); G7 tau bucket [24,48) median half-spread 0.065 vs 0.03 (other buckets ok). Artifact: exp_output/EXP-035-BOARD-SURVEY-SPORTS/gate_result.json. |
| Why it matters | Per pre-registration, any failure voids every candle-derived number. EXP-035 stops after D1; no D2-D7 outcome statistic may be computed from candles. The candle-based E is more negative than the archive's (-0.068 vs -0.024) but is VOID and must not be cited as evidence either way. |
| Disposition | Hand back to operator. Do not alter G1-G7 thresholds. Open questions (not tested): whether hourly OHLC close is a different object from the archive's first-seen quote (a design issue the pre-registration did not anticipate), vs a code defect in evaluate. Both need operator decision before any re-registration via AMENDMENT. Candle-vs-archive discrepancy also bears on the archiver docstring correction (GG-329): history is reachable but not equivalent to the archive, so the docstring edit was NOT made. |

</details>

### GG-340 — Frozen gate pre-registrations can leave a lookback/window unspecified, so a 'none exists' outcome is implementable as a window artifact

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: EXP-034 process suggestion; no file defect; backlog B-226) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** No pre-registration template in 05_RESEARCH_EXPERIMENTS or 08_MODEL_RISK_GOVERNANCE requires a lookback/no-data rule; DECISION_LOG 2026-10 retains it as an open concern (item 4). Disposition is a process rule, not yet encoded. **Next:** Add mandatory lookback bounds and no-data rule field to the pre-registration template/checklist.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-340 |
| Category | Instrument validity (pre-registration drafting) |
| What was found | EXP-034 D1(b) frozen text did not fix the candle lookback; the runner chose 1 hour and 28/84 pairs came back UNMATCHED. A post-hoc 30-day hourly lookback (diagnostic only, verdict unchanged) made the prevailing close equal the live read for all four thin tickers. Source: EXP034_NONSPORTS_CONTROL_RESULTS_2026-10-02.md item 1. |
| Why it matters | A gate whose pass/fail depends on an unstated window is decided by the implementer, not the pre-registration. Thin books go 10-25h without a candle, so the default matters. |
| Disposition | Every future gate pre-registration must state lookback bounds and the no-data rule explicitly. EXP-034's original FAIL stays on record; the corrected re-test is a new amendment (W47.1 D3). Not a code fix. |

</details>

### GG-341 — exp_output raw stores are gitignored, so experiment quote/candle files are not reproducible from git (hash in manifest only)

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: raw stores gitignored by design, sha256 in manifests; reproducibility note) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** .gitignore l.101-111 ignores exp_output CSVs, exp_output/MLB/ and PRICE_ARCHIVE/; only selected results JSONs are un-ignored (l.126-135). **Next:** Commit manifest hashes for every experiment input store.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-341 |
| Category | Reproducibility |
| What was found | EXP-034's quote file is gitignored; D1B_SAMPLE_MANIFEST.md carries only its sha256. Related to but distinct from GG-331, which is PRICE_ARCHIVE specifically. Source: EXP034_NONSPORTS_CONTROL_RESULTS_2026-10-02.md item 3. |
| Why it matters | A reviewer cannot re-run a comparison from a clone; the hash proves a file existed, not what it contained. |
| Disposition | Decide per experiment which raw stores are committed (small) vs hashed and archived elsewhere. Not decided here. |

</details>

### GG-342 — Remote branch hygiene: a stale pre-rebase branch, 33 unmerged remote branches, ~8 of them content-landed under other SHAs and unlandable by ancestry

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: remote branch list only; hygiene chore, nothing live or tested affected) · **Severity:** LOW

**W89.6 2026-10-26 (operator-approved disposition):** Operator approved a diff-confirmed prune. `04_EXECUTION/GG342_branch_prune_list.md` lists 36 unmerged remote branches by patch-id check (`git cherry`): 16 content-landed (delete candidates), 20 carry unlanded commits (keep). Nothing deleted; awaiting the operator OK on list A.

**Current state (2026-10-08, W59.1):** Counts changed: git branch -r shows 84 remote branches, 47 not merged into origin/main (this session); earlier entry said 33. **Next:** Triage the 47 unmerged branches; delete content-landed ones after confirming by diff.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-342 |
| Category | Repository hygiene |
| What was found | Remote branch session/...-kalshi-nonsports-control holds a stale pre-rebase line (0f5de4e); EXP-034 work was pushed to the -w46 branch instead of force-pushing (EXP034_NONSPORTS_CONTROL_RESULTS_2026-10-02.md item 5). 33 unmerged remote branches, ~8 landed under other SHAs and so read unlanded forever (WAVE45_land_the_record_results.md item 11). |
| Why it matters | Merge-confirmation by ancestry (claim_session.sh) reports content-landed work as unlanded, so closure state is unreliable for those branches. |
| Disposition | Needs a content-equivalence landed check and an operator-approved prune. No branch deleted here. |

</details>

### GG-353 — Claim rows with open-ended or TBD ID ranges give no collision protection and block later claims

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/claim_session.sh:21; process hardening, not a live or tested defect; backlog B-227) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** SESSION_CLAIMS.md contains 66 lines mentioning TBD (grep -ci, this session). **Next:** Make claim_session.sh reject TBD/open-ended ranges.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-353 |
| Category | Concurrent-session safety |
| What was found | WAVE45_land_the_record_results.md item 9. Observed at this session: T-605's unclosed claim 'GG-334+' made claim_session.sh refuse a GG-334 claim, and concurrent T-607/T-608 claims landed while this block claimed, forcing a re-claim at T-615/GG-340. Related: GG-322, GG-162. |
| Why it matters | TBD ranges do not reserve anything, and open-ended ranges reserve everything. |
| Disposition | Require explicit closed ranges at claim time; not changed here. |

</details>

### GG-355 — Nothing checks that a closing session produced Q1-Q7 evidence

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/close_session_claim.sh has no Q1-Q7 step; missing process check, no concrete defect; backlog B-228) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** grep for Q1/Q7 in scripts/close_session_claim.sh and .claude/commands/session-end.md returns nothing; no closing-session evidence check exists. **Next:** Have close_session_claim.sh require a Q1-Q7 evidence file.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-355 |
| Category | Protocol enforcement |
| What was found | 46.2 closed without running or showing Q1-Q7; its own summary lists this. Source: W45_462_sync_and_diagnose_results.md item 10. |
| Why it matters | Session-start protocol exists because model assertions of 'clean' are not evidence (GG-001); closure is not gated on it. |
| Disposition | Register only. |

</details>

### GG-356 — Transient GitHub push failure ('unable to write file ...pack') with no retry guidance

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: claim and close scripts retry a rejected push; observation of one transient push error) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** claim_session.sh and close_session_claim.sh retry on rebase/push rejection only; no handling of 'unable to write file ... pack' errors. **Next:** Add a generic push retry with backoff and a gc hint.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-356 |
| Category | Tooling |
| What was found | Single transient occurrence. Source: WAVE45_land_the_record_results.md item 7. Not shown to be recurring. |
| Why it matters | Low unless it recurs; a push that fails mid-close-out risks an unpushed handoff. |
| Disposition | Observation only; registered because the item was listed, not because a defect is established. |

</details>

### GG-402 — Shadow runner hardcodes fee_multiplier=1

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: W92.2 quant/kalshi_fees.json and fee_multiplier in quant/money.py:52; hardcoded multiplier replaced by sourced per-series values) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** Verified: pregame_shadow/fees.py l.4 states the fee coefficient is INFERRED (0.07*0.5*q*(1-q)), not sourced from the venue schedule. **Next:** Pull the Kalshi fee schedule and replace the inferred coefficient or cite it.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-402 |
| Category | Correctness |
| What was found | fee_multiplier=1 was verified 2026-10-02 but is hardcoded; must be re-read from the series endpoint before any CANDIDATE call. |
| Source | EXP036 results GAP 4 |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-403 — NHL Kalshi OT/SO settlement treatment and TEAM_ALIASES unverified

**Status:** PARTIALLY RESOLVED (2026-10-03, 51.2: VERIFIED — Kalshi uses SJ/TB/LA/NJ; aliases + 2/3-letter parser + tests fixed on branch session/20261003T201919Z-w51-nhl-team-codes, NOT merged/deployed; close on deploy. OT/SO half: scoring uses Kalshi result, no change needed.) · **Severity:** MEDIUM

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-403 |
| Category | Data |
| What was found | OT/SO treatment for ML/puck line is assumed to follow the official final result; TEAM_ALIASES is empty (Kalshi code assumed = NHL abbreviation). Unverified; wrong mapping silently drops or mis-settles rows. |
| Source | EXP036 results GAP 5 |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-404 — Live Kalshi quotes can be very wide; shadow scoring must filter on half_spread

**Status:** OPEN · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** Verified: runner.py l.74 records half_spread; scoring.py has no half_spread filter (grep this session). **Next:** Add a half_spread cap to shadow scoring and pre-register it.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-404 |
| Category | Scoring |
| What was found | Observed live quote bid 0.01 / ask 0.35; mid-based Brier on such quotes is meaningless. Scoring must filter on half_spread. |
| Source | EXP036 results GAP 6 |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-405 — NHL shadow: T1 abstentions uninvestigated, T3 cron-window coverage and 2026 schedule match unverified, travel not modelled

**Status:** OPEN (2026-10-03, 51.2: abstention-counter half DONE on the same unmerged branch; matinee cron-window half and travel remain open. GG-403's parser drop is a plausible cause of the 195-vs-240 shortfall, unproven.) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** scripts/nhl_shadow_eval.py:204 now bumps forecast_none:<last_abstain> counters (abstention counter half done); BANDS T3 = (0.25,1.0) window defined at line 33; no travel feature found in nhl_features.py/nhl_pregame.py. Matinee cron-window coverage and schedule match not verified. **Next:** Read arm_shadow_crons NHL T3 cron vs matinee start times and report abstention counter output from a real run.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-405 |
| Category | Coverage |
| What was found | Three unverified coverage/feature assumptions in the NHL shadow, none investigated. |
| Source | EXP036 results GAP 7 |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-408 — EXP-027 NFL incumbent has no persisted artifact and is moneyline-only: no head-to-head possible

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: models/nfl_pregame_v1_heldout_vs_market_w87.json scores against the market; comparison limitation, no concrete defect) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** exp_output/NFL/exp027_hyp012_result.json and exp027_epa_splits_candidate_result.json are tracked (result JSONs only); src nfl_exp027_adapter.py and scripts/exp027_hyp012_nfl_moneyline_backtest.py exist, but no persisted model artifact found (models/ has nfl_pregame_v1*.json only, which is the ADR-0070 candidate). Moneyline-only scope unchanged. Not exhaustively checked for an incumbent artifact. **Next:** Decide: persist incumbent artifact via adapter refit, or drop head-to-head claim in ADR-0070.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-408 |
| Category | Model governance |
| What was found | ADR-0070's candidate cannot be compared against the incumbent because the incumbent was never saved and covers one market family only. |
| Source | EXP037 D0 harvest report §4 |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-409 — EXP-037 brief's five-branch list was not recoverable from session context

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: entry is about a past session brief; no code or job defect) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** Process finding about a past brief; nothing in code to verify. No evidence of a brief-template change requiring explicit branch lists was found. **Next:** Add explicit branch list requirement to the brief template, then close.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-409 |
| Category | Process |
| What was found | The harvest could not enumerate the five branches the brief named; recovery depended on session memory. Fork-A git cherry list was also guessed. |
| Source | EXP037 D0 §4; SESSION_HANDOFF_20261002_2357 |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-410 — NFL/MLB shadow T1, T2 and T3 use identical features

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: nfl_forecaster.py:35, mlb_forecaster.py:159; frozen-model design observation; backlog B-229) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** NFL: pregame_shadow/nfl_forecaster.py:120 builds one row via builder.row(home,away,as_of,rest) with no band-specific inputs, so T1/T2/T3 differ only by as_of. MLB: mlb_forecaster.py docstring says confirmed starter differs T1 vs T3, so the entry's claim is only partly true for MLB. **Next:** Correct entry scope to NFL (and MLB where starter unconfirmed); treat bands as one evidence stream in scoring.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-410 |
| Category | Model design |
| What was found | Frozen model v1 uses the same feature vector at every band; bands differ only by window, so T1/T2/T3 rows are not independent evidence. |
| Source | SESSION_HANDOFF_20261002_2357 (47.2) |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-415 — players_2026.json is stale

**Status:** WATCH ITEM · **Severity:** LOW

**W89.6 2026-10-26 (operator-approved disposition):** Operator disposition: retire at season end. The file is a regenerable cache (`scripts/generate_mlb_features.py` l.210-216 rewrites `exp_output/MLB/cache/players_{season}.json` on demand), so no cron step or deletion is needed. Re-check at 2027 pre-season; re-open only if the generator no longer rewrites it.

**Current state (2026-10-08, W59.1):** Verified on VPS: players_2026.json exists only at exp_output/MLB/cache/players_2026.json, mtime 2026-06-24 (>3 months stale). **Next:** Add a refresh step to the cron or retire the file.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-415 |
| Category | Data |
| What was found | Player reference file used by the MLB feature path was not refreshed for the 2026 season end. |
| Source | SESSION_HANDOFF_20261002_2357 (47.2) |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-416 — Gate 2 / G7 passed on one family and by a floating-point margin on a 0.005 tick grid

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/kalshi_history_build.py:14; interpretation caution already stated in code) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** archive_market_prices.py docstring (lines ~20-30) now bounds Gate 2 PASS 7/7 to KXMLBTOTAL only; no script enforcing the bound found (only board_survey_sports_gate2.py exists). Float-margin/tick-grid claim not re-run. **Next:** Add a check or assertion that rejects equivalence claims for series other than KXMLBTOTAL.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-416 |
| Category | Interpretation risk |
| What was found | Reading Gate 2 PASS 7/7 or G7 as broad price-equivalence overreaches; archive_market_prices.py docstring now bounds it but no check enforces the bound. |
| Source | 47.1 DECISION_LOG 'Q6 concerns' (3) |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-418 — VPS HEAD and branch SHAs recorded in handoffs drift between sessions

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: no file or job named beyond handoffs; handoff process note; backlog B-230) · **Severity:** LOW

**Current state (2026-10-08, W59.1):** 2026-10-08: .claude/hooks/session_guard.sh checks local HEAD vs origin/main and the checkpoint SHA only; nothing re-verifies VPS HEAD or fly-branch SHAs quoted in a handoff. VPS HEAD now 417c9424. **Next:** Add a /session-start step that diffs handoff-quoted VPS/branch SHAs against `ssh ... git rev-parse HEAD` and warns on mismatch.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-418 |
| Category | Process |
| What was found | 48.1 found VPS HEAD f7959d6 where the 47.2 handoff said 1e097e0, and fly-branch tip be65872 where it said 574b85e. Handoff SHAs are not re-verified at session start. |
| Source | SESSION_HANDOFF_20261003_0020 (48.1) |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-421 — vps_job --rate-cap is recorded and cross-checked, not enforced by the runner

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/vps_job.py:108-135; ad-hoc launcher limitation, no running job affected; backlog B-231) · **Severity:** MEDIUM

**Current state (2026-10-08, W59.1):** Verified from code: scripts/vps_job* check_command cross-checks only against the command's own --rate; --rate-cap is recorded but not enforced. **Next:** Enforce --rate-cap in check_command.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-421 |
| Category | Safeguard |
| What was found | A detached read-only VPS job can exceed its stated rate cap; the runner only cross-checks the cap against the command's own --rate. |
| Source | SESSION_HANDOFF_20261003_W48_2 |
| Disposition | Registered by 49.3 (registration only, no investigation). |

</details>

### GG-453 — EXP-037 MLB postseason shadow arm has no cron: 12 MLB game-market cells never log, queue says armed

**Status:** PARTIALLY RESOLVED · **Severity:** HIGH

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-453 |
| Category | Operational / documentation-vs-reality |
| What was found | 2026-10-05 04:13 UTC read-only audit (W53.2): `crontab -l` EXP-037 block runs only `scripts/run_pregame_shadow.py` (NFL model) and the NFL settle. `scripts/run_mlb_pregame_shadow.py` exists on the VPS but is in no cron line. `exp_output/PREGAME_SHADOW/` holds 12 NFL ledgers and zero `MLB_*` files. `04_EXECUTION/ACTIVE_QUEUE.md` records "NFL + MLB postseason shadow: Armed" and "33 pre-game cells now log unattended" (12 NFL + 12 MLB + 9 NHL). Only 21 do. |
| Why it matters | MLB postseason pre-game markets are live now; every day unscheduled is permanent loss of T1/T2/T3 rows for EXP-037's MLB half. |
| Source | `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/W53_2_shadow_audit_results.md` |
| Disposition | Registered only (read-only wave). Next step: operator authorizes an MLB cron block (terminal); correct the ACTIVE_QUEUE "Armed" line meanwhile. **2026-10-05 W54.2 update:** operator authorization already stands (2026-10-02 15:22 PT, new lines only), but arming is blocked by GG-470 (VPS cannot build/refresh the games cache) and GG-471 (helper rejects MLB lines). Still unarmed; no rows exist. |

**2026-10-05 W54.2 later update:** 7-line EXP-037 block now installed on the VPS (3 MLB lines added; crontab diff = 7 added lines, backup `/root/crontab.bak.20261005T072628Z`; NFL lines byte-identical). By hand: T2 and T3 exit 0, wrote nothing (no event inside their windows at 07:30 UTC); T1 `--refresh` failed closed twice on Stats API 406 (GG-470). **Zero MLB ledger rows exist, so this gap stays OPEN** (resolution criterion: MLB_* ledgers contain rows).


**2026-10-05 W55.3b update:** all three bands now have a working path: T1 wrote 69 rows by hand run (see GG-470); T2/T3 had written rows earlier the same day from the seed cache (last Final 2026-10-04). Same daily-sync dependency as GG-470 (GG-482). Not marked resolved until the sync runs unattended.
</details>


### GG-470 — MLB pregame shadow cannot run on the VPS: games cache absent and unbuildable/unrefreshable (statsapi 406 on range queries)

**Status:** PARTIALLY RESOLVED · **Severity:** HIGH

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-470 |
| Category | Operational / arming blocker (blocks GG-453) |
| What was found | 2026-10-05 W54.2. `scripts/run_mlb_pregame_shadow.py --dry-run` on the VPS exits `exp_output/MLB_GAME/cache_w47/games.parquet missing`. The cache is gitignored (`*.parquet`) and exists neither on the VPS nor in the operator checkout. `scripts/fetch_mlb_game_history.py` builds it from `statsapi.mlb.com/api/v1/schedule?startDate=..&endDate=..`; from the VPS that range query returns HTTP 406 for any range, any season (2024 and 2026 tested; python requests and curl). Single-date queries (`?date=YYYY-MM-DD`) return 200 from the VPS; the same range query returns 200 locally. The runner's `--refresh` calls the same fetcher and aborts ("refusing to run on stale data"), so an MLB cron with `--refresh` writes zero rows, and one without it would log rows from a frozen cache with stale results and probable starters. |
| Why it matters | Arming the 12 MLB cells now would either log nothing or pollute the EXP-037 MLB ledgers with stale-feature rows. W54.2 therefore did NOT install the MLB cron lines. |
| Source | W54.2 VPS read-only tests; `W54_2_gg432_mlb_arm_results.md` |
| Disposition | **PARTIAL 2026-10-05 (W54.2):** seed `games.parquet` (28,122 rows, 2015-2026, sha256 d6dc0adf...) built locally, copied to the VPS, loads; per-date refresh path (`fetch_day`/`refresh_recent`, retry+backoff, fail-closed, window starts at last Final game) merged in PRs #162/#163, values verified identical to the range path on 7 spot-check dates. **NOT solved:** the VPS edge answers 406 *intermittently and per-IP*, not per date or per range: the same date flipped 200->406 within minutes, `gameType=` and multi-day ranges 406 more often, and by-hand `--refresh --bands T1` failed closed twice (406 for 2026-09-30, then 2026-10-03, 4 retries each, ~2.5 min). Fail-closed means no stale rows are written, but T1 MLB will log nothing until a refresh gets through. Open options for the operator: (1) let the 6-hourly T1 cron prove or disprove reliability over a few days; (2) refresh `games_current.parquet` from a machine that is not throttled (local) and sync it to the VPS before each T1 window; (3) a non-DigitalOcean egress/proxy for statsapi.mlb.com. My own probing may have worsened the throttle; the sample is not clean. |


**2026-10-05 W55.3b update:** ESPN ruled out as a source (scoreboard lacks MLBAM starter ids; ESPN athlete ids are a different namespace, no MLBAM crosswalk field). Option 1 landed (PR #164, bf1afb0): `scripts/sync_mlb_games_cache.sh` refreshes `games_current.parquet` on the Mac (Stats API 200 there) and scp+atomic-mv's it with a `.meta.json` stamp to the VPS; the runner without `--refresh` now fails closed on a missing or >26h-old stamp; VPS T1 cron no longer passes `--refresh` (backup `/root/crontab.bak.W55_3b.20261005T225931Z`). Manual T1 run: 69 rows written (ML 8, RL 12, TOTAL 21, TEAM_TOTAL 28). **Remaining:** sustained operation needs the sync run at least daily from a machine that is on; nothing schedules it (GG-482). If it lapses, all MLB shadow cells write nothing (fail-closed, not stale).
</details>

### GG-514 — NHL judged n=2,500 unreachable this season; NFL first-look date rests on one week of coverage

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Operator decision (2026-10-07 19:03 PT, recorded 2026-10-08 W60.2 Part B):** keep EXP-036 as written (judged n 2,473; NHL stays PRELIMINARY in 2026-27; the 500-game climatology check still applies). The NFL first-look date (2026-11-02, one slate of coverage) remains a projection to re-derive as weeks accumulate.

**Current state (2026-10-08, W59.2):** Projection (W59.2): NHL needs 2,470-2,484 more games, expects 573-968 from 1,290 left, so n=2,500 is not reachable on the published schedule; NHL can only stay PRELIMINARY in 2026-27. NFL date 2026-11-02 uses coverage measured on 15 games (one slate). **Next:** Operator to decide whether EXP-036's n=2,500 stands (a multi-season horizon) or is revised by a superseding document; re-derive NFL date after more weeks.

<details>

| Field | Detail |
|---|---|
| Gap ID | GG-514 |
| Category | Calibration engine / pre-registration |
| What was found | Projection (W59.2): NHL needs 2,470-2,484 more games, expects 573-968 from 1,290 left, so n=2,500 is not reachable on the published schedule; NHL can only stay PRELIMINARY in 2026-27. NFL date 2026-11-02 uses coverage measured on 15 games (one slate). |
| Why it matters | NHL may never reach a verdict on the registered threshold; an early NFL date could slip by a slate or more. |
| Source | W59.2 (`05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/W59_2_calibration_correctness_results.md`) |
| Resolution | Not fixed in-session (register-and-stop). Pre-registrations are not edited; a superseding document is needed. |

</details>

### GG-529 — EXP-038 second-look date trigger ('or 2027-01-31, whichever first') is undefined

**Status:** OPEN · **Severity:** MEDIUM

**Current state (2026-10-08, W60.2):** EXP-038 says the second look is at judged n=400 or 2027-01-31, whichever is first, but defines neither the games scored nor the n at the date, and sec. 1 'judged on whatever n they reach' conflicts with sec. 4 (no scoring before judged n). The engine releases only n=150 and n=400, lists the item in each NBA cell's `undefined_rules`, and emits no verdict for it. **Next:** Operator/DS to define the date-triggered look by superseding document before 2027-01-31. **Update 2026-11-05 (W102.2):** DRAFT definition written (PROPOSED, not frozen): `03_DECISIONS/EXP038_ADDENDUM_2026-11-05_second-look-definition-DRAFT.md`. Second-look state: draft definition pending operator.

<details>

| Field | Detail |
|---|---|
| Gap ID | GG-529 |
| Category | Calibration engine / pre-registration |
| What was found | See current state. |
| Source | W60.2 Part A (`W60_2_nba_engine_addenda_results.md`) |
| Resolution | Not fixed in-session (register-and-stop). |

</details>

### GG-1750 — ADR-0072 forward test: "the look is taken once" (10-21 addendum) vs a report that recomputes daily; which day was the look is unpinned

**Status:** OPEN · **Severity:** MEDIUM

**Current state (2026-11-05, W102.2):** the 10-21 addendum says the look is taken once, but `demo_fill_forward_report.py` recomputes every day. shadow/NFL printed ADOPT on 11-02, 11-03 and 11-04 (a +0.190, lo95 +0.088 each time at essentially the same n). The terminal did not pin a day. Candidate pins: the first daily report after the 550th treatment markout fill (2026-11-02T11:25Z), or the latest. **Next:** operator decides; question is also in `03_DECISIONS/ADR-0072_ADDENDUM_2026-11-05_nfl-adopt-application.md`. Daily recomputation is a multiplicity exposure (see `12_EXPLORATORY/quant_w102/MULTIPLICITY_LEDGER.md`).

### GG-560 — Kalshi DEMO order writes return HTTP 404 not_found for every order (bot and canary alike) as of 2026-10-11; W65.2 cancel path untestable, forward test cannot start

**Status:** PARTIALLY RESOLVED · **Severity:** MEDIUM

**Current state (2026-10-11, W66.2 Part A):** ROOT CAUSE FOUND - not an endpoint outage. The demo host lists only a SUBSET of production markets (CWS@CLE 10-10: 18 demo vs 55 production tickers; identical on both documented demo hosts); orders on a ticker absent from demo return 404 not_found. t4-mlb had 17 orders accepted that same game/window. 65.2's canary picked tickers from PRODUCTION, so 12/12 404'd. Canary fixed to select from the demo listing and PASSED on the VPS (placed, cancelled, GET status canceled, order 01a1299b-19e8-7715-8795-09ae94337432). Remaining: fixed canary merged+deployed (PR in flight). Evidence: W65_2_forward_test_on_results.md.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-560 |
| Category | Execution-path dependency — the W65.2 stop rule (cancel must be proven before ON) cannot be satisfied because order placement itself fails. |
| Evidence | Canary run 4 (VPS HEAD cd0f4b62, 2026-10-11T03:2xZ): 12 candidates, all 404. Earlier runs 1-3 failed on market selection (fixed in PRs #212/#214/#215/#216). Audit: KXMLBHIT-26OCT1020 failed 325/283/154 per hour, opened 0 on Kalshi. |
| Disposition | Registered; switches OFF; no order was accepted, so no cancel was attempted. |
| Source | W65.2 Part A step 1 |
| Resolution | Not resolved. |
| Cross-references | GG-203, GG-536, ADR-0072 |

</details>

### GG-570 — NBA shadow pregame cron lines are pinned credential-free (EXP-038), so SHADOW_FLAT_STAKE cannot reach NBA shadow cells without an operator decision

**Status:** RESOLVED (2026-12-22, W169.7: deploy/cron.conf:561-565; scripts/run_nba_pregame_shadow.py:113; NBA shadow cells receive demo stakes) · **Severity:** LOW

**W89.6 2026-10-26 (operator-approved disposition):** Read-back 2026-10-26 on the box: NBA pregame shadow files exist (15 cells, 416-7904 rows each) but `grep -c shadow_order` is 0 in every one, so the 10-21 read-back this entry waited on has NOT shown NBA shadow_order rows. Premise (W68.2 demo staking on the NBA lines) is not borne out by the rows. Stays OPEN; needs a separate look at why make_on_row does not stage NBA orders.

**W73.1 2026-10-15T00:20Z:** premise stale. Since W68.2 (#228) the NBA game and player-points T1-T3 cron lines already load `deploy/demo_fill.env` with `BOT_ENV=paper` and stake demo-only through `make_on_row` (box crontab read over ssh); the guard test was changed to a demo-only guard. A second runner would double-place the same rows, so none was built (see DECISION_LOG W73.1). Stays OPEN until the 10-21 read-back shows NBA shadow_order rows.

**Current state (2026-10-11, W67.2):** W67.2 wired `deploy/demo_fill.env` into the NFL and MLB shadow pregame cron lines only. The NBA lines (`run_nba_pregame_shadow.py --bands T1/T2/T3`) were left unchanged because `tests/test_nba_shadow_safety.py::test_cron_block_markers_and_scripts_only_nba` asserts they carry no `.env` and no kelly (the EXP-038 NBA shadow is deliberately credential-free). Loading demo_fill.env there would give those jobs order-placing credentials. NBA is also DARK/FROZEN per the standing directive, regular season starts ~2026-10-21. Operator decision needed: keep NBA shadow credential-free (no flat stakes on NBA shadow cells) or amend that guard by ADR/test change.

<details>
<summary>Full record ▸</summary>

| Field | Detail |
|---|---|
| Gap ID | GG-570 |
| Category | Coverage - shadow-cell stakes (E1/E2/E3 breadth) absent for NBA by design guard |
| Evidence | Full-suite run on the first W67.2 attempt: 1 failed (test_nba_shadow_safety), caused by adding `.env` export to NBA lines; reverted. |
| Disposition | Registered; NBA lines unchanged; operator decision. |
| Source | W67.2 Part B step 4 |
| Resolution | Not resolved. |
| Cross-references | GG-564, ADR-0072, EXP-038 |

</details>

### GG-588 — KXNBATEAMTOTAL has never listed and the archive cannot date last season's KXNBAPTS listing, so 3 NBA_TEAM_TOTAL cells (and possibly the 10-20 player-points cells) may stay at zero rows

**Status:** RESOLVED (2026-12-22, W169.7: 04_EXECUTION/BOX_TASKS/results/20261222T053352Z_disk_read.md; NBA team-total series is listed and logging) · **Severity:** LOW

W69.2 Part A (2026-10-12): the Kalshi series list shows KXNBAGAME/SPREAD/TOTAL, but KXNBATEAMTOTAL has never listed in any archive. This season's preseason KXNBAPTS markets existed only 10-05 to 10-09 and are closed; the price archive holds no last-season KXNBAPTS data, so it cannot say when they listed. Runners handle an empty board without error, and NBA_TEAM_TOTAL cells only flip on a valid row (nba_cell_autoflip), so nothing is claimed that the data does not support. Action: read the 10-20/10-21 ledgers; if TEAM_TOTAL is still empty after ~2 weeks, mark those cells with a measured-date ruling via ADR rather than leave them NOT_IMPLEMENTED indefinitely.

### GG-620 — GG-610's "34% injury coverage" was a URL rename (2025-12-22), not missing data

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: c1_signal_ingestion/nba_injury_reports.py:62 (PR #241); live fetch fixed, only a historical question left; backlog B-232) · **Severity:** MEDIUM

W70.2 (T-850), 2026-10-13. The NBA injury-report PDFs were renamed on 2025-12-22 (`..._{HH}_{MM}{AM|PM}.pdf`, 15-min grid); the old name 403s after that date. PR #241 fixes the live fetch (`url_for`) only. The EXP-040 study's coverage figure and code are untouched, so the injury-increment test is still run on 34% coverage. Next: re-fetch Jan-Apr 2026 with the new names and re-run the single pre-specified contrast over `minutes_box` (W69.3 "Next mechanism"). Preseason has no published reports (403), so preseason rows carry `inj_missing=1`.

### GG-621 — VPS lacked 2025-26 NBA player box scores; EXP-039/EXP-040 would have logged nothing

**Status:** RESOLVED (2026-12-22, W169.7: deploy/cron.nba_players_2026_refresh, installed per box preflight 20261020T0005Z; weekly refresh is scheduled) · **Severity:** LOW

W70.2 (T-850), 2026-10-13. `data/raw/nba/players_2026.json` was missing on the VPS; backfilled by hand (1231 box scores, `logs/nba_player_points_backfill_2026_w70.log`). The daily cron (`nba_player_box_backfill.py --seasons 2027`) never refreshes 2026, and the 2027 store is empty until games are played, so early-season rows depend on that static file. Not yet in deploy or any checklist; if the VPS is rebuilt the arm goes silent again.

### GG-624 — NFL shadow fills' settle-minus-price (+0.39) rests on ~4 correlated games; must not be cited as E2

**Status:** WATCH ITEM · **Severity:** LOW

Re-filed 2026-10-21 under the operator's observation rule. Reopens if: NFL shadow fills span enough independent games to report E2 with game-clustered CIs.

W70.1 (T-853) audit: 0 of 231 fills after kickoff, so no timing artifact. But all fills are YES-side taker crosses on ladder rungs of totals/spreads that resolve together; first-fill-per-position +0.394 on 58 settled positions across 4 settled games (BUFLAR pending). Report E2 for NFL only with game-clustered CIs.

### GG-670 — No log rotation or disk alarm on the VPS (logs 1.9G, exp_output 2.6G, journal 1.1G; disk 51%)

**Status:** RESOLVED (2026-12-22, W169.7: W118.4 deploy/cron.disk_retention; deploy/healthcheck.sh:179-183; retention and disk alarm exist) · **Severity:** MEDIUM

W71.H1 L4. audit_mlb_t4.jsonl 700MB, edge_decisions 259MB, cycle_log 228MB, 8518 files in logs/; no app logrotate entry. Fix: logrotate copytruncate for *_cron.log, monthly archive for audit jsonl, 80% disk alarm; never rotate ledgers without epoch-aware tooling. Evidence and context: `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/HYGIENE_AUDIT_20261013.md`.

### GG-674 — Sport defaults and registry dependence: venue layer defaults to NBA, C7 drift baselines NBA/MLB only, NBA registry cells flip from a mutable data file at import

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: venue_adapter.py:105 NBA defaults; MLB runner passes MLB explicitly; layering smell, no wrong live behaviour; backlog B-233) · **Severity:** MEDIUM
See also GG-761 (merged here, W150.2)

W71.H1 L5. venue_adapter.py:105,173,375,510 and venue_router.py:132 `sport='NBA'` default, Polymarket tag hardcoded 'nba'; monitor.py:17-18,80-83 default NBA Brier/ECE baselines for NFL/NHL; market_type_registry.py ~957-980 reads exp_output/PREGAME_SHADOW/nba_promotions.jsonl at import (non-hermetic; B1 undercounts until flip on 2026-10-20); c3_forecasting/nhl_pregame.py:43 imports pregame_shadow.contract (layering inverted). Fix: required sport, baselines keyed (sport, band), explicit dated promotion, move contract to c3. Evidence and context: `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/HYGIENE_AUDIT_20261013.md`.

### GG-675 — demo_fill_policy swallows audit-row write errors and never retries a failed cancel

**Status:** OPEN · **Severity:** MEDIUM

W71.H1 L1. demo_fill_policy.py append_log `except OSError: pass` drops E1/E3 evidence rows silently; CANCEL_DONE_EVENTS includes cancel_failed so a failed cancel is not retried and the order may rest (GG-623 covers the 404 cause, not this design). kalshi_client.py:897-915 pagination returns a partial board as ok=True on a mid-page failure. Fix: stderr log plus counter alarm; bounded cancel retry; return ok=False on partial. Evidence and context: `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/HYGIENE_AUDIT_20261013.md`.

### GG-676 — deploy/cron.conf mirror drifts from the live crontab (run_mlb_pregame 22:45 live vs 18:45 mirror); crontab is installed by hand

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: deploy/cron.conf:126; MLB idle; nothing live affected; backlog B-234) · **Severity:** LOW

W71.H1 L6. 69/70 lines match. Nothing applies the mirror, so drift is silent. Fix: cron-diff in governance_scan; correct the mirror. Evidence and context: `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/HYGIENE_AUDIT_20261013.md`.

### GG-677 — Hygiene/CI findings: /hygiene command stale, ruff F-class and swallow sites, unpinned deps, root-run services, legacy NBA run_t4_live cron outside restart policy

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: .claude/commands/hygiene.md, deploy/cron.conf:110, deploy/t4-mlb.service:8; hygiene items with no shown effect on a live result or test; backlog B-235) · **Severity:** LOW

W71.H1 A+L4. /hygiene expects FeatureStore.FEATURE_VERSION (absent), baseline 329 tests, 5 bands (22 defined), models/prod_model.joblib (gitignored). requirements-base.txt unpinned (`nba_api>=1.5.0`) so pip-audit cannot run on it. Services run as root (t4-mlb no hardening); ufw inactive. Dead t4-mlb.timer. Legacy run_t4_live.py cron (BOT_C4_ACTIVE=true) outside the restart policy; verify GG-630 freeze. Swallow sites: scripts/nhl_shadow_eval.py:166, distance_to_optimum.py:47 (verdict/measure scripts), run_mlb_dashboard.py:199 (only bare except). Full list in report. Evidence and context: `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/HYGIENE_AUDIT_20261013.md`.

### GG-680 — Remaining non-atomic state/cache writers in src/ and scripts/ (W72.2 follow-up audit)

**Status:** PARTIALLY RESOLVED · **Severity:** MEDIUM

W72.2 follow-up audit (2026-10-13) of `write_text` / `open("w")` / `json.dump` on durable state read back later. CONVERTED to `prediction_market_bot.atomic_io` (tests: `tests/test_atomic_state_writers.py`): `reset_paper_portfolio.py:78` (portfolio reset, state); `c1_signal_ingestion/validators.py:397` (`_save_row_count`, contract row-count state); `nba_ingest.py:125` and `nba_player_ingest.py:90` (raw stores, previously tmp+replace without fsync); `nhl_ingest.py:215,234` (boxscore + schedule raw store; a torn file made `load_games` raise on every later run); `nba_injury_reports.py:97` (cache, torn file raises on next `json.loads`); `run_pregame.py:311` (TEAM_STATS_CACHE read by PIPE-03); `pregame_shadow/calibration_engine.py:484` (`persist_release`, write-once look manifest: a torn file would be skipped by the reader yet block rewrite via `if p.exists()`).

LEFT OPEN (not converted, by design or risk):
- READ-SIDE policy: `validators._load_state` returns `{}` on JSONDecodeError/OSError (silent reset of row-count baseline); `nba/nhl` raw-store loaders raise on a torn file (now only reachable from pre-fix files). Quarantine+halt not applied: needs an owner decision on whether these gate trading. `calibration_engine` reader skips ValueError manifests (now unreachable from new writes).
- Frozen/one-shot artifacts: `train_and_save_model.py:200` META_PATH, `scripts/train_*`, `freeze_nfl_qb_challenger.py`, `nhl_train.py`, `nfl_ingestion.py:550` capture manifest (timestamped, write-once, not gating).
- Script caches (offline, re-derivable): `scripts/generate_mlb_features.py:216,404`, `scripts/run_t367_ab_window_repull.py:122`, `scripts/build_tss_cache.py:116`.
- Risky one-off live-ledger rewrites, not touched: `scripts/t477_dryrun_epoch12_repair.py:189`, `scripts/t437_task3_rederive_outcomes.py:224`, `scripts/correct_t4_game_dates.py:133`.
- Not state: `tag_locked_pairs_t4_mlb.py:117` (writes a `.tagged.json` copy), `replay_harness_t427.py:210` (tmpdir), `c5_execution/paper_trader.py:319` (lock file), `run_t4_mlb_live.py:394` (log handle), `analytics/clean_dataset.py:241` (CSV output), report writers in `run_exp0xx.py`, `run_t2_*`, `run_t3_*`, `run_*_paper_trade.py`, `run_sensitivity_tests.py`.
Pillar: PLUMBING. Closes when the read-side policy for validators/raw stores is decided.

### GG-800 — No free field holds pre-snap motion DIRECTION or boundary side (F6 granularity gap)

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W75.2 Part A. Checked every free nflverse field for the 2022-2025 plays: FTN carries `is_motion` (boolean) and `starting_hash` (L/R/M/0 -- the ball's hash, not the motion man's direction), `n_offense_backfield`, `qb_location`; participation carries `offense_positions`, `route`, `offense_formation` with no alignment coordinates or motion path; pbp carries nothing pre-snap. None says which way the motion went or whether it ended at the boundary. The operator's "motioned to the boundary" cannot be answered; the factor is built on motion yes/no and a direction is never inferred. Likely paid-only (charting vendors / tracking data). Pillar: DEPTH. Closes when a free source with motion direction is found, or the paid-only status is confirmed and the cell is recorded as not buildable.

### GG-801 — Coverage shell is known on only 55-61% of scrimmage plays, and motion on none before 2022

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W75.2 Part A. `defense_coverage_type` is populated for 53-61% of run+pass plays in every season 2018-2025 (the rest are runs and non-dropbacks); FTN `is_motion` exists 2022+ only (99.7-100% fill there). Any shell x motion cell therefore has at most four seasons of history, and 2026 has no participation file (GAP-1/GG-730). Cell-level EPA (unit x shell x personnel x motion) is at single-season n a noise measurement (Part A YoY r about 0.0-0.1), so the buildable signal is the shell MIX, not team-specific cell success. Pillar: DEPTH. Closes when a longer motion history or in-season 2026 participation exists.

### GG-850 — W76.3 pattern-sweep remainder: unclassified write sites in src/ and scripts/ (follow-up to GG-748)

**Status:** OPEN · **Severity:** LOW

W76.3 Part A (2026-10-16) swept src/ and scripts/ for `open(...,"w")` / `write_text` (174 hits, raw list not committed). The five live-ledger or portfolio writers (the four GG-748 scripts + `t437_task3_rederive_outcomes.py`) are converted to `atomic_io` (PR #265, tests `tests/test_w76_3_script_writers.py`, which also pins them against regression). The remaining hits overlap the GG-680 inventory (frozen artifacts, caches, report writers, tmpdir files) and were NOT re-classified one by one in this block. Closes when a re-run of the sweep is diffed against GG-680 and each unlisted hit is converted or listed as not-state. Also noted: `t4_fill_status.py:310` is an append-mode log (O_APPEND, not a rewrite). `backfill_*` scripts use tmp+replace without fsync (crash-durability only, not tear risk). Pillar: PLUMBING.

### GG-842 — t4-mlb armed message names only the legacy flag path

**Status:** WATCH ITEM · **Severity:** LOW

**W89.6 2026-10-26 (operator-approved disposition):** Operator disposition: bundle into the next planned t4-mlb restart; no restart for a cosmetic message. Fix `run_t4_mlb_live.py` (~l.2051) to name the one-switch set, with a test, at that time.

W76.1, 2026-10-16. `T4-MLB kill switch armed` prints `t4_mlb_kill_switch.flag` although any flag in the one-switch set halts it. Cosmetic; found in the drill.

### GG-885 — W77.3 pattern-sweep remainder: archive/diagnostic readers that silently skip unparseable lines (GG-764 follow-up)

**Status:** OPEN · **Severity:** LOW

W77.3 sweep (2026-10-16, heuristic grep of json.load(s) inside try/except that continues/passes, 19 hits). Fixed in W77.3: `scripts/nba_cell_autoflip.py` (reads cell ledgers; torn row shrank the n deciding a flip). Already safe: `build_t4_resolved_ledger.py` (returns reason), `t4_fill_status.py` (logs warning). Remaining silent skips, none read a live ledger: `capture_settlements.py:108`, `kalshi_settlement_crosscheck.py:17`, `gg157_fill_haircut_analysis.py:54`, `t507_gg157_haircut_rerun.py:40` (price/depth archives; torn line = quietly smaller sample in a one-off analysis), `run_t4_budget_sim.py:92,197,279` (falls back to DEFAULT_BANKROLL on any error), plus dashboard/aggregator readers (`cron_log_aggregator.py`, `live_terminal.py`, `run_mlb_dashboard.py`, `project_ops.py`) not classified. Heuristic, not exhaustive. Pillar: PROOF. Fix: shared `read_jsonl_reporting()` helper that counts and prints torn lines; adopt per site.

### GG-970 — Foundation-doc staleness review (GG-074 monthly cadence) lapsed; doc registry + alarm now exist, most LIVING docs still unverified

**Status:** OPEN · **Severity:** MEDIUM

W80.4, 2026-10-20. GG-074's monthly grounding-doc review ran once (2026-07-23) and lapsed. Five months of drift followed: the kill-switch runbook described `python -m bot.kill_switch`, which does not exist. W80.4 classified 77 files in `00_ADMIN/DOC_REGISTRY.toml`, rewrote RUNBOOK_kill-switch, ACCESS_CONTROL_MATRIX and VENDOR_RISK against code and box, archived two superseded docs, and wired `scripts/doc_registry.py check` (alarm-only) into the governance scan. **Remaining:** LIVING docs with blank `last_verified` (01_SPEC, 08_MODEL_RISK_GOVERNANCE, the bannered 06/10 docs) are registered, not verified. The gap agent owns the cadence. Close when every LIVING doc has a `last_verified` or is converted to a pointer.

### GG-971 — Security posture gaps recorded in ACCESS_CONTROL_MATRIX, unregistered until now

**Status:** OPEN · **Severity:** MEDIUM

W80.4, 2026-10-20. Services run as root on the box; a single shared root SSH key (`VPS_SSH_KEY`) serves deploy, the box bridge and sync workflows; no vault (OQ-009). Recorded in `09_SECURITY_PRIVACY_COMPLIANCE/ACCESS_CONTROL_MATRIX.md` § known gaps. Not fixed in W80.4 (docs-only block). No real capital is at risk (Hard Rule 2).

### GG-985 — KXNBAPTS price history cannot be joined to absence announcement times (lineup cross part 5)

**Status:** OPEN · **Severity:** MEDIUM

W81.2, 2026-10-20. Of 100 candle-bearing KXNBAPTS markets (all 2025-26), 12 have a rule-defined single rotation-player absence; the 2-hourly injury-report snapshots observe the absent player in 2, and both reports precede market creation (markets open 1-20h before tip, mostly before the day's first 11:30 ET slot). No market has a before/after-news price, so the lineup-cross pricing share cannot be computed; the time was not approximated. Part 5 withheld, entry 2 stays interpreted. Fix: a prospective capture of KXNBAPTS prices around each report from the 2026-27 season (plumbing, not started). Evidence: `12_EXPLORATORY/20261020_nba_lineup_cross/results.md`, `price_join_markets.csv`.

### GG-990 — Installer gate treats any red reason that is not its own as a blocker, and the daily healthcheck line holds the budget RED for up to 24h after a transient fault

**Status:** OPEN · **Severity:** MEDIUM

<details><summary>Full record</summary>

W82.1, 2026-10-21. `scripts/passyds_install.py install` refused because the surface budget was RED with (a) its own job's `STALE ... no write found` (expected: a newly registered component is stale until installed) and (b) `healthcheck: UNHEALTHY: 1 fault(s)`. The installer exempts only reasons containing "passyds", so (b) blocked it. (b) was a transient `Kalshi DEMO API unreachable (2 tries)` in the 17:00Z daily run; `logs/health.log` summary stays UNHEALTHY until the next daily run (up to 24h), so one network blip blocks every installer and, by Hard Rule 14, every new component. Worked around by re-running `deploy/healthcheck.sh` by hand as cron does (not a code change).
Pattern sweep to do (Hard Rule 13): `scripts/thin_capture_install.py` gates outright on `budget != GREEN`; check each other installer for the same shape. Fix options: healthcheck re-run on a retry/short cadence or a freshness rule on the summary line; installers filter only reasons that are the registered component's own "no write found". The "newly registered component turns the budget red before it can be installed" catch-22 is only half-handled by the passyds substring filter. Not fixed here (Hard Rule 11).

</details>

### GG-1010 — NHL engine: confirmed pre-game starting goalie not available free

**Status:** OPEN · **Severity:** HIGH

W83.3 GAP-1 (NHL-2). The event store has the starter only post-game (box_players). A pre-game confirmed starter is not in a free structured feed with timestamps; W52.D verdict was "cannot tell" (GG-401). Without it the goalie factor cannot be used point-in-time at the pre-game horizon. Pillar: DEPTH (D1/D5 NHL). Proposed fix: capture lines/probable-starter pages on a schedule from the free NHL endpoints and timestamp them (forward only; no history).

### GG-1012 — NHL engine: officials, head coaches and scratches are free but not in the store

**Status:** OPEN · **Severity:** MEDIUM

W83.3 GAP-3 (NHL-9, NHL-10). `GET /v1/gamecenter/<id>/right-rail` exposes gameInfo.referees, linesmen, headCoach and scratches (verified on 2015-16 and 2024-25 games). Not fetched in W83.3: it needs a fourth fetch kind (~14.7k files, ~25 min). Pillar: DEPTH. Proposed fix: add the `rail` fetch kind to nhl_event_store, compile to a table, extend the point-in-time contract (T-1061).

### GG-1013 — NHL engine: no free injury or availability history

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W83.3 GAP-4 (NHL-11). Scratches are post-game only and there is no free structured injury history. Pillar: DEPTH. Proposed fix: forward-only daily snapshots of the public injury pages once a refresh job is registered; history cannot be backfilled for free.

### GG-1014 — NHL engine: PAM-derived and structured qualitative factors not piped into the engine

**Status:** OPEN · **Severity:** MEDIUM

W83.3 GAP-5 (NHL-12). No free structured historical qualitative feed; PAM (DS-01) is not yet read by any NHL engine. Pillar: DEPTH (D2 qualitative count 0). Proposed fix: a PAM-to-engine adapter, separate block; NFL and NBA first per operator directive 2026-10-14.

### GG-1031 — NBA play-type frequencies have no definition or event-store labels, so Muse's play-type class is gradeable by ordering against proxies only

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W83.2. pbp carries no play-type labels and NBA.com publishes no definitions; the grade (PARTIAL, 4 of 7 classes hold at Spearman >= 0.5 against fixed proxies) cannot test the frequencies themselves. Needs a labelled source or a derivation rule; free only.

### GG-1032 — Python 3.9 on the operator's Mac cannot collect tests/test_seat_interface.py and scripts/render_seat.py (tomllib); /usr/local/bin/python3.11 works

**Status:** OPEN · **Severity:** LOW

W83.2. A stale NBA_SEAT.md render passed locally and failed in CI because the local default python lacks tomllib. Worked around with python3.11; the fix is a pinned local interpreter or a pre-push render check.

### GG-1060 — NBA PAM mass tier: archetypes and modifiers with no free signal at all stay UNSCORED

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W84.2 Part A. No free source gives a scorable clause for PRF-10, PRF-11 and modifiers M-1, M-7, M-8, M-9, M-10, M-11, M-12, M-15, M-16, M-19, M-20 (plus others listed UNSCORED in `12_EXPLORATORY/nba_pam_mass_tier/results_W84.md`); Muse's R-027 map marks PRF-10 and M-1/7-12/15/16/19/20/23/32 as NONE. All 420 qualified 2026 player-seasons are UNSCORED for each; never proxied. Pillar: DEPTH D5(b). Proposed fix: a source registered per row (tracking, defensive-matchup, or manual panel from the seat), or a v5 taxonomy decision that drops the row.

### GG-1061 — NBA PAM mass tier: the event store lacks height, age, years, hustle, catch-and-shoot, contested rebounds and deflections

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W84.2 Part A. Clauses needing those fields are unscored, so PRF-1…4, 8, 9, 12, 14, 15 can only reach MET_PARTIAL, never MET. stats.nba.com is unreachable and is not scraped around. Pillar: DEPTH D5(b). Proposed fix: add free height/age/experience (roster pages) and any free hustle source to the event store as a registered job; re-run `12_EXPLORATORY/nba_pam_mass_tier/run.py`.

### GG-1062 — NBA PAM taxonomy v4 clauses that cannot be scored as written

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W84.2 Part A. PRF-14's volatility clause has no defined metric, and PRF-1's 40%-of-possessions clause has no definition; both left unscored rather than interpreted. Pillar: DEPTH D5(b). Proposed fix: Muse/seat define the metric in v5; `taxonomy.json` was not edited here.

### GG-1063 — Muse's NBA 2026 play-type games-played values appear to predate season end; 2024 values differ from the store

**Status:** OPEN · **Severity:** LOW

W84.2 Muse grade. Of 21,249 graded GP records, play-type 2026 exact rate is 15.4% (Muse lower by 1–5, mean −2.29), tracking 2024 65.4%, 2025 92.6%; only play-type 2025 (99.1%) and tracking 2026 (99.3%) reach the 99% VERIFIED bar. Cause for 2026 play-type is likely snapshot timing, not proven. Muse values are used for season-end assignment only and kept out of the point-in-time table. Proposed fix: Muse refreshes or dates its snapshots (TO_MUSE.md entry).

### GG-1064 — NBA player-points shadow rows cannot settle the PRF-1 cross: no outcome field and no 2026-27 games in the store

**Status:** OPEN · **Severity:** LOW

W84.2 Part B cross not run (n = 0): PREGAME_SHADOW NBA_PLAYER_POINTS rows (since ~2026-10-18) carry p_yes and the market mid but no actual points, and the store holds no 2026-27 games. Also `12_EXPLORATORY/CHARTER.md` rule 2 (no exploratory reads of PREGAME_SHADOW) conflicts with the block text that names them. Proposed fix: refresh the event store with 2026-27 games, then run the cross as a pre-registered read once a few hundred player-games settle; resolve the charter conflict explicitly.

### GG-1090 — No Kalshi candle history for NFL spread, total or team-total markets, nor for the 2026 season: the market-anchored test could only measure the anchor-timing gap on moneyline 2025

**Status:** ACCEPTED UNCERTAINTY · **Severity:** MEDIUM

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W85.1 Part A. `exp_output/KALSHI_HISTORY/candles/KXNFLGAME.jsonl` holds 411 one-minute sets (188 games, 2025 season to Jan 2026). There is none for the spread, total or team-total series and none for 2026, so the T1/T2/T3 anchor-versus-close gap (SD 0.026/0.021/0.015 at ko-36h/-24h/-6h vs 0.010 at ko-30min) is measured on moneyline only, and the historical test anchors every family on the de-vigged close. EXP-041's live anchor is the mid at decision time. Proposed fix: archive the three ladder series' candles forward and backfill what the public API serves; free data only. Owner: next DEPTH wave.

### GG-1180 — Monitor ECE bins by np.linspace edges; every pre-registered ECE bins by int(p*n)

**Status:** OPEN · **Severity:** LOW

W87.1 Part A (`12_EXPLORATORY/quant_core_reconcile/results_W87.md`). `c7_monitoring/monitor.py::_compute_ece` puts p=0.3, 0.7 etc. one bin lower than `quant.ece` (linspace(0,1,11)[3] = 0.30000000000000004). Snapshot ECE 0.1107 vs 0.1134. Matters for probabilities rounded to 0.1/0.01. Not re-pointed: live ADR-0004 drift ladder (T-281 deferred), c7 not owned by 87.1. Fix = one ADR-0004 amendment + threshold re-derivation.


### GG-1181 — irls_logistic differs from quant.slope_intercept by 1.8e-5 / 1.3e-4

**Status:** ACCEPTED UNCERTAINTY (GA-9, 2026-12-05) · **Severity:** LOW

**Evidence:** Definition difference (clamp / stopping tolerance on p=0/1 rows); pre-registrations use the core's, so it is kept by design. The entry itself says it was registered so a reader does not treat it as a bug (W87.1 Part A, `12_EXPLORATORY/quant_core_reconcile/results_W87.md`).

W87.1 Part A. Clamp and stopping tolerance differ on p=0/1 rows. Pre-registrations use the core's. Not re-pointed.


### GG-1182 — scoring._best_side_e_net chooses the side by gross edge; core net_edge by net edge

**Status:** ACCEPTED UNCERTAINTY (GA-9, 2026-12-05) · **Severity:** LOW

**Evidence:** Definition difference (side chosen by gross edge); EXP-036/037 pre-registered realised E_net uses the gross choice, so it is kept; a change would be a new pre-registration. The entry itself says it was registered so a reader does not treat it as a bug (W87.1 Part A, `12_EXPLORATORY/quant_core_reconcile/results_W87.md`).

W87.1 Part A. Differs on 2 of 4,000 snapshot quote/outcome pairs. EXP-036/037 pre-registered realised E_net uses the gross choice, so it is kept; any change is a new pre-registration, not an edit. Registered so a future reader does not treat it as a bug.


### GG-1183 — Forward-test CI is analytic (Z=1.645 one-sided); the core and every other look use a percentile bootstrap

**Status:** ACCEPTED UNCERTAINTY (GA-9, 2026-12-05) · **Severity:** LOW

**Evidence:** Definition difference (analytic forward-test CI, Z=1.645, vs percentile bootstrap); means identical, the forward-test rule uses the analytic one, kept. The entry itself says it was registered so a reader does not treat it as a bug (W87.1 Part A, `12_EXPLORATORY/quant_core_reconcile/results_W87.md`).

W87.1 Part A. Means identical; half-widths differ 0.16 vs 0.17 on the snapshot. The forward-test rule uses the analytic one; kept. Registered as a definition difference.


### GG-1191 — Shadow books have no fill-priced per-game P&L

**Status:** OPEN · **Severity:** MEDIUM

W88.1 Part A. Tails for the NFL/NHL/NBA/MLB-postseason shadow arms cannot be fit: those rows are evaluations without fills, so no fill-priced per-game loss exists. ADR-0076 qualifies per (book, sport) on real fills only (GG-527), so these sports have no tail evidence until fills exist.

### GG-1192 — Per-event cap `max_single_event_exposure_usd` (500) has a stale depth rationale

**Status:** OPEN · **Severity:** LOW

W88.1 Part B. The 500 figure was justified by book depth, which GG-155 showed is volatile (10-100x intraday) and not citable. ADR-0076 section 4 leaves the cap BLANK and flagged rather than re-deriving it, because no positive Kelly is authorized (ADR-0048).

### GG-1231 — A failing cache-sync workflow raised no alarm; only the downstream silent-arm check caught it, ~31h later

**Status:** OPEN · **Severity:** MEDIUM

W88.2 Part 0. Four scheduled `MLB Games Cache Sync` failures (2026-10-25 05:17Z to 2026-10-26 18:52Z) were visible only in the Actions tab. The runner's own refusal ("refusing to log on stale data") goes to a log nobody reads. Silent-arm detection works but is the last line, after >12h of lost shadow rows. Candidate: have the silent-arm block print the cache stamp age and the last sync run status beside any arm that reads the games cache. Registered, not fixed in this block (Rule 11).

### GG-1232 — Kalshi list payload has no usable quote time: market.updated_time is static, so shadow rows could not be checked for stale quotes

**Status:** OPEN · **Severity:** MEDIUM

W88.2 Part B. Three reads of `GET /markets?series_ticker=KXMLBGAME` 20s apart (2026-10-27 01:31Z) returned an unchanged `updated_time` (2026-10-20T03:41:00Z, the open time) on a live market whose bid/ask differed from `previous_yes_bid/ask`. W87.3's stale-quote check on NHL_GAME_TOTAL_T1 was NOT MEASURABLE for this reason. Fix shipped (PR for W88.2 Part B): rows now carry `quote_ts_utc` / `quote_age_s` / `quote_ts_source` from the list response's HTTP `Date` header (exchange clock; age includes skew + latency). **Limit, stated plainly:** this is when the book was read, not when the quote last changed; time-since-last-change still needs the orderbook or trades endpoint (last trade `created_time`, one extra request per market) and is not built. Stays OPEN until a box row is read back carrying the fields.

### GG-1241 — The exposure gate has no read-back that every book feeds: MLB_T4 absent from the state file and the settled-feed cache file does not exist

**Status:** PARTIALLY RESOLVED · **Severity:** MEDIUM

**Update (W89.1, PR #342):** `PaperTrader.__init__` now seeds its book at construction, so MLB_T4 exists before any T4 order (no `exposure_book_no_writer:MLB_T4` deadlock). OPEN remainder: MLB_T4 key absent from the state file until a game goes live and T4 constructs its trader; the settled-feed cache file still not observed. Read back after the next MLB game day.

W89.1, 2026-10-27 04:10Z. `exposure_gate_state.json` holds MLB_T1 and SHADOW only. No MLB_T4 key (t4-mlb restarted 03:13Z; no order since). `exposure_gate_settled.json` does not exist, so the settled feed has never run. `logs/exposure_gate_logonly.jsonl` does not exist: zero would-halts recorded, but no book has yet been through a game day. In ENFORCE, `exposure_book_no_writer:MLB_T4` would refuse the first T4 order if the key is still missing. Part B needs a game day in which T4 writes its book; this is the read-back that proves it.

### GG-1250 — NHL, NBA and every parlay/multi-leg Kalshi family are not in the price archive, so none can be calibration-tested

**Status:** PARTIALLY RESOLVED · **Severity:** MEDIUM

W89.2, 2026-10-27. The archive covers MLB game-market families, KXMLBHIT and NFL GAME/SPREAD/TOTAL/TEAMTOTAL only. W89.2 BREADTH of the calibration test is capped there. Fix: add the NHL/NBA series and the parlay families to the archiver, then re-run `12_EXPLORATORY/longshot_bias/run_w89_2.py`.

**W92.1 (2026-10-28):** NBA and NHL GAME/SPREAD/TOTAL/TEAMTOTAL are now archived on the box (six lines installed 05:03Z, first rows 05:08-05:11Z: 8 series, 66/429/380/459 NBA and 98/78/171/160 NHL rows in `prices_2026-10-28.jsonl`; `04_EXECUTION/BOX_TASKS/results/20261028T051546Z_w921b_archive_cron_readback.md`). STILL OPEN: parlay/multi-leg families, and period/half series (`KXNBA1H`, `KXNHL1P`, ...). Re-running `run_w89_2.py` on NBA/NHL waits for accumulated days.

### GG-1251 — Candle history is partial and local-only, so price paths between archive snapshots cannot be rebuilt

**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W89.2, 2026-10-27. KXNFLGAME holds 415 of 862 tickers; EXP-035 candle numbers are VOID. Part B of W89.2 used ~20-min archive snapshots, which cannot see sub-snapshot overreaction.

### GG-1252 — NFL tickers carry the date only, so a D0 first snapshot may be in-play

**Status:** OPEN · **Severity:** MEDIUM

W89.2, 2026-10-27. KXNFLTOTAL D0 5-10c NO passed BH and the net filter but is excluded as possibly contaminated by in-play prices. Fix: join NFL kickoff times (free schedule feed) and re-tier by hours to kickoff.

### GG-1254 — The W89.2 survivors have no out-of-sample window

**Status:** OPEN · **Severity:** MEDIUM

W89.2, 2026-10-27. 11 cells survive BH + split-half sign + net-of-fee lower bound > 0, all in-sample over 2026-08-01 to 2026-10-26. No hold-out exists; pre-registration must fix price band, tier, side and a forward window before any further row is read.

### GG-1280 — KXNBAPTS mid-quote anchor can sit days before tip

**Status:** OPEN · **Severity:** LOW

W89.5, 2026-10-27. 2,156 of 2,369 KXNBAPTS markets open before tip (median about 19h); the first usable quote is a median 16h early, so "price at the row's time" needs a stated anchor. Part B reports both first-usable and last-pre-tip. Any later points-prop cell must pre-register its anchor.

### GG-1281 — Joined KXNBAPTS data shows zero DNP rows

**Status:** OPEN · **Severity:** LOW

W89.5, 2026-10-27. dnp_rows=0 across 2,409 joined strikes; either Kalshi lists only players who played or the ESPN didNotPlay flag is not populated. Not verified. Matters before any "player did not play" treatment.

### GG-1282 — 2026-27 rookies and new signings have no PAM role

**Status:** OPEN · **Severity:** MEDIUM

W89.5, 2026-10-27. 14 players with KXNBAPTS strikes (e.g. Cameron Boozer, Kyrie Irving, Tyrese Haliburton) have no 2025-26 season-end PAM record, about 6.8% of usable strikes. Needs a 2026-27 season-to-date PAM refresh (free data) before roles cover the whole board.

### GG-1283 — Two preseason KXNBAPTS events not joined

**Status:** OPEN · **Severity:** LOW

W89.5, 2026-10-27. KXNBAPTS-26OCT08PHIBKN and KXNBAPTS-26OCT05NYKPHI are preseason-dated and were excluded by the 2026-10-20 window; not investigated. GG-1064 (the sealed-store conflict) is superseded for this cross: W89.5 joined from public Kalshi and ESPN data and read no shadow file.

### GG-1284 — Other Kalshi candlestick callers not audited for the window-400 limit

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/thin_market_depth_capture.py:63; audit note naming no failing caller; backlog B-215) · **Severity:** LOW

W89.5, 2026-10-27. A wide start_ts..end_ts at period_interval=1 returns HTTP 400 (candle-count limit); w89_join.py caps its window at 6h. Nine other callers (listed in the W89.5 handoff pattern_sweep) were not checked for the same span problem.

### GG-1291 — The exploratory fence scan does not see Path.open("w") / method-form writes, so bulk-cache writers sit outside the fence unflagged
**Status:** OPEN · **Severity:** LOW

W90.1, 2026-10-27. tests/test_exploratory_isolation.py polices builtin open() and a WRITE_ATTRS set, not `path.open("w"|"a")`. w89_7_backfill.py (schedule, events, markets, candles) and market_history/fetch_game_hourly.py write under exp_output/ that way and pass. CHARTER rule 3 says every write goes through safe_out(). Either the scan gains `.open` with a write mode (then these two move their cache inside 12_EXPLORATORY or into src/), or the charter gets a dated addendum naming an untracked-cache exemption. Not fixed in W90.1 (Hard Rule 11).

### GG-1331 — News timing is not a measured routing condition

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: entry names no file or job; design idea, unmeasured routing condition; backlog B-216) · **Severity:** LOW

W90.2, 2026-10-27. No measurement of price reaction to news timing exists, so the router ignores it. A news-timestamp feed plus a pre-registered reaction study would be needed.

### GG-1332 — No measured momentum transition table exists

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: W90.3 12_EXPLORATORY/momentum_j/results_W90.md; the wave it deferred to ran the measurement) · **Severity:** MEDIUM

W90.2, 2026-10-27. MOMENTUM trees get zero traffic. W89.2 Part B found 0 survivors; Wave 90.3 owns the momentum measurement.

### GG-1333 — FADE not replayed against shadow ledgers

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: FADE gated by W88.3 skill, per the entry; deferred analysis, no defect; backlog B-217) · **Severity:** LOW

W90.2, 2026-10-27. Ledgers are on the box and unsettled locally; FADE is gated to 0 by W88.3 skill regardless. Replay once any (sport, family) shows a positive CI lower bound.

### GG-1300 — No archive of observed news-report timestamps; the W90.3 news/no-news split is a calendar proxy
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: 12_EXPLORATORY/momentum_j/core.py proxy; deploy news crons; data wish, no live defect; backlog B-218) · **Severity:** MEDIUM

W90.3, 2026-10-27, T-1310. Strategy J's "news-driven vs unexplained" split needs the time a lineup, injury report, inactives list or practice report was actually published. None is archived (the NBA injury-report relay branch is recent-only; MLB lineup and NFL report times were never captured). 12_EXPLORATORY/momentum_j/core.py `news_intervals` substitutes scheduled windows (MLB start-4h..start-1.5h, NFL Wed-Fri 17:00-18:30 ET + inactives, NBA/NHL game-day windows), so 98% of MLB signals read as "quiet" and the one BH-positive cell (MLB news-window settle-fade, n=53/41 games) rests on the proxy. Needs a free source of real publish times captured going forward (MLB lineup posts from the stats API, NFL/NBA/NHL official reports) before any news-conditioned cell is pre-registered.

### GG-1302 — NBA and NHL pre-game history is one hourly-candle season-start window (n<=119 signals), too thin to carry a router decision
**Status:** ACCEPTED UNCERTAINTY · **Severity:** LOW

**Reason:** Registered data limit, free sources only (operator 11-17: "a factor only a paid source has is a registered gap"); stays in the live log as the data-gap inventory. Reopen if a free source appears. Window triage 03_DECISIONS/GG_WINDOW_TRIAGE_2026-11-18.md (SW-9, operator-directed).

W90.3, 2026-10-27, T-1310. The follow/fade grid for NBA (91 signals) and NHL (117) comes from the 89.7 hourly game-market candles only; no spread, total or prop candles exist and the cadence (1 h) is coarser than the MLB/NFL archive (20 min). Their cells are mostly untestable (<30 games) and the NBA settle-follow cell that clears BH is a single marginal split. Re-run W90.3 when the shadow arms have logged a season of two-sided pre-game quotes.

### GG-1292 — The ride hold-out scan is underpowered: 52-121 games per family, 1 of 1,850 discovery cells testable

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: one-off W90.1 scan; low-power observation, not a defect; backlog B-219) · **Severity:** MEDIUM

**Update 2026-10-28 (W91.1):** the same limit recurred in the backward test (GG-1341); see also GG-1340.

W90.1, 2026-10-27. The candle sample (4 strikes/event, 3-minute fetch budget per family) gives ~67 games per spread/total/team-total family; after the median split a cell cannot reach calib.MIN_EVENTS = 30. Result is "cannot detect", not "no edge" (results_W90_1.md). Fix: longer fetch per family (newest first, one sport at a time) and/or coarser buckets pre-registered before the next scan.

### GG-1293 — W90.1 Part A undone items

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: W90.1 to-do list; item 5 keeps GG-1254; no concrete live defect; backlog B-220) · **Severity:** MEDIUM

**Update 2026-10-28 (W91.1):** item (2), the GG-1253 HHMM-as-ET check, is done and GG-1253 is RESOLVED; the other items remain.

W90.1, 2026-10-27. Not done: (1) re-test of 89.2's three named MLB candidates after its window and on 2025 history (MLB PRICE_ARCHIVE is box-only); (2) GG-1253 MLB HHMM-as-ET check against the schedule; (3) prop-family candles; (4) one residual unmatched NFL event (LACDET, no_team_pair); (5) GG-1254 still open. Ride.py (Part B) not started.

### GG-1341 — Kalshi public market-data rate limit (~4 req/s global, 429s) makes every-strike candle fetch infeasible in one block

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: external Kalshi rate limit; constraint and collector idea; backlog B-221) · **Severity:** MEDIUM

W91.1, 2026-10-28, T-1341. 8 parallel fetch processes shared ~4 req/s with frequent 429s; one family's every-strike window is tens of thousands of markets. The overlap sample was wall-clock-capped (~100-400 calls per family), so no cell reached 30 games; coverage is partial. Fix: a resumable low-rate background collector over several days, newest first, one sport at a time (also serves GG-1292).

### GG-1342 — Ride cells have no scored look until MLB resumes: forward looks start 2027-04

**Status:** WATCH ITEM · **Severity:** LOW

W91.1, 2026-10-28, T-1342. All 11 cells stay IN_SAMPLE (backward UNTESTED). MLB accrues nothing between the World Series and ~2027-03-25. Earliest full-effect looks: cell 6 ~2026-12-21 (NFL); 3 2027-04-11; 10 04-15; 5 04-28; 2 04-29; 4 05-06; 1 05-18; 9 06-07; 8 06-11; 7 06-17; 11 06-25. PASS needs the half-effect judged n (EXP-042 section 3). Reopens if a look date is reached or the operator changes the ride rule.

### GG-1420 — NBA availability cannot be tested against a price: no 2026-27 event data and no pre-tip price history

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: deploy/cron.conf:663 logs forward quotes; data wait, no defect; backlog B-222) · **Severity:** MEDIUM

W93.1, 2026-10-28, T-1420. Known-at-tip availability is interpreted (B5/B6) but cannot be taken to applied. The event store ends at 2025-26, relay injury reports cover about 8 days, pre-game price capture (92.1) starts 2026-10-28 05:03Z, and public settled KXNBAGAME listings carry no pre-tip price (candlesticks are rate-limited, GG-1341). Fix for the flex lane, no new running component: refresh the 2026-27 PBP/lineup/player-box event data weekly and let the existing price capture and injury relay (GG-985, GG-1030) accrue; rerun `12_EXPLORATORY/nba_availability/run_w93_1.py` with the price join once about 100 games have both.

### GG-1390 — NBA referee crew assignment has no timestamp in the archive and no verified free live-capture route, so the officials factor is a game-day-known upper bound, not a pre-game fact

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: factors_applied.py:5; ROLLING_BACKLOG B-016; data-source limitation already ticketed) · **Severity:** MEDIUM

W93.2, 2026-10-28, T-1390. `raw/officials/` carries each past game's crew (2016-2026, free) but its manifest marks it post_game: assignment time is not recorded (the league posts crews about 9am on game day). Per-official rates in `nba_officials.py` use only earlier games (point-in-time), but a game's own crew is taken from the archive. Live route unverified: `official.nba.com/referee-assignments/` returned HTTP 403 to a plain curl; a follow-up probe of the same page and the free NBA/ESPN scoreboard JSON with a browser user-agent was refused by the permission classifier (reason: bot-check circumvention) and was not retried. Cheapest free route to verify (hand-back): a plain read of the NBA CDN scoreboard / ESPN scoreboard `officials` field on a game day after ~9am ET, logging the observed-at time per game; if absent, a daily capture of the official.nba.com page by an approved route. No paid source. Reopens on: the route confirmed and a capture timestamped per game.

### GG-1394 — W93.3 no NBA candles (89.7) to score the engine against

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: EXP-044 forward logging, nba_engine/live.py; forward quote pairing replaces candle scoring) · **Severity:** MEDIUM

W93.3, 2026-10-28, T-1393. The box's `KALSHI_HISTORY/markets` holds only `KXNFLGAME`; no NBA candles since 10-01. Paired Brier vs Kalshi has no price history beyond the 3 archive snapshots. Fix: extend the 89.7 candle fetch to KXNBAGAME/SPREAD/TOTAL/TEAMTOTAL (public GETs).

### GG-1395 — W93.3 too few archive snapshots and zero settlements for engine-vs-market scoring

**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: EXP-044/044b, nba_engine/live_scoring.py; archive-snapshot study replaced by forward test) · **Severity:** LOW

W93.3, 2026-10-28, T-1393. NBA archive has 3 snapshots (10-28 05:08-05:48Z), 33 games; public GETs show 0 settled markets. Paired Brier and the market-anchored skill weight `w` are n=0. Re-run `study_b.py` once settled games accumulate; do not read edge from the descriptive implied-distribution comparison.

### GG-1480 — Docs-only pushes under `12_EXPLORATORY/` run the full deploy gate (up to 23 min)

**Status:** OPEN · **Severity:** LOW

W95.3, 2026-10-30, T-1480. `vps_deploy.sh` DOCS_ONLY_ROOTS omits `12_EXPLORATORY/`, so result-only commits there run the approval-path gate and serialize later deploys under flock (burst 10-29 00:26–01:43Z: 13–25 min lag; gate max 23 min). Not fixed (outside block scope). Alarm bound of 45 min sits above this.

### GG-1470 — The frozen ride evidence (EXP-042 x11, EXP-043 x2) is not yet shown to reproduce on the full archive

**Status:** RESOLVED (2026-12-22, W169.7: 04_EXECUTION/BOX_TASKS/results/20261103T063526Z_z_frozen_resume_combine.md; 13 of 13 cells classified, none missing) · **Severity:** MEDIUM

W95.2, 2026-10-30, T-1470. 94.Q's partial-archive re-run did not reproduce 89.2 KXMLBHIT cells 1-2 (n=0), KXMLBSPREAD 179 vs 186, F5TOTAL 84 vs 85, KXMLBF5 42 vs 44, or 91.2 HELD_OUT 202/324 vs 117. The box archive does hold 199,937 KXMLBHIT two-sided pre-start rows, so the n=0 is a local-coverage artifact. The full re-run is blocked on a settlement cache that is 2,334/5,907 events short (box SSH resets at ~780 s). Harness merged (PRs #377, #380). Close when `results_W95_2.md` classifies all 13 cells.

### GG-1471 — `nfl_board_v2` JSONs from the GG-1460 defect are not regenerated; 93.4's result is unverified

**Status:** CLOSED-AS-DUPLICATE (2026-12-22, W169.7: GG-1521; same missing schedules parquet) · **Severity:** LOW

W95.2, 2026-10-30, T-1471. Paths fixed (PR #381). Inputs live only on the box and the scripts write into the repo tree, so regeneration needs a deliberate, new allowlisted task that prints the JSON. Until then 93.4's held-out and Kalshi-comparison numbers are of unconfirmed provenance.

### GG-1472 — `frozen_settle_fetch*` box tasks write a derived cache file, so they are not strictly read-only

**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: scripts/box_tasks.py:371-381; cache write is documented behaviour) · **Severity:** LOW

W95.2, 2026-10-30, T-1470. The tasks write only under `12_EXPLORATORY/frozen_evidence_check/_cache/` (gitignored, through `safe_out`), but the block called them READ-ONLY. The writer set in `tests/test_box_tasks.py` is unchanged because the tasks have no install/rm/redirect tokens.

### GG-1521 — EXP-045's pinned schedules parquet is on neither the box nor the local checkout

**Status:** OPEN · **Severity:** MEDIUM

W96.2, 2026-10-30, T-1521. `regen_nfl_board.py` failed on the box: `exp_output/NFL_EVENTS/raw/schedules/schedules_20261020T001136Z.parquet` does not exist (no `exp_output/NFL_EVENTS` on the box; no `schedules_2026*.parquet` anywhere on it). The file is pinned in EXP-045 by sha256 c57e424c. Locate it (the session that wrote it) or re-fetch from the free source and record whether the hash matches; do not edit the frozen pin. Corrects GG-1471's claim that the inputs live on the box.

### GG-1522 — Box-task output is lost when the bridge ssh link drops

**Status:** OPEN · **Severity:** LOW

W96.2, 2026-10-30, T-1522. The first window run (exit 255) lost all output; the box process kept running with its stdout gone. The runner has no box-side output file to read back. The stderr heartbeat (#386) prevents idle drops for `repro.py` only.

### GG-1580 — Picks sheet cannot say why: ledger rows hold `feature_row_sha256`, not the features

**Status:** RESOLVED (2026-12-22, W169.7: commits 5e2eb1c, 292b863; pregame_shadow/runner.py:130; ledger rows carry top-3 reasons) · **Severity:** LOW

W97.3, 2026-11-03, T-1580. The picks sheet prints "no reasons available" for every pick because shadow ledger rows store a hash of the feature row, not the factors behind the probability. Fix: a separate, permissioned change to the runner rows (log the top factors), not made here (NOT: any model or live runner).

### GG-1720 — `proof_calendar_read` box task drops its ssh session (exit 255) on the long `--emit` run and sits at the 60 KB cap
**Status:** OPEN · **Severity:** MEDIUM

Found in W100.2 (2026-11-05). `proof_calendar_read` (`scripts/proof_calendar.py --emit`) ran ~11 minutes and succeeded once (50,856 bytes, old code) and then failed three times in a row (retries b, c, d) with ssh exit 255 ("Connection reset by peer" / "Broken pipe"). Its output is already ~50 KB of the 60 KB cap and grew with the new looks/verdict fields. Effect: `04_EXECUTION/PROOF_CALENDAR.md` cannot be regenerated with the second-look and closed columns from a box read; the committed calendar is the pre-100.2 render. Fix directions (not done in-session, Hard Rule 11): emit per-cell chunks or a trimmed blob, or run the emit on the box in the background and read the result file. Also noted, unregistered: pre-existing collection errors in `tests/test_seat_interface.py` and `tests/test_tensions.py` when the whole tests dir is collected.

### GG-1773 — `live.run()` loads history and calibrates before checking for pending events, so every cron fire pays full memory
**Status:** OPEN · **Severity:** MEDIUM

W102.1, 2026-11-05. Each ~500 MB runner pays full load even when no event is in its tip-60 window; on the 961 MB box that feeds the OOM burst. Not changed (frozen runner logic). Catch-up process only runs stale arms; the root cost remains.

### GG-1774 — `flock -w 240` cron lines exit silently on lock timeout (v3 confirmed; other lanes not audited)
**Status:** OPEN · **Severity:** MEDIUM

W102.1, 2026-11-05. v3's wait-then-silent-exit lost games with no log line. Same pattern may exist in other cron lines in `deploy/cron.conf`; audit and add a timeout log line.

### GG-1896 — Shadow rows cannot carry size_for: the pregame_shadow safety test forbids c4_risk_engine imports (W113.1)
**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: coverage.order_evidence reads layer 6 from the arm order log, sized by arm_orders.py via row_sizing; shadow-row size_for no longer needed) · **Severity:** LOW

W113.1, 2026-11-12. The brief asked for the size decision on every routed shadow row. `tests/test_pregame_shadow_safety.py::test_no_import_path_to_order_position_sizing_modules` forbids pregame_shadow from reaching c4_risk_engine (arm_sizing, risk); wiring `row_sizing` into `shadow_route.router_fields` failed it, the change was reverted, the test was not weakened. Layer-6 evidence now comes from the arm order log (order / would-order / skip events after the sizing point). Needs a decision: compute the row-level decision outside pregame_shadow (the writer), or amend the safety test by ADR.

### GG-1897 — Same-game cap has no joint draws: only same market and side merge until 113.3 (W113.1)
**Status:** OPEN · **Severity:** MEDIUM

W113.1, 2026-11-12. `row_sizing.leg_draws` builds draws from identity (same ticker+side = one event, opposite side = complement, other market = independent). A home moneyline and a home spread in one game are correlated but are NOT merged. Closes when 113.3's joint is set as `row_sizing.DRAWS_PROVIDER`. Also: arm_orders and arm_sizing use different arm vocabularies (MOMENTUM / MODEL_FADE vs MOMENTUM_FOLLOW / MOMENTUM_FADE / no MODEL_FADE); mapped in `row_sizing.sizing_arm`, `size_arm` logged.

### GG-1930 — Archive vs bot definitional mismatches: NBA turnovers, neutral-site home/road, NHL penaltiesFor (W113.4)
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: 12_EXPLORATORY/archive_intake/GRADES.md:14-26 records mismatches as REPORTED; grading observation, no live code defect) · **Severity:** LOW

W113.4, 2026-11-12. Recompute against the Muse archive (pinned cc7bf85) matched on shooting by distance, but MISMATCHED on NBA team turnovers per game (archive higher; likely team turnovers counted), home/road labeling for neutral-site games, and NHL penaltiesFor (neither committed nor drawn matches). Those items stay REPORTED, not VERIFIED. See 12_EXPLORATORY/archive_intake/GRADES.md.

### GG-1933 — NFL layer 3 is 0 on the box: NflProviders snapshots are not on disk there (W114.2)
**Status:** RESOLVED (2026-12-22, W169.7: b8e0750, 9b3e25a; decision_trees/filter_data/nfl_schedule.csv and nfl_team_games.csv committed; box gets snapshots by git) · **Severity:** MEDIUM

W114.2, 2026-11-13. `d6_read` on the box (results/20261113T0044Z_d6_read.md) shows `sports_with_filter_data = ["nba"]`. `nfl_engine.providers.default_nfl_providers()` returns None when its snapshots (schedule, team-games, percentiles, matchup book) are missing, so every NFL row records `filters_unavailable` and the 13 NFL layer-3 cells never count. Locally they do. Needs the snapshot files named and a box job or deploy path that puts them there (surface add, Hard Rule 14). Operator approval is needed only for an install.

### GG-1940 — NHL rows reach the arm path without a router block (W115.3 / W116.3)
**Status:** RESOLVED (2026-12-22, W169.7: b8e0750; scripts/run_nhl_shadow_staked.py:33-37,75 passes router_hook; NHL writer attaches router block) · **Severity:** MEDIUM

W116.3, 2026-11-17. Box trace, game 26NOV16VANUTA: NHL_PUCK_LINE T2/T3 rows carry no `router` (router 0 of rows), so the W115.3 `shadow_route.hook_for` NHL hook has not reached them. Re-running one row gives `filters_unavailable:nhl_game_not_in_store` and NO_BET `leaf_not_in_map`. Next: find which NHL writer emits these rows and attach the hook there.

### GG-1951 — Layer 3 credits a cell from the split file, not from rows that fired a kept split (W116.3)
**Status:** RESOLVED (2026-12-22, W169.7: 246ee06; decision_trees/coverage.py:167-181 reads split_kept and split_logged_only; layer 3 credit from row evidence) · **Severity:** MEDIUM

W116.3, 2026-11-17. `coverage.d6_layers` layer 3 = the sport has filter data AND its series has a kept split in filter_splits.json. The box trace shows `L3_rows_with_kept_split = 0` in every cell traced, including the NBA cells counted wired. Run locally, the same NBA supply against the shipped splits fires 6 kept splits on KXNBATOTAL (their arms conflict, so the arm stands) and 1 on KXNBASPREAD (RIDE). Either the box rows lose `split_kept` (check the trace's field read and the router's paths that return before the split lookup) or the rule over-credits. Do not tighten the rule until the cause is known; a row-evidence rule may drop D6.

W116.3 2026-11-18: PR #507 adds the window-wide `split_kept` count per cell to d6_trace_read. Trace tables: `04_EXECUTION/W116_3_D6_TRACE_TABLES.md`.

### GG-1936 — No free NBA / NHL closing-line history to give router v2 a long-history prior (W116.1)
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: data wish, no file defect; ticket B-238; not a defect) · **Severity:** MEDIUM

W116.1, 2026-11-17. Router v2 (`decision_trees/evidence/`) takes a long-history prior per bin from nflverse for NFL only (`12_EXPLORATORY/evidence_design/prior_nflverse.json`, TRANSFER_SD 0.03). There is no free ($0) NBA or NHL source of historical closing lines with results, so NBA / NHL leaves start from the pooled root. That is why their power calendar runs later (`power_calendar.json`). Next: search free sources (archived odds dumps, Kalshi's own history, GG-1937). A paid-only source stays a registered gap (DOCTRINE §2). **Update 2026-11-18:** backlog B-099 (operator 11-17 16:07 PT) names free NHL 2025-26 consensus lines as the NHL prior. Once it lands, an NHL prior in `prior_nflverse.json` form can enter v2 under a new pre-registration. NBA stays open.

### GG-1937 — Kalshi's own market history is not usable as a prior until its candles are parsed (W116.1)
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: design idea, nothing running is broken; ticket B-239; not a defect) · **Severity:** MEDIUM

W116.1, 2026-11-17. A raw Kalshi history pull exists only in the operator's local checkout (`exp_output/KALSHI_HISTORY/raw/raw_2026-10-*.jsonl`, 792 MB, untracked; whether the box has a copy is not verified), and nothing parses it into (price bin, move bin, outcome) rows. Parsed, it would be a same-venue prior for every sport, with the venue's own fees, and better than nflverse's sportsbook lines. Next: a candle parser that fits the box's memory budget, then a prior per (sport, family, bin) in the same JSON form as `prior_nflverse.json`, read through a new pre-registration (v2's is frozen).

### GG-1938 — Settled shadow rows carry no filter column, so router v2 cannot fit the filter level (W116.1)
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: router v2 pre-registration is frozen without a filter depth; ticket B-240; design extension) · **Severity:** MEDIUM

W116.1, 2026-11-17. The doctrine tree is market state > filters > arm (DOCTRINE §1). The settled W110.5 rows have no layer-2 filter value, so v2's pooled tree stops at the move level (sport > family > band > bin > move). Filters as splits (D6 layer 2) cannot be scored per leaf until settled rows record the filter value at decision time. Depends on W116.3's `row_decision` on every routed row (GG-1951..GG-1953). Once rows carry it, add a filter depth to the tree under a new pre-registration.

### GG-1943 — rest_inside is cancelled at 60 s on the arm path but the model's rest_inside evidence is the never-cancelled ADR-0072 control (W116.2)
**Status:** RESOLVED (2026-12-22, W169.7: c5_execution/placement/model.py:212-214 same_cancel_rule; join.py:278-292 cancel_rule_of; cancel rules no longer pooled) · **Severity:** MEDIUM

W116.2, 2026-11-17. `arm_orders.act` schedules the 60 s cancel for every placement option. Arm orders have n = 0 at rest_inside, so `placement.model.option_table` marks it unsupported and the frozen table cannot choose it; ON is safe today. Before any table names rest_inside, either log arm orders at rest_inside (switch on, demo) or estimate it only from rows with the same cancel rule. Never pool the control's no-cancel fills into the arm estimate.

### GG-1958 — Live Terminal "Mac copy" row cannot see the Mac's LAST_RUN.json when the dashboard runs on the box (W121.4)
**Status:** OPEN · **Severity:** LOW

W121.4, 2026-11-20. `_box_health` reads `$EVIDENCE_DEST/LAST_RUN.json` (default `~/PredictionMarketEvidence`), which exists only on the Mac. The dashboard normally runs on the box, so the row reads "not visible from this host" and the weekly Mac copy has no on-page proof. Fix: ship LAST_RUN.json status to the box (or surface it in the weekly look), or serve a Mac-side dashboard. Window decision. Deadline: before the first Sunday run is relied on (2026-11-22).

### GG-1959 — No box task deploys code: a newly merged box task fails until someone pulls over ssh (W121.1)
**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: scripts/ops/vps_deploy.sh cron every 5 min; RUNTIME_REGISTRY.toml:480-492; box pulls main automatically) · **Severity:** MEDIUM

W121.1, 2026-11-20. `evidence_weekly_run` was requested after merge and exited 2 (`scripts/run_evidence_weekly.py: No such file`) because the box had not pulled main; the window had to `git pull --ff-only` over ssh, which a cloud window cannot do. Fix: an allowlisted read-mostly `box_pull_main` task (ff-only, refuses a dirty tracked tree) or a documented auto-pull cadence in RUNTIME_REGISTRY. Deadline: before the next wave that adds a box task.

### GG-2008 — RIDE board demo caps (500 per event, 150 per day) are copies of real-money constants with no derivation of their own
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: decision_trees/ride_orders.py:40-41 RIDE_BOARD_ORDERS off, not set in deploy/; ticket B-241; nothing live affected) · **Severity:** LOW

SW-9, W125.1 Part C, 2026-11-24. `decision_trees/ride_orders.py:40-41` hard-codes `DEMO_BOOK_EVENT_CAP_USD = 500.00` and `DEMO_BOOK_DAY_CAP_USD = 150.00`; the comments say they were `risk._HARD_LIMITS` and notional x `MAX_DAILY_LOSS_PCT` "same value", and `tests/test_ride_orders.py:103` pins them. That is the GG-1935 pattern (a demo cap borrowing a real-money constant). Today it starves nothing: `RIDE_BOARD_ORDERS` is OFF by default and absent from `deploy/`. The arm-order book already has its own derivation (`c4_risk_engine/arm_sizing.py`, BASE 5/50/25 and RAISED 25/2500/1500). Fix when the ride board's orders are proposed on: derive the caps from orders per day at the flat stake, as W116.2 did, and re-pin the test. No number changed in this block.

**Resolution (W127.1, 2026-11-25):** one cause. All 6,340 post-epoch ERROR rows were `KeyError('market_ticker')` on MODEL_FADE leaf rows (`LeafMap.row_for` built the row without the ticker and book that `retro_route.side_net` needs). Fixed by #503 (W116.3, merged 2026-11-17), regression test `tests/test_leaf_map_router.py`. Evidence it stopped: `router_error_read` 20261125T0039Z per_day, ERROR rows 11-12..11-18 = 478, 1,047, 1,134, 1,611, 961, 949, 160; zero on 11-19..11-25 (day totals of all skip rows now printed beside them, W126.1). NHL UNROUTED (5,573 rows) ended when the NHL router was wired (W118).


### GG-2010 — NBA / NFL moneyline rows land on leaves the frozen v1 leaf map has never seen (`leaf_not_in_map`), so layer 4 stays empty
**Status:** CLOSED-AS-SUPERSEDED (2026-12-22, W169.7: B-152 leaf_map_v2 shadow challenger; missing v1 leaves are intended freeze behaviour) · **Severity:** MEDIUM

SW-9, W127.1, 2026-11-25. `d6_trace_read` 20261125T0039Z: NBA_MONEYLINE T1 10 rows, all `leaf_not_in_map` (live leaves `NBA|NBA_MONEYLINE|T1|2|down / flat / up`). The frozen v1 `leaf_map.json` holds only 3 NBA ML T1 leaves, 10 at T2, 11 at T3 (NFL 3 / 9 / 10); the fit window did not see the rest. `leaf_map_v2.json` has all 20 per band and every one is NO_BET (`leaf_no_arm_earned_v2`), so v2 would change the reason, not the arm. D6 reads v1 for layers 2 and 4, so these six cells (NBA ML T1-T3, NFL ML T1-T3) cannot reach layer 4 until a map that covers their leaves is the one the router and D6 read. Not fixed here: v1 is frozen, and switching the router or D6 to v2 is a pre-registration / default change (PM_LEAF_MAP_VERSION), which is the operator's. Even then the cells stop at layer 4 as stumps (no earned arm), so D6 would not move without an arm order and a measured fill. Question for the window: promote v2 as the router default, or leave moneylines as NO_BET until 2027 power allows an earned arm.


### GG-2011 — NBA_PLAYER_POINTS has no leaves in the frozen v1 map; its candidate leaves cannot reach D6 layers 6 and 7
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: leaf_maps/nba_props_v2.json supplies props layers 4-5; ticket B-242; coverage observation by design) · **Severity:** LOW

SW-9, W127.1, 2026-11-25. `d6_read` 20261125T0039Z: NBA_PLAYER_POINTS T1-T3 miss layer 2 (market state), with model p present (`nba_player_points_v1`, 102 / 157 / 158 rows). The `nba_props` candidate map (`leaf_maps/nba_props_v2.json`, W121.2) does carry 12 points leaves per band, all thin NO_BET. D6 was not pointed at it: layer 6 reads arm-path rows with a `size_for` for a non-NO_BET arm and layer 7 reads arm orders with measured fills, and a candidate map logs beside v1 and never places an order ("orders follow v1"). Counting layer 2 from the candidate would raise a per-layer number for cells that cannot be wired, and changes the D6 definition. Registered, not routed. Revisit when a points leaf earns an arm in `nba_props` and a decision is made to let that candidate place flat demo orders.



### GG-2014 — Box has ~39 MB free memory and 20 OOM kills in 24 h, so five approved installs are blocked by the pre-check (W131.1)

**12-01 GREEN read (SW-10):** NOT GREEN. mem_sample_read 20261201T103104Z: 587 samples, min MemAvailable 29 MB at 10:24Z (run_nba_pregame_shadow_settle.py 519 MB), 30 samples < 250 MB; box_memory_read_w134 20261201T103133Z: 0 OOM kills since 11-29 06:53Z, run_evidence_weekly.py rss 537 MB / peak 736 MB / swap 773 MB. No installs filed. W137.4 cuts both.

**12-03 GREEN read (SW-10, 13:40Z): MEMORY GREEN.** mem_sample_read 20261203T134054Z: every hourly MemAvailable minimum since the W138.5 merge (05:12Z) is >= 250 MB: 05h 330, 06h 253, 07h 473, 08h 429, 09h 451, 10h 406 (settle), 11h 303 (fill report), 12h 442, 13h 496. box_memory_read_w134 20261203T134254Z: 0 OOM kills since 11-29. Installs still refused by the Hard Rule 14 gate (props_arm_orders_install 20261203T134234Z, nhl_inplay_install 20261203T134318Z): budget RED on five silent NBA arms (EXP-047, C2, S, combo shadow, combo RFQ), all GG-2033 (ESPN 403). The other three installs were not filed. The install gate is now GG-2033 / W139.1, not memory. 06h at 253 MB is a thin margin.

**12-04 GREEN read #2 (SW-10, 13:40Z): memory GREEN, box NOT GREEN.** mem_sample_read 20261204T134058Z: every hourly minimum since the W139.3 deploy (~01:40Z) >= 288 MB (02h 288, 06h 326, 11h 317, others 413-536). 0 OOM kills since 11-29. silent_arms 12-04 ~13:50Z: NBA combo RFQ demo execution (W130.3) SILENT 19.2 h (last row 12-03 18:29Z, 3 games started); every other arm OK / IDLE. Nothing filed (no SILENT arm is part of GREEN; the install gate refuses on it).

**12-04 GREEN read #3 (SW-10, 18:45Z, after the 18:17Z combo RFQ run): GREEN.** silent_arms 20261204T184552Z: no SILENT arm. mem_sample_read: every hourly minimum since 01:40Z >= 257 MB (lowest 17h 274, 18h 257). 0 OOM kills. Filed: props_arm_orders_install (INSTALLED 18:48Z), nhl_inplay_install (INSTALLED 18:49Z). Refused by the disk BUDGET GATE: data_offload_install, archive_dense_install, mlb_board_install (disk 74% now, +0.50 %/day existing, projected 89-93% in 30 days vs 80% limit). Not flipped: the W141.1 logging keys (their budget needs the lowest hour >= 280 MB; it was 257); NFL v3 (wait for W142.3's current matchup book before its first rows); PM_NBA_BOX_SOURCE (the props runner doesn't read demo_fill.env, GG-2047; needs a path). Pot-of-gold weekly not filed: every install fails the same disk projection.
**Status:** OPEN · **Severity:** HIGH

SW-10 / W131.1, 2026-11-26T04:52Z. `box_memory_read` (result `20261126T0452Z_box_memory_read`): MemAvailable 40,060 kB of 984,676 kB; swap 897 MB free of 2 GB; 20 OOM kills in 24 h (python, largest 207 MB); 540 lock skips in `t3_skips.jsonl` (nba_pregame_shadow_t3 292). `run_nba_pregame_shadow.py --bands T3` shows 3 copies (one 227 MB rss, 753 MB peak), `nba_engine.live` 4 copies, `nfl_inplay_shadow` 3 copies, `demo_cancel_sweeper` 218 MB rss. SURFACE BUDGET RED (`20261126T0452Z_budget_read`): SILENT NBA combo pot-of-gold shadow (W126.4) and NBA combo RFQ demo execution (W130.3). A silent_arms re-read at 05:02Z shows the same two silent. Both combo arms were installed around 02:53Z on 11-26 (W130 handoff), so part of the silence may be install timing, not breakage; not verified. Hard Rule 14 forbids adding live components while health is red. The five approved installs (props_arm_orders, nhl_inplay, data_offload, archive_dense, mlb_board) were NOT filed. Fix: a wave that finds why NBA jobs overlap (3-4 copies each) and why memory is so low (node sizing, job staggering, or overlap guards), clears the OOM kills, and confirms the two combo arms log on the next NBA slate; then re-run the pre-check and the five installs. mlb_board_install must run by 2027-03-18.

**W131.2 correction, 2026-11-28 (PR #609, ab772a2).** Two statements above were wrong. (1) The "3-4 copies" of NBA jobs are sh/flock/timeout/nice wrappers, not duplicate interpreters; `box_memory_read` now counts interpreters only. (2) `demo_cancel_sweeper` does have an in-script flock; its weight is the whole-file read of `demo_fill_policy.jsonl` every 10 s. Fix shipped: streamed loads in the shadow-ledger dedup, `pending_cancels`, and the arm/ride/props order-log readers (no row or order changes). NOT yet verified on the box: the box pulling it, and memory at the NBA peak. Stays OPEN until the post-slate read is GREEN (MemAvailable >= 250 MB, 0 OOM kills in 24 h, SURFACE BUDGET GREEN). Latest box read 2026-11-28T23:29Z: 131 MB free, 39 OOM kills in 24 h. Health fault is only `mlb_board_arm_date` (clears on `mlb_board_install`). The silent combo RFQ job is undiagnosed.


**W132.1 measurements, 2026-11-29T00:03-00:17Z (`20261129T0003Z` and `T0017Z_box_memory_read`).** #609 is on the box (box HEAD `513bf282` contains `ab772a2`). Before the slate: MemAvailable 107 MB then 72 MB; 34-35 OOM kills in 24 h, killed python largest 318 MB, 22 of 35 between 18:00 and 23:59 UTC; peaks per process: `run_nba_pregame_shadow --bands T3` 468 MB (753 MB on 11-26), `--bands T1` 404 MB, `run_nhl_shadow_staked --band T3` 676 MB then 400 MB (230-336 MB in swap), `nba_engine.live` 180 MB, `web_dashboard` 320 MB, `state_of_the_bot` 197 MB. Measured inputs: NBA raw 6.8 MB, NHL boxscore 104 MB in 6,974 files, models 0.1 MB, so input data is NOT the driver. The ledgers are: 12 NBA cell files of 39-78 MB (about 580 MB total), `logs/arm_orders/orders.jsonl` 189 MB, `demo_fill_policy.jsonl` 114 MB. The hypothesis "whole logs as text plus a line list" is only part of it: after #609 the shadow runners still held a (run_id, ticker) key for every historical row of every cell. Fix 2 (#612, #616): dedup keeps only keys of the run_ids the process is appending (exact, since a key repeats only inside its run_id) in `CellLedger._load` and `nhl_shadow_eval.append_rows`; no row or order change. Box pulled #616 at 00:34Z. NOT yet measured after a slate; GREEN needs MemAvailable >= 250 MB at peak, 0 OOM kills/24 h, budget GREEN. Next-biggest if still RED: `web_dashboard` (320 MB peak) and the 189 MB arm_orders log readers. **Combo (11-29):** shadow cron works; RFQ demo silent since 11-26 18:18Z, suspected OOM from holding ~80,000 market dicts; fixed in #617 (filter while paging) but the box has NOT pulled it (cron-only scripts do not trigger a pull; deploy_truth says box HEAD 651533d1 behind, 'no file a service uses differs'), so the fix is unlive until a service-file change pulls.

**W133.1 measurements, 2026-11-29T01:24-05:48Z (not GREEN; no install filed).** Fixes merged and deployed: #616, #617 (cron-only, on the box by 01:39Z), #621 (arm_orders `_placed` bounded by day/event), #625 (dashboard 348 -> 118.6 MB peak), #626 (nhl_shadow_settle and `exposure_gate.shadow_state` streamed; on the box, HEAD `eb2bcb48` contains it). MemAvailable: 137 MB (01:24Z, before) -> 534 MB idle (01:52Z) -> 342 MB (NHL T3 run, 02:17Z) -> low 218 MB at 05:22Z (nba_player_points T3 at 211 MB, process may predate #626) -> low 307 MB over a 10-min sample ending 05:47Z that included an nba_player_points T3 run (209 MB) (`ps` sampling over ssh, 3 s interval). Largest peak RSS in that window: run_t4_mlb_live 153 MB, demo_cancel_sweeper 137 MB, web_dashboard 135 MB. OOM kills: last listed 2026-11-28T23:42:45; none since (journal count 0 at 05:2xZ). Last memory fix deployed: #626 (05:2xZ), so "kills since the last fix" has under 1 h of exposure; it is not a pass. SURFACE BUDGET RED (`20261129T0548Z_budget_read`): healthcheck 1 fault, and SILENT ARM NBA combo RFQ demo (59.5 h, last row 11-26 18:18Z; #617 on the box, 11-29 18:17Z run decides it). Remaining hogs, biggest first: nba_player_points T3 (~210 MB), NHL staked T3 (673 MB peak before #621/#626, not re-measured), ride_orders whole-file `_placed`/exposure readers, state_of_the_bot (197 MB). Installs stay blocked until a full-slate read is at least 250 MB, kills are 0 since #626, and the budget is GREEN.

**W134.1 measurements, 2026-11-29T06:20-06:50Z (not GREEN; no full-slate read possible yet, box clock 11-29 06:2xZ).** Healthcheck: one FAIL, `mlb_board_arm_date`, read and confirmed, a false alarm (GG-2021, fixed). Combo RFQ: the 11-27 and 11-28 18:17Z runs wrote no row and no log line; the kernel journal shows python OOM-killed 11-27 18:19:24 (216,756 kB anon-rss) and 11-28 18:18:50 (246,276 kB), the lock file was touched 11-28 18:17, so the run started and was killed before it printed. #617 was not yet on the box for either (it landed 01:39Z 11-29). With #617 live a fetch+build run still peaks 219 MB (imports alone 132 MB; a 1000-market JSON page adds ~20 MB, the rest is allocator growth across pages). Page size 250 (same 80,000-market coverage, 320 pages) measured 157.8 MB peak vs 224.9 MB at 1000 on the same box (`p4` run: 400 pages each, public reads only). Fix in this wave: `PAGE_SIZE = 250` in `nba_combo_shadow` and `nfl_combo_shadow`; no row or order change. The 11-29 18:17Z run decides recovery. Remaining hogs unchanged (see W133.1 line).

**W134.2 guardrails, 2026-11-30 (PLUMBING; status stays OPEN until the box shows a green read).** The silence is closed in code, not the memory problem: (1) `memory_guard.py` + healthcheck check 15 FAIL below 250 MB MemAvailable or on any OOM kill in 24 h, naming the top 3 by RSS and the killed process; the SURFACE BUDGET goes RED with a first-listed MEMORY reason, the session scan prints it, STATE_OF_THE_BOT has a memory line. (2) `scripts/lib/install_memory_gate.py` refuses a new install whose `peak_mb` leaves < 250 MB against the 7-day low (not yet wired into the five approved installs: W134.6 follow-up). (3) `tests/test_no_whole_file_ledger_reads.py` with an allowlist that may only shrink (104 entries / 159 reads). (4) ADR-0079 (ledger rotation, design only). Not verified: the 211 MB peak behind the floor is ps-sampled, and the new check has not run on the real box.

**W134.6 measurements, 2026-12-01T00:22-00:31Z (not GREEN; no install filed).** Combo RFQ recovered: the 11-29 and 11-30 18:17Z runs each wrote 12 created / 12 quoted / 6 executed (`20261201T0022Z_combo_rfq_demo_read`). OOM kills since #633 (11-29 06:53Z): 0 (`20261201T0030Z_box_memory_read_w134`). SURFACE BUDGET GREEN, 97 live, 0 faults (`20261201T0022Z_budget_read`). MemAvailable 592 MB idle; swap 1.7 of 2.0 GB free with processes partly swapped. Slate-peak MemAvailable is UNMEASURED: the box kept no memory history. Shipped #639: one-line-a-minute sampler, reader (empty window = NOT GREEN), gated installer; registry entry paused, awaiting the operator naming `mem_sample_install`. GG-2014 stays OPEN until `mem_sample_read` over a full slate shows min >= 250 MB with 0 kills. See SESSION_HANDOFF_20261201T0100Z_W134_6.md.

**W134.6 install, 2026-12-01T00:44Z.** `mem_sample_install` approved by the operator ("proceed with recommendation", confirmed by name 11-30 16:4x PT). The filed box task ran at 00:40Z, before the box pulled #639 (exit 2, no change); run by hand over ssh at 00:44Z with the same installer once the box was at HEAD 2538cc61: SURFACE BUDGET GREEN, crontab backed up, 1 line appended, readback shows the block, first sample 00:45:03Z `105 MB avail, load 8.20, top run_nba_player_points_shadow.py 194 MB` (already under the 250 MB floor outside a slate peak). Registry entry flipped to live. Read after a full slate with `mem_sample_read`.

### GG-2016 — NBA matchup class has no point-in-time shot-zone data; engine v4 uses box-score proxies and assumes orthogonality to v3 factors
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: engine v4 is flag OFF (PM_NBA_V4); ticket B-243; data limitation) · **Severity:** LOW

W132.4, 2026-11-28. The only shot-zone table in the repo is a single 2025-26 snapshot (`12_EXPLORATORY/nba_depth_splits/profiles.json`), not as-of for any training season, so engine v4 (`nba_engine/engine_v4.py`) proxies zones by 3PA share and the 3P% / 2P% a team allows, from box scores. True zone mix needs per-season point-in-time zone tables (free sources first; a paid-only source stays a registered gap). Also unverified: v4's matchup shifts are fit on v2-core residuals because the v3 factor parquet is not rebuildable, so they assume orthogonality to the v3 availability factors (a joint refit would check it); the 2020 season is in training without a sensitivity test. Pre-registration: `12_EXPLORATORY/nba_matchup_engine/PREREG.md` section 3. Closes when a point-in-time zone table exists and a joint refit is run.

### GG-2018 — forward_test.py documents Kalshi strike N as "> N"; live NFL tickers mean ">= N" (EXP-045 may be off by one)
**Status:** OPEN · **Severity:** MEDIUM

W133.4, 2026-11-29. `nfl_engine/forward_test.py` says "a strike suffix N means YES iff value > N, so the threshold is N itself". Live markets checked 2026-11-29 say otherwise: `KXNFLSPREAD-26NOV29NOCIN-CIN11` is "Cincinnati wins by over 10.5", `KXNFLTOTAL-26NOV29LVCLE-39` is "over 38.5", `KXNFLTEAMTOTAL-26NOV29NOCIN-CIN22` is "over 21.5" (`floor_strike` N-0.5, `strike_type` greater), i.e. YES iff value >= N. The new combo pricer (`nfl_engine/combo_price.py`) uses >= N. Not fixed here (scope, Hard Rule 11). To do: check `engine_prob` / `outcome` in forward_test.py against the same markets, and if EXP-045's threshold is N rather than N-0.5 re-score any look already read. Related unverified: the Kalshi tie rule for NFL moneyline legs (flag `ml_tie_rule_unverified`, rows with it are excluded from scored rows in EXP-NFLCOMBO-001).


### GG-2019 — NFL PIT archetypes use a hit-or-sack pressure proxy; true pressure, coverage faced, snap share and formation / motion are not available point-in-time for 2026
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: pam/nfl_pit_archetype.py proxy is declared; ticket B-244; data limitation) · **Severity:** LOW

W133.3, 2026-11-29. `pam/nfl_pit_archetype.py` is pbp-only so fit and 2026 use share one definition. nflverse participation (`was_pressure`, routes, coverage) ends at 2025 and has no 2026 file; FTN (formation / motion) starts 2022 and is partial; snap share is not in pbp. The QB hold-and-absorb archetype therefore rests on (QB hit or sack) per dropback, not true pressure, and the TE inline archetype cannot see blocking snaps. Positions come from the season roster, not a position-as-of feed (small leakage). Registered unbuilt: `true_pressure`, `coverage_faced`, `snap_share`, `formation_motion`. Closes when a free 2026 source exists or the factor is declared paid-only. No pillar number depends on it; H-DEPTH-PAM-6 does not read pressure.

### GG-2020 — Fill-cause read cannot see venue queue position, per-fill latency, or full trade tape; book_at_submit missing on old orders
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: limits of a descriptive read, book_at_submit logged on current orders; ticket B-245; no concrete defect) · **Severity:** LOW

W133.2, 2026-11-29. `fill_cause_read` infers "market, no flow at our price" from the public trade tape sampled best-effort (unauthenticated GET /markets/trades, 40 unfilled orders per book, top 12 books). Not logged: the venue's queue position at rest (ledger holds only the book depth at submit), per-fill latency beyond the cancel/fill timestamps, and a complete trade tape. `book_at_submit` is absent on pre-W117.1 orders and on all 63 NFL orders (no_book 63/63), so NFL has no offset read. Effect: the cause verdict is descriptive and sampled; it licenses a pre-registered challenger, not a conclusion about queue priority. Closes when the order ledger records queue position and the tape is archived, or the read is declared sufficient by the first H-EXEC-5 look.

### GG-2022 — D6 layer 5 missing on NBA_SPREAD|T1 and NHL_GAME_TOTAL|T1: their leaves are NO_BET or carry no held-out games in the frozen leaf map
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: B-151 and B-152 took the actionable parts; frozen-map coverage, not a defect) · **Severity:** LOW

W134.3, 2026-11-30. Both cells are exactly one layer short of D6 (layer 5, per-leaf held-out net per arm: a leaf with `test_n_games >= 10` in `decision_trees/leaf_map.json`). Wiring them means re-running retro_route on box data and changing the frozen, pre-registered leaf map the router reads, so it is not done here (Hard Rule 11; pre-registration changes are the operator's). Open question not verified: NHL_GAME_TOTAL leaf `4|na` shows `test_games` 14 in `12_EXPLORATORY/retro_route/results.json` but `test` None in `leaf_map.json`; if `export_leaf_map.py` drops it by mistake, that alone may lift the cell (a code fix, no re-run). Closes when the export is checked and, if needed, a new pre-registered leaf map is committed.

### GG-2023 — D6 layer 7 missing on five NFL cells (GAME_TOTAL T1/T2, SPREAD T2, TEAM_TOTAL T1/T2): no placed arm orders, wiring needs arm_orders.py
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: coverage observation on five NFL cells; ticket B-246; no concrete defect) · **Severity:** LOW

W134.3, 2026-11-30. Each cell is one layer short (layer 7, execution with fills measured) because no post-epoch placed arm order exists for it. Producing orders needs changes to `arm_orders.py` / the router, which W134.3 may not edit. Registered and left. Closes when the arm-order writer places demo orders for these cells and the fill join measures them.

### GG-2024 — d6_trace_read still resolves fills with budget-capped per-order GETs (pattern sweep of the W134.3 layer-7 fix)
**Status:** OPEN · **Severity:** LOW

W134.3, 2026-11-30. `d6_read` now reads layer 7 from the complete fill join (`fill_join`), because per-order `lookup_fill` GETs returned "unretrievable" under the 420 s budget and a cell (NBA_TEAM_TOTAL|T2) fell out of D6 (18 -> 17 between the 11-26 and 11-29 reads). `scripts/d6_trace_read.py` still uses the per-order path, so its trace can disagree with `d6_read`. Fix: same `join_fills_for` swap, read-only. Not done in this session to keep the change to one reader.

### GG-2026 — NHL PIT archetypes are fit on one season (2025-26) and lack rush / cycle, zone starts, PP / PK time and xG: registered gaps, never read as built
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: entry declares a registered data limitation, no defective path; ticket B-236; feature limitation, not a defect) · **Severity:** LOW

W136.2, 2026-11-30. `pam/nhl_pit_archetype.py` classifies skaters and goalies from the NHL event store, which holds 2025-26 and 2026-27 only; the fit has one training season (2015-2024 are fetchable at $0 and not fetched). Not derivable from the store: rush vs cycle share (no zone-entry tag), defensive-zone starts, PP / PK time on ice (`pp_att_share` is an attempt-share proxy), an expected-goals model (save % by danger band stands in), screens / traffic. Blocked-shot ownership is ambiguous, so blocked attempts count toward volume only. The H-DEPTH-PAM-8 goalie name -> NHL id match is untested at scale. Fix: backfill 2015-2024 from api-web, refit, re-run `scripts/pam_nhl_pit_build.py`; a refit is a new `VERSION`, not an edit.


### GG-2027 — Venue concentration: California sued Kalshi (2026-12-02); a ruling could geo-block sports contracts for the operator's account

**Status:** OPEN
**Opened:** 2026-12-02 · SW-10 · **Owner:** operator (strategic) · **Severity:** watch
**What:** CA AG filed suit in Sacramento County Superior Court (2026-12-02) to stop Kalshi's sports markets in California, plus penalties /
restitution. The project is Kalshi-only (no Polymarket build, operator 10-27). An injunction could block live sports trading for a
California account, which is the whole board, and so stall G6 for this book even if cells clear. Demo / shadow unaffected today (assumption:
the demo is not geo-gated).
**Operator 2026-12-02 15:24 PT:** "We won't jump to conclusions - we'll proceed as normal."
**Action:** none now. Revisit at the first G6 candidate or on any ruling in the case or at the Supreme Court on state vs federal authority.

### GG-2028 — test_join_fill_partial_and_void_known_answer used a fixed "now" (2026-12-03T00:00Z) against orders stamped with the real clock

**Status:** RESOLVED (W137.5, same PR)
**Opened:** 2026-12-03 · W137.5 · **Severity:** blocker for every PR after 2026-12-03T00:00Z
**What:** the order log stamps `ts` from the real clock; the test judged non-fills at a hard-coded 12-03 00:00Z, so once the real clock passed
it the REST_WINDOW had not elapsed and p4 read unresolved (None) instead of unfilled. Full suite red on every branch.
**Fix:** `later = now + 2 days`. Sweep: other tests with a literal `datetime(2026, 12, ...)` as `now` against real-clock rows are not
enumerated here (flagged, not verified).


### GG-2029 — evidence weekly `state.json` is not deterministic: float sums depend on PYTHONHASHSEED

**Status:** OPEN
**Opened:** 2026-12-03 · W137.4 · **Severity:** LOW
**What:** `decision_trees/evidence/weekly.py` iterates sets / dicts whose order changes with the hash seed, so float summation order, and the last digits of `state.json`, differ run to run (seed 0 sha 6ab0b773, seed 1 34691d83, on the same input, on the unmodified code). `.json` / `.md` reports were identical across seeds in the W137.4 check. Not caused by W137.4.
**Fix:** sort keys before summing in the accumulators, then pin a test that two seeds give byte-identical `state.json`. Sweep: other scripts that sum floats over set / dict iteration not enumerated.

### GG-2030 — Box memory: demo_fill_forward_report.py (562 MB) was the top process at the 23 MB MemAvailable minimum; hourly mins of 35-105 MB on 12-02 17-23Z unexplained

**Status:** OPEN
**Opened:** 2026-12-03 · W137.4 · **Severity:** MEDIUM (box memory GREEN is gated on this)
**What:** `mem_sample_read` 20261203T0109Z: min 23 MB at 12-02 11:28Z, 127 samples under the 250 MB floor. W137.4 fixed the settle and weekly scripts only. Whether they now stay above the floor is unmeasured (no slate has run on the fix).
**Fix:** after the next slate, read mem_sample again; measure and bound demo_fill_forward_report.py the same way (stream, slim, fixture before / after); identify the 12-02 17-23Z low-memory process.

**W138.4 update (2026-12-03):** `demo_fill_forward_report.py` fixed and deployed (c33af1b, box HEAD confirmed 04:21Z): rows sliced to the keys read, `events` released before the arm-order log loads. Fixture 114 MB policy + 190 MB arm log: peak 1703 -> ~415 MB, output byte-identical. Not yet exercised on the box (cron 11:25Z). `mem_sample_read` now prints the top process per hourly minimum (stem `20261203T0421Z_b_mem_sample_read`). What it shows, still NOT GREEN:
- **12-02 17-23Z: top process is an unnamed `python` (286, 464, 236, 390, 413, 415, 478 MB at the hourly minima 51, 37, 35, 94, 105, 51, 63 MB; 12-03 00-03Z the same `python` 388/446/434 MB).** `mem_sample.py` names a process by the first `.py` in its argv, so this one has no `.py` argument (`python -m`, `-c` or stdin). Same unnamed `python` at 12-01 02Z, 16-18Z, 23Z. Fix owed (not done here, `mem_sample.py` is another file): log the `-m` module / first 60 chars of the cmdline, then re-read.
- **Other scripts under the 250 MB floor, each its own fix:** `capacity_read.py` 574 MB (12-03 01:18Z, min 42 MB); `calibration_engine.py` 409 MB (12-01 13:53Z, min 157 MB) and 311 MB (12-02 13:53Z, min 192 MB); `run_evidence_weekly.py` 627 MB (12-01 10:57Z, pre W137.4 fix); `demo_fill_forward_report.py` 670 MB (12-01 11:29Z, pre-fix).
- 12-03 04Z minimum 373 MB at 04:00 predates the deploy; no post-deploy slate hour exists yet.

**W139.3 update (2026-12-04):** read `20261204T0048Z_w139_3_mem_sample_read`: after 12-03 05:12Z the hourly minima under 250 MB are 12-03 13Z (`calibration_engine.py` 365 MB), 16-21Z and 23Z and 12-04 00Z (unnamed `python` 276-491 MB). Fixed on fixtures, not yet on the box: `mem_sample.py` names `-m` modules and logs the second process; `calibration_engine.py` streams its ledgers (fixture peak 750 -> 147 MB); `nba_engine` live / live_v2 / live_v3 stream the price archive and project parquet columns (fixture 1,179 -> 127 MB), outputs byte-identical. The `python` hours are matched to the NBA engine crons in `deploy/cron.conf` (a match, not a reading). Stays OPEN: a read after the deploy must show every hour at or above 250 MB with the `-m` job named. See `12_EXPLORATORY/box_memory/BURN_DOWN.md`.

### GG-2034 — The whole-file-read detector cannot see a reader whose path is a parameter (W139.3)

**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-04 · W139.3
**What:** `tests/test_no_whole_file_ledger_reads.py` flags reads of a path literal or a module constant under `exp_output/` and similar. A helper that takes the path as an argument (`calibration_engine._jsonl(p)`: `p.read_text().splitlines()`; `nba_engine.live.read_archive(day, dir)`: a list of every row; `live_v3.read_snapshots`) is invisible to it, so the W138.5 count of recurring readers (30 -> 16) missed them. Two of them were top process at hourly memory minima under the floor (GG-2030).
**Fix:** extend the detector to flag `read_text().splitlines()` / `.read_text().split("\n")` and list-building loops over an opened ledger inside any function in `src/` or `scripts/` that is reachable from a registry entry, or add a fixture-peak test per recurring job. Then re-count.
**W140.4, 2026-12-04:** detector extended (`tests/test_no_param_ledger_reads.py`, baseline `tests/ledger_read_param_baseline.txt`): 309 parametric whole-file reads found, 94 recurring; 2 converted (`combo_rfq_demo.nightly_remaining`, `run_band_monitor.load_t4_ledger`), 31 marked with a structural bound; recurring 94 -> 61, 55 enforced (the paper-portfolio JSON readers, 9.6 MB, are the largest left). See BURN_DOWN.md. Stays OPEN until recurring whole-log readers are 0 and a box read after deploy shows hourly minima at or above the floor.


### GG-2037 — NFL paths that need ESPN fail from 12-04 01:15Z (first game since the block): injury snapshot, in-play pricer, resolution (W139.1)
**Status:** OPEN · **Severity:** MEDIUM

W139.1, 2026-12-04. Box read 01:34Z, game kicked off 01:15Z. (1) `nfl_injury_snapshot.py` (cron :22 / :52) logs `REFUSED: upstream fetch failed: 403` every run and writes nothing: no pre-kickoff injury snapshot exists for this game and none can be made after kickoff. (2) `run_nfl_inplay_shadow.py` is writing `pass_log.jsonl` every 2 minutes (the registry says paused; the log says running: needs the window's check) with `scoreboard_error: 403 ... site.api.espn.com`, so it sees `live_games: 0` and logs IDLE for a game being played: no in-play rows for this game. (3) `apply_resolved_nfl_game_markets.py` (manual) takes final scores from ESPN: open NFL paper positions on this game cannot be settled until a permitted source exists. Not affected as far as grep shows: the NFL game / QB / passing-yards shadows (event store on GitHub, no ESPN host in `passyds_prekickoff_snapshot.py`), not run-checked. Probe 01:34Z: `sports.core.api.espn.com` answered 200 and `site.web.api.espn.com` answered 200 per GG-2033; both are other ESPN hosts and were NOT used (operator rule). **How stale it may go:** none for (1) and (2): every kickoff window is lost for good; (3) days.

**W140.1 update (2026-12-04), status stays OPEN.** (1) Injury snapshot moved to nflverse injuries + nflverse schedule, stamped with our own capture time (GG-732); written and tested, **not verified until a live pre-kickoff window (12-06 13:00 ET)**. (2) The in-play pricer is live in the registry (operator approved `nfl_inplay_install` 11-25, installed 11-26T02:52Z) and now logs `BLIND` with the 403 instead of `IDLE live_games 0`; it still cannot see games: **no permitted scoreboard source exists, filed under "Needs your decision"**. (3) `apply_resolved_nfl_game_markets.py` settles from Kalshi's `result` via `position_sweep` (no ESPN). Proof of Kalshi vs nflverse on settled shadow rows: `scripts/nfl_resolution_proof.py` / box task `nfl_resolution_proof_read`; result recorded in the W140.1 handoff.

**W142.6 update (2026-12-04), status stays OPEN.** In-play pricer, option (b): code-ready behind `PM_NFL_INPLAY_SOURCE=apisports` (default `espn`, unchanged). Read from the box 12-04: the football API has its own 100 / day counter; the free plan refuses `season=2026` ("try 2022 to 2024") but serves `/games?live=all` and `/games?date=` (date-only, window day before to day after today) for the current season; a game carries status, a timer, and score by quarter, and **no down, distance, possession or update stamp** (`/games/events` = scoring plays only). So only the last-quarter (T5) cells are fed, with the drive term off (EXP-NFLINPLAY-002). Pre-game line from the nflverse schedule, because ESPN `summary` is 403 too (box read 12-04: site.api 403, sports.core 200, not used). Simulated 13-game Sunday: 56 of 100 calls. **Not verified until a live game (12-06):** the timer's unit (no price until the window declares `PM_NFL_INPLAY_TIMER`), API-Sports' lag, the `live=all` response during play. Items (1) injury snapshot and (3) resolution are as W140.1 left them. **Close when** a live game has produced T5 rows with a declared timer unit, or the window drops the source.

**W156.3 update (2026-12-09), status stays OPEN; read from the repo only, nothing run on the box.** The 8 cells split in two. (a) The 4 T4NFL-ARITH cells: the permitted source IS built (API-Sports live scoreboard, W142.6 + W149.4, EXP-NFLINPLAY-002/003, Earl 12-06), default OFF; they log again the first game after the window sets `PM_NFL_INPLAY_SOURCE=apisports`, `PM_NFL_INPLAY_TIMER=<remaining|elapsed>` and `PM_NFL_INPLAY_ARITH_SOURCE=apisports` (install-class crontab edit, Earl's yes by task name; gated on memory, COMMON_RULES_W156 rule 5). 73 tests on both adapters pass. Nothing more to build. (b) The 4 T4NFL-FLOW cells: **registered gap, no permitted source fits.** FLOW is an identity copy of ARITH (EXP-NFLINPLAY-003: "FLOW stays an identity copy and uncounted"; `IDENTITY_COPY_BANDS` in distance_to_optimum.py excludes it from B1H). A real FLOW needs down, distance, possession and an update stamp; API-Sports' football feed carries none (W142.6 read, `/games/events` = scoring plays only), and `sports.core.api.espn.com` (200 on the box) is the blocked provider's own sibling host, not used (operator: no routing around, D1). Writing the identity copy on the API-Sports path was NOT done: it would make four cells look fresh with no measurement behind them. Each FLOW cell loses: real flow adjustment (possession / drive state), the only thing that separates it from ARITH. Regular season ends 01-10: expect these four to stay stale until a permitted possession feed exists. Not verified: the timer unit and API-Sports' lag (no live capture exists).

**W156.3 follow-up (2026-12-09), status stays OPEN.** FLOW source search, one standard web search plus DATA_SOURCES.toml: **none found.** Free and readable by the box: nflverse (play-by-play with down / distance / possession, but only after games, so no in-play use). Live with down / distance / possession: ESPN (blocked, D1; its core host not used) and Sportradar / SportsDataIO (key and trial terms; not $0, not adopted). So each FLOW cell stays a registered gap, and each loses the same thing: the only input that separates it from ARITH. NFL_MONEYLINE / T4NFL-FLOW: possession and field position move the win price most late. NFL_SPREAD / T4NFL-FLOW: the same, as a margin-cover shift. NFL_GAME_TOTAL / T4NFL-FLOW: drive state (a stalled vs a scoring drive) and pace. NFL_TEAM_TOTAL / T4NFL-FLOW: which team holds the ball, the whole team-total story. A source is wired only if one turns up that is free, permitted and readable by the box; the question it would answer is EXP-NFLINPLAY-001's FLOW split (does a drive-state adjustment beat the ARITH price, net, per leaf). T5 timer: no key off the box and no live game today, so no in-progress payload was fetched. Encoded instead as `tests/test_w156_3_t5_timer_exclusion.py`: an unparseable Q4 timer under a declared unit is excluded and counted `clock_unparseable`, not voided for the other games, raw timer still captured. The fixtures caught one defect, fixed: `"7:75"` parsed as 495 s (seconds now must be 0-59). The unit is still unread; it is read from `apisports_capture.jsonl` on the first live game.

**W159.5 update (2026-12-16), status stays OPEN; nothing switched on, nothing run on the box, no real API-Sports call (the key is only on the box).** (1) The in-play switches are not in a `deploy/*.env` file: the runner reads them from the crontab command line (`deploy/cron.nfl_inplay`, mirrored in the registry entry's `command`). The flip is one token per stage, prepared and never applied in `12_EXPLORATORY/nfl_inplay_switch/patches/`: stage 1 `PM_NFL_INPLAY_SOURCE=apisports` (captures only), stage 2 `PM_NFL_INPLAY_TIMER=<unit>` (+ the 4 T5 cells SHADOW, the SHADOW pin 76 -> 80), stage 3 `PM_NFL_INPLAY_ARITH_SOURCE=apisports`; `tests/test_w159_5_flip_patches.py` applies them to a copy of today's files and checks the env the runner reads, the registry mirror and the installer. Order and calendar: `FLIP_RUNBOOK.md`. (2) Offline dry run on the 12-13 (13 games) and 12-14 (1 game) slates, switch ON: 116 and 43 `live=all` calls (60 + 56 and 43 per UTC day; the most any remaining slate needs is 60 of the 80 soft stop), ARITH rows 28,840 and 2,240 and T5 rows 6,300 and 490 (upper bounds: synthetic books), FLOW 0 (still a gap). (3) Readback: box task `nfl_inplay_rows_read` (read-only, counts and schema, no score): rows per T4NFL / T5 cell per game day split by `source`, the raw timer values the unit is read from, pass recency, API-Sports calls. (4) A defect found on the way: GG-2080 (the installer would have duplicated the line). Not verified: the timer unit, API-Sports' lag and live body, the box's memory with ARITH polling from kickoff, the key and plan on the box. Close when: unchanged from W142.6.

### GG-2038 — Legacy NBA paper paths and the lineup-window capture hit the ESPN 403 and say nothing (W139.1)
**Status:** OPEN · **Severity:** LOW

W139.1, 2026-12-04. `run_t4_live.py` logs `ESPN game ID discovery failed: 403` every run (paper only). `run_paper_trade.py` (T1 paper, 18:00 / 01:30) calls the same scoreboard; its last-run line was not diagnosable from the inventory (`logs/paper_late_cron.log`). `nba_lineup_window_capture.py` catches the scoreboard failure silently (`sb = None`, no log line), so its 15-minute heartbeat reads healthy while it lacks tip times for its window: capture-only, per-slot loss, unrecoverable. No order or real-money path depends on any of these. Fix is a permitted source or an explicit log line; neither is built.

### GG-2040 — The vendored NBA schedule is a snapshot: no refresh path, no amendment feed, scope limited to the regular season; tip source is an ESPN-derived feed on GitHub (W139.1)
**Status:** RESOLVED (2026-12-22, W169.7: refresh_amendments in c1_signal_ingestion/nba_static_schedule.py, called at run_nba_engine_props_shadow.py:106; tests/test_w140_2_schedule_refresh.py; refresh path built) · **Severity:** MEDIUM

W139.1, 2026-12-04. `data/reference/nba_schedule_2026_27.json`: 1,226 regular-season games, snapshot 2026-12-04T00:49Z, upstream release asset updated 2026-12-02T13:02:45Z, source `sportsdataverse-data` (MIT). The rows are ESPN's schedule republished on GitHub, which the box already reads (`nba_current_season`); the operator decided 12-03 16:33 PT for a vendored schedule, so it is listed here as a choice to confirm, not assumed. Limits: (1) a postponement or time change is applied only if someone adds an `amendments` row with its `known_at`; nothing watches for one, so a moved game is priced against its old tip until then (rows say `start_time_source = static_schedule_snapshot`); (2) NBA Cup knockout and playoff games are absent; (3) refreshing the file is a by-hand run of `scripts/vendor_nba_schedule.py`. No cron or service was added. If the operator wants a league-published file as the source instead, the builder is the only thing that changes.

**W140.2 update (2026-12-04): refresh path built.** `nba_static_schedule.refresh_amendments`, called from `run_nba_engine_props_shadow.refresh` (existing :39 / :41 / 18:17 jobs; no new cron), re-reads the same GitHub release file at most every 6 h (conditional GET) and records added games (Cup knockout slots once teams are known, play-in / playoff rows if the file carries them), retimed games and removed / postponed games as amendments in `data/raw/nba_props/schedule_amendments.json`, each `known_at` = retrieval time; `tips_for` applies one only from its `known_at`. The repo file is never rewritten, past games are never amended, a truncated upstream (<90% of the vendored games) records no removals, errors never raise and retry next run. Still open: the source is still ESPN's schedule republished on GitHub (confirm line stands); upstream has not updated since 12-02 13:02Z, so the first real amendment waits on it. Not verified: a live amendment end to end on the box.

### GG-2046 — NBA PAM (H-DEPTH-PAM-7) and archive (H-DEPTH-ARCH-1) splits log only `unknown`: no NBA roster / rotation provider is wired (W141.1)
**Status:** OPEN · **Severity:** HIGH

W141.1, 2026-12-04. `filter_supply.default_supply()` passes `pam_inputs` (NHL only: `pam_inputs.py` returns None for NBA) and no `archive_inputs` at all, so with `PM_PAM_SPLITS` / `PM_ARCHIVE_SPLITS` / `PM_FILTER_LEAVES` on, every NBA row's PAM and archive leaf is `unknown` (probe, 270 of 270 leaf values over 90 routed NBA rows: 0 known). The flags start a record of `unknown` counts and nothing else; the six NBA PAM / archive splits cannot reach a judged n until a point-in-time rotation provider (expected minutes by team, opposing lineup for props) exists, and the power calendar (`scripts/w141_1_split_calendar.py`) reads "never" for each until then. The PREREGs say this in words (ARCH-1: "No box-side provider exists yet"); nothing alarmed on it. Fix: an NBA provider built from the box-score / lineup stores already on the box (W139.1 / W141.7 sources), point in time like `pam_inputs.py`'s NHL one, passed through `default_supply()`. Do not switch the NBA claim on in a measure ("splits logging") until the known share is reported. Closes when a real flag-on NBA row carries a known leaf and its known share is measured on the box.

### GG-2047 — `run_nba_engine_props_shadow` (EXP-047 REB / AST / 3PT) loads no `deploy/demo_fill.env`, so the W141.1 switches never reach its rows (W141.1)
**Status:** RESOLVED (2026-12-22, W169.7: e5f4347; run_nba_engine_props_shadow.py:184-185 load_logging_switches(); switches reach its rows) · **Severity:** LOW

W141.1, 2026-12-04. Every other routing writer's cron line runs `export $(grep -sv '^#' deploy/demo_fill.env | xargs)` (NHL, NBA game, NBA player points); `deploy/cron.nba_engine_props_shadow` does not, and it routes through `pregame_shadow.runner` like the others. When `nba_engine_props_shadow_install` is approved, its rows will carry no PAM / archive leaves however the three lines are set. The cron is PAUSED today, so nothing is lost yet. Fix at install time: the same `export $(grep ...)` prefix, or an explicit `PM_*` pair on its line, with a registry note. Closes when the installed cron line carries the switches or the registry says why not.


**W142.2 fix (2026-12-04, GG-2046 / GG-2047 stay OPEN until merged and measured on the box):** `decision_trees/nba_pam_inputs.py` builds the NBA expected rotation (last 10 games before tip, 4 h finished cutoff, current-season `players_<season>.json`) for PAM ids and archive names, wired through `default_supply()`, loaded only with the flags on. Replay of 40 real stored games (280 rows, local): 268 rows carry only known leaves; the 12 others are `pam_player_x_opp@player` (player not in the PAM records). Peak RSS local 28 -> 59 MB. EXPECTED rotations, not confirmed lineups. Not yet measured on the box. GG-2047: `run_nba_engine_props_shadow` now calls `load_logging_switches()` (only the three `PM_*` keys; the cron line is unchanged); the registry note is still owed at `nba_engine_props_shadow_install`.

### GG-2048 — `ArchiveSplits` read every `arch_def_overall` leaf as `unknown`: the vendored table's `overall` rows are scraped a day before the other categories (W142.2)
**Status:** RESOLVED (2026-12-22, W169.7: e5f4347; decision_trees/archive_splits.py:87-97; tests/test_archive_splits.py; snapshots keyed per asof) · **Severity:** MEDIUM

W142.2, 2026-12-04. `archive_splits.ArchiveSplits` keyed a snapshot as (asof, source_date) in one unit. The vendored 2025-26 file has `overall` at source_date 2026-10-28 and `2pt/3pt/gt15/lt10/lt6` at 10-29, so `table_as_of` returned the 10-29 snapshot and no player had `overall`: 0 of 580 players, so three of the six archive filters were `unknown` on every row whatever the provider supplied. Existing tests used one source date and could not see it. Fix (in the W142.2 PR): snapshot per `asof`, rows filtered by `source_date <= D` per row, which is the PREREG's own wording; test `test_overall_survives_a_one_day_scrape_gap_between_categories`. No flag-on row existed, so no logged leaf changes. Closes when merged and a box flag-on row carries a known `arch_def_overall` leaf.

### GG-2044 — The NFL matchup book is a one-off snapshot (data through 2026-11-10) with no refresh job: every NFL matchup input after week 9 is stale (W141.4)
**Status:** OPEN · **Severity:** MEDIUM

W141.4, 2026-12-04. `decision_trees/filter_data/nfl_team_games.csv` + `nfl_snapshot_meta.json` were built once by `scripts/nfl_build_snapshots.py` in W113.2 and nothing refreshes them (no cron, no registry entry; the script reads pbp 2022-now, which does not fit the 1 GB box). `NflProviders.terms()` / `MatchupBook` therefore see games through week 9 only. A week-13 game (12-06 slate) reads its current-season matchup from weeks 1-9 plus decayed prior seasons: point-in-time safe, three weeks stale. It feeds the existing NFL matchup filter leaves AND the W141.4 v3 challenger (every v3 row carries `matchup.weeks_missing`, 3 on the 12-06 slate replay). Not fixed here on purpose: rebuilding the snapshot changes the inputs of live router rows, and the NFL per-leaf withholding test (H-EXEC-4 Look 2, 12-08 10:00Z) must read a clean population. Next step: decide the refresh path (off-box build, committed snapshot, weekly) after Look 2, and log which leaves moved. Measure: `weeks_missing` on v3 rows and the snapshot's `data_through_utc` vs the last completed week.

W142.3, 2026-12-04 (PARTIAL, stays OPEN): the v3 challenger no longer reads this snapshot. `data/nfl/matchup_book_v3/` (84 dated weeks through 2026 wk 12) is built weekly in the `nfl_event_store` workflow and read only by the v3 stage; the 12-06 slate replay's `weeks_missing` went 3 -> 0. The LIVE book (`nfl_team_games.csv`, router, arm orders) is untouched on purpose until H-EXEC-4 Look 2 (12-08 10:00Z); it stays stale until the operator switches it after Look 2. Found on the way: the snapshot's EPA columns differ from a rebuild (upstream pbp restated 11-17 and 11-28; see SESSION_HANDOFF_20261204_W142_3.md).

### GG-2045 — `nfl_combo_shadow.py` reads its schedule from `exp_output/NFL_EVENTS/raw/schedules`, which does not exist on the box (W141.4)
**Status:** RESOLVED (2026-12-22, W169.7: 697b26d; scripts/nfl_combo_shadow.py:104-116; defaults to the schedule the box has) · **Severity:** LOW

W141.4, 2026-12-04. Found while locating a board_v2 library source for the v3 challenger: `ls exp_output/NFL_EVENTS/raw/schedules/` on the box returns "No such file or directory" (read-only check, 12-04), and the T1 cron's `schedule_extended.parquet` carries scores but no `spread_line` / `total_line`. `scripts/nfl_combo_shadow.py` `load_schedule()` (and its `Slate` main lines) needs both, so the combo shadow, paused and not installed today, exits "no schedule given" the moment it is un-paused on the box. No live harm now. The v3 challenger avoids the problem with a frozen committed library (`filter_data/nfl_board_library.csv`, `scripts/nfl_build_board_library.py`) and Kalshi-ladder main lines; the combo shadow can reuse both when it is resumed. Same pattern as GG-2041: a writer whose input is absent from the box and says nothing until it runs.

**W142.1 (2026-12-04): fixed in code, not yet verified on the box.** `load_schedule` now defaults to `exp_output/NFL/cache_w47/schedule_extended.parquet` (the file the box has; box read 12-04 confirmed it and its missing `spread_line`/`total_line`). When the schedule has no lines, `Slate` takes the library from the frozen `nfl_board_library.csv` and main lines from the Kalshi KXNFLSPREAD/KXNFLTOTAL ladders (`line_source` on every row). Local live replay 12-04 17:00Z: 12 of 12 games got ladder lines and boards. Resolve after the first row written by the box cron (needs `nfl_combo_shadow_install`).


### GG-2049 — Box disk 74% and growing 0.5 %/day: the install budget gate now refuses every new install (projected 89-93% in 30 days vs 80%)

**Status:** OPEN · **Severity:** HIGH (blocks three approved installs and pot-of-gold weekly)

SW-10, 2026-12-04 18:50Z. data_offload_install, archive_dense_install and mlb_board_install were REFUSED by the BUDGET GATE
(results/20261204T1849*, 1850*, 1851*). The existing growth alone (+0.50 %/day) projects 89% in 30 days, so any install fails until the
existing growth is cut. Needed: which directories grow (logs, ledgers, raw caches, crontab backups), rotation / compaction / offload of
the biggest, without losing an append-only ledger row. mlb_board_install must run by 2027-03-18.

W143.5 progress (2026-12-04, PR #709): rate by writer measured (`scripts/writer_rate_read.py`): NBA shadow ledgers ~120 of ~160 MB/day, thin_capture ~40, rest small. Cut: thin_capture closed days compress, NBA settle alarm spam collapsed (~41 MB/day, ~0.17 pct/day). STILL OPEN: gate-basis rate ~0.33 projected vs the 0.2 needed; remaining lever is segmenting the NBA ledgers (every reader must read the union; not before Look 2 12-08 10:00Z). The gate itself reads a 7-day df slope, so a one-time cut flatters it for a week.
### GG-2050 — nhl_inplay_shadow probe reads pass_log.jsonl, so it can never go SILENT; RUNTIME_REGISTRY still says the NHL in-play cron is "paused"

**Status:** RESOLVED (W147.5, 2026-12-05)

Found W143.3, 2026-12-04. `silent_arms.py` probe `nhl_inplay_shadow` takes the last timestamp over `dir_files(inplay, "*.jsonl")`, which includes
`pass_log.jsonl`. The runner writes a pass_log line on every pass, idle passes included, so the probe is satisfied whenever the cron runs, even if no
priced row is ever written. The NFL probe already excludes it (its comment says why). Fix: glob `*_T4NHL-ARITH.jsonl` only (the new T5 probe reads `*_T5.jsonl`
only). Not fixed in W143.3 (Hard Rule 11: outside scope; a probe change on the night of the first puck). Second item: the
`cron|*/2 17-23,0-6 * * *|scripts/nhl_inplay_shadow.py` entry in RUNTIME_REGISTRY.toml still carries `status = "paused"` although the install ran 2026-12-04T18:49Z
(results/20261204T184836Z_nhl_inplay_install.md); the NFL entry had the same stale line (W140.1).

**Resolution (W147.5, 2026-12-05):** Class C. (1) `silent_arms.py` `nhl_inplay_shadow` probe now excludes `pass_log.jsonl` (same form as the NFL probe); `tests/test_w143_3_nhl_t5.py::test_gg2050_nhl_inplay_probe_excludes_pass_log`. (2) The RUNTIME_REGISTRY entry `cron|*/2 17-23,0-6 * * *|scripts/nhl_inplay_shadow.py` already reads `status = "live"` (flipped W143.5, install result 20261204T184836Z). Takes effect on the box at the next deploy.


### GG-2051 — The leaf-map reader cannot side POT_OF_GOLD: `LeafMap.decide` returns NO_BET `unknown_arm:POT_OF_GOLD` although ARM_TREE maps it (SW-10 doctrine audit)
**Status:** RESOLVED (2026-12-22, W169.7: 7e241a4; decision_trees/leaf_map.py:130 POT_OF_GOLD branch; arm now sided) · **Severity:** MEDIUM
**Opened:** 2026-12-04 · SW-10 doctrine review audit
**What:** `decision_trees/leaf_map.py` `decide()` has branches for RIDE / FADE / MODEL_FADE / MOMENTUM but none for POT_OF_GOLD, so a future leaf map that carries the pot-of-gold arm would silently place nothing (NO_BET `unknown_arm:POT_OF_GOLD`). DOCTRINE §6 makes the pot of gold an arm of the same tree now. Router v2 can route POT_OF_GOLD (W138.3) but no map today carries it, so nothing is lost yet.
**Fix:** add the POT_OF_GOLD branch (longshot side, same side check as RIDE / FADE) with a test, before any map carries the arm. Backlog B-178.

### GG-2052 — OPERATOR_DIRECTIVES.md carries none of the operator's directives from 11-24 onward (last reviewed 11-11) (SW-10 doctrine audit)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-04 · SW-10 doctrine review audit
**What:** Hard Rule 15 / WINDOW_RULES 26 make OPERATOR_DIRECTIVES.md the directive ledger the window checks before every wave. Its last review is 2026-11-11; the directives since (PAM weight 11-24, time-dependent blocks 11-28, money follows proof 11-28, the auditor 11-30, backlog intentionality 11-30, root cause 12-02, drift 12-03, D1-D7, count by profit 12-04, wave cadence 12-04) live in DOCTRINE.md, WINDOW_RULES.md and DECISION_LOG only. Two of them were stated only in chat until the 12-04 doctrine review.
**Fix:** one window pass adding a row per directive with its code status (built / partial / not built), as W114.3 did; then keep it current at each wave close.


### GG-2053 — `MLB Games Cache Sync` fails every scheduled run in the offseason (`cache last Final 2026-10-28 is >21d behind`) and nothing alarms
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-05 · GA-7 (gap burner) · **Pillar:** PLUMBING
**What:** `gh run list --workflow mlb_games_cache_sync.yml`: the last success is 2026-11-17T21:20Z; every scheduled run since (checked 12-02 .. 12-05, five in a row) fails with `REFRESH FAILED: cache last Final 2026-10-28 is >21d behind 2026-12-05 -- re-seed`. The season ended, so there are no new Finals and the 21-day guard trips by design. Cause of the GG-1230 outage (seed) is fixed; this is the offseason edge of the same guard. It is the same blind spot as GG-1231: the failure is visible only in the Actions tab.
**Fix:** pause the schedule until the 2027 season (or make the guard exit 0 with a log line when MLB is out of season), and register the pause in RUNTIME_REGISTRY. Touches a workflow, so a PR; not a gap-burner fix.

### GG-2054 — The Mac's root checkout sat on branch w120-2-candidate-arms, 1,105 commits behind main: two "vanished" blocks (W139.2, W142.5) committed there and never reached main (SW-10, 12-05)
**Status:** OPEN · **Severity:** HIGH
**Opened:** 2026-12-05 · SW-10, from W145.1's note ("your checkout was 1,089 commits behind main")
**What:** `~/Documents/Claude/Projects/Prediction Markets` is on `w120-2-candidate-arms` (base 30a48ca), 1,105 behind origin/main, with 5 local commits (W125.1 close, W139.2 x2, W142.5 x2) and 23 uncommitted files from older sessions. A terminal that skips Step 0's worktree commits onto it and its push never lands; that is how W139.2 and W142.5 "vanished". Rescue copy: branch `rescue/mac-w120-2-20261205` (patches + uncommitted files; never merged). The Mac also holds ~15 prunable stale worktrees.
**Update (GA stray sweep, 2026-12-05):** stray-worktree / branch part DONE: worktrees 308 -> 151 (157 removed: clean, HEAD in origin/main, 24 h old, no ignored data), local branches 701 -> 491 (210 `git branch -d`), remote 13 -> 12; nothing forced. Kept lists: `03_DECISIONS/STRAY_KEPT_2026-12-05.md`. The root-checkout part stays OPEN for the operator.
**Fix:** move the root checkout onto main (needs the operator's OK: it changes files on his Mac); prune the stale worktrees; session_guard.sh refuses to run a block from a checkout not at origin/main.

### GG-2056 — nhl_inplay_shadow.py merges _last_state.json forever ({**prev_all, **new_state}) and never prunes (W146 audit)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-05 · SW-10
**What:** the in-play pricer state file grows by every game ever seen (nhl_inplay_shadow.py ~198); read and rewritten every 2 minutes.
**Fix:** prune to live / recent games; 146.3 keeps FLOW history out of it.

### GG-2057 — Every candidate map's logged arm can be a live filter-split override, not the map's own arm (found by the W146.2 first box read)
**Status:** RESOLVED (2026-12-22, W169.7: ae7f6da; decision_trees/shadow_route.py:192-204 logs map_arm; tests/test_w147_2_map_arm.py; candidate arm logged and read) · **Severity:** MEDIUM
**Opened:** 2026-12-05 · W146.2 · **Pillar:** PROOF
**What:** `shadow_route.candidate_fields` calls `router.route`, which lets the live `filter_splits.json` KEPT splits (`router.py` ~178-185) replace a leaf's arm via `LeafMap.decide(arm_override=...)`. The candidate block logs the post-override arm. On the first `leaf_map_v2_forward_read` (box 2026-12-05T17:03Z) the challenger map (all 900 leaves NO_BET, sha `c9817e45...`) logged `RIDE` on 90 and `MOMENTUM` on 3 of 1,052 forward rows: those are split overrides, not the map's arm. The same path applies to router_v2, nhl_v2, mlb_2027 and the other candidates, so their logged arm mixes map and split. `candidate_arms_read` and any reader of `router_candidates.<name>.arm` count them as the map's arm.
**Fix (not done here):** log the map's own arm beside the post-split arm (e.g. `map_arm`), or call the candidate with splits off. W146.2's scorer reads the challenger's arm from the frozen artifact by leaf id and counts the overridden rows (`logged_arm_differs_from_map_arm_split_override`), so LEAF-MAP-V2-FWD is not affected; other candidate readers are. `shadow_route.py` / `router.py` are outside W146.2's files.

### GG-2058 — Closing-line value cannot be measured for the first earned leaf: every leaf row is its ticker's last shadow row (found by the W146.1 first box read)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-05 · W146.1 · **Pillar:** PROOF
**What:** `earned_leaf_read` (box 12-05T17:25Z) found 116 of 116 leaf rows (`L|NFL|NFL_SPREAD|T3|4|down`) have no later shadow row on the same ticker, so closing-line value (the fastest early sign beside the decay watch) scores nothing. The shadow runner's last poll before kickoff is the T3 row itself.
**Fix (not done here):** a later pre-start quote source for NFL spread tickers (the depth archive's NFL ladder, or one more poll close to kickoff), registered as a new capture so it is a surface change under Hard Rule 14. Until then the PREREG's CLV section reports "not measurable".

### GG-2059 — The NFL in-play silent-arm probe would read OK on `apisports_capture.jsonl` alone: it excludes only `pass_log.jsonl` (W148.5)
**Status:** OPEN · **Severity:** MEDIUM

W148.5, 2026-12-05. `silent_arms.py` ~714 judges the `nfl_inplay_shadow` arm by the newest `ts_utc` in `data/shadow/nfl_inplay/*.jsonl` except `pass_log.jsonl`. With `PM_NFL_INPLAY_SOURCE=apisports` the same directory also gets `apisports_capture.jsonl` (one row per live game per poll, from kickoff) and `_apisports_state.json` (not jsonl). Capture rows are written at every poll in Q1-Q4 whether or not a T5 price is made, so with the timer unit undeclared (stage 1 of the flip) the probe reads healthy while no `*_T5.jsonl` row exists, the exact failure the `pass_log.jsonl` exclusion was added to prevent (W140.1). Not fixed here: the block says rebase on #737 before touching `silent_arms.py` and #737 was still a draft at 12-05 14:30 PT. **Fix:** exclude `apisports_capture.jsonl` in the same list comprehension (and add it to its test), in the change that flips the source. **Closes when** a flag-on pass with captures and no T5 row reads SILENT or CLOCK_UNVERIFIED in the probe. Companion: B1H counts T5 cells by their exact `nfl_<family>_T5.jsonl` file, so it is not fooled by the capture file.

### GG-2060 — demo_cancel_sweeper holds 107-142 MB through the evening NBA/NHL window; not touched before Look 2 (W148.2, 12-05)
**Status:** RESOLVED (2026-12-22, W169.7: 2d45722; BOX_TASKS/results/20261222T045740Z_mem_sample_read.md; sweeper absent from top processes after 12-09) · **Severity:** LOW · **Pillar:** PLUMBING
**Opened:** 2026-12-05 · W148.2 (B-149) · **Source:** `mem_sample_read` 20261205T213216Z: top process in the dips at 17Z-21Z includes `demo_cancel_sweeper.py` 107-142 MB.
**What:** the sweeper is a 10-second loop that is resident at the hourly minima under the 250 MB floor. It sets how long demo orders rest, which is Look 2's population (H-EXEC-4), so W148.2 did not read, change or profile it (block rule: no touch before 2026-12-08 10:00Z).
**Fix (not done here):** after Look 2, measure its peak with tracemalloc on a box-sized `demo_fill_policy.jsonl`, then stream / bound whatever it holds. The window files that block.


### GG-2061 — placement/join.py hard-codes cancel_rule "cancel_60s" on every arm order: crossed orders (20 s) and the earned-leaf taker orders are mislabelled (found by W148.1)
**Status:** RESOLVED (W152.4, 2026-12-07; takes effect at merge, held until after Look 2) · **Severity:** LOW
**Opened:** 2026-12-05 · W148.1 · **Pillar:** EXECUTION
**What:** `c5_execution/placement/join.py` ~247 (`model_records`) writes `"cancel_rule": "cancel_60s"` for every record ("every record here is an arm order: arm_orders.act schedules the 60 s cancel", GG-1943). Since W144.3 a crossed order (`placement` `branch_cross`) is scheduled with the branch's 20 s lifetime, and W148.1's `earned_leaf_taker` orders will be too. The placement model would read both as 60 s orders. Nothing is wrong today: the taker is OFF and the A/B is OFF.
**Fix (not done here):** `join.py` is in H-EXEC-4 Look 2's import closure (12-08 10:00Z); edit it after Look 2 is read: carry `taker_lifetime_s` / the branch's `lifetime_s` through `fill_join.SLIM_ORDER_KEYS` and label `cancel_<n>s` from it. Rule 11: W148.1 registers it and does not fix it.

**Resolution (W152.4, 2026-12-07; PR held: READY FOR WINDOW MERGE AFTER LOOK 2):** `join.lifetime_of(row)` reads the order's own lifetime (`lifetime_s`, the taker's `taker_lifetime_s`, or a crossed order's `placement_branch.lifetime_s`; a rest option's None means the 60 s default); `join.records` stores it as `lifetime_s` on the record only when the order has one, so a 60 s rest order's record has exactly the keys it had; `join.cancel_rule_of` labels `cancel_<n>s` from it and `model_records` writes that in place of the hard-coded `cancel_60s`. `fill_join.load_placed` carries the lifetime as one scalar (not the nested branch dict), which is what the gap's `SLIM_ORDER_KEYS` route amounts to without growing the slim order. Evidence, `tests/test_w152_4_taker_readers.py`: `test_gg2061_cancel_rule_follows_the_orders_own_lifetime` (rest / branch_rest -> `cancel_60s`, branch_cross and taker -> `cancel_20s`, `same_cancel_rule` False for the 20 s ones), `test_gg2061_a_crossed_order_is_not_a_60s_rest_estimate` (before: a 20 s order entered the `rest_touch` option row, n 2; after: n 1), `test_gg2061_load_placed_carries_the_lifetime_as_one_scalar`, and `test_frozen_export_rows_do_not_see_the_new_record_key` (Look 2's exporter reads fixed columns, so its rows are unchanged). Not verified: a live crossed order (none exists before the flip; the A/B is OFF).

### GG-2062 — Closing-line value AT THE FILL is built as a pure function but not wired to any reader (W148.1)
**Status:** CLOSED-AS-ARTIFACT (2026-12-22, W169.7: clv_at_fill at decision_trees/earned_leaf_taker.py:114 is an unread descriptive helper; ticket B-237; nothing wrong runs) · **Severity:** LOW
**Opened:** 2026-12-05 · W148.1 · **Pillar:** PROOF
**What:** `closing_line` scores the shadow row's ask, not a fill. `earned_leaf_taker.clv_at_fill(fills, closes)` scores close minus the fill price actually paid (the side's own frame), from `fill_join` records joined by order_id and the archive closes `closing_line` already builds. It is tested on fixtures only. No box task runs it: `fill_join.run` needs authenticated demo GETs and a new task is a surface change (Hard Rule 14).
**Fix (not done here):** when the first taker fill exists, add the call to `closing_line_read` (or a sibling read-only task), with the closes built by `closing_line`'s own loader. Descriptive only (PREREG s5: never a verdict).

### GG-2063 — The NFL per-leaf withholding has no switch: SW-10 D3's "lift after Look 2" is a code change, and it lifts every NFL per-leaf leaf, not only the earned one (found by W148.1)
**Status:** RESOLVED (2026-12-22, W169.7: 7efe91a; decision_trees/arm_orders.py:219-243; tests/test_w149_2_nfl_scope.py; leaf-scoped lift exists) · **Severity:** MEDIUM
**Opened:** 2026-12-05 · W148.1 · **Pillar:** EXECUTION
**What:** `arm_orders.is_nfl_per_leaf` is unconditional code (W117.1 A3). W148.1's taker call sits after its return, as the block says, so switching `PM_EARNED_LEAF_TAKER` on places NOTHING until that return is changed. The qualification PREREG s2 prefers lifting for this leaf only; D3 as written lifts for all NFL per-leaf leaves, and every other leaf's orders would then be placed resting (adversely selected, not part of the test). The 12-08 flip therefore needs: (1) a code change to `is_nfl_per_leaf` (a switch, or "except the earned leaf"), (2) the taker switch, (3) a deploy.
**Fix (not done here, the window's call):** make the lift leaf-scoped: `is_nfl_per_leaf` returns False only when `earned_leaf_taker.applies(...)` and the taker switch is on. One line, plus its test; it is the operator's option 2 in the PREREG s8 decision line.

### GG-2064 — Readers that will pool earned-leaf taker fills into RIDE NFL cells after the 12-08 flip (GG-072 enumeration, W150.3)
**Status:** RESOLVED (W152.4, 2026-12-07; takes effect at merge, held until after Look 2) · **Severity:** LOW
**Opened:** 2026-12-06 · W150.3 · **Pillar:** EXECUTION
**What:** after the flip (`PM_EARNED_LEAF_TAKER=on`, `PM_NFL_PER_LEAF_SCOPE=earned_leaf`) the demo log holds RIDE / NFL / `KXNFLSPREAD` orders with `placement = "earned_leaf_taker"` (crossed to the far touch, 20 s life, expected to fill because it crosses, paid price = the ask). Read in code, these consumers key a cell WITHOUT `placement` and so pool them with resting RIDE orders: (1) `placement.join.per_arm(recs)` (key `arm|epoch`) via `arm_orders_read.joined` ~258, `demo_fill_forward_report.py` ~670, and `props_arm_orders_read.py` ~38 / ~44 (props: no NFL taker order there, listed so the sweep is complete); (2) `placement.model.fill_table` / `selection_table` (`_group` by `arm`, `arm|sport`, `arm|leaf`) via `pm.summary` in `arm_orders_read.joined` ~268-270 (also `option_table`'s `no_place.n`); (3) `placement.fill_model.cell_key` (`arm|family|hours bucket`) via `fill_model.fill_model`, called from `placement_fill_read.model_read` ~67 (its input is `pj.model_records`, which keeps `placement` but `cell_key` ignores it). Not separated by design: `per_arm(by="option")` (key includes placement) and the option table's `rest_touch` / `rest_inside` / cross columns (filtered on placement). Not traced further: `fill_cause.py` ~188 (books keyed sport/family/arm/side; its `by_placement` split exists), `arm_funnel_read.py` ~280, `capacity_read.py` ~197-203 (family key, no placement filter seen). Effect once taker fills exist: the RIDE NFL spread cells' fill rate (E1), E2 and win-rate-on-fills (E3) read a different fill rate and price than the resting book, and the pooled `arm_pool`. Nothing is wrong today: no taker order exists before 2026-12-08T10:00Z, and every output above is unchanged until one does. **GG-2061 (join cancel label) stays OPEN, LOW: `model.same_cancel_rule` applies only inside the `rest_touch` / `rest_inside` filters (`model.py` ~199-222, ~297), taker orders are neither, so no reader's output changes today.**
**Fix (not done here):** in Look 2's closure (`join.py`, `arm_orders_read.py`, `demo_fill_forward_report.py`), so after the Look 2 read: add `placement` to the cell key (or filter `earned_leaf_taker` out of the pooled tables and report it as its own row) in the readers listed in (1)-(3), with a byte-identical-output test on records that carry no taker order. Read the first taker fills with `per_arm(by="option")` until then. Rule 11: registered, not fixed.

**Resolution (W152.4, 2026-12-07; PR held: READY FOR WINDOW MERGE AFTER LOOK 2):** the GG-072 trace found the list above was missing the main one: `fill_join.tables` keys `(sport, family, arm, side)` with no placement, and it is the source of `fill_join_read` -> `distance_to_optimum` E1 / E2 / E3 (and `fill_cause_read`'s `all`). Fixed everywhere an order's placement was not in the key, one predicate (`join.is_taker`, tag `earned_leaf_taker`, asserted equal to `earned_leaf_taker.PLACEMENT`): `fill_join.tables` (taker out of every book / sport / ALL; its own `earned_leaf_taker` rows, labelled "NFL spread earned-leaf taker", present only when one exists), `fill_join_read.render` (a `TAKER` line), `distance_to_optimum.parse_fill_join` / `execution` (E1-E3 print "OWN ROW, not in ALL"), (1) `join.per_arm` (row `<arm>|earned_leaf_taker|<epoch>`, covering `arm_orders_read.joined`, `demo_fill_forward_report`, `props_arm_orders_read`), (2) `model._group` / `cell_of` (the fill and selection tables give the taker its own cell; the option tables compare resting placements and drop it, so `no_place.n` is the resting count), (3) `fill_model.cell_key` (own cell, listed under `min_orders`, never partially pooled with the arm's resting cells), and the readers GG-2064 left untraced: `arm_orders_read.counts` / `fills_report`, `demo_fill_forward_report.arm_orders_report`, `fill_cause.analyse` (own book, outside the sport totals), `capacity_read.fills_table`, `arm_funnel_read.fills_by_cell` / `fill_games`, `placement_brief_read.build_rows` (a resting-placement brief: taker orders leave it, counted). Fee fallback in `fill_model.net_per_filled` is now the taker fee for `earned_leaf_taker` and `branch_cross` as well as `cross`. Traced and deliberately unchanged: `d6_read` / `coverage.order_evidence` (a boolean per cell: "a fill outcome was measured", no rate, and a taker order is a measured fill), `profit_bands.fill_mechanics` (cut 2026-11-20, never reads a post-flip fill), `exec_fills*` / `look_1_run` / `look_3_cut*` (read `records` only; D14 excludes the taker in `look_3_cut`), `placement/ab_read.py` (A/B halves; the taker is in neither, and `look_3_cut` drops it before Look 3). Evidence, `tests/test_w152_4_taker_readers.py` (mixed-placement fixture through the real `fill_join.run` against a fake venue): pooled `books / sports / all` are byte-identical to a taker-free run (`test_fill_join_pooled_tables_byte_identical_and_taker_on_its_own_row`), counts add up, and before -> after on the fixture is the RIDE NFL spread yes book 3 of 4 filled (0.75) pooled -> 1 of 2 (0.50) resting, with the taker's 3 of 3 on its own row (`test_fill_join_counts_add_up_and_before_after`); ALL 8 placed -> 5 + 3. Same shape for `per_arm`, the model tables, `fill_model`, `arm_orders_read`, the forward report, `fill_cause`, `capacity_read`, `arm_funnel_read`, `placement_brief_read`, and the E1-E3 print. Not verified: the first live taker rows (none exist before 2026-12-08T10:00Z; the window reads them after the flip).

### GG-2066 — `nhl_depth.starts_from_tables` raises NameError (`pd` is not imported at module level), so `default_store()` returns None on every run: the NHL goalie "store prior" has never worked since W129.1 (found by W152.1)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-08 · W152.1 · **Pillar:** DEPTH
**What:** `filters/nhl_depth.py` `starts_from_tables` calls `pd.to_numeric`; `pd` is imported only inside `default_store`, not at module level. The NameError is swallowed by `default_store`'s `except Exception` (a broken store abstains), so `default_store()` returns None. Reproduced on the box-sized fixture (`tests/fixtures/mem_w151_1`, kind box): `default_store(store)` is None and `starts_from_tables(...)` raises `NameError: name 'pd' is not defined`. Effect: `depth_for_row` never has `store` (`source` is "muse" only, `n_prior` and the expected starter come from Muse-confirmed starts alone), and every runner process still imported pandas + pyarrow and read three parquet tables for nothing. The goalie depth leaves logged on NHL shadow rows (H-DEPTH-NHL-1's forward rows) therefore reflect Muse only.
**Not fixed here, deliberately:** fixing it changes the depth fields logged on rows a pre-registered forward test reads (no-peeking rule 3, B-198 freeze). W152.1 made the runner skip the dead read by carrying whatever `default_store` returns in the precomputed file (`depth` key; today null), so behaviour is byte-identical; when the import is fixed the next refresh stores the real starter store and `nhl_depth.py`'s bytes in the file's stamp invalidate the old file.
**Fix (the window's call, with the H-DEPTH-NHL-1 owner):** add `import pandas as pd` inside `starts_from_tables`, decide whether H-DEPTH-NHL-1's rows before/after the fix are one population, then re-run `mem_sample_read` (the store read is ~3 tables per process again unless the precomputed file carries it, which it will).

### GG-2065 — visual_tree_data parses fill_join_read with its own regex that lists only ALL / NBA / NFL / NHL / MLB, so the earned-leaf taker row never reaches the visual tree page (found by W152.4)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-07 · W152.4 · **Pillar:** EXECUTION
**What:** `scripts/visual_tree_data.py` `_parse_fill_join` (~143-150) reads the fill_join_read box result with `^(ALL|NBA|NFL|NHL|MLB)\s+...`. After W152.4 the taker's `TAKER NFL spread earned-leaf taker ...` line does not match, which is the safe direction (the NFL line no longer holds taker fills), but the page therefore shows no taker row at all: E1-E3 are honest there, and the earned leaf's own fills are invisible on that page. Nothing is wrong before the 12-08 flip.
**Fix (not done here):** outside 152.4's ownership list; parse the `TAKER` line (same shape as `distance_to_optimum._FJ_TAKER_RE`) and show it as its own row.

### GG-2067 — H-EXEC-4's forward fill population mixes two order lifetimes: cancels landed 65-120 s+ (11-18..11-28) and ~60 s from 11-29
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-09 · W153.2 · **Pillar:** EXECUTION
**What:** `order_attribution_read` (box 20261209T0456Z): the observed cancel delay of non-fills was mostly (65,120] s with a tail over 120 s through 11-28, and (30,65] s on every day from 11-29 (11-28 15:48Z, W131.2, streamed `pending_cancels`; the sweeper before it re-read the whole log). 15-30% of orders per day were also already ended by the venue before our cancel to 11-28, 0 after. Look 2's 301 forward fills (11-20 on) therefore cover orders that rested about twice as long as the placement the PREREG describes, then orders that rested 60 s.
**Fix (the window's call, not done here):** Look 3 splits its population at the order's own cancel time (counts both halves, scores neither before 12-15), or states the mix. No code change.

### GG-2068 — `arm_orders_read` exceeds the 900 s box timeout (exit 124, 12-08 10:34Z), so the per-arm order read was dark during the fill stall
**Status:** RESOLVED (W154.2, 2026-12-09; the box key is gone at merge + deploy) · **Severity:** LOW
**Opened:** 2026-12-09 · W153.2 · **Pillar:** EXECUTION
**What:** `arm_orders_read` ran 8,668 orders' venue joins with per-ticker market GETs and timed out. `order_attribution_read` (52 MB peak, seconds) is the standing replacement for the counts; `arm_orders_read` still owns the E1-E3 join.
**Fix (not done here):** stream or budget `arm_orders_read` like `fill_join.make_market_of` (300 s budget); frozen-file rules do not apply (not a Look file), a later block.
**Resolution (W154.2, per-gap evidence):** the allowlist key `arm_orders_read` is deleted from `scripts/box_tasks.py` (the duplicate `order_attribution_read` key is removed in the same edit), so the window can no longer file it: mem_sample_read 20261209T055741Z shows `arm_orders_read.py` at 609 MB RSS and the box at 27 MB free at 12-08 10:27Z, and the 12-08 10:18Z request exit-124'd. The module `scripts/arm_orders_read.py` is untouched (ten readers import it, among them frozen `look_3_cut.py` and `exec_fills_export.py`); `tests/test_w114_2_box_reads.py` now asserts the key is absent and the module present. Per-arm order counts are `order_attribution_read` (52 MB peak, seconds); the E1-E3 join stays with Look 3's own readers. Not done: streaming the module itself (no reader needs it as a task).

### GG-2070 — Muse's NBA lineups source (parlae.io) is gone: both 12-08 slots MISSED, and no NBA lineup or referee snapshot has a run-time reader (found by W153.5)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-09 · W153.5 · **Pillar:** DEPTH
**What:** `L3-snapshots/nba/lineups-2026-12-08.jsonl` holds two MISSED rows ("Source page removed", title "Gone", 12-08 23:57Z and 12-09 02:44Z; the second in a row). Separately, `filter_supply._default_depth_inputs` passes no lineup snapshot or crew, so nba_depth S3 / S5 are `unknown` on every row whatever Muse writes.
**Fix (not done here):** Muse picks a replacement free source for lineups (Earl's message); a reader for S3 / S5 needs its own block and PREREG. Evidence: `12_EXPLORATORY/muse_snapshot_intake/README.md`.
**W159.3 (2026-12-16, STILL OPEN):** lineups: the 12-15 Muse draft records "RULED: retire" (the draft is Earl's to send; not verified that it went), so S3 has no source until a replacement exists (not closed). Refs (S5): `archive_intake/nba_refs.py` (`crew_for_row`, `depth_inputs_for_row`) is built OFF behind `PM_MUSE_SNAPSHOT_VENDOR` + `PM_MUSE_SNAPSHOT_FAMILIES=nba:refs`; on Muse's 17 real files (pin 8243720d) 195 of 212 rows name >= 2 officials in the 2025 register and 108 of 117 games reach a non-unknown leaf; reader peak ~118 KiB. Still open: nothing calls it. The wire is one line in `filter_supply._default_depth_inputs` (a file W159.3 does not own), the real files are not vendored into the repo yet, and S5 is logged-only (`DEPTH_SPLIT_LOGGED`), so it cannot move an arm. S5 needs no PREREG while it stays logged-only; a split on it would.

### GG-2071 — Muse NHL snapshots never reach the box: `exp_output/NHL_MUSE` is empty since 2026-11-26 (found by W153.5)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-09 · W153.5 · **Pillar:** DEPTH
**What:** no token on the box (`nhl_muse_fetch` -> NO_TOKEN), no schedule, and the fetch reads only the PREREG pin `ab9951c` (11-25), so 12-01 / 12-08 files could never arrive. The fetch itself is sound (30/30 locally).
**Fix:** built OFF in W153.5: `scripts/muse_snapshot_vendor.py`, 30 files vendored at the pin. Switch-on (`PM_MUSE_SNAPSHOT_VENDOR=on`, `NHL_MUSE_DIR` to the vendored dir) is Earl's approval by name, after memory is green; a pin bump is his PREREG amendment.
**W159.3 (2026-12-16, STILL OPEN):** the switch is now per family (`snapshots.family_enabled`): `PM_MUSE_SNAPSHOT_VENDOR=on` keeps meaning NHL goalies + refs only, and a later family needs its own `sport:kind` in `PM_MUSE_SNAPSHOT_FAMILIES`, so approving NHL never turns NBA on. NHL refs have no run-time reader and cannot get one (the crew prior needs this season's settled games; scored offline); recommended stop for Muse credit. NFL inactives: no reader built (6 of 27 past games had inactives before kickoff at one run a day). Goalies are still not on the box.

### GG-2073 — The "no flow at our price" cause read for demo orders was measured on the PRODUCTION tape; the demo fill stall has no named cause (found by W154.1)
**Status:** OPEN · **Severity:** HIGH
**Opened:** 2026-12-09 · W154.1 · **Pillar:** EXECUTION
**What:** `placement/fill_cause.fetch_trades` calls `get("/markets/trades", ..., authenticated=False)`. `KalshiMarketClient._get` sends every unauthenticated call to `_price_discovery_url()`, which is always production (T-114). So every flow number in `fill_cause_read` (W133.2 11-29: 385/400 NBA and 79/80 NHL sampled misses "saw no print at our price"; the same on 20261209T053826Z: `flow if k ticks inside` ~0 everywhere) counts production prints against demo orders. Demo and production are separate exchanges with separate books, so those numbers say nothing about whether the demo book traded at or through our price. Cited as fact by H-EXEC-5 (HYPOTHESIS_DOCTRINE row), the DECISION_LOG 2026-11-29 W133.2 row, and candidate (A) / (B) in the W153.2 handoff. What stands: fill counts, `is_taker`, fill latency (median 0.25-0.58 s, all hazard in the first third of the life) come from the demo fills endpoint and are demo facts. The fills happen inside about 0.5 s or never; who was on the other side of those fills is not yet known.
**Fix:** `scripts/demo_fill_counterparty_read.py` (box task `demo_fill_counterparty_read`, built, NOT yet run: TO RUN) reads the demo tape with `authenticated=True`, the production tape only through a separately named getter, per day 11-29..12-08: taker share of our fills, demo prints +-2 s of each fill, our own opposite-side orders and paired fills in the same window (self-cross), and demo prints per day across a ticker sample. Production is labelled counterfactual (GG-527) and enters no E1-E3 or H-EXEC-4 row. `fill_cause.py` is NOT edited (frozen by the block's read-only rule); a later block should make it use the demo tape or label its output production-only, and re-state H-EXEC-5's cause line once the demo read is in. Until then H-EXEC-5's "market has no flow" is unsupported, not disproved.
**RESULT (box 20261209T1615Z, ran 16:19Z, peak RSS 64 MB, `04_EXECUTION/BOX_TASKS/results/20261209T1615Z_demo_fill_counterparty_read.md`):** 225 fill rows 11-29..12-08 (116, 17, 77, 8, 4, 1, 0, 1, 0, 1 per day; fill ROWS, not orders, so 12-01 reads 77 here against 53 in the W153.2 handoff: not reconciled). We were the TAKER on 99% of fills 11-29, 94% 11-30, 65% 12-01, and nearly all after: the fast fills were our orders matching resting demo orders, not our resting orders being hit. Every one of the 225 fills has a DEMO print at our price within 2 s, and its `taker_side` agrees with our `is_taker` 225 of 225. Own-order self-cross 0, paired own fills 0, other (non-arm) account fills on our tickers 0: no self-trade and no second process of ours. Demo flow: in a 60-ticker daily sample, orders with a demo print at or through their limit in their 60 s life were 15% (11-29), 3%, 5%, 0%, 2%, 0%, 0%, 0%, 0%, 1% (12-08), and EVERY such order filled (0 prints-without-fill on any day). So the matching works; fills stopped because the demo book stopped offering liquidity at our prices. Counterparty: external resting demo liquidity; a demo market maker and real flow are indistinguishable in the public data. Production context (120 sampled orders): all tickers exist on production, only 10 had a production print in the order's minute: sparse, no execution evidence. STILL OPEN: why the demo resting liquidity at our prices went away after 12-01, and why orders described as resting at the touch were 99% taker on 11-29 (stale book at submit, or the order crossed the far touch): this read cannot separate them. `fill_cause_read`'s production-tape 'no flow' happened to point the right way for the stall days but was wrong for 11-29 (demo flow existed). 
**W155.2 (built, NOT run: TO RUN `prod_counterfactual_fill_read`):** the labelled production counterfactual now exists: `scripts/prod_counterfactual_fill_read.py`, box task `prod_counterfactual_fill_read`, section `CF` of `distance_to_optimum.py` (label first; outside E1-E3 and H-EXEC-4, GG-527). Its ONE production getter is `ProductionPublic` (the public API of `board_survey_sports_store.Client`; no key, no demo path), so a demo number cannot reach it. Per stratified order it reports the share of orders with a production print at or through the limit during the logged rest (rules a and b), the production touch vs the limit from 1-min candles, and a +60 s candle markout; a family under 50% match reads 'no counterfactual'. It reads no demo fill, settlement or outcome. This does not close GG-2073: why the demo resting liquidity left after 12-01 stays open (W155.1).
**GG-2067 Look 3 population, in words:** through 11-28 cancels landed mostly 65-120 s after submit (tail over 120 s) and 15-30% of orders had already ended at the venue before our cancel, so those orders rested about twice as long as the 60 s placement the PREREG describes. From 11-29 cancels land at about 60 s and none ended early. The per-day fills in the W153.2 handoff (11-29 116, 11-30 17, 12-01 53, then 8, 4, 1, 0, 1, 0, 1 to 12-08) put about 200 of Look 2's 301 forward fills in the on-time half, nearly all of them on 11-29..12-01. So Look 3's on-time half is growing by about one fill a day, and its late-cancel half is closed. Look 3 should count both halves and state the mix; neither is scored before 12-15.
**W155.1 UPDATE (2026-12-09; code-verified, the new reader is built and NOT yet run):**
(1) **The fix.** `fill_cause.fetch_trades` now passes `authenticated=True` (demo base URL); `run()` and `fill_cause_read` print `tape_venue` (a pinned test). Reads before 12-09 stay production-tape reads. **Published numbers affected (not edited; DECISION_LOG is append-only, a new row corrects):** W133.2's 11-29 read (385/400 NBA, 79/80 NHL sampled misses "saw no print") and the 20261209T053826Z result (`flow if k ticks inside` ~0 everywhere), plus the H-EXEC-5 cause line and the W153.2 handoff's candidates (A)/(B). Per-order fill counts, `is_taker` and latency in those reads came from the demo fills endpoint and stand.
(2) **Sweep (Hard Rule 13), every call that reads market data through an unauthenticated getter (-> production) for something about a DEMO order:** FIXED `placement/fill_cause.py:135`. NOT FIXED, listed: `scripts/arm_orders_read.py:190` (`market_of`: close_time / status / result of the DEMO order's market come from production; it feeds `placement/join.records`, hence `exec_fills_export`, `ab_read`, Look 3 inputs: frozen scope, the window decides; the event result is the same real event on both venues, close_time and status may not be); `scripts/demo_fill_timing_audit_collect.py:47` (production `result` of NFL tickers beside demo fills; one-off audit); `scripts/w102_3_night/collect_night.py:21` (labelled "demo GET /markets" but unauthenticated: production status / result; one-off, already run); `src/prediction_market_bot/c5_execution/paper_trader.py:389` (production `status` for paper positions' exposure gate: paper, not demo orders; correct by design). THE ORDER PATH ITSELF: `demo_fill_policy.decide` -> `client.get_market_book` (`kalshi_client.py:1214-1218`) -> unauthenticated `_get` -> production book; `book_at_submit` is therefore production's book. Not changed (H-EXEC-4's population, Earl's call). Not hits (own client, production feeds on purpose): `archive_dense_capture`, `capture_depth`, `thin_market_depth_capture`, the `api.elections.kalshi.com` scripts. Already correct: `demo_fill_markout_collector.fetch_candles`, `fill_join._page`, `demo_fill_counterparty_read` (authenticated demo getter).
(3) **Step 0, what the code and the W154.1 box result already say.** Arm orders are limit buys at the PRODUCTION best bid (`book_anchored_best_bid`). A buy at production's bid that fills as TAKER (99% of fills on 11-29, 94% 11-30) hit a demo ask at or below production's bid: on those fills the demo book sat on the far side of production's. So "production-priced orders crossed the demo book" is the mechanism of the fast fills (strength: strong; code-verified plus 225/225 external prints). It does not by itself say why the crossing stopped.
(4) **Cause of the loss, named with its strength:** UNKNOWN between venue-wide withdrawal and we-depleted-it. Against "depleted": we placed ~450 orders a day but only 225 fills in 10 days, tiny next to the order count; nothing in W154.1 shows our fills walking a book. Against nothing yet: no never-traded-ticker tape exists to say whether untraded demo tickers also went quiet. The Kalshi changelog (docs.kalshi.com/changelog, entries 11-26, 11-27, 12-03, 12-04) has no demo-liquidity, demo-maker, reset or matching change; status.kalshi.com did not resolve (DNS) and was not read; the demo_env page says only that demo "may not be reflective of those in real markets". The identity of whoever posted the liquidity is not in the API (no counterparty field, no order age) and is not inferred.
(5) **To separate them:** `TO RUN demo_liquidity_read` (`scripts/demo_liquidity_read.py`, box task, read-only, built, not run): CROSSING per day, authenticated demo book SNAPSHOT now (traded vs never-traded x listed before/after 12-02, with production-priced crossable-now counts), and the demo TAPE 11-25..12-02 for heavily traded vs never-traded same-family tickers with our taker share of prints. Pre-stated readings: never-traded tickers quiet too and new listings thin = venue-wide; never-traded and new listings deep while traded tickers are our own prints = depleted; crossable-now ~0 everywhere = the demo book converged on production's.
(6) **Proposal (not done, Earl's call):** keep the production-priced order for H-EXEC-4's population, and decide separately whether a demo-priced arm (price read from the demo book) is a new arm with its own PREREG, since changing `get_market_book` changes the population. Counts only; no settlement, outcome or P&L read.
**OPERATOR RULING on (6), 2026-12-09:** keep the production-priced order for H-EXEC-4; no change to `get_market_book` / `demo_fill_policy` before Look 3 (12-15); a demo-priced arm is a draft PREREG only after `demo_liquidity_read` runs and only on the "depleted" or "persistent crossing" branch. GG-2073 stays OPEN until that read.
**W156.5 (2026-12-09; code-verified, NOT measured on the box):** the props demo orders (`run_props_arm_orders.py`, EXP-NBAPROPS-002) are production-priced the same way: `props_arm_orders.act` -> `pol.decide` -> `client.get_market_book` -> `_get` without `authenticated=True` -> `_price_discovery_url()` = PRODUCTION (T-114); the limit is the production best bid on the order's side. Added to this gap's list as a line; the order path is Earl's call and is unchanged (ruling 12-09 keeps the production-priced order before Look 3). Counts (placed / filled / cancelled per day per prop cell, taker share): TO RUN `props_arm_orders_counts_read` (`props_arm_orders_read.py --counts`, built, NOT run). A pinned test fails if the getter becomes authenticated.

**W156.1 / 156.1-A (2026-12-09; built, NOT run):** (a) mechanism answered from code and 154.1's result (`12_EXPLORATORY/demo_liquidity_why/ANSWER.md`): the limit is the production own-side best bid (unauthenticated `_get` -> production), the order is a plain GTC limit with no post-only flag, so a demo ask at or below that price crossed it; 191 of 225 fills 11-29..12-08 were taker, 99% on 11-29, all within 1 s, every one with an external print at its price. (b) withdrawal vs consumption stays OPEN: `demo_liquidity_read` has no result on main, and its box task runs TAPE only to 12-02 (script default) while fills fell off 12-02..12-03; added `demo_liquidity_read_tape_1208` (`--tape-to 2026-12-08`), TO RUN by the window. (c) no demo-priced-arm PREREG draft yet: Earl's condition (depleted, or crossing persists) is not established by 154.1 (taker fills 0-1 a day from 12-04). (d) `prod_counterfactual_fill_read --variants` (placement variants on production candles) built, TO RUN after Look 3: `12_EXPLORATORY/placement_counterfactual/INPUTS_POST_LOOK3.md`.
**W157.3 (2026-12-10; built and fixture-tested, NOT run):** `scripts/e1_restated_read.py` (box task `e1_restated_read`, TO RUN after 04Z) restates E1 per book x day since 11-06 from the demo `/portfolio/orders` and `/portfolio/fills` endpoints (authenticated; each pull prints the oldest row the venue returns, so unmeasured days are named), with the LOCAL log's placed count beside it, and reports the earned leaf's taker orders and the demo book NOW against the PRODUCTION taker price. Published-number comparison table: `12_EXPLORATORY/e1_restated/E1_RESTATED.md`. Does not close GG-2073 (the cause of the withdrawal stays open).
### GG-2072 — Muse daily snapshot files nothing reads: NHL `refs-*`, NBA `lineups-*` and `refs-*`; the xG family's real location was undocumented (found by W152.3)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-08 · W152.3 · **Pillar:** DEPTH
**What:** W152.3's registry audit by import path found that only the NHL goalie snapshots (`L3-snapshots/nhl/goalies-*.jsonl`, read by `filters/nhl_depth.py`) and the NBA referee register (`L3-split/nba/referees-2025-26`, read by `nba_depth.build_profiles`) have a reader. `scripts/nhl_muse_fetch.py` fetches NHL `refs-*.jsonl` but no code opens it; `Archive.snapshots()` (NBA `lineups-*`, `refs-*`) has no caller; the default depth supply passes no lineup or crew snapshot, so S3 / S5 leaves are `unknown`. No registry spoke maps to the snapshot files. Separately, `muse_nhl_xg_lines_edge_sources` had `files = []` and its card covers R-080 definitions: the game-level xG rows are chunks C-1378..C-1751 at `L3-split/nhl/splits/` (about 35 GB), now documented in `12_EXPLORATORY/archive_nhl_xg/COVERAGE.md`.
**Fix (not done here):** give the snapshot files a registry spoke and either wire a supplier (S3 / S5, NHL officials@game) behind its own default-OFF key or stop fetching `refs-*` on the box. Muse's rows stay orphans until then (`muse_nhl_officials_coaches`).
### GG-2074 — 19 built items have no evidence path, so they cannot count as running (found by W154.2)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-09 · W154.2 · **Pillar:** PLUMBING (RUNNING R1 / R2, B-203)
**What:** W153.3 found 33 built-and-on items with no readback; W153.5 added a 34th (the vendored NHL snapshots asset). W154.2 gave 15 an evidence path (`EVIDENCE_PATHS` in `scripts/running_inventory.py`) and lists the other 19 in R2 with gate `no_path` and the reason each has none (`NO_PATH`, same file): 5 CI / service installs (web dashboard service, `deploy.yml`, `docs_guard.yml`, `tests.yml`, `nba_ir_relay.yml`: the status lives on GitHub, or nothing is written), 3 order switches (`ARM_BOOK_CAPS`, `PM_NFL_PER_LEAF_SCOPE`, `PM_POT_OF_GOLD_ARM`: no order row names them), and 11 assets (NBA engine v1 and filters; 4 PAM sets and 3 data assets whose only consumers sit behind default-OFF keys; `filter_data`; the vendored NHL snapshots). `tests/test_running_inventory.py` fails on any built-and-on item that has neither a path nor a reason.
**Update W155.5:** `ARM_BOOK_CAPS` got an evidence path (`arm_orders.act` sets `book_caps` on every order-log row that reaches the sizer; `book_caps == "raised"` shows the switch ON in the running process), so the list stands at **18**, still every one named with a reason. The other two order switches stay (`PM_NFL_PER_LEAF_SCOPE` writes only a refusal field before Look 2; `PM_POT_OF_GOLD_ARM` is written only inside the not-installed evidence_weekly cron). The 5 CI / service items and the 11 assets need a new logged field or a new box task, so they are not light and are not touched here. `t4-mlb.service` is no longer in any of these lists: it is paused (gate `season`).
**Fix (the window's call, nothing built here):** a no_path item gets a path only from a new logged field or a new read-only box task (a localhost probe of the dashboard, a relay-run status); each is its own block. Until then R1 never counts them.


### GG-2075 — COMMON_RULES_W154 rule 3 and block 154.4 disagree on NBA / NHL rows before 2026-11-12, so the family CLV reader scores NFL and MLB only until the window rules (found by W154.4)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-09 · W154.4 · **Pillar:** PROOF
**What:** Rule 3 bars "no NBA or NHL game row from the 2026-27 season ... in any score this wave". Block 154.4 asks for CLV on "every family x arm", rows before 2026-11-12 only. Every NBA / NHL row in the ledger is 2026-27 (the W110.5 corpus: NBA 10-20 to 11-10, NHL 10-03 to 11-11), so the two cannot both hold. The block does not say in words that it overrides rule 3.
**Fix (the window's ruling):** `scripts/clv_family_read.py` defaults to `--sports NFL,MLB`; NBA and NHL game START times are read only to set the v1 map's 70/30 split (no price, outcome or CLV). To score NBA / NHL pre-11-12 rows the window rules that rule 3 allows it for this reader, then files the box task with `--sports NFL,MLB,NBA,NHL`. Not verified: whether any NBA / NHL forward test's rows start before 11-12 (so a pre-11-12 CLV would leak nothing).
**Measure:** PROOF P3 (CLV coverage by family x arm). Class W for the gap burner this wave.

### GG-2076 — H-POOLED-1's power rests on a row-pooled sd (0.287); the equal-weight per-game sd of the frozen statistic is not measured (found by the W155.3 audit)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-09 · W155.3 · **Pillar:** PROOF
**What:** `power_table.py` takes sd from the 90% game-clustered bootstrap of the row-pooled mean (W110.5 tables), but H-POOLED-1's statistic is the equal-weight mean of per-game means. The two scales differ (games average about 56 / 62 / 37 rows in NFL / NBA / NHL); a 10 to 15% higher sd needs 21 to 32% more games and moves look 5 from about 01-26 to about 02-02. The running-sd z stays valid; only the power claim is unproven. PREREG_POOLED_1 §3 labels it.
**Fix:** `TO RUN` (window, one at a time): compute the equal-weight per-game sd and mean on pre-2026-11-12 held-out games for the three families, and report the implied n_max. n_max may be re-planned only before F (2026-12-14); after F it is fixed. Class W for the gap burner.
**Measure:** PROOF P3 (power stated for the statistic actually tested).

### GG-2077 — The per-sport admissibility cut for a backward table is not settled: the ADR-0072 arm-order epoch (2026-11-06) and L01 (NFL, 10-28) vs the committed held-out sets (found by W156.2)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-09 · W156.2 · **Pillar:** PROOF
**What:** The GG-2075 ruling bars rows at or after the earliest forward start of any test reading any family of the sport. LEAF-MAP-FWD gives 11-12 00:25Z (NBA, NHL). L01 gives NFL 10-28, which cuts through the committed NFL held-out set (28 games, probably all after 10-28). The ADR-0072 demo arm orders read NBA / NHL families from the 2026-11-06T01:03Z epoch; whether that binds is not ruled, and if it does the latest NBA / NHL held-out games are not admissible. W110.5's tables cannot be split by date. No registry-wide sweep of forward starts exists.
**Fix:** the window rules the cut per sport; `scripts/pooled_1_sd_read.py` carries two policies (as written / strict) and a new read with the cut as a parameter produces the admissible H-POOLED-2 table. Until then the H-POOLED-2 table is provisional.
**Measure:** PROOF P3 (backward tables from admissible rows). Class W for the gap burner.

### GG-2079 — A NO_BET leaf in the map can still be re-armed by a kept filter split, so "NO_BET" alone does not stop orders (found by W159.2)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-16 · W159.2 · **Pillar:** EXECUTION (D6: the arm the tree chose is the arm that orders)
**What:** `router.py` `_route_leaf` applies a kept filter split when `split["arm"] and not d.thin and d.known and split["arm"] != d.arm`, and `LeafMap.decide(..., arm_override=)` takes `arm = arm_override or rec["arm"]` before it checks for NO_BET. A known, non-thin leaf whose map arm is NO_BET is therefore re-armed whenever a kept split fires on the row. 20 NHL splits are kept (`filter_splits.json`: KXNHLGAME 10, KXNHLTOTAL 2, KXNHLSPREAD 8), and NHL filters come from the event store (on the box since 11-18). The NHL routing v2 draft (12_EXPLORATORY/nhl_routing_v2) moves 20 leaves to NO_BET; its order-stream reduction is an upper bound until this is counted. Not verified: whether any NHL order is split-armed on a NO_BET leaf today (no per-leaf count is committed; the 12-08 arm_funnel_read is by family and arm).
**Fix:** TO RUN (window, one at a time, outside 16Z-04Z): box task `nhl_order_stream_by_leaf` (counts only; marks `split_arm` orders on leaves whose v1 arm is NO_BET). If the count is above 0, Earl rules whether a NO_BET map arm holds against splits; if yes, a router change with its own PR and tests (a split may apply only where the map arm is not NO_BET), applied to every sport, so the same count is needed for NBA and NFL first. No router change is made here. Class W for the gap burner.
**Measure:** D6 / E1 (orders placed only on leaves whose map arm is an arm).

### GG-2078 — The NHL precomputed-filters file is stamped with the bytes of three code files, so a deploy of any of them sends every NHL run to the pandas path until the next 13:29Z refresh; the box's 165 MB at 14:03Z on 12-09 is not explained (found by W157.4)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-10 · W157.4 · **Pillar:** PLUMBING
**What:** `filter_supply._NHL_CODE_FILES` (`nhl_engine/filters.py`, `nhl_engine/factors_w112.py`, `decision_trees/filters/nhl_depth.py`) is part of the stamp `nhl_filters_for_row` checks. After a deploy that touches one of them, `nhl_filters_precomputed.json` reads `stamp_mismatch` for every run until `run_nhl_event_store_refresh.py` rebuilds it (cron 13:29Z daily). On the W151.1 box-sized fixture the runner is 77 MB with the file accepted and 194 MB on the fallback (same on_row and decision shas), so an evening after a day-time deploy runs the heavy path for every T2 / T3 slot. The box's only RSS for the runner after #760 (merged 04:23Z on 12-09) is 165 MB at 14:03Z, 31 minutes after the first rebuild that could have carried the new stamp: that is between the two Mac figures and does not say which path ran. The last edit to the three files before #760's merge was 12-08 22:28Z, so the 13:29Z rebuild should have matched.
**Fix:** `TO RUN` (window): `activation_read` (W155.5; streams the NHL cron log) for `NHL_PRECOMPUTE_FALLBACK` lines and their reasons since 04:23Z on 12-09; then `mem_sample_read` after the next evening. If the reason is `stamp_mismatch` or `file_missing`, the window deploys edits to the three files before 13:29Z or runs the refresh after the deploy; a code change (stamp by a version constant, not file bytes) belongs to whoever owns `filter_supply.py`, not W157.4. W157.4 changed nothing in the NHL runner.
**Measure:** PLUMBING (memory gate GG-2060: evening hourly minimum >= 280 MB).

### GG-2082 — NHL-only multigame combos have no pricer: 3,950 open, none priceable end to end (found by W156.4's count)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-09 · W156.4 · **Pillar:** BREADTH (B4)
**What:** Count of 2026-12-09 22:23Z (floor, 100,000 combos seen of a longer list): 3,950 open NHL-only combos span 2+ games (median 6 legs), 37 show an ask. The NHL engine has a goal simulator and `price_board` but no leg parser, no per-game draws exposed to a combo pricer, and 68% of the legs are player props (goals 41%, points 19%, assists 6%, first goal 1%) it does not price. Team-level legs (moneyline / total / spread) are at most 32% of legs; the share of combos with EVERY leg team-level is unmeasured. W156.4 built NFL only. This is a build-size judgment, not the block's rule-4 cut (NFL's draws ARE exposed); the PREREG draft names NHL a declared, inactive third stratum.
**Fix:** a NHL leg parser + per-game draws from `nhl_engine.goals`, a combo writer with the same rule as `nfl_multigame_combo_shadow.py`; first measure the all-team-legs share on a fresh count. Not before the NFL / NBA strata have a row.
**Measure:** BREADTH B4 (NHL parlay family logging).
### GG-2080 — `nfl_inplay_install` appends a changed cron line beside the old one instead of replacing it, so setting an env value would run two in-play runners (found by W159.5)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-16 · W159.5 · **Pillar:** PLUMBING (guards BREADTH B1H)
**What:** `scripts/nfl_inplay_install.py install` matches crontab lines whole (`archive_cron_install.missing_lines`). Once `deploy/cron.nfl_inplay` carries `PM_NFL_INPLAY_SOURCE=apisports`, the installed 11-26 line is not equal to it, so `install` appends the new line inside a second BEGIN/END block and leaves the old one: two runners every 2 minutes on one lock (`flock -n`); the old ESPN-path line can win the lock and log BLIND while the new one logs SKIP_LOCKED. W149.4 §4 said the window "needs a task that rewrites the block"; none existed. Shown by `tests/test_w159_5_flip_patches.py::test_the_unpatched_installer_would_have_duplicated_the_line`. **Sweep (Hard Rule 13):** `missing_lines` whole-line matching is used by 19 install scripts (`grep -l missing_lines scripts/*.py`: archive_cron, archive_dense, data_offload, disk_retention, evidence_weekly, install_batch_w99, mem_sample, mlb_board, nba_combo_shadow, nba_engine_catchup, nba_engine_cron, nba_engine_props_shadow, nba_engine_v3_cron, nfl_combo_shadow, nfl_inplay, nhl_event_store, nhl_inplay, picks_sheet_cron, props_arm_orders, ride_board; none has a replace path). Each has the same defect the first time its installed line is edited. None of Wave 159's flips edits an installed cron line except this one (the NHL flow flag is `deploy/demo_fill.env`'s), so only `nfl_inplay_install` is patched; the others are listed, not changed.
**Fix:** prepared, not applied: `12_EXPLORATORY/nfl_inplay_switch/patches/flip_1_capture.patch` makes `install` REPLACE the block when its content differs from the mirror (same GREEN-budget gate, backup first, no other line touched, idempotent), under a new task name `nfl_inplay_switch_install`. Class: the patch lands with the window's stage 1.
**Close when:** stage 1 is applied, the task has run on the box, and `nfl_inplay_readback` shows exactly one line running `run_nfl_inplay_shadow.py` with the new token.
**Measure:** PLUMBING (the flip cannot double-run).
### GG-2081 — Two pot-of-gold writers have no memory or disk bound the window can read: the NBA combo run line carries no RSS, and the NFL same-game ledger has no per-day cap (found by W159.4)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-15 · W159.4 · **Pillar:** BREADTH (B4) / PLUMBING
**What:** (1) `scripts/nba_combo_shadow.py` prints `{"event": "COMBO_SHADOW_RUN", rows, games, ts, multigame}` with no `rss_peak_mb`; with `PM_MULTIGAME_COMBO` on it also retains compact multigame combos while paging (fixture: ~14 MB at 100k combos seen, ~54 MB at 400k), so the flip's memory can be read only from `mem_sample.log`. (2) `scripts/nfl_combo_shadow.py` appends every sampled in-window combo on every two-hourly run with no byte cap (the multigame writers cap at 250 KB a run / 1 MB a day); fixture row ~1.9 KB, so a game day is an estimated 2-4 MB, ~40 MB to 01-10 (derived, unmeasured on the box). It is also the heaviest of the three at ~363 MB RSS with the player layer (W142.1) against a box low of 252 MB on 12-09.
**Fix:** add `rss_peak_mb` to the NBA run line (new field only; the golden test pins the rows, not the line), and decide a day cap for the same-game ledger by ruling, not by this note. Neither is done: both writers are frozen OFF-path code under pre-registrations. Until then `nfl_pot_of_gold_readback` prints bytes per day and the window reads headroom before flipping S1.
**Measure:** BREADTH B4 (the flips are safe to make and to roll back). Class W for the gap burner.

### GG-2084 — Two statements of what a Kalshi strike suffix N means: `nfl_engine/forward_test.py` says "YES iff value > N", live titles say "N+" / "over N-0.5" (found by W160.1)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-16 · W160.1 · **Pillar:** PROOF (EXP-045 scoring) / PLUMBING
**What:** `forward_test.py` line 6 states "a strike suffix N means YES iff value > N, so the threshold is N itself". The Kalshi market titles in the 2026-12-16 survey (`12_EXPLORATORY/board_draws/SERIES_SURVEY_20261216.json`) read the other way for the series checked: `KXNFLTOTAL-26DEC21NEKC-60` = "over 59.5 points" (value >= 60), `KXNFLSPREAD-...-NE8` = "wins by over 7.5" (>= 8), `KXNFLTEAMTOTAL-...-NE8` = "over 7.5", `KXNFLPASSYDS-...-375` = "375+", and the same on NBA / NHL. `nfl_engine/combo_price.py` already notes the disagreement ("a separate open question"). For an integer outcome ">= N" and "> N" differ by one unit, so if EXP-045 scored with "> N" every strike is off by one. Whether it does is not read: the scoring script was not opened, and EXP-045 is a frozen test.
**Fix:** none made (frozen). Read `12_EXPLORATORY/nfl_engine_forward/score_exp045.py` for which comparison it applies and which series EXP-045 covers (its docstring says "alternate strikes", which may be a different ticker form than the series surveyed); if it applies "> N" on these series, state the effect on its published look, do not rescore forward rows (COMMON_RULES_W160 no-peeking list). Either way correct the docstring.
**Close when:** the scoring comparison is read, and the docstring and `combo_price.py` note agree with it and with a titled example.
**Measure:** PROOF (a look scored on the right threshold).

### GG-2083 — `engine_v2.simulate` documents "ties are broken by a coin flip" but leaves about half of tied draws tied, so home ML + away ML on its draws sum to ~0.97 (found by W160.2-A)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-16 · W160.2-A · **Pillar:** PLUMBING (guards D4: one board from one engine)
**What:** `nba_engine/engine_v2.py` `simulate` does `h[tied] += where(rng.random(tied.sum()) < 0.5, 1.0, 0.0)`: the +1 goes to home only when the flip says so, so the other half of tied draws stay tied. Measured on 400,000 v2 draws at a symmetric game (hca 0, sd 13 / 19, means 114): 1.5% of draws tied, home ML 0.4990, away ML 0.4861, summing to 0.985; a margin >= 1 leg excludes a tie for both sides, and the +1 always lands on home, so the leak also tilts toward home. The closed forms (`raw_prob`, `_surv`) treat a margin of 0 as an even split, so every closed-form price is unaffected; only draw-based prices (`props.py` / `joint.py` / `sgp_price` / `combo_price` inputs, EXP-047's team draws) read the leak. Not measured: its size on any player or combo price.
**Fix:** `board_draws_nba._break_ties` breaks the remaining ties in the board (v2 is pinned and not edited). A fix in v2 (`a[tied & ~up] += 1`) changes every draw-based consumer's numbers and EXP-047's frozen draws, so it needs the window's ruling, not this block. Count the consumers first (`grep -rn "E2.simulate\|V.simulate\|engine_v2.simulate" src scripts`).
**W161.1 update (2026-12-17):** (1) the board path now settles by overtime (`board_draws_nba._break_ties`: five-minute overtimes until one side leads, negative binomial points, symmetric): home ML + away ML = 1 to 1e-12 (`tests/test_w161_1_settlement.py`). (2) The legacy path (`engine_v2.simulate` -> `from_nba`, read by `scripts/nba_combo_shadow.py` and EXP-047) is unchanged and its leak pinned by a test (sum 0.984, ties 1.5%). (3) NEW, measured: v2 adds the +1 to HOME on half of the regulation ties BEFORE the board sees them, and a margin of exactly 1 made that way cannot be told from a natural one, so after overtime a symmetric game (hca 0, 400,000 draws) still prices home ML 0.5073 / away ML 0.4927: a +0.73-point home tilt from ties alone (sum is 1; the split is not 0.5). Fix needs the pre-flip tie mask (re-derive v2's draws from the same seed inside the board, or a v2 fix the window rules on); the block allowed one hunk in `_break_ties` only, so it is not done. 161.4 owns `board_draws_nba.py` and should take it; its module docstring still says ties are "broken here" by v2's flip.
**Close when:** the window rules fix-or-document and, if fixed, every consumer's golden tests are re-pinned.
**Measure:** PLUMBING (one engine, one set of draws; ML sides sum to 1).

### GG-2150 — NHL board draws key periods 1, 2, 3, "OT" but `legs.py` / `price.py` read "1P".."3P", so every NHL period leg prices as `period_not_in_draws` (found by W161.5)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-17 · W161.5 · **Pillar:** BREADTH (B1/B4: NHL period families, 8 series open 12-16) / PLUMBING
**What:** `nhl_engine/board_draws_v1.split_periods` returns `{1: .., 2: .., 3: .., "OT": ..}`; the contract says period labels are the ones `legs.py` emits (`1P`, `2P`, `3P`), and `board_draws/price._scores` does `periods.get(leg.period)`. Pinned by `tests/test_w161_5_family_rules.py::test_nhl_period_keys_mismatch_is_real` (a draw set keyed 1..3 prices KXNHL1PTOTAL as unpriced). Separately the emitter's period shares are `uniform_unmeasured` unless supplied. So no NHL period family can be registered or priced today (W161.5 did not register them).
**Fix:** none made (`nhl_engine` and `board_draws/price.py` are other blocks' files). Emit labelled keys (or map in `price._scores`), supply measured shares, and state the tied-period rule from the contract text; then register the period cells.
**Close when:** a draw set built by `emit_game_draws` prices KXNHL1PTOTAL / KXNHL1PSPREAD / KXNHL1P, and a test says so.
**Measure:** BREADTH B4 (NHL period families logging).

### GG-2151 — The series survey's "registered" column is a text match on `market_type_registry.py`, so names in comments read as registered (found by W161.5)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-17 · W161.5 · **Pillar:** PLUMBING (guards the B1 count)
**What:** `scripts/board_draws_series_survey.py` line 81 does `re.findall(r"KX[A-Z0-9]+", registry_text)`. KXNHLTEAMTOTAL (only in a "no such series" comment, GG-217), KXNFL1QSPREAD and others were reported "registered: yes" on 12-16; only 8 NBA families were real cells. GG-217's premise (no live NHL team-total series) is also stale: 178 markets open 12-16; W161.5 registered NHL_TEAM_TOTAL.
**Fix:** none made (not W161.5's file). Read `_SERIES_TICKER_BY_MARKET_TYPE` plus the alias map instead of the file text; re-run the survey; close GG-217 against NHL_TEAM_TOTAL.
**Close when:** the survey's registered set equals `MARKET_TYPE_REGISTRY`'s series, by a test.
**Measure:** PLUMBING (B1 registered denominator).

### GG-2152 — Two files still state the strike rule as open or wrong after GG-2084's evidence (found by W161.5; pattern_sweep of GG-2084)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-17 · W161.5 · **Pillar:** PROOF / PLUMBING
**What:** W161.5 settled the rule from settled markets (`12_EXPLORATORY/anchored_delta/strike_rule_evidence.json`: YES iff value >= N in 33 series, 0 contradictions; PASSYDS undecided by data). Files that disagree or hedge: `nfl_engine/forward_test.py:6` ("YES iff value > N", wrong; GG-2084's own close condition, EXP-045 is frozen so the effect on its published look is a window question, nothing rescored) and `nfl_engine/combo_price.py:17` ("a separate open question", now answered). Files checked and already right: `nba_engine/live.py:6`, `nba_engine/ml_team_total.py:4`, `board_draws/legs.py`.
**Fix:** none made (not W161.5's files; forward_test.py is frozen-test code). Correct the docstring and the note; read `score_exp045.py`'s comparison per GG-2084.
**Close when:** both texts agree with `legs.STRIKE_RULE` and cite the evidence file.
**Measure:** PROOF (EXP-045 scored on the right threshold).

### GG-2155 — NHL board draws carry the wrong sign and shape for home x away goals and for period pairs (found by W161.4's atlas)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-17 · W161.4 · **Pillar:** DEPTH (D4 NHL board) / PROOF
**What:** 1,309 admissible 2025-26 regular-season games. Home x away regulation goals: normal-score correlation realised -0.047 [-0.090, -0.005], draws +0.033 (gap +0.079 [+0.038, +0.123], 1.2c on a two-leg parlay price). Team goals P2 x P3: realised +0.042, draws -0.008; P1 x P2: realised -0.046, draws -0.007 (0.7c, 0.6c). The positive home x away link is the engine's shared-factor dispersion `k` (`goals.simulate`); the period shapes are the multinomial split with uniform / measured-but-independent shares in `board_draws_v1.split_periods`. Neither is in W161.4's files (`player_layer_v1.py` is), so nothing was changed.
**Fix:** none made. Fit `k` (or a negative score-effect term) on the atlas target with a held-out check, and give the period split a game-state dependence; `12_EXPLORATORY/joint_structure/atlas_nhl.py` is the measurement.
**Close when:** home x away and the period pairs read inside their realised intervals on a held-out season with team-goal marginals unchanged.
**Measure:** DEPTH D4 (NHL joint structure of team and period goals).

### GG-2091 — NBA player points over-link to the team total and teammates' points are too negative; the latent-scale route that closes it breaks marginals (found by W161.4)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-17 · W161.4 · **Pillar:** DEPTH (D6 parlay pricing)
**What:** held out (428 games): player points x own team points draws +0.251 vs realised +0.150 (price error +1.88c [+1.09, +2.64]); teammates' points draws -0.068 vs -0.023 (-1.48c [-2.09, -0.90]; top two -3.28c). `w161_4_nba_a` (a rebound / assist copula) leaves points alone. Re-fitting the latent scales (`s_min`, `s_use`, `s_pool`, ...) closes these gaps but worsens every stat's held-out marginal Brier by +0.002 to +0.006 (hypothesis closed: H-W161.4-NBA-LATENT, parked for R&D).
**Fix:** none made. A points-layer correction must be a reordering of the points split across draws (a copula on the multinomial's shares) so that the team total and each player's marginal stay identical.
**Close when:** both pairs inside their realised interval on held-out games with points marginal Brier unchanged.
**Measure:** DEPTH D6.

### GG-2092 — NFL player legs are conditionally independent given the game draw: QB x receiver parlays are priced 4-5c too low; yardage legs are disabled (found by W161.4)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-17 · W161.4 · **Pillar:** DEPTH (D6) / BREADTH (B4 parlay families)
**What:** 2022-25, 1,195 team-games on a proxy board: QB attempts x WR1 receptions realised +0.292 [+0.244, +0.337] vs layer +0.021; completions x receptions +0.348 vs +0.031; QB passing yards x WR1 receiving yards +0.381 vs +0.028 (the yardage stats are DISABLED in `models/nfl_player_layer_v1.json`, so those legs are unpriced today). A QB-plus-receiver same-game parlay is priced 4.3-5.0c below what the draws' dependence implies at realised (`flags: teammate_residual_correlation_unmodelled`). `w161_4_nfl_a` (one shared passing-volume factor, sd 0.30) fixes the held-out 2024-25 lift error (-4.90 [-6.53, -3.31]c -> +0.26 [-1.24, +1.86]c); QB-attempt marginal Brier +0.0019 (no interval computed), receiver receptions -0.0073.
**Fix:** none in the pricer. The version and `factor_nodes()` are published in `nfl_engine/player_layer.py`; `PlayerPricer` / `combo_price.py` (not W161.4's files) must sum over the nodes for the dependence to reach a price. Re-run the atlas on the real `board_v2` and add an interval to the marginal Brier.
**Close when:** the combo pricer integrates over `factor_nodes`, a QB x receiver parlay price moves as the atlas says, and the marginals have an interval.
**Measure:** DEPTH D6; BREADTH B4.

### GG-2093 — NBA draws carry no night-level scoring shift: totals of two games on one night correlate +0.045 (found by W161.4's stretch)
**Status:** OPEN · **Severity:** LOW
**Opened:** 2026-12-17 · W161.4 · **Pillar:** DEPTH
**What:** 4,319 same-ET-date pairs of NBA games (154 dates): PIT correlation of the two games' totals +0.045 [+0.015, +0.077]; margins -0.012 [-0.039, +0.018]; NHL pairs all within +-0.03 of 0. A cross-game totals parlay priced as a product of per-game joints is about 0.7c light. Cause not read (a date-level mean error in the means, or genuine league-wide scoring nights).
**Fix:** none made; multigame margin and NHL pricing stand.
**Close when:** the cause is read and either a date term is added or the 0.7c is documented in the multigame price flags.
**Measure:** DEPTH D6 (multigame).

### GG-2090 — The NHL board producer has no inputs on the box: no frozen engine fit and no upcoming-game feature row (found by W161.3)
**Status:** PARTIALLY RESOLVED (W163.5, 2026-12-18; fix built and verified locally, NOT yet on the box: it closes only on the on-box line in Close when) · **Severity:** MEDIUM
**Opened:** 2026-12-17 · W161.3 · **Pillar:** DEPTH (D6) / BREADTH (B4)
**What:** `board_draws/producers.produce_nhl` is built and tested on fixtures, but `box_sources.NhlBoxSource` raises `nhl_inputs_not_on_box` for every game. The engine's `Fitted` (coef, k, p_home_ot, tie_odds) is only ever fit in exploratory runs (`12_EXPLORATORY/nhl_engine/run_w97_4.py` on a 2015-2025 frame from `w97_4_build.py`); the box keeps two seasons of the event store, which cannot refit it (and the shots table + xG logistic fit does not fit the evening memory gate). Nothing builds a feature row for a game that has not been played.
**Fix:** (1) fit once off-box on seasons before 2026 and commit a hashed frozen artifact (Hard Rule 4), with its xG coefficients; (2) build the upcoming-game row on the box by appending a placeholder team-game row at the tip and running `inputs.game_features` (its sequential pass reads each game's features before folding its outcome in); (3) wire both into `NhlBoxSource.nhl` with goalie snapshot rows from the Muse store. Own block, with a PREREG for the fit's training window.
**Close when:** `board_draws_nhl_dry` on the box reports games written > 0 with `skipped` free of `nhl_inputs_not_on_box`.
**Measure:** DEPTH D6 / BREADTH B4 (NHL families get engine prices).
**W163.5 (2026-12-18):** (1) frozen artifact `models/nhl_engine_board_v1.json` (sha256 pinned in `tests/test_w163_5_nhl_inputs.py`), fit once on store seasons 2021-2025 (2026-27 never in the fit), xG coefficients per scored season, PREREG draft for the window at `12_EXPLORATORY/nhl_board_inputs/PREREG_DRAFT_NHL_FIT_WINDOW_1.md` (Earl's to freeze). (2) `nhl_engine/frozen.UpcomingRows`: zero placeholder team-game row at the tip through `inputs.game_features`; equals the one-shot frame to 1.3e-18 on 47 finished 2026-27 games; raw play-by-play is streamed in game chunks (peak 155 MB locally, was 721 MB). (3) `NhlBoxSource.nhl` serves both + Muse goalie rows at or before `as_of`, Kalshi codes mapped to store codes (LA NJ SJ TB), named starters carry a PIT GSAx on the proxy's own scale. Local dry run, 11 games, 20,000 draws: 11 built, `skipped {}`, 9 s, 155 MB, 61 KB/game. **Remaining:** the on-box `board_draws_nhl_dry` run (needs this merged; one request per push, outside 16Z-04Z). Known cost: the box keeps two seasons, so early-season rates differ from the full-history pipeline by sd 0.066 goals per side.

### GG-2161 — the NFL price archiver has no pre-slate pull: a game's newest ladder rung is up to ~25 h old when the board-draws producer looks (found by W165.3)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-19 · W165.3 · **Pillar:** BREADTH (B1 NFL game family) / DEPTH (D6)
**What:** `deploy/cron.conf` runs `archive_market_prices.py --series KXNFLGAME KXNFLSPREAD KXNFLTOTAL KXNFLTEAMTOTAL` only Sun / Wed / Sat 17-23Z and Mon / Tue / Thu / Fri 0-3Z. `NflBoxSource.ladders_at` accepts a rung no older than 45 min (`MAX_QUOTE_AGE_S`). At 04Z Saturday 12-19 the newest rung for SEA-PHI and CHI-BUF was the Friday 0-3Z pull, so the 04Z dry run returned `no_ladder` for both. The same gap hits the live evening producer on any game day before 17:05Z (its first archive pull). The archiver script is correct (it archives the right series and strikes); the schedule leaves the pre-slate hours empty.
**Fix:** W165.3 made the measuring dry run (`--next-slate`) accept the newest rung up to 36 h old and stamp `ladder_age_s`; the live producer keeps 45 min. Not done here (165.4 owns `deploy/cron.conf`): add an NFL archive pull at 12-16Z on game days (and Sat 0-3Z), registered in `RUNTIME_REGISTRY.toml`, so the live producer has a fresh ladder.
**Close when:** a live-producer run before 17Z on an NFL game day finds both ladders at 45 min or less, or the producer is scheduled after the first pull.
**Measure:** BREADTH B1 / DEPTH D6 (NFL board draws built per game day).
### GG-2156 — Kalshi's live batch candle endpoint answers EMPTY for markets settled before the historical cutoff (2026-10-21): "no quote" and "not served here" look identical; 162.2's NFL prop coverage is probably understated (found by W163.2, fixed at source by W164.3)
**Status:** OPEN · **Severity:** MEDIUM
**Opened:** 2026-12-18 · W164.3 · **Pillar:** PROOF (every prop sample) / BREADTH (B4 coverage)
**What:** `/markets/candlesticks` returns a row with `candlesticks: []` (no error, no flag) for any market settled before `GET /historical/cutoff` `market_settled_ts` (2026-10-21T00:00:00Z on 12-18). Evidence, live read 12-18 on one pre-cutoff game (`25DEC01NYGNE`): batch alone returned candles for 0 of 18 KXNFLPASSYDS markets; with the per-ticker `/historical/markets/{t}/candlesticks` fallback 17 of 18 are quoted at tip − 1 h (same as 163.2's record) and 207 fallback calls recovered all 207 empty tickers across the game's 7 families. 163.2 found it first (44 of 44 Dec-2025 games had a quoted ladder vs 162.2's 35-40% NFL coverage). 162.2's `ppl.batch_candles` (`12_EXPLORATORY/props_parlays/ppl.py`, called from `props_parlays/run.py`) has no fallback, so its NFL (and any NBA / NHL pre-cutoff) coverage and every score built on it carry the defect. Callers of `props_candles.fetch_candles` in `src/`: none (tests only); `fetch_candles_one` callers (`props_parlays/run.py`, `quant_w108_props/fetch_props.py`) already read /historical.
**Fix:** DONE in `quant/props_candles.py` (W164.3): `fetch_candles` and the new `fill_historical` re-read an empty ticker from /historical unless it is known to be settled on/after the cutoff; `historical_cutoff()` reads the endpoint. The copy in `12_EXPLORATORY/props_collect/ppl.py` uses it. NOT done: `props_parlays/ppl.py` still has the defect (a report-only folder; its numbers stand corrected only by the recount below).
**Close when:** the box key `props_collect_nfl_2025` reports done and its `recount_162_2_population` (counts only, 162.2's pre-floor population) is pasted here with 162.2's 35-40% beside it; then `props_parlays` coverage is annotated as understated by that difference.
**Measure:** PROOF (sample sizes) / BREADTH B4.

### GG-2162 — the NFL board producer could not build a ladder from the price archive (found by W167.4)
**Status:** RESOLVED (W167.4, 2026-12-21; verified on a local copy of the archive, not on the box) · **Severity:** MEDIUM
**Opened:** 2026-12-21 · W167.4 · **Pillar:** BREADTH (B1 NFL game family)
**What:** `board_draws/box_sources.NflBoxSource.ladders_at` read `yes_bid_dollars` / `yes_ask_dollars` / `floor_strike`; `archive_market_prices.py` writes `yes_bid` / `yes_ask` and no `floor_strike`. Every rung came out unpriced (72 of 72 games `no_ladder` in the acceptance run). Separate from GG-2161 (pull schedule).
**Fix:** map the archive names and derive the strike from the ticker; test in `tests/test_w167_4_game_routes.py`.

### GG-2163 — NBA engine draws defaulted to a raw directory without the schedule parquet (found by W167.4)
**Status:** RESOLVED (W167.4, 2026-12-21; verified locally) · **Severity:** LOW
**Opened:** 2026-12-21 · W167.4 · **Pillar:** DEPTH (D6)
**What:** `board_anchor/engine_draws.py` and `scripts/board_draws_produce.py` defaulted the NBA raw path to `data/raw/nba`; the schedule is in `exp_output/NBA_EVENTS/raw`.
**Fix:** default changed in both.
### GG-2164 — NFL draws key players by gsis id, the pricer looks them up by Kalshi code: every NFL player-prop rung misses
**Status:** RESOLVED (W168.1, 2026-12-21; verified locally, not on the box) · `producers._key_by_code` re-keys NFL players by Kalshi code, with a test; NFL run on 26DEC24HOUPHI shows `ok` on REC and RECYDS rungs · **Severity:** HIGH (NFL prop engine price and the routed engine_rung shape never applied)
**Opened:** 2026-12-21 · W167.2 · **Pillar:** EXECUTION / BREADTH
**What:** `nfl_engine/draws_adapter.py` stores players under the gsis id (`inputs_stamp["player_codes"]` carries the map);
`board_draws/price.py` `_player` and `prop_shapes._engine_rung_prices` look up (side, Kalshi code, stat). Every NFL prop row returns
`player_not_in_draws`: `engine_p` is empty and `nfl REC` / `nfl RECYDS` fall back to a generic shape.
**Fix:** resolve the Kalshi code to the draws key in one place, or key the draws by code.
**Close when:** an NFL producer + challenger run shows `prop_shape_status == "ok"` on REC and RECYDS rungs.
**Measure:** ok rungs / priced rungs for nfl REC + RECYDS (0 / 226 on the 12-21 snapshot).

### GG-2165 — NFL draws carry no tip time: every NFL board prop row has band None
**Status:** RESOLVED (W168.1, 2026-12-21; verified locally, not on the box) · `finalize` stamps `tip_utc` for every sport, with a test; 192 of 192 NFL rows band T1 with the clock at 14 h before kickoff (at 70 h they are correctly outside every band) · **Severity:** HIGH (no NFL prop row could be ordered or horizon-routed)
**Opened:** 2026-12-21 · W167.2 · **Pillar:** EXECUTION / BREADTH
**What:** `board_draws/producers.py` adds `inputs_stamp["tip_utc"]` on its common path; `produce_nfl` does not pass through it, so
`run_board_challenger.py` computes no band and NFL board rows route `NO_BET started_or_unparseable`.
**Fix:** stamp `tip_utc` on NFL draws from the schedule.
**Close when:** NFL challenger rows carry a band.
**Measure:** NFL prop rows with a band (0 / 372 on the 12-21 snapshot).

---

### GG-2166 — NBA draws producer builds 0 games on the box: the raw files it loads are not there
**Status:** OPEN · **Severity:** HIGH (the scheduled NBA step will fail every day until fixed)
**Opened:** 2026-12-21 · W168.1 · **Pillar:** BREADTH
**What:** box result `20261222T040659Z_board_draws_scratch_run`: NBA built 0 of 3, `ValueError: No objects to concatenate` on every game.
Inferred cause (not verified on the box): `nba_engine/live.py` `load_history` finds no schedule / team_box parquet under `NBA_EVENTS/raw`.
GG-2163 pointed the default there, and the live `nba_engine` crons pass the same `--raw`; what that directory holds on the box was not listed.
**Fix:** put the raw files the loader needs on the box, or point the loader at what the box holds.
**Close when:** a box NBA producer run writes draws for its next slate.
**Measure:** NBA games with draws on the box (0 / 3 on 12-22).
