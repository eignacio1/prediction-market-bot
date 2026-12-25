"""EXPLORATORY lead (SW-12, 2026-12-25): a plain walk-forward NFL rating against the closing line. See LEAD.md. Play-by-play files go in ./pbp (outside git). No writes.

run: python lead.py [half-life days] [ridge] [quarterback 0/1]
"""
import sys
import pandas as pd,numpy as np
HL,LAM,QBON=(int(x) for x in (sys.argv[1:4] or ('240','5','1')))
c=['game_id','season','season_type','week','game_date','home_team','away_team','home_score','away_score','spread_line','total_line','posteam','epa','qb_dropback','rush','pass','passer_player_id','location','success']
g=[];tg=[];qb=[]
for y in range(2021,2026):
    d=pd.read_csv(f'pbp/{y}.csv.gz',usecols=c,low_memory=False)
    g.append(d.groupby('game_id').first().reset_index()[['game_id','season','week','game_date','home_team','away_team','home_score','away_score','spread_line','total_line','location']])
    p=d[((d['pass']==1)|(d['rush']==1))&d.epa.notna()&d.posteam.notna()].copy();p['epa']=p.epa.clip(-4,4)
    tg.append(p.groupby(['game_id','posteam']).epa.agg(['sum','count']).reset_index())
    q=p[p.qb_dropback==1].groupby(['game_id','posteam','passer_player_id']).epa.agg(['sum','count']).reset_index();qb.append(q)
g=pd.concat(g).sort_values(['game_date','game_id']).reset_index(drop=True);tg=pd.concat(tg);qb=pd.concat(qb)
off={(a,b):s for a,b,s in zip(tg.game_id,tg.posteam,tg['sum'])}
Q={}
for a,b,p,s,n in qb.itertuples(index=False): Q.setdefault((a,b),[]).append((n,p,s))
teams=sorted(set(g.home_team));ix={t:i for i,t in enumerate(teams)};T=len(teams)
g['d']=pd.to_datetime(g.game_date);g['m']=g.home_score-g.away_score;g['t']=g.home_score+g.away_score
rows=[];O=[];hist={}
# offence value by team-game: blend of points and EPA; opponent adjusted ridge, exp decay; QB form = shrunk EPA/dropback
for (s,w),b in g.groupby(['season','week'],sort=False):
    d0=b.d.min();o=[x for x in O if x[0]<d0]
    if s>=2022:
        A=np.zeros((len(o),2*T+2));y=np.zeros(len(o));wt=np.zeros(len(o))
        for i,(d,a,df,h,v,qv) in enumerate(o):
            A[i,ix[a]]=1;A[i,T+ix[df]]=1;A[i,2*T]=h;A[i,2*T+1]=1;y[i]=v-qv;wt[i]=.5**((d0-d).days/HL)
        P=np.eye(2*T+2)*LAM;P[2*T,2*T]=P[-1,-1]=1e-6 if True else 0
        be=np.linalg.solve(A.T@(A*wt[:,None])+P,A.T@(wt*y))
    def qval(p):
        h=hist.get(p,[]);W=sum(n*.5**((d0-d).days/300) for d,n,_ in h);S=sum(x*.5**((d0-d).days/300) for d,_,x in h)
        return (S+(-.05)*150)/(W+150)*34 if QBON else 0
    for r in b.itertuples():
        qq={}
        for t in (r.home_team,r.away_team):
            l=Q.get((r.game_id,t),[]);qq[t]=qval(max(l)[1]) if l else 0
        if s>=2022:
            H=0 if r.location=='Neutral' else 1
            ph=be[ix[r.home_team]]+be[T+ix[r.away_team]]+be[-2]*H+be[-1]+qq[r.home_team];pa=be[ix[r.away_team]]+be[T+ix[r.home_team]]+be[-1]+qq[r.away_team]
            rows.append((s,w,ph-pa,ph+pa,r.spread_line,r.total_line,r.m,r.t))
        for t,u,sc,H in ((r.home_team,r.away_team,r.home_score,1),(r.away_team,r.home_team,r.away_score,0)):
            O.append((r.d,t,u,H if r.location!='Neutral' else 0,.5*sc+.5*(22.5+off.get((r.game_id,t),0)),qq[t]))
    for r in b.itertuples():
        for t in (r.home_team,r.away_team):
            for n,p,x in Q.get((r.game_id,t),[]): hist.setdefault(p,[]).append((r.d,n,x))
R=pd.DataFrame(rows,columns='s w om ot cm ct m t'.split());R=R.dropna()
f=lambda x:np.sqrt((x**2).mean())
print(HL,LAM,QBON,'n',len(R),'MARGIN miss ours %.2f close %.2f gap to close %.2f | TOTAL ours %.2f close %.2f gap %.2f'%(f(R.m-R.om),f(R.m-R.cm),f(R.om-R.cm),f(R.t-R.ot),f(R.t-R.ct),f(R.ot-R.ct)))
print(R.assign(a=(R.m-R.om)**2-(R.m-R.cm)**2,g=(R.om-R.cm)**2).groupby('s')[['a','g']].mean()); print('w1-4 gap',f((R.om-R.cm)[R.w<=4]))
