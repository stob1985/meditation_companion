"""WF4-teszt (dec. 19.): „limit short ~2,2%-kal a mostani ár fölött” (a felhasználó 48,1k-s ötlete) a mostanihoz HASONLÓ helyzetekben.

Analóg feltételek minden 4H záró után (OKX BTC-USDT-SWAP 4H, a data/okx_4h_hist.csv gyorsítótárból):
  - medve: ár a 20 hetes MA alatt; a 60 napos mélytől >12%-ra (a short-tiltósávon kívül)
  - 24 órás emelkedés ≥ +3% (most +4,9%)
  - [A változat] a 4H SMC-trend 24 órán belül CHoCH↑-ra fordult (mint most, dec. 19. 01h HU, 46 485)
Belépők, amiket összehasonlítunk:
  L  = limit short a záró × 1,022-n (48,1k / 47,07k), 6 db 4H-ig él; stop a belépő × 1,017 (≈ 48,9k: a 48,7k-s csúcs és a 48,5k-s csomó mögött)
  M  = azonnali short a zárón, ugyanakkora %-os stoppal (viszonyítás)
  Kezelés: T1 = 1R (fele zárás + BE), T2 = 2R, max 60 gyertya (10 nap); egy gyertyán belül stop+cél → stop.
Plusz: a következő 3 nap legnagyobb felfelé kitérése (eléri-e a +2,2%-ot, és utána a +4%-ot).
"""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = pd.read_csv(os.path.join(HERE, "data", "okx_4h_hist.csv"), parse_dates=["t"])
O, H, L_, C = d.open.values, d.high.values, d.low.values, d.close.values
ma = d.close.rolling(840).mean().values
low60 = d.low.rolling(360).min().values

# SMC-trend (ugyanaz a logika, mint az elemzes.py 4b-ben; swing L=3, a pivot csak L gyertya után ismert)
Ls = 3
trend = [None] * len(d); choch_up = np.zeros(len(d), bool)
ph = {i + Ls for i in range(Ls, len(d) - Ls) if H[i] == H[i - Ls:i + Ls + 1].max()}
pl = {i + Ls for i in range(Ls, len(d) - Ls) if L_[i] == L_[i - Ls:i + Ls + 1].min()}
lastH = lastL = tr = None
for i in range(len(d)):
    if i in ph: lastH = i - Ls
    if i in pl: lastL = i - Ls
    if lastH is not None and C[i] > H[lastH]:
        if tr == "down": choch_up[i] = True
        tr = "up"; lastH = None
    if lastL is not None and C[i] < L_[lastL]:
        tr = "down"; lastL = None
    trend[i] = tr


def trade(i, E, stop_pct, start):
    S = E * (1 + stop_pct); R = S - E; t1, t2 = E - R, E - 2 * R
    got = False; end = min(start + 60, len(d) - 1)
    for j in range(start, end + 1):
        if H[j] >= (E if got else S):
            return 0.5 if got else -1.0
        if j == start and not got:
            # a belépő gyertyán a célt nem számoljuk (konzervatív)
            continue
        if not got and L_[j] <= t1: got = True
        if got and L_[j] <= t2: return 1.5
    mark = (E - C[end]) / R
    return 0.5 + 0.5 * max(mark, 0) if got else max(min(mark, 2), -1)


def run(need_choch, gap=0.022, stop_pct=0.017):
    rows, nxt = [], 0
    for i in range(840, len(d) - 20):
        if i < nxt: continue
        if not (C[i] < ma[i] and C[i] / low60[i] - 1 > 0.12 and C[i] / C[i - 6] - 1 >= 0.03): continue
        if need_choch and not choch_up[max(0, i - 5):i + 1].any(): continue
        E = C[i] * (1 + gap)
        fill = next((j for j in range(i + 1, i + 7) if H[j] >= E), None)
        mfe3 = H[i + 1:i + 19].max() / C[i] - 1
        rL = trade(i, E, stop_pct, fill) if fill is not None else None
        rM = trade(i, C[i], stop_pct, i + 1)
        rows.append(dict(t=d.t[i], px=C[i], fill=fill is not None, rL=rL, rM=rM, mfe3=mfe3))
        nxt = i + 6
    return pd.DataFrame(rows)


GAP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.022
STOP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.017
print(f'limit-távolság: +{GAP * 100:.1f}%')
for nc in (True, False):
    t = run(nc, gap=GAP, stop_pct=STOP)
    print(f"\n=== {'A: + CHoCH↑ 24 órán belül' if nc else 'B: CHoCH-feltétel nélkül'} · medve, >12%, 24h ≥ +3% · n={len(t)} helyzet ({t.t.min():%Y-%m} → {t.t.max():%Y-%m}) ===")
    if t.empty: continue
    f = t[t.fill]
    print(f"  a +{GAP * 100:.1f}%-os limit teljesült: {len(f)}/{len(t)} ({len(f) / len(t) * 100:.0f}%)")
    if len(f):
        print(f"  LIMIT SHORT (+{GAP * 100:.1f}%, stop +{STOP * 100:.1f}%): átlag {f.rL.mean():+.2f}R · stop {(f.rL <= -1).mean() * 100:.0f}% · T1 elérve {(f.rL >= 0.5).mean() * 100:.0f}% · T2 {(f.rL >= 1.5).mean() * 100:.0f}%")
    print(f"  AZONNALI SHORT (viszonyítás): átlag {t.rM.mean():+.2f}R · stop {(t.rM <= -1).mean() * 100:.0f}%")
    print(f"  3 napos max. felfelé kitérés: medián {t.mfe3.median() * 100:+.1f}% · ≥+2,2%: {(t.mfe3 >= 0.022).mean() * 100:.0f}% · ≥+4%: {(t.mfe3 >= 0.04).mean() * 100:.0f}%")
    for _, r in t.tail(8).iterrows():
        print(f"    {r.t:%Y-%m-%d %H}h  ár {r.px:,.0f}  limit {'teljesült → ' + format(r.rL, '+.1f') + 'R' if r.fill else 'nem teljesült'}  · azonnali {r.rM:+.1f}R")
