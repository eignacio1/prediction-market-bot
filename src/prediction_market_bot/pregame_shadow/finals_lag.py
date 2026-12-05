"""W146.5: finals-lag alarm. Is a settle source behind the games it should have settled? (GG-2033 / GG-2036 class)

When ESPN died on 12-02, NBA settlement stalled for two days with no alarm: the settle cron's staleness check reads only the
LOG's mtime, so a run that settled 0 new rows looked fresh. This asks the data instead: for each sport settled from final scores
(NFL, MLB, NBA), how many logged game markets are past ``settle_result.overdue`` (game date + 30h + 24h grace, i.e. the final is
more than a day late) and still have NO settled row? Kalshi's own result for such a market, when the cache has it, is named
(``kalshi_has_result``): "the finals are behind the Kalshi results". Reads files only, writes nothing, touches no order / cron.

Game dates come from the ticker (``KXNBAGAME-26DEC02LALDEN-LAL`` -> 2026-12-02). Preseason / excluded rows and player-prop files are
not game markets for judged n and are not counted. NHL settles from Kalshi's result (no finals source to lag) and is not judged here.
Off-days and off-season have no overdue games, so they are never alarms; a checkout without the ledgers prints "cannot check".
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional

from prediction_market_bot.pregame_shadow.settle_result import overdue

SPORTS = ("NFL", "MLB", "NBA")
_TKR_DATE = re.compile(r"-(\d{2})([A-Z]{3})(\d{2})")
_MON = {m: i for i, m in enumerate(("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"), 1)}


def ticker_date(t: str) -> Optional[date]:
    m = _TKR_DATE.search(t)
    if not m or m.group(2) not in _MON:
        return None
    try:
        return date(2000 + int(m.group(1)), _MON[m.group(2)], int(m.group(3)))
    except ValueError:
        return None


@dataclass
class SportLag:
    sport: str
    checked: bool = True
    note: str = ""
    logged: int = 0                  # distinct game-market tickers in the judged ledgers
    settled: int = 0
    overdue_unsettled: int = 0       # past game end + 24h with no settled row
    oldest_overdue: Optional[date] = None
    newest_settled_date: Optional[date] = None
    kalshi_has_result: int = 0       # of the overdue ones, how many the Kalshi result cache already holds
    examples: list = field(default_factory=list)

    @property
    def alarm(self) -> bool:
        return self.checked and self.overdue_unsettled > 0


def _tickers(path: Path, judged_only: bool) -> set:
    out = set()
    with path.open() as fh:  # ledger-read-ok: streamed, only the ticker is kept
        for ln in fh:
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if judged_only and (r.get("excluded_from_judged_n") or r.get("season_phase") == "preseason"):
                continue
            t = r.get("market_ticker")
            if t:
                out.add(t)
    return out


def sport_lag(sport: str, ledger_dir: Path, now: Optional[datetime] = None, kalshi_known=None) -> SportLag:
    """``kalshi_known(ticker) -> dict | None`` is the result cache's offline lookup (optional)."""
    res = SportLag(sport)
    files = [p for p in sorted(ledger_dir.glob(f"{sport}_*_T[123].jsonl")) if "PLAYER" not in p.name]
    if not files:
        res.checked, res.note = False, f"no {sport}_*_T[123].jsonl in {ledger_dir}"
        return res
    logged, settled = set(), set()
    for p in files:
        logged |= _tickers(p, True)
        sp = ledger_dir / "settled" / p.name
        if sp.exists():
            settled |= _tickers(sp, False)
    res.logged, res.settled = len(logged), len(logged & settled)
    for t in sorted(logged):
        d = ticker_date(t)
        if d is None:
            continue
        if t in settled:
            if res.newest_settled_date is None or d > res.newest_settled_date:
                res.newest_settled_date = d
            continue
        if overdue(d, now):
            res.overdue_unsettled += 1
            if res.oldest_overdue is None or d < res.oldest_overdue:
                res.oldest_overdue = d
            if kalshi_known is not None and kalshi_known(t):
                res.kalshi_has_result += 1
            if len(res.examples) < 3:
                res.examples.append(t)
    return res


def run(root: Path, now: Optional[datetime] = None) -> list[SportLag]:
    from prediction_market_bot.pregame_shadow.kalshi_results import ResultCache
    cache = ResultCache(root / "data" / "cache" / "kalshi_settled_results.jsonl", max_calls=0)
    return [sport_lag(s, root / "exp_output" / "PREGAME_SHADOW", now, cache.known) for s in SPORTS]


def render(lags: list[SportLag], now: Optional[datetime] = None) -> list[str]:
    now = now or datetime.now(timezone.utc)
    lines = []
    for r in lags:
        if not r.checked:
            lines.append(f"  {r.sport}: cannot check ({r.note})")
        elif r.alarm:
            lines.append(f"  ALARM {r.sport}: {r.overdue_unsettled} game markets more than a day past their end have NO settled row "
                         f"(oldest game {r.oldest_overdue}; newest settled game {r.newest_settled_date}); Kalshi's cached result "
                         f"exists for {r.kalshi_has_result} of them; e.g. {', '.join(r.examples)}")
        else:
            lines.append(f"  ok {r.sport}: {r.settled}/{r.logged} settled, 0 overdue unsettled (newest settled game {r.newest_settled_date})")
    return lines


def main() -> int:
    root = Path(__file__).resolve().parents[3]
    for ln in render(run(root)):
        print(ln)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
