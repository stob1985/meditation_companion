# ÁLLAPOT, TANULSÁGOK, NYITOTT TEENDŐK (élő dokumentum)

> **Olvasási sorrend: a `CLAUDE.md` 2. pontja szerint (az az irányadó).**
> Ez a fájl: aktuális állapot (0.), részletes mérési napló (1.), trade-napló (3.), történeti piaci jegyzetek (4., archívum).
> A felhasználó kérése: **csak adat alapján** dolgozzunk, ne az ő véleménye alapján.

## 0. AKTUÁLIS (minden munkamenet végén frissíteni – WF8)

**Frissítve: 2026-12-24 21:05 HU (20:05 UTC) – új munkamenetnek: `docs/ATADAS.md`.** **Dec. 25. 15:00 HU: S10 SHORT jel (3. pont);** a 01:00-s L3 long lejárt, a felhasználó nem lépett be. Dec. 24.: a 19:00-s S10 short határon belül nem volt elérhető (3. pont).

**Dec. 25. 20:30 HU:** a felhasználó állandó kérése: a FlowX minden oldalát mindig nézd át (Terminál, Market Data, Bálnaelemzések, Likvidálások). Beépítve: `flowx_deep.py` 13–16 (OI 11 tőzsdén, bázis, Hyperliquid-szegmensek, order block közelítés), CVD-ablak idő szerint javítva, a felderítő minden nyilvános oldalt néz. A „hozam órák/napok szerint” dobozt lemértük: nincs éle. Riasztás nem volt; ár 49 380 (OKX).

**Dec. 30. 07:12 HU:** teljes újraszámolás a felhasználó kérésére, nincs jel. S10 Hh 08:00 HU után 49 300 (szúrás > 49 349, előző záró ≥ 49 201), kb. dec. 31. 08:00 HU-ig. S4 41 134, S5 40 787, L4 42 011. L3 nem jöhet: 5/10 nap volt az EMA20 alatt (≥8 kell). Javítva: `flowx_deep.py` 4) és `engine/flowx.py` óránkénti likvidáció minden érmét összeadott → `?symbol=BTCUSDT`. A `flowx_snap.py` naplója (liq_series) továbbra is minden érmés, szándékosan nem változott (idősor folytonossága).

**Dec. 31. 07:35 HU:** teljes FlowX-átnézés a felhasználó kérésére („nehogy lemaradjunk valamelyik irányról”). Ár 51 191. Nincs élő jel. S10 08:00-s zárás: < 51 198 (előző záró 51 385 megvan, szúrás 51 724); 09:00-tól Hh 51 724. **A nem bekapcsolt 4H 55/20 csúcstörés-long 05:00 HU-kor jelzett** (záró 51 106 > 50 686, kiszállás: 4H záró < 47 650); az előző jele (dec. 25. 13:00, 50 317) dec. 28. 09:00-kor −4,74%-kal zárt. Mérés 20W MA alatt n=34 +0,91% (t 0,6), 2025-10 óta n=14 −0,26% → továbbra sincs bekapcsolva, a felhasználó igenje kell. FlowX: fent 51,5k 316M / 52k 267M / 54k 197M, lent 50k 252M / 47,5k 892M / 47k 630M.

**Dec. 31. 08:00 HU: S10 SHORT jel (C-szint).** 1H záró 50 955 (OKX), Hh 51 198, szúrás 51 724; stop 52 314, T1 49 595, T2 48 236; érvényes volt 09:00-ig, 50 802 fölött. 08:00–09:03 sáv 50 830–51 335 (sem stop, sem T1). **A felhasználó belépett: short 50 937 (határon belül), lezárva 50 200-on (+0,54R)**; 1R = 1 377 $. 08:03-kor kézzel ment ki Telegramra (a routine 08:03-as futása akkor még csak esedékes volt; hogy az automatikus riasztás és az életjel megérkezett-e, nincs megerősítve → ellenőrizni).

**Dec. 31. 16:43 HU:** teljes átnézés a zárás után, nincs jel (ár 50 157). FlowX: fent 50,5k 357M / 51,5k 564M / 52,5k 489M, lent 49k 467M / 47,5k 840M / 47k 555M; 4 óra bálna −72M$, közép −179M$; ETF 5 nap +490M$; Nasdaq −1,1%. S10: Hh 51 724 (szúrás > 51 776). Chento a felhasználó szerint 16:42 körül 30%-ot zárt (ár és irány nem közölt).

**2027. jan. 1. 08:15 HU:** teljes elemzés, nincs jel (ár 49 343). FlowX fent 50,0k 452M / 51,0k 437M, lent 47,5k 529M / 47,0k 511M; HL legnyereségesebbek nettó −457M$ (dec. 31. 16:42: −142M$); 24h bálna −92M$; ETF 5 nap +470M$ (dec. 31. hiányos); L/S 2,07. S10: Hh 51 724.

**2027. jan. 2. 01:03 HU:** a 7 napos mély (47 650) letört: 4H záró 47 355 (jan. 2. 01:00), mély 46 947. S5 a regime miatt nem jelez (16%-kal a 60n mély fölött). **S6 (C) élesedett:** kb. jan. 5. 01:00-ig, ha egy 4H gyertya csúcsa ≥ 47 555 és a záró < 47 650 (az első ilyen) → short fél méret, stop max(csúcs, 47 650) +1%.

**2027. jan. 2. 06:42 HU, teljes elemzés:** ár 46 842, éjszakai mély 46 367, nincs riasztás. S6 vár (≥47 555 és 4H záró <47 650). Fent 49,5k 632M, lent 46,5k 364M. Impulzus-short mérve (TAPASZTALATOK), a felhasználó igenjével (06:47) **S11 néven bekapcsolva** (watch.py, kísérleti C, fél méret); selftest 11/11 OK, visszajátszva csak jan. 1. 23:00 HU-kor jelzett (47 807, stop 48 837).

*Előző bejegyzés, 2026-12-23 07:05 HU* – a korábbi szintek és jelek elengedve (a felhasználó kérése), újraszámolva: `python3 tools/szintek.py`
- Ár 47 114 (OKX perp). Regime: BEAR; 60n mély 40 787 → +15,5%; short-tiltósáv 42 826–45 682. A felhasználó pozíciója: nem ismert.
- **S10** söprés > 49 627, majd 1H záró < 49 578 (előző ≥ 49 479); kb. dec. 25. 05:00 HU-ig, ha nincs új csúcs · **L3** napi záró > ~48 613, stop 42 086 · **S4** 4H záró < 41 134 · **S5** 4H záró < 40 787 · **L4** ≤ 42 011, stop 38 748 · S8/S9 59k fölött.
- **Kikapcsolva (nincs mért él): S7 (`validated: false`), S5 a 60n mély fölött (`regime_band: [0, 999]`).**
- **Dec. 23. önellenőrzés:** nov. 1. óta 59 db ≥4%-os láb volt; a 29 lefelé lábból 5-nél jött short-jel a láb első felében, a 30 felfelé lábra érdemi long-setup nincs. S7 és S5 >12%: újramérve nincs él. Részletek: TAPASZTALATOK C), `tools/bt_audit.py`, `tools/bt_kimaradt.py`.
- **Dec. 21.: a régi statikus szintek törölve** (S1 62,3k, S3 65,5k, L2 61,7k kikapcsolva a watch_levels.yaml-ban; a 47,8k/48,1k ötletek lejártak). Selftest OK. Új, FlowX-alapú zónatérkép: lásd a dec. 21-i választ (a zónák csak HOL-t mutatnak; belépőt csak validált trigger ad).
- *(felülírva dec. 22-én)* **Dec. 21. – a felhasználó döntése: Telegram CSAK A-szintű setupra (S4, S5, S8).** B (S7, L3) és C (S6, S9, S10, L4) árfeltétele csak a kézi futásban látszik („NEM tökéletes: …-szintű”). `tier` mező a watch_levels.yaml-ban, kapu a watch.py checklistjében. Selftest 10/10 OK.
- **Dec. 22. 06:27 HU – a felhasználó (Telegramon): „minden szintről jöjjön riasztás”** → `alert_tiers: [A, B, C]`; a szint az üzenetben. Selftest OK, S7-visszajátszás (2026-08-07) ✅ TÖKÉLETES, B-szint.
- Óránkénti Telegram-routine él. Esemény-ablakok (dec. 25-én pótolva, UTC): CPI 2027-01-13 13:30 ±2h · FOMC 2027-01-27 19:00 ±3h · Deribit havi lejárat 2027-01-29 08:00 ±2h. Selftest 10/10 OK.
- Nyitott munkák: TAPASZTALATOK D) lista.

