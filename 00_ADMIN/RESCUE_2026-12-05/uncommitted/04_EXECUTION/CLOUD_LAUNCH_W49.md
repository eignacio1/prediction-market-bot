# Wave 49 — cloud launch commands

Paste each command into its own new terminal tab. Each one starts a separate cloud session for one block.
Paste the whole thing at once: it starts with `cd` and ends with the line containing only `)"`.

**Generic form (save this one to your notes):**

```bash
cd "/Users/earlignacio/Documents/Claude/Projects/Prediction Markets" && claude --cloud "$(cat <<'BLOCK_EOF'
PASTE THE TASK TEXT HERE
BLOCK_EOF
)"
```

The short form also works for a one-line task with no quotes in it:

```bash
cd "/Users/earlignacio/Documents/Claude/Projects/Prediction Markets" && claude --cloud "your task description"
```

---

## 49.1 — Land NFL + MLB, write the arming script

```bash
cd "/Users/earlignacio/Documents/Claude/Projects/Prediction Markets" && claude --cloud "$(cat <<'BLOCK_EOF'
CLOUD BLOCK 49.1 -- LAND NFL + MLB SHADOW CODE ON MAIN; WRITE THE ARMING SCRIPT.
TIME BUDGET: about 30 minutes. Hard stop at 45, at a pushed boundary, with a short handoff.

YOU ARE A CLOUD SESSION. You reach GitHub and package registries only. You CANNOT reach the VPS
(no SSH), the Kalshi API, the NHL API, or the operator's Mac. Do not try. If a step needs them,
write down what the next LOCAL session must do and move on.
FIRST: git fetch origin; work from origin/main's tip; confirm you can push (for example
git push --dry-run origin HEAD:refs/heads/probe-49-1). If push is refused, STOP and report the exact
refusal -- do not do work that cannot land.

Repository: eignacio1/prediction-market-bot. Read CLAUDE.md. Run session-start Steps 0-3 (the VM is
your isolation; no worktree needed). Step 4 needs the VPS: skip it and say so.
Claim IDs at run time with scripts/claim_session.sh; re-verify after any retry (GG-322). Already
claimed: T-621..T-636, GG-357..GG-398. A premise in this block is a claim to verify, not a fact.

YOUR PLAN: 11_MEMORY_HANDOFF/SESSION_HANDOFF_20261003_0020.md on main (48.1's handoff).
  - NFL work rebased onto main: origin/session/exp037-nfl-land-rebased-0e (1a98cf7). Suite NOT run.
  - MLB model/runner/pre-registration, ADR-0070 doc, and the --include-postseason flag are commits
    a90b506, 9d2e5b7, 552d692, 574b85e on origin/session/20261002T222218Z-fly-nfl-pregame.

DELIVERABLE 1 -- LAND, ONE PUSH, ONE SUITE RUN.
  git checkout -B land origin/session/exp037-nfl-land-rebased-0e; rebase onto current origin/main;
  cherry-pick the four commits; relax the MLB NOT_IMPLEMENTED pin in
  tests/test_market_type_registry.py (~line 102) only as far as the cells already flipped; run the
  FULL suite ONCE; push to main. If the MLB part is red and NFL is green, land NFL alone and report
  MLB -- do not debug past your budget. Paste the main SHA and the suite summary line.
  Landing green shadow code is plumbing under the operator's standing framing. ADR-0070 lands as a
  PROPOSED document; accepting it is the operator's.

DELIVERABLE 2 -- scripts/arm_shadow_crons.sh, FOR THE NEXT LOCAL SESSION (it cannot run here).
  Over ssh prediction-market-vps, in /opt/prediction-market-bot:
  a) print git log --oneline HEAD..origin/main and the changed files;
  b) REFUSE (non-zero exit, listing the offending files) if any changed file reachable by a running
     service or an existing cron job is outside an additive allowlist (pregame_shadow/, nfl/mlb/nhl
     shadow modules, models/, deploy/, docs/, tests/, 05_RESEARCH_EXPERIMENTS/, 11_MEMORY_HANDOFF/);
  c) otherwise git merge --ff-only origin/main;
  d) dry-run every line in deploy/cron_exp037_pregame_shadow.conf and stop on any failure;
  e) back up the crontab, then install the block between BEGIN/END markers idempotently, never
     touching any other line; print crontab -l and when each line next fires.
  It restarts NO service and never edits the existing T1 MLB cron line. Unit-test (b) and (e)
  offline with fixtures. Land it.

DELIVERABLE 3 -- REPORT. Short results summary: main SHA, suite line, what landed, contract.py's
  SHA on main (NHL needs it), the exact one-line local command for arm_shadow_crons.sh, and GAPS
  FOUND (paste 47.2's list from SESSION_HANDOFF_20261002_2357.md as-is; no re-investigation).

DO NOT:
  - Try to reach the VPS, Kalshi, the NHL API or the operator's Mac.
  - Install, run or schedule anything. Edit the existing T1 MLB cron line. Restart anything.
  - Score any cell. Touch sizing, kelly_fraction, any pool, position or order path.
  - Land red work. Accept ADR-0070.
  - Write GOVERNANCE_GAP_LOG.md or DECISION_LOG.md (49.3), or dashboard or nhl_* files.
  - Submit any order against the production Kalshi account or with real funds. Demo only, always.
  - Bypass, disable or work around a permission control. Record the exact refusal and hand back.
BLOCK_EOF
)"
```

