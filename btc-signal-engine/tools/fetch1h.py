import requests,time,pandas as pd,sys
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; COIN=sys.argv[2] if len(sys.argv)>2 else "BTC"; now=int(time.time()//3600*3600*1000); start=int(pd.Timestamp("2020-06-01").timestamp()*1000)
ends=list(range(now+3600000,start,-100*3600000)); s=requests.Session(); t0=time.time()
def g(a):
    i,e=a; time.sleep(max(0,t0+i*0.11-time.time()))
    for k in range(6):
        try:
            r=s.get("https://www.okx.com/api/v5/market/history-candles",params={"instId":COIN+"-USDT-SWAP","bar":"1H","limit":"100","after":str(e)},timeout=20).json()
            if r.get("code")=="0": return r["data"]
        except Exception: pass
        time.sleep(1+k)
    return None
with ThreadPoolExecutor(12) as ex: res=list(ex.map(g,enumerate(ends)))
print("hiányzó lapok",sum(r is None for r in res))
rows=[x for r in res if r for x in r]
d=pd.DataFrame([[int(x[0]),*map(float,x[1:5]),float(x[7]),x[8]] for x in rows],columns="t o h l c vq conf".split()).drop_duplicates("t").sort_values("t")
d=d[d.conf=="1"].drop(columns="conf"); d["t"]=pd.to_datetime(d.t,unit="ms"); d.to_csv(S+("/okx1h_full.csv" if COIN=="BTC" else f"/{COIN}.csv"),index=False)
print(len(d),d.t.min(),d.t.max(),"lyuk:",int((d.t.diff().dt.total_seconds()>3600).sum()))
print(d.tail(30).to_string(index=False))
