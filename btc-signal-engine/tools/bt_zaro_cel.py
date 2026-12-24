"""WF4 (dec. 24.): „50k+, 51–52k, MIUTÁN a napi záró 48,5k fölött van” – analóg: medvében az első napi záró az EMA20 fölött (az L3 triggere, most ~48,5k).
Milyen gyakran éri el 14 napon belül a +3,1% / +5,2% / +7,2%-ot (48,5k-ról 50 / 51 / 52k), és előbb-e, mint a −5%-ot. Alapráta: minden medve-nap. OKX napi 2018–."""
import requests, time, numpy as np, pandas as pd
rows, a = [], None
while True:
    r = requests.get("https://www.okx.com/api/v5/market/history-candles", params={"instId": "BTC-USDT", "bar": "1Dutc", "limit": 100, **({"after": a} if a else {})}, timeout=20).json()["data"]
    if not r: break
    rows += r; a = r[-1][0]; time.sleep(.1)
d = pd.DataFrame([[int(x[0]), *map(float, x[1:5])] for x in rows if x[8] == "1"], columns="t o h l c".split()).drop_duplicates("t").sort_values("t").reset_index(drop=True)
E = lambda n: d.c.ewm(span=n).mean(); e = E(20); bear = (d.c < d.c.rolling(200).mean()) & (E(50) < E(200)); up = d.c > e
sig = [i for i in range(200, len(d)-14) if bear[i] and up[i] and not up[i-1] and (~up[i-10:i]).sum() >= 8]
base = [i for i in range(200, len(d)-14) if bear[i]]
def st(ix):
    o = {}
    for g in (.031, .052, .072):
        hit = first = 0
        for i in ix:
            p = d.c[i]; H = d.h[i+1:i+15].values >= p*(1+g); L = d.l[i+1:i+15].values <= p*.95
            h = H.argmax() if H.any() else 99; l = L.argmax() if L.any() else 99; hit += H.any(); first += h < l
        o[g] = f"+{g*100:.1f}%: {hit/len(ix)*100:.0f}% eléri, {first/len(ix)*100:.0f}% a −5% előtt"
    return " · ".join(o.values())
print(f"jel n={len(sig)}: {st(sig)}\nminden medve-nap n={len(base)} (átfedő): {st(base)}")
