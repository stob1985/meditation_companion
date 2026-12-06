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
