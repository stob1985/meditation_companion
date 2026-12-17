#!/usr/bin/env python3
"""FlowX mélyelemzés – minden nyilvános adat, amit a FlowX felülete (és Chento) mutat.

1) Ár, 24h sáv, forgalom; tőzsdei forgalom-megoszlás (ki vezet: perp vagy spot, melyik tőzsde)
2) Funding tőzsdénként most + 1 hetes átlag
3) CVD (nettó agresszív vétel) spot vs perp 1h / 4h / 12h / 24h, összesítve és tőzsdénként
4) Valós likvidációk tőzsdénként (24h), óránként (12h), legnagyobb egyedi likvidációk
5) Likvidációs hőtérkép: a legnagyobb csomók most + hogyan változtak 24 óra alatt (épül / elfogyott)
6) Binance orderbook-hőtérkép: a legnagyobb nyugvó vételi/eladási falak ±10%-on belül
7) ETF alaponként (IBIT, FBTC, GBTC …) az utolsó napokban
8) Hyperliquid: smart money (pnl-exceptional) és minden tárca
9) Volumenprofil (7 nap, 1H): POC / VAH / VAL; napi VWAP; előző nap / hét csúcs-mély
FONTOS (mérve, STATE.md): a pénzáramlás / CVD önmagában NEM jelez előre (dec. 16.). Ezek leíró adatok:
megmutatják, mi történik és hol vannak a szintek – a belépőt a validált setupok adják.
"""
import collections, os, sys, time
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine import flowx as fx  # noqa: E402

M = lambda v: f"{v / 1e6:+,.0f}M$".replace(",", " ")
K = lambda v: f"{v:,.0f}".replace(",", " ")


def sec(t):
    print(f"\n── {t}")


def safe(f):
    try:
        f()
    except Exception as e:
        print("   hiba:", str(e)[:150])


def header():
    h = fx._j("/api/market-data/header?exchange=average&symbol=BTCUSDT")
    print(f"   átlagár {K(h['markPrice'])} · 24h {h['change24h']:+.2f}% · sáv {K(h['low24h'])}–{K(h['high24h'])} · forgalom {h['volume24h'] / 1e9:.1f} Mrd$")
    v = fx._j("/api/market-data/venue-volumes?symbol=BTCUSDT")
    pe = {k: x for k, x in v["perp"].items() if x}; sp = {k: x for k, x in v["spot"].items() if x}
    tp, ts = sum(pe.values()), sum(sp.values())
    print(f"   forgalom 24h: perp {tp / 1e9:.1f} Mrd$ · spot {ts / 1e9:.1f} Mrd$ → perp/spot = {tp / ts:.1f}x")
    print("   perp-részesedés: " + ", ".join(f"{k} {x / tp * 100:.0f}%" for k, x in sorted(pe.items(), key=lambda z: -z[1])[:6]))
    print("   spot-részesedés: " + ", ".join(f"{k} {x / ts * 100:.0f}%" for k, x in sorted(sp.items(), key=lambda z: -z[1])[:5]))


def funding():
    s = fx._j("/api/funding/snapshots?symbol=BTCUSDT")["snapshots"]
    hst = fx._j("/api/funding/history?symbol=BTCUSDT&range=1w")["history"]
    wk = {h["exchange"]: sum(p["fundingRate"] for p in h["points"]) / max(1, len(h["points"])) for h in hst}
    rows = sorted(s, key=lambda x: -abs(x["fundingRate"] or 0))
    avg = sum(x["fundingRate"] or 0 for x in s) / len(s)
    print(f"   átlag most {avg * 100:+.4f}% / 8h ({avg * 3 * 365 * 100:+.1f}% évesítve) · {sum(1 for x in s if (x['fundingRate'] or 0) > 0)} pozitív / {sum(1 for x in s if (x['fundingRate'] or 0) < 0)} negatív tőzsde")
    print("   " + " · ".join(f"{x['exchange']} {x['fundingRate'] * 100:+.4f}% (hét {wk.get(x['exchange'], 0) * 100:+.4f}%)" for x in rows[:8] if x["fundingRate"] is not None))


