# W171.2 — PARKED mid-pull (2026-12-22, operator closed the laptop). No result yet; no verdict.

Done: claim; four window rows reproduced (point estimates match, interval ends differ slightly); analysis set and rules locked
(661bf17); sportsbook search (Caesars SGP guide: correlation adjustment on leg prices, no hold figure; arXiv 2611.10152);
`w171_2_score.py` written and run once on made-up data only. Leg quotes partly pulled (`w171_2_quotes_partial.jsonl.gz`, of 2,015).

Resume (from the repo root of this worktree):
1. `mkdir -p <work> && gunzip -c 12_EXPLORATORY/pot_of_gold/w171_2_quotes_partial.jsonl.gz > <work>/quotes.jsonl`
2. `python3 -u 12_EXPLORATORY/pot_of_gold/w171_2_pull.py pull --work <work>` (resumes; then pulls 48,586 leg results; about 12-15 min)
3. `python3 12_EXPLORATORY/pot_of_gold/w171_2_score.py`, then delete the partial file and this note.

Still to do: score steps 2-5; re-pull one 5-minute trade window from 11-07; RESULT_W171_2.md; HYPOTHESIS_DOCTRINE row;
PREREG_DRAFT_COMBO_SELL_1.md unless KILL; GG entry: money.fee_multiplier reads combo tickers' series as KXMVECROSSCATEGORY*, not KXMVE,
so their maker fee comes back 0 (use "KXMVE"); /session-end, prepush_check, one push, PR.

Declare in the result: the pair lift's price-based version (leg mids as the expectation) is a departure from "from leg results alone";
report both. Report the taker-yes-only cut (only a taker-yes print lifts a posted ask).
