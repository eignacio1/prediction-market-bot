import sys; sys.path.insert(0,'12_EXPLORATORY/one_game_183')
import pandas as pd
from tables import rd
d=pd.read_pickle('/tmp/q182.pkl'); p=rd('/tmp/nba/raw/player_box'); p['g']=p.game_id.astype(str).str.zfill(10)
p=p.rename(columns={'rebounds_total':'rebounds','three_pointers_made':'threes'})
L=p.melt(id_vars=['g','person_id'],value_vars=['points','rebounds','assists','threes'],var_name='stat',value_name='real')
L['real']=pd.to_numeric(L.real,errors='coerce'); L['person_id']=L.person_id.astype(int)
print(sorted(d.stat.unique()))
m=d.merge(L,left_on=['game','player','stat'],right_on=['g','person_id','stat'],how='left'); m=m[m.settle.isin([0,1])&m.real.notna()]
bad=m[(m.real>m.strike).astype(int)!=m.settle]; print('quotes settle v box',len(bad),'of',len(m),'| unmatched',len(d)-len(m)); print(bad[['ticker','strike','settle','real']].head())
