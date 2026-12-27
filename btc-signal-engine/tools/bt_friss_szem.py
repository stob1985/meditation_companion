"""WF4 (dec. 27., a felhasználó kérése: „ne ragaszkodj a korábbi beállításokhoz”). Előre rögzített definíció, OKX 1H, 0,1% költség.
A) ANALÓGIA: a mostani állapothoz legközelebbi 100 múltbeli óra (egymástól >= 72 óra), 6 jellemző z-értéke: 24h, 72h, 7n hozam,
   hely a 7 napos sávban, ATR24/ATR168, távolság a 20 hetes MA-tól. Kimenet: 24/72h hozam, +2,5% vagy -2,5% az első 72 órán belül; alapráta: minden 72. óra.
B) ÚJRAVÁLASZTÁS: 60 szabály (kitörés-long, letörés-short, csúcssöprés-short, mélysöprés-long x ablak 24/48/72/120/168 óra x stop 1/2/3 ATR24),
   T1 1R (fele + BE), T2 2R, 72 óra; regime-szűrő nincs. Negyedévente az előző 2 év legjobb átlagú szabálya (n >= 30) megy a következő negyedévre.
python3 tools/bt_friss_szem.py <okx1h_full.csv>
"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]); O, H, L, C = (d[k].values for k in "ohlc"); n = len(C); T = d.t
pc = np.r_[C[0], C[:-1]]; tr = np.maximum(H, pc) - np.minimum(L, pc)
atr = pd.Series(tr).rolling(24).mean().values; atr7 = pd.Series(tr).rolling(168).mean().values
ret = lambda k: pd.Series(C).pct_change(k).values
h7, l7 = d.h.rolling(168).max().values, d.l.rolling(168).min().values; ma = d.c.rolling(3360).mean().values
F = np.c_[ret(24), ret(72), ret(168), (C - l7) / (h7 - l7), atr / atr7, C / ma - 1]
print(f"{T.iloc[0]} -> {T.iloc[-1]} UTC, n={n}\nmost: 24h {F[-1,0]*100:+.1f}% 72h {F[-1,1]*100:+.1f}% 7n {F[-1,2]*100:+.1f}% hely a 7n sávban {F[-1,3]*100:.0f}% ATR24/168 {F[-1,4]:.2f} 20W MA {F[-1,5]*100:+.1f}%")
Z = (F - np.nanmean(F, 0)) / np.nanstd(F, 0); dist = np.sqrt(((Z - Z[-1]) ** 2).sum(1))
def out(i, x=.025):
    f = next((1 if H[j] >= C[i]*(1+x) and L[j] > C[i]*(1-x) else -1 if L[j] <= C[i]*(1-x) and H[j] < C[i]*(1+x) else 0
              for j in range(i+1, i+73) if H[j] >= C[i]*(1+x) or L[j] <= C[i]*(1-x)), None)
    return C[i+24]/C[i]-1, C[i+72]/C[i]-1, f
def show(name, I):
    r = [out(i) for i in I]; a, b = np.array([x[0] for x in r]), np.array([x[1] for x in r]); f = [x[2] for x in r]; m = len(r)
    print(f"  {name}: n={m} · 24h {a.mean()*100:+.2f}% (t {a.mean()/a.std(ddof=1)*m**.5:+.1f}, {np.mean(a>0)*100:.0f}% fel) · 72h {b.mean()*100:+.2f}% (t {b.mean()/b.std(ddof=1)*m**.5:+.1f}, {np.mean(b>0)*100:.0f}% fel) · előbb +2,5%: {f.count(1)/m*100:.0f}% / előbb -2,5%: {f.count(-1)/m*100:.0f}% / egyik sem: {f.count(None)/m*100:.0f}%")
def near(mask, k):
    P = []
    for i in np.argsort(np.where(mask, dist, np.inf)):
        if len(P) == k or not mask[i]: break
        if all(abs(i - p) >= 72 for p in P): P.append(i)
    return sorted(P)
ok = np.isfinite(dist) & (np.arange(n) < n - 73); print("A) ANALÓGIA")
P = near(ok, 100); show("100 leghasonlóbb", P); show("  ebből 1. fele", P[:50]); show("  ebből 2. fele", P[50:]); show("30 leghasonlóbb ", near(ok, 30))
show("alapráta", list(range(3360, n - 73, 72))); show("alapráta 20W MA alatt", [i for i in range(3360, n - 73, 72) if C[i] < ma[i]])
def trade(i, s, R):
    E = C[i]; k = .001 * E / R; got = False
    for j in range(i + 1, min(i + 73, n)):
        adv, fav = (L[j], H[j]) if s > 0 else (H[j], L[j])
        if s * (adv - E) <= (0 if got else -R): return (.5 if got else -1) - k
        if s * (fav - E) >= R: got = True
        if s * (fav - E) >= 2 * R: return 1.5 - k
    if i + 73 > n: return None
    m = s * (C[i + 72] - E) / R; return (.5 + .5 * max(m, 0) if got else m) - k
rules, lv = {}, {}
for N in (24, 48, 72, 120, 168):
    hh, ll = d.h.rolling(N).max().shift(1).values, d.l.rolling(N).min().shift(1).values
    for nm, s, sg in (("kitörés-long", 1, C > hh), ("letörés-short", -1, C < ll), ("csúcssöprés-short", -1, (H > hh) & (C < hh)), ("mélysöprés-long", 1, (L < ll) & (C > ll))):
        idx, b = [], -1
        for i in np.where(sg)[0]:
            if i >= 168 and i > b: idx.append(i); b = i + 24
        for a in (1, 2, 3):
            r = [(i, trade(i, s, a * atr[i])) for i in idx]; rules[nm, N, a] = pd.DataFrame([x for x in r if x[1] is not None], columns=["i", "r"]).assign(t=lambda q: T.values[q.i])
            lv[nm, N, a] = (d.h.iloc[-N:].max(), d.l.iloc[-N:].min(), idx[-1])
print("B) ÚJRAVÁLASZTÁS (60 szabály)")
alltab = pd.DataFrame({k: dict(n=len(v), R=v.r.mean(), t=v.r.mean()/v.r.std()*len(v)**.5) for k, v in rules.items()}).T
print(f"  teljes minta: pozitív {(alltab.R>0).sum()}/60 · t>2: {(alltab.t>2).sum()} · legjobb 5 (utólag, túlillesztett):\n" + alltab.sort_values("R").tail(5)[::-1].round(2).to_string())
print(alltab.groupby(level=0).R.agg(["mean", "min", "max"]).round(2).to_string())
def best(q):
    c = {k: v[(v.t >= q - pd.DateOffset(years=2)) & (v.t < q - pd.Timedelta(hours=73))].r for k, v in rules.items()}
    c = {k: (x.mean(), len(x)) for k, x in c.items() if len(x) >= 30}; k = max(c, key=lambda z: c[z][0]); return k, c[k]
oos = []; ran = []
for q in pd.date_range("2022-07-01", T.iloc[-1], freq="QS"):
    k, _ = best(q); e = q + pd.DateOffset(months=3); v = rules[k]; x = v[(v.t >= q) & (v.t < e)].r; oos += list(x)
    ran.append(f"{q:%y-%m} {k[0]} {k[1]}h/{k[2]}ATR n={len(x)} {x.mean() if len(x) else 0:+.2f}R")
x = np.array(oos); h = len(x)//2
print(f"  mintán kívül: n={len(x)} {x.mean():+.3f}R (t {x.mean()/x.std(ddof=1)*len(x)**.5:+.1f}) · félidők {x[:h].mean():+.2f}/{x[h:].mean():+.2f}\n   " + "\n   ".join(ran))
k, s = best(T.iloc[-1]); print("  MOST kiválasztott szabály:", k, f"2 éves R {s[0]:+.2f} n={s[1]} · sáv-csúcs {lv[k][0]} · sáv-mély {lv[k][1]} · utolsó jel {T.iloc[lv[k][2]]} UTC · ATR24 {atr[-1]:.0f}")
