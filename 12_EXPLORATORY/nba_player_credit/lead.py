"""EXPLORATORY (window, 2026-12-25): credit the engine leftover to the players on the floor. Run: lead.py <NBA_EVENTS>. Prints only. See LEAD.md."""
import glob
import sys
import numpy as np
import pandas as pd
D='12_EXPLORATORY/'
t=pd.read_csv(D+'nba_joined_run/season_table.csv.gz',dtype={'game_id':str}).sort_values(['date','game_id'])
for k,f in dict(form='nba_team_form',stakes='nba_season_stakes',value='nba_player_value').items():
    s=pd.read_csv(D+f+'/shift.csv.gz',dtype={'game_id':str}); s['game_id']=s.game_id.str.lstrip('0').str.replace('.0','',regex=False); t['game_id']=t.game_id.str.lstrip('0'); t=t.merge(s.rename(columns={'shift_margin':k,'shift_total':k+'_t'}),on='game_id',how='left')
t=t.fillna({c:0 for c in t if c.split('_')[0] in('form','stakes','value')})
t['res']=t.margin-t.eng_margin; t['rt']=t.total-t.eng_total
t=t.reset_index(drop=True);p0=sorted(glob.glob(sys.argv[1] + '/raw/player_box/*'));B=pd.concat([pd.read_parquet(f) for f in p0]);pass
gid='game_id';B[gid]=B[gid].astype(str).str.lstrip('0');mc=[c for c in B if c.lower() in('minutes','min')][0];pc=[c for c in B if c.lower() in('athlete_id','player_id','person_id')][0];tc=[c for c in B if c.lower() in('team_abbreviation','team','team_tricode')][0]
B['m']=pd.to_numeric(B[mc].astype(str).str.split(':').str[0],errors='coerce').fillna(0);print('match',t.game_id.isin(B[gid]).mean(),sorted(set(t.home)-set(B[tc]))[:6])
B=B[B.m>0]
box={k:dict(zip(d[pc],d.m)) for k,d in B.groupby([gid,tc])}
pid={p:i for i,p in enumerate(B[pc].unique())}
from collections import defaultdict,deque
def run(lam,decay,carry,luck=0):
    N=len(pid);out=np.full(len(t),np.nan);ov=np.full(len(t),np.nan)
    A=np.zeros((N,N),np.float32);b=np.zeros(N);last=defaultdict(lambda:deque(maxlen=5));beta=np.zeros(N);d0=None;sea=None;cnt=0
    for d,g in t.groupby('date',sort=True):
        s=g.season.iloc[0]
        if s!=sea:
            sea=s;A*=carry;b*=carry
            for q in last:last[q].clear()
        A*=decay;b*=decay
        cnt+=1
        if cnt%4==1 and A.any():
            act=np.flatnonzero(np.diag(A)>.05);M=A[np.ix_(act,act)].astype(float)+lam*np.eye(len(act));beta=np.zeros(N);beta[act]=np.linalg.solve(M,b[act])
        for r in g.itertuples():
            v=[]
            for tm in(r.home,r.away):
                q=last[tm]
                if len(q)<3:v.append(0.);continue
                tot=defaultdict(float)
                for x in q:
                    for k,m in x.items():tot[k]+=m/len(q)
                z=sum(tot.values());v.append(sum(beta[pid[k]]*m/z*5 for k,m in tot.items()))
            out[r.Index]=v[0]-v[1]
        for r in g.itertuples():
            h,a=box.get((r.game_id,r.home)),box.get((r.game_id,r.away))
            if not h or not a:continue
            idx=[pid[k] for k in h]+[pid[k] for k in a];w=np.array([m/sum(h.values())*5 for m in h.values()]+[-m/sum(a.values())*5 for m in a.values()])
            A[np.ix_(idx,idx)]+=np.outer(w,w);b[idx]+=w*r.res;last[r.home].append(h);last[r.away].append(a)
    return out
k=t.kalshi_margin.notna();tr=t.season.between(2023,2025)
def fit(y,X):
    bb=np.linalg.lstsq(X,y,rcond=None)[0];e=y-X@bb;V=np.linalg.inv(X.T@X)*e.var();return bb.round(2),(bb/np.sqrt(np.diag(V))).round(1)
base=.842*t.form+.831*t.stakes
print('seasons',t.season.value_counts().to_dict(),'ruler before',round(((t.kalshi_margin-t.eng_margin-base)[k]**2).mean()**.5,3))
for lam in(10,30,80):
  for decay,carry in((1,.5),(.99,.3)):
    x=run(lam,decay,carry);x=np.nan_to_num(x)
    X=np.column_stack([t.form,t.stakes,x]);bb,z=fit(t.res[tr].to_numpy(),X[tr.values]);pr=X@bb
    # leave one season out
    ch=[]
    for s in(2023,2024,2025):
        f=(tr&(t.season!=s)).values;j=(t.season==s).values;w3=np.linalg.lstsq(X[f],t.res[f],rcond=None)[0];w2=np.linalg.lstsq(X[f][:,:2],t.res[f],rcond=None)[0]
        ch.append(((t.res[j]-X[j]@w3)**2-(t.res[j]-X[j][:,:2]@w2)**2))
    c=pd.concat(ch);r=t.kalshi_margin-t.eng_margin
    print(lam,decay,carry,'weights',bb,'t',z,'| LOSO vs form+stakes',round(c.mean(),2),'t',round(c.mean()/c.std()*len(c)**.5,1),'| ruler',round(((r-pr)[k]**2).mean()**.5,3),'2026 results',round(((t.res-pr)[t.season==2026]**2).mean()-((t.res-base)[t.season==2026]**2).mean(),2),flush=True)
