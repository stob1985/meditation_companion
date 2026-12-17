"""Élő szintfigyelő (WF3). Percenként fut, és az ELSŐ eseménynél kilép (kimenet: egy sor + a watch.py riasztás szövege).

Események:
  --mode sweep : 1m csúcs > Hh × 1,001, ahol Hh = a lezárt 1H gyertyák [-54:-6] csúcsa (ugyanaz, mint az S10 a watch.py-ban)
  mindkét módban: minden óra :01 után `watch.py --no-notify`; ha RIASZTÁS → kilép a teljes szöveggel
  --invalid-4h-above X : lezárt 4H záró X fölött (a --since időpont után) → érvénytelenítés, kilép
  --invalid-4h-below X : ugyanez lefelé (long-forgatókönyvhöz)

Példa: python3 tools/level_watch.py --mode sweep --invalid-4h-above 46150 --since "2026-12-17 08:00"
Csak olvas, Telegramot NEM küld.
"""
import argparse, datetime as dt, os, subprocess, sys, time
import pandas as pd, requests

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["sweep", "close"], default="sweep")
ap.add_argument("--invalid-4h-above", type=float)
ap.add_argument("--invalid-4h-below", type=float)
ap.add_argument("--since", default=None, help="UTC; csak ennél későbbi 4H gyertya érvénytelenít")
ap.add_argument("--inst", default="BTC-USDT-SWAP")
a = ap.parse_args()
since = pd.Timestamp(a.since) if a.since else pd.Timestamp(dt.datetime.utcnow()).floor("4h")


def candles(bar, n):
    d = requests.get("https://www.okx.com/api/v5/market/candles",
                     params=dict(instId=a.inst, bar=bar, limit=n), timeout=15).json()["data"]
    return pd.DataFrame([[pd.to_datetime(int(r[0]), unit="ms")] + [float(x) for x in r[1:5]] + [r[-1]] for r in d],
                        columns=["t", "o", "h", "l", "c", "cf"]).iloc[::-1].reset_index(drop=True)


last_hour = None
print(f"indul: mód={a.mode} · érvénytelenítés 4H > {a.invalid_4h_above} / < {a.invalid_4h_below} · since {since} UTC", flush=True)
while True:
    try:
        h = candles("1H", 100); cl = h[h.cf == "1"].reset_index(drop=True); Hh = cl.h.iloc[-54:-6].max()
        m = candles("1m", 3); hi = m.h.max(); px = m.c.iloc[-1]; now = dt.datetime.utcnow()
        if a.mode == "sweep" and hi > Hh * 1.001:
            print(f"{now:%H:%M} UTC SÖPRÉS: 1m csúcs {hi:.0f} > 2 napos csúcs {Hh:.0f} (+0,1% = {Hh*1.001:.0f}) · ár {px:.0f}", flush=True)
            sys.exit(0)
        c4 = candles("4H", 3); c4 = c4[(c4.cf == "1") & (c4.t > since)]
        if len(c4):
            lc = c4.c.iloc[-1]
            if a.invalid_4h_above and lc > a.invalid_4h_above:
                print(f"{now:%H:%M} UTC ÉRVÉNYTELEN: 4H záró {lc:.0f} > {a.invalid_4h_above:.0f}", flush=True); sys.exit(0)
            if a.invalid_4h_below and lc < a.invalid_4h_below:
                print(f"{now:%H:%M} UTC ÉRVÉNYTELEN: 4H záró {lc:.0f} < {a.invalid_4h_below:.0f}", flush=True); sys.exit(0)
        if now.minute >= 1 and now.hour != last_hour:
            last_hour = now.hour
            r = subprocess.run([sys.executable, "watch.py", "--no-notify"], cwd=W, capture_output=True, text=True, timeout=240)
            first = r.stdout.strip().splitlines()[0] if r.stdout.strip() else "?"
            print(f"{now:%H:%M} UTC watch: {first} · ár {px:.0f} · Hh {Hh:.0f}", flush=True)
            if "RIASZTÁS" in first and "NINCS" not in first:
                print(r.stdout[:4000], flush=True); sys.exit(0)
    except SystemExit:
        raise
    except Exception as e:
        print("hiba", e, flush=True)
    time.sleep(30)
