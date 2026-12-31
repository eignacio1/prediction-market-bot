import json, re, sys, collections, io, contextlib
S='/Users/earlignacio/.claude/tmp/claude-501/s/684047977703/scratchpad'
with contextlib.redirect_stdout(io.StringIO()):
    g={}; exec(open(S+'/rows.py').read(), g)
out={r['line']:r for r in g['out']}
sel=json.load(open(S+'/sel.json'))
sl=[x['line'] if isinstance(x,dict) else x for x in sel]
extra=[152,163,168,175,208,210,216,234,300,302,303,305,332,333,422]
pop=sorted({l for l in sl+extra if l in out and not str(out[l]['sec']).startswith('II.8.1') and l not in (138,151,155,198,205)})
DOC='02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md'
lines=open(DOC).read().split('\n')
N,A,F,U='NOT CONNECTED','AVERAGE ONLY','FAIR','UNSURE'
M={}
def m(l,grp,q,why='',mark='',games=None): M[l]=(grp,q,why,mark)
E='12_EXPLORATORY/'
# NOT CONNECTED
m(146,N,'price input, no arm','also average only: judged on log loss')
m(164,N,'engine input shift (before any arm)','also average only: one margin error number')
m(177,N,'engine input (not an arm), Kelly 0','also average only; switch OFF')
m(179,N,'not wired','also average only: one margin error number')
m(211,N,'fitted weight 0 for points and threes','also average only; switch OFF',"NEVER LOST (nothing fitted)")
m(214,N,'log loss vs the engine\'s price plus minutes','also average only; a price term no tree read')
m(215,N,'log loss vs the engine\'s price plus minutes','also average only; a price term no tree read')
m(216,N,'engine input (not an arm), Kelly 0','also average only; weight 0',"NEVER LOST (too little evidence: Holm .14)")
m(218,N,'not wired','also average only')
m(219,N,'not wired','also average only; read worse')
m(220,N,'not wired','also average only; read worse')
m(223,N,'PM_PROPS_C1 default off','also average only: log loss by stat')
m(237,N,'descriptive, no path built')
m(427,N,'props not logging')
m(432,N,'no retro_route family','MLB idle until 2027')
# AVERAGE ONLY
m(123,A,'6 h b +0.017','one slope per horizon; the per-arm read is descriptive')
m(132,A,'NOT SUPPORTED overall')
m(133,A,'−0.0201','one number for all of NFL; it was below zero')
m(135,A,'−0.0256 / row','')
m(141,A,'A pooled arm rule','pooled by design')
m(239,A,'every interval contains 0')
m(240,A,'−0.055 after cost')
m(241,A,'−0.078 [−0.124, −0.027]','22 games; 2027 forward test written')
m(302,A,'paired Brier gain')
m(419,A,'All intervals include 0')
m(420,A,'delta Brier vs market')
m(421,A,'delta Brier vs market','',"NEVER LOST (the 3 moneyline cells: unresolved)")
m(422,A,'UNRESOLVED','accuracy only',"NEVER LOST (too little evidence)")
m(424,A,'no cell rejects at Holm/BH','accuracy of a blend, 53 games')
m(428,A,'66 games','per arm, no branches. One arm read above zero: an idea to test, not a finding')
m(429,A,'not vs market')
m(431,A,'not distinguishable')
m(439,A,'+0.007 per bet','whole sample')
m(441,A,'cost-wall table')
m(449,A,'net -1.4c','one family pooled')
m(450,A,'net -3.2c','all game lines in one number')
m(452,A,'99,864 usable orders','one pooled fill effect')
m(457,A,'intervals exclude zero')
m(458,A,'pooled forward slope criterion fails')
m(494,A,'depth minus base -0.57c per game','branches built, judged on one number')
m(496,A,'ll(ours - mid)','accuracy of half-time rungs, one number each')
m(515,A,'top minus bottom third -3.97c','one score for every reason')
# FAIR
m(122,F,'none net > 0','read family by family',"NEVER LOST (part: 18 prop families underpowered)")
m(124,F,'+0.3-0.5c still to come at +5 min vs 1.9c cost','read by news type',"NEVER LOST (part: confirmations n 6, NFL inactives n 14)")
m(125,F,'0 of 18 cells net > 0','fills seen adversely selected',"NEVER LOST (part: the frozen 15-min rule, 0 fills)")
m(127,F,'0 of 7 testable cells net > 0','per family and price bucket; one LEAD stays unrouted')
m(168,F,'0 of 3 routed leaves change arm','reached the leaf decisions in the look-back')
m(174,F,'0.00c [-0.37, +0.37]','per leaf, in play')
m(210,F,'pooled routed +0.041 [-0.004, +0.083]','per leaf per arm; not seen to lose')
m(221,F,'no leaf-arm above zero','per leaf per arm; detectable size 5.7c',"NEVER LOST (underpowered)")
m(226,F,'0 intervals above zero','per leaf, on stand-in prices')
m(227,F,'0 intervals above zero','per leaf, on stand-in prices')
m(235,F,'0 of 18 judged leaves EARNED','per leaf',"NEVER LOST (part: 273 of 288 leaves below judged n)")
m(305,F,'Nothing survived','a single trade rule')
m(434,F,'0 HELD_OUT cells','per cell; passes at chance rate')
m(438,F,'FAILED held out','five named cells')
m(442,F,'0 of 12 primary tests pass','per family',"NEVER LOST (30-41 games a family)")
m(443,F,'n>=88 per slice','read by slice')
m(446,F,'0 routes held-out positive net','per route',"NEVER LOST (to be re-read at ~150 games a sport)")
m(448,F,'0 net positive after Holm','per cell')
m(453,F,'negative in every price bucket','per bucket')
m(454,F,'in every bucket','per bucket')
m(484,F,'rules vs betting less: +0.8c per $1','per kind of contract',"NEVER LOST (part: props and NFL untested)")
m(495,F,'sign(gap) x move -1.52c','a single trade rule; the other direction is a draft, not a finding')
# UNSURE
m(136,U,'6-40 weeks later','a power calendar, not a bet')
m(152,U,'UNDERPOWERED','',"NEVER LOST (20 games)")
m(156,U,'undecided, by the operator','',"NEVER LOST (98 of 310 fills)")
m(163,U,'12 kept leaves, 0 BH','still collecting; logged beside v1',"NEVER LOST (part: S3 and S5 underpowered)")
m(175,U,'0 BH','still collecting; the split is logged, not applied',"NEVER LOST (too few games)")
m(176,U,'n 14','',"NEVER LOST (14 events)")
m(196,U,'underpowered, not cleared','',"NEVER LOST (15 out / 24 control games)")
m(208,U,'check failed, unanswered','the test itself failed its check',"NEVER LOST (not answered)")
m(234,U,'0 earned / 17','read in sample only',"NEVER LOST (56 forward contracts)")
m(238,U,'correlation overcharge neither established nor refuted','',"NEVER LOST (7 trades)")
m(300,U,'INCONCLUSIVE at n','result not re-read in the doctrine',"NEVER LOST (inconclusive)")
m(303,U,'4 NFL families INCONCLUSIVE','an efficiency survey, not a bet',"NEVER LOST (part: 4 NFL families)")
m(316,U,'Superseded in effect by H-EDGE-3','never judged on its own')
m(332,U,'UNDERPOWERED','',"NEVER LOST (no held-out cells; MLB opens 2027)")
m(333,U,'Candle numbers VOID','voided by a defect',"NEVER LOST (nothing readable)")

