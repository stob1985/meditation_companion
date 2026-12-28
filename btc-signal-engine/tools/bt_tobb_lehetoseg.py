"""WF4 (dec. 28., a felhasználó: „mit kéne javítani, hogy ne hagyjunk ki ennyi lehetőséget”). Az eredmény ELŐTT rögzített definíciók:
A) az élő S10 változtatás nélkül más nagy OKX-perpeken (ETH SOL XRP DOGE BNB ADA LTC LINK), mindegyik a SAJÁT 20 hetes MA-jával és 60 napos mélyével (>12%).
B) limit short pont a 2 napos csúcson (Hh = az előző 48 lezárt 1H csúcsa), záró nélkül; két stop: +2 ATR(1H) és +2%. Ha a belépő gyertyája a stopot is eléri: veszteség;
   a belépő gyertyáján cél nem számít. A regime-feltétel a belépő ELŐTTI záróból.
Kezelés: T1 1R (fele + BE), T2 2R, 72 óra, 0,1% költség, 24 óra szünet. Kontroll: short minden 6. órában ugyanabban a sávban, azonos medián stoppal (átfedő).
t* = heti bontású (egy héten belüli jeleket egynek vett) t-érték, mert az érmék együtt mozognak.
python3 tools/bt_tobb_lehetoseg.py <mappa>   (okx1h_full.csv + ETH.csv … ; letöltés: tools/fetch1h.py <mappa> [ÉRME])
"""
import sys, os, numpy as np, pandas as pd
COINS = "BTC ETH SOL XRP DOGE BNB ADA LTC LINK".split(); W = 72
def load(c):
    d = pd.read_csv(f"{sys.argv[1]}/{'okx1h_full' if c == 'BTC' else c}.csv", parse_dates=["t"]); return d
def trade(H, L, C, i, E, S, bar0):
    R = S - E; k = .001 * E / R; got = False
    if bar0 and H[i] >= S: return -1 - k
    for j in range(i + 1, i + W + 1):
        if H[j] >= (E if got else S): return (.5 if got else -1) - k
        if E - L[j] >= R: got = True
        if E - L[j] >= 2 * R: return 1.5 - k
    m = (E - C[i + W]) / R
    return (.5 + .5 * max(m, 0) if got else m) - k
def run(d):
    H, L, C = d.h.values, d.l.values, d.c.values; n = len(C); T = d.t.values
    ma = d.c.rolling(3360).mean().values; low = d.l.rolling(1440).min().shift(1).values; atr = (d.h - d.l).rolling(14).mean().values
    ok = (C < ma) & (C / low > 1.12); hh = d.h.rolling(48).max().shift(6).values; w6 = d.h.rolling(6).max().values
    s = (w6 > hh * 1.001) & (C < hh) & (np.r_[np.nan, C[:-1]] >= hh * .998)
    a, busy, st = [], -1, []
    for i in range(3360, n - W):
        if s[i] and not s[i - 1] and ok[i] and i > busy:
            busy = i + 24; S = w6[i] + atr[i]; st.append(S / C[i] - 1); a.append((T[i], trade(H, L, C, i, C[i], S, False)))
    h48 = d.h.rolling(48).max().shift(1).values; b1, b2, busy = [], [], -1
    for i in range(3361, n - W):
        if ok[i - 1] and i > busy and H[i] > h48[i] and d.o.values[i] < h48[i]:
            busy = i + 24; E = h48[i]
            b1.append((T[i], trade(H, L, C, i, E, E + 2 * atr[i - 1], True))); b2.append((T[i], trade(H, L, C, i, E, E * 1.02, True)))
    m = np.median(st) if st else .02
    k = [(T[i], trade(H, L, C, i, C[i], C[i] * (1 + m), False)) for i in range(3360, n - W, 6) if ok[i]]
    return a, b1, b2, k
def f(r):
    if len(r) < 4: return f"n={len(r)}"
    x = pd.Series([v for _, v in r], index=pd.to_datetime([t for t, _ in r])).sort_index(); h = len(x) // 2
    w = x.groupby(x.index.to_period("W")).mean(); t = w.mean() / (w.std(ddof=1) / len(w) ** .5) if len(w) > 2 else float("nan")
    return f"n={len(x):4d} {x.mean():+.3f}R t* {t:+.1f} stop {(x <= -1).mean()*100:.0f}% félidők {x.iloc[:h].mean():+.2f}/{x.iloc[h:].mean():+.2f} 2025-10 óta n={len(x['2025-10':])} {x['2025-10':].mean():+.2f}"
R = {}
for c in COINS:
    if not os.path.exists(f"{sys.argv[1]}/{'okx1h_full' if c == 'BTC' else c}.csv"): print(c, "nincs adat"); continue
    d = load(c); R[c] = run(d); print(f"\n{c} {d.t.iloc[0]:%Y-%m-%d} -> {d.t.iloc[-1]:%Y-%m-%d}")
    for nev, r in zip(("A S10     ", "B +2 ATR  ", "B +2%     ", "kontroll  "), R[c]): print("  ", nev, f(r))
print("\nÖSSZES, BTC nélkül")
for j, nev in enumerate(("A S10     ", "B +2 ATR  ", "B +2%     ", "kontroll  ")): print("  ", nev, f([x for c in R if c != "BTC" for x in R[c][j]]))
