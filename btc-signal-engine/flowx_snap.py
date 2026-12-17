#!/usr/bin/env python3
"""Teljes FlowX + saját pillanatkép mentése (minden szám, amit Chento és mi nézünk).

Ment:
  data/snap/ÉÉÉÉ-HH-NN/ÓÓPP.json.gz  – az összes FlowX nyilvános végpont nyers válasza
                                        (+ pénzáramlás a felületről, ha a Playwright elérhető)
  data/snap/ÉÉÉÉ-HH-NN/ÓÓPP_elemzes.txt.gz – az elemzes.py teljes szöveges kimenete
  data/flowx_ohlc_binance_1h.csv      – Binance 1H: vétel/eladás (spot/perp), CVD, likvidáció,
                                        bálna/közepes/kisbefektetői vétel-eladás (hozzáfűzés)
Bejelentkezés nélkül, csak nyilvános végpontok. Futtatás: python3 flowx_snap.py [--no-elemzes]
"""
import gzip, json, os, subprocess, sys, time, urllib.parse as up
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine import flowx as fx  # noqa: E402

EP = {
    "snapshot": "/api/market-data/snapshot",
    "header": "/api/market-data/header?exchange=average&symbol=BTCUSDT",
    "liq_heatmap": "/api/liq-heatmap/BTCUSDT?format=compact&range=1h&resolution=900s",
    "liq_market_24h": "/api/liquidations/market?interval=86400",
    "liq_exchange_24h": "/api/liquidations/exchange?symbol=BTCUSDT&interval=86400",
    "liq_events": "/api/liquidations/events",
    "liq_series": "/api/liquidations/series",
    "etf": "/api/etf-flows?asset=all",
    "hl_exceptional": "/api/hyperliquid/cohorts/pnl-exceptional/positioning",
    "hl_market": "/api/hyperliquid/market-positioning",
    "ohlc_binance_1h": "/api/ohlc?symbol=BTCUSDT&interval=3600&exchange=Binance&limit=48&marketType=perp",
    "ohlc_binance_4h": "/api/ohlc?symbol=BTCUSDT&interval=14400&exchange=Binance&limit=60&marketType=perp",
    "ohlc_avg_1d": "/api/ohlc?symbol=BTCUSDT&interval=86400&exchange=average&limit=60&marketType=perp",
    "funding_snapshots": "/api/funding/snapshots?symbol=BTCUSDT",
    "funding_history_1w": "/api/funding/history?symbol=BTCUSDT&range=1w",
    "venue_volumes": "/api/market-data/venue-volumes?symbol=BTCUSDT",
    "book_binance": "/api/proxy?url=" + up.quote("https://fapi.binance.com/fapi/v1/depth?symbol=BTCUSDT&limit=1000", safe=""),
}


def slim(k, v):
    """A túl nagy válaszokból csak a BTC-s / utolsó részt tartjuk meg."""
    if k == "liq_heatmap" and isinstance(v, dict) and v.get("frames"):
        v = dict(v, frames=v["frames"][-1:])
    if k == "etf" and isinstance(v, dict):
        for a in v.get("assets", []):
            a["records"] = a.get("records", [])[-30:]
    if k == "snapshot" and isinstance(v, dict):
        v = dict(v, rows=[r for r in v.get("rows", []) if r.get("symbol") in ("BTCUSDT", "ETHUSDT", "SOLUSDT")])
    if k == "liq_events" and isinstance(v, dict):
        v = dict(v, events=[e for e in v.get("events", []) if e.get("s") == "BTCUSD"])
    if k.startswith("ohlc") and isinstance(v, list):
        v = [{kk: vv for kk, vv in r.items() if kk != "exchangePrices"} for r in v]
    if k == "hl_market" and isinstance(v, dict):
        v = dict(v, assets=[a for a in v.get("assets", []) if a.get("coin") in ("BTC", "ETH")])
    if k == "hl_exceptional" and isinstance(v, dict):
        v = dict(v, assets=[a for a in v.get("assets", []) if a.get("coin") in ("BTC", "ETH")])
    return v


def append_ohlc(rows):
    import pandas as pd
    p = os.path.join(HERE, "data", "flowx_ohlc_binance_1h.csv")
    new = pd.DataFrame(rows)
    if os.path.exists(p):
        old = pd.read_csv(p)
        new = pd.concat([old, new[old.columns.intersection(new.columns)]])
    # az utolsó (még futó) óra is bekerül; a következő mentés felülírja a véglegessel
    new.drop_duplicates("time", keep="last").sort_values("time").to_csv(p, index=False)


def main():
    now = datetime.now(timezone.utc)
    out = {"ts": int(time.time()), "utc": now.strftime("%Y-%m-%d %H:%M"), "errors": {}}
    for k, path in EP.items():
        try:
            out[k] = slim(k, fx._j(path, 60))
        except Exception as e:
            out["errors"][k] = str(e)[:200]
    # Binance orderbook-hőtérkép (utolsó 5 perces oszlop) és a likvidációs hőtérkép 24 órás eleje (változáshoz)
    try:
        ob = fx._j(f"/api/market-intel/orderbook-heatmap?symbol=BTCUSDT&interval=300&limit=1&end={int(time.time())}&format=columnar", 60)
        out["orderbook_heatmap"] = {k: ob.get(k) for k in ("intensityScaleUsd", "columns", "columnsData")}
    except Exception as e:
        out["errors"]["orderbook_heatmap"] = str(e)[:200]
    try:
        h24 = fx._j("/api/liq-heatmap/BTCUSDT?format=compact&range=24h&resolution=900s", 90)
        out["liq_heatmap_24h_first"] = dict(h24, frames=h24["frames"][:1])
    except Exception as e:
        out["errors"]["liq_heatmap_24h_first"] = str(e)[:200]
    # pénzáramlás (bálna / közepes / kisbefektető) a FlowX felületéről – 24h és 4h
    try:
        r = subprocess.run(["node", os.path.join(HERE, "tools", "flowx_moneyflow.js")],
                           capture_output=True, text=True, timeout=150)
        out["moneyflow_ui"] = r.stdout.strip()[-4000:]
    except Exception as e:
        out["errors"]["moneyflow_ui"] = str(e)[:200]
    d = os.path.join(HERE, "data", "snap", now.strftime("%Y-%m-%d"))
    os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, now.strftime("%H%M") + ".json.gz")
    with gzip.open(fn, "wt") as f:
        json.dump(out, f, separators=(",", ":"))
    if isinstance(out.get("ohlc_binance_1h"), list):
        try:
            append_ohlc(out["ohlc_binance_1h"])
        except Exception as e:
            print("ohlc-hozzáfűzés hiba:", e)
    if "--no-elemzes" not in sys.argv:
        try:
            r = subprocess.run([sys.executable, os.path.join(HERE, "elemzes.py")], capture_output=True, text=True, timeout=600, cwd=HERE)
            with gzip.open(fn.replace(".json.gz", "_elemzes.txt.gz"), "wt") as f:
                f.write(r.stdout + ("\n--- stderr ---\n" + r.stderr[-3000:] if r.stderr else ""))
        except Exception as e:
            print("elemzes hiba:", e)
    print(f"mentve: {os.path.relpath(fn, HERE)} ({os.path.getsize(fn) // 1024} kB) · hibák: {out['errors'] or 'nincs'}")


if __name__ == "__main__":
    main()