## 1. Mit validáltunk (ami működik és ami NEM)

> ⚠ Ez IDŐRENDI mérési napló, a régi sorok régi számokkal. **Az érvényes ítélet: `docs/TAPASZTALATOK.md` A) és C).** Felülírva: S5 >12% és S7 (nincs él), L3 (nem jobb a véletlennél), S4 és S10 (kisebb él), CROWD GATE (csak info).

| Eszköz / jel | Eredmény | Következmény |
|---|---|---|
| **Tömeg L/S (OKX számlaarány), kontrár** | OKX 1H, okt. 25–nov. 24 (720 óra, átfedő): **L/S > 2,6 → +72h −3,7%, 10% emelkedés**; 2,3–2,6 → semleges (+24h +0,6%, 55%); 2,0–2,3 → semleges. A 1,5–2,0 sáv is rossz volt (1 epizód). Félidők ellentmondanak, 1 hónap minta. | **CROWD GATE beépítve:** LONG tiltva L/S > 2,6; 2,3–2,6 között FÉL méret |
| **Tömeg L/S – ÚJRAVALIDÁLÁS (dec. 2., OKX 1H, nov. 2. – dec. 2., 720 óra)** | +72h: <2,0 −4,9% (n=31) · 2,0–2,3 −0,9% · 2,3–2,6 −1,4% · **2,6–3,0 −3,2%** · **>3,0 −3,3%**. Minden sáv negatív (lejtmenet). Félidők: 1. fele >2,6 −4,4% vs ≤2,6 −2,9%; **2. fele >2,6 −1,4% (41% fel) vs ≤2,6 −1,2% (24% fel)** | **Az él gyenge és instabil**, nagyrészt a trendet tükrözi. Az átfedő ablakok miatt valójában csak néhány független epizód. **Dec. 2-án a felhasználó jóváhagyta: a watcherben már NEM kötelező, csak info; ha ellene szól → FÉL méret** |
| Kompozit irány (engine/signal.py) | OOS irány-pontosság **45,7%**, PF 1,02 | NEM irányjelző; csak kontextus |
| Szint-belépő + részleges TP | +27% → **+12,1%** (36 trade, 36% nyerő) | Szerény, fogyó él; az R:R hozza |
| SWING réteg | −5,2%, 1/6 nyerő (2026) | jelenleg nem működik |
| Liquidity GRAVITY (A, élő) | **anti-jel** (DOWN/UP pontosság 23–24%) | nem dönt; csak kijelzés |
| Gravity C (decay90 + elhagyott pool) | stabil, de ~+4 pp él | kijelzésnek jobb, mint A |
| Gravity D (regime-kapu) | 62/82%, de a félidő-teszten bukik | figyelő mód |
| Likviditás-aszimmetria („fent több”) | 87k-sávban fent >1,5× → 10 napon 38% fel (alapráta 51%) | NEM irányjelző; HOL reagál az ár, nem MERRE |
| Nagy lenti pool elérése | 60 nap: 23% · 120 nap: 51% · **180 nap: 73%** (medián 81 nap); szinte soha nem ELSŐ (14–17%) | 3–6 hónapos célpont, nem rövid távú irány. **A 57–58k tézis (felhasználó) bejött ~5 hónap után.** |
| Cipher B / WaveTrend pontok | napi és 4H: nincs él (zöld pont 4H-n −2,1% / 38%) | csak kontextus |
| Cipher B pénzáramlás („follow the money”) | egyik állapot sem tér el az alaprátától | csak kontextus |
| RSI ≤ 18 (napi) | ~~3/3~~ → **bővítve (OKX 2018–2026): 5 epizód.** 2018-11: tovább esett, 10 napon belül −10…−25%. 2020-03: előbb −21%, aztán +21%. 2026-02, 2026-06, 2026-11: visszapattanó | **NEM megbízható long-trigger** (a 2018-as medvében végig zuhant) |
| Medve-regime, ár 5–12%-kal a 60n mély fölött | új 60n mély 10n: 16%, 20n: 23%; +5% előbb, mint −5%: 77% (~9 epizód) | mean-reversion hajlam |
| Elnyelés (negatív CVD + stagnáló ár) | nov. 23 délelőtt → +5% kilövés (1 eset) | **bikás**; detektor beépítve (realflow.absorption, OF-Suite) — nem validált |
| **Kisöpört-szűrő a kereskedési szintekre** | szint-belépő: szűrés nélkül **+17,9% (34 trade, 41%)**, szűrve **−1,4% (6 trade, 0%)** | A fantom szintek S/R-ként MŰKÖDNEK → kereskedés: MINDEN szint; ÉLŐ lista csak a likviditás-térképre |
| Coinbase-prémium | 2 hónap, szinte mindig negatív; < −10 bp → +72h −2,15% (25%) vs −10…−3 bp → −0,41% (56%) | gyenge támogatás; pozitív fordulást nem lehetett tesztelni |
| AVWAP a 60 napos mélytől | fölötte +0,54% / 50%, alatta −0,47% / 49% (10 nap); „épp alá esett” → +0,77% / 58% | **NINCS él** — nov. 24-én tévesen kezeltem medvés jelként |
| Cipher B divergencia | napi n=2, 4H n=3–4 | eldönthetetlen (kevés minta) |
| Kompozit (újrafuttatva) | OOS 47,3%, PF 1,15, +41% nettó, max DD −55% | továbbra sem irányjelző |
| SWING (újrafuttatva) | −7,8%, 1/7 nyerő | nem működik |
| **B-terv: lesöprés-long a 60n/éves mélynél** (OKX 4H 2021-11–2026-11; trigger: 4H záró < mély+0,85%) | Odajutás (medve, 5–9%-kal a mély fölött, 15 epizód): 10 nap 30%, 20 nap 40%. Trigger után medvében **10/10** a mély alá megy; **mélység medián −9,7%**, 75%: −13,4%, 90%: −15,5%. Visszavétel-long, stop −2,24%: medve 4 T1 / 3 stop, **+0,08R**; mély alatti stop / mélyebb söprés / −10%-os limit sem jobb | **NINCS él** — a 53 900-as stop a tipikus söprés-mélységen belül van. B-terv lefokozva figyelésre |
| **Söprés-elutasítás short** (OKX 1H 2024-11–2026-11, medve-regime, a 2 napos csúcs fölé söpör, majd 1H záró vissza alá; stop a söprés fölött; cél 2R, 72 óra) | összes n=42: 29% 2R, −0,12R · **5–12%-kal a 60n mély fölött n=13: 8% 2R, 85% stop, −0,69R** · >12%: n=28, 39% 2R, +0,18R | **A regime-szűrő adattal alátámasztott.** Nov. 27-én az S1 (61 432, 11,4%) ezért nem volt ideális, bár ez az egy eset bejött. |
| **Letörés-SHORT a 60n mélynél** (OKX 4H 2021-11–2026-12, medve; belépő az első 4H zárón a mély +0,85% alatt) | n=11: stop +4% / cél −8% → **8 cél, 3 stop (+1,2R átlag)**; +3/−6% 7/4; +5/−10% 8/3. A legutóbbi: 2026-11-19 62 365 → +11,6% MFE | **Validált (kis n)** → watcher S4 |
| S4 × napi RSI a belépéskor (11 eset) | belépéskori RSI 20,8–39,2; a két legalacsonyabb (21,8 és 20,8) **mindkettő CÉL** | Az alacsony RSI nem rontotta az S4-et. Ha most triggerel, az RSI kb. 17 lenne (a mintán kívül) |
| **Coinbase-prémium – ÚJRAVALIDÁLÁS (dec. 3., 100 nap 1H)** | +72h: ≤−15 bp −0,6% (35% fel) · −15…−10 −2,0% (27%) · −10…−3 +0,8% (59%) · >−3 −0,8% (26%). Nem monoton. Félidők: 2. fele <−10 −1,8% vs ≥−10 **−2,8%** (fordított) | **NINCS stabil él** → a watcherben csak INFO (dec. 3.) |
| **7 napos mély letörése, SHORT** (OKX 4H 2021-11–2026-12, medve; 4H záró a 7 napos mély alatt; stop +3%, cél −6%) | összes n=70 +0,29R · **<5%-kal a 60n mély fölött n=30: 53% 2R, +0,60R** · 5–12%: n=19, 11% 2R, **−0,47R** · >12%: n=21, +0,52R | **Validált → watcher S5.** A dec. 3-i 59,4k → 56k esés az 5–12%-os (vesztes) sávból indult |
| Visszateszt-short a letört szintre (ugyanaz) | <5%: n=18 +0,44R · 5–12%: −0,31R · >12%: +0,19R | **dec. 3-tól a watcherben: S6** (stop max(csúcs, szint) +1%, célok 1R / 2R) |
| **Hash ribbon VÉTEL** (a kapituláció vége: hashrate SMA30 > SMA60, és ár SMA10 > SMA20; 2015–2026, n=20) | +90n átl. **+18,7%** (65% fel) vs alapráta **+22,7%** (59%). 2025–26-ban 6-ból 4 negatív (−21%, −10%, −21%…). 90 napon belüli max visszaesés medián −9,6% | **NINCS él az alaprátához képest**; medvében rossz. Dec. 5-én: kapituláció folyik, vételi jel nincs |
| **Trendforduló-LONG** (OKX 4H 2021-11–2026-12, medve; cél 2R, 10 nap) | véletlen long (alapráta) n=659 +0,00R · 7 napos csúcs kitörése n=59 **−0,04R** · + új 60n mély az utolsó 10 napban n=9 **−0,39R** · ugyanez struktúra-stoppal (−11,7%) n=9 −0,21R, 0 cél | **NINCS long-él medvében.** Nem-medve regime-ben a 7 napos csúcs kitörése n=124 +0,12R (gyenge) |
| **Felpattanás-LONG medvében: első napi záró az EMA20 fölött** (előtte ≥8/10 nap alatta; stop a 10 napos mély ×0,99; OKX napi 2018–2026) | fix 2R: n=13, 46% nyerő, **+0,38R** · EMA10-trail: n=26, 31% nyerő, **+0,34R**, össz +8,8R · átl stop 12% | **Validált (kis n) → watcher L3, 1–2x tőkeáttétel** (dec. 5.) |
| **Sáv-fade a likviditás-széleken** (medve, OKX 4H 2021–2026; söprés a 7 napos csúcs/mély fölé/alá + 4H visszazárás; stop a söprés szélén túl) | SHORT a csúcson n=33: 2R-cél +0,09R; **5–12%: −0,62R (n=8)**; **>12%: +0,32R (n=25)**. LONG a mélyen n=31: −0,13R; <5%: −0,10R; 5–12%: +0,36R (n=11, kis minta). **Cél a sáv túloldala: −0,50R / −0,45R** (ritkán ér át) | „Short fent, long lent” ÖSSZESSÉGÉBEN NEM működik. Csak a >12%-os short-fade pozitív → **watcher S7** (dec. 6.) |
| **ETF-áramlás (FlowX/Farside, 2024-01–2026-12, 745 nap; belépés a következő nap zárón)** | 5 napos összeg < −1 Mrd$ → +10n **−6,7%** (28% fel, n=75) vs alapráta +0,9% (51%); > +1 Mrd$ → +2,6% (59%). Félidők: <−1 Mrd$ 1. fele −0,0% (n=15), 2. fele −8,3% (n=60) | **Közepes, trendfüggő** (főleg a medve-szakaszban erős). Info-sor a riasztásokban + flowx_log.csv |
| **NY-nyitás fade (Chento: „az első 10–15 perc után ellentétes gomb”)** (OKX 5m, 2026-05–12, 138 nap) | 15 perc: +60p +0,06% (56%) · ≥0,6%-os nyitómozgás: fade 38% nyer, +120p −0,43% | **NINCS él** (nagy mozgás inkább folytatódik) |
| **FlowX pénzáramlás méretosztályonként (bálna / közepes / kisbefektető) + CVD spot/perp** (FlowX /api/ohlc, Binance 1H, 2026-08-31 → 12-16, 2 554 óra; nettó áramlás ÷ forgalom, 4h és 24h visszatekintés → 4h / 24h / 72h előre; nem átfedő minták) | 30 kombinációból egyik sem stabil: korreláció −0,10…+0,23, |t| < 1,4 (egy kivétel: spot CVD 4h → 72h t −2,2, n=35 – 30 próbánál ez véletlen is lehet). A felső/alsó 20%-os áramlás után a hozam különbsége nem következetes | **NINCS mérhető él** (csak Binance; a felület több tőzsdét összesít). A pénzáramlás LEÍRJA, mi történt, de előre nem jelez. Csak info. |
| **S5 (7 napos mély letörése) finomabb bontásban** (OKX 4H 2021-12 → 2026-12, medve; dec. 17.) | 60n mély alatt: n=19, 63% 2R, **+0,89R** · 0–5%: n=13, 38% 2R, **+0,15R** · 4–6%: n=6, **−0,50R** · 5–12%: n=19, −0,47R · >12%: n=21, +0,52R | A korábbi „<5%: +0,60R” szinte teljesen a 60n mély alatti esetekből jött → **S5 regime-sáv: 0–12% tiltva** (dec. 16-i vesztes trade után) |
| **NY-nyitás fade, 30 perces változat (Chento, dec. 14.: „30 perc után vakon az ellenkezője”)** (Binance 5m, 2023–2026, 1030 nap) | fade 60p: 52%, +1,8 bp (t 0,88) · 2h: 50% · zárásig: 50%, −4,7 bp · 2026, nagy nyitómozgás: zárásig fade −32 bp, 46% (n=134) | **NINCS él** (érmefeldobás; 2026-ban inkább folytatódik) |
| **Dwell flip/reject (Chento fő szabálya)** (OKX napi 2018–2026, 200 napos dwell, stop a blokk túloldalán, 2R) | **flip↓ short n=23 +0,58R** (medve +0,90, bika +0,40) · **reject↓ short n=136 +0,18R** (5–12%-os medve-sávban +0,44R) · flip↑ long +0,10R · reject↑ long −0,10R · 4H mind ~0 | ✅ **S8 (flip↓), S9 (reject↓)** a watcherben, regime-szűrő nélkül |
| **Hét napja (Chento, dec. 17.: szerda = hét közepi fordulat, K–Sze–Cs a legtisztább, H/P kerülendő)** (OKX napi UTC, 2018-01 → 2026-12-16, n=466/nap; `tools/bt_napok.py`) | a nap iránya ellentétes az előző 2 napéval: H 51% · K 57% · **Sze 50%** · Cs 52% · P 48% · Szo 49% · V 55%; medvében Sze 46%; **2025-10 óta Sze 33%** (n=64). Sze+Cs vs H+K: 50% (medve 47%), fade −0,18%/hét, t −0,75. Hatékonyság (|C−O|/sáv) H–P 0,42–0,46, hétvége 0,36–0,42 | **NINCS él** – az állítás nem igazolható, a szerda inkább folytat |
| Hálaadás (8 év) | 3/8 év ≥2× range, mind esés (−6…−9%); 2022–25: mindkét nap a szokásosnál nyugodtabb | nem konzisztens |
| **Tiszta lappal, régi beállítások nélkül** (dec. 27., a felhasználó kérése; `tools/bt_friss_szem.py`, OKX 1H 2020-05–2026-12-27, 0,1% költség) | A) 100 leghasonlóbb múltbeli óra (6 jellemző): 24h −0,69% (t −2,4), 72h −0,97% (t −1,7), előbb −2,5% 55% / +2,5% 36%, alapráta 45/43%; 2. félidő 24h −0,30% (t −1,2), a 30 leghasonlóbb 50/47% → gyenge lefelé hajlás, nem stabil. B) 60 szabály (4 típus × 5 ablak × 3 stop): 9 pozitív, t>2: 0; negyedéves újraválasztás mintán kívül n=203 +0,015R (t +0,2), félidők +0,11/−0,07 → **nincs él, a beállítások cseréje nem ad jobb jelet** |  |
| **S10 lazább „előző záró” feltétellel** (dec. 28., „Pedig esett az ár”; `tools/bt_s10_elozo_zaro.py`, OKX 1H 2020-05–2026-12-27, medve, >12% a 60n mély fölött, 0,1% költség; 3 előre rögzített változat) | élő 0,998: n=135 +0,143R (t +1,6), stop 39%; 0,996: n=151 +0,074R (t +0,8), 2. félidő −0,01; feltétel nélkül: n=179 −0,021R (t −0,3), stop 46%; kontroll +0,053R. Csak a többletjelek: n=15 +0,44R (t +1,4), 2. félidő +0,04 / n=41 +0,21R (t +1,3), 2. félidő −0,14. Az alkalom: dec. 27-én 5–7 $ hiányzott (záró 50 178 / 50 176, kellett 50 183); feltétel nélkül belépő 50 178, stop 50 805, T1 49 550 és T2 48 923 is teljesült | **Nem lazítunk**, az élő szabály marad |
| **Több lehetőség: S10 más érméken, limit short a 2 napos csúcson** (dec. 28., a felhasználó kérése; `tools/bt_tobb_lehetoseg.py`, OKX 1H 2020-05–2026-12-28, medve, >12%, 0,1% költség; előre rögzítve) | A) S10 változtatás nélkül: BTC n=136 +0,145R; **ETH n=166 +0,097R** (heti t +1,7, félidők +0,06/+0,13; kontroll −0,02R), ebből BTC-jeltől >24 órára n=87 +0,15R (t 1,4); a 8 másik érme együtt (ETH is benne) n=1434 −0,017R; SOL −0,05 · XRP −0,02 · DOGE −0,02 · BNB +0,02 · ADA −0,04 · LTC −0,02 · LINK −0,06R. B) limit a csúcson: BTC n=204 −0,06R (stop 2 ATR) / −0,05R (stop 2%), ETH −0,13 / −0,12R, minden érme −0,12 / −0,11R | B) **nincs él** (a régi n=44 +0,21R-t felülírja). A) ETH: gyenge, a többi érmén nincs → legfeljebb kísérleti C-szint, fél méret; a felhasználó csak BTC-t és legfeljebb ETH-t akar; **bekapcsoláshoz az igenje kell** |
| **Chento: konszolidáció → heves mozgás → 50% visszahúzás → folytatás, megerősítéssel** (dec. 28.; `tools/bt_50_visszateszt.py`, OKX 1H 2020-05–2026-12-28, 0,1% költség, egyetlen előre rögzített definíció) | LONG n=757 −0,03R (t −0,7; 20W MA alatt n=321 −0,05R), kontroll −0,04R · SHORT n=841 −0,13R (t −3,7; 20W MA alatt n=371 −0,05R), kontroll −0,07R. 5 perces ábrán (ahol ő rajzolta) nincs mérve | **Nincs él** |

