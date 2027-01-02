#!/usr/bin/env python3
"""Hourly setup watcher: checks the trade triggers in watch_levels.yaml on CLOSED 1H candles
and prints RIASZTÁS (alert) with the full data snapshot when every condition of a setup is met.

Exit code 0 = no alert, 10 = alert. Usage: python3 watch.py
Only rule-based; 'all conditions met' is NOT a guarantee (see STATE.md validation table).
"""
import datetime as dt
import os
import sys

import pandas as pd
import requests
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PUSH, DATA = [], []   # a Telegramra menő rövid, akció-első üzenetek
sys.path.insert(0, HERE)
OKX = "https://www.okx.com"


def _get(path, **params):
    for _ in range(3):
        try:
            return requests.get(OKX + path, params=params, timeout=20).json()["data"]
        except Exception:
            pass
    return []


def candles(inst, bar, limit=300):
    d = _get("/api/v5/market/candles", instId=inst, bar=bar, limit=limit)
    df = pd.DataFrame([r[:9] for r in d], columns=["t", "o", "h", "l", "c", "v", "vc", "vq", "confirm"])
    df[["o", "h", "l", "c", "vq"]] = df[["o", "h", "l", "c", "vq"]].astype(float)
    df["t"] = pd.to_datetime(df.t.astype("int64"), unit="ms")
    df["confirm"] = df.confirm.astype(int)
    return df.sort_values("t").reset_index(drop=True)


def candles_before(inst, bar, end, n_req=4):
    """Visszajátszáshoz: lezárt gyertyák az `end` (UTC) időpont ELŐTT, history-candles-ből."""
    rows, after = [], str(int(pd.Timestamp(end).timestamp() * 1000))
    for _ in range(n_req):
        d = _get("/api/v5/market/history-candles", instId=inst, bar=bar, limit=100, after=after)
        if not d:
            break
        rows += d
        after = d[-1][0]
    df = pd.DataFrame([r[:9] for r in rows], columns=["t", "o", "h", "l", "c", "v", "vc", "vq", "confirm"])
    df[["o", "h", "l", "c", "vq"]] = df[["o", "h", "l", "c", "vq"]].astype(float)
    df["t"] = pd.to_datetime(df.t.astype("int64"), unit="ms")
    df["confirm"] = df.confirm.astype(int)
    return df.sort_values("t").drop_duplicates("t").reset_index(drop=True)


def wavetrend(df):
    ap = (df.h + df.l + df.c) / 3
    esa = ap.ewm(span=10, adjust=False).mean()
    d = (ap - esa).abs().ewm(span=10, adjust=False).mean()
    wt1 = ((ap - esa) / (0.015 * d)).ewm(span=21, adjust=False).mean()
    return wt1, wt1.rolling(4).mean()


def fmt(x):
    return f"{x:,.0f}".replace(",", " ")


