"""Hyperliquid 'smart money' pozicionálás (a FlowX Whale Insights nyilvános forrása).

Szegmensek a leaderboard alapján: Exceptional Gains = all-time PnL >= 1M$, Apex = számlaérték >= 5M$.
Minden tárca BTC-pozícióját lekéri (clearinghouseState). ~2-3 perc.
NEM VALIDÁLT: a jelnek nincs múltbeli idősora; a data/hl_smart.csv naplózás 2026-12-06-tól gyűjt.
FIGYELEM: a mai nyertesek kiválasztása visszamenőleg előretekintési torzítást adna → csak előre gyűjtött adat validálható.
"""
import concurrent.futures as cf
import time

import requests

LB = "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"
INFO = "https://api.hyperliquid.xyz/info"


def _pnl(r, w="allTime"):
    return float(dict(r["windowPerformances"])[w]["pnl"])


def snapshot(coin="BTC", workers=6):
    rows = requests.get(LB, timeout=120).json()["leaderboardRows"]
    segs = {"exceptional": [r for r in rows if _pnl(r) >= 1e6],
            "apex": [r for r in rows if float(r["accountValue"]) >= 5e6]}
    addrs = {r["ethAddress"] for v in segs.values() for r in v}
    S = requests.Session()

    def pos(a):
        for k in range(4):
            try:
                r = S.post(INFO, json={"type": "clearinghouseState", "user": a}, timeout=20)
                if r.status_code == 429:
                    time.sleep(2 + 2 * k)
                    continue
                for p in r.json().get("assetPositions", []):
                    q = p["position"]
                    if q["coin"] == coin:
                        return float(q["szi"]), float(q.get("positionValue", 0))
                return 0.0, 0.0
            except Exception:
                time.sleep(1)
        return None

    with cf.ThreadPoolExecutor(workers) as ex:
        P = dict(zip(addrs, ex.map(pos, list(addrs))))
    out = {"ts": int(time.time()), "wallets_total": len(rows), "errors": sum(v is None for v in P.values())}
    for name, rs in segs.items():
        lo = [P[r["ethAddress"]] for r in rs if P.get(r["ethAddress"]) and P[r["ethAddress"]][0] > 0]
        sh = [P[r["ethAddress"]] for r in rs if P.get(r["ethAddress"]) and P[r["ethAddress"]][0] < 0]
        out[f"{name}_long_usd"] = round(sum(v for _, v in lo))
        out[f"{name}_short_usd"] = round(sum(v for _, v in sh))
        out[f"{name}_net_usd"] = out[f"{name}_long_usd"] - out[f"{name}_short_usd"]
        out[f"{name}_nl"], out[f"{name}_ns"] = len(lo), len(sh)
    return out
