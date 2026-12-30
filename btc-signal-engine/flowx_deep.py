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
10) Order-flow az utolsó 15 percben tőzsdénként (ki nyomja most: Binance / OKX / Bybit / Coinbase / Hyperliquid / Bitget,
    spot vs perp) + a legnagyobb 1 másodperces agresszív vételek/eladások (Chento: „43M$ vevő lépett be a Binance-en”)
11) Footprint (Binance+Bybit+OKX perp, 1H, árszintenként vétel/eladás): POC, delta, hol volt a legtöbb eladás/vétel
    (Chento: „a kulcsszinten elnyelést és volument akarok látni”) – csak az utolsó néhány óra érhető el
12) Likvidációs hőtérkép 24h vs 7 nap nézet ±5/8/10% (Chento mindkettőt nézi)
13) Nyitott kötésállomány 11 tőzsdén (tRPC, dec. 25.)   14) Bázis perp–spot, agresszív vételi arány
15) Hyperliquid-tárcák 11 szegmensben (BTC)   16) FlowX-SMC order blockok közelítése (1H)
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


def lezart(d, iv=3600):
    """Csak a tényleg lezárt gyertyák, idő alapján. Dec. 25.: az iloc[:-1] egy LEZÁRT órát dobott el, ha a FlowX még nem adta
    az új órát, így a 24 órás ablak 1 órával elcsúszott (egyetlen óra 100+ M$ CVD-t is jelenthet)."""
    return d[d.time + iv <= time.time()]


def cvd():
    a = lezart(ohlc("average", 3600, 26)).tail(24)
    v = a.time.iloc[-1] + 3600
    print(f"   24h ablak: {time.strftime('%m-%d %H:%M', time.gmtime(a.time.iloc[0] + 3600))} – {time.strftime('%m-%d %H:%M', time.gmtime(v + 3600))} magyar idő, csak lezárt órák (az ablak eleje sokat számít)")
    # FIGYELEM: a cvd/cvdPerps/cvdSpot mező HALMOZOTT (a lekérés elejétől) → óránkénti delta = vétel − eladás
    ap, asp = a.buyVolumePerp - a.sellVolumePerp, a.buyVolumeSpot - a.sellVolumeSpot
    print("   összesített (minden tőzsde):  " + " · ".join(
        f"{h}h perp {M(ap.tail(h).sum())} / spot {M(asp.tail(h).sum())} (ár {(a.close.iloc[-1] / a.open.iloc[-h] - 1) * 100:+.1f}%)" for h in (1, 4, 12, 24)))
    for ex in ("Binance", "Bybit", "OKX", "Bitget", "Hyperliquid", "Coinbase"):
        try:
            d = lezart(ohlc(ex, 3600, 26)).tail(24)
            p = (d.buyVolumePerp - d.sellVolumePerp); s = (d.buyVolumeSpot - d.sellVolumeSpot)
            print(f"   {ex:8s} 4h perp {M(p.tail(4).sum())} spot {M(s.tail(4).sum())} · 24h perp {M(p.sum())} spot {M(s.sum())}")
        except Exception as e:
            print(f"   {ex}: nincs adat ({str(e)[:40]})")
    b = lezart(ohlc("Binance", 3600, 26)).tail(24)
    print("   Binance méretosztályok 24h (nettó): " + " · ".join(f"{c} {M((b[c + 'Buy'] - b[c + 'Sell']).sum())}" for c in ("whale", "mid", "retail"))
          + f" · likvidáció vétel/eladás {M(b.liqBuy.sum())}/{M(b.liqSell.sum())}")