miss=[l for l in pop if l not in M]; extra_=[l for l in M if l not in pop]
if miss or extra_: sys.exit(f'pop {len(pop)} miss {miss} not-in-pop {extra_}')
bad=[(l,M[l][1]) for l in pop if M[l][1] not in lines[l-1]]
if bad:
    for l,q in bad: print(l,q,'|',lines[l-1][-600:])
    sys.exit('bad quotes')
cnt=collections.Counter(M[l][0] for l in pop)
nl=collections.Counter(M[l][0] for l in pop if M[l][3])
partn=sum('part:' in M[l][3] or 'the 3 moneyline' in M[l][3] for l in pop)
def cells(l): return [c.strip() for c in lines[l-1].strip().strip('|').split('|')]
o=['# The parked ideas, sorted (W190.6)','',
'Sorted by the rules in `SPEC.md`. Nothing is reopened, no status changes, frozen tests and verdicts stand.','',
f'**What was counted:** {len(pop)} rows of `{DOC}` Part II outside II.8.1 that say parked, not supported, closed, not proven, underpowered, no effect, ruled out, nothing survived or failed, plus a few still collecting with nothing to show. The block said "about 78 of 217"; my parse finds 302 table rows. Left out: H-POOLED-1 (still running) and rows marked SUPPORTED. The II.8.1 leaf readings are one group at the end.','',
'| Group | Rows | of which marked NEVER LOST |','|---|---|---|']
o+=[f'| {k} | {cnt[k]} | {nl[k]} |' for k in (N,A,F,U)]
o+=[f'| **All** | **{len(pop)}** | **{sum(nl.values())}** |','',
f'**NEVER LOST** = dropped only for lack of our price or of evidence, not because it was seen to lose. {partn} of the marks cover only part of the row, and the mark says which part.','',
'The quoted words are copied from the row at that line number (the script checks each one). "also average only" means both faults apply; the first group in the SPEC order wins.','']
for k in (N,A,F,U):
    o+=[f'## {k} ({cnt[k]})','','| Line | Idea | Words that put it there | Note | Mark |','|---|---|---|---|---|']
    for l in pop:
        grp,q,why,mark=M[l]
        if grp!=k: continue
        o.append(f'| {l} | {cells(l)[0]} | "{q}" | {why} | {mark} |')
    o.append('')
o+=['## The II.8.1 leaf readings (forward arms, LEAF-MAP-FWD)','',
'All reached a decision: each is a forward arm on a leaf. The doctrine\'s own read (line 385): "4 of 27 intervals sit entirely below 0" and "the other 23 span 0 and most cannot rule out an effect up to their detectable size."','',
'- The 4 below zero: **FAIR**.','- The other 23: **UNSURE**, **NEVER LOST** (too few rows to see the effect).',
'- The "contradicted leaves" list (live arm whose forward interval is entirely below 0): **FAIR**. The doctrine notes 16 of 107 below 0 against about 5 expected by chance, uncorrected.','',
'Not counted in the table above.','']
open(E+'board_proof_190/IDEAS_SORTED.md','w').write('\n'.join(o))
print(cnt, nl, partn, len(pop))
