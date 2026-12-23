"""L3 újramérése (dec. 23.) az éles watch.py-szabállyal: medvében (ár < SMA200 és EMA50 < EMA200) az első napi záró az EMA20 fölött, előtte 10 napból >= 8 alatta.
Stop: 11 napos mély x 0,99. Kiszállás: A) fix 2R (max 60 nap) B) napi záró az EMA10 alatt. 0,1% költség. OKX BTC-USDT napi (UTC). Alapráta: minden 5. medve-nap, azonos stop."""
import requests, time, numpy as np, pandas as pd
rows, a = [], None
while True:
    r = requests.get("https://www.okx.com/api/v5/market/history-candles", params={"instId": "BTC-USDT", "bar": "1Dutc", "limit": 100, **({"after": a} if a else {})}, timeout=20).json()["data"]
    if not r: break
    rows += r; a = r[-1][0]; time.sleep(.1)
d = pd.DataFrame([[int(x[0]), *map(float, x[1:5])] for x in rows if x[8] == "1"], columns="t o h l c".split()).drop_duplicates("t").sort_values("t").reset_index(drop=True); d["t"] = pd.to_datetime(d.t, unit="ms")
E = lambda n: d.c.ewm(span=n).mean(); e20, e10 = E(20), E(10); bear = (d.c < d.c.rolling(200).mean()) & (E(50) < E(200)); below = d.c < e20
sig = [i for i in range(200, len(d)) if bear[i] and not below[i] and below[i-1] and below[i-10:i].sum() >= 8]
def sim(i, trail):
    p = d.c[i]; s = d.l[max(0, i-10):i+1].min()*.99; R = p-s
    for j in range(i+1, len(d)):
        if d.l[j] <= s: return -1-.001*p/R
        if trail and d.c[j] < e10[j]: return (d.c[j]-p)/R-.001*p/R
        if not trail and d.h[j] >= p+2*R: return 2-.001*p/R
        if not trail and j-i >= 60: return (d.c[j]-p)/R-.001*p/R
f = lambda x: f"n={len(x)} {np.mean(x):+.2f}R ±{np.std(x, ddof=1)/len(x)**.5:.2f}, nyerő {np.mean(np.array(x) > 0)*100:.0f}%"
print(d.t.min().date(), "->", d.t.max().date(), "medve-napok:", int(bear.sum()))
for nm, tr in (("A) fix 2R", 0), ("B) EMA10-trail", 1)):
    x = [(d.t[i], sim(i, tr)) for i in sig]; x = [z for z in x if z[1] is not None]; v = [z[1] for z in x]; h = len(v)//2
    b = [y for y in (sim(i, tr) for i in range(200, len(d), 5) if bear[i]) if y is not None]
    print(nm, f(v), f"félidők {np.mean(v[:h]):+.2f}/{np.mean(v[h:]):+.2f} · alapráta {f(b)}")
print("jelek:", ", ".join(f"{t.date()} {r:+.1f}" for t, r in x[-12:]))
