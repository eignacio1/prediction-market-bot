"""Same idea as pilot_rate.py, but against OUR rate (rate_exp in 182.1's quotes, 2025-26), weight .30 fixed from earlier seasons.
PYTHONPATH=src python 12_EXPLORATORY/connection_184/pilot_rate_ours.py <player_box dir> <pickle of 182.1's quote rows>"""
import sys
sys.path.insert(0, '12_EXPLORATORY/one_game_183')
import numpy as np, pandas as pd  # noqa: E401,E402
from tables import rd, mins  # noqa: E402
p = rd(sys.argv[1]); p = p[p.season_type_id.astype(str).isin(['2', '4'])].copy()
p['g'] = p.game_id.astype(str).str.zfill(10); p['min'] = mins(p.minutes)
for c in ('field_goals_attempted', 'free_throws_attempted'): p[c] = pd.to_numeric(p[c], errors='coerce')
p = p[p['min'] > 0].sort_values('g'); p['sv'] = p.field_goals_attempted + .44 * p.free_throws_attempted
k = p.groupby(['season', 'person_id'])
p['spm'] = k.sv.transform(lambda x: x.shift().cumsum()) / k['min'].transform(lambda x: x.shift().cumsum())
p['spm5'] = k.sv.transform(lambda x: x.shift().rolling(5).sum()) / k['min'].transform(lambda x: x.shift().rolling(5).sum())
p['person_id'] = p.person_id.astype(int)
d = pd.read_pickle(sys.argv[2]); d = d[(d.stat == 'points') & d.rate_exp.notna()].drop_duplicates(['game', 'player'])
m = d.merge(p[['g', 'person_id', 'spm', 'spm5', 'min']], left_on=['game', 'player'], right_on=['g', 'person_id'])
m = m[(m.spm > 0) & m.spm5.notna()]; f = 1 + .3 * (m.spm5 / m.spm - 1)
for name, mn in (('real minutes', m['min']), ('our expected minutes', m.min_exp)):
    a = (m.actual - m.rate_exp * mn) ** 2; b = (m.actual - m.rate_exp * mn * f) ** 2; x = b - a
    s = x.groupby(m.game).agg(['sum', 'size']); se = np.sqrt(((s['sum'] - x.mean() * s['size']) ** 2).sum()) / len(x)
    print(name, '| player games', len(m), 'games', m.game.nunique(), '|', round(a.mean(), 3), '->', round(b.mean(), 3), 'change', round(x.mean(), 3), 'se', round(se, 3))
