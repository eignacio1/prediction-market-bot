"""Read-only intake of Muse's sports-intel archive (W113.4, B-087).

The archive is read, never written, and always at a pinned commit.  Nothing
read here feeds a model until ``grade`` marks the table family VERIFIED by
recompute from the bot's own free data (charter §3, §5).
"""
# W135.4 (GG-2014): lazy exports. `.archive` imports pandas (and pyarrow behind it, ~55 MB resident); filter_supply imports
# `archive_intake.nba_distance_filters` on every NBA shadow row, which used to load all of that for a module that needs none of it.
# `from prediction_market_bot.archive_intake import Archive` still works (PEP 562); pinned by tests/test_c1_lazy_exports.py.
import importlib

_LAZY = {"Archive": ".archive", "ArchiveError": ".archive", "ensure_clone": ".fetch"}

__all__ = list(_LAZY)


def __getattr__(name):
    mod = _LAZY.get(name)
    if mod is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    val = getattr(importlib.import_module(mod, __name__), name)
    globals()[name] = val
    return val
