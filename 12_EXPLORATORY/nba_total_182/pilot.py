"""Window's pilot for the NBA total (2026-12-25, after W182.2): possessions x points per possession, walking through the season.

Every day, from games before that day only: each team's offence and defence (points per 100 possessions, three-point and free-throw luck trusted 30%)
and pace, by ridge with recent games weighted more; the league's level follows the last month. Settings chosen on 2021-22 only. Blend = the shipped total
moved part of the way to this one, the share fitted on the other judged seasons. No absences, no rest, no referee: a floor for the real build.
Truth: totals equal ESPN's on every game matched on the same day (see README). Usage: python pilot.py <NBA_EVENTS root>"""
import glob
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = sys.argv[1]
R = str(Path(__file__).resolve().parents[1]) + "/"
rd=lambda t:pd.concat([pd.read_parquet(f).assign(season=int(f[-12:-8])) for f in sorted(glob.glob(f'{ROOT}/raw/{t}/*.parquet'))],ignore_index=True)
tb=rd('team_box');tb['game_id']=tb.game_id.astype(str).str.zfill(10)
sc=rd('schedule');dc=[c for c in sc.columns if 'date' in c.lower()];sc['game_id']=sc.game_id.astype(str).str.zfill(10)
sc['date']=pd.to_datetime(sc[[c for c in dc if c in('game_date','game_date_est','date')][0]].astype(str).str[:10]);D=dict(zip(sc.game_id,sc.date))
tb=tb[tb.season_type_id.astype(str).isin(['2','4'])&(tb.season<=2026)];tb['date']=tb.game_id.map(D);tb=tb[tb.date.notna()]
mn=tb.minutes.astype(str).str.split(':').str[0].astype(float)/5
tb['poss']=tb.field_goals_attempted-tb.rebounds_offensive+tb.turnovers+.44*tb.free_throws_attempted;tb['min']=mn
tb['p3']=tb.three_pointers_made/tb.three_pointers_attempted.clip(lower=1)
g=tb.merge(tb[['game_id','side','team_tricode','poss','points']],on='game_id',suffixes=('','_o'));g=g[g.side!=g.side_o].copy()
g['ps']=(g.poss+g.poss_o)/2;g['pace']=g.ps/g['min']*48;g=g.sort_values(['date','game_id','side']).reset_index(drop=True)
T=sorted(g.team_tricode.unique());ix={t:i for i,t in enumerate(T)};n=len(T)
o=g.team_tricode.map(ix).values;d=g.team_tricode_o.map(ix).values;h=(g.side=='home').astype(float).values;day=((g.date-g.date.min()).dt.days).values.astype(float);sea=g.season.values
X=np.zeros((len(g),2*n+1));X[np.arange(len(g)),o]=1;X[np.arange(len(g)),n+d]=1;X[:,2*n]=h-.5
P=np.zeros((len(g),n));P[np.arange(len(g)),o]=1;P[np.arange(len(g)),d]+=1
def run(hl,lam,luck,carry,seasons,lghl=30):
    out=[];ug=np.unique(day[np.isin(sea,seasons)])
    l3=.36
    e=(2*(g.field_goals_made-g.three_pointers_made)+3*g.three_pointers_attempted*(luck*g.p3+(1-luck)*l3)+g.free_throws_attempted*(luck*g.free_throws_made/g.free_throws_attempted.clip(lower=1)+(1-luck)*.78))/g.ps*100
    e=e.values;ra=(g.points/g.ps*100).values;pc=g.pace.values
    for t in ug:
        k=day==t;s=sea[k][0];b=(day<t)&(day>t-420)
        w=.5**((t-day[b])/hl)*np.where(sea[b]==s,1,carry)
        wl=.5**((t-day[b])/lghl)*np.where(sea[b]==s,1,.15)
        mu=np.average(ra[b],weights=wl);mx=np.average(e[b],weights=w);mp=np.average(pc[b],weights=wl)
        A=X[b]*w[:,None];c=np.linalg.solve(A.T@X[b]+lam*np.eye(2*n+1),A.T@(e[b]-mx))
        B=P[b]*w[:,None];q=np.linalg.solve(B.T@P[b]+lam*np.eye(n),B.T@(pc[b]-mp))
        ef=mu+X[k]@c;pa=mp+P[k]@q
        out.append(pd.DataFrame(dict(game_id=g.game_id[k],side=g.side[k],pts=ef*pa/100,pa=pa,mu=mu*mp/50)))
    r=pd.concat(out).groupby('game_id').agg(T=('pts','sum'),pa=('pa','mean'),lg=('mu','first')).reset_index();return r
