#!/usr/bin/env python3
"""FlowX Market Data „Átlagos hozam órák / napok szerint (1M)” doboz: előrejelez-e?
Minden 30 napos ablakban a legjobb és a legrosszabb óra (UTC) / hétnap -> ugyanaz az óra / nap a KÖVETKEZŐ 30 napban.
Használat: python3 tools/bt_orak_napok.py <okx1h_full.csv>  (letöltés: tools/fetch1h.py)"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]).set_index("t"); d["r"] = (d.c / d.o - 1) * 100
nap = d.resample("1D").agg({"o": "first", "c": "last"}).dropna(); nap["r"] = (nap.c / nap.o - 1) * 100
print("adat", d.index.min(), d.index.max(), len(d))
for nev, x, k, ab in (("óra", d, lambda i: i.hour, 30), ("hétnap", nap, lambda i: i.dayofweek, 30)):
    b, w, a = [], [], []; t = x.index.min().normalize()
    while t + pd.Timedelta(days=2 * ab) <= x.index.max():
        p = x[(x.index >= t) & (x.index < t + pd.Timedelta(days=ab))]; n = x[(x.index >= t + pd.Timedelta(days=ab)) & (x.index < t + pd.Timedelta(days=2 * ab))]
        g = p.r.groupby(k(p.index)).mean(); h = n.r.groupby(k(n.index)).mean()
        b.append(h.get(g.idxmax(), np.nan)); w.append(h.get(g.idxmin(), np.nan)); a.append(n.r.mean()); t += pd.Timedelta(days=ab)
    b, w, a = map(np.array, (b, w, a)); s = b - w; s = s[~np.isnan(s)]
    print(f"{nev}: ablak n={len(s)} · előző hónap legjobbja utána {np.nanmean(b):+.3f}% · legrosszabbja {np.nanmean(w):+.3f}% · átlagos {a.mean():+.3f}% · különbség {s.mean():+.3f}% (t {s.mean() / s.std(ddof=1) * len(s) ** .5:+.2f}), pozitív {(s > 0).mean() * 100:.0f}%")
