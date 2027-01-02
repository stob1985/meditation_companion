# ÁLLANDÓ TÉNYEK – setupok, szabályok, adatforrások, infrastruktúra

> Ritkán változik. Ha változik (új setup, új végpont, új routine), itt is frissíteni kell, ugyanabban a commitban.
> Részletes mérések: `STATE.md` 1. pont. Utolsó átnézés: 2026-12-25.

## 1. Idő és ár

- Magyar idő télen = UTC+1. **Minden időpontnál írd oda, melyik.** A routine UTC-ben fut (`3 * * * *` = magyar idő szerint minden óra :03).
- Alapár: **OKX BTC-USDT-SWAP** (perp). A felhasználó tőzsdéje és a Binance ára eltérhet (dec. 7.: az S6 T1 a Binance-en teljesült, az OKX-en nem).
- Napi záró: a **watch.py setupjai (L3, S8, S9) a 00:00 UTC-s (01:00 HU) zárót nézik**, mint a TradingView. Csak a régi napi motor (`run.py`) használ 16:00 UTC-t (17:00 HU). A 4H gyertyák 00/04/08/12/16/20 UTC-kor zárnak.
- A watch.py csak **lezárt** gyertyát néz.

## 2. Regime és méret

| Szabály | Érték | Forrás |
|---|---|---|
| Regime | BEAR = napi záró < 200 napos átlag ÉS EMA50 < EMA200 (watch.py) | – |
| Short tiltósáv medvében | belépő **5–12%-kal** a 60 napos mély fölött → nincs short (az S5 dec. 23. óta csak a 60n mély ALATT jelez) | söprés-short 5–12%: −0,69R (n=13); S5 0–5%: +0,15R, 4–6%: −0,50R |
| Kivétel | S8/S9 (`skip_regime`) | dwell flip/reject a sávban is pozitív |
| 20W MA | ha az ár >20%-kal alatta → **short FÉL méret** (0,5–1% kockázat) | shortok < −20%: +0,11R vs −20…0%: +0,29R |
| Max tőkeáttétel | **100 ÷ (2 × napi ATR%)**; több napos tartásnál ≤ 5x | ATR 6,5–10%: 10x mellett 7 napon belül 21–33% likvidáció |
| Kockázat/trade | számla 1–2% (fél méret: 0,5–1%) | PLAYBOOK |
| Kezelés | T1-nél 50% zárás + stop break-evenre, T2-nél a maradék. A stop fix | – |
| Hedge | csak validált lábbal, összkockázat ≤ 2R, ritkán; `hedge_calc.py` | dec. 7. |
| Esemény-ablak | lejárat/FOMC ± N óra → nincs „tökéletes” belépő (`watch_levels.yaml: events`) | – |

## 3. Validált setupok (a watch.py csak ezekre küld „tökéletes” riasztást)

> **Szintek:** A: S4, S5, S8 (mért átlag ≥ +0,5R) · B: jelenleg nincs · C: S6, S9, S10, S11, L3, L4 (S7 kikapcsolva) (≤ +0,2R vagy kísérleti). **Dec. 22.-től Telegram mindhárom szintről** (`alert_tiers: [A, B, C]`); a szint az üzenetben látszik.
>
> **⚠ Dec. 23-i újramérés (hosszabb idősor, költséggel) felülírja a táblázatot:** S7: nincs él → **kikapcsolva** · S5: csak a 60n mély alatt jelez (n=6–7) · S4: +0,3…+0,8R, gyengül · S10: +0,08…+0,17R. L3: +0,25R (n=35), nem jobb a véletlen medve-longnál. S6, S8, S9 még nincs újramérve.

