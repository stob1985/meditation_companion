"""WF4 (dec. 28., a felhasználó: „Pedig esett az ár”): dec. 27-én az S10 5–7 $ híján nem jelzett (előző záró 50 178 / 50 176 a kellő 50 183 helyett).
Kérdés: jobb-e lazább „előző záró” feltétellel? Előre rögzített 3 változat: 0,998 (élő) / 0,996 / nincs feltétel. Minden más az élő S10 (mint bt_szintek_s10.py):
stop = söprés csúcsa + ATR(1H), T1 1R (fele + BE), T2 2R, 72 óra, 0,1% költség, medve (ár < 20 hetes MA), > 12% a 60n mély fölött, 24 óra szünet.
A „többlet” = azok a jelek, amelyeket csak a lazább szabály ad (nincs élő jel ±24 órán belül). Kontroll: minden 6. óra, azonos medián stoppal.
python3 tools/bt_s10_elozo_zaro.py <okx1h_full.csv>
"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]); H, L, C = d.h.values, d.l.values, d.c.values; n = len(C); W = 72
ma = d.c.rolling(3360).mean().values; low = d.l.rolling(1440).min().shift(1).values
atr = (d.h - d.l).rolling(14).mean().values
hh = d.h.rolling(48).max().shift(6).values; w6 = d.h.rolling(6).max().values
ok = (C < ma) & (C / low > 1.12)
def sigs(tol):
    s = (w6 > hh * 1.001) & (C < hh) & (np.r_[np.nan, C[:-1]] >= hh * tol)
    out, busy = [], -1
    for i in range(3360, n - W):
        if s[i] and not s[i - 1] and ok[i] and i > busy: out.append(i); busy = i + 24
    return out
def trade(i, S):
    E = C[i]; R = S - E; k = .001 * E / R; got = False
    for j in range(i + 1, i + W + 1):
        if H[j] >= (E if got else S): return (.5 if got else -1) - k
        if E - L[j] >= R: got = True
        if E - L[j] >= 2 * R: return 1.5 - k
    m = (E - C[i + W]) / R
    return (.5 + .5 * max(m, 0) if got else m) - k
def f(x):
    x = np.array(x); h = len(x) // 2
    if len(x) < 4: return f"n={len(x)}"
    se = x.std(ddof=1) / len(x) ** .5
    return f"n={len(x)} {x.mean():+.3f}R (t {x.mean()/se:+.1f}) · stop {(x<=-1).mean()*100:.0f}% · félidők {x[:h].mean():+.2f}/{x[h:].mean():+.2f}"
live = sigs(.998); r = lambda I: [trade(i, w6[i] + atr[i]) for i in I]
print(f"{d.t.iloc[0]:%Y-%m-%d} -> {d.t.iloc[-1]:%Y-%m-%d}")
print("élő 0,998:     ", f(r(live)))
for nev, tol in (("0,996", .996), ("nincs feltétel", 0)):
    v = sigs(tol); extra = [i for i in v if min(abs(i - j) for j in live) > 24]
    print(f"{nev:15s}", f(r(v)), "\n   csak a többlet:", f(r(extra)))
sd = np.median([(w6[i] + atr[i]) / C[i] - 1 for i in live])
print("kontroll:      ", f([trade(i, C[i] * (1 + sd)) for i in range(3360, n - W, 6) if ok[i]]), "(átfedő)")
