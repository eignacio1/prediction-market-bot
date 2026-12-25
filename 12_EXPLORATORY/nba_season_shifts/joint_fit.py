"""The joint fit of the three W178 NBA pieces (window, 2026-12-24). Rule fixed in the W178 header: one weight each, leave one season out, judge the sum. Printed output: JOINT_FIT.md."""
import pandas as pd,numpy as np,glob
D='12_EXPLORATORY/'
t=pd.read_csv(D+'nba_joined_run/season_table.csv.gz',dtype={'game_id':str}).sort_values(['date','game_id'])
for k,f in dict(form='nba_team_form',stakes='nba_season_stakes',value='nba_player_value').items():
    s=pd.read_csv(D+f+'/shift.csv.gz',dtype={'game_id':str}); s['game_id']=s.game_id.str.lstrip('0').str.replace('.0','',regex=False); t['game_id']=t.game_id.str.lstrip('0'); t=t.merge(s.rename(columns={'shift_margin':k,'shift_total':k+'_t'}),on='game_id',how='left')
t=t.fillna({c:0 for c in t if c.split('_')[0] in('form','stakes','value')})
t['res']=t.margin-t.eng_margin; t['rt']=t.total-t.eng_total
rng=np.random.default_rng(20261224)
def boot(d,x):
    v=d.assign(x=x).groupby('date').x.agg(['sum','count']).to_numpy(float); i=rng.integers(0,len(v),(4000,len(v))); q=v[i].sum(1); q=q[:,0]/q[:,1]; return round(float(x.mean()),2),np.quantile(q,[.025,.975]).round(2).tolist()
def ev(cols,res='res',icpt=False):
    out=[];w={}
    for s in (2023,2024,2025,2026):
        tr=t[(t.season<2026)&(t.season!=s)]; te=t[t.season==s]; X=lambda d:np.column_stack([d[c] for c in cols]+([np.ones(len(d))] if icpt else []))
        b=np.linalg.lstsq(X(tr),tr[res],rcond=None)[0]; w[s]=b.round(2).tolist(); out.append(pd.Series(X(te)@b,index=te.index))
    p=pd.concat(out).reindex(t.index); d=(t[res]-p)**2-t[res]**2; o=t.season<2026
    late=t.date.str[5:7].isin(['02','03','04'])
    k=t.kalshi_margin.notna()&(t.season==2026)
    return dict(cols=cols,judge=boot(t[o],d[o]),by={int(a):round(b,2) for a,b in d.groupby(t.season).mean().items()},late=round(d[o&late].mean(),2),w26=w[2026]),p
for c in (['form'],['form','stakes'],['form','value'],['form','stakes','value']):
    r,p=ev(c); print(r)
    k=t.kalshi_margin.notna(); print('   2026 rmse: engine',round(np.sqrt((t.res[k]**2).mean()),3),'joined',round(np.sqrt(((t.res-p)[k]**2).mean()),3),'kalshi',round(np.sqrt(((t.margin-t.kalshi_margin)[k]**2).mean()),3))
    lt=k&t.date.str[5:7].isin(['02','03','04']); print('   Feb-Apr 26:',*[round(float(np.sqrt((x[lt]**2).mean())),2) for x in (t.res,t.res-p,t.margin-t.kalshi_margin)])
print('TOTALS bias by season',t.groupby('season').rt.mean().round(2).to_dict())
for c,i in ((['form_t'],False),(['form_t'],True)): print(ev(c,'rt',i)[0])
