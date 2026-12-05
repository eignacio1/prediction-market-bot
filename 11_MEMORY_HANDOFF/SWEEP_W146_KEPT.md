# Wave 146 stray-branch sweep: everything KEPT (2026-12-05)

Rule: removed only what is fully in origin/main; no -D, no --force. 'unique' = commits whose patch is not in origin/main (`git cherry`); 'cherry 0' means patch-equal to main under a different SHA (squash/rebase) but HEAD is not an ancestor, so left per the rule.

## Remote branches kept
| branch | unique | last commit | what |
|---|---|---|---|
| data/nba-injury-reports | - | - | data branch, never touch |
| data/nhl-goalie-probe | - | - | data branch, never touch |
| rescue/mac-w120-2-20261205 | - | 2026-12-05 | rescue, never touch |
| session/w141-6-kv-cache-parked | - | - | parked, never touch |
| w120-2-candidate-arms | 4 | 2026-12-04 | the Mac root checkout's branch (GG-2054, waiting on Earl); PR #540 merged long ago, 4 newer commits (W137.2-W142.5 closes) not on main |

## Worktrees kept
| worktree | branch | unique | last commit | why kept |
|---|---|---|---|---|
| pm-w129-3 | w129-3-mlb-2027-prereg | 6 | 2026-11-25 | unique 6 |
| pm-w129-5b | w129-5-quote-box | 0 | 2026-11-25 | unique 0 |
| PM-worktrees/20260814T144536Z-replay-gate-band-coverage | session/20260814T144536Z-replay-gate-band-coverage | 0 | 2026-08-14 | dirty 1 |
| PM-worktrees/20260818T044631Z-phase2-team-outcomes | session/20260818T044631Z-phase2-team-outcomes | 0 | 2026-08-17 | dirty 3 |
| PM-worktrees/20260903T002904Z-record-signoffs-20260903 | session/20260903T002904Z-record-signoffs-20260903 | 8 | 2026-09-03 | unique 8 |
| PM-worktrees/20260904T000244Z-rerecord-adr-signoffs | session/20260904T000244Z-rerecord-adr-signoffs | 6 | 2026-09-03 | unique 6 |
| PM-worktrees/20260904T000252Z-gg242-filename-sweep | session/20260904T000252Z-gg242-filename-sweep | 1 | 2026-09-03 | unique 1 |
| PM-worktrees/20260905T162347Z-hyp011-moneyline-lr-run | session/20260905T162347Z-hyp011-moneyline-lr-run | 2 | 2026-09-05 | unique 2 |
| PM-worktrees/20260905T221723Z-t500-nfl-price-capture | session/20260905T221723Z-t500-nfl-price-capture | 1 | 2026-09-05 | unique 1 |
| PM-worktrees/20260905T221739Z-nfl-readiness-audit | session/20260905T221739Z-nfl-readiness-audit | 4 | 2026-09-05 | dirty 8 |
| PM-worktrees/20260905T221746Z-t4-nfl-nhl-scaffolding | session/20260905T221746Z-t4-nfl-nhl-scaffolding | 5 | 2026-09-05 | unique 5 |
| PM-worktrees/20260909T153928Z-gg255-mlb-t1-game-market-run-script | session/20260909T153928Z-gg255-mlb-t1-game-market-run-script | 4 | 2026-09-09 | unique 4 |
| PM-worktrees/20260915T003401Z-nfl-capture-gap-0912 | session/20260915T003401Z-nfl-capture-gap-0912 | 3 | 2026-09-14 | unique 3 |
| PM-worktrees/20260918T142928Z-gg291-threshold-backfill | session/20260918T142928Z-gg291-threshold-backfill | 6 | 2026-09-21 | unique 6 |
| PM-worktrees/20260918T142949Z-install-closeout-fix | session/20260918T142949Z-install-closeout-fix | 4 | 2026-09-21 | unique 4 |
| PM-worktrees/20260922T235038Z-calibration-model-vs-market | session/20260922T235038Z-calibration-model-vs-market | 0 | 2026-09-22 | dirty 1 |
| PM-worktrees/20260923T234404Z-ledger-integrity-audit | session/20260923T234404Z-ledger-integrity-audit | 0 | 2026-09-23 | dirty 2 |
| PM-worktrees/20260924T045227Z-resolved-filter | session/20260924T045227Z-resolved-filter | 7 | 2026-09-24 | unique 7 |
| PM-worktrees/20260930T001343Z-t4-ledger-durability | session/20260930T001343Z-t4-ledger-durability | 7 | 2026-09-29 | unique 7 |
| PM-worktrees/20260930T001400Z-gap-ledger-triage | session/20260930T001400Z-gap-ledger-triage | 2 | 2026-09-29 | unique 2 |
| PM-worktrees/20260930T005212Z-provenance-allowlist | detached | 0 | 2026-09-29 | dirty 7 |
| PM-worktrees/20260930T005219Z-band-horizon-doctrine | session/20260930T005219Z-band-horizon-doctrine | 1 | 2026-09-29 | unique 1 |
| PM-worktrees/20260930T053614Z-reality-reconciliation | detached | 0 | 2026-09-29 | dirty 7 |
| PM-worktrees/20261001T015004Z-multileg-coherence | session/20261001T015004Z-multileg-coherence | 0 | 2026-09-30 | dirty 2 |
| PM-worktrees/20261002T192708Z-kalshi-sports-board-survey | session/20261002T192708Z-kalshi-sports-board-survey | 0 | 2026-10-02 | dirty 3 |
| PM-worktrees/20261002T192711Z-kalshi-nonsports-control | session/20261002T192711Z-kalshi-nonsports-control | 2 | 2026-10-02 | unique 2 |
| PM-worktrees/20261002T222218Z-fly-nfl-pregame | session/20261002T222218Z-fly-nfl-pregame | 1 | 2026-10-02 | unique 1 |
| PM-worktrees/20261003T000917Z-eyes-and-nhl | session/20261003T000917Z-eyes-and-nhl | 1 | 2026-10-02 | dirty 13 |
| PM-worktrees/20261003T201919Z-w51-nhl-team-codes | session/20261003T201919Z-w51-nhl-team-codes | 1 | 2026-10-03 | unique 1 |
| PM-worktrees/20261005T075443Z-w55-mlb-shadow-source | w55-3b-docs | 0 | 2026-10-05 | dirty 1 |
| PM-worktrees/20261005T235001Z-w56-visual-dashboard | session/20261005T235001Z-w56-visual-dashboard | 2 | 2026-10-05 | dirty 6 |
| PM-worktrees/20261008T020512Z-w60-3-dashboard-gaplog | session/20261008T020512Z-w60-3-dashboard-gaplog | 3 | 2026-10-07 | unique 3 |
| PM-worktrees/20261008T020605Z-w60-2-nba-engine | w60-2-gg530 | 0 | 2026-10-07 | unique 0 |
| PM-worktrees/20261011T061249Z-w66-2-demo-404 | docs/w66-2-close | 0 | 2026-10-11 | dirty 7 |
| PM-worktrees/20261011T191107Z-w68-2-shadow-stakes | docs-w68-2 | 1 | 2026-10-11 | dirty 1 |
| PM-worktrees/20261012T235158Z-w69-1-forward-readback | session/w69-1-close | 0 | 2026-10-12 | unique 0 |
| PM-worktrees/20261013T010705Z-w70-3-main-green | w70-3-partb | 0 | 2026-10-12 | unique 0 |
| PM-worktrees/20261013T235411Z-w71-h1-hygiene-audit | session/20261013T235411Z-w71-h1-hygiene-audit | 0 | 2026-10-13 | dirty 2 |
| PM-worktrees/20261015T234908Z-w76-1-killswitch-drill | session/20261015T234908Z-w76-1-killswitch-drill | 6 | 2026-10-15 | unique 6 |
| PM-worktrees/20261015T234931Z-w76-4-runtime-map-live | session/20261015T234931Z-w76-4-runtime-map-live | 2 | 2026-10-15 | unique 2 |
| PM-worktrees/20261016T004631Z-w77-1-fillfix-503-cash | session/20261016T004631Z-w77-1-fillfix-503-cash | 6 | 2026-10-15 | unique 6 |
| PM-worktrees/20261016T004638Z-w77-2-nfl-market-tests | session/20261016T004638Z-w77-2-nfl-market-tests | 0 | 2026-10-15 | dirty 1 |
| PM-worktrees/20261016T053512Z-w78-1-runtime-map-gap-agent | session/w78-1-gap-agent-visible | 0 | 2026-10-15 | unique 0 |
| PM-worktrees/20261016T053522Z-w78-2-thin-markets | w79-2-close | 0 | 2026-10-16 | dirty 1 |
| PM-worktrees/20261016T053532Z-w78-3-nba-opening-night | w78-3-partb | 0 | 2026-10-15 | unique 0 |
| PM-worktrees/20261016T054636Z-w78-4-nba-data-layer | session/20261016T054636Z-w78-4-nba-data-layer | 2 | 2026-10-16 | unique 2 |
| PM-worktrees/20261016T134906Z-w79-3-nba-engine | session/20261016T134906Z-w79-3-nba-engine | 0 | 2026-10-16 | dirty 1 |
| PM-worktrees/20261020T045139Z-w81-3-passyds | session/20261020T045139Z-w81-3-partb | 4 | 2026-10-20 | unique 4 |
| PM-worktrees/20261020T045158Z-w81-1-forward-test | session/20261020T045158Z-w81-1-forward-test | 0 | 2026-10-20 | unique 0 |
| PM-worktrees/20261022T020526Z-w84-3-nhl-factors | qtmp | 0 | 2026-10-21 | dirty 1 |
| PM-worktrees/20261022T233152Z-w85-2-gate | detached | 0 | 2026-10-22 | dirty 7 |
| PM-worktrees/20261027T040153Z-w89-2-longshot-bias | session/20261027T040153Z-w89-2-longshot-bias | 0 | 2026-10-26 | dirty 1 |
| PM-worktrees/20261027T040207Z-w89-3-unpriced-screen | session/20261027T040207Z-w89-3-unpriced-screen | 2 | 2026-10-26 | unique 2 |
| PM-worktrees/20261027T040608Z-w89-5-nba-pam-price | detached | 0 | 2026-10-26 | dirty 1 |
| PM-worktrees/20261028T002826Z-w91-1-ride-cells | session/20261028T002826Z-w91-1-ride-cells | 6 | 2026-10-27 | dirty 1 |
| PM-worktrees/20261028T003020Z-w91-2-ride-tree | session/20261028T003020Z-w91-2-ride-tree | 0 | 2026-10-27 | dirty 1 |
| PM-worktrees/20261029T000900Z-w94-2-nfl-forward | session/w94-2-docs | 0 | 2026-10-28 | dirty 2 |
| PM-worktrees/20261029T000923Z-w94q-fee-calendar | session/20261029T000923Z-w94q-calendar2 | 0 | 2026-10-28 | dirty 1 |
| PM-worktrees/20261030T153148Z-w96-1-nba-engine-v3 | session/20261030-w96-1-partc-docs | 0 | 2026-10-30 | dirty 1 |
| PM-worktrees/20261104T015821Z-w99-1-archive-officials | session/20261104T015821Z-w99-1-archive-officials | 3 | 2026-11-03 | dirty 4 |
| PM-worktrees/20261104T015823Z-w99-3-install-gate | session/20261104T015823Z-w99-3-close | 0 | 2026-11-03 | unique 0 |
| PM-worktrees/20261105T022016Z-w101-1-nba-coverage-nhl-totals | session/20261105T022016Z-w101-1-nba-coverage-nhl-totals | 0 | 2026-11-04 | dirty 1 |
| PM-worktrees/20261105T022132Z-w101-3-flex | w101-3-gg1690-dedupe | 1 | 2026-11-04 | unique 1 |
| PM-worktrees/20261106T052413Z-w105-5-ride-board | session/20261106T052413Z-w105-5-ride-board | 2 | 2026-11-05 | unique 2 |
| PM-worktrees/20261106T054706Z-w105-6-pot-of-gold | session/20261106T054706Z-w105-6-pot-of-gold | 4 | 2026-11-05 | unique 4 |
| PM-worktrees/20261110T051528Z-w108-2-news-lag-prints | session/20261110T051528Z-w108-2-news-lag-prints | 2 | 2026-11-09 | unique 2 |
| PM-worktrees/20261110T051533Z-w108-4-weather-scope | w108-4-final | 0 | 2026-11-09 | dirty 1 |
| PM-worktrees/20261110T054159Z-w108-5-dashboard-stale | session/20261110T054159Z-w108-5-dashboard-stale | 4 | 2026-11-09 | unique 4 |
| PM-worktrees/20261111T003845Z-w109-1-nba-arch | session/20261111T003845Z-w109-1-nba-arch | 3 | 2026-11-10 | unique 3 |
| PM-worktrees/20261111T052932Z-w110-2-nba-applied | session/20261111T052932Z-w110-2-nba-applied | 3 | 2026-11-10 | unique 3 |
| PM-worktrees/20261112T000259Z-w111-2-doctrine-conformance | session/20261112T000259Z-w111-2-doctrine-conformance | 2 | 2026-11-11 | unique 2 |
| PM-worktrees/20261112T230401Z-w113-1-d6-wired | session/20261112T230401Z-w113-1-d6-wired | 2 | 2026-11-12 | unique 2 |
| PM-worktrees/20261112T230415Z-w113-4-archive-intake | session/20261112T230415Z-w113-4-archive-intake | 5 | 2026-11-12 | unique 5 |
| PM-worktrees/20261117T010343Z-w115-1-evidence | session/20261117T010343Z-w115-1-evidence | 4 | 2026-11-17 | unique 4 |
| PM-worktrees/20261117T010353Z-w115-3-d6-one-game | session/20261117T010353Z-w115-3-part-b | 0 | 2026-11-17 | dirty 2 |
| PM-worktrees/20261118T023547Z-w117-4-hygiene | w117-4-session-end | 0 | 2026-11-17 | unique 0 |
| PM-worktrees/20261120T154653Z-w122-2-pot-of-gold | session/20261120T154653Z-w122-2-pot-of-gold | 4 | 2026-11-20 | dirty 1 |
| PM-worktrees/20261120T200232Z-w123-1-h1-attention | session/20261120T200232Z-w123-1-h1-attention | 0 | 2026-11-20 | dirty 1 |
| PM-worktrees/20261124T002040Z-w124-3-exec-fills | session/20261124T002040Z-w124-3-exec-fills | 4 | 2026-11-23 | unique 4 |
| PM-worktrees/20261124T002053Z-w124-4-dense-capture | session/20261124T002053Z-w124-4-dense-capture | 3 | 2026-11-23 | unique 3 |
| PM-worktrees/20261124T002142Z-w124-5-pam3 | session/20261124T002142Z-w124-5-pam3 | 4 | 2026-11-23 | unique 4 |
| PM-worktrees/20261124T011321Z-w125-2-every-row-leaf | session/20261124T011321Z-w125-2-every-row-leaf | 3 | 2026-11-23 | unique 3 |
| PM-worktrees/20261124T011322Z-w125-3-flb | session/w125-3-close | 0 | 2026-11-23 | unique 0 |
| PM-worktrees/20261125T002536Z-w126-4-combo-markets | w126-4-close | 0 | 2026-11-24 | unique 0 |
| PM-worktrees/20261125T002628Z-w126-3-mlb-engine | session/20261125T002628Z-w126-3-mlb-engine | 4 | 2026-11-24 | unique 4 |
| PM-worktrees/20261125T055606Z-w128-3-nfl-playlevel | session/20261125T0700Z-w128-3-close | 0 | 2026-11-24 | unique 0 |
| PM-worktrees/20261126T001200Z-w129-5-d6-one-source | session/20261126T001200Z-w129-5-d6-one-source | 0 | 2026-11-25 | unique 0 |
| PM-worktrees/20261129T011935Z-w133-4-nfl-combo-shadow | session/20261129T011935Z-w133-4-nfl-combo-shadow | 2 | 2026-11-28 | unique 2 |
| PM-worktrees/20261129T061938Z-w134-1-box-red | session/20261129T061938Z-w134-1-box-red | 0 | 2026-11-28 | unique 0 |
| PM-worktrees/20261201T002130Z-w134-2-memory-guardrails | session/20261201T002130Z-w134-2-memory-guardrails | 3 | 2026-11-30 | unique 3 |
| PM-worktrees/20261201T014731Z-w135-3-placement-branch | session/20261201T014731Z-w135-3-placement-branch | 0 | 2026-11-30 | dirty 1 |
| PM-worktrees/20261201T014734Z-w135-2-pam-splits | close-w135-2 | 2 | 2026-11-30 | unique 2 |
| PM-worktrees/20261201T055518Z-w136-3-nfl-v3 | session/20261201T055518Z-w136-3-nfl-v3 | 3 | 2026-11-30 | unique 3 |
| PM-worktrees/20261204T024859Z-w140-3-leaf-map-export | session/20261204T024859Z-w140-3-leaf-map-export | 0 | 2026-12-03 | dirty 1 |
| PM-worktrees/20261204T070843Z-w141-6-box-readers | session/w141-6-kv-cache-parked | 3 | 2026-12-04 | never-touch |
| PM-worktrees/20261204T190627Z-w143-2-nba-combo-bands | session/20261204T190627Z-w143-2-nba-combo-bands | 2 | 2026-12-04 | unique 2 |
| PM-worktrees/20261204T234129Z-w144-5-disk-rate | req | 0 | 2026-12-05 | dirty 153 |
| PM-worktrees/20261205T163254Z-w146-4-plumbing | session/w146-4-landed-squash | 0 | 2026-12-05 | never-touch |
| PM-worktrees/20261205T163854Z-w146-6-leaf-key-fav | session/20261205T163854Z-w146-6-leaf-key-fav | 0 | 2026-12-05 | self |
| PM-worktrees/exp037-nfl-land | session/exp037-nfl-land | 0 | 2026-10-02 | unique 0 |
| PM-worktrees/w125-2-pr556 | w125-2-pr556 | 3 | 2026-11-23 | unique 3 |
| PM-worktrees/w125-2-req | w125-2-handoff | 2 | 2026-11-23 | unique 2 |
| PM-worktrees/w53-pr159-code | w52/resolver-406 | 2 | 2026-10-04 | unique 2 |
| PM-worktrees/w54-resolver | w54/resolver-local | 3 | 2026-10-05 | unique 3 |
| PM-worktrees/w91-3-pr347 | w91-3-pr347 | 0 | 2026-10-27 | unique 0 |
| pm_w121_2_docs | w121-2-handoff | 0 | 2026-11-20 | dirty 7 |
| Prediction Markets/.claude/worktrees/agent-a04e487f81489e9a0 | r1-exp034-d3 | 0 | 2026-10-02 | dirty 2 |
| Prediction Markets/.claude/worktrees/agent-a622a0ccc3aead20c | worktree-agent-a622a0ccc3aead20c | 0 | 2026-10-02 | dirty 1 |
| Prediction Markets/.claude/worktrees/agent-ac349f4d983375e4c | worktree-agent-ac349f4d983375e4c | 0 | 2026-10-02 | dirty 2 |

