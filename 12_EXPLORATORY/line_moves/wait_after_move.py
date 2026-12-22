"""W170.4: d = price+fee at an h6_24 snapshot minus price+fee at the first 0-2 h snapshot, same side; after a >=2 tick 6 h move vs not.
Outcome-free, EXPLORATORY. Argument: a directory holding arch/, shadow/, nhl/ and y.json.

  python3 12_EXPLORATORY/line_moves/wait_after_move.py <data dir>
"""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE)); sys.path.insert(0,str(HERE.parents[1]/'src'))
import line_moves as lm
from prediction_market_bot.quant import money
S=sys.argv[1]
y=json.load(open(S+'/y.json')); starts=lm.load_starts([S+'/shadow',S+'/nhl'])
for series in ('KXMLBF3','KXMLBF5SPREAD','KXMLBTEAMTOTAL','KXNBATEAMTOTAL'):
    q=lm.load_quotes(S+'/arch',series,starts,y); by={}; wait=total=0; still={}
    for t,(start,ev,quotes) in q.items():
        for k,w,b,ts,yb,ya,move in lm.moves_of(quotes,start.timestamp()):
            if (k,w,b)!=(2,'6h','h6_24'): continue
            total+=1
            later=next((x for x in quotes if x[0]>=start.timestamp()-7200),None)
            if later is None: continue
            side=lm.sides(yb,ya,move)['ride']
            def cost(b_,a_):
                p=a_ if side=='yes' else 1-b_
                return p+float(money.fee(series,min(max(p,.01),.99),1,'taker'))
            by.setdefault(lm.game_key(series,ev),[]).append(cost(yb,ya)-cost(later[1],later[2]))
    for t,(start,ev,quotes) in q.items():
        st=start.timestamp(); done=False
        for i,(ts,yb,ya) in enumerate(quotes):
            if done or not 6<=(st-ts)/3600<24: continue
            ref=[x for x in quotes[:i] if 330*60<=ts-x[0]<=390*60]
            if not ref: continue
            if abs((yb+ya)/2-(ref[-1][1]+ref[-1][2])/2)>=0.02-1e-9: continue
            done=True
            later=next((x for x in quotes if x[0]>=st-7200),None)
            if later is None: continue
            side='yes' if (yb+ya)/2>=.5 else 'no'
            def cost(b_,a_):
                p=a_ if side=='yes' else 1-b_
                return p+float(money.fee(series,min(max(p,.01),.99),1,'taker'))
            still.setdefault(lm.game_key(series,ev),[]).append(cost(yb,ya)-cost(later[1],later[2]))
    lm._BOOT.clear() if hasattr(lm,'_BOOT') else None
    r=lm.fast_bootstrap(still); print(series,'NO MOVE paired',sum(map(len,still.values())),'games',len(still),'d %.4f [%.4f, %.4f]'%r)
    lm._BOOT.clear()
    r=lm.fast_bootstrap(by); n=sum(map(len,by.values()))
    print(series,'opps',total,'paired',n,'games',len(by),'d %.4f [%.4f, %.4f]'%r)
