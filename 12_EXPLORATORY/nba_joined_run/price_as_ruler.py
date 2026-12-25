"""EXPLORATORY. Our NBA price graded against Kalshi price instead of the result (window, 2026-12-24). Prints only. See PRICE_AS_RULER.md."""
import re
import numpy as np
import pandas as pd
D='12_EXPLORATORY/'
t=pd.read_csv(D+'nba_joined_run/season_table.csv.gz',dtype={'game_id':str}).sort_values(['date','game_id'])
for k,f in dict(form='nba_team_form',stakes='nba_season_stakes',value='nba_player_value').items():
    s=pd.read_csv(D+f+'/shift.csv.gz',dtype={'game_id':str}); s['game_id']=s.game_id.str.lstrip('0').str.replace('.0','',regex=False); t['game_id']=t.game_id.str.lstrip('0'); t=t.merge(s.rename(columns={'shift_margin':k,'shift_total':k+'_t'}),on='game_id',how='left')
t=t.fillna({c:0 for c in t if c.split('_')[0] in('form','stakes','value')})
t['res']=t.margin-t.eng_margin; t['rt']=t.total-t.eng_total
k=t[t.kalshi_margin.notna()].copy(); k['tgt']=k.kalshi_margin-k.eng_margin
print(len(k),'sd result-eng',k.res.std().round(2),'sd kalshi-eng',k.tgt.std().round(2),'info ratio',round((k.res.std()/k.tgt.std())**2,1))
def ols(y,X):
    X=np.column_stack([X,np.ones(len(y))]);b=np.linalg.lstsq(X,y,rcond=None)[0];e=y-X@b;V=np.linalg.inv(X.T@X)*e.var();return b,b/np.sqrt(np.diag(V)),1-e.var()/y.var()
for n,y in (('vs RESULT',k.res),('vs KALSHI',k.tgt)):
    b,z,r=ols(y.to_numpy(),k[['form','stakes','value']].to_numpy());print(n,'coef',b.round(2),'t',z.round(1),'R2',round(r,3))
w=k.form*.85+k.stakes*.85+k.value*.13; k['left']=k.tgt-w
print('rms gap to kalshi before/after join',round((k.tgt**2).mean()**.5,2),round((k.left**2).mean()**.5,2))
print(k.groupby(k.date.str[:7])[['tgt','left']].apply(lambda d:(d**2).mean()**.5).round(2).T)
# slope: do we under-spread; persistent team error left
b,z,r=ols(k.left.to_numpy(),k[['eng_margin']].to_numpy());print('left ~ eng_margin',b.round(2),z.round(1),round(r,3))
T=pd.concat([k[['date','home','left']].rename(columns={'home':'tm'}),k[['date','away','left']].rename(columns={'away':'tm'}).assign(left=-k.left)])
T=T.sort_values('date');T['prev5']=T.groupby('tm').left.transform(lambda s:s.shift().rolling(5,min_periods=3).mean())
d=T.dropna();print('corr of leftover with same team last 5 leftovers',round(d.left.corr(d.prev5),2),len(d)); print(T.groupby('tm').left.mean().sort_values().round(1).iloc[[0,1,2,3,-4,-3,-2,-1]].to_dict())
# does our side of the disagreement carry anything?
dd=(w+k.eng_margin-k.kalshi_margin);b,z,r=ols((k.margin-k.kalshi_margin).to_numpy(),dd.to_numpy()[:,None]);print('result-kalshi on our disagreement coef,t',b[0].round(2),z[0].round(1))
