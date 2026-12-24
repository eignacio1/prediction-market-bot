import json,sys,time,urllib.request
from pathlib import Path
B="https://api.elections.kalshi.com/trade-api/v2"
def safe_out(path) -> Path:   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    here = Path(__file__).resolve().parent
    p = Path(path).resolve()
    if here != p and here not in p.parents:
        raise PermissionError(f"EXPLORATORY fence: refusing to write outside {here}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def get(p):
    try:
        with urllib.request.urlopen(B+p,timeout=15) as r: return json.load(r)
    except Exception as e: return {"error":str(e)}
mid_,ev,out,mins=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4])
end=time.time()+mins*60
with open(safe_out(out),"a") as f:
    while time.time()<end:
        t0=time.time();a=get(f"/live_data/milestone/{mid_}");t1=time.time()
        time.sleep(1.5)
        m=get(f"/markets?event_ticker={ev}");t2=time.time()
        f.write(json.dumps({"t_state":t1,"state":a,"t_quote":t2,"quotes":[{k:x.get(k) for k in("ticker","yes_bid_dollars","yes_ask_dollars")} for x in m.get("markets",[])],"qerr":m.get("error")})+"\n");f.flush()
        time.sleep(max(0,3.0-(time.time()-t0)))
