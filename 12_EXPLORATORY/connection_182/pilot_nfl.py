"""Pilot for 183.1: do a football player's catches and yards follow what his team is expected to score? Expected = the closing line's implied team points; his own mean and the team's mean = games so far this season (>=4)."""
import pandas as pd, numpy as np, glob
g=pd.read_parquet('g.parquet'); g=g[g.game_type=='REG'].dropna(subset=['spread_line','total_line','home_score'])
a=[]
for s,o,sg in (('home','away',1),('away','home',-1)):
    a.append(pd.DataFrame(dict(season=g.season,week=g.week,team=g[f'{s}_team'],exp=g.total_line/2+sg*g.spread_line/2)))
t=pd.concat(a).sort_values(['season','team','week']); t['usual']=t.groupby(['season','team']).exp.transform(lambda x:x.shift().expanding().mean())
d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('p20*.parquet'))]); tm='recent_team' if 'recent_team' in d and 'team' not in d else 'team'
d=d[d.season_type=='REG'].rename(columns={tm:'team'}); d=d.sort_values(['season','player_id','week'])
out=[]
for st in ('receptions','receiving_yards','rushing_yards','carries','passing_yards'):
    x=d[['season','week','team','player_id',st]].copy(); x[st]=x[st].fillna(0)
    gb=x.groupby(['season','player_id'])[st]; x['m']=gb.transform(lambda v:v.shift().expanding().mean()); x['n']=x.groupby(['season','player_id']).cumcount()
    x=x.merge(t,on=['season','week','team']); lo={'receptions':2,'receiving_yards':20,'rushing_yards':20,'carries':5,'passing_yards':120}[st]
    x=x[(x.n>=4)&(x.m>=lo)].dropna(); r=(x.exp/x.usual).clip(.6,1.6)
    fit=x.season<=2022; best=min(np.arange(0,1.55,.05),key=lambda b:(((x[st]-x.m*r**b)**2)[fit]).sum()/1)
    # level term so b is not credited with a mean shift
    k0=(x[st][fit].sum()/x.m[fit].sum()); best=min(np.arange(0,1.55,.05),key=lambda b:((x[st]-x.m*r**b*(x[st][fit].sum()/(x.m*r**b)[fit].sum()))[fit]**2).sum())
    k1=x[st][fit].sum()/(x.m*r**best)[fit].sum(); j=~fit
    e0=(x[st]-x.m*k0)[j]**2; e1=(x[st]-x.m*r**best*k1)[j]**2; dd=(e1-e0).groupby([x.season[j],x.week[j]]).agg(['sum','count']); rng=np.random.default_rng(1)
    bs=[(lambda q:q['sum'].sum()/q['count'].sum())(dd.sample(len(dd),replace=True,random_state=int(rng.integers(1e9)))) for _ in range(2000)]
    print(f"{st:16} b={best:.2f} n={j.sum()} rmse {np.sqrt(e0.mean()):.3f} -> {np.sqrt(e1.mean()):.3f}  dSE {e1.mean()-e0.mean():+.3f} [{np.percentile(bs,2.5):+.3f}, {np.percentile(bs,97.5):+.3f}]")
