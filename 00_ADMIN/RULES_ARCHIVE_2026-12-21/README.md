# Rules archive, 2026-12-21 (SW-11 rules cleanup)

Operator 12-21 15:58 PT: "proceed with rules cleanup. Don't fuck it up." The cleanup follows his 12-18 22:46 PT ruling: "the more the rules
list grows -- the higher likelihood you guys just don't apply any of them".

**Nothing was deleted.** Each file below is a byte-identical copy of the live file at origin/main before the cleanup (sha256, first 12
characters). Old citations such as "WINDOW_RULES 26" or "COMMON_RULES_W153 rule 10" refer to these copies or to the per-wave files, which stay
in place.

| Copy | sha256 | Replaced by |
|---|---|---|
| `WINDOW_RULES_until_2026-12-21.md` (26 rules) | eb4d4b914e53 | `04_EXECUTION/WINDOW_RULES.md` (10 rules + a table of checks) |
| `PREFLIGHT_TEMPLATE_until_2026-12-21.md` | 9c50ce8e8541 | `04_EXECUTION/WAVE_BLOCKS/PREFLIGHT_TEMPLATE.md` (5 judgment lines) + `scripts/wave_preflight_check.py` |
| `CLAUDE_md_until_2026-12-21.md` | bc5e50a85de3 | CLAUDE.md: only Hard Rule 15 rewritten (auditor clause retired), a Rules row added, header date |
| `DOCTRINE_until_2026-12-21.md` | 079dbf2ba563 | DOCTRINE §7: auditor bullet replaced by the 12-16 ruling; the operator's results-first and few-rules words added verbatim; two rule-number citations updated |

The per-wave `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W100..W166.md` stay where they are, unchanged, as history. From Wave 167 on, the standing
`COMMON_RULES.md` replaces them.

## Where every old WINDOW_RULES line went

| Old | Subject | Now |
|---|---|---|
| 1, 2, 3, 5 | Fresh reads, "W1xx says", whole-file reads, NOT-verified line | rule 1; checker for names |
| 4 | Done needs proof of effect | rule 1. The `set -e` / conflict-marker habit folds into rule 6 (`prepush_check` before any code commit) |
| 6 | No time-dependent blocks | rule 5; checker flags "wait until" / "paste after" |
| 7 | Blocks independent, file ownership | rule 5; COMMON_RULES 5 |
| 8 | Wave size, numbering, Sonnet, drift cap | rule 5 (size, numbering, Sonnet; checker flags Opus / Fable); rule 3 (at most one PLUMBING block; checker counts them) |
| 9 | PURPOSE, END OF BLOCK, Pushback / Surface / Dependencies lines | checker (PURPOSE with its kind, END OF BLOCK, Dependencies). Wave-level Pushback / Surface lines retired: they served the auditor and were already gone from Wave 166. Per-block `surface_delta:` stays (Hard Rule 14) |
| 10 | Build, don't administer | rule 3 (fixes inside the block); rule 9 (the window's close-out) |
| 11, 12, 13 | Queue file card, archive NOW, close-out reads, box memory | rule 9 |
| 14, 15, 17, 18 | Operator: directs, voice, push back, doctrine same turn | rule 8 |
| 16 | Search before asking; third time is an error | rules 8 and 2 |
| 19, 21 | Multi-arm words, guardrails | rule 7 (points to CLAUDE.md and DOCTRINE §1, §8) |
| 20 | PAM is high value | DOCTRINE §2 and CLAUDE.md ("PAM is piped into every engine"); not restated |
| 22, 23, 24 | Muse, archive, credentials, push access | rule 10 |
| 25 | Cohesion connector block | rule 3 (end state: the finished system contains it) |
| 26 | Pre-flight | `PREFLIGHT_TEMPLATE.md` + checker |
| 26 | Independent auditor | **retired** by the operator 12-16 ("I'd prefer to let you fly"); DOCTRINE §7 |
| 26 | Speed, cadence | rule 9 |
| 26 | Desk functions as backlog tickets | DOCTRINE §7 ("The backlog is the conceptual roadmap") |
| 26 | Measures conditioned on how the bet is made (W88) | DOCTRINE §1 (scored per leaf, net after costs, per arm) |
