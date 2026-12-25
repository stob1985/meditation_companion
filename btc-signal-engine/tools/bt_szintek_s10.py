"""WF4 (dec. 25., a felhasználó kérése: „FlowX-adatok + korábbi mérések, a szinteket újra mérve”).
A FlowX mondja meg, HOL vannak a csomók; ez azt méri, milyen eséllyel éri el az ár az adott TÁVOLSÁGOT egy S10-jel után.
Előre rögzített definíció: élő S10 (mint bt_audit.py), medve = ár < 20 hetes MA, > 12% a 60n mély fölött, 72 óra, 0,1% költség.
1) esély: x%-kal lejjebb elérve a stop (söprés csúcsa + 1 ATR) előtt; kontroll: minden 6. óra ugyanabban a sávban, azonos medián stoppal
2) stop-változatok: csúcs + 0,5 / 1 / 2 / 3 ATR, T1 1R (fele + BE), T2 2R
3) long-limit x%-kal a jel ára alatt, stop 3%, T1 1R (fele + BE), T2 2R; kontroll ugyanaz minden 6. órából
python3 tools/bt_szintek_s10.py <okx1h_full.csv> <lefelé távolságok %-ban, vesszővel>
"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]); X = [float(x) for x in sys.argv[2].split(",")]
H, L, C = d.h.values, d.l.values, d.c.values; n = len(C); W = 72
ma = d.c.rolling(3360).mean().values; low = d.l.rolling(1440).min().shift(1).values
atr = (d.h - d.l).rolling(14).mean().values
hh = d.h.rolling(48).max().shift(6).values; w6 = d.h.rolling(6).max().values
s10 = (w6 > hh * 1.001) & (C < hh) & (np.r_[np.nan, C[:-1]] >= hh * .998)
ok = (C < ma) & (C / low > 1.12)
sig, busy = [], -1
for i in range(3360, n - W):
    if s10[i] and not s10[i - 1] and ok[i] and i > busy: sig.append(i); busy = i + 24
ctl = [i for i in range(3360, n - W, 6) if ok[i]]
def trade(i, E, S, end):
    s = np.sign(E - S); R = abs(E - S); k = .001 * E / R; got = False
    for j in range(i + 1, end + 1):
        adv, fav = (L[j], H[j]) if s > 0 else (H[j], L[j])
        if s * (adv - (E if got else S)) <= 0: return (.5 if got else -1) - k
        if s * (fav - E) >= R: got = True
        if s * (fav - E) >= 2 * R: return 1.5 - k
    m = s * (C[end] - E) / R
    return (.5 + .5 * max(m, 0) if got else m) - k
def f(x):
    x = np.array(x); h = len(x) // 2
    return f"n={len(x)} {x.mean():+.2f}R ±{x.std(ddof=1)/len(x)**.5:.2f}, stop {(x<=-1).mean()*100:.0f}%, félidők {x[:h].mean():+.2f}/{x[h:].mean():+.2f}" if len(x) > 3 else f"n={len(x)}"
def reach(I, stop):
    out = []
    for x in X:
        c = 0
        for i in I:
            S = stop(i)
            for j in range(i + 1, i + W + 1):
                if H[j] >= S: break
                if L[j] <= C[i] * (1 - x / 100): c += 1; break
        out.append(f"-{x}%: {c/len(I)*100:.0f}%")
    return " · ".join(out)
sd = np.median([(w6[i] + atr[i]) / C[i] - 1 for i in sig])
print(f"{d.t.iloc[0]:%Y-%m-%d} -> {d.t.iloc[-1]:%Y-%m-%d} · S10-jelek: {len(sig)} · kontroll-órák: {len(ctl)} (átfedő) · medián stoptáv {sd*100:.2f}%")
print("1) elérés a stop előtt, 72 óra  S10:   ", reach(sig, lambda i: w6[i] + atr[i]))
print("                                kontroll:", reach(ctl, lambda i: C[i] * (1 + sd)))
st = np.mean([(H[i+1:i+W+1] >= w6[i] + atr[i]).any() for i in sig]); print(f"   a stopot 72 órán belül bármikor eléri: {st*100:.0f}%")
print("2) short, stop-változatok (T1 1R fele + BE, T2 2R)")
for a in (.5, 1, 2, 3): print(f"   csúcs + {a} ATR: {f([trade(i, C[i], w6[i] + a*atr[i], i + W) for i in sig])}")
print("3) long-limit a jel ára alatt, stop 3%")
for x in X:
    res = []
    for I in (sig, ctl):
        r = []
        for i in I:
            E = C[i] * (1 - x / 100); k = next((j for j in range(i + 1, i + W + 1) if L[j] <= E), None)
            if k is None or k + W >= n: continue
            r.append(-1 - .001 / .03 if L[k] <= E * .97 else trade(k, E, E * .97, k + W))
        res.append(f(r))
    print(f"   -{x}%: S10 után {res[0]}  |  kontroll {res[1]}")