| Kód | Irány | Trigger (lezárt gyertya) | Stop / cél | Mért él (OKX, medve) | Megjegyzés |
|---|---|---|---|---|---|
| **S4** | short | 4H záró < 60 napos mély × 1,0085 | +4% / −4%, −8% | újramérve n=13–15, **+0,3…+0,8R**, gyengül | 10 napos szünet két jel között |
| **S5** | short | 4H záró a 7 napos mély alatt, CSAK ha az ár a 60 napos mély alatt van | +3% / −3%, −6% | újramérve n=6–7, **+0,9…+1,5R** (kis minta) | `regime_band [0,999]`; 24 órás szünet |
| **S6** | short | visszateszt a letört 7 napos mélyre, majd 4H záró ismét alatta (3 napon belül) | max(csúcs, szint) +1% / 1R, 2R | <5%: n=18 +0,44R · >12%: +0,19R | 5–12% tiltva; **nincs újramérve** |
| ~~S7~~ | short | 4H a 7 napos csúcs fölé szúr, majd alatta zár | – | újramérve n=30, −0,09…−0,17R | **KIKAPCSOLVA dec. 23. óta** |
| **S8** | short | napi záró egy dwell-blokk alá billen (flip↓) | blokk túloldala / 2R | n=23 **+0,58R** | regime-szűrő nélkül, 2–3x; **nincs újramérve** |
| **S9** | short | napi gyertya alulról belekap egy dwell-blokkba és alatta zár (reject↓) | ~7% / 2R | n=136 +0,18R | regime-szűrő nélkül, 2–3x; **nincs újramérve** |
| **S10** | short | Hh = a lezárt 1H gyertyák [-54:-6] csúcsa; az utolsó 6 gyertya valamelyike > Hh × 1,001; az utolsó záró < Hh, az előző ≥ Hh × 0,998; csak az első ilyen gyertyán jelez | söprés csúcsa + ATR(1H) / 1R, 2R | újramérve n=144–162, **+0,08…+0,17R** (gyenge; a minta a 0–5%-os sávot is tartalmazza) | 5x, FÉL méret; a kód medvében az 5–12%-os sávot tiltja |
| **S11** (kísérleti, 2027. jan. 2.) | short | 1H gyertyatest lefelé ≥ 2,5× ATR14 (előző óráig), forgalom ≥ 3× az előző 24 óra átlaga; amíg egy korábbi S11 elvben fut (max 72 óra), nincs új | a gyertya csúcsa / 1R (fele + BE), 2R | BTC n=234 +0,11R (t 1,6), ETH n=232 +0,18R (t 2,6); nem bizonyított | 5–12% tiltva medvében; fél méret, max 5x |
| **L3** | long | első napi záró az EMA20 fölött (előtte ≥8/10 nap alatta) | 10 napos mély × 0,99 / 2R vagy EMA10-trail | újramérve n=35 +0,25R, a véletlen long +0,27R | 1–2x, a stop ~12% |
| L4 | long | ≥40% esés, ≥10% felpattanás, majd első visszatérés a mély +3%-áig | ~7,8% | **KÍSÉRLETI**, n=5, +0,8R | 1x, fél méret |
| ~~S1, S3, L1~~ | – | régi statikus szintek | – | – | **KIKAPCSOLVA** (dec. 3. és 21.) |
| ~~L2~~ | long | kitörés + visszateszt | – | NEM validált | **KIKAPCSOLVA** |

Kötelező a „tökéletes” jelhez: R:R ≥ 2, nincs ellentétes nyitott pozíció, nincs esemény-ablak, validált setup, regime-sáv rendben. Info (méretet felezhet): OKX L/S, Coinbase-prémium, 20W MA.

## 4. Adatforrások (mi működik a felhőből)

| Forrás | Mire | Állapot / buktató |
|---|---|---|
| OKX nyilvános API | gyertyák, OI, L/S, funding, taker, likvidációk | fő forrás, működik |
| data-api.binance.vision | Binance spot gyertyák | működik |
| data.binance.vision | Binance futures napi archívum (múltbeli napok) | működik |
| fapi.binance.com | Binance futures élő | **451, blokkolva** |
| Bybit, farside.co.uk | – | 403 a felhőből |
| FlowX `https://app.flowx.trade` (nyilvános, belépés nélkül) | lásd lent | működik |
| Deribit | opciók, lejáratok | `engine/options.py` |
| Hyperliquid | smart money kohorsz | `engine/hlwhales.py`, FlowX |

