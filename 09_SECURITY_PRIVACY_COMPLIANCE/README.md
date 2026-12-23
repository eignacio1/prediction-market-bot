# 09 Security, Privacy & Compliance

**Last reviewed:** 2026-12-23 (W174.6: findings added from the repo)

**Last verified:** 2026-10-20 against code and box (see each file's own header). **Owner (role):** Risk & Compliance Officer (RCO).

| File | Class | What it is |
|---|---|---|
| `ACCESS_CONTROL_MATRIX.md` | LIVING | Who/what holds which credential (names and scopes only, never values), known gaps |
| `VENDOR_RISK.md` | LIVING | VND-01..11 external dependencies and concentration risks |
| `POLICY_REQUIREMENTS.md`, `CONTROL_MAPPING.md`, `DATA_RETENTION_DELETION.md` | LIVING (registered, not re-verified) | Intent/policy text; registry `last_verified` is blank until someone checks it |
| `AUDIT_EVIDENCE/` | RECORD | Dated evidence |

Kill switch: `10_INFRA_OPERATIONS/RUNBOOKS/RUNBOOK_kill-switch.md`.

## Findings, 2026-12-23 (W174.6): public repo with a deploy path to the trading box

Findings only; nothing about secrets or deploy was changed. Read with `gh api` on this repo and from `.github/workflows/`.

1. **`main` is not protected** (no branch protection, no rulesets). The box pulls `main` every 5 minutes (`scripts/ops/vps_deploy.sh`) and runs it as root. Any one collaborator credential or workflow with write access reaches the box. The box's own test gate is skipped for docs-only changes.
2. **GitHub secret scanning, push protection and Dependabot security updates are off.** They are free on public repos.
3. **The local secret check is not installed:** `.pre-commit-config.yaml` calls detect-secrets, `.secrets.baseline` is not tracked, and the main checkout has no pre-commit hook.
4. **Workflows with no `permissions:` block (6):** `deploy.yml`, `docs_guard.yml`, `mlb_features_sync.yml`, `mlb_games_cache_sync.yml`, `post_game_resolve.yml`, `tests.yml`. The repo default token is read-only today, which limits this.
5. **`VPS_SSH_KEY` is a root key used by five workflows**, and the host key is fetched with `ssh-keyscan` at run time rather than pinned.
6. **Actions are pinned to version tags, not commit SHAs** (all 11 workflows).
7. **Kalshi key rotation looks overdue** (last found 2026-09-15; 90-day rule in `SECRETS_HANDLING.md`).

Already tracked: GG-971 (OPEN). Not checked: the box's users, file modes and `.env` contents.
