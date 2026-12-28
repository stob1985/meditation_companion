# AMIT KÖZÖSEN FEJLESZTETTÜNK – teljes leltár (dec. 25.)

> Ez a fájl mondja meg, melyik eszköz mire való, és hol van. A FlowX-végpontok pontos leírása (mezők, buktatók): `docs/ALLANDO.md` 4. pont és `docs/flowx_api_ismert.txt`. A Chento-tanítások: `docs/CHENTO_FLOWX.md` és `PLAYBOOK.md`.

## 1. Napi használat (ezek futnak most)
| Fájl | Mire való | Parancs |
|---|---|---|
| `watch.py` + `watch_levels.yaml` | óránkénti belépő-figyelő: S4–S10, L3, L4; regime, esemény-ablak, szintek (A/B/C), Telegram-riasztás, duplikáció-szűrő, `BELÉPŐ-HATÁR` sor | `python3 watch.py --no-notify` (kézi) |
| `tools/szintek.py` | az élő setupok pontos triggerszintjei most | `python3 tools/szintek.py` |
| `elemzes.py` | teljes elemzés a Chento-ellenőrzőlista szerint: dwell, likviditás, valós likvidáció, ETF, smart money, FlowX-mélyelemzés, SMC, Chento szintjei, időzítés, makró, setupok | `python3 elemzes.py` (kb. 2 perc; a TELJES kimenetet kell elolvasni) |
| `tools/szerkezet.py` | piaci szerkezet (BOS/CHoCH) 15m, 1H, 4H gyertyán, a következő töréspontokkal; az `elemzes.py` 4b2) blokkja is ezt írja ki (dec. 25., info) | `python3 tools/szerkezet.py` |
| `flowx_deep.py` | 16 FlowX-blokk (dec. 25.: + OI 11 tőzsdén, bázis, Hyperliquid-szegmensek, order block közelítés): ár és forgalom, funding, CVD, valós likvidáció, hőtérkép, orderbook-falak, ETF, Hyperliquid, volumenprofil és VWAP, order-flow 15 perc, footprint, 24h vs 7 nap | az elemzes.py hívja |
| `tools/tg_inbox.py` | kétirányú Telegram | `--loop` / `--once` / `--send FÁJL` / `--send-text` |
| `tools/level_watch.py` | percenkénti élő szintfigyelő (WF3) | lásd WF3 |
| `hedge_calc.py` | hedge-számítás Chento szabályaival (≤70% méret, nettó ≥ 0 a hedge-stopnál) | lásd PLAYBOOK |
| `watch_selftest.py` | regressziós teszt, 10 ismert jel | minden setup- vagy kódváltozás után |

## 2. Adatgyűjtés (naplózó, 4 óránként)
| Fájl | Kimenet |
|---|---|
| `hl_log.py` | `data/hl_smart.csv` (smart money), `data/flowx_log.csv` (likviditás fent/lent stb., dec. 7-től) |
| `flowx_snap.py` | `data/snap/<nap>/<ÓÓPP>.json.gz`: az összes nyilvános FlowX-végpont nyers válasza |
| – | `data/flowx_ohlc_binance_1h.csv` (CVD, méretosztályok, aug. 31-től) |
| `tools/flowx_discover.py`, `.js` | új FlowX-funkciók keresése; `tools/flowx_moneyflow.js`: pénzáramlás a felületről |

## 3. Mérések (WF4) – eredmények: `docs/TAPASZTALATOK.md`
| Script | Kérdés |
|---|---|
| `tools/bt_audit.py` | S4/S5/S7/S10 hosszú idősoron, költséggel |
| `tools/bt_l3.py` | L3 újramérés és véletlen-kontroll |
| `tools/bt_s10_ablak.py` | S10 ablak- és célváltozatok |
| `tools/bt_szintek_s10.py` | S10 után milyen eséllyel ér el az ár egy adott távolságot; stop-változatok; long-limit lejjebb |
| `tools/bt_kimaradt.py` | mely mozgásokból maradtunk ki; a dec. 22-i stream állításai |
| `tools/bt_liq_limit.py`, `bt_chento_limit.py`, `bt_short_analog.py` | limit short likviditási csomónál, Chento limitjei, hasonló helyzetek |
| `tools/bt_trendkoveto.py` | trendkövető belépők követő kiszállással |
| `tools/bt_uj_csucs.py`, `bt_zaro_cel.py` | új 7 napos csúcs; napi záró utáni célok |
| `tools/bt_napok.py` | hét napja |
| `tools/bt_s10_elozo_zaro.py`, `tools/bt_tobb_lehetoseg.py` | S10 lazább feltétellel; S10 más érméken és limit short a 2 napos csúcson |
| `tools/bt_50_visszateszt.py` | Chento: heves mozgás → 50% visszahúzás → folytatás |
| `tools/fetch1h.py <mappa> [ÉRME]` | hosszú OKX 1H idősor letöltése (`<mappa>/okx1h_full.csv`, más érménél `<mappa>/ETH.csv`), a fenti scriptekhez |

## 4. Az eredeti motor (`engine/`, `run.py`) – háttérmodulok
`data` (gyertyák több tőzsdéről) · `dwell` (idő az áron, blokkok) · `liquidity` (becsült likviditás-térkép) · `oimap` (OI-alapú likvidáció) · `realflow`, `flow` (valós likvidáció, CVD) · `flowx`, `hlwhales`, `etfflow` (FlowX, Hyperliquid, ETF) · `options` (Deribit, max pain) · `macro` (Nasdaq, S&P, DXY) · `sessions`, `events`, `astro`, `vdb`, `signal` (esemény-statisztika és összetett jel) · `reversal`, `swing`, `volregime` (söprés-visszavétel, swing, volatilitás) · `trade`, `position` (terv, állapot) · `backtest` · `mining` · `dashboard`.
**Ezek közül döntést csak a watch.py setupjai adnak**, a többi háttér vagy info.

## 5. Egyéb
- TradingView-indikátorok: `pine/btc_suite.pine`, `liq_map.pine`, `orderflow_suite.pine`, `p2_vdb_lite.pine`.
- Hírlevél: `make_newsletter.py`, `make_simple_newsletter.py`, `newsletter/`.
- Régi leírások (történet, nem szabály): `README.md`, `HANDOVER.md`, `CONTINUATION.md`.
- Ütemezett feladatok: óránkénti figyelő, 4 óránkénti naplózó, óránkénti Telegram-postafiók (azonosítók: `docs/ALLANDO.md` 5. pont, `docs/ATADAS.md` 7. pont).