def liqs():
    ex = sorted(fx._j("/api/liquidations/exchange?symbol=BTCUSDT&interval=86400"), key=lambda x: -(x["buyVolume"] + x["sellVolume"]))
    tb, ts = sum(x["buyVolume"] for x in ex), sum(x["sellVolume"] for x in ex)
    print(f"   24h összesen: short {M(tb)} · long {M(ts)} · " + ", ".join(f"{x['exchange'].replace(' futures', '')} {x['buyVolume'] / 1e6:.0f}/{x['sellVolume'] / 1e6:.0f}" for x in ex[:6]))
    pts = fx._j("/api/liquidations/series?symbol=BTCUSDT")["points"][-12:]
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
    # dec. 19.: a teljes tartomány is kell (a felhasználó a távoli szinteket is nézi) – nem csak a legközelebbi 8 sáv
    lo_b = min(b["priceBucket"] for b in f1["buckets"]); hi_b = max(b["priceBucket"] for b in f1["buckets"])
    print(f"   TELJES tartomány (a FlowX most {K(lo_b)}–{K(hi_b)} között ad adatot; a modell legkisebb tőkeáttétele 5x, ezért ennél távolabbi szint nincs benne)")
    print("     fent ≥40M$ (24h vált.): " + " · ".join(f"{k / 1000:.1f}k {v / 1e6:.0f}M ({(v - u0.get(k, 0)) / 1e6:+.0f})" for k, v in sorted(u1.items()) if v >= 40e6 and k + 500 > px))
    print("     lent ≥40M$ (24h vált.): " + " · ".join(f"{k / 1000:.1f}k {v / 1e6:.0f}M ({(v - d0.get(k, 0)) / 1e6:+.0f})" for k, v in sorted(d1.items(), reverse=True) if v >= 40e6 and k < px))
    zu = [(int(px // 1000 * 1000) + 3000 * i, int(px // 1000 * 1000) + 3000 * (i + 1)) for i in range(4)]
    zd = [(int(px // 1000 * 1000) - 3000 * (i + 1), int(px // 1000 * 1000) - 3000 * i) for i in range(4)]
    print("     3000$-os zónák fent: " + " · ".join(f"{a / 1000:.0f}–{b / 1000:.0f}k {sum(v for k, v in u1.items() if a <= k < b) / 1e6:.0f}M" for a, b in zu)
          + " | lent: " + " · ".join(f"{a / 1000:.0f}–{b / 1000:.0f}k {sum(v for k, v in d1.items() if a <= k < b) / 1e6:.0f}M" for a, b in zd)
          + "  (0M = likviditás-üresség)")
    # dec. 23.: csak a jó oldali sávok (fent = ár fölött, lent = ár alatt); a régi sor az ár túloldalán lévőket is beszámolta,
    # és a 24 órával korábbi keretet a MOSTANI árhoz mérte -> az az összevetés félrevezető volt, kivéve
    tu = sum(b["estLiqUsd"] for b in f1["buckets"] if b["side"] == "short" and px < b["priceBucket"] <= px * 1.05)
    td = sum(b["estLiqUsd"] for b in f1["buckets"] if b["side"] == "long" and px * 0.95 <= b["priceBucket"] < px)
    print(f"   ±5% összesen most fent/lent {tu / 1e6:.0f}/{td / 1e6:.0f}M$")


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
    d = lezart(ohlc("average", 3600, 24 * 7 + 2)).tail(24 * 7)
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


def orderflow15():
    import requests
    now = int(time.time()) // 60 * 60
    j = requests.get(f"{fx.B}/api/order-flow/history?symbol=BTCUSDT&exchanges=binance,bybit,okx,coinbase,hyperliquid,bitget&from={now - 900}&to={now}",
                     timeout=30, headers={"User-Agent": "Mozilla/5.0"}).json()
    rows, big = [], []
    for s in j["series"]:
        b = s["buckets"]
        if not b:
            continue
        bu, se = sum(x[1] for x in b), sum(x[2] for x in b)
        rows.append((s["exchange"], s["marketType"], bu, se))
        big += [(x[1], "VÉTEL", s["exchange"], s["marketType"], x[0]) for x in b] + [(x[2], "ELADÁS", s["exchange"], s["marketType"], x[0]) for x in b]
    tb, ts = sum(r[2] for r in rows), sum(r[3] for r in rows)
    print(f"   15 perc ({time.strftime('%H:%M', time.gmtime(now - 900 + 3600))}–{time.strftime('%H:%M', time.gmtime(now + 3600))} HU), agresszív vétel/eladás: összesen {tb / 1e6:.0f}/{ts / 1e6:.0f}M$ → nettó {M(tb - ts)}")
    print("   " + " · ".join(f"{e} {m} {M(b - s)}" for e, m, b, s in sorted(rows, key=lambda r: -(r[2] + r[3]))[:8]))
    big.sort(reverse=True)
    print("   legnagyobb 1 mp-es tételek: " + " · ".join(f"{v / 1e6:.1f}M$ {k} {e} {m} {time.strftime('%H:%M:%S', time.gmtime(t + 3600))}" for v, k, e, m, t in big[:5]))


def footprint():
    import requests
    h = int(time.time()) // 3600 * 3600
    j = requests.get(f"{fx.B}/api/footprint/history?symbol=BTCUSDT&interval=3600&marketType=perp&exchanges=binance,bybit,okx&step=0.5&end={h}&limit=4",
                     timeout=30, headers={"User-Agent": "Mozilla/5.0"}).json()
    st = j["step"]
    for b in j["bars"][-4:]:
        L = pd.DataFrame(b["levels"], columns=["i", "bq", "sq", "bu", "su"]); L["p"] = (L.i * st // 50) * 50
        G = L.groupby("p")[["bu", "su"]].sum(); G["v"] = G.bu + G.su; G["d"] = G.bu - G.su
        poc = G.v.idxmax(); hs, hb = G.su.idxmax(), G.bu.idxmax()
        print(f"   {time.strftime('%H:%M', time.gmtime(b['time'] + 3600))} HU{' (folyamatban)' if b.get('partial') else ''}: sáv {K(G.index.min())}–{K(G.index.max() + 50)} · POC {K(poc)} · delta {M(G.d.sum())}"
              f" · legtöbb eladás {K(hs)} ({G.su[hs] / 1e6:.0f}M$) · legtöbb vétel {K(hb)} ({G.bu[hb] / 1e6:.0f}M$)")
    print(f"   (elérhető: {time.strftime('%m-%d %H:%M', time.gmtime(j['coverageStart'] + 3600))} HU-tól; elnyelés-gyanú = nagy eladás a mélynél, de a következő óra nem megy lejjebb – NEM validált)")


def heat7d():
    out = []
    for rg in ("24h", "7d"):
        j = fx._j(f"/api/liq-heatmap/BTCUSDT?format=compact&range={rg}&resolution=900s", 120)
        px, fr = float(j["latestPrice"]), j["frames"][-1]
        cells = []
        for p in (5, 8, 10):
            u = sum(b["estLiqUsd"] for b in fr["buckets"] if b["side"] == "short" and px < b["priceBucket"] <= px * (1 + p / 100))
            d = sum(b["estLiqUsd"] for b in fr["buckets"] if b["side"] == "long" and px * (1 - p / 100) <= b["priceBucket"] < px)
            cells.append(f"±{p}% fent {u / 1e6:.0f} / lent {d / 1e6:.0f}M$")
        out.append(f"   {rg:>3} nézet: " + " · ".join(cells))
    print("\n".join(out))
    print("   (mindkét nézet a hőtérkép LEGUTOLSÓ keretéből számol; ha egyformák, a FlowX most ugyanazt adja – a felület 7 napos nézete másképp is összesíthet, ezt nem tudtam ellenőrizni)")


def oi():
    """Nyitott kötésállomány 11 tőzsdén (a Market Data oldal „Nyitott kötésállomány” doboza). Nyilvános, belépés nélkül."""
    j = fx.oi_history()
    now = {k: r[-1] for k, r in j.items()}; t1 = max(x["timestamp"] for x in now.values())

    def at(r, h):   # a h órával korábbi mérés; None, ha a sorozat nem ér vissza odáig (±20 perc)
        t = t1 - h * 3600e3
        x = min(r, key=lambda z: abs(z["timestamp"] - t))
        return x if abs(x["timestamp"] - t) <= 20 * 60e3 else None
    print(f"   összesen {sum(x['openInterestUsd'] for x in now.values()) / 1e9:.1f} Mrd$ · {len(now)} tőzsde · {time.strftime('%m-%d %H:%M', time.gmtime(t1 / 1000 + 3600))} magyar idő")
    print("   változás (BTC-ben = valódi új/zárt pozíció; $-ban az ármozgás is benne van): " + " · ".join(
        (lambda k: f"{h}h {(sum(now[e]['openInterest'] for e in k) / sum(at(j[e], h)['openInterest'] for e in k) - 1) * 100:+.1f}% BTC / "
                   f"{(sum(now[e]['openInterestUsd'] for e in k) / sum(at(j[e], h)['openInterestUsd'] for e in k) - 1) * 100:+.1f}% $ ({len(k)} tőzsde)")(
            [e for e in j if at(j[e], h)]) for h in (1, 4, 12, 23.9)))
    rows = sorted(j, key=lambda e: -now[e]["openInterestUsd"])
    print("   tőzsdénként (Mrd$, 24h BTC-ben): " + " · ".join(
        f"{e} {now[e]['openInterestUsd'] / 1e9:.2f}" + (f" ({(now[e]['openInterest'] / at(j[e], 23.9)['openInterest'] - 1) * 100:+.1f}%)" if at(j[e], 23.9) else " (nincs 24h adat)") for e in rows))


def basis():
    """Bázis = Binance perp / spot − 1, 30 perces gyertyák (a Market Data oldal „Bázis” doboza)."""
    a, s = ohlc("Binance", 1800, 48), ohlc("Binance", 1800, 48, "spot")
    m = a[["time", "close"]].merge(s[["time", "close"]], on="time", suffixes=("", "_s")); b = (m.close / m.close_s - 1) * 100
    print(f"   Binance perp–spot most {b.iloc[-1]:+.3f}% (perp a spot {'alatt' if b.iloc[-1] < 0 else 'fölött'}) · 24h átlag {b.mean():+.3f}% · sáv {b.min():+.3f}…{b.max():+.3f}%")
    print(f"   agresszív vétel aránya 24h (Binance perp): {a.buyVolume.sum() / (a.buyVolume.sum() + a.sellVolume.sum()) * 100:.1f}%")


HL_SZEGMENS = (("Exceptional Gains", "pnl-exceptional"), ("Strong Gains", "pnl-strong"), ("Profitable", "pnl-positive"), ("Drawdown", "pnl-drawdown"),
               ("Deep Drawdown", "pnl-deep-drawdown"), ("Severe Drawdown", "pnl-severe-drawdown"),
               ("Apex (legnagyobb)", "equity-apex"), ("Whale 1–5M$", "equity-whale"), ("Large", "equity-large"), ("Medium", "equity-medium"), ("Small", "equity-small"))


def hl_szegmens():
    """A „Bálnaelemzések” oldal pozicionáltsági térképe BTC-re: ki long, ki short (nyereség és számlaméret szerint)."""
    from concurrent.futures import ThreadPoolExecutor

    def g(x):
        try:
            return x[0], [a for a in fx._j(f"/api/hyperliquid/cohorts/{x[1]}/positioning")["assets"] if a["coin"] == "BTC"][0]
        except Exception as e:
            return x[0], str(e)[:60]
    with ThreadPoolExecutor(4) as ex:
        for n, a in ex.map(g, HL_SZEGMENS):
            if isinstance(a, str):
                print(f"   {n}: nincs adat ({a})"); continue
            L, S = a["grossLongNotional"], a["grossShortNotional"]; sh = L / (L + S) * 100 if L + S else 0
            print(f"   {n:18s} {max(sh, 100 - sh):.0f}% {'LONG ' if sh >= 50 else 'SHORT'} · nettó {M(L - S)} · {a['longWalletCount']}/{a['shortWalletCount']} tárca · uPnL {M(a['netUnrealizedPnl'])}")
    A = fx._j("/api/hyperliquid/market-positioning")["assets"]; L, S = sum(a["grossLongNotional"] for a in A), sum(a["grossShortNotional"] for a in A)
    print(f"   minden érme: {(L + S) / 1e9:.2f} Mrd$ nyitva, {L / (L + S) * 100:.0f}% long, uPnL {M(sum(a['netUnrealizedPnl'] for a in A))} · legnagyobb nettó: "
          + ", ".join(f"{a['coin']} {M(a['netNotional'])}" for a in sorted(A, key=lambda a: -abs(a["netNotional"]))[:4]))


def smc():
    """A FlowX-grafikon SMC order blockjainak KÖZELÍTÉSE (a FlowX a böngészőben számolja, végpontja nincs).
    1H átlagár, 5 gyertyás belső szerkezet: áttörésnél a doboz a pivot óta a legszélső gyertya. Dec. 25-én a képernyőképpel összevetve:
    a felső doboz egyezett (48 177–48 618), az alsó 40–60 $-ral eltért."""
    d = lezart(ohlc("average", 3600, 700)).reset_index(drop=True); L = 5
    H, Lo, C, T = d.high.values, d.low.values, d.close.values, d.time.values
    tr = pd.concat([d.high - d.low, (d.high - d.close.shift()).abs(), (d.low - d.close.shift()).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / 200).mean().values
    ph = [Lo[i] if H[i] - Lo[i] >= 2 * atr[i] else H[i] for i in range(len(d))]
    pl = [H[i] if H[i] - Lo[i] >= 2 * atr[i] else Lo[i] for i in range(len(d))]
    leg, sh, sl, obs = 0, None, None, []
    for i in range(L, len(d)):
        o = leg
        if H[i - L] > max(H[i - L + 1:i + 1]): leg = 0
        elif Lo[i - L] < min(Lo[i - L + 1:i + 1]): leg = 1
        if leg != o:
            if leg: sl = [Lo[i - L], i - L]
            else: sh = [H[i - L], i - L]
        if sh and C[i] > sh[0]:
            j = min(range(sh[1], i), key=lambda k: pl[k]); obs.append(("vételi", Lo[j], H[j], T[i])); sh = None
        if sl and C[i] < sl[0]:
            j = max(range(sl[1], i), key=lambda k: ph[k]); obs.append(("eladási", Lo[j], H[j], T[i])); sl = None
        obs = [x for x in obs if not (x[0] == "vételi" and Lo[i] < x[1] or x[0] == "eladási" and H[i] > x[2])]
    for n in ("eladási", "vételi"):
        r = [x for x in obs if x[0] == n][-3:][::-1]
        print(f"   {n} order blockok (legfrissebb elöl): " + (" · ".join(f"{K(a)}–{K(b)} ({time.strftime('%m-%d %H:%M', time.gmtime(t + 7200))} HU óta)" for _, a, b, t in r) or "nincs érintetlen a 700 órás ablakban"))
    print("   (saját közelítés, a FlowX rajzától eltérhet; az SMC-nek nincs mért éle, belépőt nem ad)")


def main():
    print(f"=== FLOWX MÉLYELEMZÉS · {time.strftime('%Y-%m-%d %H:%M', time.localtime())} ===")
    for t, f in (("1) ÁR, FORGALOM, KI VEZET", header), ("2) FUNDING TŐZSDÉNKÉNT", funding), ("3) CVD – AGRESSZÍV VÉTEL/ELADÁS (leíró, nincs előrejelző éle)", cvd),
                 ("4) VALÓS LIKVIDÁCIÓK", liqs), ("5) LIKVIDÁCIÓS HŐTÉRKÉP + 24 ÓRÁS VÁLTOZÁS", heatmap), ("6) ORDERBOOK-FALAK (Binance)", orderbook),
                 ("7) ETF ALAPONKÉNT", etf), ("8) HYPERLIQUID", hl), ("9) VOLUMENPROFIL / VWAP / SZINTEK", profile),
                 ("10) ORDER-FLOW AZ UTOLSÓ 15 PERCBEN (ki nyomja most)", orderflow15), ("11) FOOTPRINT – ÁRSZINTENKÉNTI VÉTEL/ELADÁS (1H)", footprint),
                 ("12) LIKVIDÁCIÓ 24h vs 7 NAP NÉZET (Chento)", heat7d),
                 ("13) NYITOTT KÖTÉSÁLLOMÁNY, 11 TŐZSDE (info, NEM validált)", oi), ("14) BÁZIS PERP–SPOT (info, NEM validált)", basis),
                 ("15) HYPERLIQUID-TÁRCÁK SZEGMENSENKÉNT, BTC (info, NEM validált)", hl_szegmens),
                 ("16) FLOWX-SMC ORDER BLOCKOK, 1H (közelítés, NEM validált)", smc)):
        sec(t); safe(f)


if __name__ == "__main__":
    main()
