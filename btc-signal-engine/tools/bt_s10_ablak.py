"""WF4 (dec. 23.): kellett volna short a dec. 22-i kilövés (45,4k -> 49,6k -> 47k) után?
A) S10 hosszabb ablakkal: a söpört 2 napos csúcs RÖGZÍTVE, visszazárás alá N órán belül (6/12/24/48).
B) Kilövés-fade: 6 óra alatt >= +X% ÉS új 2 napos csúcs, majd az első 1H záró az előző gyertya mélye alatt (12 órán belül).
Stop: az esemény csúcsa + ATR(1H,14); T1 1R (fele + BE), T2 2R, max 72 óra. Medve: ár < 20 hetes MA; 60n mélytől > 12%.
A belépő gyertya zárójától számolunk (nincs előretekintés). Költség nincs levonva. python3 tools/bt_s10_ablak.py <okx1h.csv>
"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]); H, L, C = d.h.values, d.l.values, d.c.values
n = len(d); atr = (d.h - d.l).rolling(14).mean().values
ma = d.c.rolling(3360).mean().values; low = d.l.rolling(1440).min().values
hh48 = d.h.rolling(48).max().shift(1).values
def out(i, S):
    E = C[i]; R = S - E; got = False
    if R <= 0: return None
    for j in range(i + 1, min(i + 73, n)):
        if H[j] >= (E if got else S): return .5 if got else -1.
        if not got and L[j] <= E - R: got = True
        if got and L[j] <= E - 2 * R: return 1.5
    if i + 72 >= n: return None
    m = (E - C[i + 72]) / R
    return .5 + .5 * max(m, 0) if got else max(min(m, 2), -1)
ok = lambda i: C[i] < ma[i] and C[i] / low[i] > 1.12
def rep(name, r):
    r = [(t, x) for t, x in r if x is not None]; x = np.array([v for _, v in r])
    if not len(x): return print(f"{name}: n=0")
    h = len(x) // 2
    print(f"{name}: n={len(x)} átlag {x.mean():+.2f}R (±{x.std()/len(x)**.5:.2f}) · stop {(x<=-1).mean()*100:.0f}% · félidők {x[:h].mean():+.2f}/{x[h:].mean():+.2f}")
print(f"{d.t.min():%Y-%m-%d} -> {d.t.max():%Y-%m-%d}")
for lo, hi in ((1, 6), (7, 12), (13, 24), (25, 48)):
    r = []; i = 3360
    while i < n - 1:
        if H[i] > hh48[i] * 1.001:
            lev = hh48[i]; k = next((j for j in range(i, min(i + 49, n)) if C[j] < lev), None)
            if k is None: i += 49; continue
            if lo <= k - i + 1 <= hi and ok(k): r.append((d.t[k], out(k, H[i:k+1].max() + atr[k])))
            i = k + 1
        else: i += 1
    rep(f"A) visszazárás a söprés után {lo}-{hi}. órában", r)
for X in (.03, .04, .05, .06):
    r = []; i = 3360
    while i < n - 1:
        if H[i] / C[i-6] - 1 >= X and H[i] > hh48[i]:
            k = next((j for j in range(i + 1, min(i + 13, n)) if C[j] < L[j-1]), None)
            if k and ok(k): r.append((d.t[k], out(k, H[i:k+1].max() + atr[k])))
            i = (k or i + 12) + 1
        else: i += 1
    rep(f"B) kilövés >= +{X*100:.0f}% / 6h, első záró az előző mély alatt", r)
