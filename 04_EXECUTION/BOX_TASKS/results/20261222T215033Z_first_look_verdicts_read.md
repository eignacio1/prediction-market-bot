# Box task `first_look_verdicts_read` — 20261222T215033Z_first_look_verdicts_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T215033Z_first_look_verdicts_read.toml`
- note: SW-12: were the 12 engine-cell second looks due 12-15..12-20 (LOOK_DAY.md) scored? Reads one saved JSON
- ran: 2026-12-22T21:51:01Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/first_look_verdicts_read.py --report`

```
engine file: engine_20261222T135556Z.json  generated: 2026-12-22T13:49:01Z
summary: {"cells": 49, "logging": 49, "with_outcomes": 46, "reached_look": 25}
cells with a released verdict: 25 of 49

cell | n | d-Brier vs market [95% CI] | d-Brier vs climatology [95% CI] | verdict | next look
NFL_NFL_GAME_TOTAL_T1 | 150 | -0.0128 [-0.0230, -0.0029] | -0.0007 [-0.0076, +0.0063] | RULED_OUT  [MODEL WORSE THAN CLIMATOLOGY] | first look reached
NFL_NFL_GAME_TOTAL_T2 | 150 | -0.0143 [-0.0245, -0.0041] | -0.0007 [-0.0072, +0.0058] | RULED_OUT  [MODEL WORSE THAN CLIMATOLOGY] | first look reached
NFL_NFL_GAME_TOTAL_T3 | 150 | -0.0140 [-0.0243, -0.0038] | -0.0015 [-0.0079, +0.0050] | RULED_OUT  [MODEL WORSE THAN CLIMATOLOGY] | first look reached
NFL_NFL_MONEYLINE_T1 | 150 | -0.0119 [-0.0284, +0.0047] | +0.0367 [+0.0154, +0.0590] | SHADOW | first look reached
NFL_NFL_MONEYLINE_T2 | 150 | -0.0116 [-0.0281, +0.0046] | +0.0367 [+0.0147, +0.0576] | SHADOW | first look reached
NFL_NFL_MONEYLINE_T3 | 150 | -0.0123 [-0.0287, +0.0036] | +0.0374 [+0.0162, +0.0584] | SHADOW | first look reached
NFL_NFL_SPREAD_T1 | 150 | -0.0116 [-0.0210, -0.0021] | +0.0238 [+0.0116, +0.0367] | RULED_OUT | first look reached
NFL_NFL_SPREAD_T2 | 150 | -0.0112 [-0.0202, -0.0016] | +0.0237 [+0.0114, +0.0354] | RULED_OUT | first look reached
NFL_NFL_SPREAD_T3 | 150 | -0.0117 [-0.0206, -0.0028] | +0.0242 [+0.0125, +0.0365] | RULED_OUT | first look reached
NFL_NFL_TEAM_TOTAL_T1 | 150 | -0.0083 [-0.0140, -0.0022] | +0.0070 [+0.0012, +0.0128] | RULED_OUT | first look reached
NFL_NFL_TEAM_TOTAL_T2 | 150 | -0.0089 [-0.0148, -0.0033] | +0.0070 [+0.0010, +0.0126] | RULED_OUT | first look reached
NFL_NFL_TEAM_TOTAL_T3 | 150 | -0.0095 [-0.0154, -0.0035] | +0.0069 [+0.0011, +0.0127] | RULED_OUT | first look reached
NFLQB_NFL_MONEYLINE_T1 | 150 | -0.0080 [-0.0233, +0.0058] | +0.0374 [+0.0177, +0.0581] | SHADOW | first look reached
NBA_NBA_GAME_TOTAL_T1 | 400 | -0.0064 [-0.0116, -0.0011] | +0.0064 [-0.0053, +0.0177] | RULED_OUT | first look reached
NBA_NBA_GAME_TOTAL_T2 | 150 | -0.0113 [-0.0194, -0.0035] | +0.0090 [-0.0115, +0.0310] | RULED_OUT | first look reached
NBA_NBA_GAME_TOTAL_T3 | 150 | -0.0140 [-0.0238, -0.0042] | +0.0179 [-0.0020, +0.0380] | RULED_OUT | first look reached
NBA_NBA_MONEYLINE_T1 | 400 | -0.0194 [-0.0298, -0.0080] | +0.0224 [+0.0022, +0.0423] | RULED_OUT | first look reached
NBA_NBA_MONEYLINE_T2 | 400 | -0.0186 [-0.0287, -0.0084] | +0.0258 [+0.0063, +0.0443] | RULED_OUT | first look reached
NBA_NBA_MONEYLINE_T3 | 150 | -0.0274 [-0.0483, -0.0075] | +0.0423 [+0.0118, +0.0720] | RULED_OUT | first look reached
NBA_NBA_SPREAD_T1 | 400 | -0.0123 [-0.0182, -0.0066] | +0.0037 [-0.0072, +0.0139] | RULED_OUT | first look reached
NBA_NBA_SPREAD_T2 | 400 | -0.0142 [-0.0200, -0.0086] | +0.0030 [-0.0079, +0.0133] | RULED_OUT | first look reached
NBA_NBA_SPREAD_T3 | 150 | -0.0155 [-0.0260, -0.0047] | +0.0175 [-0.0009, +0.0364] | RULED_OUT | first look reached
NBA_NBA_TEAM_TOTAL_T1 | 400 | -0.0063 [-0.0103, -0.0023] | +0.0060 [-0.0016, +0.0139] | RULED_OUT | first look reached
NBA_NBA_TEAM_TOTAL_T2 | 150 | -0.0111 [-0.0173, -0.0047] | +0.0188 [+0.0053, +0.0328] | RULED_OUT | first look reached
NBA_NBA_TEAM_TOTAL_T3 | 150 | -0.0126 [-0.0211, -0.0038] | +0.0215 [+0.0075, +0.0352] | RULED_OUT | first look reached

