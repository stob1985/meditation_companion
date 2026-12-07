"""FlowX nyilvános adatok (app.beta.flowx.trade, bejelentkezés nélkül).

- ETF-áramlás (Farside-forrás, 2024-01-tól napi, alaponként)
- Minden tőzsdés likvidációs hőtérkép (becslés OI + tőkeáttétel alapján)
- Valós likvidációk (24h, vételi/eladási oldal)
- Hyperliquid kohorszok (pl. pnl-exceptional) pozicionálása
VALIDÁLÁS (STATE.md): ETF 5 napos összeg < −1 Mrd$ → +10n −6,7% (28% fel) 2024–2026, de trendfüggő.
"""
import requests

B = "https://app.beta.flowx.trade"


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
