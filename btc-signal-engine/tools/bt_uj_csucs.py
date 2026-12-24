"""WF4 (dec. 24.): új N napos csúcs megütése napon belül, medvében (ár a 20W MA alatt) – merre megy onnan? Előre rögzített, irányfüggetlen teszt.
Esemény: 1H gyertya csúcsa > az előző 7 nap csúcsa, és ez 24 órája az első; belépés a gyertya záróján. Alszűrő: 24h emelkedés >= 5%.
Mérés: hozam 24/72h, és mi jön előbb: +3% vagy -3% (72h-n belül). Alapráta: minden 24. medve-óra. python3 tools/bt_uj_csucs.py <okx1h_full.csv>"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], parse_dates=["t"]).set_index("t"); H, L, C = d.h.values, d.l.values, d.c.values
ma = d.c.rolling(3360).mean().values; hh = d.h.rolling(168).max().shift(1).values; bear = C < ma; up24 = np.r_[np.full(24, np.nan), C[24:]/C[:-24]-1]
ev, last = [], -99
for i in range(3400, len(C)-72):
    if H[i] > hh[i]:
        if i-last >= 24 and bear[i]: ev.append(i)
        last = i
ev = np.array(ev); base = np.array([i for i in range(3400, len(C)-72, 24) if bear[i]])
def st(ix, nm):
    r24, r72 = (C[ix+24]/C[ix]-1)*100, (C[ix+72]/C[ix]-1)*100; u = dn = 0
    for i in ix:
        a, b = H[i+1:i+73] >= C[i]*1.03, L[i+1:i+73] <= C[i]*.97; x, y = (a.argmax() if a.any() else 999), (b.argmax() if b.any() else 999)
        u += x < y; dn += y <= x and y < 999
    print(f"{nm}: n={len(ix)} · 24h {r24.mean():+.2f}% (fel {(r24>0).mean()*100:.0f}%) · 72h {r72.mean():+.2f}% (fel {(r72>0).mean()*100:.0f}%) · +3% előbb {u/len(ix)*100:.0f}% / −3% előbb {dn/len(ix)*100:.0f}%")
st(ev, "új 7 napos csúcs"); st(ev[C[ev] > hh[ev]], "  záró a csúcs FÖLÖTT"); st(ev[C[ev] <= hh[ev]], "  záró a csúcs ALATT")
z = ev[up24[ev] >= .05]; st(z, "  24h >= +5%"); h = d.index[ev] >= "2025-10"; st(ev[h], "  2025-10 óta"); st(base, "alapráta")