tally: {"RULED_OUT": 21, "SHADOW": 4}

- NFL_NFL_GAME_TOTAL_T1: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0487 kmult +0.0546; look 150, digest 0e6bc5763ee73f42, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_GAME_TOTAL_T2: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0534 kmult +0.0593; look 150, digest 0e6bc5763ee73f42, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_GAME_TOTAL_T3: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0585 kmult +0.0644; look 150, digest 575fd84830a70994, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_MONEYLINE_T1: rule: CI spans zero; E_net k007 +0.0708 kmult +0.0782; look 150, digest 0e6bc5763ee73f42, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_MONEYLINE_T2: rule: CI spans zero; E_net k007 +0.0700 kmult +0.0774; look 150, digest 0e6bc5763ee73f42, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_MONEYLINE_T3: rule: CI spans zero; E_net k007 +0.0699 kmult +0.0773; look 150, digest d6a1818289649f9d, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_SPREAD_T1: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0547 kmult +0.0606; look 150, digest 0e6bc5763ee73f42, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_SPREAD_T2: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0555 kmult +0.0613; look 150, digest 0e6bc5763ee73f42, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_SPREAD_T3: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0564 kmult +0.0622; look 150, digest 0623d1cabe8e219b, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_TEAM_TOTAL_T1: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0340 kmult +0.0389; look 150, digest 0e6bc5763ee73f42, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_TEAM_TOTAL_T2: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0401 kmult +0.0449; look 150, digest 0e6bc5763ee73f42, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFL_NFL_TEAM_TOTAL_T3: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0458 kmult +0.0506; look 150, digest 575fd84830a70994, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NFLQB_NFL_MONEYLINE_T1: rule: CI spans zero; E_net k007 +0.0621 kmult +0.0694; look 150, digest 0924343ca67be51e, frozen=False; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_GAME_TOTAL_T1: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0115 kmult +0.0169; look 400, digest 4dbcc24cf54a1a0d, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_GAME_TOTAL_T2: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0397 kmult +0.0453; look 150, digest 9ba1ab360f963b74, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_GAME_TOTAL_T3: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0576 kmult +0.0631; look 150, digest f0dfcf1bc6368cd9, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_MONEYLINE_T1: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0626 kmult +0.0699; look 400, digest 947999e08936346f, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_MONEYLINE_T2: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0623 kmult +0.0696; look 400, digest 7988582d9a143536, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_MONEYLINE_T3: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0875 kmult +0.0948; look 150, digest 23bfca37f826597f, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_SPREAD_T1: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0246 kmult +0.0299; look 400, digest 4dbcc24cf54a1a0d, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_SPREAD_T2: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0476 kmult +0.0529; look 400, digest 0f872820c5a76cf6, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_SPREAD_T3: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0626 kmult +0.0679; look 150, digest 26dcbf8d19e50d26, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_TEAM_TOTAL_T1: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0039 kmult +0.0091; look 400, digest fac0ac35c8e6e32e, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_TEAM_TOTAL_T2: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0373 kmult +0.0429; look 150, digest ad85a4f8bd361ee5, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}
- NBA_NBA_TEAM_TOTAL_T3: rule: delta vs market < 0 with the CI upper bound < 0; E_net k007 +0.0567 kmult +0.0622; look 150, digest 43a4316bd838e768, frozen=True; next-look projection {"date": null, "note": "first look reached", "method": "schedule"}