## 2. Szabályok (a hibákból)

1. **Stop mindig a likvidációs csomó ALÁ / FÖLÉ, sosem bele, sosem kerek szám mellé.** (Nov. 24: a 59 800-as stop két long-csomó közé esett, 59 455-ig söpört és visszajött.)
2. **Belépés csak akkor, ha MINDEN feltétel teljesül.** „Majdnem” = stop-vadászat.
3. **Tőkeáttétel:** *(felülírva dec. 9-én: max 100 ÷ (2 × napi ATR%), több napra ≤ 5x)* régi szöveg: 5–10x; 20x esetén fél pozíció. Veszteség után kisebb méret.
4. **Részzárás a dokumentált ellenállásoknál**, stop break-evenre az első célnál.
5. **Egy irányban egy pozíció. Dec. 7-től HEDGE engedélyezett:** ellentétes validált jel nyitott pozíció mellett külön lábként (tőzsdei hedge mód), mindkét láb saját stoppal, fix kockázattal; az összes nyitott kockázat ≤ 2R. **Ritkán alkalmazzuk:** hedge-láb csak VALIDÁLT setupból lehet (kísérleti, pl. L4, nem).
6. **Napi záró:** a motor OKX 16:00 UTC (17:00 HU), a TradingView 00:00 UTC (01:00 HU) — mindig mondd meg, melyikről van szó.
7. **Kétféle szint-térkép:** kereskedéshez MINDEN szint (validált S/R); a „hol van vadászható likviditás” kérdéshez az ÉLŐ lista (kisöpört nélkül).
8. **Market-reversal csak R:R ≥ 2-vel** (`trade.reversal_rr_min`).
11. **Dec. 13.: a FlowX kikerült a bétából → app.flowx.trade.** Az API és a pénzáramlás-olvasó átállítva; a pénzáramlás most 4h-t is olvas (a régi olvasó csak 24h-t látott).
10. **Dec. 11-től: 20 hetes MA méretszabály** – ha az ár >20%-kal alatta van, SHORT fél méret (0,5–1% kockázat), long normál. (PLAYBOOK)
9. **Dec. 9-től:** max tőkeáttétel = 100 ÷ (2 × napi ATR%) (Chento: a pozíció bírja a napi mozgás 2×-ét). Minden válasz első sora: **TEENDŐ: semmi / SHORT / LONG** – ha nincs Telegram-jel, a teendő: semmi.

