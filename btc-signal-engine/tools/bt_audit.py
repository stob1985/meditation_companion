"""Független újramérés (dec. 23.): S4, S5, S7, S10 az ÉLES watch.py-szabállyal, OKX perp 2020-10-től, 0,1% költséggel, egységes 1R(fele+BE)/2R kezeléssel.
+ lefedettség: a nov. 1. óta volt >=4%-os lábak közül hányban volt a láb irányába jel az első felében. python3 tools/bt_audit.py <okx1h_full.csv>
Eltérés az élestől: medve = ár < 20 hetes MA; 60n mély = görgetett 1440 óra; egyszerre egy trade setuponként."""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]).set_index("t")
q = d.resample("4h").agg(o=("o","first"), h=("h","max"), l=("l","min"), c=("c","last"), k=("c","size")); q = q[q.k == 4]
ma = d.c.rolling(3360).mean(); low = d.l.rolling(1440).min().shift(1)
atr = (d.h-d.l).rolling(14).mean(); H, L, C = d.h.values, d.l.values, d.c.values; pos = {t: i for i, t in enumerate(d.index)}
FIX = 'fix2r' in sys.argv      # fix 2R cél, fél-zárás és BE nélkül (az eredeti mérések kezelése)
BEAR = 'sma200' in sys.argv    # medve = napi záró < 200 napos átlag
if BEAR: ma = d.c.rolling(4800).mean()
def sim(i, S, hold):
    E = C[i]; R = S-E; got = False
    if R <= 0 or i+hold >= len(C): return None, i
    k = .001*E/R
    if FIX:
        for j in range(i+1, i+hold+1):
            if H[j] >= S: return -1-k, j
            if L[j] <= E-2*R: return 2-k, j
        return (E-C[j])/R-k, j
    for j in range(i+1, i+hold+1):
        if H[j] >= (E if got else S): return (.5 if got else -1)-k, j
        if L[j] <= E-R: got = True
        if L[j] <= E-2*R: return 1.5-k, j
    m = (E-C[j])/R; return (.5+.5*max(m,0) if got else m)-k, j
sg = {k: [] for k in ("S4","S5","S7","S10")}; prev = False
hh = d.h.rolling(48).max().shift(6).values; w6 = d.h.rolling(6).max().values
s10 = (w6 > hh*1.001) & (C < hh) & (np.r_[np.nan, C[:-1]] >= hh*.998)
for i in range(3360, len(C)):
    if s10[i] and not s10[i-1]: sg["S10"].append((i, w6[i]+atr.iloc[i]))
hi7, lo7 = q.h.rolling(42).max().shift(1), q.l.rolling(42).min().shift(1); pc = q.c.shift(1); h3 = q.h.rolling(3).max(); last = {}
for t in q.index[50:]:
    i = pos.get(t+pd.Timedelta(hours=3))
    if i is None or i < 3360: continue
    c, p, lw = q.c[t], pc[t], low.iloc[i]*1.0085
    for k, cond, st, gap in (("S7", q.h[t] > hi7[t] and c < hi7[t] and p >= hi7[t]*.995, h3[t]*1.005, 24), ("S5", c < lo7[t] <= p, c*1.03, 24), ("S4", c < lw <= p, c*1.04, 240)):
        if cond:
            if i-last.get(k, -999) >= gap: sg[k].append((i, st))
            last[k] = i
f = lambda x: f"n={len(x)} {np.mean(x):+.2f}R ±{np.std(x,ddof=1)/len(x)**.5:.2f}, stop {np.mean(np.array(x)<=-1)*100:.0f}%" if len(x) > 2 else f"n={len(x)}"
fired = []
for k, v in sg.items():
    r, busy = [], 0
    for i, S in v:
        b = C[i]/low.iloc[i]-1; bear = C[i] < ma.iloc[i]
        ok = {"S4": bear, "S5": bear and (b < 0 or b > .12), "S7": bear and not .05 <= b <= .12, "S10": bear and not .05 <= b <= .12}[k]
        if ok: fired.append((d.index[i], k))
        if i <= busy or not ok: continue
        x, e = sim(i, S, 72 if k == "S10" else 240)
        if x is not None: r.append((d.index[i], x, b)); busy = e
    x = [a[1] for a in r]; m = len(x)//2
    print(f"{k}: {f(x)} · félidők {np.mean(x[:m]):+.2f}/{np.mean(x[m:]):+.2f} · 2024-10 előtt: {f([a[1] for a in r if a[0]<pd.Timestamp('2024-10-18')])} · utána: {f([a[1] for a in r if a[0]>=pd.Timestamp('2024-10-18')])}")
    if k in ("S7","S10","S5"): print("     sávok:", " · ".join(f"{n}: {f([a[1] for a in r if lo<=a[2]<hi])}" for n, lo, hi in (("<0%",-9,0),("0–5%",0,.05),(">12%",.12,9))))
s = d["2026-11-01":]; hi = lo = i0 = 0; dr = 0; legs = []
for i in range(len(s)):
    if dr >= 0 and s.h.iloc[i] > s.h.iloc[hi]: hi = i
    if dr <= 0 and s.l.iloc[i] < s.l.iloc[lo]: lo = i
    if dr >= 0 and s.l.iloc[i] < s.h.iloc[hi]*.96:
        if dr: legs.append((1, i0, hi))
        dr, i0, lo = -1, hi, i
    elif dr <= 0 and s.h.iloc[i] > s.l.iloc[lo]*1.04:
        if dr: legs.append((-1, i0, lo))
        dr, i0, hi = 1, lo, i
c = 0
for a, b, e in legs:
    if a < 0:
        A, B = s.h.iloc[b], s.l.iloc[e]; z = [(t, k) for t, k in fired if s.index[b] <= t <= s.index[e] and s.c[t] > (A+B)/2]; c += bool(z)
print(f"\nlábak nov. 1. óta: {len(legs)} · lefelé {sum(l[0]<0 for l in legs)}, ebből rövid jel az első felében: {c} · felfelé {sum(l[0]>0 for l in legs)}: long-jel csak L3/L4-ből jöhetne")
print("jelek nov. 1. óta:", ", ".join(f"{t+pd.Timedelta(hours=1):%m-%d %H}h {k}" for t, k in sorted(fired) if t >= pd.Timestamp("2026-11-01")))