def main():
    cfg = yaml.safe_load(open(os.environ.get("WATCH_LEVELS") or os.path.join(HERE, "watch_levels.yaml")))
    until = os.environ.get("WATCH_UNTIL")  # replay/test: e.g. "2026-11-26 00:00" (UTC open time of last closed 1H)
    ecfg = yaml.safe_load(open(os.path.join(HERE, "config.yaml")))
    now = dt.datetime.now(dt.timezone.utc)
    if os.environ.get("WATCH_NOW"):   # visszajátszás: "2026-12-04 20:03" (UTC)
        now = pd.Timestamp(os.environ["WATCH_NOW"]).tz_localize("UTC").to_pydatetime()

    perp3 = candles("BTC-USDT-SWAP", "1H", 300)
    perp = perp3.tail(100).reset_index(drop=True)
    c11 = perp3[perp3.confirm == 1]                       # S11: hosszabb 1H ablak (72 órás korábbi jelek + ATR/forgalom-átlag)
    if os.environ.get("WATCH_NOW"):
        wn1 = pd.Timestamp(os.environ["WATCH_NOW"])
        if perp3.t.iloc[0] > wn1 - pd.Timedelta(hours=130):
            c11 = candles_before("BTC-USDT-SWAP", "1H", wn1, 2)
        c11 = c11[c11.t + pd.Timedelta(hours=1) <= wn1]
    closed = perp[perp.confirm == 1].reset_index(drop=True)
    if until:
        closed = closed[closed.t <= pd.Timestamp(until)].reset_index(drop=True)
    if until:
        c11 = c11[c11.t <= pd.Timestamp(until)]
    c11 = c11.tail(150).reset_index(drop=True)
    last = closed.iloc[-1]
    price = float(perp.iloc[-1].c)
    spot = candles("BTC-USDT", "1H", 300)
    spot_c = spot[spot.confirm == 1].reset_index(drop=True)
    if until:
        spot_c = spot_c[spot_c.t <= pd.Timestamp(until)].reset_index(drop=True)
    wt1, wt2 = wavetrend(spot_c)
    wt_green = wt1.iloc[-1] > wt2.iloc[-1] and wt1.iloc[-2] <= wt2.iloc[-2]
    wt_green_low = wt_green and wt1.iloc[-1] < -53
    p4 = candles("BTC-USDT-SWAP", "4H", 100)
    p4 = p4[p4.confirm == 1].reset_index(drop=True)
    if os.environ.get("WATCH_NOW"):
        wn4 = pd.Timestamp(os.environ["WATCH_NOW"])
        if p4.t.iloc[0] > wn4 - pd.Timedelta(days=17):        # régi időpont → mélyebb 4H történet
            p4 = candles_before("BTC-USDT-SWAP", "4H", wn4, 2)
        p4 = p4[p4.t + pd.Timedelta(hours=4) <= wn4].reset_index(drop=True)
    w4 = candles("BTC-USDT", "4H", 300)
    w4 = w4[w4.confirm == 1].reset_index(drop=True)
    w41, w42 = wavetrend(w4)

    day = candles("BTC-USDT", "1Dutc", 300)
    day = day[day.confirm == 1].reset_index(drop=True)
    if os.environ.get("WATCH_NOW"):
        wn = pd.Timestamp(os.environ["WATCH_NOW"])
        if day.t.iloc[0] > wn - pd.Timedelta(days=260):      # régi időpont → mélyebb történet kell
            day = candles_before("BTC-USDT", "1Dutc", wn, 4)
        day = day[day.t + pd.Timedelta(days=1) <= wn].reset_index(drop=True)
    sma200 = day.c.rolling(200).mean().iloc[-1]
    e50, e200 = day.c.ewm(span=50).mean().iloc[-1], day.c.ewm(span=200).mean().iloc[-1]
    bear = day.c.iloc[-1] < sma200 and e50 < e200
    low60 = day.l.iloc[-60:].min()
    above_low = (price / low60 - 1) * 100
    atr_d = (day.h - day.l).rolling(14).mean().iloc[-1]
    # 20 hetes mozgóátlag (csak LEZÁRT hetek, vasárnapi záró) – méretszabályhoz (mérés: PLAYBOOK, dec. 11.)
    _wk = day.set_index("t").c.resample("W-SUN").last()
    _wk = _wk[_wk.index + pd.Timedelta(days=1) <= day.t.iloc[-1] + pd.Timedelta(days=1)]
    w20 = float(_wk.rolling(20).mean().iloc[-1]) if len(_wk) >= 20 else float("nan")
    w20_dist = (day.c.iloc[-1] / w20 - 1) * 100 if w20 == w20 else 0.0

    ls_rows = _get("/api/v5/rubik/stat/contracts/long-short-account-ratio", ccy="BTC", period="5m")
    ls = float(ls_rows[0][1]) if ls_rows else float("nan")
    ls_1h = [round(float(r[1]), 2) for r in _get("/api/v5/rubik/stat/contracts/long-short-account-ratio",
                                                 ccy="BTC", period="1H")[:6]]
    oi = _get("/api/v5/rubik/stat/contracts/open-interest-history", instId="BTC-USDT-SWAP", period="1H", limit=7)
    oi_v = [float(r[3]) / 1e6 for r in oi]
    oi_chg = (oi_v[0] / oi_v[-1] - 1) * 100 if len(oi_v) > 1 else float("nan")
    fr = _get("/api/v5/public/funding-rate", instId="BTC-USDT-SWAP")
    funding = float(fr[0]["fundingRate"]) * 100 if fr else float("nan")

    extra = {}
    try:
        from engine import realflow as rf, oimap as om
        extra["cb"] = rf.coinbase_premium("BTC")
        extra["abs"] = rf.absorption("BTC")
        extra["oimap"] = om.build(ecfg)
    except Exception as e:  # best effort: alerts still work without these
        extra["err"] = str(e)

    # ---- önellenőrzés: ha egy setupnak nincs elég adata, HANGOS hiba (nem csendes kimaradás) ----
    need = {"sweep_hi2d_1h": ("1H", len(closed), 61), "impulse_dn_1h": ("1H", len(c11), 98), "break_lo7_4h": ("4H", len(p4), 44), "sweep_hi7_4h": ("4H", len(p4), 50), "retest_lo7_4h": ("4H", len(p4), 62),
            "break_low_4h": ("4H", len(p4), 2), "reclaim_up": ("1H", len(closed), 7),
            "reject_down": ("1H", len(closed), 7)}
    errs = [f"{n}: {need[st['type']][0]} adat {need[st['type']][1]} < {need[st['type']][2]}"
            for n, st in cfg["setups"].items() if st["type"] in need and need[st["type"]][1] < need[st["type"]][2]]
    if len(day) < 61:
        errs.append(f"napi adat {len(day)} < 61")
    if errs:
        PUSH.append("⚠ FIGYELŐ HIBA – egyes setupok NEM tudnak jelezni:\n" + "\n".join(errs))

    cr = cfg["crowd"]
    lb = int(cfg.get("lookback_bars", 6))
    win = closed.iloc[-lb:]
    alerts, notes = [], []

    def first_close_after_touch(touch_hi=None, touch_lo=None, close_below=None, close_above=None):
        """True if the LAST closed candle is the first close back through the level after a touch in the window."""
        idx = None
        for i in range(len(win) - 1, -1, -1):
            r = win.iloc[i]
            if (touch_hi is not None and r.h >= touch_hi) or (touch_lo is not None and r.l <= touch_lo):
                idx = i
                break
        if idx is None:
            return False, None
        seg = win.iloc[idx:]
        for j in range(len(seg)):
            r = seg.iloc[j]
            ok = (close_below is not None and r.c < close_below) or (close_above is not None and r.c > close_above)
            if ok:
                return j == len(seg) - 1, seg
        return False, seg

    sample = os.environ.get("WATCH_SAMPLE")  # e.g. S1 → render that setup's message as a sample
    pos = cfg.get("position") or {}
    events = [(pd.Timestamp(e["t"]), float(e.get("window_h", 2)), e["name"]) for e in (cfg.get("events") or [])]
    cbp = (extra.get("cb") or {}).get("bp")
    absd = extra.get("abs") or {}

    def checklist(name, st, why):
        side = st["side"]
        if sample == name:
            entry = {"reject_down": st.get("close_below", 0) - 100, "break_down": st.get("level", 0),
                     "reclaim_up": sum(st.get("entries", [0])) / max(len(st.get("entries", [1])), 1),
                     "breakout_retest": st.get("level", 0),
                     "ema20_reclaim_1d": float(day.c.ewm(span=20).mean().iloc[-1]),
                     "sweep_hi7_4h": float(p4.h.iloc[-43:-1].max()) - 100,
                     "sweep_hi2d_1h": float(closed.h.iloc[-54:-6].max()) - 100,
                     "impulse_dn_1h": float(last.c),
                     "dwell_flip_dn_1d": float(day.c.iloc[-1]), "dwell_reject_dn_1d": float(day.c.iloc[-1]),
                     "capit_retest": float(day.l.iloc[-60:].min()) * 1.03,
                     "break_lo7_4h": (p4.l.iloc[-43:-1].min() if len(p4) > 43 else 0) - 100,
                     "retest_lo7_4h": st.get("stop", 0) / 1.01 - 100,
                     "break_low_4h": low60 * (1 + st.get("above_low_pct", 0.85) / 100) - 100}[st["type"]]
        elif st["type"] in ("break_low_4h", "break_lo7_4h", "retest_lo7_4h", "sweep_hi7_4h") and len(p4):
            entry = float(p4.c.iloc[-1])          # a setup saját 4H záró ára
        elif st["type"] == "impulse_dn_1h":
            entry = float(c11.c.iloc[-1])
        elif st["type"] == "capit_retest" and "entries" in st:
            entry = float(st["entries"][0])
        elif st["type"] in ("ema20_reclaim_1d", "dwell_flip_dn_1d", "dwell_reject_dn_1d") and len(day):
            entry = float(day.c.iloc[-1])         # a napi záró ár
        else:
            entry = float(last.c)
        if sample == name and st["type"] == "capit_retest":
            Lm = float(day.l.iloc[-60:].min())
            st = dict(st, stop=Lm * 0.95, targets=[entry + (entry - Lm * 0.95), entry + 2 * (entry - Lm * 0.95)])
        if sample == name and st["type"] in ("dwell_flip_dn_1d", "dwell_reject_dn_1d"):
            st = dict(st, stop=entry * 1.05, targets=[entry * 0.95, entry * 0.90])
        if sample == name and st["type"] in ("sweep_hi2d_1h", "impulse_dn_1h"):
            st = dict(st, stop=entry * 1.02, targets=[entry * 0.98, entry * 0.96])
        if sample == name and st["type"] == "sweep_hi7_4h":
            st = dict(st, stop=entry * 1.025, targets=[entry * 0.975, entry * 0.95])
        if sample == name and st["type"] == "ema20_reclaim_1d":
            st = dict(st, stop=entry * 0.88, targets=[entry * 1.12, entry * 1.24])
        if "stop_pct" in st:   # entry-relatív stop/cél (a backtest így mérte)
            sgn = 1 if side == "short" else -1
            stop = entry * (1 + sgn * st["stop_pct"] / 100)
            tg = [entry * (1 - sgn * p / 100) for p in st["target_pcts"]]
        else:
            stop, tg = st["stop"], st["targets"]
        risk = abs(entry - stop)
        rrs = [abs(t - entry) / risk if risk else 0 for t in tg]
        K, M = [], []  # (ok, label)
        # Tömeg L/S: dec. 2-i újravalidálás szerint gyenge, trend-függő él → NEM blokkol, csak a méretet felezi.
        crowd_ok = ls > cr["ls_short_min"] if side == "short" else ls <= cr["ls_long_max"]
        crowd_txt = (f"tömeg L/S {ls:.2f} " + ((f"> {cr['ls_short_min']}" if side == "short" else f"≤ {cr['ls_long_max']}")
                     if crowd_ok else (f"≤ {cr['ls_short_min']}" if side == "short" else f"> {cr['ls_long_max']}"))
                     + (" – mellette" if crowd_ok else " – ellene → FÉL méret") + " (info, gyenge él)")
        K.append((round(max(rrs), 2) >= 2.0, f"R:R ≥ 2 (most {' / '.join(f'{r:.1f}' for r in rrs)})"))
        # 5. szabály (dec. 7-től): ellentétes nyitott pozíció mellett HEDGE engedélyezett, ha mindkét lábnak
        # saját stopja van és az összkockázat ≤ 2R (hedge mód a tőzsdén). Nem tilt, csak jelöl.
        opp = pos.get("side") and pos.get("side") != side
        hedge_ok = (not opp) or (not st.get("experimental"))      # ritkán: kísérleti setup NEM lehet hedge-láb
        K.append((hedge_ok, "nincs ellentétes nyitott pozíció" if not opp
                  else (f"HEDGE: nyitott {pos['side'].upper()} mellett külön lábként (saját stop, összkockázat ≤ 2R)" if hedge_ok
                        else f"nyitott {pos['side'].upper()} mellett kísérleti setup nem lehet hedge-láb")))
        ev = [n for t, w, n in events if abs((now - t.tz_localize("UTC")).total_seconds()) <= w * 3600]
        K.append((not ev, "nincs esemény-ablak" if not ev else f"esemény-ablak: {', '.join(ev)}"))
        # dec. 21.: a felhasználó döntése – Telegram CSAK A-szintű setupra (S4, S5, S8: mért átlag ≥ +0,5R).
        # A B/C-szintű árfeltétel a kézi futásban látszik („NEM tökéletes: …-szintű”), de push nem megy.
        # dec. 22.: a felhasználó kérése – „minden szintről jöjjön riasztás” → alert_tiers: [A, B, C] (watch_levels.yaml)
        tier = str(st.get("tier", "A"))
        at = [str(x) for x in cfg.get("alert_tiers", ["A"])]
        tier_txt = {"A": "A-szint (mért átlag ≥ +0,5R)", "B": "B-szint (+0,3–0,4R, gyengébb él)",
                    "C": "C-szint (≤ +0,2R vagy kísérleti – leggyengébb él)"}.get(tier, tier)
        K.append((tier in at, tier_txt if tier in at else f"{tier_txt} – Telegram kikapcsolva (alert_tiers: {', '.join(at)})"))
        if st.get("experimental"):
            K.append((True, f"🧪 KÍSÉRLETI setup – {st.get('leverage', 'fél méret, 1x')}"))
        else:
            K.append((st.get("validated", True), "validált setup-típus" if st.get("validated", True)
                      else "NEM validált setup-típus"))
        # Coinbase-prémium: dec. 3-i újravalidálás (100 nap) szerint nincs stabil éle → csak INFO, nem blokkol.
        if cbp is None:
            cb_txt = "Coinbase-prémium nem elérhető"
        else:
            cb_txt = f"Coinbase-prémium {cbp:+.1f} bp (info, nincs stabil éle)"
        state = absd.get("state", "?")
        against = "ELNYELÉS" if side == "short" else "ELOSZTÁS"
        M.append((state != against, f"elnyelés-detektor: {state} (nem ellene)" if state != against
                  else f"elnyelés-detektor: {state} – ELLENE"))
        dist = (entry / low60 - 1) * 100   # a belépési ár távolsága a 60 napos mélytől
        rb = st.get("regime_band", [5, 12])   # medvében ebben a sávban (a 60n mélytől, %) a short tilos
        mr = bear and rb[0] <= dist <= rb[1] and not st.get("skip_regime")
        if side == "short" and st.get("skip_regime"):
            M.append((True, f"regime-szűrő nem vonatkozik erre a setupra (a mérés szerint az 5–12%-os sávban is pozitív); belépő {dist:.1f}%"))
        elif side == "short":
            M.append((not mr, f"regime: a belépő {dist:.1f}%-kal a 60n mély fölött"
                      + (f" – medvében a {rb[0]}–{rb[1]}%-os sáv ELLENE (mérve)" if mr else "")))
        else:
            M.append((True, f"regime: {'medve' if bear else 'nem medve'}, a belépő {dist:.1f}%-kal a 60n mély fölött"))
        perfect = all(o for o, _ in K) and all(o for o, _ in M)
        failed = [l for o, l in K + M if not o]
        half = []
        if not crowd_ok:
            half.append("a tömeg ellene")
        if st.get("experimental"):
            half.append("kísérleti setup")
        if side == "short" and w20_dist < -20:
            half.append(f"az ár {w20_dist:.0f}%-kal a 20 hetes MA alatt: shortnál +0,11R vs +0,29R, 14 napon belül átl. +13% felfelé kitérés")
        risk_pct = "0,5–1%" if half else "1–2%"
        size = (f"FÉL méret ({'; '.join(half)})" if half else "terv szerinti méret") + \
               f" · kockázat: számla {risk_pct}-a ÷ stop% = pozícióméret"
        tag = "MINTA – NEM VALÓS JEL · " if sample == name else ""
        lines = [f"{'✅ TÖKÉLETES' if perfect else '⚠ NEM tökéletes'} · {tag}{name} {side.upper()} — {st['desc']}",
                 f"   trigger: {why}",
                 f"   belépő ~{fmt(entry)} · stop {fmt(stop)} ({risk / entry * 100:.1f}%) · célok "
                 + " / ".join(fmt(t) for t in tg) + f" · {size}, {st.get('leverage', '5x (20x esetén fél pozíció)')}",
                 "   KÖTELEZŐ:"] + [f"     {'✓' if o else '✗'} {l}" for o, l in K] + \
                ["   MEGERŐSÍTŐ:"] + [f"     {'✓' if o else '✗'} {l}" for o, l in M] + \
                ["   INFO:", f"     {'✓' if crowd_ok else '•'} {crowd_txt}", f"     • {cb_txt}"] + \
                ["   SZABÁLYOK: stop a csomó MÖGÖTT, nem mozdítjuk · T1-nél 50% zárás + stop break-evenre · "
                 "csak lezárt 1H gyertya számít"]
        # ---- egyértelmű Telegram-üzenet (akció elöl) ----
        is4h = st["type"] in ("break_low_4h", "break_lo7_4h", "retest_lo7_4h", "sweep_hi7_4h")
        is1d = st["type"] in ("ema20_reclaim_1d", "dwell_flip_dn_1d", "dwell_reject_dn_1d")
        if is1d and len(day):
            bar_close = day.iloc[-1].t + pd.Timedelta(days=1)
        elif is4h and len(p4):
            bar_close = p4.iloc[-1].t + pd.Timedelta(hours=4)
        else:
            bar_close = last.t + pd.Timedelta(hours=1)
        valid_until = bar_close + pd.Timedelta(hours=12 if is1d else (4 if is4h else 1)) + pd.Timedelta(hours=1)   # HU = UTC+1
        e_lim = (2 * stop + tg[-1]) / 3            # ezen túl a T2-ig számolt R:R < 2
        if side == "short":
            e_lim = min(e_lim, entry * 0.997)       # legalább 0,3% csúszás engedett
            entry_txt = f"{fmt(entry)} vagy MAGASABB   (ne lépj be {fmt(e_lim)} ALATT)"
            act = "🔴 SHORT NYITÁS MOST" + ("  🧪 KÍSÉRLETI" if st.get("experimental") else "")
        else:
            e_lim = max(e_lim, entry * 1.003)
            entry_txt = f"{fmt(entry)} vagy ALACSONYABB   (ne lépj be {fmt(e_lim)} FÖLÖTT)"
            act = "🟢 LONG NYITÁS MOST" + ("  🧪 KÍSÉRLETI" if st.get("experimental") else "")
        lines.append(f"   BELÉPŐ-HATÁR: {entry_txt} · érvényes {valid_until:%H:%M}-ig (HU)")   # dec. 24.: kézi futásnál is innen vegyük, ne fejből
        pct = lambda x: f"{(x / entry - 1) * 100:+.1f}%"
        msg = "\n".join([
            ("🧪 MINTA – NEM VALÓS JEL\n" if sample == name else "") + f"{act}  ({name})",
            "",
            f"Belépő:  {entry_txt}",
            f"Stop:    {fmt(stop)}  ({pct(stop)})  – fix, NEM mozdítjuk",
            f"T1:      {fmt(tg[0])}  ({pct(tg[0])})  → zárd a pozíció FELÉT, a stopot húzd a belépőre",
            f"T2:      {fmt(tg[-1])}  ({pct(tg[-1])})  → zárd a maradékot",
            f"Méret:   {st.get('leverage', '5x')} · {size}" + ("  · ⚖ HEDGE-LÁB: a nyitott ellentétes pozíciót NE zárd, mindkettő a saját stopjával fut (hedge mód)" if (pos.get('side') and pos.get('side') != side) else ""),
            f"Max tőkeáttétel: {max(1, int(100 / (2 * atr_d / entry * 100)))}x  (napi átlagmozgás {atr_d / entry * 100:.1f}% – a pozíciónak ennek 2×-ét bírnia kell likvidálás nélkül)",
            f"Érvényes: {valid_until:%H:%M}-ig (magyar idő). Ha addig nem léptél be, vagy az ár előbb a stopot éri el → KIHAGYJUK.",
            "",
            f"Miért: {why}",
            f"Mért eredmény: {st.get('stats', 'n/a')}",
            "Ellenőrizve: " + " · ".join(("✓ " if o else "✗ ") + l.split(" (")[0] for o, l in K + M),
        ])
        if perfect or sample == name:
            PUSH.append(msg)
        return dict(perfect=perfect, failed=failed, text="\n".join(lines))

    for name, s in cfg["setups"].items():
        side, typ = s["side"], s["type"]
        fired, why = False, ""
        if typ == "reject_down":
            ev, seg = first_close_after_touch(touch_hi=s["touch"], close_below=s["close_below"])
            if ev and seg is not None and seg.h.max() < s["stop"]:
                fired, why = True, f"érintés {fmt(seg.h.max())}, 1H záró {fmt(last.c)} < {fmt(s['close_below'])}"
        elif typ == "break_down":
            prev = closed.iloc[-2]
            if last.c < s["level"] <= prev.c:
                fired, why = True, f"1H záró {fmt(last.c)} < {fmt(s['level'])} (előző {fmt(prev.c)})"
        elif typ == "break_low_4h":
            lvl = low60 * (1 + s.get("above_low_pct", 0.85) / 100)
            def lvl_at(t):   # az adott 4H gyertya napján érvényes (előző 60 nap) mély-szint
                dd = day[day.t < t.normalize()]
                return dd.l.iloc[-60:].min() * (1 + s.get("above_low_pct", 0.85) / 100)
            if len(p4) >= 2:
                a, b = p4.iloc[-1], p4.iloc[-2]
                fresh = (now.replace(tzinfo=None) - (a.t + pd.Timedelta(hours=4))) < pd.Timedelta(minutes=65)
                prior = [k for k in range(1, len(p4) - 1) if p4.c.iloc[k] < lvl_at(p4.t.iloc[k]) <= p4.c.iloc[k - 1]]
                if fresh and a.c < lvl <= b.c and prior:
                    notes.append(f"{name}: árfeltétel teljesült, de az előző S4-letörés óta nem telt el 10 nap "
                                 f"({p4.t.iloc[prior[-1]] + pd.Timedelta(hours=5):%m-%d %H}h HU) → a tesztelt definíción kívül")
                elif fresh and a.c < lvl <= b.c:
                    fired, why = True, (f"4H záró {fmt(a.c)} < {fmt(lvl)} (60n mély {fmt(low60)} +{s.get('above_low_pct', 0.85)}%), "
                                        f"előző 4H {fmt(b.c)}")
        elif typ == "break_lo7_4h":
            if len(p4) >= 44:
                a, b = p4.iloc[-1], p4.iloc[-2]
                lo7 = p4.l.iloc[-43:-1].min()          # az utolsó lezárt 4H előtti 7 nap (42 gyertya) mélye
                fresh = (now.replace(tzinfo=None) - (a.t + pd.Timedelta(hours=4))) < pd.Timedelta(minutes=65)
                n4 = len(p4)
                prior = [k for k in range(max(43, n4 - 7), n4 - 1)
                         if p4.c.iloc[k] < p4.l.iloc[k - 42:k].min() <= p4.c.iloc[k - 1]]
                if fresh and a.c < lo7 <= b.c and prior:
                    notes.append(f"{name}: árfeltétel teljesült, de 24 órán belül volt már S5-letörés "
                                 f"({p4.t.iloc[prior[-1]] + pd.Timedelta(hours=5):%m-%d %H}h HU) → a tesztelt definíción kívül")
                elif fresh and a.c < lo7 <= b.c:
                    fired, why = True, f"4H záró {fmt(a.c)} < 7 napos mély {fmt(lo7)} (előző 4H {fmt(b.c)})"
        elif typ == "retest_lo7_4h":
            # az utolsó 18 lezárt 4H-n belül volt 7 napos mély letörés; most az ár visszament a letört szintig,
            # és a 4H záró ismét alatta van (az első ilyen). Stop: max(csúcs, szint) +1%, célok 1R / 2R.
            fresh = len(p4) > 0 and (now.replace(tzinfo=None) - (p4.iloc[-1].t + pd.Timedelta(hours=4))) < pd.Timedelta(minutes=65)
            if fresh and len(p4) >= 62:
                n = len(p4)
                for k in range(n - 2, max(n - 20, 43), -1):           # a letörés-gyertya indexe
                    lo7k = p4.l.iloc[k - 42:k].min()
                    if p4.c.iloc[k] < lo7k <= p4.c.iloc[k - 1]:
                        seg = p4.iloc[k + 1:]
                        hits = [j for j in range(len(seg)) if seg.h.iloc[j] >= lo7k * 0.998 and seg.c.iloc[j] < lo7k]
                        if hits and hits[0] == len(seg) - 1:
                            a = seg.iloc[-1]
                            stp = max(a.h, lo7k) * 1.01
                            rk = stp - a.c
                            s = dict(s, stop=stp, targets=[a.c - rk, a.c - 2 * rk])
                            fired, why = True, (f"visszateszt: letört 7n mély {fmt(lo7k)} ({p4.t.iloc[k] + pd.Timedelta(hours=5):%m-%d %H}h HU), "
                                                f"4H csúcs {fmt(a.h)}, záró vissza alá {fmt(a.c)}")
                        break
        elif typ == "sweep_hi7_4h":
            # a 4H gyertya a 7 napos csúcs fölé szúr, majd alatta zár (előző záró a csúcs közelében/felett);
            # stop a söprés csúcsa +0,5%, célok 1R/2R. A regime-pont kiszűri az 5–12%-os sávot.
            if len(p4) >= 50:
                a, b = p4.iloc[-1], p4.iloc[-2]
                hi7 = p4.h.iloc[-43:-1].max()
                fresh = (now.replace(tzinfo=None) - (a.t + pd.Timedelta(hours=4))) < pd.Timedelta(minutes=65)
                n4 = len(p4)
                prior = [k for k in range(max(43, n4 - 7), n4 - 1)
                         if p4.h.iloc[k] > p4.h.iloc[k - 42:k].max() and p4.c.iloc[k] < p4.h.iloc[k - 42:k].max()
                         and p4.c.iloc[k - 1] >= p4.h.iloc[k - 42:k].max() * 0.995]
                if fresh and a.h > hi7 and a.c < hi7 and b.c >= hi7 * 0.995:
                    if prior:
                        notes.append(f"{name}: árfeltétel teljesült, de 24 órán belül volt már ilyen jel → a tesztelt definíción kívül")
                    else:
                        stp = p4.h.iloc[-3:].max() * 1.005
                        rk = stp - a.c
                        s = dict(s, stop=stp, targets=[a.c - rk, a.c - 2 * rk])
                        fired, why = True, f"söprés a 7 napos csúcs ({fmt(hi7)}) fölé: csúcs {fmt(a.h)}, 4H záró vissza alá {fmt(a.c)}"
        elif typ == "capit_retest":
            # KÍSÉRLETI (n=5): kapituláció (≥40% esés a 30 napos csúcsról, napi mély) → ≥10% felpattanás →
            # ELSŐ visszatérés a mély +3%-áig (1H gyertya). Limit a zónában, stop a mély −5%, célok 1R/2R.
            if len(day) >= 70:
                dd = day.iloc[-60:].reset_index(drop=True)
                k = int(dd.l.idxmin()); L = float(dd.l[k])
                peak = float(day.h.iloc[max(0, len(day) - 60 + k - 30):len(day) - 60 + k + 1].max())
                after_d = dd.iloc[k + 1:]
                if (L / peak - 1) <= -0.40 and len(after_d) and after_d.h.max() >= L * 1.10:
                    t_low = dd.t[k]
                    hrs = closed[closed.t > t_low + pd.Timedelta(days=1)]
                    zone_hi = L * 1.03
                    # a felpattanás (≥10%) utáni első zónaérintés legyen a MOSTANI lezárt 1H gyertya
                    bounced = hrs.h.cummax() >= L * 1.10
                    touch = hrs[bounced & (hrs.l <= zone_hi)]
                    if len(touch) and touch.index[0] == closed.index[-1] and last.l > L * 0.95:
                        e = zone_hi
                        stp = L * 0.95
                        rk = e - stp
                        s = dict(s, stop=stp, targets=[e + rk, e + 2 * rk], entries=[e])
                        fired, why = True, (f"kapituláció: mély {fmt(L)} ({(L/peak-1)*100:.0f}% a csúcsról), felpattanás "
                                            f"{(after_d.h.max()/L-1)*100:.0f}%, most visszateszt: 1H mély {fmt(last.l)} ≤ {fmt(zone_hi)}")
        elif typ in ("dwell_flip_dn_1d", "dwell_reject_dn_1d"):
            # Chento-szabály, napi: a dwell-blokkokat az utolsó lezárt nap NÉLKÜL építjük (200 nap)
            if len(day) >= 202:
                from engine import dwell as _dwm
                w = day.iloc[-201:-1].rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "vq": "volume"})
                rb = _dwm.build(w, ecfg)
                a, pv = day.iloc[-1], day.iloc[-2]
                fresh = (now.replace(tzinfo=None) - (a.t + pd.Timedelta(days=1))) < pd.Timedelta(minutes=65)
                for b in ([] if rb.get("empty") else rb["blocks"]):
                    lo, hi = b["lo"], b["hi"]
                    if typ == "dwell_flip_dn_1d" and pv.c > hi and a.c < lo:
                        stp = hi * 1.005; why_ = f"napi záró {fmt(a.c)} a dwell-blokk ({fmt(lo)}–{fmt(hi)}) ALÁ billent (flip↓)"
                    elif typ == "dwell_reject_dn_1d" and pv.c < lo and a.h >= lo and a.c < lo:
                        stp = max(a.h, hi) * 1.005; why_ = f"napi gyertya belekapott a dwell-blokkba ({fmt(lo)}–{fmt(hi)}) alulról, alatta zárt (reject↓)"
                    else:
                        continue
                    if fresh:
                        rk = stp - a.c
                        s = dict(s, stop=stp, targets=[a.c - rk, a.c - 2 * rk])
                        fired, why = True, why_
                    break
        elif typ == "sweep_hi2d_1h":
            # a 2 napos (48 db 1H) csúcs fölé söpör az utolsó 6 órában, és MOST zár először vissza alá (1H);
            # stop a söprés csúcsa + 1×ATR(1H), célok 1R/2R. Medvében csak >12%-kal a 60n mély fölött pozitív.
            def _s10(cc):
                hh = cc.h.iloc[-54:-6].max()
                ww = cc.iloc[-6:]
                return bool((ww.h > hh * 1.001).any() and cc.c.iloc[-1] < hh and cc.c.iloc[-2] >= hh * 0.998)
            if len(closed) >= 61:
                Hh = closed.h.iloc[-54:-6].max()
                w6 = closed.iloc[-6:]
                atr1 = (closed.h - closed.l).rolling(14).mean().iloc[-1]
                # dec. 13: a 0,998-as tűrés miatt ugyanaz a söprés 3 egymást követő órában is jelzett
                # (48 231 → 48 195 → 47 668) → 3 riasztás, 3 belépés. Ha az ELŐZŐ gyertyán már teljesült, nem jelez újra.
                if _s10(closed) and not _s10(closed.iloc[:-1]):
                    stp = w6.h.max() + atr1
                    rk = stp - last.c
                    s = dict(s, stop=stp, targets=[last.c - rk, last.c - 2 * rk])
                    fired, why = True, f"söprés a 2 napos csúcs ({fmt(Hh)}) fölé: csúcs {fmt(w6.h.max())}, 1H záró vissza alá {fmt(last.c)}"
        elif typ == "impulse_dn_1h":
            # S11 (2027. jan. 2., KÍSÉRLETI; tools/bt_kimaradt.py H3s): 1H gyertyatest lefelé >= 2,5× az ELŐZŐ óráig számolt ATR14,
            # forgalom >= 3× az előző 24 óra átlaga. Stop a gyertya csúcsa, célok 1R/2R. Mint a mérésben: amíg egy korábbi
            # S11 elvben még fut (max 72 óra; stop / T1 után BE / T2 nem jött), nincs új jel.
            if len(c11) >= 98:
                x = c11.iloc[-1]
                a14 = (c11.h - c11.l).rolling(14).mean().shift(1)
                v24 = c11.vq.rolling(24).mean().shift(1)
                sig = ((c11.o - c11.c) >= 2.5 * a14) & (c11.vq >= 3 * v24)
                n1, free, live = len(c11), 0, None
                for i in range(24, n1):
                    if not sig.iloc[i] or i <= free:
                        continue
                    if i == n1 - 1:
                        live = i
                        break
                    e, st_, got, free = c11.c.iloc[i], c11.h.iloc[i], False, i + 72
                    r1 = st_ - e
                    for j in range(i + 1, min(i + 73, n1)):
                        if c11.h.iloc[j] >= (e if got else st_):
                            free = j
                            break
                        got = got or c11.l.iloc[j] <= e - r1
                        if c11.l.iloc[j] <= e - 2 * r1:
                            free = j
                            break
                if live is not None:
                    rk = x.h - x.c
                    s = dict(s, stop=x.h, targets=[x.c - rk, x.c - 2 * rk])
                    fired, why = True, (f"nagy zuhanó gyertya: 1H test {fmt(x.o - x.c)}$ = {(x.o - x.c) / a14.iloc[-1]:.1f}× ATR (≥2,5), "
                                        f"forgalom {x.vq / v24.iloc[-1]:.1f}× átlag (≥3), záró {fmt(x.c)}")
                elif sig.iloc[-1]:
                    notes.append(f"{name}: árfeltétel teljesült, de egy korábbi S11 elvben még fut → a tesztelt definíción kívül")
        elif typ == "ema20_reclaim_1d":
            # medvében az első NAPI záró az EMA20 fölött, miután az előző 10 napból ≥8 alatta zárt
            if len(day) >= 40:
                e20 = day.c.ewm(span=20).mean()
                below = (day.c < e20).iloc[-11:-1].sum()
                a = day.iloc[-1]
                fresh = (now.replace(tzinfo=None) - (a.t + pd.Timedelta(days=1))) < pd.Timedelta(minutes=65)
                if fresh and bear and a.c > e20.iloc[-1] and day.c.iloc[-2] <= e20.iloc[-2] and below >= 8:
                    stp = day.l.iloc[-11:].min() * 0.99
                    rk = a.c - stp
                    s = dict(s, stop=stp, targets=[a.c + rk, a.c + 2 * rk])
                    fired, why = True, (f"napi záró {fmt(a.c)} az EMA20 ({fmt(e20.iloc[-1])}) fölött, előtte {int(below)}/10 nap alatta "
                                        f"(medve). Alternatív kiszállás: napi záró az EMA10 alatt")
        elif typ == "reclaim_up":
            ev, seg = first_close_after_touch(touch_lo=s["touch"], close_above=s["close_above"])
            touched = (win.l <= s["touch"]).any()
            if ev and seg is not None and seg.l.min() > s["stop"]:
                fired, why = True, f"kisöprés {fmt(seg.l.min())}, 1H záró vissza {fmt(last.c)} > {fmt(s['close_above'])}"
            elif touched and wt_green_low and win.l.min() > s["stop"]:
                fired, why = True, f"zóna érintve ({fmt(win.l.min())}), 1H WT zöld kereszt {wt1.iloc[-1]:.1f}"
        elif typ == "breakout_retest":
            look = closed.iloc[-12:]
            above = look[look.c > s["level"]]
            if len(above):
                first_bo = above.index[0]
                if closed.loc[first_bo - 1].c <= s["level"] and last.name > first_bo \
                        and last.l <= s["level"] + 50 and last.c >= s["retest_low"] and last.c > last.o:
                    fired, why = True, f"kitörés {closed.loc[first_bo].t:%H}h, visszateszt {fmt(last.l)} tartott, záró {fmt(last.c)}"
            prev = closed.iloc[-2]
            if last.c > s["level"] >= prev.c:
                notes.append(f"{name}: 1H záró {fmt(last.c)} > {fmt(s['level'])} — kitörés, VÁRJ visszatesztre")
        if sample == name and not fired:
            fired, why = True, "MINTA – az árfeltételt itt feltételezzük"
        if fired:
            res = checklist(name, s, why)
            if res["perfect"]:
                alerts.append(res["text"])
            else:
                notes.append(f"{name}: árfeltétel teljesült ({why}), de NEM tökéletes: "
                             + ", ".join(res["failed"]))
                if sample == name:
                    alerts.append(res["text"])

    if pos.get("side") == "short":
        if last.c > pos["exit_close_above"]:
            alerts.append(f"■ KISZÁLLÁS a {fmt(pos['entry'])}-es SHORTBÓL — 1H záró {fmt(last.c)} > {fmt(pos['exit_close_above'])}")
            PUSH.append(f"⛔ ZÁRD A SHORTOT MOST\n\n1H záró {fmt(last.c)} a {fmt(pos['exit_close_above'])} kiszállási szint fölött.")
        if closed.iloc[-1].h >= pos["hard_stop"]:
            alerts.append(f"■ A SHORT hard stopja ({fmt(pos['hard_stop'])}) elérve — csúcs {fmt(closed.iloc[-1].h)}")
        if closed.iloc[-1].l <= pos["targets"][0]:
            alerts.append(f"✔ SHORT T1 {fmt(pos['targets'][0])} elérve — 50% zárás, stop break-evenre ({fmt(pos['entry'])})")

    # ---------------- report ----------------
    hu = now + dt.timedelta(hours=1)
    head = ("MINTA" if sample else "RIASZTÁS") if alerts else "NINCS RIASZTÁS"
    print(f"=== {head} · {hu:%Y-%m-%d %H:%M} HU · lezárt 1H gyertya: {last.t + dt.timedelta(hours=1):%H}:00–{last.t + dt.timedelta(hours=2):%H}:00 HU ===")
    for a in alerts:
        print(a)
    for n in notes:
        print("• " + n)
    try:   # Hyperliquid smart money (NEM validált, csak info) – data/hl_smart.csv utolsó sora
        import csv as _csv
        rows = list(_csv.DictReader(open(os.path.join(HERE, "data", "hl_smart.csv"))))
        if rows and now.timestamp() - float(rows[-1]["ts"]) < 9 * 3600:
            r = rows[-1]
            DATA.append(f"Smart money (Hyperliquid, ≥1M$ nyereség, NEM validált): nettó {float(r['exceptional_net_usd'])/1e6:+.0f}M$ "
                        f"({r['exceptional_ns']} short / {r['exceptional_nl']} long tárca) · Apex nettó {float(r['apex_net_usd'])/1e6:+.0f}M$")
    except Exception:
        pass
    try:   # FlowX (nyilvános): ETF, minden tőzsdés likvidációs sávok, valós likvidációk
        from engine import flowx as fx
        e = fx.etf_btc(5); lb = fx.liq_bands(); lq = fx.liquidations_24h()
        DATA.append(f"ETF 5 nap: {e['sum']/1e6:+.0f}M$ ({' / '.join(f'{f/1e6:+.0f}' for _, f, _ in e['last'])})"
                    + (" → < −1 Mrd$: medvés (trendfüggő, +10n átl. −6,7%)" if e['sum'] < -1e9 else ""))
        DATA.append("FlowX likvidáció (minden tőzsde) fent/lent: " + " · ".join(f"±{k}% {lb[k][0]/1e6:.0f}/{lb[k][1]/1e6:.0f}M$" for k in (2, 5, 8))
                    + f" · valós 24h: short {lq['shorts_liq']/1e6:.0f}M$ / long {lq['longs_liq']/1e6:.0f}M$")
    except Exception as _e:
        DATA.append(f"(FlowX adat nem elérhető: {type(_e).__name__})")
    DATA.append(f"Adatok: ár {fmt(price)} · L/S {ls:.2f} · OI 6h {oi_chg:+.1f}% · funding {funding:+.4f}% · "
                f"WT 1H {wt1.iloc[-1]:.0f} · regime {'medve' if bear else 'nem medve'}, {above_low:+.1f}% a 60n mélytől")
    print(f"\nÁr {fmt(price)} · 1H O/H/L/C {fmt(last.o)}/{fmt(last.h)}/{fmt(last.l)}/{fmt(last.c)}")
    print(f"Regime: {'MEDVE' if bear else 'nem medve'} · 60n mély {fmt(low60)} (+{above_low:.1f}%) · napi ATR {fmt(atr_d)}")
    print(f"20 hetes MA {fmt(w20)} · az ár {w20_dist:+.1f}%-kal " + ("→ SHORT csak FÉL méret (0,5–1% kockázat)" if w20_dist < -20 else "→ normál méret"))
    print(f"L/S {ls:.2f} (1H: {ls_1h}) · OI 6h {oi_chg:+.1f}% ({oi_v[0]:.0f}M$) · funding {funding:+.4f}%")
    print(f"WT 1H {wt1.iloc[-1]:.1f}/{wt2.iloc[-1]:.1f}{' ZÖLD KERESZT' if wt_green else ''} · "
          f"WT 4H {w41.iloc[-1]:.1f}/{w42.iloc[-1]:.1f}")
    if "cb" in extra and extra["cb"]:
        print(f"Coinbase-prémium {extra['cb']['usd']:+.0f}$ ({extra['cb']['bp']:+.1f} bp)")
    if "abs" in extra and extra["abs"]:
        a = extra["abs"]
        print(f"Taker 4h {a['net_musd']:+.0f}M$ (z {a['z']:+.2f}), ár {a['px_chg']:+.2f}% → {a['state']}")
    if "oimap" in extra and extra["oimap"]:
        b = extra["oimap"]["bands"]
        print("OI-likvidáció fent/lent (M$): " + " · ".join(f"±{k}% {v[0]:.0f}/{v[1]:.0f}" for k, v in b.items()))
        print("  fent: " + ", ".join(f"{p/1000:.1f}k {m:.0f}M" for p, m in extra["oimap"]["top_above"][:4])
              + " | lent: " + ", ".join(f"{p/1000:.1f}k {m:.0f}M" for p, m in extra["oimap"]["top_below"][:4]))
    if "err" in extra:
        print("(extra adatok hiba: " + extra["err"] + ")")
    print("\nFigyelem: a riasztás azt jelenti, hogy a terv MINDEN feltétele teljesült — nem garancia.")
    return 0 if sample else (10 if (alerts or errs) else 0)


