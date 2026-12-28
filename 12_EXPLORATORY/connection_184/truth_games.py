import sys,gzip,json; sys.path.insert(0,'12_EXPLORATORY/one_game_183')
import pandas as pd, numpy as np
from pathlib import Path
from tables import rd
p=rd('/tmp/nba/raw/player_box'); t=rd('/tmp/nba/raw/team_box')
for d in (p,t): d['g']=d.game_id.astype(str).str.zfill(10)
p['points']=pd.to_numeric(p.points,errors='coerce').fillna(0); t['points']=pd.to_numeric(t.points,errors='coerce')
j=p.groupby(['g','team_tricode'],as_index=False).agg(ps=('points','sum')).merge(t[['g','team_tricode','points']],on=['g','team_tricode'])
print('184.4 player points summed v team score:',int((j.ps!=j.points).sum()),'of',len(j))
s=pd.read_csv('12_EXPLORATORY/nba_joined_run/season_table.csv.gz',dtype={'game_id':str}); print(list(s.columns)[:30])
q=json.loads(gzip.decompress(Path('12_EXPLORATORY/nba_props_tree_182/quotes.json.gz').read_bytes())); print(type(q), list(q)[:8] if isinstance(q,dict) else q[0])
r=q['quotes'] if isinstance(q,dict) and 'quotes' in q else (q if isinstance(q,list) else None)
if r: print(len(r), r[0])
m=pd.read_parquet('12_EXPLORATORY/market_calibration/rows.parquet'); print(len(m)); print(m.iloc[0].to_dict())
print('-----')
fin=t[['g','team_tricode','points']]
a=s.merge(fin.set_axis(['game_id','home','hp'],axis=1),on=['game_id','home']).merge(fin.set_axis(['game_id','away','ap'],axis=1),on=['game_id','away'])
print('184.2 NBA season_table margin/total v box:',int(((a.hp-a.ap)!=a.margin).sum()),int(((a.hp+a.ap)!=a.total).sum()),'of',len(a))
print(q['meta'] if len(str(q['meta']))<900 else str(q['meta'])[:900]); print(q['columns'])
d=pd.DataFrame(q['rows'],columns=q['columns']) if isinstance(q['rows'],list) else pd.DataFrame(q['rows'])
print(d.iloc[0].to_dict())