## Local branches with commits not in origin/main, no worktree
| branch | unique | last commit |
|---|---|---|
| backup-local-main-20260922 | 1 | 2026-09-22 |
| backup-w105-4 | 3 | 2026-11-05 |
| backup/local-main-23b54f2-20261021 | 1 | 2026-10-19 |
| land-nfl | 0 | 2026-10-02 |
| pr266 | 2 | 2026-10-15 |
| pr447 | 5 | 2026-11-09 |
| pr505 | 0 | 2026-11-17 |
| pr506 | 4 | 2026-11-17 |
| pr507 | 2 | 2026-11-17 |
| pr508 | 0 | 2026-11-17 |
| probe/w84-1-nba-ir | 1 | 2026-10-21 |
| session/20260824T233617Z-t484-phase2-input | 3 | 2026-08-24 |
| session/20260825T043355Z-t493-adr0058-t1-reopen | 3 | 2026-08-25 |
| session/20260829T190245Z-t504-t4-subbuckets-game-markets | 3 | 2026-08-31 |
| session/20260901T002700Z-t506-land-t504-register-regex | 4 | 2026-08-31 |
| session/20260907T234557Z-nfl-c1-ingestion | 3 | 2026-09-08 |
| session/20260907T234611Z-nfl-game-market-settlement | 1 | 2026-09-08 |
| session/20260910T012346Z-gg267-per-row-model-provenance | 4 | 2026-09-11 |
| session/20260930T005212Z-provenance-allowlist | 1 | 2026-09-29 |
| session/20260930T053614Z-reality-reconciliation | 1 | 2026-09-29 |
| session/20261001T015005Z-archive-self-sufficiency | 0 | 2026-09-30 |
| session/20261008T003250Z-w59-3-nba-nhl-readiness | 6 | 2026-10-07 |
| session/20261008T020605Z-w60-2-nba-engine | 0 | 2026-10-07 |
| session/20261009T001930Z-w61-3-exploratory-track | 2 | 2026-10-08 |
| session/20261009T061313Z-w62-3-gate-t1-fills-nba | 0 | 2026-10-08 |
| session/20261009T061336Z-w62-1-mlb-shadow-silent-arm | 0 | 2026-10-08 |
| session/20261011T022509Z-w65-2-forward-test-on | 3 | 2026-10-10 |
| session/20261011T022519Z-w65-3-nfl-qb-challenger | 2 | 2026-10-10 |
| session/20261011T061249Z-w66-2-demo-404 | 0 | 2026-10-10 |
| session/20261011T191107Z-w68-2-shadow-stakes | 0 | 2026-10-11 |
| session/20261011T191118Z-w68-3-nfl-totals-weather | 0 | 2026-10-11 |
| session/20261012T235158Z-w69-1-forward-readback | 0 | 2026-10-12 |
| session/20261013T010659Z-w70-2-exp040 | 0 | 2026-10-12 |
| session/20261013T010705Z-w70-3-main-green | 0 | 2026-10-12 |
| session/20261014T004112Z-w72-2-ledger-safety | 1 | 2026-10-13 |
| session/20261014T234416Z-w73-2-nfl-data-layer | 4 | 2026-10-14 |
| session/20261015T050519Z-w75-1-pam-core | 5 | 2026-10-14 |
| session/20261015T050530Z-w75-2-nfl-stage2 | 6 | 2026-10-14 |
| session/20261015T050555Z-w75-3-seat-tensions | 0 | 2026-10-14 |
| session/20261015T051115Z-w75-5-nfl-book-closes | 0 | 2026-10-14 |
| session/20261015T234927Z-w76-3-ledger-integrity | 0 | 2026-10-15 |
| session/20261016T053512Z-w78-1-runtime-map-gap-agent | 2 | 2026-10-15 |
| session/20261016T053522Z-w78-2-thin-markets | 2 | 2026-10-16 |
| session/20261016T053532Z-w78-3-nba-opening-night | 0 | 2026-10-15 |
| session/20261020T000938Z-w80-1-thin-markets | 2 | 2026-10-19 |
| session/20261020T001027Z-w80-3-granularity-index-nfl | 5 | 2026-10-19 |
| session/20261020T005049Z-w80-4-foundation-docs | 2 | 2026-10-19 |
| session/20261020T045139Z-w81-3-install | 0 | 2026-10-19 |
| session/20261020T045139Z-w81-3-live-since | 0 | 2026-10-19 |
| session/20261020T045139Z-w81-3-passyds | 0 | 2026-10-19 |
| session/20261020T045206Z-w81-2-nba-lineup-cross | 5 | 2026-10-19 |
| session/20261021T045758Z-w82-2-forward-verdict | 0 | 2026-10-20 |
| session/20261021T050549Z-w82-3-coverage-gap | 2 | 2026-10-20 |
| session/20261021T050549Z-w82-3-partb2 | 0 | 2026-10-20 |
| session/20261021T234915Z-w83-2-nba-lineup | 1 | 2026-10-21 |
| session/20261021T235008Z-w83-3-nhl-data-layer | 4 | 2026-10-21 |
| session/20261022T020518Z-w84-1-dashboard-nba-gate | 0 | 2026-10-21 |
| session/20261022T020526Z-w84-3-nhl-factors | 3 | 2026-10-21 |
| session/20261022T233141Z-w85-1-nfl-market-anchored | 3 | 2026-10-22 |
| session/20261022T233152Z-w85-2-gate | 2 | 2026-10-22 |
| session/20261022T233202Z-w85-3-killswitch-gate | 4 | 2026-10-22 |
| session/20261023T001522Z-w86-1-quant-core | 0 | 2026-10-22 |
| session/20261023T001531Z-w86-2-ladder-implied | 4 | 2026-10-22 |
| session/20261023T001541Z-w86-3-fill-dtmc | 2 | 2026-10-22 |
| session/20261026T233335Z-w87-1-quant-reconcile | 6 | 2026-10-26 |
| session/20261026T233339Z-w87-2-killswitch-all-books | 2 | 2026-10-26 |
| session/20261026T233342Z-w87-3-market-history | 0 | 2026-10-26 |
| session/20261027T011513Z-w88-1-tails-g6adr | 3 | 2026-10-26 |
| session/20261027T011541Z-w88-3-quant-heldout-vs-market | 5 | 2026-10-26 |
| session/20261027T040142Z-w89-1-enforce | 0 | 2026-10-26 |
| session/20261027T040608Z-w89-5-nba-pam-price | 0 | 2026-10-26 |
| session/20261027T051711Z-w89-7-ride-data | 5 | 2026-10-27 |
| session/20261027T233339Z-w90-3-momentum-j | 0 | 2026-10-27 |
| session/20261028T044300Z-w92-1-winter-archive | 0 | 2026-10-27 |
| session/20261028T044428Z-w92-3-nba-lineups | 2 | 2026-10-27 |
| session/20261028T053432Z-w93-1-nba-availability | 3 | 2026-10-28 |
| session/20261028T053439Z-w93-2-nba-geometry | 2 | 2026-10-27 |
| session/20261028T053503Z-w93-4-nfl-board-v2 | 3 | 2026-10-28 |
| session/20261029T000859Z-w94-1-nba-engine-live | 0 | 2026-10-28 |
| session/20261029T000900Z-w94-2-nfl-forward | 0 | 2026-10-28 |
| session/20261029T000907Z-w94-3-t4-mlb-silent | 0 | 2026-10-28 |
| session/20261029T000923Z-w94q-compact | 0 | 2026-10-28 |
| session/20261029T000923Z-w94q-fee-calendar | 2 | 2026-10-28 |
| session/20261029T000923Z-w94q-gamekey | 0 | 2026-10-28 |
| session/20261029T000923Z-w94q-partc | 0 | 2026-10-28 |
| session/20261030T134949Z-w95-1-nba-engine-live | 0 | 2026-10-30 |
| session/20261030T135001Z-w95-3-box-truth | 0 | 2026-10-30 |
| session/20261030T135009Z-w95-2-frozen-evidence-check | 2 | 2026-10-30 |
| session/20261030T153149Z-w96-2-frozen-repro | 2 | 2026-10-30 |
| session/20261030T153152Z-w96-3-partb | 0 | 2026-10-30 |
| session/20261030T184455Z-w97-1-nba-engine-v3 | 2 | 2026-10-30 |
| session/20261030T184514Z-w97-4-nhl-engine | 3 | 2026-11-02 |
| session/20261103-w98-2-partb | 2 | 2026-11-02 |
| session/20261103-w98-2-partb-fix | 0 | 2026-11-02 |
| session/20261103-w98-2-partc | 0 | 2026-11-02 |
| session/20261103T032634Z-w98-1-engine-whole | 0 | 2026-11-02 |
| session/20261103T032642Z-w98-2-proof | 0 | 2026-11-02 |
| session/20261104T015823Z-w99-3-install-gate | 0 | 2026-11-03 |
| session/20261104T015823Z-w99-3-nba-refresh | 2 | 2026-11-03 |
| session/20261104T015825Z-w99-2-proof-lane | 3 | 2026-11-03 |
| session/20261105T005440Z-w100-3-flex-picks-memory | 2 | 2026-11-04 |
| session/20261105T022131Z-w101-2-nfl-final-word | 3 | 2026-11-04 |
| session/20261105T055405Z-w102-1-nba-engine-miss | 2 | 2026-11-04 |
| session/20261105T055446Z-w102-2-nfl-adopt | 4 | 2026-11-04 |
| session/20261105T060108Z-w102-4-quant | 3 | 2026-11-04 |
| session/20261106T004640Z-w103-3-inplay-math | 0 | 2026-11-05 |
| session/20261106T014739Z-w104-1-fills | 3 | 2026-11-05 |
| session/20261106T050511Z-w105-2-order-data | 5 | 2026-11-05 |
| session/20261106T051604Z-w105-5-ride-board | 2 | 2026-11-05 |
| session/20261110T011417Z-w106-3-props-net | 0 | 2026-11-09 |
| session/20261110T011500Z-w106-4-mlb-lineup | 3 | 2026-11-09 |
| session/20261110T021302Z-w107-2-news-lag | 2 | 2026-11-09 |
| session/20261110T051533Z-w108-4-weather-scope | 4 | 2026-11-09 |
| session/20261111T003858Z-w109-2-nhl-arch | 0 | 2026-11-10 |
| session/20261111T003914Z-w109-5-dashboard-mem | 4 | 2026-11-10 |
| session/20261111T011603Z-w109-6-demo-fill-red | 0 | 2026-11-10 |
| session/20261111T052929Z-w110-3-trees | 2 | 2026-11-10 |
| session/20261111T052930Z-w110-1-nfl-weather-matchup | 4 | 2026-11-10 |
| session/20261111T055954Z-w110-5-retro-route | 3 | 2026-11-10 |
| session/20261112T000254Z-w111-1-fade-arm-routing | 6 | 2026-11-11 |
| session/20261112T000257Z-w111-3-d6-router | 4 | 2026-11-11 |
| session/20261112T000339Z-w111-4-granularity-nba | 5 | 2026-11-11 |
| session/20261112T005606Z-w112-1-trees-d6-layer3 | 1 | 2026-11-11 |
| session/20261112T005617Z-w112-2-arm-sizing | 4 | 2026-11-11 |
| session/20261112T005707Z-w112-3-arm-orders | 2 | 2026-11-11 |
| session/20261112T005714Z-w112-4-nhl-factors | 2 | 2026-11-11 |
| session/20261112T230402Z-w113-2-nfl-wired | 3 | 2026-11-12 |
| session/20261112T230443Z-w113-3-nba-joint | 0 | 2026-11-12 |
| session/20261113T002220Z-w114-3-doctrine-leftovers | 0 | 2026-11-12 |
| session/20261113T002220Z-w114-3-partb | 1 | 2026-11-12 |
| session/20261113T002228Z-w114-4-nba-team-pool | 0 | 2026-11-12 |
| session/20261117T010348Z-w115-2-placement | 5 | 2026-11-17 |
| session/20261118T023535Z-w117-1-execution | 0 | 2026-11-17 |
| session/20261118T024057Z-w117-2-nhl-consensus | 4 | 2026-11-17 |
| session/20261118T052217Z-w118-2-nba-depth | 6 | 2026-11-17 |
| session/20261119T010332Z-w119-2-nba-depth-wire | 4 | 2026-11-18 |
| session/20261119T011040Z-w119-4-evidence-copy | 3 | 2026-11-18 |
| session/20261119T050521Z-w120-3-readers-gz | 0 | 2026-11-18 |
| session/20261119T050723Z-w120-1-nfl-layer3 | 2 | 2026-11-18 |
| session/20261120T145442Z-w121-1-evidence-weekly | 2 | 2026-11-20 |
| session/20261120T145656Z-w121-4-dashboards | 0 | 2026-11-20 |
| session/20261120T155143Z-w122-4-mlb-board | 3 | 2026-11-20 |
| session/20261120T200255Z-w123-2-h2-timing | 4 | 2026-11-20 |
| session/20261120T200257Z-w123-4-h4-execution | 2 | 2026-11-20 |
| session/20261124T002032Z-w124-2-meas-close | 3 | 2026-11-23 |
| session/20261124T011322Z-w125-3-flb | 4 | 2026-11-23 |
| session/20261124T011335Z-w125-4-lineup-cross-props | 6 | 2026-11-23 |
| session/20261125T002536Z-w126-4-combo-markets | 5 | 2026-11-24 |
| session/20261125T002552Z-w126-5-nfl-splits | 7 | 2026-11-24 |
| session/20261125T023406Z-w127-1-d6-breaks | 2 | 2026-11-24 |
| session/20261125T055602Z-w128-2-c2-props | 2 | 2026-11-24 |
| session/20261125T055606Z-w128-3-nfl-playlevel | 3 | 2026-11-24 |
| session/20261126T000454Z-w129-1-nhl-depth | 0 | 2026-11-25 |
| session/20261126T001227Z-w129-7-nhl-inplay | 2 | 2026-11-25 |
| session/20261126T020327Z-w130-1-nfl-inplay-shadow | 2 | 2026-11-25 |
| session/20261126T020332Z-w130-2-props-orders | 5 | 2026-11-25 |
| session/20261126T020335Z-w130-3-combo-rfq | 2 | 2026-11-25 |
| session/20261126T020341Z-w130-4-pam-pit-archetypes | 4 | 2026-11-25 |
| session/20261128T232718Z-w131-3-fill-join | 0 | 2026-11-28 |
| session/20261128T232722Z-w131-4-pam5-table | 0 | 2026-11-28 |
| session/20261128T235908Z-w132-2-ci-green | 0 | 2026-11-28 |
| session/20261129T000220Z-w132-4-nba-matchup-engine | 6 | 2026-11-28 |
| session/20261129T011920Z-w133-1-box-red | 0 | 2026-11-28 |
| session/20261129T011926Z-w133-2-fill-rate | 0 | 2026-11-28 |
| session/20261201T014732Z-w135-4-box-memory | 0 | 2026-11-30 |
| session/20261201T055502Z-w136-2-nhl-pam | 3 | 2026-11-30 |
| session/20261201T055518Z-w136-4-distance-e-d6 | 3 | 2026-11-30 |
| session/20261203T0210Z-w137-3-close | 1 | 2026-12-02 |
| session/20261203T033154Z-w138-1-funnel | 0 | 2026-12-02 |
| session/20261203T033223Z-w138-2-leaf-logging-pam-inputs | 0 | 2026-12-02 |
| session/20261204T004757Z-w139-3-mem-sample-minima | 2 | 2026-12-03 |
| session/20261204T004757Z-w139-4-tree | 0 | 2026-12-03 |
| session/20261204T024856Z-w140-1-nfl-resolve | 2 | 2026-12-03 |
| session/20261204T024957Z-w140-2-nba-box-integrity | 0 | 2026-12-03 |
| session/20261204T070825Z-w141-1-filter-leaves | 3 | 2026-12-04 |
| session/20261204T070835Z-w141-7-apisports-nba | 3 | 2026-12-04 |
| session/20261204T070847Z-w141-2-leaf-map-v2 | 4 | 2026-12-03 |
| session/20261204T164252Z-w142-1-nfl-combo-passyds | 2 | 2026-12-04 |
| session/20261204T164450Z-w142-3-nfl-matchup-book-v3 | 0 | 2026-12-04 |
| session/20261204T170722Z-w142-6-nfl-inplay | 2 | 2026-12-04 |
| session/20261204T190629Z-w143-1-d6-props | 3 | 2026-12-04 |
| session/20261204T234109Z-w144-2-slate-coverage | 0 | 2026-12-04 |
| session/20261205T081055Z-w145-3-pam-wr-splits | 9 | 2026-12-05 |
| session/20261205T081108Z-w145-4-leaf-map-fwd | 2 | 2026-12-05 |
| session/20261205T163254Z-w146-4-plumbing | 0 | 2026-12-05 |
| session/20261205T163319Z-w146-1-earned-leaf | 4 | 2026-12-05 |
| session/20261205T163319Z-w146-1-earned-leaf-merge | 6 | 2026-12-05 |
| session/20261205T163323Z-w146-2-leaf-map-v2-fwd | 0 | 2026-12-05 |
| session/20261205T163854Z-w146-5-nba-kalshi-settle | 0 | 2026-12-05 |
| session/w101-1-coverage-read | 0 | 2026-11-04 |
| session/w109-5-dashmem-clean | 0 | 2026-11-10 |
| session/w109-5-memmax | 1 | 2026-11-10 |
| session/w109-5-mlb-offseason | 0 | 2026-11-10 |
| session/w109-6-stall-fix | 0 | 2026-11-10 |
| session/w118-4-disk-retention | 2 | 2026-11-17 |
| session/w126-2-close | 1 | 2026-11-24 |
| session/w126-2-docs-pr-ref | 0 | 2026-11-24 |
| session/w130-1-partc | 0 | 2026-11-25 |
| session/w133-2-cf | 0 | 2026-11-28 |
| session/w133-2-closeout | 0 | 2026-11-28 |
| session/w133-2-handoff | 0 | 2026-11-28 |
| session/w133-2-index | 0 | 2026-11-28 |
| session/w133-2-v2 | 0 | 2026-11-28 |
| session/w134-6-box-green | 0 | 2026-11-30 |
| session/w146-3-b1h-unmapped | 0 | 2026-12-05 |
| session/w62-3-partb | 0 | 2026-10-08 |
| session/w65-3-docs | 1 | 2026-10-10 |
| session/w67-3-partB-cache-split | 0 | 2026-10-11 |
| session/w70-2-exp040-injury-url | 3 | 2026-10-12 |
| session/w82-2-b-wins-state | 0 | 2026-10-20 |
| session/w83-2-partB | 2 | 2026-10-21 |
| session/w84-1-b | 2 | 2026-10-21 |
| session/w84-1-b2 | 0 | 2026-10-21 |
| session/w84-1-b3 | 0 | 2026-10-21 |
| session/w84-1-dashboard-trim | 0 | 2026-10-21 |
| session/w86-1-part-b | 2 | 2026-10-22 |
| session/w89-1-enforce-flip | 3 | 2026-10-26 |
| session/w90-1-holdout-scan | 0 | 2026-10-27 |
| session/w94-2-partb | 2 | 2026-10-28 |
| session/w94-2-partc | 4 | 2026-10-28 |
| session/w95-2-gg1460 | 0 | 2026-10-30 |
| session/w95-2-short-fetch | 0 | 2026-10-30 |
| session/w96-2-heartbeat | 0 | 2026-10-30 |
| session/w97-1-partc-points-availability | 2 | 2026-11-02 |
| session/w98-1-partb | 0 | 2026-11-02 |
| session/w98-1-partc | 0 | 2026-11-02 |
| test-merge-126 | 8 | 2026-09-03 |
| tmp-old | 3 | 2026-10-20 |
| tmp-pr554 | 4 | 2026-11-23 |
| w100-3-b027-lock-t1t2 | 0 | 2026-11-04 |
| w102-3-balance-on-shadow-refusal | 0 | 2026-11-04 |
| w102-3-gg1690-rebase | 1 | 2026-11-04 |
| w103-4-epoch | 2 | 2026-11-05 |
| w106-1-graft | 8 | 2026-11-09 |
| w106-1-router | 3 | 2026-11-09 |
| w108-1-prop-archive | 0 | 2026-11-09 |
| w112-3-arm-orders-on | 2 | 2026-11-11 |
| w114-1-wire-distance | 2 | 2026-11-12 |
| w116-3-code | 0 | 2026-11-16 |
| w116-3-nhl | 2 | 2026-11-17 |
| w117-1-caps | 2 | 2026-11-17 |
| w117-1-policy | 0 | 2026-11-17 |
| w119-3-gap-index | 0 | 2026-11-18 |
| w120-2-cand-read | 0 | 2026-11-18 |
| w120-2-candidate-arms | 4 | 2026-12-04 |
| w122-1-nba-points | 0 | 2026-11-20 |
| w122-3-docs | 0 | 2026-11-20 |
| w122-3-passyds-t1 | 0 | 2026-11-20 |
| w123-3-h3-news | 3 | 2026-11-20 |
| w123-3-queue | 0 | 2026-11-20 |
| w124-1-measurement-core | 2 | 2026-11-23 |
| w126-1-d6-router | 0 | 2026-11-24 |
| w127-2-part-a | 3 | 2026-11-24 |
| w127-2-rebase | 6 | 2026-11-24 |
| w127-3-accept-cap | 0 | 2026-11-24 |
| w127-3-combo-rfq | 0 | 2026-11-24 |
| w127-3-stage-counts | 0 | 2026-11-24 |
| w127-3-tip-diag | 0 | 2026-11-24 |
| w127-3-tip-diag2 | 0 | 2026-11-24 |
| w127-3-tip-fix | 0 | 2026-11-24 |
| w127-4-dense-cut | 0 | 2026-11-24 |
| w128-1-nhl-depth | 4 | 2026-11-24 |
| w128-4-pam3 | 5 | 2026-11-24 |
| w128-5-accept | 0 | 2026-11-24 |
| w128-5-data-offload | 0 | 2026-11-24 |
| w129-1-fix | 0 | 2026-11-25 |
| w129-1-on | 3 | 2026-11-25 |
| w129-2-props-shrunk | 3 | 2026-11-25 |
| w129-4-pam-state | 7 | 2026-11-25 |
| w130-3-live | 2 | 2026-11-25 |
| w130-5-fix | 0 | 2026-11-25 |
| w130-5-proof | 4 | 2026-11-25 |
| w132-1-combo-fetch | 0 | 2026-11-28 |
| w132-1-mem-keys | 0 | 2026-11-28 |
| w132-1-mem-nhl | 0 | 2026-11-28 |
| w132-2-closeout | 0 | 2026-11-28 |
| w133-1-gg2014 | 0 | 2026-11-28 |
| w133-1-mem | 2 | 2026-11-28 |
| w133-1-nhl | 0 | 2026-11-28 |
| w133-1-web | 0 | 2026-11-28 |
| w134-3-d6 | 2 | 2026-11-30 |
| w137-4-box-memory | 0 | 2026-12-02 |
| w137-5-exec4-look1 | 0 | 2026-12-02 |
| w137-5-export-compact | 2 | 2026-12-02 |
| w137-5-test-clock | 0 | 2026-12-02 |
| w137-6-fix | 3 | 2026-12-02 |
| w137-6-prize | 0 | 2026-12-02 |
| w138-1-funnel-v2 | 0 | 2026-12-02 |
| w138-4-mem-forward-report | 0 | 2026-12-02 |
| w140-1-box-requests | 1 | 2026-12-03 |
| w141-2-fix-challenger-arm | 0 | 2026-12-04 |
| w141-7-close | 0 | 2026-12-04 |
| w141-7b-plan-window | 2 | 2026-12-04 |
| w141-7c-rate | 0 | 2026-12-04 |
| w141-7d-names | 0 | 2026-12-04 |
| w141-7e-names2 | 0 | 2026-12-04 |
| w141-7f-players-have | 0 | 2026-12-04 |
| w141-7g-aliases | 0 | 2026-12-04 |
| w141-7h-handoff | 0 | 2026-12-04 |
| w146-2-fix | 2 | 2026-12-05 |
| w146-5-fix | 0 | 2026-12-05 |
| w55-3b-mlb-games-cache-sync | 0 | 2026-10-05 |
| w58-1-nhl-goalie-probe | 0 | 2026-10-06 |
| w59-1-gg498-cron-mirror | 0 | 2026-10-07 |
| w61-3-part-b | 0 | 2026-10-08 |
| w61-3-part-c | 0 | 2026-10-08 |
| w62-1-silent-arm | 0 | 2026-10-08 |
| w62-1-silent-arm-venv | 0 | 2026-10-08 |
| w65-2-canary-cands | 0 | 2026-10-10 |
| w65-2-canary-mve | 0 | 2026-10-10 |
| w72-2-atomic-audit | 0 | 2026-10-13 |
| w72-2-followups | 0 | 2026-10-13 |
| w80-2-parse-ts | 2 | 2026-10-19 |
| w801-b | 0 | 2026-10-19 |
| w801-eff-iso | 0 | 2026-10-19 |
| w85-2-docs | 1 | 2026-10-22 |
| w89-6/locks | 0 | 2026-10-26 |
| w91-2-partb | 0 | 2026-10-27 |
| w99-2-total-rows | 0 | 2026-11-03 |