def telegram(text):
    """Send via Telegram bot. Needs env TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID (set by the user in the
    environment settings, never committed)."""
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not tok or not chat:
        return "telegram: nincs beállítva"
    try:
        r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", timeout=20,
                          json={"chat_id": chat, "text": text[:4000], "disable_web_page_preview": True})
        return f"telegram {r.status_code}" + ("" if r.ok else f" {r.json().get('description', '')}")
    except Exception as e:
        return f"telegram hiba: {type(e).__name__}"


def telegram_chat_ids():
    """Helper: list chat ids that messaged the bot (send /start to your bot first)."""
    tok = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not tok:
        return "nincs TELEGRAM_BOT_TOKEN"
    d = requests.get(f"https://api.telegram.org/bot{tok}/getUpdates", timeout=20).json()
    ids = {(u.get("message") or {}).get("chat", {}).get("id") for u in d.get("result", [])}
    ids.discard(None)
    return f"chat id(k): {sorted(ids)}" if ids else "nincs üzenet — írj /start-ot a botodnak, majd futtasd újra"


def notify(text, title="BTC RIASZTAS", priority="high"):
    """Push the report to Telegram (if configured) and to the ntfy topic from watch_levels.yaml."""
    out = [telegram(text)]
    try:
        cfg = yaml.safe_load(open(os.environ.get("WATCH_LEVELS") or os.path.join(HERE, "watch_levels.yaml")))
        topic = (cfg.get("notify") or {}).get("ntfy_topic")
        if not topic:
            return " · ".join(out + ["nincs ntfy_topic"])
        r = requests.post(f"https://ntfy.sh/{topic}", data=text.encode("utf-8"), timeout=20,
                          headers={"Title": title, "Priority": priority, "Tags": "rotating_light"})
        out.append(f"ntfy {r.status_code}")
    except Exception as e:
        out.append(f"ntfy hiba: {e}")
    return " · ".join(out)