## 3. Trade-napló (felhasználó)

| Dátum | Irány | Belépő | Kiszállás | Tőkeáttétel | Eredmény | Megjegyzés |
|---|---|---|---|---|---|---|
| 2026-11-22 | LONG | 59 700 | ~63 500–64 000 (nov. 23 délután) | 20x | ≈ +127…+144% a fedezeten | terv: stop BE fölé, részzárás ellenállásnál; Huang-hír kilövés |
| 2026-11-24 | LONG | 60 400 | 59 800 (stop) | ? | ≈ −1% ár (10x: −10%) | **feltételek nem teljesültek** (L/S 2,8); stop a csomók közé esett |
| 2026-11-26 | SHORT | 60 700 (~06:30 HU) | kiszállási szabály: 1H záró 61 744 (nov. 27. 07:00 HU) · hard stop 62 000 (csúcs 62 028, 08:00 HU előtt) | ? | ≈ −1,7…−2,1% ár | **TANULSÁG: belépés, amikor a fő feltétel (L/S > 2,6) már nem állt (2,57) → a 2. szabály megszegése.** A watcher jelzett (ntfy; Telegram még nem volt beállítva). | Az A-terv triggere 01 UTC-kor teljesült (wick 61 620, záró 60 504, L/S 2,77). A belépéskor viszont az L/S már 2,57 volt (< 2,6 → a validált él megszűnt). Hard stop 62 000, kiszállás 1H záró > 61 700 esetén |
| 2026-12-07 | SHORT (S6-jel) | ~47 570 | ? (a felhasználó később „nincs pozícióban”) | ? | ? | OKX-mély 46 044, T1 45 906 nem teljesült (Binance-en igen) |
| 2026-12-09 | SHORT | 49 569 | lezárva dec. 9–10. (kiszállási ár: nem közölt) | 10x | ? | **NEM jelből.** A 4H CHoCH↑ (48 163) már megvolt, a pénzáramlás bikás volt. 10x > a volatilitás szerinti max 6x. **Tanulság: jel nélkül nincs belépés; a válaszaim első sora mostantól „TEENDŐ: semmi / SHORT / LONG”.** |
| 2026-12-13 | SHORT (S10-jel, 10:00 HU) | 48 089 (átlag, kb. 13:45 HU) | 25% ~47 530 (dec. 13.) · többlet: stop ~48 000 (dec. 13., a felhasználó szerint beállítva?) · maradék **~47 000 (dec. 14., kb. 13:00 HU)** | ? | maradék +2,3% (~+0,8R a 49 450-es stophoz) | A jel belépője 48 231 volt; a 48 089 épp a 48 086-os határ fölött van. Javasolt stop 49 450 (a 48,73–49,39k-s short-likvidációs csomó mögött), T1 47 012 (fele zár, stop belépőre), T2 45 793. FÉL méret. **A watch.py hibája miatt ugyanaz az S10 háromszor riasztott → 3 belépés (javítva dec. 13-án).** |
| 2026-12-16 | SHORT (S5-jel, 17:03 HU) | ~42 800 | **stop 44 109** (dec. 16. ~22:00 HU) | ? | −1R (−3,0%) | A jel belépője 42 824 volt, pontosan 5,0%-kal a 60n mély fölött. Utólagos mérés: az S5 éle a 60n mély ALATT van (n=19, +0,89R), a 0–5%-os sávban gyenge (n=13, +0,15R, 62% stop; 4–6%: n=6, −0,50R). **Javítva: az S5 mostantól csak a 60n mély alatt vagy >12%-kal fölötte jelez** (`regime_band: [0, 12]`). Utána az ár 45 369-ig ment. |
| 2026-12-17 | SHORT | 46 200 (kb. 16:00 HU), 1 BTC | **stop a belépőn: 46 200** (18:00–19:00 HU-s gyertya, csúcs 46 388); hogy T1-nél zárt-e felet: nem közölt | 5x | ~0 (+ az esetleges fél-zárás nyeresége) | **NEM jelből.** A söprés megvolt (15:54 HU, 1m csúcs 46 233; a 15–16 h-s 1H gyertya csúcsa 46 300), de az S10-hez egy 1H záró ≥ 46 058 kellett volna, majd vissza 46 150 alá: a 15:00 HU-s záró 45 988 volt → nem volt jel. Belépéskor +13,3% a 60n mély fölött (sávon kívül), 16:25-kor már +11,2% (tiltósávban). S10-analóg kezelés: stop 46 786 (csúcs 46 300 + 1H ATR 486), R = 586 $/BTC, T1 45 614 (16:25-ig elérve, mély 45 250), T2 45 028. A számla mérete ismeretlen → a fél méret (0,5–1% kockázat) nem ellenőrizhető. |
| 2026-12-17 | SHORT (**S10-JEL**) | jel 21:01 HU (20:01 UTC), belépő ~45 870 (a 20–21 h-s HU 1H záró); hogy a felhasználó belépett-e: még nem közölt | stop 47 032 (2,5%), T1 44 708, T2 43 546 | max 5x (napi ATR 8,7% → 5,7x, ≤5x) | **terv szerint +0,5R** (T1 44 708 elérve dec. 17. 23:00 UTC-s gyertyában → fele zárva, stop BE 45 870; a BE dec. 18. 16:00 UTC-s gyertyában ütött, csúcs 46 000). Legmélyebb pont 43 806 (dec. 18. 13:00 UTC), a T2 (43 546) 260 $-ral elmaradt. Az eredeti stopot (47 032) dec. 19. 01:00 UTC-kor ütötte volna. **A felhasználó NEM lépett be** (dec. 19-én közölte) → valós eredmény 0, a jel papíron +0,5R. | **Validált jel** (watch.py + visszajátszás WATCH_NOW 20:01 UTC megerősítette). Söprés: 2 napos csúcs 45 948 fölé, csúcs 46 485 (18:00 UTC-s gyertya), záró vissza 45 870. FÉL méret (20W MA alatt −38,7%, L/S 2,20). Regime: +12,5% a 60n mély (40 787) fölött. FlowX hőtérkép (21:02 HU): fent 46,5k 505M, 47,0k 334M → a stop a 47,0k-s csomó szélén (D1-figyelmeztetés, nem mért). |
| 2026-12-19 | SHORT (**S10-JEL**) | jel 10:00 HU (09:00 UTC-s 1H záró), belépő ~47 006; söprés a 47 273-as 2 napos csúcs fölé (csúcs 47 470); **a felhasználó belépője 47 101**, a felét már lezárta (dec. 20-án közölte; a zárás ára és a méret nem közölt; a 47,8k-s limit nem teljesülhetett, a csúcs 47 449 volt) | stop 47 971 (2,1%), T1 46 042, T2 45 077 | max 5x, FÉL méret | **lezárva** (dec. 21-én közölte: minden pozíció zárva; a zárási árak nem közöltek). Terv szerinti lefutás: T1 46 042 elérve dec. 20. 14:00 UTC → fele +1R, stop BE; a BE nem ütött (utána max 46 999), a T2 (45 077) nem jött el (mély 45 300, dec. 21. 04:00 UTC). | Validált jel (watch.py 10:21/10:22 HU). Ellene (kontextus): 4H CHoCH↑ (46 485), bálna +534M$/24h, OI +3,5%/6h. A stop a FlowX 48,0k-s csomó (197M$) és a FlowX-SMC 47,9–48,2k-s OB közvetlen közelében (D1-figyelmeztetés, nem mért). S10-újramérés T1+BE kezeléssel (OKX 1H 2024-10–2026-12, ár < 20W MA, >12%): n=66, +0,37R, 29% stop; ha a jel előtti 24h ≥ +3% (most +5,4%): n=17, +0,18R, 35% stop. |
| 2026-12-24 | SHORT (**S10-JEL**) | jel 19:00 HU (18:00 UTC-s 1H záró 49 571, Hh 49 578); söprés csúcsa 49 970; belépő-határ 49 422, érvényes 20:00 HU-ig; a felhasználónak volt pozíciója és lezárta (22:01 HU), árat nem közölt | stop 50 464 (1,8%), T1 48 678, T2 47 785 | max 5x, FÉL méret | határon belül nem volt elérhető | A riasztás után (19:03–20:00 HU) a legmagasabb ár 49 398 volt (OKX 1m), a határ 49 422 → a szabály szerint kihagyva. T1 (48 678) 19:23-kor elérve. A felhasználó 22:01-kor (HU) közölte: „Mar zartam” – volt pozíciója és lezárta; irány, belépő, kiszállás és méret nem közölt (megkérdezve). |
| 2026-12-25 | LONG (**L3-JEL**, C-szint) | jel 01:00 HU (napi záró 49 209 > EMA20 48 536, előtte 10/10 nap alatta); belépő-határ: ne lépj be 49 356 fölött, érvényes 13:00 HU-ig; **a felhasználó NEM lépett be** (dec. 25. 08:22 HU, Telegram: lemaradt a 49,2k-s vételről) | stop 42 086 (14,5%), T1 56 331, T2 63 453; alternatív kiszállás: napi záró az EMA10 alatt | 1–2x | a jel 13:00-kor (HU) lejárt. **Pontosítás 15:09 HU (Telegram): „Eldobtam emiatt a longot” → volt longja, és lezárta;** belépő, kiszállás, méret nem közölt (megkérdezve) | Kézi watch.py-futás 01:03 HU: TÖKÉLETES. Gyenge él (+0,25R, n=35, nem jobb a véletlennél). |
| 2026-12-25 | SHORT (**S10-JEL**, C-szint) | jel 15:00 HU (14:00 UTC-s 1H záró 49 746, Hh 50 288); söprés csúcsa 50 686; belépő-határ: ne lépj be 49 597 alatt, érvényes 16:00 HU-ig; **a felhasználó BENT VAN, belépője 49 741** (15:42 HU-kor közölte, határon belül; **10x**, 15:53 HU-kor közölte – a max 5x szabály fölött, jeleztük; a méret nem közölt; **15:55 HU-kor közölte, hogy LEZÁRTA** – kézi zárás a terv előtt, a 10x-figyelmeztetés után; a zárási ár nem közölt, megkérdezve; OKX 1m ár 15:53–15:55 HU: 49 449–49 562 → becsült eredmény kb. +0,4…+0,6% mozgás, kb. +0,1…+0,2R; dec. 26. 07:16 HU-kor megerősítette: lezárva, a zárási ár továbbra is hiányzik) | stop 51 135 (2,8%), T1 48 357, T2 46 968 | max 5x, FÉL méret | LEZÁRVA (kézi) | Kézi watch.py-futás 15:03 HU: TÖKÉLETES. Gyenge él (+0,08…+0,17R, n=144–162). Regime +22,0% a 60n mély fölött. |
| 2026-12-31 | SHORT (**S10-JEL**, C-szint) | jel 08:00 HU (1H záró 50 955, Hh 51 198, szúrás 51 724); belépő-határ 50 802, érvényes 09:00 HU-ig; **a felhasználó belépője 50 937** (határon belül) | **lezárva 50 200** (16:41 HU-kor közölte; teljes zárásként értve); terv: stop 52 314, T1 49 595, T2 48 236 | 5x | **+1,45% ár, +0,54R** (díj nélkül) | Belépő, stop és tőkeáttétel szabályos volt; a kiszállás a T1 előtt, saját döntésből. Szűk sáv kitörése utáni S10 (n=55, +0,01R), ezért gyenge alcsoport. |

