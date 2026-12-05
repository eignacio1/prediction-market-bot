## ⬜ WAVE 33 — TEST THE THESIS, VERIFY THE COHORT

---

# 33.1 — THE T4 LATENCY THESIS · DOES THE MARKET ACTUALLY LAG? · STANDARD

```
Run the CLAUDE.md session-start protocol in full, INCLUDING Step 4. Paste outputs.
scripts/new_session_worktree.sh "t4-latency-thesis"
Claim your own IDs at run time (GG-236); verify uniqueness across `git log --all` (GG-256).
*** WORK FROM origin/main. PUSH AFTER EACH DELIVERABLE. ***
*** YOU DO NOT OWN GOVERNANCE_GAP_LOG.md OR DECISION_LOG.md. 33.2 owns them. ***
*** Record gap candidates in your own results file for 33.2 to register. ***

TIER: STANDARD. This is the most load-bearing untested claim in the project.

T4's entire thesis, stated in CLAUDE.md: "prediction markets are slow to incorporate live in-game
state... the market price lags behind the true updated probability... the market hasn't updated
yet, the bot has." Every T4 band, the 11-sub-band decomposition, and T4M-PROJ's ACTIVE status rest
on it. **It has never been measured.** This block measures it, and needs no bets, no fills, no
settlements and no ledger -- so its result survives whatever 33.2 finds about the ledger.

THE INSTRUMENT. `logs/t4_mlb_cycle_log.jsonl` on the VPS. Pull it fresh -- the local mirror
`logs/.vps_t4_mlb_cycle_log_cache.jsonl` stops at 2026-08-07 and must NOT be used as the source.
Every row carries, at a measured ~60s cadence (p10 56s / median 60s / p90 65s):
  ts, ticker, p_t4 (model prob), mip (market implied prob), vig, gross_edge, net_edge,
  h_so_far, ab_so_far, ab_remaining, inning, batting_slot, ba_l10, threshold, game_date
Both the model's probability AND the market's price AND the game state, side by side, per cycle.
In a 400k-row sample of the stale mirror, 9.8% of consecutive same-ticker pairs carried a game-
state change -- thousands of events. Re-derive that rate on the fresh pull; do not reuse it.

DELIVERABLE 1 -- PRE-REGISTER, PUSH, THEN COMPUTE. IMMUTABLE ONCE PUSHED.
  Write and push BEFORE any analysis: the exact event definition, the test statistics, the horizons,
  and what result you will call THESIS SUPPORTED / NOT SUPPORTED / INCONCLUSIVE. Include your
  handling of the two confounds named in D3. Do not relabel any of it afterwards.

DELIVERABLE 2 -- THE DIRECT TEST: does `mip` move AFTER a state change, or was it already there?
  Define a state-change event on a single ticker's time-ordered series (h_so_far increments,
  ab_so_far increments, inning advances -- report these separately, they are not the same event).
  For each event at time T, measure `mip` and `p_t4` at T and at T+1, T+2, T+3, T+4 cycles
  (~60/120/180/240s). Report the mean and distribution of `mip` movement per horizon, split by
  event type and by direction of the model's implied update.
  *** State the resolution limit in the results, prominently: this instrument measures lag at the
  ~60s cadence the bot itself evaluates on. If the market updates in 10 seconds, this test reports
  "already updated by the next sample" -- which is itself decisive, because a lag the bot cannot
  observe at its own cycle rate is a lag the bot cannot trade. Do not present that as a null. ***

DELIVERABLE 3 -- THE SHARP TEST: does our own edge signal predict the market's NEXT MOVE?
  This is the cleanest formulation of the thesis and it requires no outcomes at all.
  If the market lags and the model is ahead of it, then `gross_edge` at time T (= p_t4 - mip)
  should PREDICT the subsequent movement of `mip` from T to T+k. Regress (or bin) forward
  `delta_mip(T to T+k)` on `gross_edge(T)`, for k = 1..4 cycles. Report slope, se, and clustering by game
  and by ticker -- rows within a ticker are not independent and must not be treated as such.
  **Both confounds must be addressed explicitly, not mentioned and dropped:**
   (a) MEAN REVERSION. A large `gross_edge` may be a transient `mip` dislocation that simply
       reverts, which looks like "market moves toward model" with zero model skill. Distinguish
       "mip converges toward p_t4" from "mip reverts toward its own trailing mean" -- run both and
       report both slopes. If reversion explains it, say so plainly.
   (b) SHARED INFORMATION. `p_t4` and `mip` are both functions of overlapping public state, so
       correlation is expected. The thesis needs `gross_edge` to predict mip's FORWARD move, not
       merely to co-move. Say which one your statistic actually measures.

DELIVERABLE 4 -- SEGMENT IT, BECAUSE "T4" IS NOT ONE THING.
  Report the D3 result split by inning bucket, by `ab_remaining`, by price stratum (`mip` band),
  and by threshold. The thesis may hold in some regimes and not others -- that is a more useful
  answer than a single pooled number, and it is directly actionable for band design.

DELIVERABLE 5 -- WRITE IT UP AS EVIDENCE, AND STATE WHAT IT DOES NOT ESTABLISH.
  `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/`. Include: the pre-registration, every statistic with
  n / se / clustering unit, the resolution-limit caveat from D2, both confound results from D3, the
  segmentation, and an explicit list of what was NOT checked. A supported thesis here still does
  not establish that the lag is large enough to clear costs -- 32.1 measured that 71.5% of the 765
  approvals flip to rejected at median spread. Name that tension; do not resolve it.

DO NOT: use the stale local cycle-log mirror as the data source. Pull fresh from the VPS.
DO NOT: touch any portfolio/ledger file, or use settled outcomes -- this test needs none, and the
  ledgers are under audit by 33.2 this wave.
DO NOT: change kelly_fraction, a cell status, a band definition, or any constant.
DO NOT: recommend retiring or promoting T4 or any sub-band on this result. Report the measurement.
DO NOT: restart a service, submit an order, or modify a price-capture window.
DO NOT: write GOVERNANCE_GAP_LOG.md or DECISION_LOG.md -- 33.2 owns them.
DO NOT: touch governance tooling, hooks, or the operator console -- 33.3 owns those.

SCOPE FENCE: one new analysis module under `scripts/`, its own `exp_output/` dir, a results summary
under `05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/`, and read-only pulls from the VPS.

REPORT BACK: the pre-registration as pushed; fresh-pull row count, date span and re-derived
state-change rate; D2's per-horizon mip movement by event type with the resolution caveat stated;
D3's forward-prediction slopes WITH both confound results; the D4 segmentation; and your verdict
against the pre-registered labels -- plus an explicit list of what this does not establish.
```

