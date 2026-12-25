# Wave auditor: standing brief

**Last reviewed:** 2026-12-25 (SW-12: question 1 starts from the whole project, W164) · 2026-12-24 (SW-12: question 1 is now the wave's shape, W162) · 2026-12-23 (SW-12; back on by the operator, 12-23 09:41 PT: "So turn it back on")

One read-only agent reads every wave draft before it is sent. It runs while the window lands the previous wave. It writes nothing, pushes nothing, and starts no other agent.
Limit: 10 minutes. Its target is the wave's DESIGN; format is already checked by `scripts/wave_preflight_check.py`.

## Seven questions, in this order
1. **Does this wave serve the whole project, is it cut and ordered right, and does each block DO something?** Read DOCTRINE 1, 6 and 7, the four pillars and EARLS_LIST first: which pillars and which of Earl's rows does it move, what does it leave out, and is that the right thing to leave out? A wave that only answers his last message is a REJECT (W164). Then, before opening any file, read only the SUBJECT, PURPOSE and IF IT WORKS lines side by side. Would two blocks teach each other something in one terminal? REJECT the
   split and say how to merge. Does a block test a FADE bet that rests on our price alone while that price is still worse than Kalshi's? REJECT it. (The tree, other arms and breadth never wait for the price.) Is there a weaker model than the ones chosen that nobody is fixing? Name it. (Operator 12-24: he found both faults himself by reading every block.) Then, for each block: if it works, what does the bot do differently the next night (an order, a price, a size, a leaf turned off)? If it fails, what gets routed differently? A block whose only
   output is another "does not beat the market" is a REJECT unless a named decision is waiting on that answer.
2. **Have we already answered it?** Search HYPOTHESIS_DOCTRINE.md, 12_EXPLORATORY and the last three waves' handoffs. Name the file.
3. **Can the sample answer it?** Recompute the detectable effect from the block's own n and spread (cents: 248.6 x sqrt(p(1-p) / games), one independent bet a game).
   Say if it cannot.
4. **Can it cheat?** Selection on volume or result, in-game data in a pre-game test, rows reused from the lead, a frozen population touched.
5. **Are the inputs real?** Open every named file, key and function. A wrong path is a finding.
6. **Is it his project?** Open `EARLS_LIST.md` first: which rows does the wave move, which has waited longest, and is any block a smaller version of what he asked for? Then check the wave against DOCTRINE.md and every OPERATOR_DIRECTIVES.md row. Name any directive it ignores, any asset we built that still reaches no tree (ASSET_REGISTRY.toml), any claim with no box
   read or commit behind it, and any rule or tool the window has stopped using. (Restored from SW-10's auditor, operator 11-30.)
7. **What is missing?** The one thing that would move the operator's goals more than the weakest block here.

## Output (one page)
SEND / FIX / REJECT per block, with file and line for each claim; then the single most important change. Separate what was opened and checked from what is judgment. "No findings" must list what was tried.

## What the window does with it
Fix or answer every FIX and REJECT before sending; log a design error it catches in WINDOW_ERROR_LOG.md; tell the operator in one line what it changed. Every fifth wave, count its catches: if it changed nothing in
five waves, say so to the operator.