## 4. Piaci jegyzetek és régi tervek (ARCHÍVUM, 2026-11-24 → 12-16; az aktuális állapot a 0. pontban)

- Ár ~59 800. Éves mély **55 134** (nov. 21). ATH 126 200 (2025-10-06), −52%. Heti regime BEAR.
- L/S 2,52 · OI 24h −3,3% · Coinbase-prémium −78 $ · USDT.D risk-off · Nasdaq futures esnek.
- Elveszett: AVWAP az aljtól (~60,4–60,7k), napi VWAP.
- OI-modell long-likviditás lent: **58,0–59,0k (38M $)**, 57,0–58,0k (22M), rés 56–57k, **55,0–55,5k (24M)**.
- Fib (55 134→64 600): 61,8% = 58 750 · 78,6% = 57 160.

**Long-terv:** 60% @ 58 100 · 40% @ 57 200 · stop **56 400** (a résben) · T1 60 650 · T2 62 900 · 5x.
Feltétel: L/S ≤ 2,3 VAGY likvidációs hullám + 1H záró vissza a zóna fölé, ÉS 1H WaveTrend zöld kereszt −53 alatt.
Ha 4H záró 56 400 alatt: lesöprés-long az éves mélynél (visszavétel 55 134 fölé, ~55 300, stop 53 900).

