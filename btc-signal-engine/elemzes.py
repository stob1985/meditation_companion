#!/usr/bin/env python3
"""Teljes elemzés a „Chento-ellenőrzőlista” szerint (FlowX-készítő módszere + a mi validált keretünk).

1) Dwell-zónák (napi + 4H): ahol az ár sok időt töltött → vonalak. Átbillenés (flip) = long, visszadobás (reject) = short.
   (NEM validált szabály – tesztelendő; csak tájékoztató.)
2) Likvidációs csomók (FlowX, minden tőzsde) – hol vannak a nagy sávok fent/lent.
3) Valós likvidáció vs. ármozgás – erős-e a squeeze/flush (pl. „4% fel, csak 200M$ short likvidálva = gyenge”).
4) Pénzáramlás: ETF 5 nap (validált-trendfüggő), smart money kohorsz, OKX taker/CVD, funding, L/S.
5) Időzítés: New York-i nyitás (Chento: 15 / 30 perc után fordul – MÉRVE: nincs él, csak tájékoztató).
Futtatás: python3 elemzes.py
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

import pandas as pd
import requests
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch  # noqa: E402
from engine import dwell as dwm, flowx as fx  # noqa: E402

fmt = watch.fmt
cfg = yaml.safe_load(open(os.path.join(HERE, "config.yaml")))


def df_of(bar, n):
    d = watch.candles("BTC-USDT", bar, n)
    d = d[d.confirm == 1].rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "vq": "volume"})
    return d.reset_index(drop=True)


def dwell_view(name, d):
    r = dwm.build(d, cfg)
    if r.get("empty"):
        return f"{name}: nincs adat"
    px = float(d.close.iloc[-1])
    bl = sorted(r["blocks"], key=lambda b: b["lo"])
    lines = [f"{name}: POC {fmt(r['poc'])} · értéksáv {fmt(r['value_area'][0])}–{fmt(r['value_area'][1])} · állapot {r['state']}"]
    for b in bl:
        tag = "▲ fent" if b["lo"] > px else ("▼ lent" if b["hi"] < px else "◆ BENNE")
        lines.append(f"   {tag:7s} dwell-blokk {fmt(b['lo'])}–{fmt(b['hi'])}  (idő {b['dwell']}%, volumen {b['vol_share']}%)")
    # flip / reject az utolsó lezárt gyertyán
    a, p = d.iloc[-1], d.iloc[-2]
    for b in bl:
        if p.close < b["lo"] and a.close > b["hi"]:
            lines.append(f"   → FLIP FEL: a gyertya a {fmt(b['lo'])}–{fmt(b['hi'])} blokk fölé zárt (Chento: többnyire long)")
        if p.close > b["hi"] and a.close < b["lo"]:
            lines.append(f"   → FLIP LE: a gyertya a {fmt(b['lo'])}–{fmt(b['hi'])} blokk alá zárt (Chento: többnyire short)")
        if a.high >= b["lo"] and a.close < b["lo"] and p.close < b["lo"]:
            lines.append(f"   → REJECT alulról a {fmt(b['lo'])}-nál (Chento: többnyire short)")
        if a.low <= b["hi"] and a.close > b["hi"] and p.close > b["hi"]:
            lines.append(f"   → REJECT felülről a {fmt(b['hi'])}-nál (Chento: többnyire long)")
    return "\n".join(lines)


def main():
    now = dt.datetime.now(dt.timezone.utc)
    print(f"=== TELJES ELEMZÉS (Chento-ellenőrzőlista) · {now.astimezone(ZoneInfo('Europe/Budapest')):%Y-%m-%d %H:%M} HU ===\n")
    d1, h4 = df_of("1Dutc", 300), df_of("4H", 300)
    px = float(h4.close.iloc[-1])
    print("1) DWELL-ZÓNÁK (napin a short oldal = S8/S9; a long oldal és a 4H NEM validált)")
    print(dwell_view("Napi", d1)); print(dwell_view("4H", h4)); print()

    print("2) LIKVIDÁCIÓS CSOMÓK (FlowX, minden tőzsde)")
    try:
        j = fx._j("/api/liq-heatmap/BTCUSDT?format=compact&range=1h&resolution=900s")
        fr, lp = j["frames"][-1], float(j["latestPrice"])
        B = pd.DataFrame(fr["buckets"]); B["k"] = (B.priceBucket // 500) * 500
        up = B[(B.side == "short") & (B.priceBucket > lp) & (B.priceBucket < lp * 1.15)].groupby("k").estLiqUsd.sum()
        dn = B[(B.side == "long") & (B.priceBucket < lp) & (B.priceBucket > lp * 0.85)].groupby("k").estLiqUsd.sum()
        print("   fent (legnagyobb 500$-os sávok):", ", ".join(f"{k/1000:.1f}k {v/1e6:.0f}M$" for k, v in up.nlargest(5).sort_index().items()))
        print("   lent:", ", ".join(f"{k/1000:.1f}k {v/1e6:.0f}M$" for k, v in dn.nlargest(5).sort_index(ascending=False).items()))
        P = (2, 3, 5, 8, 10)
        lb = fx.liq_bands(pcts=P)
        print("   összesen fent/lent: " + " · ".join(f"±{k}% {lb[k][0]/1e6:.0f}/{lb[k][1]/1e6:.0f}M$" for k in P))
        # Chento (dec. 15.): nem csak ±2%-ot néz – azt, MELYIK sávgyűrűben van a fal (pl. 3–5%-nál sok lent = dip-vevők longjai)
        sh, prev = [], (0, 0, 0)
        for k in P:
            u, d = lb[k][0] - prev[1], lb[k][1] - prev[2]
            sh.append(f"{prev[0]}–{k}% {u/1e6:.0f}/{d/1e6:.0f}M$" + (" ▲" if u > 1.5 * d else " ▼" if d > 1.5 * u else ""))
            prev = (k, lb[k][0], lb[k][1])
        print("   sávgyűrűk fent/lent (▲ fent sokkal több, ▼ lent sokkal több; NEM validált): " + " · ".join(sh))
    except Exception as e:
        print("   hiba:", e)
    print()

    print("3) VALÓS LIKVIDÁCIÓ vs. ÁRMOZGÁS (24h)")
    try:
        lq = fx.liquidations_24h()
        chg = (px / float(h4.close.iloc[-7]) - 1) * 100
        print(f"   ár 24h {chg:+.1f}% · likvidált short {lq['shorts_liq']/1e6:.0f}M$ · long {lq['longs_liq']/1e6:.0f}M$")
        if chg > 3 and lq["shorts_liq"] < 300e6:
            print("   → emelkedés kevés short-likvidációval: GYENGE squeeze (Chento-olvasat)")
        if chg < -3 and lq["longs_liq"] < 300e6:
            print("   → esés kevés long-likvidációval: inkább spot-eladás, nem kényszer")
    except Exception as e:
        print("   hiba:", e)
    print()

    print("4) PÉNZÁRAMLÁS / POZICIONÁLÁS")
    try:
        e = fx.etf_btc(5)
        print(f"   ETF 5 nap {e['sum']/1e6:+.0f}M$ ({' / '.join(f'{f/1e6:+.0f}' for _, f, _ in e['last'])})"
              + ("  → < −1 Mrd$: medvés (validált, trendfüggő)" if e["sum"] < -1e9 else ("  → > +1 Mrd$: bikás (gyengébb)" if e["sum"] > 1e9 else "")))
        c = fx.cohort()
        print(f"   Smart money (HL ≥1M$ nyereség): nettó {c['net']/1e6:+.0f}M$ · {c['ns']} short / {c['nl']} long tárca (NEM validált)")
    except Exception as ex:
        print("   FlowX hiba:", ex)
    g = lambda p, **k: requests.get("https://www.okx.com" + p, params=k, timeout=15).json()["data"]
    ls = float(g("/api/v5/rubik/stat/contracts/long-short-account-ratio", ccy="BTC", period="5m")[0][1])
    fr_ = float(g("/api/v5/public/funding-rate", instId="BTC-USDT-SWAP")[0]["fundingRate"]) * 100
    t = g("/api/v5/rubik/stat/taker-volume", ccy="BTC", instType="CONTRACTS", period="1H")[:4]
    net4 = sum(float(x[2]) - float(x[1]) for x in t) / 1e6
    print(f"   OKX: L/S {ls:.2f} · funding {fr_:+.4f}% · taker 4h nettó {net4:+.0f}M$")
    try:   # FlowX Money Flow panel (headless böngésző) – bálna / közép / kisbefektető
        import json, re, subprocess
        r = subprocess.run(["node", os.path.join(HERE, "tools", "flowx_moneyflow.js")], capture_output=True, text=True, timeout=120)
        mf = json.loads(r.stdout.strip().splitlines()[-1])
        for tf in ("24h", "4h"):
            t = mf.get(tf, "")
            seg = re.findall(r"(Whales|Medium|Retail)[^|]*\|(?:[^|]*\|)?\s*((?:Very )?Bullish|(?:Very )?Bearish|Neutral)\s*\|\s*([−+-]?\$[\d.,]+[MBK]?)", t)
            if seg:
                print(f"   FlowX pénzáramlás {tf}: " + " · ".join(f"{a} {c} ({b})" for a, b, c in seg))
    except Exception as ex:
        print("   FlowX pénzáramlás nem olvasható:", type(ex).__name__)
    try:   # további FlowX-adatok (dec. 10-től)
        import datetime as _dt
        hu = lambda ms: (_dt.datetime.utcfromtimestamp(ms / 1000) + _dt.timedelta(hours=1)).strftime("%m-%d %H:%M")
        h = fx.hl_all()
        print(f"   HL ÖSSZES tárca: nettó {h['net']/1e6:+.0f}M$ (long {h['L']/1e6:.0f}M / short {h['S']/1e6:.0f}M) · "
              f"{h['nl']} long / {h['ns']} short tárca · nem realizált PnL {h['upnl']/1e6:+.0f}M$")
        sn = fx.snapshot()
        print(f"   FlowX pillanatkép: RSI {sn['rsi']} · trend-címke {sn['trend']} · ATR {sn['atr']:.0f} · L/S {sn['longShortRatio']:.2f} · 24h sáv {sn['low24h']:.0f}–{sn['high24h']:.0f}")
        print("   legnagyobb BTC-likvidációk 24h: " + " · ".join(
            f"{hu(e['ts'])} {e['p']:.0f} {e['v']/1e6:.1f}M$ {'short' if e['side']=='buy' else 'long'}" for e in fx.liq_events()))
        print("   likvidáció óránként (utolsó 6h, short/long M$): " + " · ".join(
            f"{hu(p['time'])[6:]} {p['buyVolume']/1e6:.0f}/{p['sellVolume']/1e6:.0f}" for p in fx.liq_series(6)))
        bk = fx.book_binance()
        print(f"   Binance könyv ({bk['lo']:.0f}–{bk['hi']:.0f}, kb. ±0,25%): vétel {bk['bid_usd']/1e6:.0f}M$ / eladás {bk['ask_usd']/1e6:.0f}M$")
    except Exception as ex:
        print("   FlowX kiegészítő adat hiba:", type(ex).__name__, ex)
    print()

    print("4a) FLOWX MÉLYELEMZÉS (funding tőzsdénként, CVD spot/perp tőzsdénként, likvidációk, hőtérkép 24h változás, orderbook-falak, ETF alaponként, profil)")
    try:
        import io, contextlib, flowx_deep
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            flowx_deep.main()
        print("\n".join("   " + l for l in buf.getvalue().splitlines()[1:]))
    except Exception as ex:
        print("   FlowX mélyelemzés hiba:", ex)
    print()

    print("4b) SMC-SZERKEZET (4H, OKX perp, swing L=3) – BOS/CHoCH, érvényes order blockok")
    d = watch.candles("BTC-USDT-SWAP", "4H", 300); d = d[d.confirm == 1].reset_index(drop=True)
    L = 3; ph = {i + L for i in range(L, len(d) - L) if d.h[i] == d.h[i - L:i + L + 1].max()}
    pl = {i + L for i in range(L, len(d) - L) if d.l[i] == d.l[i - L:i + L + 1].min()}
    lastH = lastL = trend = None; ev = []; obs = []
    for i in range(len(d)):
        if i in ph: lastH = i - L
        if i in pl: lastL = i - L
        if lastH is not None and d.c[i] > d.h[lastH]:
            ev.append((d.t[i], "CHoCH↑" if trend == "down" else "BOS↑", d.h[lastH])); trend = "up"
            j = i - 1
            while j > 0 and d.c[j] >= d.o[j]: j -= 1
            obs.append(("demand", d.t[j], d.l[j], max(d.o[j], d.c[j]))); lastH = None
        if lastL is not None and d.c[i] < d.l[lastL]:
            ev.append((d.t[i], "CHoCH↓" if trend == "up" else "BOS↓", d.l[lastL])); trend = "down"
            j = i - 1
            while j > 0 and d.c[j] <= d.o[j]: j -= 1
            obs.append(("supply", d.t[j], min(d.o[j], d.c[j]), d.h[j])); lastL = None
    for t, k, lv in ev[-3:]:
        print(f"   {t + pd.Timedelta(hours=1):%m-%d %H}h HU  {k} a {fmt(lv)} szinten")
    act = [o for o in obs if not ((o[0] == "demand" and (d.l[d.t > o[1]].min() < o[2])) or (o[0] == "supply" and (d.h[d.t > o[1]].max() > o[3])))]
    near = sorted(act, key=lambda o: abs((o[2] + o[3]) / 2 - px))[:4]
    print("   legközelebbi érvényes OB-k: " + ", ".join(f"{o[0]} {fmt(o[2])}–{fmt(o[3])}" for o in near))
    if lastH is not None:
        print(f"   CHoCH↑-hoz 4H záró kell {fmt(d.h[lastH])} fölött (utolsó swing-csúcs)")
    print()

    print("4b2) SZERKEZET 15m / 1H / 4H (tools/szerkezet.py; a záró ideje HU; NEM validált)")
    try:
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "szerkezet.py")], capture_output=True, text=True, timeout=60)
        print(r.stdout if r.returncode == 0 else "   HIBA: a szerkezet nem jött le")
    except Exception as ex:
        print("   szerkezet: HIBA", type(ex).__name__)

    print("4c) CHENTO SZINTJEI ÉS POZÍCIÓI (stream, az ő diszkrecionális szintjei, NEM validált – info)")
    print("   jan. 2. 16:57 (Discord, feltehetően Chento): 46,4k alatt maradva 44,3k a cél; előtte short squeeze 47,5k-ig")
    print("   jan. 1. 11:08 (kép): short-terv 51 278, stop 54 396, cél 40 703 (R:R 3,4); a képből nem derül ki, hogy teljesült-e; mérése −4,73% (kb. 51 240 → 48 810); vonalai változatlanok")
    print("   dec. 29. (stream): 50,6k fölött 57k-t (56,9k) várt, de a tippje lefelé szólt (48k alatti söprés); szerinte januárban lesz a mélypont")
    print("   dec. 28. 05:31 (kép): a dec. 22-i short (50 652) részleges zárása, „Take 15%”; mérése 50 647 → kb. 48 245 (−4,74%); következő vonala lent 47 860")
    print("   dec. 22. 23:31 (kép): tervezett short 50 652, stop 51 702, cél 43 381 · szintek fent 47 860 / 50 647 / 52 411 / 53 911 / 56 951, lent 46 362 / 44 275 / 41 967 / 40 700 · mérve: nincs él (n=52, +0,04R)")
    print("   dec. 22. (a kilövés előtt): short 45,6k-ról (a nagyobb láb), long 44,2k-ról · kulcsszint 44,2k · „max pain” 57k, utána új mélyek · V-alakú fordulatot nem vár")
    print("   dec. 16. (szerda): kulcsszint 44,2–44,3k – long csak elfogadás (záró) fölötte + elnyelés/volumen esetén · hedge-long limit 42,9k (Coinbase-en teljesült, utána BE-zárást javasolt)")
    print("   lent: 43k („zóna”), 40,7k a következő, ha nem fordul gyorsan · 30,8k „a végső kulcsszint” · max pain forgatókönyve felfelé: 57k")
    print("   pozíciói: fő long 41,6–41,8k · fő short-hedge 50,6k · nézete: hosszabb, kínzó oldalazás a sávban, mielőtt fordul")
    print("   dec. 7.: lent 45k / 40,7k, fent 50k / 52,4k / 53k · módszere: dwell-szintek + likviditás; hedge kulcsszinten, stop break-evenre")
    print()

    print("5) IDŐZÍTÉS")
    ny = dt.datetime.now(ZoneInfo("America/New_York"))
    op = ny.replace(hour=9, minute=30, second=0, microsecond=0)
    if ny > op + dt.timedelta(minutes=30) or ny.weekday() >= 5:
        op = op + dt.timedelta(days=1)
        while op.weekday() >= 5:
            op += dt.timedelta(days=1)
    hu = op.astimezone(ZoneInfo("Europe/Budapest"))
    print(f"   következő New York-i nyitás: {hu:%m-%d %H:%M} HU · Chento szerint 15–30 perc után fordul – MÉRVE NINCS ÉL (2023–26, n=1030), ne kereskedj rá")
    print("   nyitás előtti 1–1,5 óra: nagy szereplők pozicionálnak (Chento)")
    print("   hét napja: Chento szerint a szerda/csütörtök a hét közepi fordulat, a H/P kerülendő – MÉRVE NINCS ÉL (OKX napi 2018–26, n=466; 2025-10 óta a szerda inkább folytat)")
    try:
        from engine import macro
        fu = macro.futures_now() or {}
        s = " · ".join(f"{k} {v['last']:.1f} ({v['chg24']:+.2f}% 24h)" for k, v in fu.items())
        print(f"   makró (Chento: Nasdaq/S&P-korreláció, DXY↑ medvés – NEM validált): {s or 'nem jött adat'}"
              + ("" if "DXY" in fu else " · DXY: nincs adat"))
    except Exception as e:
        print(f"   makró: HIBA ({type(e).__name__}) – a Nasdaq/S&P adat nem jött le")
    print()
    print("0b) FLOWX ÚJDONSÁG-ELLENŐRZÉS (új végpont / menüpont a nyilvános oldalakon; 6 óránként frissül)")
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
        import flowx_discover
        flowx_discover.main()
    except Exception as e:
        print("   hiba:", str(e)[:150])
    print("   Chento/FlowX-lista: docs/CHENTO_FLOWX.md – minden elem a fenti blokkokban van, vagy ott jelölve, miért nincs")
    print()

    print("6) VALIDÁLT SETUPOK (watch.py) – ezekre van Telegram-riasztás")
    os.environ["WATCH_NO_NOTIFY"] = "1"
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        watch.main()
    out = buf.getvalue().splitlines()
    print("\n".join("   " + l for l in out[:3] if l.strip()))
    for l in out:
        if l.startswith("• "):
            print("   " + l)


if __name__ == "__main__":
    main()