--- FIRST_LOOK_REPORT.md
# First-look REPORT (released cells only)

Sign convention: `delta_brier_vs_X = Brier(X) - Brier(model)`; positive = model better.
Scoring unit: first ledger row per (market_ticker, band); inference: game-cluster bootstrap.

| cell | status | n (games scored) | delta-Brier vs market (95% CI) | delta-Brier vs climatology (95% CI) | verdict |
|---|---|---:|---|---|---|
| NFL_NFL_GAME_TOTAL_T1 | JUDGED | 150 | -0.0128  95% CI [-0.0230, -0.0029] | -0.0007  95% CI [-0.0076, +0.0063] ⚠ model worse than climatology | **RULED_OUT** |
| NFL_NFL_GAME_TOTAL_T2 | JUDGED | 150 | -0.0143  95% CI [-0.0245, -0.0041] | -0.0007  95% CI [-0.0072, +0.0058] ⚠ model worse than climatology | **RULED_OUT** |
| NFL_NFL_GAME_TOTAL_T3 | JUDGED | 150 | -0.0140  95% CI [-0.0243, -0.0038] | -0.0015  95% CI [-0.0079, +0.0050] ⚠ model worse than climatology | **RULED_OUT** |
| NFL_NFL_MONEYLINE_T1 | JUDGED | 150 | -0.0119  95% CI [-0.0284, +0.0047] | +0.0367  95% CI [+0.0154, +0.0590] | **SHADOW** |
| NFL_NFL_MONEYLINE_T2 | JUDGED | 150 | -0.0116  95% CI [-0.0281, +0.0046] | +0.0367  95% CI [+0.0147, +0.0576] | **SHADOW** |
| NFL_NFL_MONEYLINE_T3 | JUDGED | 150 | -0.0123  95% CI [-0.0287, +0.0036] | +0.0374  95% CI [+0.0162, +0.0584] | **SHADOW** |
| NFL_NFL_SPREAD_T1 | JUDGED | 150 | -0.0116  95% CI [-0.0210, -0.0021] | +0.0238  95% CI [+0.0116, +0.0367] | **RULED_OUT** |
| NFL_NFL_SPREAD_T2 | JUDGED | 150 | -0.0112  95% CI [-0.0202, -0.0016] | +0.0237  95% CI [+0.0114, +0.0354] | **RULED_OUT** |
| NFL_NFL_SPREAD_T3 | JUDGED | 150 | -0.0117  95% CI [-0.0206, -0.0028] | +0.0242  95% CI [+0.0125, +0.0365] | **RULED_OUT** |
| NFL_NFL_TEAM_TOTAL_T1 | JUDGED | 150 | -0.0083  95% CI [-0.0140, -0.0022] | +0.0070  95% CI [+0.0012, +0.0128] | **RULED_OUT** |
| NFL_NFL_TEAM_TOTAL_T2 | JUDGED | 150 | -0.0089  95% CI [-0.0148, -0.0033] | +0.0070  95% CI [+0.0010, +0.0126] | **RULED_OUT** |
| NFL_NFL_TEAM_TOTAL_T3 | JUDGED | 150 | -0.0095  95% CI [-0.0154, -0.0035] | +0.0069  95% CI [+0.0011, +0.0127] | **RULED_OUT** |
| NFLQB_NFL_MONEYLINE_T1 | JUDGED | 150 | -0.0080  95% CI [-0.0233, +0.0058] | +0.0374  95% CI [+0.0177, +0.0581] | **SHADOW** |
| NBA_NBA_GAME_TOTAL_T1 | JUDGED | 400 | -0.0064  95% CI [-0.0116, -0.0011] | +0.0064  95% CI [-0.0053, +0.0177] | **RULED_OUT** |
| NBA_NBA_GAME_TOTAL_T2 | JUDGED | 150 | -0.0113  95% CI [-0.0194, -0.0035] | +0.0090  95% CI [-0.0115, +0.0310] | **RULED_OUT** |
| NBA_NBA_GAME_TOTAL_T3 | JUDGED | 150 | -0.0140  95% CI [-0.0238, -0.0042] | +0.0179  95% CI [-0.0020, +0.0380] | **RULED_OUT** |
| NBA_NBA_MONEYLINE_T1 | JUDGED | 400 | -0.0194  95% CI [-0.0298, -0.0080] | +0.0224  95% CI [+0.0022, +0.0423] | **RULED_OUT** |
| NBA_NBA_MONEYLINE_T2 | JUDGED | 400 | -0.0186  95% CI [-0.0287, -0.0084] | +0.0258  95% CI [+0.0063, +0.0443] | **RULED_OUT** |
| NBA_NBA_MONEYLINE_T3 | JUDGED | 150 | -0.0274  95% CI [-0.0483, -0.0075] | +0.0423  95% CI [+0.0118, +0.0720] | **RULED_OUT** |
| NBA_NBA_SPREAD_T1 | JUDGED | 400 | -0.0123  95% CI [-0.0182, -0.0066] | +0.0037  95% CI [-0.0072, +0.0139] | **RULED_OUT** |
| NBA_NBA_SPREAD_T2 | JUDGED | 400 | -0.0142  95% CI [-0.0200, -0.0086] | +0.0030  95% CI [-0.0079, +0.0133] | **RULED_OUT** |
| NBA_NBA_SPREAD_T3 | JUDGED | 150 | -0.0155  95% CI [-0.0260, -0.0047] | +0.0175  95% CI [-0.0009, +0.0364] | **RULED_OUT** |
| NBA_NBA_TEAM_TOTAL_T1 | JUDGED | 400 | -0.0063  95% CI [-0.0103, -0.0023] | +0.0060  95% CI [-0.0016, +0.0139] | **RULED_OUT** |
| NBA_NBA_TEAM_TOTAL_T2 | JUDGED | 150 | -0.0111  95% CI [-0.0173, -0.0047] | +0.0188  95% CI [+0.0053, +0.0328] | **RULED_OUT** |
| NBA_NBA_TEAM_TOTAL_T3 | JUDGED | 150 | -0.0126  95% CI [-0.0211, -0.0038] | +0.0215  95% CI [+0.0075, +0.0352] | **RULED_OUT** |