**Short-tervek:** visszateszt 60 400–60 700 (stop 61 300, célok 58 600 / 57 600) · felső zóna 66 800–67 600 (stop 68 600).

**Frissítés 13:25 HU:** ár ~60 300, 10–11 UTC között söprés 59 366-ig és visszavétel. L/S (OKX ccy=BTC, ezt nézi a kapu) 2,58–2,59 → épp a 2,6-os határ alatt = FÉL méret sáv.
OKX OI 2 órán át +1,3%, lapos ár mellett (új shortok nyílnak). Funding +0,005% (előtte −0,0005%). Coinbase-prémium −82 $ (−13,7 bp).
NQ határidős +1,7%. TV: ±5%-on belül nincs cluster; lenti mágnes 57,0–58,1k, fenti 66,7k. A tervek változatlanok.

**2026-11-25 07:00 HU:** ár ~59 070, az előző napi mély (59 260) alatt, a VWAP/VAL alatt. A taktikai short feltétele nov. 24-én 14 UTC-kor teljesült (zóna 60 558, záró 59 988), a T1 58 600 még nincs meg.
L/S 2,64 → LONG TILTVA. OI lapos, funding +0,0065%. Coinbase-prémium −14,6 bp. NQ −3,7%/24h. Hash ribbon: KAPITULÁCIÓ (nem validált).
A lenti térkép lejjebb került: motor 57 322 (x14), 5 tőzsde 57 305 (x70), TV 56 448 (x74); OI-modell ±2%: lent 42M vs fent 1M.
**ÚJ long-terv:** 60% @ 57 300 · 40% @ 56 500 · stop **55 600** (a régi 56 400-as stop a TV 56 448-as csomójába esne → 1. szabály) · T1 60 000 · T2 62 900. Feltételek változatlanok.
A felhasználó shortja (limit 60 700) NEM teljesült (csúcs 60 666) → tanulság: zónában skálázva (fele 60 450, fele 60 650), ne a zóna szélén.
**USA-adatnap mérés (OKX 1H, szept. 23–nov. 25, hétköznap, n=44):** a 13–16 UTC (14–17 HU) ablak 36%-ban emelkedett, átlag −0,31%, átlagos |mozgás| 1,04%. Az órás range 14–15 UTC-kor 1,22% (Ázsiában ~0,55%). Regime-függő, nem validált szabály.
**2026-11-25 15:25 HU (forró USA-infláció után):** 13:30 UTC-kor esés 58 824 → 57 923 (OKX perp), most ~58 400. 24h long-söprés 29 → 70M$ (az 58,5/58,0k csomók elfogytak).
Utána a taker-vétel erősebb, az OI +20M$ az árral együtt (dip-vevők). L/S 2,60–2,62 → a tömeg NEM kapitulált. NQ −3,8%, ES −2,2%, USDT.D +19 bp.
1H WT −70,6 / −66,5, zöld kereszt még nincs. (Reggel 08 UTC-kor volt egy −58,6-os zöld kereszt 59 422-n, utána −1,8% → a WT önmagában nem elég.)
Lenti térkép megint lejjebb: motor 57 073 (x12), 5 tőzsde 57 034 (x59), TV 56 073 (x64).
**Long-terv újraszintezve:** 60% @ 57 100 · 40% @ 56 200 · stop 55 600 (az éves mély fölött) · T1 59 250 (előző napi mély) · T2 61 400 (POC) · 5x.
**15:45 HU:** második hullám (NQ −4,5%), ár 57 458, mély 57 258 (OKX perp); az 57 100-as belépő még nem teljesült. L/S 2,62 → **2,55** (< 2,6 → FÉL méret engedélyezett).
OI 20 perc alatt −2,1% → long-tőkeáttétel leépül. 24h long-söprés 96M$; az 57,0k-s bin elfogyott, lent 56,0k 11M, 55,0–55,5k 33M. TV legközelebbi LENT 55 413 (x48).
WT 1H −74,8 / −67,5 (esik, nincs kereszt). Coinbase −16,9 bp, USDT.D +31 bp.
Stop marad 55 600: ha az ár eléri az 55,1–55,6k zsebet, a trigger-statisztika (medvében 10/10 alámegy) szerint az 55 029-es stop is kiüt → a szorosabb stop ugyanakkora találati esély mellett kisebb veszteség.
**16:03 HU:** mély 57 258 (14:45 UTC), az 57 100-as belépő NEM teljesült (158 pont). Visszapattanás 58 711-ig, most ~58 380.
L/S 2,55 → **2,74** (a tömeg visszavásárolt), OI +2,3% az árral → új longok. LONG TILTVA, a limitet vissza kell vonni, amíg L/S > 2,6.
15m WT zöld kereszt −62-nél; 1H még nincs (−70,3 / −69,0).
Taktikai short opció: 58 800–59 260 elutasítás + L/S > 2,6 → stop 59 800, T1 57 300, T2 56 100 (nem validált szint; az irány a validált L/S-jelből jön).
**18:36 HU:** a taktikai short trigger 17 UTC-kor teljesült (zóna 58 987, 1H záró 58 589, L/S 2,74). Utána felfutás 59 783-ig (a stop 59 800, 17 ponton múlt), most 59 471 → a short −1,5%.
L/S **2,91** (a minta legmagasabb értékei), OI +2,9% az árral → új longok. 1H WT zöld kereszt 16 UTC-kor −66,7-nél, de az ár nem érte el a long-zónát, és a kapu tilt. Coinbase −11,4 bp.
**18:40 HU – TERV (a felhasználó nincs pozícióban):** ár 59 570, napi H/L 59 801 / 57 258, napi VWAP 58 684.
OI-modell: ±2% lent 0 (a longok kisöpörve, 24h 92M$), fent 6,9M; ±5% fent 39,8M vs lent 10,8M → a közeli üzemanyag most FENT van (60–62,5k).
L/S 2,92, OI emelkedik → a validált jel lefelé mutat (72 óra), de előbb felfelé szorítás valószínű.
Motor új napi gyertyával: BUY 55 481–56 476 (x24, friss), 5 tőzsde 57 354 (x92).
- **A) Short (fő terv):** belép a 60 800–61 700 sávba, 1H záró vissza 60 800 alá, L/S > 2,6 → stop 62 000 · T1 58 700 · T2 57 350.
- **B) Short:** 62 000–62 500-ig söpör, 1H záró vissza 61 700 alá → stop 62 900 · T1 58 700 · T2 57 350.
- **C) Long:** 60% @ 57 350 · 40% @ 56 450 · stop 55 600 · T1 59 800 · T2 61 700 — csak ha L/S ≤ 2,6.
**2026-11-26 06:40 HU – belépési triggerek** (ár ~60 900, L/S 2,57):
- **S1 short:** söprés 61 500–62 300 → 1H záró < 61 500, L/S > 2,6 · stop 62 900 · T1 58 700 · T2 57 350.
- **S2 short:** 1H záró < 60 100, L/S > 2,6 · stop 61 100 · T1 58 700 · T2 57 350.
- **S3 short:** 64 500–67 700-as nagy sáv, elutasítás · stop 68 700.
- **L1 long:** 57 350 / 56 450 · stop 55 600 · L/S ≤ 2,6 (≤ 2,3 teljes méret) + megerősítés.
- **L2 long (nem validált, fél méret):** 1H záró > 61 700, visszateszt tart · stop 60 800 · T1 64 500 · T2 66 700.
**2026-11-27 16:10 HU:** 14 UTC-kor esés 61 432 → 59 024 (OI −5,6% → long-likvidáció), most ~58 900. A havi lejárat lezajlott (Deribit OI 438k → 339k BTC).
L/S 2,41 → **2,76** (a tömeg az esésbe vett → validált medvés jel). Viszont a regime +6,7%-kal a 60n mély fölött → 77% előbb +5% (ELLENE).
Coinbase −15 bp. OI-térkép: fent ±5%-on belül ~0; lent 58,0k 18M, 55,0–55,5k 46M, 54–54,5k 52M. A legerősebb lenti csomó: 5 tőzsde 56 073 (x105), TV 56 140 (x86).
**L1 újraszintezve:** 56 150, stop 54 900, T1 58 800, T2 60 350 (watch_levels.yaml). Nincs ideális belépő.
**2026-11-28 12:00 HU (szombat):** ár 59 194, alacsonyabb 4H csúcsok (60 525 → 59 832), a napi VWAP (59 731) alatt. L/S 18 órája 2,84–3,03 (tartós tömeg-long → validált medvés).
Coinbase −10,6 bp. OI lapos. OI-térkép: lent ±5%-on belül 79M vs fent 13M; 57,0k 21M, 54–55,5k ~102M. Regime +7,4% → short NEM ideális.
L1 → 56 300 (5 tőzsde 56 362 x106, TV 56 208, motor 56 221), stop 54 900, T1 58 800, T2 60 350.
**2026-11-30 09:30 HU:** 3 napos sáv: 58 188–60 987, most 59 500. L/S ~65 órája 2,9–3,2 (a >2,6 jel 72 órás átlaga −3,7% lenne → eddig nem teljesült, az ár lapos).
Coinbase −12…−13 bp, taker 4h −73M$. OI-térkép: lent 57,0–57,5k 55M (új), 54–55k ~91M; fent 62,5k 31M, 64,5–66,5k ~147M. Bányászat: hashrate 989 EH/s ↓, következő nehézség −12,1%.
**Watch újraszintezve:** S1 → söprés 62 300+, záró < 62 000 (belépő > +12% → a regime engedi), stop 63 300.
S2 törölve (60 100-nál a regime mindig tiltott volna). S3 → 65 500–66 800, stop 67 700. L1 → 56 550, stop 54 900.
Javítva: a regime-ellenőrzés a BELÉPÉSI árat nézi. Jelenlegi adatokkal az S1 és az S3 „TÖKÉLETES” lenne, ha az ár triggerel.
**2026-12-03 06:30 HU:** ár 57 450, 4 óra alatt −2,9%, L/S 3,45–3,6 (szélsőséges), Coinbase −14…−17 bp. OI-térkép: lent ±2%-on belül 85M (57,0k 41M).
A proxy long-csomók megint lejjebb vándoroltak (motor 55 359, 5 tőzsde 55 487, TV 55 341) → az éves mélyhez (55 134) értek.
**ÚJ S4 (validált):** 4H záró < 55 603 (mély +0,85%) → short, stop +4%, T1 −4%, T2 −8%. Az L1 long (56 550) marad, de a mély közelében a long-belépőknek nincs mért élük.
**2026-12-03 – NAGY ESÉS (validált setupok működtek):** S5 trigger 09:00 HU (4H záró 56 136 < 7 napos mély 57 831). T1 54 452 és T2 52 768 is teljesült 13:00 előtt (+6%, 2R).
S4 + második S5 trigger 13:00 HU (4H záró 52 493). Mély 50 943, napi RSI 16,2. A felhasználó nem lépett be (nem volt ideje).
A 59,4k-s short az 5–12%-os sávból indult volna (−0,47R átlag) → a szabály szerint helyesen maradt ki, bár ez az eset nyert volna.
Kézi futtatáshoz: `python3 watch.py --no-notify` (14:37-kor egy kézi futás véletlenül Telegram-üzenetet küldött).
**2026-12-03/04 – a jelek kimenetele (a felhasználó nem lépett be):** S5 #1 (56 136): +2R ✓. S5 #2 (52 493): T1 ✓, utána BE → +0,5R. **S4 (52 493): STOP 54 593 (−1R)**, a dec. 3-i 20 HU-s 4H csúcs 55 030 volt.
A 14:55-ös tanácsom („short most 52,5k-n”) ezzel stopot kapott volna. Az S6 visszateszt (55 710) nem triggerelt: csúcs 55 030.
**Dec. 4. 09:00 HU:** S4/S5 árfeltétel (4H záró 50 586), de (1) esemény-ablak (Deribit-lejárat), és (2) **a backtest 10 napos (S4) / 24 órás (S5) szünetet tartott két esemény között → a watcherbe beépítve.** Ez a jel a tesztelt definíción kívül esik.
**2026-12-04/05 ÖSSZEOMLÁS (50,6k → 41,2k):** a visszajátszás (WATCH_NOW) szerint az **S6 dec. 4. 21:03 HU-kor TÖKÉLETES volt**: belépő 48 761, stop 51 949, T1 45 574 és T2 42 386 is teljesült (+2R).
Az S5-letörések 21h és 01h HU-kor a 24 órás szünet miatt kimaradtak (a −15%-os 4H gyertya is!). A dec. 4. 09h S4/S5-jelet a szünet + a lejárat-ablak blokkolta.
A visszajátszásban az L/S, a Coinbase és az elnyelés ÉLŐ érték (nem korabeli) → a 21:03-as tényleges ellenőrzés eltérhetett.
**HIBA (az én hibám):** az S6 élesben SOHA nem jelezhetett (dec. 3–5.): a watcher 60 db 4H gyertyát kért le, az S6 ≥62-t igényelt. Dec. 5-én javítva (100 gyertya).
Ezen felül: adat-önellenőrzés (kevés adat → „⚠ FIGYELŐ HIBA” Telegram), és `watch_selftest.py` regressziós teszt (dec. 3. S5/S4, dec. 4. S6 → mind OK).
**Rendszerhiány:** nincs trendkövető „runner” (minden setup fix 2R). A SWING-réteg −7,8% volt. Javaslat: trailing-stopos runner tesztje az S4/S5/S6-ra.
**2026-12-06 – FlowX-adatok a felhasználótól (pillanatkép, NEM validált):** az összes tőzsdés likvidációs becslés ±5%-on belül fent 735M$ (46 323-ig), lent 357M$ (41 911-ig), 2,1×.
ETF 30 nap: −7,9 Mrd$, 22 munkanapból 2 beáramlás. Whale money flow 24h: bálnák −1,14 Mrd$, retail +424M$.
**A Hyperliquid smart money adatot visszaépítettük** (engine/hlwhales.py, egyezik a FlowX-szel): ≥1M$ nyereségű tárcák BTC nettó −338M$ (142 short / 120 long), Apex −169M$.
Naplózás: `hl_log.py` → data/hl_smart.csv. **Dec. 7-től külön, állandó naplózó session** (session_01HH1UqLKd8WsnZhmvXB3hta, trigger trig_01MDt5RwRjovixUS2imShLDc, 4 óránként :03-kor). A fresh routine NEM tudott pusholni. Validálás ~6 hét gyűjtés után (visszamenőleg előretekintési torzítás lenne).
**2026-12-07 08:45 HU:** ár ~47,8–48,1k (+17% a 40 787-es mélyről; az FTX-féle visszapattanás +17% volt). OKX OI 6h +14%, funding −0,012%, L/S 2,48 → 2,16 → **új shortok nyílnak az emelkedésbe**.
Smart money: −338 → −308 → **−280M$**, Apex −169 → **−75M$** (fedeznek). FlowX: bálnák +841M$; likvidáció ±8% kiegyenlített: fent 1,0 Mrd$ 51 567-ig, lent 956M$ 43 928-ig.
Setup nincs. Az S7 szintje (7 napos csúcs) a következő napokban 61,5k-ról lefelé gördül.
**CHENTO-ELLENŐRZŐLISTA (FlowX-készítő módszere, dec. 7.) – minden elemzésnél: `python3 elemzes.py`**
1) Dwell-zónák (napi/4H): flip = long, reject = short (NEM validált – tesztelendő). 2) FlowX likvidációs csomók (minden tőzsde).
3) Valós likvidáció vs ármozgás (gyenge/erős squeeze). 4) ETF 5 nap (validált-trendfüggő), smart money kohorsz, OKX L/S/funding/taker.
5) New York-i nyitás: Chento szerint 15/30 perc után fordul – MÉRVE NINCS ÉL (n=1030, dec. 15.). FlowX bálna/közép/kisbefektető áramlás: csak a felületen (kép).
FlowX nyilvános API (bejelentkezés nélkül): /api/etf-flows, /api/liq-heatmap/BTCUSDT, /api/liquidations/{market,series,events}, /api/hyperliquid/cohorts/<név>/positioning → engine/flowx.py.
**L4 (KÍSÉRLETI) beépítve dec. 7.:** kapitulációs visszateszt-long, zóna 40 787–42 011, stop 38 748, 1x fél méret (n=5: 3 nyerő / 2 stop). Chento 40 850-en longol.
**Chento, dec. 7. stream (tanulságok):** (1) Tőzsdeminőség: OI/forgalom < 20% → B-book vagy wash trading gyanú (OKX ~10%!) → a forgalom-alapú (taker) jeleket óvatosan, az OI-alapúakat erősebben. (2) Kockázat: előbb a stop %, abból a méret és a tőkeáttétel; a stophoz nem nyúlunk; R:R ideálisan 1:4; „madárként egyél, elefántként…” = kis veszteség, hagyd futni a nyerőt. (3) Hedge: long a mélyről + kisebb short kulcsszinten, a stop break-evenre. (4) CVD-divergenciát csak 1H/2H/4H/1D-n néz. (5) A szintjei: 45k söprés, 40,7k, 50k, 52,4k, 53k. Mélypont 60% eséllyel.
Kézikönyv: btc-signal-engine/PLAYBOOK.md (profi gondolkodás + mi validált).
TEENDŐ: runner/trailing teszt (R:R 1:4 felé) · dwell flip/reject backteszt · ~~NY-nyitás-fordulás backteszt~~ (kész: nincs él) · a felhasználó további tananyagot küld.
**ADATMENTÉS (dec. 16-tól):** a 4 óránkénti naplózó (`hl_log.py`) a `flowx_snap.py`-t is futtatja → `data/snap/<nap>/<ÓÓPP>.json.gz` (minden FlowX-végpont nyersen: hőtérkép, likvidációk tőzsdénként, ETF, HL, pillanatkép, Binance könyv, OHLC bálna-mezőkkel, felületi pénzáramlás) + `_elemzes.txt.gz`, és `data/flowx_ohlc_binance_1h.csv` (2025-08 óta, bálna-mezők 2026-08-31 óta).
**FIGYELENDŐ (dec. 14-i stream, még nincs mérve):** (a) „sáv közepe = no-trade” (7/30 napos sáv közepén nincs belépő) · (b) likviditás sávgyűrűnként (3–5%-os fal) – a FlowX-napló kiértékelésekor · (c) követés hiánya egy nagy elutasító gyertya után = elnyelés · (d) Nasdaq/S&P emelkedése alatt a BTC nem esik tovább (dec. 14–15-én NEM jött be) · (e) szűk sáv után a kitörés irányával szembe ne.
**Nyitott taktikai short kezelése:** stop 60 750-re (a zóna és a tegnapi csúcs 60 666 fölé), T1 58 600-nál 50% + BE.