def ohlc(ex, iv=3600, n=24, mt="perp"):
    return pd.DataFrame(fx._j(f"/api/ohlc?symbol=BTCUSDT&interval={iv}&exchange={ex}&limit={n}&marketType={mt}", 60))


def cvd():
    a = ohlc("average", 3600, 25).iloc[:-1]   # csak lezárt órák
    # FIGYELEM: a cvd/cvdPerps/cvdSpot mező HALMOZOTT (a lekérés elejétől) → óránkénti delta = vétel − eladás
    ap, asp = a.buyVolumePerp - a.sellVolumePerp, a.buyVolumeSpot - a.sellVolumeSpot
    print("   összesített (minden tőzsde):  " + " · ".join(
        f"{h}h perp {M(ap.tail(h).sum())} / spot {M(asp.tail(h).sum())} (ár {(a.close.iloc[-1] / a.open.iloc[-h] - 1) * 100:+.1f}%)" for h in (1, 4, 12, 24)))
    for ex in ("Binance", "Bybit", "OKX", "Bitget", "Hyperliquid", "Coinbase"):
        try:
            d = ohlc(ex, 3600, 25).iloc[:-1]
            p = (d.buyVolumePerp - d.sellVolumePerp); s = (d.buyVolumeSpot - d.sellVolumeSpot)
            print(f"   {ex:8s} 4h perp {M(p.tail(4).sum())} spot {M(s.tail(4).sum())} · 24h perp {M(p.sum())} spot {M(s.sum())}")
        except Exception as e:
            print(f"   {ex}: nincs adat ({str(e)[:40]})")
    b = ohlc("Binance", 3600, 25).iloc[:-1]
    print("   Binance méretosztályok 24h (nettó): " + " · ".join(f"{c} {M((b[c + 'Buy'] - b[c + 'Sell']).sum())}" for c in ("whale", "mid", "retail"))
          + f" · likvidáció vétel/eladás {M(b.liqBuy.sum())}/{M(b.liqSell.sum())}")


def liqs():
    ex = sorted(fx._j("/api/liquidations/exchange?symbol=BTCUSDT&interval=86400"), key=lambda x: -(x["buyVolume"] + x["sellVolume"]))
    tb, ts = sum(x["buyVolume"] for x in ex), sum(x["sellVolume"] for x in ex)
    print(f"   24h összesen: short {M(tb)} · long {M(ts)} · " + ", ".join(f"{x['exchange'].replace(' futures', '')} {x['buyVolume'] / 1e6:.0f}/{x['sellVolume'] / 1e6:.0f}" for x in ex[:6]))
    pts = fx._j("/api/liquidations/series")["points"][-12:]
    print("   óránként 12h, magyar idő (short/long M$): " + " · ".join(f"{time.strftime('%H', time.gmtime(p['time'] / 1000 + 3600))}h {p['buyVolume'] / 1e6:.0f}/{p['sellVolume'] / 1e6:.0f}" for p in pts))
    ev = fx.liq_events(n=6)
    print("   legnagyobb egyedi: " + " · ".join(f"{e['p']:.0f} {e['v'] / 1e6:.1f}M$ {'SHORT' if e['side'] == 'buy' else 'long'} ({time.strftime('%m-%d %H:%M', time.gmtime(e['ts'] / 1000 + 3600))})" for e in ev))