act=g.groupby('game_id').agg(y=('points','sum'),season=('season','first'),date=('date','first'),st=('season_type_id','first')).reset_index()
rm=lambda x:round(float(np.sqrt((x**2).mean())),3)
res=[]
for hl,lam,luck,carry in itertools.product((45,80,140),(4,10),(.3,.6),(.35,)):
    r=run(hl,lam,luck,carry,[2022]).merge(act,on='game_id');r=r[r.st.astype(str)=='2'];res.append((rm(r.y-r['T']-(r.y-r['T']).mean()),rm(r.y-r['T']),hl,lam,luck,carry))
res.sort();print('chosen on 2021-22:',res[:4],'league-average only',rm(r.y-r.lg))
_,_,hl,lam,luck,carry=res[0]
r=run(hl,lam,luck,carry,[2023,2024,2025,2026]);
s=pd.read_csv(R+'nba_joined_run/season_table.csv.gz',dtype={'game_id':str}).drop(columns='season');f=pd.read_csv(R+'nba_team_form/shift.csv.gz',dtype={'game_id':str});f['game_id']=f.game_id.str.split('.').str[0].str.zfill(10)
m=s.merge(f[['game_id','shift_total']],on='game_id',how='left').merge(r,on='game_id').merge(act[['game_id','season','y']],on='game_id');m['ship']=m.eng_total+1.005*m.shift_total.fillna(0)
print(len(m),(m.y!=m.total).sum(),'score mismatches')
def boot(a,dt,B=2000):
    k=pd.DataFrame(dict(a=a,d=dt)).groupby('d').a.agg(['sum','size']).values;rng=np.random.default_rng(1);i=rng.integers(0,len(k),(B,len(k)));v=k[i,0].sum(1)/k[i,1].sum(1);return a.mean().round(2),np.quantile(v,[.025,.975]).round(2)
J=(2023,2024,2025)
m['blend']=np.nan;m['lvl']=np.nan
for z in (2023,2024,2025,2026):
    tr=m[m.season.isin(J)&(m.season!=z)];A=np.c_[tr['T']-tr.ship];w=np.linalg.lstsq(np.c_[np.ones(len(A)),A],(tr.y-tr.ship),rcond=None)[0];k=m.season==z
    w1=float(np.linalg.lstsq(A,tr.y-tr.ship,rcond=None)[0][0]);m.loc[k,'blend']=m.ship[k]+w1*(m['T'][k]-m.ship[k]);print(z,'weight on new',round(w1,2))
for lab,q in (('judged 2022-25',m[m.season.isin(J)]),('2025-26 beside',m[m.season==2026]),('judged, from Feb',m[m.season.isin(J)&m.date.str[5:7].isin(['02','03','04'])])):
    print(lab,len(q),{c:rm(q.y-q[c]) for c in('eng_total','ship','T','blend','lg')});
    for c in('T','blend'): print('   ',c,'vs shipped',*boot((q.y-q[c])**2-(q.y-q.ship)**2,q.date.values))
for z in (2023,2024,2025,2026):
    q=m[m.season==z];print(z,{c:rm(q.y-q[c]) for c in('ship','T','blend')},'lean ship',round((q.ship-q.y).mean(),2),'new',round((q['T']-q.y).mean(),2))