---

## 49.2 — Dashboards

```bash
cd "/Users/earlignacio/Documents/Claude/Projects/Prediction Markets" && claude --cloud "$(cat <<'BLOCK_EOF'
CLOUD BLOCK 49.2 -- DASHBOARDS: LAND 48.3's FIXES AND PROVE BOTH PAGES RENDER.
TIME BUDGET: about 30 minutes. Hard stop at 45, at a pushed boundary, with a short handoff.

YOU ARE A CLOUD SESSION. You reach GitHub and package registries only. You CANNOT reach the VPS
(no SSH, no tunnel, no restart), the Kalshi API, or the operator's Mac. Do not try.
FIRST: git fetch origin; work from origin/main's tip; confirm you can push (git push --dry-run
origin HEAD:refs/heads/probe-49-2). If push is refused, STOP and report the exact refusal.

Repository: eignacio1/prediction-market-bot. Read CLAUDE.md. Run session-start Steps 0-3; skip
Step 4 (VPS) and say so. Claim IDs at run time; re-verify after any retry (GG-322).

CONTEXT -- verify, do not assume:
  - The operator's two dashboards: the Live Terminal (/ , full-black, Bloomberg-style, his only
    live view of the bot) and the project view (/project). Both served by scripts/web_dashboard.py;
    "Live Terminal.html" must stay byte-identical to the embedded _HTML (a drift test enforces it).
  - 47.1 deployed both and verified them only in a JavaScriptCore stub DOM, never a real browser.
  - 48.3 (T-621) pushed fixes and browser-check scripts to
    origin/session/20261003T000917Z-eyes-and-nhl (59f7f78) -- NOT on main. Read its handoff.
  - The rule the pages must never break: no number on the live page unless it was read from a live
    source; with no data the page says NOT LIVE.

DELIVERABLE 1 -- LAND 48.3's WORK. Review 59f7f78 against main; land it if its tests pass
  (targeted tests for scripts/; the full suite only if src/ is touched).

DELIVERABLE 2 -- RENDER BOTH PAGES IN A HEADLESS BROWSER, HERE.
  Run scripts/web_dashboard.py locally in this VM against FIXTURE data that mirrors every file
  /api/data and /project read (portfolios, NHL/NFL/MLB shadow ledgers in the pregame_shadow row
  schema, registry via import). Fixtures live under tests/ and are obviously fixtures -- never on
  the live path. Get a browser: pip install playwright and python -m playwright install chromium;
  if the network allowlist refuses the download, try the preinstalled chromedriver; if neither
  works, record the exact refusal and fall back to a DOM-level check, saying plainly that no real
  browser ran.
  For / and /project: full-page screenshot, every JS console error, every failed request, time to
  first data render. Then stop the server and confirm the page goes NOT LIVE instead of freezing
  on old numbers. Fix every defect with a test; land.

DELIVERABLE 3 -- REPORT. Short results summary with the screenshots (commit them under
  exp_output/dashboard_checks/, or their sha256 if large), errors before and after, fixes, and the
  exact steps the next LOCAL session must do: deploy, restart pmbot-web-dashboard only (standing
  authorization), and re-check against the RUNNING process.

DO NOT:
  - Try to reach the VPS or restart anything. Deployment is the next local session's job.
  - Put any number on the live path that is not read from a live source.
  - Edit market_type_registry.py, pregame_shadow/ or nhl_*. Write GOVERNANCE_GAP_LOG.md or
    DECISION_LOG.md (49.3).
  - Land red work. Touch sizing, kelly_fraction, any pool, position or order path.
  - Submit any order against the production Kalshi account or with real funds. Demo only, always.
  - Bypass, disable or work around a permission control. Record the exact refusal and hand back.
BLOCK_EOF
)"
```

