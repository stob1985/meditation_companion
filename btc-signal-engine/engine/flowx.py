"""FlowX nyilvános adatok (app.flowx.trade, bejelentkezés nélkül).

- ETF-áramlás (Farside-forrás, 2024-01-tól napi, alaponként)
- Minden tőzsdés likvidációs hőtérkép (becslés OI + tőkeáttétel alapján)
- Valós likvidációk (24h, vételi/eladási oldal)
- Hyperliquid kohorszok (pl. pnl-exceptional) pozicionálása
VALIDÁLÁS (STATE.md): ETF 5 napos összeg < −1 Mrd$ → +10n −6,7% (28% fel) 2024–2026, de trendfüggő.
"""
import requests

B = "https://app.flowx.trade"   # dec. 13-tól (a béta megszűnt)


def _j(path, timeout=40):
    r = requests.get(B + path, timeout=timeout)
    r.raise_for_status()
    return r.json()


def etf_btc(days=5):
    j = _j("/api/etf-flows?asset=all", 60)
    btc = [a for a in j["assets"] if a["symbol"] == "BTC"][0]
    rec = [(r["timestamp"], r["flowUsd"], r.get("complete")) for r in btc["records"] if r["flowUsd"] is not None]
    rec.sort()
    last = rec[-days:]
    return {"last": [(t, f, c) for t, f, c in last], "sum": sum(f for _, f, _ in last)}


def liq_bands(symbol="BTCUSDT", pcts=(2, 5, 8)):
    j = _j(f"/api/liq-heatmap/{symbol}?format=compact&range=1h&resolution=900s")
    fr, px = j["frames"][-1], float(j["latestPrice"])
    out = {"price": px}
    for p in pcts:
        out[p] = (sum(b["estLiqUsd"] for b in fr["buckets"] if b["side"] == "short" and px < b["priceBucket"] <= px * (1 + p / 100)),
                  sum(b["estLiqUsd"] for b in fr["buckets"] if b["side"] == "long" and px * (1 - p / 100) <= b["priceBucket"] < px))
    return out


def liquidations_24h(symbol="BTCUSD"):
    j = _j("/api/liquidations/market?interval=86400")
    s = [x for x in j["symbols"] if x["symbol"] == symbol][0]
    # buyVolume = shortok kényszer-visszavásárlása, sellVolume = longok kényszereladása
    return {"shorts_liq": s["buyVolume"], "longs_liq": s["sellVolume"]}


def cohort(name="pnl-exceptional", coin="BTC"):
    j = _j(f"/api/hyperliquid/cohorts/{name}/positioning")
    a = [x for x in j["assets"] if x["coin"] == coin][0]
    return {"net": a["netNotional"], "nl": a["longWalletCount"], "ns": a["shortWalletCount"]}


def hl_all(coin="BTC"):
    """Hyperliquid ÖSSZES tárca pozicionálása (nem csak a smart money)."""
    a = [x for x in _j("/api/hyperliquid/market-positioning")["assets"] if x["coin"] == coin][0]
    return {"net": a["netNotional"], "L": a["grossLongNotional"], "S": a["grossShortNotional"],
            "nl": a["longWalletCount"], "ns": a["shortWalletCount"], "upnl": a["netUnrealizedPnl"]}


def snapshot(symbol="BTCUSDT"):
    """FlowX piaci pillanatkép: RSI, trend-címke, ATR, L/S, funding."""
    return [r for r in _j("/api/market-data/snapshot")["rows"] if r["symbol"] == symbol][0]


def liq_events(symbol="BTCUSD", n=5):
    """Legnagyobb egyedi likvidációk 24h (side buy = short likvidálva, sell = long likvidálva)."""
    ev = sorted((e for e in _j("/api/liquidations/events")["events"] if e["s"] == symbol), key=lambda e: -e["v"])
    return ev[:n]


def liq_series(hours=6):
    """Óránkénti likvidáció (csak BTCUSDT; symbol nélkül MINDEN érmét összead): buyVolume = short, sellVolume = long."""
    return _j("/api/liquidations/series?symbol=BTCUSDT")["points"][-hours:]


def book_binance(symbol="BTCUSDT"):
    """Binance perp könyv a FlowX proxyn át (limit 1000 ≈ csak ±0,25% mélység!)."""
    import urllib.parse as up
    d = _j("/api/proxy?url=" + up.quote(f"https://fapi.binance.com/fapi/v1/depth?symbol={symbol}&limit=1000", safe=""))
    b = [(float(p), float(q)) for p, q in d["bids"]]; a = [(float(p), float(q)) for p, q in d["asks"]]
    return {"bid_usd": sum(p * q for p, q in b), "ask_usd": sum(p * q for p, q in a), "lo": b[-1][0], "hi": a[-1][0]}


def oi_history(symbol="BTCUSDT"):
    """Nyitott kötésállomány tőzsdénként, percenként, 24h (nyilvános tRPC-végpont; openInterest = BTC, openInterestUsd = $)."""
    r = requests.post(B + "/trpc/openInterest.history?batch=1", json={"0": {"symbol": symbol}}, timeout=60)
    r.raise_for_status()
    d = r.json()[0]["result"]["data"]; out = {"Bybit": d["bybit"], "BloFin": d["blofin"], **d["byExchange"]}
    # a 24 órával korábbi kiinduló mérés külön mezőben jön
    seed = {k.lower(): v for k, v in (d.get("seedByExchange") or {}).items()}
    return {k: ([seed[k.lower()]] if k.lower() in seed else []) + v for k, v in out.items() if v}