## 5. Naptár / események (ami eddig kimaradt)

| Mikor | Esemény | Miért számít |
|---|---|---|
| ~nov. 25–26 | **Nehézség-igazítás kb. +8,5%** | a bányászok önköltsége ~8%-kal nő (flotta-átlag kikapcsolási ára ~55k → ~60k) |
| **nov. 26 (csüt.)** | **Hálaadás** — USA tőzsdék zárva | vékony likviditás, nincs ETF-áramlás |
| **nov. 27 (pén.)** | **Havi opciós lejárat (Deribit 09:00 HU): ~112k BTC (~6,7 Mrd $)**, max pain 72k, put/call 0,91 · CME-lejárat · USA félnap | volatilitás a lejárat körül |
| dec. 4 (pén.) | lejárat: **58k put 6 642 BTC** (a legnagyobb strike) | **58k opciós csatatér** = egybeesik a long-zónával |
| nov. 30 (hétfő) | havi gyertya zárása (november a legrosszabb hónap az adatsorban, −26%) | |
| dec. 25 (pén.) | negyedéves lejárat: ~163k BTC, max pain 72k, nagy put 60k (6 880) | |

## 6. Teendők állapota (2026-11-24)

**KÉSZ:**
- ✅ CROWD GATE (`trade.crowd_gate`, config `trade.crowd_gate`) — adat alapján hangolva (2,6 / 2,3)
- ✅ ÉLŐ likviditás-nézet (`liquidity.build` → `live_above/live_below`) + Pine LiqMap kapcsoló (alap: KI, mert a szűretlen a validált S/R)
- ✅ OI-alapú likvidációs modul: `engine/oimap.py` (dashboard: OI-ALAPÚ LIKVIDÁCIÓS TÉRKÉP)
- ✅ Reversal R:R-alsó határ (`trade.reversal_rr_min: 2.0`)
- ✅ Elnyelés-detektor: `realflow.absorption` + OF-Suite „Elnyelés (z)” sor és riasztás
- ✅ Opciós modul: `engine/options.py` (Deribit: lejáratok, max pain, P/C, csatatér-strike-ok)
- ✅ Bányászati modul: `engine/mining.py` (hashrate, hashprice, nehézség, kikapcsolási árak, hash ribbon)
- ✅ Makró: `macro.py` Yahoo-forrással (Stooq tartalék) + élő NQ/ES határidők
- ✅ Coinbase-prémium: `realflow.coinbase_premium`
- ✅ Binance (top trader/számla L/S, OI) és Bybit L/S: `realflow.binance_crowd/bybit_crowd` — **csak helyi gépen** (felhőből 451/403)
- ✅ Kompozit „NEM validált irány” jelölés a dashboardon
- ✅ Újravalidálás: L/S, Coinbase-prémium, AVWAP, Cipher-divergencia, szint-belépő, swing, kompozit (lásd 1. pont)

