"""WF4 (dec. 24.): „napok óta shortra várunk, közben megy fel a piac” – trendkövető belépő KÖVETŐ kiszállással (nem fix 1R/2R), long és short.
Előre rögzítve, 5 ismert szabály, hangolás nélkül. OKX perp, záróáron, 0,1% oda-vissza költség, stop = a kiszállási szint a belépéskor (R).
D20/10: napi 20 napos csúcs/mély törés, ki 10 napos ellentétes · D55/20: ugyanígy · H55/20: 4H 55/20 gyertya · SMC: 4H szerkezetváltás (CHoCH), ki az ellentétes CHoCH-nál
· EMA: 4H EMA20/EMA50 kereszt, ki az ellentétes keresztnél (kezdeti stop 3 ATR csak R-méréshez). python3 tools/bt_trendkoveto.py <okx1h_full.csv>"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]).set_index("t"); A = dict(o=("o","first"), h=("h","max"), l=("l","min"), c=("c","last"))
ma = d.c.rolling(3360).mean()
def donch(q, n, m):
    H, L, C = q.h.values, q.l.values, q.c.values; hi, lo = q.h.rolling(n).max().shift(1).values, q.l.rolling(n).min().shift(1).values
    xh, xl = q.h.rolling(m).max().shift(1).values, q.l.rolling(m).min().shift(1).values
    for s in (1, -1):
        i = n
        while i < len(q):
            if (C[i] > hi[i]) if s > 0 else (C[i] < lo[i]):
                e, st = C[i], (xl[i] if s > 0 else xh[i]); j = i+1
                while j < len(q) and not ((C[j] < xl[j]) if s > 0 else (C[j] > xh[j])): j += 1
                yield i, j, s, e, st; i = j
            i += 1
def flips(q, tr):
    a = (q.h-q.l).rolling(14).mean().values; C = q.c.values; i0 = None
    for i in range(60, len(q)):
        if tr[i] != tr[i-1] and tr[i] != 0:
            if i0 is not None: yield i0, i, tr[i0], C[i0], C[i0]-tr[i0]*3*a[i0]
            i0 = i
    if i0 is not None: yield i0, len(q), tr[i0], C[i0], C[i0]-tr[i0]*3*a[i0]
def smc(q, k=3):
    H, L, C = q.h.values, q.l.values, q.c.values; tr = np.zeros(len(q), int); lh = ll = None; t = 0
    for i in range(len(q)):
        p = i-k
        if p >= k:
            if H[p] == H[p-k:p+k+1].max(): lh = H[p]
            if L[p] == L[p-k:p+k+1].min(): ll = L[p]
        if lh is not None and C[i] > lh: t, lh = 1, None
        if ll is not None and C[i] < ll: t, ll = -1, None
        tr[i] = t
    return tr
D, F = (d.resample(x).agg(**A).dropna() for x in ("1D", "4h"))
ema = np.sign((F.c.ewm(span=20).mean()-F.c.ewm(span=50).mean()).values).astype(int)
f = lambda x: f"n={len(x):3d} {x.mean():+6.2f}% (t {x.mean()/(x.std(ddof=1)/len(x)**.5):+.1f}), nyerő {(x>0).mean()*100:.0f}%" if len(x) > 2 else f"n={len(x)}"
print(f"{d.index[0].date()} -> {d.index[-1]}; hozam/trade tőkeáttétel nélkül")
for nm, q, g in (("D20/10", D, donch(D,20,10)), ("D55/20", D, donch(D,55,20)), ("H55/20", F, donch(F,55,20)), ("SMC 4H", F, flips(F, smc(F))), ("EMA 4H", F, flips(F, ema))):
    r = []
    for i, j, s, e, st in g:
        if j >= len(q): last = f"NYITOTT: {'long' if s>0 else 'short'} {e:,.0f} ({q.index[i]:%m-%d %H}h)"; r.append((q.index[i], s, None, None)); print("  ", nm, last); continue
        m = ma.asof(q.index[i]); r.append((q.index[i], s, ((q.c.iloc[j]/e-1)*s-.001)*100, bool(e < m) if m == m else None))
    r = pd.DataFrame([x for x in r if x[2] is not None], columns="t s r bear".split())
    for s, w in ((1, "LONG "), (-1, "SHORT")):
        z = r[r.s == s]; h = len(z)//2; b = z[z.bear == True]
        print(f"{nm} {w}: {f(z.r)} · félidők {z.r[:h].mean():+.2f}/{z.r[h:].mean():+.2f} · 20W MA alatt: {f(b.r)} · 2025-10 óta: {f(z[z.t>='2025-10'].r)}")
