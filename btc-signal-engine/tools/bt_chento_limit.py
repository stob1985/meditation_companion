"""WF4 (dec. 23.): Chento képe – limit short 50 652, stop 51 702 (+2,07%), cél 43 381 (6,9R). Analóg, előre rögzített definíció:
nagy kilövés: az ár a 48 órás mélytől >= +8%; amikor a csúcstól már >= 4%-ot visszaesett (mint most: 49 578 -> 47,1k), limit short a csúcs x 1,0217-en, 5 napig él.
Kezelés: A) 1R fele + BE, 2R · B) fix 6,9R, max 14 nap. Költség 0,1%. A belépő gyertyán csak a stopot nézzük. python3 tools/bt_chento_limit.py <okx1h_full.csv>"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]); H, L, C = d.h.values, d.l.values, d.c.values; n = len(d); ma = d.c.rolling(3360).mean().values
lo48 = d.l.rolling(48).min().values
def ex(f, E, S, far):
    R = S-E; k = .001*E/R; got = False; end = f+(336 if far else 72)
    if end >= n: return None
    for j in range(f, end+1):
        if H[j] >= (E if got else S): return (.5 if got else -1)-k
        if j == f: continue
        if far:
            if L[j] <= E-6.9*R: return 6.9-k
        else:
            if L[j] <= E-R: got = True
            if L[j] <= E-2*R: return 1.5-k
    m = (E-C[end])/R; return (.5+.5*max(m, 0) if got else m)-k
r, i, tot = [], 3360, 0
while i < n-400:
    if H[i]/lo48[i] < 1.08: i += 1; continue
    pk = i; j = i+1
    while j < min(i+72, n-400) and L[j] > H[pk]*.96:
        if H[j] > H[pk]: pk = j
        j += 1
    if L[j] > H[pk]*.96: i = j; continue
    tot += 1; E = H[pk]*1.0217; f = next((k for k in range(j+1, j+121) if H[k] >= E), None)
    r.append((d.t[j], C[j] < ma[j], f is not None, *( (ex(f, E, E*1.0207, 0), ex(f, E, E*1.0207, 1)) if f else (None, None)))); i = (f or j)+72
r = pd.DataFrame(r, columns="t bear fill a b".split())
g = lambda x: f"n={len(x)} {x.mean():+.2f}R ±{x.std()/max(len(x),1)**.5:.2f} stop {(x<=-1).mean()*100:.0f}%"
for nm, q in (("mind", r), ("20W MA alatt", r[r.bear]), ("fölött", r[~r.bear])):
    z = q[q.fill]; print(nm, f"helyzet {len(q)}, teljesült {len(z)} ({len(z)/max(len(q),1)*100:.0f}%) · A) {g(z.a.dropna())} · B) {g(z.b.dropna())}, 6,9R elérve {(z.b>6).sum()}")
