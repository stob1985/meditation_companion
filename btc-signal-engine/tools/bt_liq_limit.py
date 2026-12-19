"""WF4-teszt (dec. 19.): limit-belépő „egy kicsivel a likvidációs szint alá”.

Kérdés: ha a belépőt a legerősebb közeli likvidációs csomó elé/alá tesszük (limit), van-e éle?
A FlowX-hőtérképnek csak ~17 napos előzménye van, ezért a múltra a PROXY likviditás-térképet
használjuk (engine/liquidity.py: swing-pontokból vetített 10/25/50/100x likvidációs szintek,
csak a még le nem söpört „live” csomók). Ez NEM ugyanaz, mint a FlowX, csak a legjobb elérhető közelítés.

Szabályok (minden 4H záró után, OKX BTC-USDT-SWAP 4H):
  SHORT: a legerősebb (count) live csomó FENT, 1–6%-ra → limit short C × (1 − off), 6 db 4H-ig él.
         stop C + 1×ATR(4H) (a csomó mögött), T1 = 1R (fele zárás + BE), T2 = 2R, max 60 gyertya.
  LONG:  a legerősebb live csomó LENT, 1–6%-ra → limit long C × (1 − off) (a csomó ALÁ),
         stop C − 1×ATR(4H) − off×C, T1/T2 ugyanígy.
  Egyszerre oldalanként egy pozíció. Ha egy gyertyán belül stop és cél is lehetséges → stop (konzervatív).
Bontás: medve/bika (ár a 20 hetes MA alatt/fölött) és a 60 napos mélytől mért sáv (<0, 0–5, 5–12, >12%).

Futtatás: python3 tools/bt_liq_limit.py [--off 0.002]
"""
import os, sys, time, argparse
import numpy as np, pandas as pd, requests, yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from engine import liquidity as liq

CACHE = os.path.join(HERE, "data", "okx_4h_hist.csv")


def fetch():
    if os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < 6 * 3600:
        return pd.read_csv(CACHE, parse_dates=["t"])
    rows, after = [], None
    while True:
        p = {"instId": "BTC-USDT-SWAP", "bar": "4H", "limit": "100"}
        if after:
            p["after"] = after
        r = requests.get("https://www.okx.com/api/v5/market/history-candles", params=p, timeout=30).json()["data"]
        if not r:
            break
        rows += r
        after = r[-1][0]
        time.sleep(0.12)
    d = pd.DataFrame([[int(x[0]), *map(float, x[1:6])] for x in rows], columns="t open high low close volume".split())
    d = d.drop_duplicates("t").sort_values("t").reset_index(drop=True)
    d["t"] = pd.to_datetime(d.t, unit="ms")
    d.to_csv(CACHE, index=False)
    return d


def run(d, off, cfg, step=1):
    d = d.set_index("t")
    atr = (d.high - d.low).rolling(14).mean()
    ma20w = d.close.rolling(20 * 42).mean()
    low60 = d.low.rolling(60 * 6).min()
    H, L, C = d.high.values, d.low.values, d.close.values
    out, busy = [], {"short": -1, "long": -1}
    look = cfg["liquidity"]["history_bars"]
    for i in range(max(look, 20 * 42), len(d) - 2, step):
        px, a = C[i], atr.iloc[i]
        res = None
        for side in ("short", "long"):
            if busy[side] >= i:
                continue
            if res is None:
                res = liq.build(d.iloc[i - look + 1:i + 1], cfg)
            cl = res["live_above"] if side == "short" else res["live_below"]
            cl = [c for c in cl if 0.01 <= abs(c["price"] / px - 1) <= 0.06]
            if not cl:
                continue
            c = max(cl, key=lambda z: z["count"])["price"]
            if side == "short":
                E = c * (1 - off); S = c + a
                R = S - E
                fill = next((j for j in range(i + 1, min(i + 7, len(d))) if H[j] >= E), None)
            else:
                E = c * (1 - off); S = c - a - off * c
                R = E - S
                fill = next((j for j in range(i + 1, min(i + 7, len(d))) if L[j] <= E), None)
            if fill is None or R <= 0:
                continue
            t1 = E - R if side == "short" else E + R
            t2 = E - 2 * R if side == "short" else E + 2 * R
            got_t1, r_, end = False, None, min(fill + 60, len(d) - 1)
            for j in range(fill, end + 1):
                hi, lo = H[j], L[j]
                stop_hit = (hi >= (E if got_t1 else S)) if side == "short" else (lo <= (E if got_t1 else S))
                if j == fill:   # a belépő gyertyán csak a stopot nézzük (konzervatív)
                    if stop_hit:
                        r_ = -1.0; break
                    continue
                if stop_hit:
                    r_ = 0.5 if got_t1 else -1.0; break
                if not got_t1 and ((lo <= t1) if side == "short" else (hi >= t1)):
                    got_t1 = True
                if got_t1 and ((lo <= t2) if side == "short" else (hi >= t2)):
                    r_ = 1.5; break
            if r_ is None:   # időkorlát: piaci zárás
                mark = ((E - C[end]) if side == "short" else (C[end] - E)) / R
                r_ = 0.5 + 0.5 * max(mark, 0) if got_t1 else max(min(mark, 2), -1)
            busy[side] = j
            band = (px / low60.iloc[i] - 1) * 100
            out.append(dict(t=d.index[i], side=side, E=E, S=S, r=r_, bear=bool(px < ma20w.iloc[i]),
                            band="<0" if band < 0 else "0–5" if band < 5 else "5–12" if band < 12 else ">12"))
    return pd.DataFrame(out)


def report(t):
    if t.empty:
        print("nincs trade"); return
    print(f"időszak: {t.t.min():%Y-%m-%d} → {t.t.max():%Y-%m-%d}")
    for side in ("short", "long"):
        s = t[t.side == side]
        print(f"\n{side.upper()}: n={len(s)} · átlag {s.r.mean():+.2f}R · nyerő (≥+0,5R) {(s.r >= 0.5).mean() * 100:.0f}% · stop {(s.r <= -1).mean() * 100:.0f}%")
        for bear in (True, False):
            b = s[s.bear == bear]
            if len(b):
                print(f"  {'MEDVE' if bear else 'BIKA '}: n={len(b)} átlag {b.r.mean():+.2f}R · " +
                      " · ".join(f"{k}% n={len(g)} {g.r.mean():+.2f}R" for k, g in b.groupby("band")))
        last = s[s.t >= "2025-10-01"]
        print(f"  2025-10 óta: n={len(last)} átlag {last.r.mean():+.2f}R" if len(last) else "  2025-10 óta: nincs")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--off", type=float, default=0.002); ap.add_argument("--step", type=int, default=1)
    a = ap.parse_args()
    cfg = yaml.safe_load(open(os.path.join(HERE, "config.yaml")))
    d = fetch()
    print(f"OKX 4H: {len(d)} gyertya, {d.t.min():%Y-%m-%d} → {d.t.max():%Y-%m-%d} · off={a.off * 100:.1f}%")
    t = run(d, a.off, cfg, a.step)
    report(t)
