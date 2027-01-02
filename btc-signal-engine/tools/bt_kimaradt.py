"""WF4 (dec. 23.) – „szinte minden mozgásból kimaradunk” + Chento dec. 22-i stream állításai. python3 tools/bt_kimaradt.py <okx1h_full.csv>
A definíciók az eredmény ELŐTT rögzítve (egy paraméterkészlet, nincs hangolás). OKX perp 1H, lezárt gyertya, belépő a záron.
H1 mély-söprés LONG (S10 tükre): az előző 48 óra mélye (rögzített) alá szúr >0,1%-kal, 6 órán belül az első záró fölötte. Stop: esemény-mély − ATR14.
H2 kitörés LONG: első 1H záró az előző 48 óra csúcsa fölött, forgalom >= 2x a 24 órás átlag. Stop: záró − 2 ATR.
H2s letörés SHORT (2027. jan. 2.): a H2 tükre, az előző 48 óra mélye alatt.
H3 impulzus LONG: egy gyertya teste >= 2,5 ATR felfelé, forgalom >= 3x átlag. Stop: a gyertya mélye.  H3s: ugyanez lefelé, SHORT.
H4 Chento „alacsonyabb csúcs, nincs folytatás” SHORT: 3 gyertyás pivot-csúcs P2, 24 órán belüli korábbi P1 alatt 0–1,5%-kal. Stop: P1 + ATR.
Kezelés: T1 1R (fele + BE), T2 2R, max 72 óra; egyszerre egy trade; levonva 0,1% oda-vissza költség. Bontás: 20 hetes MA alatt/fölött, 60 napos mélytől mért sáv.
H5 Chento-session: ha London (08–14 UTC) az ázsiai irány (00–08) ellen ment, 15:00 UTC-kor belépés az ázsiai irányba, zárás 21:00-kor.
"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]); O, H, L, C, V = (d[k].values for k in "o h l c vq".split()); n = len(d)
atr = (d.h - d.l).rolling(14).mean().values; va = d.vq.rolling(24).mean().shift(1).values
hh = d.h.rolling(48).max().shift(1).values; ll = d.l.rolling(48).min().shift(1).values
ma = d.c.rolling(3360).mean().values; low = d.l.rolling(1440).min().values
def sim(i, S, s):
    E = C[i]; R = (E - S) * s
    if R <= 0 or i + 72 >= n: return None, i
    cost = .001 * E / R; got = False
    for j in range(i + 1, i + 73):
        adv, fav = (L[j], H[j]) if s > 0 else (H[j], L[j])
        if (adv - (E if got else S)) * s <= 0: return (.5 if got else -1.) - cost, j
        if (fav - E) * s >= R: got = True
        if got and (fav - E) * s >= 2 * R: return 1.5 - cost, j
    m = (C[j] - E) * s / R
    return (.5 + .5 * max(m, 0) if got else m) - cost, j
def h1():
    i = 3360
    while i < n - 1:
        if L[i] < ll[i] * .999:
            k = next((j for j in range(i, min(i + 6, n)) if C[j] > ll[i]), None)
            if k is not None: yield k, L[i:k+1].min() - atr[k], 1; i = k + 1; continue
            i += 6
        else: i += 1
piv = [i for i in range(3363, n - 3) if H[i] == H[i-3:i+4].max()]
def h4():
    for a in range(1, len(piv)):
        p2 = piv[a]; c = [p for p in piv[max(0, a-8):a] if p2 - 24 <= p]
        if c:
            p1 = max(c, key=lambda p: H[p])
            if H[p1] * .985 <= H[p2] < H[p1] and C[p2+3] < H[p2]: yield p2 + 3, H[p1] + atr[p2+3], -1
G = {"H1 mély-söprés LONG": h1(), "H2 kitörés LONG": ((i, C[i] - 2*atr[i], 1) for i in range(3360, n) if C[i] > hh[i] and C[i-1] <= hh[i-1] and V[i] >= 2*va[i]),
     "H2s letörés SHORT": ((i, C[i] + 2*atr[i], -1) for i in range(3360, n) if C[i] < ll[i] and C[i-1] >= ll[i-1] and V[i] >= 2*va[i]),
     "H3 impulzus LONG": ((i, L[i], 1) for i in range(3360, n) if C[i] - O[i] >= 2.5*atr[i-1] and V[i] >= 3*va[i]),
     "H3s impulzus SHORT": ((i, H[i], -1) for i in range(3360, n) if O[i] - C[i] >= 2.5*atr[i-1] and V[i] >= 3*va[i]), "H4 alacsonyabb csúcs SHORT": h4()}
f = lambda x: f"n={len(x)} {x.mean():+.2f}R (t {x.mean()/(x.std(ddof=1)/len(x)**.5):+.1f})" if len(x) > 2 else f"n={len(x)}"
print(f"{d.t[3360]:%Y-%m-%d} -> {d.t.iloc[-1]:%Y-%m-%d %H}h")
rng = np.random.default_rng(1)
for s, nm in ((1, "LONG"), (-1, "SHORT")):
    x = [sim(i, C[i] - s*2*atr[i], s)[0] for i in rng.integers(3360, n-80, 3000)]; print(f"alapráta véletlen {nm} (2 ATR stop):", f(np.array(x)))
for nm, g in G.items():
    r, busy = [], 0
    for i, S, s in g:
        if i <= busy or np.isnan(ma[i]): continue
        x, e = sim(i, S, s)
        if x is None: continue
        busy = e; b = C[i] / low[i] - 1
        r.append((d.t[i], x, C[i] < ma[i], "0–5" if b < .05 else "5–12" if b < .12 else ">12"))
    r = pd.DataFrame(r, columns="t r bear band".split()); h = len(r)//2
    print(f"\n{nm}: {f(r.r.values)} · félidők {r.r[:h].mean():+.2f}/{r.r[h:].mean():+.2f} · 2025-10 óta {f(r.r[r.t>='2025-10'].values)}")
    for b, q in r.groupby("bear"):
        hb = len(q)//2; print("  ", "20W MA alatt " if b else "20W MA fölött", f(q.r.values), f"félidők {q.r[:hb].mean():+.2f}/{q.r[hb:].mean():+.2f} ·", " · ".join(f"{k}%: {f(z.r.values)}" for k, z in q.groupby("band")))
x = d.set_index("t").c; day = x.index.normalize().unique(); out = []
P = lambda t, h: x.get(t + pd.Timedelta(hours=h-1))
for t in day:
    a0, a1, l1, e, z = P(t, 0), P(t, 8), P(t, 14), P(t, 15), P(t, 21)
    if None in (a0, a1, l1, e, z) or t.dayofweek > 4: continue
    A, B = a1/a0-1, l1/a1-1
    if A*B < 0 and abs(A) > .003: out.append((t, np.sign(A)*(z/e-1)*100))
o = np.array([v for _, v in out]); h = len(o)//2
print(f"\nH5 session: n={len(o)} átlag {o.mean():+.3f}% (t {o.mean()/(o.std()/len(o)**.5):+.1f}) nyerő {(o>0).mean()*100:.0f}% félidők {o[:h].mean():+.3f}/{o[h:].mean():+.3f} (költség nélkül)")
# lefedettség: >=4%-os lábak (zigzag) 2026-11-01 óta
q = d[d.t >= "2026-11-01"].reset_index(drop=True); ext, i0, dr, legs = q.h[0], 0, 0, []
hi = lo = 0
for i in range(len(q)):
    if dr >= 0 and q.h[i] > q.h[hi]: hi = i
    if dr <= 0 and q.l[i] < q.l[lo]: lo = i
    if dr >= 0 and q.l[i] < q.h[hi]*.96:
        if dr: legs.append(("fel", q.t[i0], q.t[hi], q.h[hi]/q.l[i0]-1))
        dr, i0, lo = -1, hi, i
    elif dr <= 0 and q.h[i] > q.l[lo]*1.04:
        if dr: legs.append(("le", q.t[i0], q.t[lo], q.l[lo]/q.h[i0]-1))
        dr, i0, hi = 1, lo, i
print("\n>=4%-os lábak nov. 1. óta:", len(legs), "| fel", sum(l[0]=="fel" for l in legs), "| le", sum(l[0]=="le" for l in legs)); 
for l in legs[-14:]: print("  ", l[0], f"{l[1]:%m-%d %H}h -> {l[2]:%m-%d %H}h UTC {l[3]*100:+.1f}%")