---

## 49.3 — The record

```bash
cd "/Users/earlignacio/Documents/Claude/Projects/Prediction Markets" && claude --cloud "$(cat <<'BLOCK_EOF'
CLOUD BLOCK 49.3 -- THE RECORD: REGISTER EVERYTHING OWED; LAND THE NHL PRE-REGISTRATION.
TIME BUDGET: about 30 minutes. Hard stop at 45, at a pushed boundary, with a short handoff.

YOU ARE A CLOUD SESSION. You reach GitHub and package registries only. You CANNOT reach the VPS,
the Kalshi API, the NHL API, or the operator's Mac. Do not try.
FIRST: git fetch origin; work from origin/main's tip; confirm you can push (git push --dry-run
origin HEAD:refs/heads/probe-49-3). If push is refused, STOP and report the exact refusal.

Repository: eignacio1/prediction-market-bot. Read CLAUDE.md. Run session-start Steps 0-3; skip
Step 4 (VPS) and say so. You are the ONLY block this wave that writes GOVERNANCE_GAP_LOG.md and
DECISION_LOG.md. Registration only -- no investigation, no code changes.

IDs: 48.2 (T-632) claimed T-632..T-636 and GG-357..GG-398 but registered nothing
  (11_MEMORY_HANDOFF/SESSION_HANDOFF_20261003_W48_2.md). Use that range only if SESSION_CLAIMS.md
  shows it is still unused and the claim can carry to you; otherwise claim fresh with
  scripts/claim_session.sh. Verify every number unique across git log --all and both gap-log files
  (scripts/lib/gg_id_uniqueness_check.py).

DELIVERABLE 1 -- LAND origin/exp036-prereg-2026-10-02 (the NHL pre-registration, pushed alone
  before any scoring) onto main UNCHANGED. Paste the SHA.

DELIVERABLE 2 -- REGISTER, one line of evidence each, deduplicated against GG-329..GG-356 and
  against each other:
  - EXP036_NHL_PREGAME_SHADOW_RESULTS_2026-10-02.md, GAPS FOUND (9);
  - the EXP-037 D0 harvest report's gaps, and SESSION_HANDOFF_20261002_2357.md's list (on branch
    origin/session/20261002T222218Z-fly-nfl-pregame);
  - 47.1's DECISION_LOG "Q6 concerns" entry;
  - 48.1's handoff (SESSION_HANDOFF_20261003_0020.md), 48.2's handoff gaps (vps_job's rate cap is
    recorded, not enforced; claim ranges that share an endpoint collide), and 48.3's handoff on
    origin/session/20261003T000917Z-eyes-and-nhl;
  - NHL's bivariate-Poisson model departs from ADR-0004 the same way ADR-0070 does: register it as a
    gap that points at ADR-0070's decision. Do not write a second ADR.
  - The stale-lock cause: the Cowork strategic window's sandbox can create but not delete files in
    the shared tree, so its git status left .git/index.lock behind (it caused the 3-day lock that
    blocked Wave 45). The window now uses read-only git (--no-optional-locks). Register it.

DELIVERABLE 3 -- LOG. ADR-0070's register row if 49.1 has landed the file by your close (say so if
  not). One DECISION_LOG entry: Wave 48's outcome from the three handoffs, and that work moved to
  Claude cloud sessions on 2026-10-02 at ~17:20 PT, with the VPS unreachable from them.

DELIVERABLE 4 -- REPORT. Short results summary: SHAs, every GG registered with its source, and
  anything you could not register inside the budget.

DO NOT:
  - Investigate, fix or edit code. Register and log only.
  - Try to reach the VPS, Kalshi, the NHL API or the operator's Mac.
  - Edit the NHL pre-registration while landing it.
  - Pre-assign or reuse an ID you have not verified.
  - Submit any order against the production Kalshi account or with real funds. Demo only, always.
  - Bypass, disable or work around a permission control. Record the exact refusal and hand back.
BLOCK_EOF
)"
```