def heatmap():
    j = fx._j("/api/liq-heatmap/BTCUSDT?format=compact&range=24h&resolution=900s", 90)
    px = float(j["latestPrice"]); f0, f1 = j["frames"][0], j["frames"][-1]

    def agg(fr):
        up, dn = collections.Counter(), collections.Counter()
        for b in fr["buckets"]:
            (up if b["side"] == "short" else dn)[int(b["priceBucket"] // 500 * 500)] += b["estLiqUsd"]
        return up, dn
    u1, d1 = agg(f1); u0, d0 = agg(f0)
    print(f"   ár {K(px)} · fent (short-likv.): " + ", ".join(f"{k / 1000:.1f}k {v / 1e6:.0f}M" for k, v in sorted(((k, v) for k, v in u1.items() if k > px - 500), key=lambda z: z[0])[:8]))
    print("   lent (long-likv.):  " + ", ".join(f"{k / 1000:.1f}k {v / 1e6:.0f}M" for k, v in sorted(((k, v) for k, v in d1.items() if k < px), key=lambda z: -z[0])[:8]))
    ch = {k: u1.get(k, 0) - u0.get(k, 0) for k in set(u1) | set(u0)}
    chd = {k: d1.get(k, 0) - d0.get(k, 0) for k in set(d1) | set(d0)}
    print("   24h változás – legjobban ÉPÜLT fent: " + ", ".join(f"{k / 1000:.1f}k {v / 1e6:+.0f}M" for k, v in sorted(ch.items(), key=lambda z: -z[1])[:4])
          + " | lent: " + ", ".join(f"{k / 1000:.1f}k {v / 1e6:+.0f}M" for k, v in sorted(chd.items(), key=lambda z: -z[1])[:4]))
    print("   24h változás – legjobban FOGYOTT (elvitte az ár / zártak): fent " + ", ".join(f"{k / 1000:.1f}k {v / 1e6:+.0f}M" for k, v in sorted(ch.items(), key=lambda z: z[1])[:3])
          + " | lent " + ", ".join(f"{k / 1000:.1f}k {v / 1e6:+.0f}M" for k, v in sorted(chd.items(), key=lambda z: z[1])[:3]))
    tu1, td1 = sum(v for k, v in u1.items() if k < px * 1.05), sum(v for k, v in d1.items() if k > px * 0.95)
    tu0, td0 = sum(v for k, v in u0.items() if k < px * 1.05), sum(v for k, v in d0.items() if k > px * 0.95)
    print(f"   ±5% összesen most fent/lent {tu1 / 1e6:.0f}/{td1 / 1e6:.0f}M$ (24h előtt {tu0 / 1e6:.0f}/{td0 / 1e6:.0f}M$)")


def orderbook():
    now = int(time.time())
    j = fx._j(f"/api/market-intel/orderbook-heatmap?symbol=BTCUSDT&interval=300&limit=13&end={now}&format=columnar", 60)
    sc = j["intensityScaleUsd"]; d = pd.DataFrame(j["columnsData"]); d["usd"] = d.intensity * sc
    mid = j["columns"][-1]["midPrice"]; last = d[d.time == d.time.max()]; first = d[d.time == d.time.min()]
    for side, nm in ((0, "VÉTELI fal (lent)"), (1, "ELADÁSI fal (fent)")):
        x = last[(last.side == side) & ((last.price / mid - 1).abs() < 0.10)].nlargest(6, "usd").sort_values("price", ascending=(side == 1))
        print(f"   {nm}: " + ", ".join(f"{K(p)} ~{u / 1e6:.0f}M ({(p / mid - 1) * 100:+.1f}%)" for p, u in zip(x.price, x.usd)))
    for side, nm in ((0, "vétel"), (1, "eladás")):
        a = last[(last.side == side) & ((last.price / mid - 1).abs() < 0.03)].usd.sum(); b = first[(first.side == side) & ((first.price / mid - 1).abs() < 0.03)].usd.sum()
        print(f"   ±3%-on belüli {nm} 1 órája {b / 1e6:.0f}M → most {a / 1e6:.0f}M ({(a / b - 1) * 100 if b else 0:+.0f}%)", end="")
    print("\n   (Binance perp, FlowX-archívum; a fal-méret közelítő: intenzitás × skála)")


def etf():
    b = [a for a in fx._j("/api/etf-flows?asset=all", 60)["assets"] if a["symbol"] == "BTC"][0]
    rec = [r for r in b["records"] if r["flowUsd"] is not None][-7:]
    for r in rec:
        t = pd.to_datetime(r["timestamp"], unit="ms" if r["timestamp"] > 1e11 else "s")
        top = sorted((f for f in r.get("funds", []) if f["flowUsd"]), key=lambda f: -abs(f["flowUsd"]))[:4]
        print(f"   {t:%m-%d} {M(r['flowUsd'])}{'' if r.get('complete', True) else ' (hiányos)'}: " + ", ".join(f"{f['ticker']} {M(f['flowUsd'])}" for f in top))
    print(f"   5 nap: {M(sum(r['flowUsd'] for r in rec[-5:]))} · 7 nap: {M(sum(r['flowUsd'] for r in rec))} · mindenkori: {b.get('allTimeFlowUsd', 0) / 1e9:+.1f} Mrd$")


def hl():
    e = [a for a in fx._j("/api/hyperliquid/cohorts/pnl-exceptional/positioning")["assets"] if a["coin"] == "BTC"][0]
    a = fx.hl_all()
    print(f"   smart money (≥1M$ PnL): nettó {M(e['netNotional'])} (long {M(e['grossLongNotional'])} / short {M(e['grossShortNotional'])}) · {e['longWalletCount']} long / {e['shortWalletCount']} short tárca · nem realizált PnL {M(e['netUnrealizedPnl'])}")
    print(f"   minden tárca: nettó {M(a['net'])} · {a['nl']} long / {a['ns']} short tárca · nem realizált PnL {M(a['upnl'])}")


def profile():
    d = ohlc("average", 3600, 24 * 7 + 1).iloc[:-1]
    lo, hi = d.low.min(), d.high.max(); bins = pd.interval_range(lo, hi, periods=60)
    vol = collections.Counter()
    for _, r in d.iterrows():
        for b in bins:
            if b.right >= r.low and b.left <= r.high:
                vol[b] += r.volume / max(1, ((r.high - r.low) / (bins[0].length)) + 1)
    s = pd.Series(vol).sort_index(); poc = s.idxmax(); tot = s.sum()
    va = {poc}; acc = s[poc]; L = list(s.index); i = L.index(poc); a, b = i, i
    while acc < 0.7 * tot and (a > 0 or b < len(L) - 1):
        na = s[L[a - 1]] if a > 0 else -1; nb = s[L[b + 1]] if b < len(L) - 1 else -1
        if nb >= na: b += 1; acc += nb
        else: a -= 1; acc += na
    px = d.close.iloc[-1]
    print(f"   7 napos profil (1H, minden tőzsde): POC {K(poc.mid)} · VAH {K(L[b].right)} · VAL {K(L[a].left)} · az ár {'FÖLÖTTE' if px > L[b].right else 'ALATTA' if px < L[a].left else 'az értéksávban'}")
    t = pd.to_datetime(d.time, unit="s"); today = d[t.dt.date == t.iloc[-1].date()]
    vw = (today.close * today.volume).sum() / today.volume.sum()
    yd = d[t.dt.date == (t.iloc[-1] - pd.Timedelta(days=1)).date()]
    print(f"   napi VWAP {K(vw)} (az ár {'fölötte' if px > vw else 'alatta'}) · tegnap csúcs/mély {K(yd.high.max())}/{K(yd.low.min())} · 7 nap csúcs/mély {K(hi)}/{K(lo)}")


def main():
    print(f"=== FLOWX MÉLYELEMZÉS · {time.strftime('%Y-%m-%d %H:%M', time.localtime())} ===")
    for t, f in (("1) ÁR, FORGALOM, KI VEZET", header), ("2) FUNDING TŐZSDÉNKÉNT", funding), ("3) CVD – AGRESSZÍV VÉTEL/ELADÁS (leíró, nincs előrejelző éle)", cvd),
                 ("4) VALÓS LIKVIDÁCIÓK", liqs), ("5) LIKVIDÁCIÓS HŐTÉRKÉP + 24 ÓRÁS VÁLTOZÁS", heatmap), ("6) ORDERBOOK-FALAK (Binance)", orderbook),
                 ("7) ETF ALAPONKÉNT", etf), ("8) HYPERLIQUID", hl), ("9) VOLUMENPROFIL / VWAP / SZINTEK", profile)):
        sec(t); safe(f)


if __name__ == "__main__":
    main()
