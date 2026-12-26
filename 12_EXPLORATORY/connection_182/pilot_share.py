"""Pilot for 183.2: does a cell do better when it starts from its neighbours? Learn each cell's bias (favourite's result minus his price, cents) on half the games, predict it on the other half.
Rows: Wave 174's 36,765 (2,725 games). Cell = sport x market x price band x time. Three ways: alone, 'never bet' (0), sharing (variance.partial_pool within market x time). Repeated on 40 random halves."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from prediction_market_bot.quant.variance import partial_pool
d=pd.read_csv('12_EXPLORATORY/one_tree/pooled.csv.gz'); d['mk']=d.ticker.str.extract(r'KX(?:NBA|NFL|MLB|NHL)([A-Z]+)-')[0]
f=d.mid>=.5; d['e']=100*np.where(f,d.y-d.mid,d.mid-d.y); d['cell']=d.sport+'|'+d.mk+'|'+d.leaf; d['grp']=d.time
def cells(x):
    g=x.groupby(['cell','game']).e.mean().groupby('cell').agg(['mean','std','count']); g['se']=g['std']/np.sqrt(g['count']); return g[(g['count']>=8)&(g.se>0)]
R=[]
for s in range(40):
    G=d.game.unique(); np.random.default_rng(s).shuffle(G); a=set(G[:len(G)//2]); A=cells(d[d.game.isin(a)]); B=cells(d[~d.game.isin(a)]); K=A.index.intersection(B.index)
    grp=d.drop_duplicates('cell').set_index('cell').grp; sh={}
    for t in grp.unique():
        c={k:(A['mean'][k],max(A.se[k],1.0)) for k in K if grp[k]==t}
        if len(c)>1: sh.update({r['cell']:r['shrunk'] for r in partial_pool(c)['cells']})
    K=[k for k in K if k in sh]; w=1/np.maximum(B.se[K],1)**2; m=lambda p:float((w*(B['mean'][K]-p)**2).sum()/w.sum())**.5
    R.append((m(A['mean'][K]),m(pd.Series(sh)[K]),m(pd.Series(0.,index=K)),len(K)))
R=np.array(R); print("cells",int(R[:,3].mean()),"miss in cents: alone %.2f  sharing %.2f  zero %.2f"%tuple(R[:,:3].mean(0)),"sharing beats alone in",int((R[:,1]<R[:,0]).sum()),"of 40")
