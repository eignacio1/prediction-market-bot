# W174.6 hygiene: every scaffolding folder up to date (2026-12-23)

*PLUMBING (operator 12-23). Methods M11, M10, M13, M14. No frozen test or scorer touched, nothing deleted, ADRs not edited.*

## Expert sheet
- Discipline: records and controls audit (M11), with repo security (M13).
- Terms: true = matches code or a dated source today; wrong = contradicts one; superseded = a named newer record replaces it; history = a dated record that should not change.
- Method: trace each live claim to code, registry or a dated record. Rejected: age-based re-dating (a date is not a check).
- Evidence standard: a second person finds the same source from the line (M10).
- Reference class: a small desk's go-live file (`G6_GATE_CHECKLIST.md`); public repos with deploy access.
- Failures likely here: checklist signed from documents, not the running system; two pages that disagree unranked; a date refreshed unchecked.
- Data: repo and git history. Lack: box readback (none taken). Proxy: committed `BOX_TASKS/results/`.
- Web: one search ([Ideagen document control](https://www.ideagen.com/thought-leadership/blog/document-control-best-practices-for-audit-readiness): log the review even when nothing changed). Nothing better than M11.

## Inventory (taken before any edit)

Before: 127 tracked files: 22 true, 28 wrong, 9 superseded, 68 history.
"Wrong until checked" counts as wrong. Verdicts for dated records say what the file is, not that each line was re-proved.

| File | Verdict before |
|---|---|
| `00_ADMIN/ACCESS_REQUESTS.md` | wrong (ACC-0002 listed both granted and pending) |
| `00_ADMIN/APPROVALS_REGISTER.md` | wrong (next-review trigger 'after VPS provisioning' long past; entries true) |
| `00_ADMIN/APR-0017_g6-multi-dimensional-evidence-standard.md` | history (dated decision record) |
| `00_ADMIN/APR-0019_g6-evidence-per-bucket-amendment.md` | history (dated decision record) |
| `00_ADMIN/APR-0022_segmented-band-promotion-thresholds.md` | history (dated decision record) |
| `00_ADMIN/APR-0023_mlb-g1-kill-switch-drill.md` | history (dated decision record) |
| `00_ADMIN/APR-0024_g6-sample-adequacy-n-star-rebase.md` | history (dated decision record) |
| `00_ADMIN/APR-0025_gg105-ba_l10-shrinkage-remediation.md` | history (dated decision record) |
| `00_ADMIN/APR-0026_mlb-native-monitoring-baselines.md` | history (dated decision record) |
| `00_ADMIN/APR-0027_nba-drawdown-reactivation-decision.md` | history (dated decision record) |
| `00_ADMIN/APR-0028_gg122-t2-vig-magnitude-decision-request.md` | history (dated decision record) |
| `00_ADMIN/APR-0029_gg045-kalshi-depth-capital-ceiling-decision-request.md` | history (dated decision record) |
| `00_ADMIN/APR-0030_gg105-h2-pt1-blended-shrinkage-prior.md` | history (DRAFT, never submitted) |
| `00_ADMIN/APR-0031_gg125-c7-drift-alarm-wiring.md` | history (DRAFT; its gap GG-125 RESOLVED by W59.1) |
| `00_ADMIN/APR-0032_sport-axis-first-class-attribute-nfl-band-naming-epoch-inheritance.md` | history (dated decision record) |
| `00_ADMIN/APR-0033_hyp010-inconclusive-routing-decision-request.md` | history (decision request as drafted; answer not traced here) |
| `00_ADMIN/APR-0034_t4-mlb-kalshi-client-none-while-gg203-unresolved-decision-request.md` | history (decision request as drafted; answer not traced here) |
| `00_ADMIN/APR-0035_pnl_gate_reachability_decision_request.md` | history (decision request as drafted; answer not traced here) |
| `00_ADMIN/APR-0036_t1_game_market_implicit_zero_vig_decision_request.md` | history (decision request as drafted; answer not traced here) |
| `00_ADMIN/ARCHITECTURE_OVERVIEW_ARCHIVE_2026-11-18.md` | history (verbatim archive) |
| `00_ADMIN/CHANGELOG.md` | superseded (DECISION_LOG and session handoffs; last entry 05-30) |
| `00_ADMIN/CLAUDE_MD_ARCHIVE_2026-11-11.md` | history (verbatim archive) |
| `00_ADMIN/COMMUNICATIONS_PLAN.md` | superseded (DOCTRINE section 7 wave model, ACTIVE_QUEUE) |
| `00_ADMIN/DECISION_ROUTING_ARCHIVE_2026-12-04.md` | history (verbatim archive) |
| `00_ADMIN/DOC_REGISTRY.toml` | wrong (7 entries STALE by scripts/doc_registry.py) |
| `00_ADMIN/EXECUTION_BANDS_ARCHIVE_2026-12-04.md` | history (verbatim archive) |
| `00_ADMIN/Enhanced Project Directory Template.txt` | history (founding template) |
| `00_ADMIN/GLOSSARY.md` | wrong (Block / Wave definitions) |
| `00_ADMIN/Iteration Process - Prediction Market Trading Bot.docx` | history (founding template) |
| `00_ADMIN/PROJECT_CHARTER.md` | history (founding charter, bannered 10-09) |
| `00_ADMIN/Princeton Protocol.txt` | history (founding template) |
| `00_ADMIN/Project Directory Compass OS Workflow.txt` | history (founding template) |
| `00_ADMIN/README.md` | true |
| `00_ADMIN/REGISTER_PARITY_EXEMPTIONS.txt` | true (check-script config) |
| `00_ADMIN/RULES_ARCHIVE_2026-12-21/CLAUDE_md_until_2026-12-21.md` | history (verbatim archive) |
| `00_ADMIN/RULES_ARCHIVE_2026-12-21/DOCTRINE_until_2026-12-21.md` | history (verbatim archive) |
| `00_ADMIN/RULES_ARCHIVE_2026-12-21/PREFLIGHT_TEMPLATE_until_2026-12-21.md` | history (verbatim archive) |
| `00_ADMIN/RULES_ARCHIVE_2026-12-21/README.md` | history (verbatim archive) |
| `00_ADMIN/RULES_ARCHIVE_2026-12-21/WINDOW_RULES_until_2026-12-21.md` | history (verbatim archive) |
| `00_ADMIN/RULES_ARCHIVE_2026-12-21/session-end_until_2026-12-22.md` | history (verbatim archive) |
| `00_ADMIN/STAKEHOLDERS_RACI.md` | true (roles) |
| `00_ADMIN/STRATEGY_OVERVIEW_ARCHIVE_2026-11-18.md` | history (verbatim archive) |
| `00_ADMIN/TEMPLATES/TEMPLATE_ADR.md` | true (blank template) |
| `00_ADMIN/TEMPLATES/TEMPLATE_CHECKPOINT.md` | true (blank template) |
| `00_ADMIN/TEMPLATES/TEMPLATE_CONTEXT_PACK.md` | true (blank template) |
| `00_ADMIN/TEMPLATES/TEMPLATE_EXPERIMENT_RECORD.md` | true (blank template) |
| `00_ADMIN/TEMPLATES/TEMPLATE_OPERATOR_DIGEST.md` | true (blank template) |
| `00_ADMIN/TEMPLATES/TEMPLATE_RUNBOOK.md` | true (blank template) |
| `00_ADMIN/TEMPLATES/TEMPLATE_SESSION_HANDOFF.md` | true (blank template) |
| `00_ADMIN/prediction_market_bot_startup_workflow.txt` | history (founding template) |
| `01_SPEC/ACCEPTANCE_CRITERIA.md` | history (criteria frozen at G1; status column 07-06) |
| `01_SPEC/DATA_REQUIREMENTS.md` | superseded (02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml) |
| `01_SPEC/NON_FUNCTIONAL_REQUIREMENTS.md` | true |
| `01_SPEC/PREGAME_FEATURE_ARCHITECTURE.md` | true (doctrine stack, 12-22; not re-checked here) |
| `01_SPEC/REQUIREMENTS.md` | history (frozen G1; cites TC-FR-01..09, which do not exist) |
| `01_SPEC/RISK_APPETITE_CONSTRAINTS.md` | wrong until checked against risk.py |
| `01_SPEC/ROADMAP_MILESTONES.md` | superseded (ACTIVE_QUEUE; MLB-pool / NBA-frozen framing) |
| `01_SPEC/SCOPE_IN_OUT.md` | superseded (DOCTRINE; Phases 0-4 scope) |
| `01_SPEC/VISION_OUTCOMES.md` | history (bannered 10-09) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/ARTIFACT_REGISTRY.md` | history (bannered NOT VERIFIED 10-20) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/DATA_SNAPSHOTS_INDEX.md` | history (bannered NOT VERIFIED 10-20) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/DEPENDENCY_LOCKS/README.md` | wrong (preliminary status; lock omits requests, pypdf) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/DEPENDENCY_LOCKS/requirements-base.txt` | wrong (omits packages pyproject declares) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/DEPENDENCY_LOCKS/requirements-dev.txt` | wrong (omits packages pyproject declares) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/ENVIRONMENTS.md` | history (bannered NOT VERIFIED 10-20) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/NOTEBOOKS_POLICY.md` | wrong (review dates and pipeline ids stale; policy holds) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/PIPELINES_JOBS.md` | superseded (stub, says so) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/README.md` | true |
| `06_CODE_EXECUTION_REPRODUCIBILITY/RUN_INSTRUCTIONS.md` | history (bannered NOT VERIFIED 10-20) |
| `06_CODE_EXECUTION_REPRODUCIBILITY/SECRETS_HANDLING.md` | wrong until checked against workflow secrets |
| `07_TEST_VALIDATION_EVIDENCE/BENCHMARKS/SENSITIVITY_STRESS_TESTS.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/FR-01/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/FR-02/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/FR-03/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/FR-04/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/FR-05/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/FR-06/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/FR-07/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/FR-08/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/FR-09/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/NFR-01/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/NFR-02/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/NFR-03/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/NFR-04/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/NFR-05/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/NFR-06/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/NFR-07/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/EVIDENCE/NFR-08/EVIDENCE.md` | history (dated evidence record) |
| `07_TEST_VALIDATION_EVIDENCE/README.md` | true |
| `07_TEST_VALIDATION_EVIDENCE/TEST_STRATEGY.md` | true (checked 07-23; not re-checked here) |
| `07_TEST_VALIDATION_EVIDENCE/VALIDATION_PLAN.md` | superseded (ADR-0076, HYPOTHESIS_DOCTRINE) |
| `07_TEST_VALIDATION_EVIDENCE/VALIDATION_REPORTS/G4_VALIDATION_REPORT.md` | history (dated evidence record) |
| `08_MODEL_RISK_GOVERNANCE/ASSUMPTIONS_LIMITATIONS.md` | wrong (NBA / Phase-3 scope presented as current; MLB, NFL, NHL absent) |
| `08_MODEL_RISK_GOVERNANCE/CHANGE_CONTROL.md` | wrong (Class A still keyed to retired phases) |
| `08_MODEL_RISK_GOVERNANCE/DATA_PROVENANCE.md` | wrong (NBA / Phase-3 scope presented as current; MLB, NFL, NHL absent) |
| `08_MODEL_RISK_GOVERNANCE/G6_GATE_CHECKLIST.md` | wrong (gate definition superseded by ADR-0076) |
| `08_MODEL_RISK_GOVERNANCE/METHODOLOGY.md` | wrong (NBA / Phase-3 scope presented as current; MLB, NFL, NHL absent) |
| `08_MODEL_RISK_GOVERNANCE/MODEL_CARD.md` | wrong (NBA only; says NBA dark) |
| `08_MODEL_RISK_GOVERNANCE/MONITORING_DRIFT_PLAN.md` | wrong (NBA / Phase-3 scope presented as current; MLB, NFL, NHL absent) |
| `08_MODEL_RISK_GOVERNANCE/PERFORMANCE_METRICS.md` | wrong (NBA / Phase-3 scope presented as current; MLB, NFL, NHL absent) |
| `08_MODEL_RISK_GOVERNANCE/QUALITATIVE_SIGNALS.md` | wrong (NBA / Phase-3 scope presented as current; MLB, NFL, NHL absent) |
| `08_MODEL_RISK_GOVERNANCE/SENSITIVITY_STRESS_TESTS.md` | history (G5 NBA stress record) |
| `08_MODEL_RISK_GOVERNANCE/VALIDATION_SIGNOFF.md` | history (sign-off record; its 'NBA DARK' line is out of date) |
| `09_INTEGRATION_PATCHES/README.md` | true |
| `09_INTEGRATION_PATCHES/SEMANTIC_CONTRACTS_INTEGRATION.md` | history (record 06-30) |
| `09_SECURITY_PRIVACY_COMPLIANCE/ACCESS_CONTROL_MATRIX.md` | wrong (workflow, secret and install-task counts) |
| `09_SECURITY_PRIVACY_COMPLIANCE/AUDIT_EVIDENCE/.gitkeep` | true (empty folder marker) |
| `09_SECURITY_PRIVACY_COMPLIANCE/CONTROL_MAPPING.md` | wrong (05-22 design text: venue unselected, vault TBD) |
| `09_SECURITY_PRIVACY_COMPLIANCE/DATA_RETENTION_DELETION.md` | wrong (05-22 design text: venue unselected, vault TBD) |
| `09_SECURITY_PRIVACY_COMPLIANCE/POLICY_REQUIREMENTS.md` | wrong (05-22 design text: venue unselected, vault TBD) |
| `09_SECURITY_PRIVACY_COMPLIANCE/README.md` | true until checked (dated 10-20) |
| `09_SECURITY_PRIVACY_COMPLIANCE/VENDOR_RISK.md` | true until checked (dated 10-20) |
| `10_INFRA_OPERATIONS/CAPACITY_PLANNING.md` | history (design text, bannered 10-20) |
| `10_INFRA_OPERATIONS/KNOWN_ISSUES.md` | superseded (stub, says so) |
| `10_INFRA_OPERATIONS/OBSERVABILITY.md` | history (design text, bannered 10-20) |
| `10_INFRA_OPERATIONS/ONCALL.md` | history (design text, bannered 10-20) |
| `10_INFRA_OPERATIONS/OPS_HEALTH_AND_DEPTH_STATUS_2026-08-04.md` | history (08-04 snapshot) |
| `10_INFRA_OPERATIONS/README.md` | true |
| `10_INFRA_OPERATIONS/RUNBOOKS/RUNBOOK_audit-log.md` | wrong until re-checked (07-12, MLB-only scope) |
| `10_INFRA_OPERATIONS/RUNBOOKS/RUNBOOK_data-contamination.md` | wrong until re-checked (07-12, MLB-only scope) |
| `10_INFRA_OPERATIONS/RUNBOOKS/RUNBOOK_deploy-dirty-tree.md` | true (07-22 plus W95.3 note) |
| `10_INFRA_OPERATIONS/RUNBOOKS/RUNBOOK_ingestion-failure.md` | wrong until re-checked (07-12, MLB-only scope) |
| `10_INFRA_OPERATIONS/RUNBOOKS/RUNBOOK_kill-switch.md` | true (verified 10-20) |
| `10_INFRA_OPERATIONS/RUNBOOKS/RUNBOOK_model-drift.md` | wrong (cites commands that do not exist) |
| `10_INFRA_OPERATIONS/RUNBOOKS/RUNBOOK_order-duplication.md` | wrong until re-checked (07-12, MLB-only scope) |
| `10_INFRA_OPERATIONS/RUNBOOKS/RUNBOOK_polymarket-activation.md` | superseded (no Polymarket build work since 10-27) |
| `10_INFRA_OPERATIONS/SLA_SLO_SLI.md` | history (design text, bannered 10-20) |

## After

| | Before | After |
|---|---|---|
| Files in the inventory | 127 | 127 |
| Wrong or superseded, unmarked | 37 | 0 |
| History, left as written | 68 | 68 |

- 42 of the 127 were changed: fixed from code or a dated record, or bannered. Pages that were not checked keep their old date.
- `doc_registry.py check`: 7 STALE before, none after.
- Outside the folders: `README.md` and `MEMORY_BANK.md` got a front door; two dead switch names are marked, with a test; ADR-0080 is PROPOSED.
- Mac files: 73 untracked. 53 exact copies of bytes git has held and 7 fragments whose every line is in a tracked file moved to
  `Claude outputs/_dupes_2026-12-23/` (MANIFEST.txt there gives each original path). Nothing deleted, nothing committed.
- Left in place, for the operator: `.claude/commands/gap.md` (copy of an archived file, but it is the live `/gap` command);
  `exp_output/KALSHI_HISTORY/raw/.lock`; `12_EXPLORATORY/12_EXPLORATORY/fees_exact/out/settle_cache.json` (4.9 MB, a doubled path);
  `Visual Dashboard.html`; `_strategic_sync.bundle`; `_rescue_20261205/rescue_w120.bundle` and `uncommitted.tgz`;
  `_local_backup_20261222/` FILES.txt, TARGET.txt and uncommitted_edits.patch; three queue drafts in `Claude outputs/`
  (W131_WAVE_ACTIVE_QUEUE-1, W134_WAVE_ACTIVE_QUEUE and -1: 7 to 53 of their lines are in no tracked queue or log file).

## G6 (detail: `08_MODEL_RISK_GOVERNANCE/G6_GATE_CHECKLIST.md`)

Live capital is not cleared. Met in code: exposure gate enforcing, daily loss / drawdown / deployment limits, per-event cap (GG-1192), Kelly 0.
Not met: a cell that WINS at its judged n, tail fits (GG-1191), DS sign-off, per-game cap, a current model card.

## For the window, ranked by what they cost us

1. `main` is unprotected and the box pulls it every 5 minutes as root: whoever can push can run code there. Needs an operator decision
   (window claim commits push to `main` directly, so a rule has to allow that).
2. Kalshi key rotation looks overdue (last record 2026-09-15, T-547; due 12-14). Confirm or rotate.
3. Secret scanning, push protection and Dependabot updates are off on a public repo. All are free for public repos. Operator switches them on.
4. Engines, PAM and depth factors mostly do not reach a bet (`HYGIENE_W172_8.md` item 1). Still the largest gap between built and running.
5. G6 has no qualifying book, and `row_sizing.py` `DRAWS_PROVIDER = None` still sizes same-game legs as independent.
6. No model card covers the running models: intended use, held-out performance, limits and sign-off are all not met.
7. Root SSH key in five workflows, host key not pinned, actions pinned to tags, six workflows without `permissions:`.
8. The dependency lock omits packages the project declares; the box cannot be rebuilt from it.
9. Accept or reject ADR-0080 so ADR-0078 stops contradicting DOCTRINE.
10. Lines proposed for DOCTRINE: drop the "Last reviewed" column of the Doctrine stack table (it disagrees with the files). CLAUDE.md: no change.

## Not verified

No box readback and no ssh: runbook commands, box users, file modes and `.env` were not checked. Dated records were classed, not re-proved.
The dependency lock files were not regenerated. `TEST_STRATEGY.md`, `PREGAME_FEATURE_ARCHITECTURE.md` and `NON_FUNCTIONAL_REQUIREMENTS.md`
were not re-checked line by line.