**FlowX végpontok** (`engine/flowx.py`, `flowx_snap.py`, `flowx_deep.py`):
- `/api/market-data/snapshot`, `/api/market-data/header?exchange=average&symbol=BTCUSDT`, `/api/market-data/venue-volumes?symbol=BTCUSDT`
- `/api/funding/snapshots?symbol=BTCUSDT`, `/api/funding/history?symbol=BTCUSDT&range=1w`
- `/api/liq-heatmap/BTCUSDT?format=compact&range={1h|24h|7d}&resolution=900s` (frames)
- `/api/liquidations/market?interval=86400`, `/exchange?symbol=BTCUSDT&interval=86400`, `/events`, `/series` (series kulcsok: `time`, `buyVolume`, `sellVolume`; events: `ts`, `s`, `e`, `p`, `v`, `side`)
- `/api/etf-flows?asset=all` (alaponkénti `funds`)
- `/api/hyperliquid/cohorts/pnl-exceptional/positioning` (az egyetlen ismert érvényes kohorsz), `/api/hyperliquid/market-positioning`
- `/api/ohlc?symbol=BTCUSDT&interval=…&exchange=…&limit=…&marketType=perp[&before=]`: buy/sellVolume, perp/spot bontás, liqBuy/Sell, whale/mid/retail Buy/Sell (csak Binance, 2026-08-31 óta). **A `cvd`, `cvdPerps`, `cvdSpot` HALMOZOTT** → óránkénti delta = buy − sell.
- `/api/market-intel/orderbook-heatmap?symbol=BTCUSDT&interval=300&limit=N&end=<unix>&format=columnar`: `columnsData` (time/price/intensity/side; side 0 = bid, 1 = ask), USD ≈ intensity × `intensityScaleUsd`, csak Binance.
- `/api/proxy`: csak Binance depth limit=1000.
- `/api/order-flow/history?symbol=BTCUSDT&exchanges=binance,bybit,okx,coinbase,hyperliquid,bitget&from=<unix s>&to=<unix s>`: **legfeljebb 15 perc**, sorozat tőzsdénként és piactípusonként, másodperces vödrök `[t, vétel$, eladás$, db]` (flowx_deep 10).
- `/api/footprint/history?symbol=BTCUSDT&interval=3600&marketType=perp&exchanges=binance,bybit,okx&step=0.5&end=<unix s, órára kerekítve>&limit=N`: csak `step=0.5` jó; szint `[i, vétel BTC, eladás BTC, vétel$, eladás$]`, ár = i × step; csak néhány óra visszamenőleg (`coverageStart`) (flowx_deep 11).
- `POST /trpc/openInterest.history?batch=1`: OI 11 tőzsdén, percenként, 24h (`openInterest` = BTC, `openInterestUsd` = $). Hyperliquid-szegmensek: `/api/hyperliquid/cohorts/<id>/positioning`, id: pnl-exceptional, -strong, -positive, -drawdown, -deep-drawdown, -severe-drawdown, equity-apex, -whale, -large, -medium, -small.
- A Market Data „Kumulatív volumendelta” száma az ELSŐ félórás gyertyát nem számolja bele (0-ról indul), ezért eltér a sima 24 órás összegtől (dec. 25.: 226,8 vs 181,8M$; az első gyertya −45,0M$).
- legacy.flowx.trade: ugyanazok + `/api/prices`, `/api/liquidations?symbol=BTCUSDT&limit=&recentLimit=` (perces vödrök).
- Gazdasági naptár: bejelentkezés kell → nem használjuk.
- Új funkciók keresése: `python3 tools/flowx_discover.py [--force]`, ismert lista: `docs/flowx_api_ismert.txt`.

## 5. Infrastruktúra

| Elem | Részlet |
|---|---|
| Óránkénti figyelő | routine `trig_01V1CZ4p1Z8BTX73CNbhpA1y`, cron `3 * * * *` UTC, minden futás friss session, `watch.py`, push + e-mail értesítés. Reggel 08:03 HU: Telegram-életjel („✅ Figyelő él”) |
| Telegram-postafiók | `trig_01QusVdELmrDJTPimVnhEa16`, óránként xx:03, az ÚJ munkamenetet ébreszti (dec. 25. óta); a régi `trig_017x4AQtSfkvUQd3AnUf79gB` kikapcsolva |
| Naplózó | `trig_01MDt5RwRjovixUS2imShLDc`, 4 óránként, állandó session `session_01HH1UqLKd8WsnZhmvXB3hta`. `hl_log.py` → `data/hl_smart.csv`, `data/flowx_log.csv`, `flowx_snap.py` → `data/snap/<nap>/<ÓÓPP>.json.gz`, `data/flowx_ohlc_binance_1h.csv`; a hl_log maga commitol. A routine promptja innen nem módosítható |
| Telegram | @Btcriasztasbot, chat id 1710773583; token csak a környezeti változóban |
| Kézi futtatás | `python3 watch.py --no-notify` · minta: `WATCH_SAMPLE=S1 python3 watch.py` · visszajátszás: `WATCH_NOW="YYYY-MM-DD HH:MM" python3 watch.py --no-notify` (az idő **UTC**; a L/S, a Coinbase és az elnyelés ilyenkor ÉLŐ érték, nem korabeli). 1H-s setupnál (S10) add meg a `WATCH_UNTIL="YYYY-MM-DD HH:00"`-t is (az utolsó lezárt 1H gyertya NYITÁSA, UTC), különben az 1H adat nem vágódik le. **Az 1H visszajátszás csak kb. 38 órára nyúlik vissza** (100 gyertya); régebbi S10-hez: `tools/fetch1h.py` + `tools/bt_audit.py` |
| Teljes elemzés | `python3 elemzes.py` (benne: 4a) FlowX mélyelemzés = `flowx_deep.py`) |
| Élő szintfigyelő | `python3 tools/level_watch.py` (lásd WF3) |
| FlowX-újdonság | `python3 tools/flowx_discover.py` (az elemzes.py 0b) blokkja hívja, 6 órás gyorsítótár) |
| Regressziós teszt | `python3 watch_selftest.py` (~2–3 perc, minden sor OK kell) |
| Szintek, setupok | `watch_levels.yaml`; a routine mindig a branch legfrissebb állapotát olvassa |
