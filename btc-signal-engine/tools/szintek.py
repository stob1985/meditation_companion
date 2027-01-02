"""Az élő setupok pontos triggerszintjei a MOSTANI adatból (OKX). Az eredeti watch.py-szabályok. python3 tools/szintek.py"""
import requests, pandas as pd
def g(inst, bar, lim=300):
    r = requests.get("https://www.okx.com/api/v5/market/candles", params={"instId": inst, "bar": bar, "limit": lim}, timeout=20).json()["data"]
    d = pd.DataFrame([[int(x[0]), *map(float, x[1:5]), x[8], float(x[7])] for x in r], columns="t o h l c k vq".split()).iloc[::-1]
    d["t"] = pd.to_datetime(d.t, unit="ms"); return d.reset_index(drop=True)
P = "BTC-USDT-SWAP"; h0 = g(P, "1H"); px = h0.c.iloc[-1]; h = h0[h0.k == "1"].reset_index(drop=True)
q = g(P, "4H"); q = q[q.k == "1"]; d = g("BTC-USDT", "1Dutc"); d = d[d.k == "1"].reset_index(drop=True)
hu = lambda t: f"{t + pd.Timedelta(hours=1):%m-%d %H:%M} HU"
w = h.iloc[-53:-5]; hh = w.h.max(); th = w.t[w.h.idxmax()]; atr = (h.h - h.l).tail(14).mean()
low = d.l.tail(60).min(); e = d.c.ewm(span=20).mean().iloc[-1]; atrd = (d.h - d.l).tail(14).mean()
print(f"ár {px:,.0f} · 60n mély {low:,.0f} (+{(px/low-1)*100:.1f}%) · short-tiltósáv {low*1.05:,.0f}–{low*1.12:,.0f} · ATR 1H {atr:,.0f} / napi {atrd:,.0f} ({atrd/px*100:.1f}%)")
print(f"S10: a KÖVETKEZŐ óra zárásához Hh {hh:,.1f} ({hu(th)}-s gyertya) · söprés > {hh*1.001:,.0f} · záró < {hh:,.0f} · előző záró >= {hh*.998:,.0f} · Hh-ban marad kb. {hu(th + pd.Timedelta(hours=54))}-ig, ha nincs új csúcs")
print(f"S4: 4H záró < {low*1.0085:,.0f} · S5: 4H záró < {low:,.0f} (és a 7n mély {q.l.tail(42).min():,.0f} alatt)")
print(f"L3: napi záró > ~{e:,.0f} (EMA20) · utolsó napi záró {d.c.iloc[-1]:,.0f} · stop {min(d.l.tail(10).min(), h0[h0.t >= d.t.iloc[-1] + pd.Timedelta(days=1)].l.min())*.99:,.0f}")
print(f"L4: első érintés <= {low*1.03:,.0f} · stop {low*.95:,.0f}")

print(f"S11 (kísérleti): a MOSTANI óra záróára <= {h0.o.iloc[-1] - 2.5*atr:,.0f} (test >= {2.5*atr:,.0f}$) ÉS forgalma >= {3*h.vq.tail(24).mean()/1e6:,.0f}M$ (eddig {h0.vq.iloc[-1]/1e6:,.0f}M$) · stop a gyertya csúcsa")
