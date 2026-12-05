"""W148.3: build ``models/nfl_board_v3_meta.json`` -- the factor-class inputs NFL engine v3 conditions on, read OFF THE CODE.

The D1 manifest (``scripts/distance_to_optimum_d1_manifest.json``) credits a live pre-game model with the factor classes in its meta file's
``feature_names``. v3 has no fitted-feature list of its own (it is a simulation, not a regression), so this derives one from the objects
the simulation actually takes: ``WeatherContext`` (weather), ``GameConditions`` x ``SideCross`` (matchup crosses, per offence), and the
fitted pass-call features in ``v3_params.json``. Nothing here is typed by hand: add an input to those dataclasses and the meta changes,
and ``tests/test_w148_3_nfl_v3_connector.py`` fails until this file is rebuilt. Market lines (spread / total anchors), game state (down,
distance, field position, clock, score) and the board_v2 kernel are real inputs but are NOT factor classes; they are listed apart.

    python3 scripts/nfl_v3_meta_build.py            # write models/nfl_board_v3_meta.json
    python3 scripts/nfl_v3_meta_build.py --check    # exit 1 if the committed file differs from the code
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
OUT = REPO / "models" / "nfl_board_v3_meta.json"
WEATHER_GATES = ("source", "lead_h")          # provenance / priceability gates, not model inputs


def build() -> dict:
    from prediction_market_bot.nfl_engine import board_v3 as b3
    from prediction_market_bot.nfl_engine.weather_factor import WeatherContext

    weather = [f"weather_{f.name}" for f in dataclasses.fields(WeatherContext) if f.name not in WEATHER_GATES]
    cross_fields = [f.name for f in dataclasses.fields(b3.SideCross)]
    sides = [f.name for f in dataclasses.fields(b3.GameConditions) if f.type in (b3.SideCross, "SideCross")]
    matchup = [f"matchup_{s}_off_{c}" for s in sides for c in cross_fields]
    P = b3.params()
    params_raw = b3.PARAMS_PATH.read_bytes()
    # the fitted pass-call logit consumes the weather exposures and the pass / rush crosses directly: say which, from params, so the
    # feature list above cannot drift from what the simulation reads
    pass_feats = list(P["features_pass"])
    consumed = {"weather_exposures": [k for k in ("wind", "cold", "precip") if k in pass_feats],
                "matchup_crosses": [k for k in ("xp", "xr", "xk") if k in pass_feats]}
    return {
        "model_id": "nfl_board_v3",
        "doc": "Factor-class inputs of NFL engine v3 (board_v3 / EXP-NFLD1-001), derived from the code by scripts/nfl_v3_meta_build.py. "
               "feature_names are the weather and matchup inputs the play-by-play simulation conditions its draws on; the market's "
               "spread / total anchors, game state and the board_v2 kernel are inputs but not factor classes (non_factor_inputs).",
        "feature_names": weather + matchup,
        "factor_inputs": {"weather": weather, "matchup": matchup},
        "weather_exposures": ["wind", "cold", "precip"],
        "consumed_by_pass_call_logit": consumed,
        "play_outcome_coefficients": {k: len(P[k]) for k in ("b_sack", "b_int", "b_cmp")},   # intercept + wind, cold, precip, xp, xk (board_v3._Side)
        "non_factor_inputs": ["market main spread (Kalshi ladder median)", "market main total (Kalshi ladder median)",
                              "game state (down, distance, field position, clock, score)",
                              "board_v2 empirical kernel (league scoring library, seasons before the game's)"],
        "gates_not_features": list(WEATHER_GATES),
        "runs_at": "T1 only (nfl_v3_challenger.run_stage); own ledger PREGAME_SHADOW_NFLV3; shadow, no orders",
        "switch": "PM_NFL_ENGINE_V3 (ON since SW-10 D9, 2026-12-04); memory gate may turn it OFF, then no row carries these inputs",
        "params_sha256": hashlib.sha256(params_raw).hexdigest(),
        "source_files": ["src/prediction_market_bot/nfl_engine/board_v3.py", "src/prediction_market_bot/nfl_engine/weather_factor.py",
                         "src/prediction_market_bot/nfl_engine/v3_params.json"],
    }


def render(d: dict) -> str:
    return json.dumps(d, indent=1, sort_keys=True) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    text = render(build())
    if a.check:
        cur = OUT.read_text() if OUT.exists() else ""
        if cur != text:
            print("models/nfl_board_v3_meta.json differs from the code; run scripts/nfl_v3_meta_build.py", file=sys.stderr)
            return 1
        print("ok: meta matches the code")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
