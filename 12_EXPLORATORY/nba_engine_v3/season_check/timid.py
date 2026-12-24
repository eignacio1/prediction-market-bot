"""Is the NBA engine too timid? v3 prices saved by study_v3_lead60 against the result, by part of the season. EXPLORATORY, look back. Run from the repo root."""
import pandas as pd, numpy as np
B='12_EXPLORATORY/'
q=pd.read_csv(B+'nba_arch_w109/applied_path_out_rows.csv.gz',dtype={'game_id':str})
v=pd.read_csv(B+'nba_engine_v3/w97/study_v3_lead60_rows.csv.gz',dtype={'game_id':str})
print(v.groupby(['season','family']).game_id.nunique()); print(v.side.value_counts().head())
L=lambda p:np.log(np.clip(p,1e-4,1-1e-4)/(1-np.clip(p,1e-4,1-1e-4)))
def slope(p,y):
    x=L(np.asarray(p,float)); y=np.asarray(y,float); X=np.c_[np.ones(len(x)),x]; b=np.zeros(2)
    for _ in range(30):
        m=1/(1+np.exp(-X@b)); H=X.T@(X*(m*(1-m))[:,None]); b+=np.linalg.solve(H,X.T@(y-m))
    return b[1],np.sqrt(np.linalg.inv(H)[1,1])
def tab(p,y,n=None):
    e=[0,.1,.2,.35,.5,.65,.8,.9,1]; c=pd.cut(p,e)
    return pd.DataFrame(dict(p=p,y=y)).groupby(c,observed=True).agg(n=('y','size'),said=('p','mean'),won=('y','mean')).round(3)
for f in sorted(v.family.unique()):
    d=v[v.family==f]
    for s in sorted(d.season.unique()):
        e=d[d.season==s]; 
        r={k:'%.2f+-%.2f'%slope(e[k],e.y) for k in('v2_core','v3_all')} 
        print(f,s,e.game_id.nunique(),len(e),r)
m=v[v.family.str.contains('win|money|ml|game',case=False)]
print(m.family.unique())
j=q.merge(m[['game_id','p_engine','v2_core','v3_avail','v3_all','side','y']],on='game_id',suffixes=('','_v'))
print(len(q),len(j),j.side.unique()[:5]); 
if len(j):
    print('y agree',(j.y==j.y_v).mean())
    for k in('mid','p_t3','v2_core','v3_all'): print(k,'slope %.2f+-%.2f'%slope(j[k],j.y),'brier %.4f'%((j[k]-j.y)**2).mean())
    c=pd.cut(j.mid,[0,.1,.2,.35,.5,.65,.8,.9,1])
    print(j.groupby(c,observed=True)[['mid','p_t3','v3_all','y']].agg('mean').round(3).assign(n=j.groupby(c,observed=True).size()))
    # stretched
    for k in(1.0,1.25,1.5,2.0):
        p=1/(1+np.exp(-k*L(j.v3_all))); print('stretch',k,'brier %.4f'%((p-j.y)**2).mean())
print('=====BY PART OF SEASON (ml)')
m=m.copy(); m['no']=m.game_id.str[-4:].astype(int); print(m.game_id.str[:5].value_counts().head(6)); 
print('priced 397 game numbers',q.game_id.str[-4:].astype(int).min(),q.game_id.str[-4:].astype(int).max())
for s,d in m.groupby('season'):
    d=d[d.game_id.str[:3]=='002'] if (d.game_id.str[:3]=='002').any() else d
    for lo,hi in((0,400),(400,800),(800,1231)):
        e=d[(d.no>lo)&(d.no<=hi)]; print(s,lo,hi,len(e),'v3 slope %.2f+-%.2f'%slope(e.v3_all,e.y),'v2 %.2f+-%.2f'%slope(e.v2_core,e.y))
