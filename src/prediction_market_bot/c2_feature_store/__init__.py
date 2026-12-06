# C2: Feature Store
# Phase active: Phase 3+
# Maintains temporally-safe feature sets for model training and inference.
# INVARIANT: temporal_cutoff field is REQUIRED on every feature record.
# INVARIANT: Outcome data (DS-03) NEVER enters this component (TI-03).
# See: DATA_FLOWS_LINEAGE.md TI-01 through TI-04, INTERFACES_CONTRACTS.md IF-C1-C2

# W148.2 (B-149): ``features`` imports pandas (~45 MB resident); a sibling module such as ``nhl_features`` (stdlib only) paid for it
# through this package. ``FeatureStore`` still resolves from the package: PEP 562 imports it on first attribute access.
__all__ = ["FeatureStore"]


def __getattr__(name):
    if name == "FeatureStore":
        from prediction_market_bot.c2_feature_store.features import FeatureStore
        return FeatureStore
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
