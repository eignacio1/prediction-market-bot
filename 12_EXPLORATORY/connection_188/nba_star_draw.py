import numpy as np
from dataclasses import replace
from prediction_market_bot.nba_engine import joint as J
def ros(star,usage=None):
    mpg=[35.5,33,32,30,27,22,19,16,12]; pts=[star,19,15.5,12,10.5,9,7,5.5,4]
    k=9; return J.JointRoster(tuple(f'p{i}' for i in range(k)),mpg,{'points':pts,'rebounds':[5]*k,'assists':[4]*k,'threes':[1.5]*k},115.0,usage)
N=200000; r=np.random.default_rng(3)
T=np.maximum(np.round(r.normal(115,12.5,N)),60).astype(int); M=np.abs(r.normal(3,14,N))
base=J.JointParams()
for star in (22,27,32):
    print('star priced',star)
    for nm,p in (('today',base),('centred',replace(base,blow_center=True)),('centred, no form',replace(base,blow_center=True,s_use=1e-9)),('centred, no minutes cap',replace(base,blow_center=True,max_min=60))):
        d=J.simulate_team(T,M,ros(star),np.random.default_rng(1),p); x=d.stat['points'][:,0]
        print('  %-26s mean %.2f (%.2f) sd %.2f  20+ %.3f 25+ %.3f 30+ %.3f'%(nm,x.mean(),x.mean()-star,x.std(),(x>=20).mean(),(x>=25).mean(),(x>=30).mean()), 'others', np.round(d.stat['points'][:,1:].mean(0)-np.array(ros(star).mu['points'])[1:],2)[[0,3,7]])
    # solve: tilt so drawn mean equals priced for every man
    p=replace(base,blow_center=True); tilt=np.ones(9); mu=np.array(ros(star).mu['points'])
    for _ in range(12):
        d=J.simulate_team(T[:40000],M[:40000],ros(star,tilt),np.random.default_rng(1),p); m=d.stat['points'].mean(0); tilt*=mu/m
    d=J.simulate_team(T,M,ros(star,tilt),np.random.default_rng(1),p); x=d.stat['points'][:,0]
    print('  %-26s mean %.2f (%.2f) sd %.2f  20+ %.3f 25+ %.3f 30+ %.3f'%('solved to priced mean',x.mean(),x.mean()-star,x.std(),(x>=20).mean(),(x>=25).mean(),(x>=30).mean()),'tilt',tilt.round(3)[[0,1,4,8]],'rest',d.rest_points.mean().round(2),'covered',115-mu.sum())
