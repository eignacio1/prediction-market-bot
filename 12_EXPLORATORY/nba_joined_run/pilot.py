import numpy as np, pandas as pd
d=pd.read_csv('season_table.csv.gz'); d['res']=d.margin-d.eng_margin
def feats(d):
    out=[]
    for s,g in d.groupby('season'):
        g=g.sort_values('date'); hist={}
        teams=set(g.home); wins={t:0 for t in teams}; pl={t:0 for t in teams}
        for day,x in g.groupby('date'):
            pct={t:(wins[t]/pl[t] if pl[t] else .5) for t in teams}
            rank={t:i for i,t in enumerate(sorted(teams,key=lambda t:pct[t]))}
            for r in x.itertuples():
                f=lambda t,n:(sum(hist.get(t,[])[-n:])/(len(hist.get(t,[])[-n:])+n))
                bad=lambda t: 1.0 if rank[t]<8 and pl[t]>=55 and pct[t]<.42 else 0.0
                out.append((r.Index,f(r.home,10)-f(r.away,10),f(r.home,25)-f(r.away,25),bad(r.home)-bad(r.away),(pl[r.home]+pl[r.away])/2))
            for r in x.itertuples():
                hist.setdefault(r.home,[]).append(r.res); hist.setdefault(r.away,[]).append(-r.res)
                wins[r.home]+=r.margin>0; wins[r.away]+=r.margin<0; pl[r.home]+=1; pl[r.away]+=1
    return pd.DataFrame(out,columns=['i','l10','l25','bad','gp']).set_index('i')
d=d.join(feats(d)); d['late']=d.gp>=50
print(d.groupby(['season','late']).apply(lambda x: pd.Series(dict(n=len(x),rmse=np.sqrt((x.res**2).mean()),slope=np.polyfit(x.eng_margin,x.margin,1)[0],bad_coef=(x.bad*x.res).sum()/max((x.bad**2).sum(),1),l10=(x.l10*x.res).sum()/(x.l10**2).sum(),l25=(x.l25*x.res).sum()/(x.l25**2).sum()))).round(2))
old=d[d.season<2026]
def loso(cols,mask):
    e0=e1=n=0; bs=[]
    for s in (2023,2024,2025):
        tr=old[(old.season!=s)&mask(old)]; te=old[(old.season==s)&mask(old)]
        b=np.linalg.lstsq(tr[cols].to_numpy(),tr.res.to_numpy(),rcond=None)[0]
        e0+=(te.res**2).sum(); e1+=((te.res-te[cols].to_numpy()@b)**2).sum(); n+=len(te); bs.append(b.round(2).tolist())
    return round(np.sqrt(e0/n),3),round(np.sqrt(e1/n),3),n,bs
for nm,m in (('late',lambda x:x.late),('early',lambda x:~x.late)):
    for c in (['l10'],['l25'],['bad'],['eng_margin'],['eng_margin','l25','bad']): print(nm,c,loso(c,m))
lt=d[(d.season==2026)&d.late&d.kalshi_margin.notna()]; tr=old[old.late]
for c in (['bad'],['l25'],['eng_margin','l25','bad']):
    b=np.linalg.lstsq(tr[c].to_numpy(),tr.res.to_numpy(),rcond=None)[0]; r=lt.res-lt[c].to_numpy()@b
    print('2026 late',c,'n',len(lt),'engine',round(np.sqrt((lt.res**2).mean()),2),'fixed',round(np.sqrt((r**2).mean()),2),'kalshi',round(np.sqrt(((lt.margin-lt.kalshi_margin)**2).mean()),2))
rng=np.random.default_rng(1); o=old[old.late].copy(); o['p']=0.
for s in (2023,2024,2025):
    tr=o[o.season!=s]; b=(tr.l25*tr.res).sum()/(tr.l25**2).sum(); o.loc[o.season==s,'p']=b*o[o.season==s].l25
o['dm']=(o.res-o.p)**2-o.res**2; v=o.groupby('date').dm.agg(['sum','count']).to_numpy(float); i=rng.integers(0,len(v),(4000,len(v))); q=v[i].sum(1); q=q[:,0]/q[:,1]
print('late l25 MSE change',round(o.dm.mean(),2),np.quantile(q,[.025,.975]).round(2),o.groupby('season').dm.mean().round(2).to_dict(),'se',round(q.std(),2),'2.8se',round(2.8*q.std(),2))
