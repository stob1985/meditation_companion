#!/usr/bin/env python3
"""Smart-money pillanatkép hozzáfűzése a data/hl_smart.csv-hez (+ BTC ár). Validáláshoz gyűjt."""
import csv, os, sys, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine.hlwhales import snapshot
s = snapshot()
s["btc_px"] = float(requests.get("https://www.okx.com/api/v5/market/ticker", params={"instId": "BTC-USDT-SWAP"},
                                 timeout=15).json()["data"][0]["last"])
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "hl_smart.csv")
new = not os.path.exists(p)
with open(p, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(s.keys()))
    if new:
        w.writeheader()
    w.writerow(s)
print(s)

# FlowX-napló (külön fájl): ETF 5 napos összeg, minden tőzsdés likvidációs sávok, valós likvidáció, kohorsz
try:
    import time
    from engine import flowx as fx
    e = fx.etf_btc(5); lb = fx.liq_bands(); lq = fx.liquidations_24h(); co = fx.cohort()
    row = {"ts": int(time.time()), "btc_px": lb["price"], "etf_5d": round(e["sum"]), "etf_last": round(e["last"][-1][1]),
           "liq_up2": round(lb[2][0]), "liq_dn2": round(lb[2][1]), "liq_up5": round(lb[5][0]), "liq_dn5": round(lb[5][1]),
           "liq_up8": round(lb[8][0]), "liq_dn8": round(lb[8][1]), "liq24_shorts": round(lq["shorts_liq"]),
           "liq24_longs": round(lq["longs_liq"]), "fx_exc_net": round(co["net"]), "fx_exc_nl": co["nl"], "fx_exc_ns": co["ns"]}
    p2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "flowx_log.csv")
    new2 = not os.path.exists(p2)
    with open(p2, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row.keys()))
        if new2:
            w.writeheader()
        w.writerow(row)
    print(row)
except Exception as ex:
    print("FlowX napló hiba:", ex)

# Teljes FlowX + saját pillanatkép (dec. 16-tól): data/snap/<nap>/<ÓÓPP>.json.gz + elemzés-szöveg,
# és a Binance 1H bálna/közepes/kisbefektetői áramlás hozzáfűzése a data/flowx_ohlc_binance_1h.csv-hez
try:
    import flowx_snap
    flowx_snap.main()
    # a naplózó rutin csak a hl_smart.csv-t commitolja → a pillanatképet itt commitoljuk (a rutin push-a viszi fel)
    import subprocess
    D = os.path.dirname(os.path.abspath(__file__))
    subprocess.run(["git", "add", "data/snap", "data/flowx_ohlc_binance_1h.csv", "data/flowx_log.csv"], cwd=D,
                   capture_output=True)
    r = subprocess.run(["git", "-c", "commit.gpgsign=false", "commit", "-q", "-m", "data: FlowX pillanatkép",
                        "--", "data/snap", "data/flowx_ohlc_binance_1h.csv", "data/flowx_log.csv"],
                       cwd=D, capture_output=True, text=True)
    print("pillanatkép commit:", (r.stdout + r.stderr).strip()[-200:] or "ok")
except Exception as ex:
    print("pillanatkép hiba:", ex)