### NFL_NFL_GAME_TOTAL_T1
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0487, kmult +0.0546
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0e6bc5763ee73f42...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_GAME_TOTAL_T2
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0534, kmult +0.0593
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0e6bc5763ee73f42...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_GAME_TOTAL_T3
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0585, kmult +0.0644
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `575fd84830a70994...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_MONEYLINE_T1
- verdict **SHADOW** - rule: CI spans zero
- E_net per contract (entry, expected): k007 +0.0708, kmult +0.0782
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0e6bc5763ee73f42...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_MONEYLINE_T2
- verdict **SHADOW** - rule: CI spans zero
- E_net per contract (entry, expected): k007 +0.0700, kmult +0.0774
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0e6bc5763ee73f42...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_MONEYLINE_T3
- verdict **SHADOW** - rule: CI spans zero
- E_net per contract (entry, expected): k007 +0.0699, kmult +0.0773
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `d6a1818289649f9d...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_SPREAD_T1
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0547, kmult +0.0606
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0e6bc5763ee73f42...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_SPREAD_T2
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0555, kmult +0.0613
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0e6bc5763ee73f42...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_SPREAD_T3
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0564, kmult +0.0622
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0623d1cabe8e219b...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_TEAM_TOTAL_T1
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0340, kmult +0.0389
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0e6bc5763ee73f42...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_TEAM_TOTAL_T2
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0401, kmult +0.0449
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0e6bc5763ee73f42...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFL_NFL_TEAM_TOTAL_T3
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0458, kmult +0.0506
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `575fd84830a70994...`, frozen=True
- pre-registration: EXP-037 NFL pre-registration (2026-10-02): first look judged n=60 settled games per cell, second look 150; no scoring before judged n; models frozen