---

# 33.2 — IS THE 765 REAL? · LEDGER INTEGRITY · STANDARD

```
Run the CLAUDE.md session-start protocol in full, INCLUDING Step 4. Paste outputs.
scripts/new_session_worktree.sh "ledger-integrity-audit"
Claim your own IDs at run time (GG-236); verify uniqueness across `git log --all` (GG-256).
Gap-log entry as your FIRST pushed commit.
*** WORK FROM origin/main. PUSH AFTER EACH DELIVERABLE. ***
*** YOU OWN GOVERNANCE_GAP_LOG.md AND DECISION_LOG.md THIS WAVE. ***

TIER: STANDARD.

ONE DELIVERABLE, stated plainly: **establish whether recorded positions represent real trades.**

Two independent HIGH findings now say the ledger misrepresents reality:
  GG-295 -- 42 NFL rows' thresholds were written by an unidentified actor, no commit anywhere in
    repo history, falsely attributed to T-562.
  GG-297 -- 139 of 140 T4M-PROJ positions marked OPEN (all dated 2026-09-22) are `canceled` /
    zero-fill at Kalshi. Only 1 carries a genuine fill.
And T4M-PROJ's 765-row epoch-12 clean cohort is **the only scorable cohort in the project.** Every
calibration figure the project has -- including T-565's reproduced model-vs-market result -- is
computed from it. T-565 reproduced that result by re-reading the same ledger, which cannot detect
this class of problem. **If the 765 contains phantoms, the project's one real finding is unsound.**

DELIVERABLE 1 -- APPLY GG-297'S TEST TO THE COHORT THAT MATTERS.
  GG-297 was found on 2026-09-22 open positions. Run the same check against all 765 epoch-12
  T4M-PROJ closed rows: for each, what does Kalshi's own order/fill record say actually happened?
  Report: confirmed filled, confirmed canceled/zero-fill, and NOT RETRIEVABLE as three separate
  counts -- never collapse "cannot verify" into "verified." If Kalshi's retention window does not
  reach back to 2026-07-31..08-13, say so explicitly and report exactly how far back it does reach;
  that boundary is itself the finding and must be stated, not worked around.
  Pass `authenticated=True` on every portfolio/order read -- `_get()` defaults to
  `authenticated=False`, which resolves to PRODUCTION regardless of BOT_ENV (T-556, unfixed).

DELIVERABLE 2 -- IF PHANTOMS EXIST IN THE 765, SIZE THE DAMAGE. DO NOT REPAIR ANYTHING.
  How many, on which game-dates, and what happens to T-565's headline figures when they are
  excluded -- Brier, ECE, market Brier, the paired diff, and the day-clustered t.
  Recompute using T-565's committed script (`scripts/t565_calibration_model_vs_market.py`) and its
  pre-registered construction, unchanged, so the before/after is comparable.
  **Report the delta. Do not edit the ledger, do not exclude rows from the live cohort, do not
  restate the clean_n.** GG-228 applies: no repair of a derived file before provenance is settled,
  and the repair decision is the operator's.

DELIVERABLE 3 -- NFL: WHICH MODEL WROTE THE 20 SETTLED ROWS? This was ported from 31.2 and dropped.
  `run_t1_nfl_game_market.py::main(model=None)` defaults to `StubNFLForecastModel`
  (`PROVENANCE = "STUB ... NOT a trained model, GG-255"`). Nothing in `src/`, `scripts/` or
  `deploy/` passes `EXP027NFLForecastModel` into it; `web_dashboard.py` reads EXP-027's provenance
  string as a DISPLAY LABEL ONLY and never instantiates the model. There is no NFL cron entry, so
  every run was launched by hand and the model argument is not recoverable from the repo.
  Establish it from the rows themselves, the audit log, or the run history -- or state plainly that
  it is unrecoverable. **If it cannot be established, the 20 settled rows and the 22 still-open
  ones are QUARANTINED from G6 evidence, NFL calibration and any clean_n** -- record that as a
  standing constraint in the gap log, not as a one-session note.

DELIVERABLE 4 -- SAY WHAT THE PROJECT'S EVIDENCE BASE ACTUALLY IS, AS OF NOW.
  One table: every cohort the project might score (T4M-PROJ 765, NFL T1 20 settled / 22 open, T1
  MLB, T2, NBA), its verified/unverified/quarantined status after D1-D3, and one line on why.
  This becomes the reference the calibration track cites instead of re-deriving it each wave.
  Update GG-295, GG-297 and GG-298 with what this session established. Register anything new.
  Clear the gap-candidate backlog handed over by 33.1 and 33.3.

DO NOT: repair, edit, backfill, exclude or re-stamp any ledger row. This block is diagnosis only.
DO NOT: mark GG-295 resolved -- actor provenance is not this block's scope and content provenance
  is not actor provenance.
DO NOT: restate `clean_n` anywhere, or change a cell status, kelly_fraction, or constant.
DO NOT: manufacture a position, row, cohort member or outcome; do not infer a fill from a local
  status field alone -- that is exactly the defect under audit.
DO NOT: restart a service, submit an order, or modify a price-capture window.
DO NOT: touch `scripts/` analysis modules or `exp_output/` belonging to 33.1, or governance tooling
  belonging to 33.3.

SCOPE FENCE: read-only ledger and Kalshi order-record access, T-565's existing script run
unchanged, a results summary, GOVERNANCE_GAP_LOG.md, DECISION_LOG.md.
Self-serialising close-out: re-read both logs fresh against HEAD immediately before writing --
33.1 and 33.3 are running concurrently.

REPORT BACK: the three-way count (filled / canceled / not-retrievable) across the 765 with Kalshi's
actual retention boundary stated; the recomputed T-565 figures with phantoms excluded and the
delta; the NFL provenance verdict or an explicit unrecoverable finding plus the quarantine record;
and the evidence-base table. State plainly whether the project's one real calibration finding
still stands.
```

