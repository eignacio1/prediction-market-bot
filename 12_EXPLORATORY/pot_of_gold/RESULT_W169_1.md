# W169.1: settle the quoted combos (H-COMBO-FADE-1)

**Verdict (routing):** the fade path is **not built**. H-COMBO-FADE-1 is a hypothesis closed for now (W169.1, parked for R&D).
Demo's RFQ answer is a fixed stub, not a retail price; on the settled quotes the engine did not score better than it and the hit
rate was not below it. Descriptive at this n. Data read 2026-12-21.

## 1. Our own RFQ quotes: partial local table

Source: quote records in the committed box result tails (`04_EXECUTION/BOX_TASKS/results/`), not the box ledger. 29 answered,
**15 settled**, 14 with no leg list reachable here (demo had purged the market). This subset is whatever demo still held, so it
is not a random sample. 4 nights (11-25 to 11-30). Every settled quote is YES 0.45. Demo result and leg-derived result
disagreed on 0 rows. The box key below reads the full set.

| Cut | n | Quote | Engine | Hit | Brier quote / engine | Log loss quote / engine |
|---|---|---|---|---|---|---|
| all | 15 | .450 | .273 | .467 | .249 / .252 | .692 / .701 |
| 2 legs | 3 | .450 | .380 | .667 | .269 / .220 | |
| 3 legs | 2 | .450 | .512 | 1.000 | .303 / .239 | |
| 4 legs | 3 | .450 | .176 | .333 | .236 / .322 | |
| 5-7 legs | 4 | .450 | .298 | .250 | .228 / .261 | |
| 8+ legs | 3 | .450 | .071 | .333 | .236 / .211 | |

Night-clustered 90% intervals, all 15: hit minus quote +.017 [-.450, +.133]; hit minus engine +.193 [-.311, +.334]; Brier engine
minus quote +.003 [-.045, +.020]; buying NO at the quote, after fee, -.034 [-.151, +.433].

Per combo (ticker suffix after `KXMVECROSSCATEGORY-`; every quote 0.45):

| Night | Combo | Legs | Engine | Result |
|---|---|---|---|---|
| 11-25 | S2026MTGXXVLN7MSWMP5T-QWFIPZMYC | 4 | .349 | no |
| 11-25 | S2026XEVQ377D4HXQLPWD-RUFAWWMKS | 7 | .605 | no |
| 11-26 | S2026H2QOXLBMTQDDJNFS-ED4J4K2HU | 2 | .2005 | no |
| 11-29 | S2026A6FUDQ75BI4G4357-O2RQR25RH | 13 | .205 | yes |
| 11-29 | S2026IOUJQYWIEKT7FCJ3-ZW5F6TPXU | 5 | .249 | yes |
| 11-29 | S2026MZ33CH3I6K6BS2EX-4XBJP7E5P | 5 | .0033 | no |
| 11-29 | S2026VGDV7PYUW223HTBJ-OT64UGDHC | 3 | .4975 | yes |
| 11-29 | S2026WOM6U2OAUYSPGKML-PJBYMVBFW | 7 | .337 | no |
| 11-29 | S2026ZLV2JBOZJRO7NJ7K-5UYSH3JU6 | 2 | .637 | yes |
| 11-30 | S202647S756O53XWV6MZA-X73FVUGRN | 4 | .087 | yes |
| 11-30 | S2026AB3GKSAQPUJ2KCH7-6TDLWYOBJ | 4 | .094 | no |
| 11-30 | S2026N3ZT7LY2FMFVGSKY-43TB4QFIF | 3 | .526 | yes |
| 11-30 | S2026NDO7NQDKFVKWTSMA-PDPRQ5TF6 | 8 | .006 | no |
| 11-30 | S2026SZVLVI4TLPESSGFM-VQEKFGG3R | 2 | .302 | yes |
| 11-30 | S2026WYJD6CZLM4F33IL4-BGBPLVYGU | 10 | .0018 | no |

## 2. Public settled combos (add-on): price against result

`combo_public_settle.py` sampled public KXMVE trades, 11-07 to 12-20 (220 five-minute windows at 15, 17, 19, 21, 22 UTC),
kept combos whose legs are all NBA / NFL / NHL and whose sampled trade is at least 4 h pre-game, and settled them on
production. 49,364 combo tickers sampled; dropped 28,564 (a leg in another sport), 6,759 (in game or too close), 164 (void or
open). **13,877 combos, 45 nights.** Night-clustered 90% intervals. "Other side" = buy NO at the traded price, after taker fee.

| Cut | n | Price | Hit | Hit minus price | Other side, net |
|---|---|---|---|---|---|
| all | 13,877 | .106 | .102 | -.0041 [-.0157, +.0092] | -.0010 [-.0143, +.0107] |
| 2 legs | 1,422 | .293 | .288 | -.0050 [-.0307, +.0199] | -.0067 [-.0317, +.0191] |
| 3 legs | 1,477 | .211 | .210 | -.0014 [-.0274, +.0253] | -.0082 [-.0349, +.0179] |
| 4 legs | 1,442 | .156 | .160 | +.0037 [-.0209, +.0310] | -.0115 [-.0388, +.0132] |
| 5-7 legs | 3,169 | .095 | .096 | +.0018 [-.0162, +.0189] | -.0070 [-.0242, +.0110] |
| 8+ legs | 6,367 | .033 | .024 | **-.0092 [-.0148, -.0030]** | **+.0073 [+.0011, +.0128]** |
| same game (taker YES) | 3,403 | .138 | .132 | -.0054 [-.0300, +.0217] | -.0011 [-.0285, +.0235] |
| multi game (taker YES) | 10,258 | .094 | .090 | -.0043 [-.0165, +.0088] | -.0003 [-.0136, +.0119] |

All cuts, including price buckets, taker side and sport, are in `result_w169_1_public.json`.

**Reading:** traded combo prices are close to the hit rate overall. The one large cell where YES is rich is 8+ legs: about 0.9
cents on a 3.3 cent price, about 0.7 cents to the other side after fee. It is one of many cuts looked at after the fact, so it is
a lead, not a finding. The small NBA+NFL+NHL mix (n=146) also shows it and is weaker still.

Code: the public sampler is in this folder; the box read is `scripts/combo_box_settle.py` (it reads ledgers, which this folder's charter forbids).

## Reopen

Run `combo_public_engine_read` (engine against the public price on the same combos) and `combo_rfq_settle_read` (full RFQ set).
Reopen if the engine scores better than the traded price on 8+ leg combos from nights after 12-20, with a pre-registration
written first. A fade there is priced off traded prices, not demo's stub; demo fills at the stub are not execution evidence.

## Not verified

- **Engine on the public sample:** needs the box's shadow rows; not run.
- **Full RFQ set:** 14 of 29 local quotes not settled here; box counts (229 of 247 answered) not re-read.
- **w166_2_nfl_a is not wired into any pricer** (`nfl_joint_structure/RESULT_W166_2.md`), so no NFL same-game correction is in
  any engine price here. The public engine price is a product of leg probabilities, which is wrong for same-game legs.
- The public sample takes one page of trades per window and the earliest sampled trade per combo; it is not volume weighted.
- Fees use the taker schedule in the script; no spread or depth on the NO side was measured.