### NFLQB_NFL_MONEYLINE_T1
- verdict **SHADOW** - rule: CI spans zero
- E_net per contract (entry, expected): k007 +0.0621, kmult +0.0694
- bootstrap: B=2000, seed=20261002, unit=game-cluster
- release: look 150, 150 games, digest `0924343ca67be51e...`, frozen=False
- pre-registration: NFL QB-challenger pre-registration (ACCEPTED 2026-10-10) + addendum: judged cell is C2 vs the Kalshi mid under the EXP-037 rule (looks 60/150, same n and verdict rule as NFL); C1 vs frozen descriptive only; the earlier 984-game gate is withdrawn; models frozen

### NBA_NBA_GAME_TOTAL_T1
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0115, kmult +0.0169
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 400, 400 games, digest `4dbcc24cf54a1a0d...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_GAME_TOTAL_T2
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0397, kmult +0.0453
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 150, 150 games, digest `9ba1ab360f963b74...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_GAME_TOTAL_T3
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0576, kmult +0.0631
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 150, 150 games, digest `f0dfcf1bc6368cd9...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_MONEYLINE_T1
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0626, kmult +0.0699
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 400, 400 games, digest `947999e08936346f...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_MONEYLINE_T2
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0623, kmult +0.0696
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 400, 400 games, digest `7988582d9a143536...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_MONEYLINE_T3
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0875, kmult +0.0948
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 150, 150 games, digest `23bfca37f826597f...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_SPREAD_T1
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0246, kmult +0.0299
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 400, 400 games, digest `4dbcc24cf54a1a0d...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_SPREAD_T2
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0476, kmult +0.0529
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 400, 400 games, digest `0f872820c5a76cf6...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_SPREAD_T3
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0626, kmult +0.0679
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 150, 150 games, digest `26dcbf8d19e50d26...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_TEAM_TOTAL_T1
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0039, kmult +0.0091
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 400, 400 games, digest `fac0ac35c8e6e32e...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_TEAM_TOTAL_T2
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0373, kmult +0.0429
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 150, 150 games, digest `ad85a4f8bd361ee5...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006

### NBA_NBA_TEAM_TOTAL_T3
- verdict **RULED_OUT** - rule: delta vs market < 0 with the CI upper bound < 0
- E_net per contract (entry, expected): k007 +0.0567, kmult +0.0622
- bootstrap: B=2000, seed=20261006, unit=game-cluster
- release: look 150, 150 games, digest `43a4316bd838e768...`, frozen=True
- pre-registration: EXP-038 NBA pre-registration (2026-10-06): first look judged n=150 settled regular-season games per cell, second look 400; preseason excluded from judged n; seed 20261006



```
