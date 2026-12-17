# Pre-flight, Wave 161 (SW-11, 2026-12-17 ~02:00Z). Every row is a fresh read at origin/main 89573d8, or on the PR named

| Item the wave touches | State now | Source | Read by |
|---|---|---|---|
| Main CI | green after #801 (GameDraws.n a field, derived when omitted) was merged by the window | GitHub REST, check runs on #801 head edadef59: test=success, guard=success | window |
| #799 NBA v4_pam draws | main merged in by the window (9e2b370); 95 W160 / board tests pass locally; CI re-running | /tmp/m799 pytest; REST | window |
| #798 Muse feed | its CI failed on main's pre-#801 `n` bug, not on its own code; main merged in (c27503d), 156 tests pass locally; CI re-running | REST job log; /tmp/m798 pytest | window |
| #800 MLB | draft, dirty, stand-in GameDraws; 161.1 converges it | REST mergeable_state=dirty | window |
| The draws store has no writer | `board_draws.store.save` has no caller outside store.py; run_board_challenger.py needs --draws-root | grep -rn "store.save" scripts src | window |
| Challenger runner | registered status "paused", schedule manual, switch PM_BOARD_CHALLENGER | RUNTIME_REGISTRY.toml l.1700-1711 | window |
| Pricers | 4 + 1: nba sgp_price.price_combo, nba combo_price, nfl combo_price, board_draws/price.py; mlb joint_board.joint_leg | grep "def price_combo\|def price_kalshi_combo" src; W160.1 handoff | window |
| NFL draws already market-conditioned | nfl_game_draws(cond, line, total, ...) takes the market line and total | nfl_engine/draws_adapter.py l.62 | window |
| NHL emitter | emit_game_draws(m, row, game_id, as_of, features_as_of, n=20000, seed=0) | nhl_engine/board_draws_v1.py l.143 | window |
| GG-2083 duplicated | on #799 (engine_v2 tie leak) and on #800 (MLB engine bias); not yet on main | #799 GOVERNANCE_GAP_LOG l.3079; #800 handoff | window |
| GG-2084 strike rule | two statements of what suffix N means | GOVERNANCE_GAP_LOG l.3071 | window |
| Series survey | NBA: 140 series, 13,285 open markets, 8 registered game-scoped families | 12_EXPLORATORY/board_draws/SERIES_SURVEY_20261216.md | window |
| Quotes before the floor | #799 had Kalshi mids for 397 NBA moneylines only; alt / prop quotes before the floor must come from historical candles (161.2 counts coverage first) | calibrate_w160_2a.py l.232 (ROWS_397) | window |
| Admissibility floor | games before 2026-11-06T01:03Z (GG-2075) | RESULT_W160_2A.md l.2 | window |
| Tonight | 04:05Z scheduled read: Look 3 (H-EXEC-4) first, then the memory sample and the others, one request per push | scheduled task, this session | window |

Mechanical gate: `python3 scripts/wave_preflight_check.py --text /tmp/w161_now.md`. The result is recorded on the wave's Audited line.