if __name__ == "__main__":
    if "--tg-chatid" in sys.argv:
        print(telegram_chat_ids())
        sys.exit(0)
    import contextlib
    import io
    import traceback
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            code = main()
    except Exception as e:                      # SOHA ne álljon le csendben
        print(buf.getvalue(), end="")
        msg = f"⚠ FIGYELŐ HIBA – a figyelő leállt, ebben az órában NEM ellenőrzött!\n{type(e).__name__}: {e}\n" + \
              traceback.format_exc()[-600:]
        print(msg)
        if "--no-notify" not in sys.argv and not os.environ.get("WATCH_NO_NOTIFY") and not os.environ.get("WATCH_NOW"):
            print(notify(msg, title="FIGYELO HIBA"))
        sys.exit(2)
    text = buf.getvalue()
    print(text, end="")
    # napi életjel 07:03 UTC (08:03 HU): fut-e a figyelő + önellenőrzés
    _now = dt.datetime.now(dt.timezone.utc)
    if (_now.hour == 7 and _now.minute < 40 and "--no-notify" not in sys.argv and not os.environ.get("WATCH_NO_NOTIFY")
            and not os.environ.get("WATCH_NOW") and not os.environ.get("WATCH_SAMPLE")):
        import subprocess
        st = subprocess.run([sys.executable, os.path.join(HERE, "watch_selftest.py")], capture_output=True, text=True,
                            cwd=HERE, timeout=900)
        ok = st.returncode == 0
        last_line = [l for l in text.splitlines() if l.startswith("Ár ")][:1]
        hb = ("✅ Figyelő él – napi életjel\n" if ok else "⚠ Figyelő él, DE az önellenőrzés HIBÁS – szólj a fő sessionben!\n") + \
             f"Önellenőrzés: {'OK' if ok else 'HIBA'} ({st.stdout.count('OK ')} / {st.stdout.count('OK ') + st.stdout.count('HIBA')})\n" + \
             ("\n".join(last_line)) + "\nAktív setupok: " + ", ".join(k for k, v in yaml.safe_load(open(os.path.join(HERE, "watch_levels.yaml")))["setups"].items() if v.get("validated", True))
        print(notify(hb, title="BTC figyelo eletjel", priority="low"))
    if os.environ.get("WATCH_SAMPLE") and "--send" in sys.argv:
        print(notify("\n\n".join(PUSH + DATA), title="BTC MINTA", priority="default"))
    elif "--test-notify" in sys.argv:
        print(notify("TESZT ertesites (nem valos jel)\n\n" + text, title="BTC TESZT", priority="default"))
    elif code == 10 and "--no-notify" not in sys.argv and not os.environ.get("WATCH_NO_NOTIFY") and PUSH:
        print(notify("\n\n━━━━━━━━━━\n\n".join(PUSH) + "\n\n" + "\n".join(DATA)))
    sys.exit(code)