- ✅ **Óránkénti figyelő:** `watch.py` + `watch_levels.yaml`. Ütemezett feladat „BTC belépő-figyelő (óránként)”, trigger `trig_01V1CZ4p1Z8BTX73CNbhpA1y`, cron `3 * * * *` UTC, minden futás friss session, push + e-mail értesítés.
  **Tökéletes-szűrő:** Telegram/ntfy belépő-üzenet CSAK akkor megy, ha minden pont teljesül.
  KÖTELEZŐ (dec. 2-tól): R:R ≥ 2, nincs ellentétes pozíció (5. szabály), nincs esemény-ablak, validált setup-típus (az L2 nem az).
  INFO: tömeg L/S (ha ellene → fél méret) + Coinbase-prémium (dec. 3-tól). MEGERŐSÍTŐ (régi lista, a CB már nem): Coinbase-prémium (short < −10 bp / long ≥ −10 bp), elnyelés-detektor nem ellene, regime (shortnál: medvében 5–12%-kal a 60n mély fölött = ELLENE).
  **Nov. 27-től a felhasználó kérésére CSAK ideális („tökéletes”) belépőre megy üzenet;** a pozíciókezelési üzenetek ki vannak kapcsolva (`position: null`). MINTA: `WATCH_SAMPLE=S1 python3 watch.py [--send]`.
  Telegram: @Btcriasztasbot, chat id 1710773583. A tokent a felhasználó teszi be a környezet változói közé (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID). SOHA ne commitold.
  **A szintek változásakor a `watch_levels.yaml`-t frissíteni + pusholni kell**, a figyelő mindig a branch legfrissebb állapotát olvassa. A nyitott pozíciót a `position:` blokk írja le (null, ha nincs).

**MÉG NYITOTT:**
1. **ETF-áramlás:** farside Cloudflare mögött (403) — felhőből nem érhető el; helyi gépen az `etfflow.py` működhet.
2. **Binance/Bybit adat** a te gépedről (Remote Control) — a kód kész, csak a futtatási hely kell.
3. A CROWD GATE hosszabb távú validálása (OKX csak ~30 nap 1H L/S-t ad; a napi adat 180 napos).
4. trap_watch backteszt · walk-forward súly-optimalizálás · SWING réteg újragondolása.
