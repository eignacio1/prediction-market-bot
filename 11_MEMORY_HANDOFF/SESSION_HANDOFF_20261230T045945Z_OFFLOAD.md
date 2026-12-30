# Session handoff — OFFLOAD (PLUMBING; docs-only)

**Stopped at the block's 3-hour limit. Nothing was deleted or changed in any original. Part C not started.**
vision_pillar: PLUMBING · surface_delta: none · pattern_sweep: n/a (no code change)

## Done (private data repo; each downloaded and matched file for file)
- Price archive (5 parts), 11-19 evidence (5 parts + 1 sealed), mac-other (1 part + 1 sealed). One evidence file left out (secret scan).
- README, manifests and old_copies.csv are in the data repo.

## Not done
- Server records: pull to ~/PMBackup unfinished, so no second copy yet. A rerun of the same pull command resumes; then scan, push, prove.
- mac-untracked: secret scan unfinished. copy-leftovers (step 8): not uploaded.
- git-everything: held. The secret scan flagged 24 strings; needs Earl's yes or no.

## Findings
- Server against the 11-19 box manifest: 5,827 files, none missing; 20 changed (one smaller); rows were not counted.
- The weekly Mac evidence job (launchd) has failed since its script folder was removed. Replacement proposed to Earl; not changed.
- Old copies: 25 PASS (5.7 GB), 285 FAIL (90.8 GB). scripts/pam_nfl_pit_build.py line 14 reads from the w128-3 copy: do not remove it.
