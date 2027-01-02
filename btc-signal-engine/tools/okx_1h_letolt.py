import json,subprocess,sys,time,pandas as pd
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen,Request
H=3600000; end=1798862400000; start=int(pd.Timestamp("2020-06-01").timestamp()*1000)
def g(a):
    for k in range(8):
        try:
            r=json.load(urlopen(Request(f"https://www.okx.com/api/v5/market/history-candles?instId={sys.argv[1]}&bar=1H&limit=100&after={a}",headers={"User-Agent":"curl/8"}),timeout=15))
            if r["code"]=="0": return r["data"]
        except Exception: pass
        time.sleep(1+k)
    return []
with ThreadPoolExecutor(6) as p: R=[x for q in p.map(g,range(end,start,-100*H)) for x in q]
d=pd.DataFrame([[int(x[0])]+[float(v) for v in x[1:5]]+[float(x[7])] for x in R],columns="t o h l c vq".split()).drop_duplicates("t").sort_values("t")
gap=(d.t.diff().dropna()!=H).sum(); d["t"]=pd.to_datetime(d.t,unit="ms"); d.to_csv(sys.argv[2],index=False); print(len(d),d.t.iloc[0],d.t.iloc[-1],"lyuk",gap)
