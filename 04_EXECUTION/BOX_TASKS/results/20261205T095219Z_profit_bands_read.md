# Box task `profit_bands_read` — 20261205T095219Z_profit_bands_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T095219Z_profit_bands_read.toml`
- note: SW-10 Wave 145 close (after #717/#719/#720/#721 merged)
- ran: 2026-12-05T09:59:32Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/profit_bands_read.py`

```
[mem-wait] waited 0s; MemAvailable=478MB floor=250MB max_wait=40s
{
 "basis": "theoretical",
 "by_sport": {
  "MLB": {
   "cells_with_leaves": 12,
   "loose": 0,
   "middle": 0,
   "strict": 0
  },
  "NBA": {
   "cells_with_leaves": 12,
   "loose": 0,
   "middle": 0,
   "strict": 0
  },
  "NFL": {
   "cells_with_leaves": 12,
   "loose": 0,
   "middle": 0,
   "strict": 0
  },
  "NHL": {
   "cells_with_leaves": 9,
   "loose": 0,
   "middle": 0,
   "strict": 0
  }
 },
 "calibration": {
  "pooled_rule": {
   "held_games": 17,
   "held_out_hi": 0.03398,
   "held_out_lo": -0.06983,
   "held_out_realised": -0.01274,
   "held_rows": 82,
   "leaves_picked": 8,
   "pooled_posterior_predicted": 8e-05,
   "raw_fit_mean_predicted": 0.01515
  },
  "raw_fit_rule": {
   "held_games": 165,
   "held_out_hi": 0.00028,
   "held_out_lo": -0.02694,
   "held_out_realised": -0.01313,
   "held_rows": 17755,
   "leaves_picked": 115,
   "pooled_posterior_predicted": -0.01537,
   "raw_fit_mean_predicted": 0.01867
  }
 },
 "cells": {
  "cells_with_leaves": 45,
  "loose": 0,
  "middle": 0,
  "strict": 0
 },
 "corpus_cut_utc": "2026-11-12T00:25:00Z",
 "fills_mechanics": {
  "basis": "realised (pre-cut, DESCRIPTIVE)",
  "coef": [
   -0.040416,
   -0.048643,
   -0.207489,
   -0.052717
  ],
  "cut": "2026-11-20T20:00:00Z",
  "features": [
   "spread_c",
   "log_contracts",
   "maker_share",
   "log1p_hours"
  ],
  "fills_settled_pre_cut": 157,
  "games": 26,
  "n": 92,
  "se": [
   0.045024,
   0.070348,
   0.114297,
   0.080557
  ],
  "skipped_missing_spread_or_size": 65
 },
 "frozen_map_games": {
  "fit": 375,
  "same_split": false,
  "test": 161
 },
 "games": {
  "fit": 382,
  "held": 165
 },
 "leaves": {
  "loose": 0,
  "middle": 0,
  "strict": 0
 },
 "mechanics_skill": {
  "FADE": {
   "held_rows": 34957,
   "skill": 0.020444,
   "spread_c": -0.006488,
   "spread_c_se": 0.000367
  },
  "MODEL_FADE": {
   "held_rows": 23987,
   "skill": -0.001668,
   "spread_c": -0.003282,
   "spread_c_se": 0.001542
  },
  "MOMENTUM": {
   "held_rows": 13745,
   "skill": 0.000946,
   "spread_c": -0.004708,
   "spread_c_se": 0.003714
  },
  "RIDE": {
   "held_rows": 34957,
   "skill": 0.006989,
   "spread_c": -0.003251,
   "spread_c_se": 0.000361
  }
 },
 "power": {
  "armed_with_min_games": 1,
  "armed_with_no_held_games": 81,
  "leaves": 356,
  "leaves_with_arm": 82,
  "median_mde80_at_min_games": 0.08101
 },
 "range_cells": [
  0,
  0,
  0
 ],
 "read_utc": "2026-12-05T09:53:18Z",
 "realised": {
  "basis": "realised",
  "cells_total": 26,
  "loose_cells": 2,
  "n_fills": 296,
  "note": "middle / strict not computable from the published look output (no per-cell posterior, no BH list)",
  "source": "H-EXEC-4 look output, cut 2026-11-20T20:00:00+00:00"
 },
 "realised_loose_cells": 2,
 "result_file": "/opt/prediction-market-bot/exp_output/PROFIT_BANDS/result.json",
 "top_leaves": [
  {
   "arm": "RIDE",
   "held_games": 17,
   "highest": null,
   "leaf": "NFL|NFL_TEAM_TOTAL|T3|4|flat",
   "lo": -0.06983,
   "mde80": 0.08101,
   "mean": -0.01274,
   "p_pos": 0.5855
  },
  {
   "arm": "RIDE",
   "held_games": 0,
   "highest": null,
   "leaf": "MLB|MLB_GAME_TOTAL|T1|2|na",
   "lo": null,
   "mde80": null,
   "mean": null,
   "p_pos": null
  },
  {
   "arm": "RIDE",
   "held_games": 0,
   "highest": null,
   "leaf": "MLB|MLB_GAME_TOTAL|T1|3|na",
   "lo": null,
   "mde80": null,
   "mean": null,
   "p_pos": null
  },
  {
   "arm": "RIDE",
   "held_games": 0,
   "highest": null,
   "leaf": "MLB|MLB_GAME_TOTAL|T1|4|na",
   "lo": null,
   "mde80": null,
   "mean": null,
   "p_pos": null
  },
  {
   "arm": "RIDE",
   "held_games": 0,
   "highest": null,
   "leaf": "MLB|MLB_GAME_TOTAL|T2|2|down",
   "lo": null,
   "mde80": null,
   "mean": null,
   "p_pos": null
  },
  {
   "arm": "RIDE",
   "held_games": 0,
   "highest": null,
   "leaf": "MLB|MLB_GAME_TOTAL|T2|2|flat",
   "lo": null,
   "mde80": null,
   "mean": null,
   "p_pos": null
  },
  {
   "arm": "RIDE",
   "held_games": 0,
   "highest": null,
   "leaf": "MLB|MLB_GAME_TOTAL|T2|2|na",
   "lo": null,
   "mde80": null,
   "mean": null,
   "p_pos": null
  },
  {
   "arm": "RIDE",
   "held_games": 0,
   "highest": null,
   "leaf": "MLB|MLB_GAME_TOTAL|T2|2|up",
   "lo": null,
   "mde80": null,
   "mean": null,
   "p_pos": null
  }
 ]
}

```
