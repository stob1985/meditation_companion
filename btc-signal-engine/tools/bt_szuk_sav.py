"""WF4 (dec. 31.; Chento 35. sor + dec. 29-i stream): „szűk sáv → kitörés, ellene ne” és „kitörés után feljebb megy”.
Előre rögzítve: sáv = az előző 48 lezárt 1H gyertya (H-L)/L <= 3/4/5%; jel = első 1H záró a sávon kívül, 24 óra szünet; belépő a záró, 0,1% költség.
Kontroll: ugyanez széles (>5%) sávnál. Második rész: S10 short, ha az előző 24 órában szűk sávból (<=4%) volt felfelé kitörés, illetve ha nem.
python3 tools/bt_szuk_sav.py <okx1h_full.csv>"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); H,L,C = (d[k].values for k in "hlc"); n = len(d)
hi = d.h.rolling(48).max().shift(1).values; lo = d.l.rolling(48).min().shift(1).values; w = (hi/lo-1)*100
ma = d.c.rolling(3360).mean().values; m60 = d.l.rolling(1440).min().values; atr = (d.h-d.l).rolling(14).mean().values
def st(x):
    x = np.array(x); return f"n={len(x):4d} {x.mean():+.2f} (t {x.mean()/(x.std(ddof=1)/len(x)**.5):+.1f}), >0: {(x>0).mean()*100:.0f}%" if len(x) > 4 else f"n={len(x)} {np.round(x,2)}"
def br(cond, s):
    out, last = [], -99
    for i in range(48, n-72):
        if cond(w[i]) and ((C[i] > hi[i]) if s > 0 else (C[i] < lo[i])) and i-last >= 24: out.append(i); last = i
    return out
print(d.iloc[0,0], "->", d.iloc[-1,0])
for nm, c in (("<=3%", lambda x: x <= 3), ("<=4%", lambda x: x <= 4), ("<=5%", lambda x: x <= 5), (">5%", lambda x: x > 5)):
    for s, t in ((1, "FEL"), (-1, "LE ")):
        ev = br(c, s)
        for lb, e in (("mind", ev), ("20W MA alatt", [i for i in ev if C[i] < ma[i]])):
            r = {h: [((C[i+h]/C[i]-1)*s)*100-.1 for i in e] for h in (24, 72)}
            print(f"sáv {nm} {t} követés {lb:13s} 24h% {st(r[24])} | 72h% {st(r[72])}")
def s10(i):
    hh = H[i-53:i-5].max(); return H[i-5:i+1].max() > hh*1.001 and C[i] < hh and C[i-1] >= hh*.998
up = np.zeros(n, bool); up[br(lambda x: x <= 4, 1)] = True
g = {"szűk sáv kitörése után": [], "egyéb": []}
for i in range(1500, n-72):
    if np.isnan(ma[i]) or C[i] >= ma[i] or C[i]/m60[i]-1 <= .12 or not s10(i) or s10(i-1): continue
    e = C[i]; stp = H[i-5:i+1].max()+atr[i]; k = stp-e; r = 0; half = False; res = None
    for j in range(i+1, i+73):
        if H[j] >= (e if half else stp): res = .5 if half else -1; break
        if not half and L[j] <= e-k: half = True
        if half and L[j] <= e-2*k: res = 1.5; break
    if res is None: x = (e-C[i+72])/k; res = .5+.5*x if half else x
    g["szűk sáv kitörése után" if up[max(0,i-24):i+1].any() else "egyéb"].append(res-.001*e/k)
for k, v in g.items(): print("S10 short,", k, "R:", st(v))
# 3) „Ha nem hajlandó lemenni, felmegy” (dec. 29.): szűk sáv (<=4%), az utolsó 48 órában legalább 2, egymástól >=6 órára lévő próba a sáv aljánál (mély a sávalj +0,3%-án belül),
# lezárás alatta nem volt. Merre lép ki 72 órán belül ±2%-kal előbb? Kontroll: szűk sáv, ugyanaz a sávon belüli hely (alsó/középső/felső harmad), kevesebb mint 2 próba.
R = {}; last = {}
for i in range(100, n-72):
    a, b = H[i-47:i+1].max(), L[i-47:i+1].min()
    if (a/b-1)*100 > 4: continue
    t = np.where(L[i-47:i+1] <= b*1.003)[0]; k = 1
    if len(t):
        p = t[0]; k = 1
        for q in t[1:]:
            if q-p >= 6: k += 1; p = q
    z = min(2, int((C[i]-b)/(a-b)*3)); key = (z, k >= 2)
    if i-last.get(key, -99) < 24: continue
    last[key] = i; r = 0
    for j in range(i+1, i+73):
        u, l = H[j] >= C[i]*1.02, L[j] <= C[i]*.98
        if u or l: r = 0 if u and l else (1 if u else -1); break
    R.setdefault(key, []).append((r, C[i] < ma[i]))
for z in range(3):
    for t in (True, False):
        for lb, v in (("mind", [x for x, _ in R[(z,t)]]), ("20W MA alatt", [x for x, m in R[(z,t)] if m])):
            v = np.array(v); print(f"{'alsó középső felső'.split()[z]} harmad, {'≥2 próba' if t else '<2 próba'} {lb:13s} n={len(v):4d} fel {(v>0).mean()*100:.0f}% le {(v<0).mean()*100:.0f}%")
