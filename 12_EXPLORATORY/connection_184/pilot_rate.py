# How much of the per-minute points miss is shooting luck, and does recent shot volume help? Real box scores, point in time.
import sys; sys.path.insert(0,'12_EXPLORATORY/one_game_183')
import numpy as np, pandas as pd
from tables import rd, mins
p=rd('/tmp/nba/raw/player_box'); p=p[p.season_type_id.astype(str).isin(['2','4'])].copy()
p['min']=mins(p.minutes); num=['points','field_goals_attempted','three_pointers_attempted','three_pointers_made','free_throws_attempted']
p[num]=p[num].apply(pd.to_numeric,errors='coerce'); p=p[p['min']>0]
p['season']=p.season if 'season' in p else p.game_id.astype(str).str.zfill(10).str[3:5]
p['game_id']=p.game_id.astype(str).str.zfill(10); p=p.sort_values('game_id')  # ids run in schedule order; no date in the files
p['sv']=p.field_goals_attempted+.44*p.free_throws_attempted
g=p.groupby(['season','person_id'])
cum=lambda c:g[c].transform(lambda x:x.shift().cumsum())
p['n']=g.cumcount(); M=cum('min')
p['ppm']=cum('points')/M; p['spm']=cum('sv')/M; p['pps']=cum('points')/cum('sv')
r=lambda c:g[c].transform(lambda x:x.shift().rolling(5).sum())
p['spm5']=r('sv')/r('min')
q=p[(p.n>=10)&(M/p.n>=20)&(p['min']>=10)&p.spm5.notna()].copy()
m=q['min']; base=q.ppm*m
miss=((q.points-base)**2).mean()
vol=((q.points-q.sv*q.pps)**2).mean()
print('rows',len(q),'| miss with real minutes',round(miss,2),'| if shot volume were also known',round(vol,2),'| share left as shooting luck',round(vol/miss,3))
s=sorted(q.season.unique()); fit=q[q.season.isin(s[:-2])]; out=q[q.season.isin(s[-2:])]
best=min(np.arange(0,1.01,.05),key=lambda w:((fit.points-((1-w)*fit.spm+w*fit.spm5)*fit['min']*fit.pps)**2).mean())
f=lambda d,w:(d.points-((1-w)*d.spm+w*d.spm5)*d['min']*d.pps)**2
d=(f(out,best)-f(out,0)); dd=d.groupby(out.game_id).agg(['sum','size']); k=d.mean(); se=np.sqrt(((dd['sum']-k*dd['size'])**2).sum())/len(d)
print('seasons',s,'weight on last five',round(best,2),'| held out',round(f(out,0).mean(),3),'->',round(f(out,best).mean(),3),'change',round(k,3),'se',round(se,3))
