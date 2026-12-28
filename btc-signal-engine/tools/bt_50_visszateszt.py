"""WF4 (dec. 28., Chento képe): „konszolidáció → heves mozgás → 50%-os visszahúzás → folytatás; belépés megerősítés után”. Előre rögzített, egyetlen definíció (OKX 1H; ő 5 perces ábrán rajzolta):
konszolidáció: a mozgás előtti 12 óra sávja <= 4 ATR14; heves mozgás: <= 6 óra alatt >= 3 ATR az induló mélytől a csúcsig (a mozgás előtti ATR-rel);
visszahúzás: a csúcs utáni 12 órán belül eléri az 50%-ot, és közben nem megy az induló mély alá; megerősítés: ezután (24 órán belül) az első záró az előző gyertya csúcsa fölött.
Stop: a visszahúzás mélye - 1 ATR; T1 1R (fele + BE), T2 2R, 72 óra, 0,1% költség, egyszerre egy trade. SHORT = tükörkép. Kontroll: ugyanabba az irányba minden 6. óra, medián stoppal.
python3 tools/bt_50_visszateszt.py <okx1h_full.csv>"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]); C0 = d.c.values; n = len(d); W = 72
ma = d.c.rolling(3360).mean().values; atr = (d.h - d.l).rolling(14).mean().values
def tr(H, L, C, i, S):
    E = C[i]; R = E - S; k = .001 * abs(E) / R; got = False
    for j in range(i + 1, i + W + 1):
        if L[j] <= (E if got else S): return (.5 if got else -1) - k
        if H[j] - E >= R: got = True
        if H[j] - E >= 2 * R: return 1.5 - k
    m = (C[i + W] - E) / R
    return (.5 + .5 * max(m, 0) if got else m) - k
def f(x):
    x = np.array(x); h = len(x) // 2
    return f"n={len(x)}" if len(x) < 5 else f"n={len(x)} {x.mean():+.3f}R (t {x.mean()/(x.std(ddof=1)/len(x)**.5):+.1f}) stop {(x<=-1).mean()*100:.0f}% félidők {x[:h].mean():+.2f}/{x[h:].mean():+.2f}"
print(d.t.iloc[0], "->", d.t.iloc[-1])
for nev, s in (("LONG", 1), ("SHORT", -1)):
    H, L, C = (d.h.values, d.l.values, C0) if s > 0 else (-d.l.values, -d.h.values, -C0)
    out, a, cnt = [], 3360, [0, 0, 0]
    while a < n - W - 50:
        A = atr[a - 1]; p = a + int(np.argmax(H[a:a + 6])); lo = L[a]
        if not (H[a-12:a].max() - L[a-12:a].min() <= 4 * A and H[p] - lo >= 3 * A and L[a:p+1].min() >= lo): a += 1; continue
        cnt[0] += 1; top = H[p]; q = None
        for j in range(p + 1, p + 13):
            if L[j] < lo: break
            if L[j] <= (top + lo) / 2: q = j; break
            if H[j] > top: top = H[j]
        if q is None: a = p + 1; continue
        cnt[1] += 1; e = None
        for j in range(q, q + 25):
            if L[j] < lo: break
            if j > q and C[j] > H[j - 1]: e = j; break
        if e is None: a = q + 1; continue
        cnt[2] += 1; S = L[p+1:e+1].min() - atr[e]; out.append((e, tr(H, L, C, e, S), (C[e] - S) / abs(C[e]))); a = e + 1
    m = np.median([x[2] for x in out]); K = range(3360, n - W, 6)
    print(f"\n{nev}: heves mozgás {cnt[0]} -> 50% visszahúzás {cnt[1]} -> megerősítés {cnt[2]} · medián stop {m*100:.1f}%")
    for lab, z in (("összes", lambda i: True), ("20W MA alatt", lambda i: C0[i] < ma[i]), ("20W MA fölött", lambda i: C0[i] >= ma[i])):
        print(f"  {lab:14s}{f([r for i, r, _ in out if z(i)])}\n     kontroll   {f([tr(H, L, C, i, C[i] - m * abs(C[i])) for i in K if z(i)])}")