---

# 33.3 — BUILD THE RETIREMENT MECHANISM · WARN-ONLY · SHORT

```
Run the CLAUDE.md session-start protocol in full. Paste outputs.
scripts/new_session_worktree.sh "retirement-mechanism"
Claim your own IDs at run time (GG-236); verify uniqueness across `git log --all` (GG-256).
*** WORK FROM origin/main. PUSH AFTER EACH DELIVERABLE. ***
*** YOU DO NOT OWN GOVERNANCE_GAP_LOG.md OR DECISION_LOG.md. 33.2 owns them. ***

TIER: SHORT. One deliverable: make retirement a machine step instead of a person remembering.

The diagnosis: every artifact in this project has an automated, enforced CREATION path and a
manual, remembered RETIREMENT path. `claim_session.sh` reserves IDs atomically with rebase-retry.
Gap registration is mandatory and checked. Creation is mechanical; retirement is memory. That
worked when the project was navigable and does not survive 12 departments and 138 gaps.

*** SHIP WARN-ONLY. DO NOT EXECUTE THE ARCHIVE MOVE THIS SESSION. *** 33.2 owns the gap log this
wave and is actively writing it. Build the tooling, prove it on a COPY, leave the live log
untouched. The first real run is a later wave's call.

DELIVERABLE 1 -- `scripts/retire_resolved_gaps.py`, and prove it on a copy only.
  Moves every live-log entry whose Status token is resolved-class, VERBATIM, into
  `GOVERNANCE_GAP_LOG_ARCHIVE.md`. Must handle the format drift that already exists: bare
  `RESOLVED`; dated variants (`RESOLVED (2026-09-11)`, `RESOLVED 2026-08-28 (T-502)`,
  `RESOLVED (2026-09-11, code+migration)`); `CLOSED-AS-ARTIFACT`; and at least one entry whose
  Status value runs to a full paragraph. Idempotent. Archive stays append-only; entries never
  return. `PARTIALLY RESOLVED` / `PARTIAL RESOLVE` / `LIKELY RESOLVED` / `IN PROGRESS` /
  `PLAN ACCEPTED` / `ACCEPTED UNCERTAINTY` / `WATCH ITEM` are STAY tokens -- they are NOT
  resolved-class and must not be moved. Get that list right; it is the whole safety margin.
  Run it against a COPY of the live log. Report what it WOULD move, entry by entry, and diff the
  copy to prove nothing but whole entries moved.

DELIVERABLE 2 -- the assertion that would have caught this on day one.
  Add to `.claude/hooks/governance_scan.sh`: the live log must contain ZERO resolved-class
  statuses. **Warn-only this session** -- print loudly, do not fail the scan, do not gate anything.
  Note in the script's own comments the criterion for promoting it to hard-fail later.

DELIVERABLE 3 -- teach the console to see retirement debt.
  `generate_operator_console.py`: add a resolved-class filter (`classify()` currently has NONE, so
  every live-log entry is bucketed blocked/broken/accruing and resolved entries render as
  "accruing" -- this is why it reported 133 open against a real 94 on 2026-09-22).
  Then add **Section 0 -- "Overdue for retirement"**, a roll-up across all twelve departments:
  unarchived resolved gaps; merged-but-undeleted branches; prunable worktrees; ADRs/APRs whose own
  file reads ACCEPTED but which have no `APPROVALS_REGISTER.md` row (ADR-0063 and APR-0035 are
  live examples); and session claims with no closure row. One number the operator reads weekly.

DELIVERABLE 4 -- close the two loops that already exist but only run one way.
  (a) `sweep_stray_branches.sh` already runs as `/session-end` Step 9 -- extend it to also delete
      merged remote AND local branches (`git branch -d`, NEVER `-D`; if `-d` refuses, the branch is
      not merged -- leave it and report) and to `git worktree prune`.
  (b) `check_register_parity.py` checks one direction only. Add the reverse: any ADR/APR file whose
      own status reads ACCEPTED must have a register row. This is why ADR-0063 is invisible to it.

DO NOT: run the archive move against the live `GOVERNANCE_GAP_LOG.md`. Copy only, this session.
DO NOT: write GOVERNANCE_GAP_LOG.md or DECISION_LOG.md at all -- 33.2 owns them and is writing
  them concurrently. Record your own findings in your results file for 33.2 to register.
DO NOT: change any gap's status, close anything, or judge whether work is finished. This mechanism
  FILES things already marked done. Retirement is filing, never adjudication.
DO NOT: make the new assertion hard-fail, or gate any existing check on it, this session.
DO NOT: delete any UNMERGED branch (17 outstanding, operator-routed, Hard Rule 11).
DO NOT: touch ledgers, `exp_output/`, or 33.1's analysis modules.

SCOPE FENCE: `scripts/retire_resolved_gaps.py` (new), `scripts/generate_operator_console.py`,
`scripts/sweep_stray_branches.sh`, `scripts/check_register_parity.py`,
`.claude/hooks/governance_scan.sh`, their tests, and a short results note.

REPORT BACK: the entry-by-entry list the retire script WOULD move from a copy, with the stay-token
list you implemented; the copy diff proving only whole entries moved; the warn-only assertion's
output against the live log today; the console's new Section 0 rendered, with its twelve-department
roll-up counts; and the two extended loops with evidence each works.
```

---

