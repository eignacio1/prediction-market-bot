"""W137.1 power calendar: weeks until an NBA game-cell split leaf meets the router-v2 rule (P(net>0)>=0.90, path e-value>=10), pooled vs judged alone.
Run: PYTHONPATH=src python3 scripts/w137_1_split_calendar.py. Assumes a true net mu, 8.24 games/wk (power_ledger H-EXEC-2), sd/game 0.4948, no season end."""
import math, datetime as dt
from prediction_market_bot.decision_trees.evidence import calendar as C
from prediction_market_bot.decision_trees.evidence.model import norm_cdf
from prediction_market_bot.decision_trees.evidence.sequential import log_e_increment
R=8.24; var=0.4948**2; TAU2=0.005**2; ROOT=(0.0,0.10**2); today=dt.date(2026,12,2)
def pooled(mu,f,depth_levels=1,maxw=104):
    # family node sees R games/wk; child sees f*R. child prior = family posterior (+tau2/level). path E = mean(family E, child E)
    # family e-process increments only; child e prior = family post excl own data ~ family post (upper bound on help)
    fam=(0.0,0.01); lef=0.0; fam_le=0.0; ch_le=0.0; cm,cv=None,None
    pend_f=pend_c=0.0; bar=None; src=None
    cinfo=0.0; cmean_num=0.0
    for w in range(1,maxw+1):
        pend_f+=R; pend_c+=f*R
        if pend_f>=5:
            se2=var/pend_f; fam_le+=log_e_increment(mu,se2,*fam)
            p=1/fam[1]+1/se2; fam=((fam[0]/fam[1]+mu/se2)/p,1/p); pend_f=0
        # child posterior: prior from family post (+tau2), plus own data
        pv=fam[1]+depth_levels*TAU2; pm=fam[0]
        cinfo=w*f*R/var
        pp=1/pv+cinfo; cm=(pm/pv+mu*cinfo)/pp; cv=1/pp
        # child e-process (own increments, prior = family post): approximate with weekly increments
        if pend_c>=5:
            se2=var/pend_c; ch_le+=log_e_increment(mu,se2,pm,pv); pend_c=0
        top=max(fam_le,ch_le); le=top+math.log((math.exp(fam_le-top)+math.exp(ch_le-top))/2)
        if bar is None and norm_cdf(cm/math.sqrt(cv))>=0.90: bar=w
        if src is None and le>=math.log(10): src=w
        if bar and src: return max(bar,src)
    return None
def unpooled(mu,f,maxw=104):
    # judged alone: prior (0,root_sd^2), own games only; bar and node e both own
    le=0.0; m,v=0.0,0.01; pend=0.0; bar=None; src=None
    for w in range(1,maxw+1):
        pend+=f*R
        if pend>=5:
            se2=var/pend; le+=log_e_increment(mu,se2,m,v)
            p=1/v+1/se2; m,v=(m/v+mu/se2)/p,1/p; pend=0
            if src is None and le>=math.log(10): src=w
            if bar is None and norm_cdf(m/math.sqrt(v))>=0.90: bar=w
    return max(bar,src) if bar and src else None
def d(w): return "never(>104w)" if w is None else f"{w}w -> {today+dt.timedelta(weeks=w)}"
for mu in (0.02,0.03,0.05,0.10):
    for f in (1/2,1/4,1/8):
        print(f"mu={mu:.2f} share={f:.3f}  unpooled {d(unpooled(mu,f)):28s} pooled {d(pooled(mu,f))}")
