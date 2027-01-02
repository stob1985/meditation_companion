# TAPASZTALATOK – bizonyított / feltételezés / sikertelen / tesztelendő / saját hibák

> Döntéshez gyors áttekintés. A részletes számok és a módszer: `STATE.md` 1. pont (sorszám: [S1.x] = a táblázat sora).
> Új eredmény → ide 1 sor (a megfelelő kategóriába) + STATE.md 1. pont részletesen. Ne töröljünk, ha valami kategóriát vált, helyezzük át dátummal.

## A) BIZONYÍTOTT (mért, beépítve)

> ⚠ Dec. 23–25.: az újramérés (hosszú idősor, 0,1% költség) felülírja a régi számokat; ami nem ment át, a C) részben van. S6, S8, S9 még NINCS újramérve.

| Mi | Szám | Hol használjuk |
|---|---|---|
| Letörés a 60 napos mélynél (S4) | újramérve n=13–15, **+0,3…+0,8R**, 2024 okt. óta gyengül (régi: n=11, +1,2R) | watch.py, A-szint |
| 7 napos mély letörése (S5) CSAK a 60n mély alatt | újramérve n=6–7, **+0,9…+1,5R** (régi: n=19 +0,89R). >12% fölött nincs él → C) | watch.py, `regime_band [0,999]`, A-szint |
| Visszateszt-short (S6) <5% / >12% | n=18 +0,44R / +0,19R (**nincs újramérve**) | watch.py, C-szint |
| Dwell flip↓ / reject↓ napin (S8/S9) | n=23 +0,58R / n=136 +0,18R (**nincs újramérve**) | watch.py, A / C-szint |
| 2 napos csúcs söprése 1H, >12% (S10) | újramérve n=144–162, **+0,08…+0,17R** (gyenge) | watch.py, C-szint, fél méret |
| Felpattanás-long EMA20 fölött, medve (L3) | újramérve n=35 +0,25R, **de a véletlen medve-long is +0,27R** → a jel nem ad hozzá | watch.py, C-szint, 1–2x |
| Short-tiltósáv: medvében 5–12% a 60n mélytől | söprés-short −0,69R, S5 −0,47R, S7 −0,62R | minden short (kivéve S8/S9) |
| ETF 5 napos összeg < −1 Mrd$ | +10 nap −6,7%, 28% fel (n=75), trendfüggő | info-sor |
| 20W MA alatt >20% → shortnál gyengébb él | +0,11R vs +0,29R | short fél méret |
| Volatilitás → tőkeáttétel | ATR 6,5–10%: 10x 7 napon belül 21–33% likvidáció | max 100 ÷ (2 × ATR%) |
| Nagy lenti likviditás-medence elérése | 180 nap: 73%, de szinte soha nem ELSŐ | hosszú távú célzóna, nem rövid távú irány |

## B) FELTÉTELEZÉS (használjuk infóként, de NINCS mérve → döntést nem adhat)

| Mi | Miért figyeljük | Mérés feltétele |
|---|---|---|
| FlowX likvidációs hőtérkép, gyűrűk (±2/3/5/8/10%) | HOL reagálhat az ár; Chento ezt nézi | hőtérkép-napló dec. 16-tól → ~6 hét |
| Hyperliquid smart money (≥1M$ nyereség) | profik pozíciója | napló dec. 6-tól → validálás ~2027 jan. közepe |
| SMC (BOS / CHoCH, order block) | struktúra, pl. „4H záró 46 150 fölött = CHoCH↑” | nincs mérve → csak info |
| Funding, OI-változás, orderbook-falak | túlzsúfoltság, falak | FlowX-napló |
| Elnyelés-detektor (CVD vs ár) | nov. 23: 1 eset | nincs elég eset |
| Sáv közepe = nincs belépés (Chento) | részben fedi a regime-szűrő | backteszt kell |
| Követés hiánya egy elutasító gyertya után = elnyelés | Chento, dec. 14. | backteszt kell |
| Nasdaq/S&P emelkedése alatt a BTC nem esik tovább | dec. 14–15-én NEM jött be (n=1) | Yahoo-adattal mérhető |
| Order-flow 15 perc + nagy tételek, footprint (elnyelés a szinten) | Chento: „elnyelést és volument akarok látni” | dec. 17-től látjuk; a footprint csak pár órára visszamenőleg → előre naplózni kell |
| Lassú odaérés a szinthez → áttörés valószínűbb, fél kockázat | Chento, dec. 17. | mérhető OKX 1H-n |
| Megerősített áttörés = 2. visszateszt | Chento, dec. 17. | mérhető (S6-variáns) |

## C) SIKERTELEN (lemérve, NINCS él → nem használjuk döntésre)

| Mi | Eredmény |
|---|---|
| Kompozit irány (engine/signal.py) | OOS 45,7–47,3% pontosság |
| SWING réteg | −5,2…−7,8% |
| Liquidity gravity A | anti-jel (23–24%) |
| **S7 és S5 >12% ÚJRAMÉRVE (dec. 23., `tools/bt_audit.py`, 2020-10–2026-12, 0,1% költség, 2 medve-definíció × 2 kezelés)** | S7 n=30: −0,09…−0,17R mind a négyben · S5 >12% n=23–26: −0,25…+0,09R → **egyiknek sincs éle.** A régi +0,32R / +0,52R rövidebb mintán, költség nélkül készült |
| **L3 ÚJRAMÉRVE (dec. 23., `tools/bt_l3.py`, OKX napi 2018–2026, költséggel)** | fix 2R n=35 +0,25R (±0,23, félidők +0,28/+0,23), 43% nyerő; véletlen medve-long azonos stoppal n=217 +0,27R (átfedő) → **a jel nem jobb a véletlennél**. EMA10-trail +0,20R (±0,27) vs +0,01R – bizonytalan. A régi +0,38R kisebb mintán (n=13) állt |
| Új 7 napos csúcs megütése medvében (20W MA alatt), irányfüggetlen teszt (dec. 24., `tools/bt_uj_csucs.py`, 2020–2026) | n=96: 24h −0,06% (49% fel), 72h −0,07% (50%), +3% előbb 42% / −3% előbb 38%; 24h ≥ +5% után n=18: +0,14% (50%); alapráta n=1003: −0,07% (49%) → **sem a követés, sem az ellene-shortolás nem ad élt** |
| S10 szintjei újramérve (dec. 25., `tools/bt_szintek_s10.py`, OKX 1H 2020-05–2026-12, ár < 20W MA, >12%, 72 óra, 0,1% költség, n=135) | Elérés a stop előtt: −2,5% 54% · −2,8% 50% · −4,5% 30% · −5,6% 24% · −6,5% 19% · −9,5% 5%; kontroll (minden 6. óra, átfedő) 50/46/30/23/18/7% → **a jel alig jobb a véletlen időpontnál.** Stop a csúcs + 0,5/1/2/3 ATR: +0,07/**+0,14**/+0,09/+0,05R (±0,09) → marad az 1 ATR. Long-limit −2,5…−6,5%-kal lejjebb (3% stop): −0,02…−0,32R (n=27–86), −9,5%: n=8 +0,28R (nem eldönthető) → **visszavétel-long: nincs él** |
| „Fent sok a likvidáció, tehát long” (dec. 24.; `data/flowx_log.csv` liq_up5/liq_dn5, 12-07–12-24, OKX-ár 24 órával később) | Fent ≥60%: n=19, 24h átlag −0,80%, 32% ment fel · lent ≥60%: n=19, +0,43%, 53% · mind: n=96, +0,03%. Átfedő minta, 17 nap → **nem bizonyít semmit, de a longot sem támogatja**; újramérni, ha hosszabb a napló |
| Trendkövető belépő KÖVETŐ kiszállással (dec. 24., `tools/bt_trendkoveto.py`, 5 ismert szabály, 2020-05–2026-12-23, költséggel, tőkeáttétel nélkül) | LONG mind az 5-ben pozitív a teljes időszakon: 4H 55/20 n=87 +3,22% (t 2,0), EMA20/50 n=131 +2,03%, SMC n=244 +0,93%, D20/10 n=32 +13,7%, D55/20 n=19 +13,8% (részben a BTC emelkedő trendje). **20W MA alatt viszont ~0:** 4H 55/20 n=34 +0,91% (t 0,6), 2025-10 óta n=14 −0,26%. SHORT: nincs él. → medvében nem bizonyított; 20W MA fölé térve érdemes újranézni. Kísérleti jelként felajánlva a felhasználónak (dec. 24.) |
| „50k+, 51–52k napi 48,5k fölötti záró után” (idézet Telegramon, dec. 24., forrás nem közölt; `tools/bt_zaro_cel.py`, analóg: L3-trigger, 14 nap) | n=35: +3,1% 69% (63% a −5% előtt) · +5,2% 54% (49%) · +7,2% 43% (37%). Minden medve-nap: 74/58 · 60/45 · 46/34% → **a záró nem ad érdemi többletet** |
| Long-ötletek a felfelé mozgásokra (dec. 23., `tools/bt_kimaradt.py`, OKX 1H 2020-10–2026-12, költséggel) | mély-söprés long n=689 −0,01R (20W MA alatt 5–12%: n=132 +0,14R, t 1,6 – kb. 40 bontásból, nem bizonyíték) · 48 órás kitörés nagy forgalommal n=499 −0,02R · impulzus-long n=250 −0,02R · véletlen long −0,02R → **nincs él** |
| Kilövés-fade short (dec. 23., a dec. 22-i 45,4k→49,6k→47k után; `tools/bt_s10_ablak.py`, OKX 1H 2024-10–2026-12-19, ár < 20W MA, >12%; új 2 napos csúcs, majd első 1H záró az előző gyertya mélye alatt, stop csúcs + ATR, 1R fele + BE, 2R) | +3%/6h: n=26 −0,16R (54% stop) · +4%: n=13 +0,07R · +5%: n=8 +0,07R · +6%: n=2 −1R. **Nincs él.** S10 rögzített szinttel, 1–6 óra: n=56 +0,15R (±0,14, félidők +0,03/+0,27) → az S10 éle statisztikailag bizonytalan; 7–48 óra: összesen n=9, nem eldönthető |
| Limit-belépő „kicsivel a likvidációs csomó alá” (dec. 19., `tools/bt_liq_limit.py`, PROXY-térkép, OKX 4H 2020-05–2026-12; a legerősebb live csomó 1–6%-ra, stop csomó ± ATR, T1 1R + BE, T2 2R) | SHORT medve >12%: +0,13 / +0,14 / +0,13R (n=91–97, eltolás 0,2 / 0,5 / 1%) → stabil, de gyenge, nem jobb az S10-nél (+0,18R) és az S7-nél (+0,32R); medve 5–12%: −0,13 / −0,12 / +0,07R. LONG medve: −0,03 / +0,17 / +0,10R → az eltolástól függ (instabil), 0–5%: −0,10 / +0,13 / −0,26R. Összesen short −0,05…+0,04R, long +0,05…+0,13R. A FlowX-hőtérképnek csak ~17 napos előzménye van, valódi FlowX-szel nem mérhető. **Nem validált → Telegram-jel nincs.** |
| Limit short +2,2%-kal az ár fölött (a felhasználó 48,1k-s ötlete, dec. 19., `tools/bt_short_analog.py`; OKX 4H 2021–2026, medve, >12%, 24h ≥ +3%, stop +1,7%) | +CHoCH↑ 24 órán belül: n=51, a limit 51%-ban teljesült, akkor +0,13R, 50% stop · CHoCH-feltétel nélkül: n=153, 54% teljesült, +0,14R, 45% stop. Azonnali short ugyanott: −0,08 / −0,14R. Ilyen helyzetben 3 napon belül az ár 71%-ban +2,2%-ot, 43–46%-ban +4%-ot is emelkedett. **Gyenge → nem validált.** |
| Chento 47,8k-s shortja: stop-távolság (dec. 19., `tools/bt_short_analog.py 0.018 <stop>`, ugyanazok a helyzetek) | CHoCH↑ után (n=30 teljesült): stop +1,7% → +0,17R · +2,5% → +0,27R · +3,5% → +0,12R · +5% → +0,20R. CHoCH nélkül (n=95): +0,05 / +0,32 / +0,19 / +0,09R. A +2,5% a legjobb mindkettőben (47,8k-ról ≈ 48 990: a 48 715-ös 7 napos csúcs és a 48,5k-s csomó mögött), de a sor nem monoton → zajos, kis n. **Nem validált.** |
| *(rövidebb, költség nélküli minta, mint az érvényes +0,08…+0,17R)* S10 távoli második céllal (Chento dec. 20-i ~6R-es célja; OKX 1H 2024-10–2026-12, ár < 20W MA, >12%, n=66, T1 1R-nél fele + BE) | T2 2R/72h +0,37R (29% éri el) · 3R/120h +0,39R (17%) · 4R/240h +0,32R (11%) · 6R/240h +0,30R (3%). A stop mindegyiknél ~30%. **A távoli cél nem javít → marad az 1R/2R.** |
| Likviditás-aszimmetria mint irány („fent több → oda megy”) | 38% fel vs 51% alapráta |
| Tömeg L/S (OKX) mint kapu | újramérve gyenge, instabil → csak info / fél méret |
| Coinbase-prémium | nem monoton, a félidők ellentmondanak |
| AVWAP a 60n mélytől | 0 él |
| RSI ≤ 18 long | 2018-ban tovább esett |
| Hash ribbon vétel | gyengébb az alaprátánál |
| Trendforduló-long medvében (7 napos csúcs kitörése) | −0,04R / −0,39R |
| B-terv: lesöprés-long az éves mélynél | +0,08R, 10/10 a mély alá megy |
| „Short fent, long lent” sáv-fade összességében | long −0,13R, a túloldal célja −0,5R |
| NY-nyitás fade 15 és 30 perc (Chento) | n=1030, 50–52%, érmefeldobás |
| FlowX pénzáramlás méretosztályonként + CVD | |t| < 1,4 minden kombinációban |
| Dwell 4H-n | ~0 él |
| Cipher B / WaveTrend pontok, pénzáramlás | 0 él |
| Hét napja (Chento, dec. 17.: szerda = fordulat, H/P kerülendő) | OKX napi 2018–26: a szerda 50%-ban fordul (n=466), Sze+Cs vs H+K 50%, fade −0,18% (t −0,75); 2025-10 óta a szerda 33% (inkább folytat); a hatékonyság H–P 0,42–0,46 |
- **Átlagos hozam órák / hétnapok szerint** (FlowX Market Data, 1M): az előző 30 nap legjobb vs. legrosszabb órája/napja a következő 30 napban 0,00% különbség, n=79, t≈0 (`tools/bt_orak_napok.py`, OKX 1H, 2020–2026).
- **Tiszta lap / a beállítások cseréje** (dec. 27., `tools/bt_friss_szem.py`): 60 egyszerű szabály közül 9 pozitív, t>2 egy sincs; negyedévente az addigi legjobbra váltva mintán kívül n=203 +0,015R → nincs él. Analógia a dec. 27-i helyzetre: enyhén lefelé (55/36%), de instabil.
- **S10 lazább „előző záró” feltétellel** (dec. 28., `tools/bt_s10_elozo_zaro.py`): 0,998 (élő) n=135 +0,14R; 0,996 n=151 +0,07R; feltétel nélkül n=179 −0,02R → a lazítás rontja. A dec. 27-i, pár dollárral lemaradt jel 2R-t futott volna, de ez n=1.
- **Több lehetőség** (dec. 28., `tools/bt_tobb_lehetoseg.py`): limit short a 2 napos csúcson, záró nélkül: BTC n=204 −0,06R, ETH −0,13R → **nincs él, a záró megvárása adja az S10 élét** (a D) 3. pont régi +0,21R-ját felülírja). S10 ETH-n n=166 +0,10R (gyenge, felajánlva kísérletinek), a többi 7 érmén −0,06…+0,02R → nincs él.
- **Heves mozgás → 50% visszahúzás → folytatás** (Chento, dec. 28., `tools/bt_50_visszateszt.py`, OKX 1H): long n=757 −0,03R, short n=841 −0,13R → nincs él (5 percesen nincs mérve).

> **Dec. 31., `tools/bt_szuk_sav.py` (OKX 1H 2020-05–2026-12-28, 0,1% költség):** szűk sáv (48 óra ≤4%) kitörésének követése: fel +0,04% / 24h, +0,29% / 72h (t 1,0, n=288); le −0,19 / −0,45% (n=232) → **nincs él**. S10 short szűk sávból jött felfelé kitörés után 24 órán belül: n=55 +0,01R; egyéb S10: n=164 +0,14R (t 1,7). A különbség nem szignifikáns → szabály nem változik, de info: ilyenkor az S10 éle nem látszik.

> **Dec. 31. (kérdés: „ha lesöpörjük a 47k-t, akkor long?”; OKX 1H 2020-10–2026-12-28, költséggel):** `tools/bt_kimaradt.py` H1, 20W MA alatt, >12%-kal a 60n mély fölött: mély-söprés long n=136 −0,18R (t −2,0). Külön a 7 napos mély söprése + 1H záró vissza fölé (stop mély − ATR, 1R fele + BE, 2R, 72 óra; egyszeri script): n=45 −0,14R, véletlen long −0,11R → **nincs long 47k-ról.**

> **Jan. 2. („megint kimaradtunk egy nagy mozgásból”; `tools/bt_kimaradt.py` H2s/H3s, 20h MA, 0,1% költség; BTC 2020-10–2026-12-28, ETH 2020-10–2027-01-02, adat: `tools/okx_1h_letolt.py`):** 48 órás mély letörése ≥2x forgalommal SHORT: BTC n=467 −0,07R, ETH n=451 +0,02R → **nincs él**. Impulzus SHORT (gyertyatest ≥2,5 ATR lefelé, forgalom ≥3x, stop a gyertya csúcsa): BTC n=234 +0,11R (t 1,6), ETH n=232 +0,18R (t 2,6), mind a négy félidő pozitív; 20W MA alatt >12%: BTC n=42 +0,20R, ETH n=59 +0,07R; 5–12%: −0,13 / −0,12R. Véletlen short −0,09 / −0,06R. **FELTÉTELEZÉS**, nem bizonyított (több ötletből választva, BTC és ETH együtt mozog). Jan. 2. 06:47-kor a felhasználó igent írt → **S11 kísérleti C-riasztásként bekapcsolva**, fél mérettel; élő eseteit gyűjteni, 10 eset után újraértékelni.

> **Jan. 2., saját trade tanulsága:** a dec. 31-i S10 short T2-je (48 236) jan. 1. 22:15 körül teljesült; végigtartva kb. +1,5R, a T1 előtti kézi zárással +0,54R (n=1).

## D) TESZTELENDŐ (sorrend = prioritás)

1. **Stop a legközelebbi nagy likvidációs csomó MÖGÉ** a fix % helyett (dec. 16: a 44 109-es S5-stop közvetlenül a 44,0k-s, 195M$-os short-csomó alatt volt → kiütötte). Adat: proxy-likviditás (engine/liquidity.py) a múltra, FlowX-napló előre.
2. **Runner / trailing stop** S4/S5/S6-ra (R:R 1:4 felé; most minden fix 2R).
3. ~~„LIMIT SHORT előkészítés” riasztás~~ **dec. 17.: a felhasználó döntése – NEM kell, marad csak az S10.** (a 2 napos csúcson előre, >12%-os sávban: +0,21R, n=44 vs S10 +0,16R, n=33; az 5–12%-os sávban mindkettő negatív).
4. Smart money + FlowX-napló validálás (~2027 jan. közepe).
5. Likviditás-gyűrűk a hőtérkép-naplóból.
6. Sáv közepe, követés hiánya, Nasdaq-kapcsolat (B pont). ~~Szűk sáv kitörése~~ kész (dec. 31.). S10 szűk sáv után: több esetnél újramérni.
7. ~~FlowX `order-flow/history`, `footprint/history` paraméterei~~ → kész (dec. 17.), flowx_deep 10–11.
8. Lassú odaérés → áttörés; 2. visszateszt mint megerősítés (Chento, dec. 17.).
9. Footprint/order-flow naplózása a flowx_snap-ba (csak néhány óra érhető el visszamenőleg).

10. **Chento-átiratokból (dec. 25.):** túllövés/előreelőzés a szinteknél, dwell vs véletlen szint, áttörés likvidáció-méret szerint, kisbefektető/bálna eltérés, orderszám → `docs/CHENTO_TELJES.md` 10. pont.

11. **S6, S8, S9 újramérése** hosszú idősoron, költséggel, véletlen-kontrollal (az S8 A-szinten riaszt!).
12. **S10 a 0–5%-os sávban:** a kód átengedi, külön nincs mérve. 13. S10-, S8- és L4-eset a `watch_selftest.py`-ba.

## E) SAJÁT HIBÁIM → SZABÁLY (hibanapló)

| Dátum | Mi történt | Ok | Szabály (CLAUDE.md 3. pont) |
|---|---|---|---|
| nov. 24. | Az AVWAP alá esést medvés jelként kezeltem | mérés nélküli jel a döntésben | #3: csak validált setup dönt |
| nov. 24., 26. | Belépés, amikor a feltétel már nem állt (L/S 2,8, ill. 2,57 a 2,6 helyett); a stop két csomó közé esett | „majdnem jó” | „majdnem” = nem; stop a csomó mögé |
| dec. 3. | Egy kézi futás Telegram-üzenetet küldött | hiányzott a `--no-notify` | #6 |
| dec. 3–5. | Az S6 élesben soha nem jelezhetett (60 gyertyát kért, 62 kellett); a felhasználó nem kapott jelet („dühös vagyok”) | nem volt adatőr és regressziós teszt | #10: adatőr, `watch_selftest.py`, visszajátszás |
| dec. 3. | Pontatlan megfogalmazás („fogalmazz pontosan”) | hiányzó kötelező mezők | KOMMUNIKACIO 4. pont |
| dec. 9. | A felhasználó jel nélkül, 10x-szel shortolt egy korábbi mondatomra hivatkozva (49 569); a CHoCH↑ már megvolt, a max 6x lett volna | a válaszaimból nem volt egyértelmű, hogy nincs jel | #1: TEENDŐ-sor |
| dec. 10. | A FlowX-adatok egy része kimaradt egy „minden adat” elemzésből | nem volt kötelező adatlista | #4, WF1 lista |
| dec. 13. | Ugyanaz az S10 háromszor riasztott → 3 belépés | a 0,998-as tolerancia miatt több gyertyán is teljesült | #7: duplikáció-szűrő |
| dec. 16. | Az S5 pontosan a 5,0%-os határon jelzett → stop (−1R) | a „<5%” él a 60n mély alatti esetekből jött; a határeseteket nem bontottam | #9: `regime_band`, a határt jelezni kell; D1 teszt |
| dec. 16. | A likvidációs series/events mezőneveit rosszul olvastam (üres eredmény); a flowx_log nem került commitba | nem volt józansági próba, és nem ellenőriztem a git logot | #5, #11 |
| dec. 17. | A FlowX `cvdPerps`-t óránkéntinek olvastam, pedig halmozott → rossz számokat közöltem | mezőjelentés ellenőrzése nélkül | #5 |
| dec. 17. | Pozíciókezelési válaszban a watch.py csak OKX-OI-ból becsült likviditását (±2% 0/7M$, „42k 28M$”) adtam meg, a FlowX minden-tőzsdés hőtérképe helyett (±2% fent 34 / lent 275M$, 42k 343M$). A felhasználónak kellett szólnia | gyors válasz a teljes WF1-adatkör nélkül | #4: likviditási számot CSAK a FlowX-hőtérképből (elemzes.py 2) / flowx_deep 5) közlünk; a watch.py OKX-becslése mellett mindig ott a jelölés „csak OKX-becslés” |
| dec. 17. | A 18:37-es helyzetképhez az elemzes.py kimenetéből csak a sorok egy részét olvastam be (a FlowX 1–9 blokk: forgalom, funding tőzsdénként, CVD, valós likvidáció, hőtérkép-változás, orderbook-falak, ETF alaponként, profil/VWAP kimaradt), a makrót (Nasdaq/S&P) nem kértem le. A felhasználónak kellett szólnia | gyorsítás sed-sorrészekkel | WF1 Tiltott: csak teljes fájlolvasás; a makró bekerült az elemzes.py 5) blokkjába |
| dec. 19. | A szintmeghatározásnál a FlowX-hőtérképből csak a legközelebbi 8 sávot (47–50k / 43–46,5k) közöltem, a távoli csomókat (fent 53,5–54,5k 499M$, 58,5k 118M$; lent 41–42,5k, 36–36,5k 464M$) és az ürességeket (38–41k 0M$, 50–53k 135M$) nem. A felhasználó szólt. A FlowX nyilvános API 35 950–58 800 között ad adatot (a modell legkisebb tőkeáttétele 5x), 28k-s szint nincs benne | a flowx_deep heatmap() csak a 8 legközelebbit írta ki | #4: a flowx_deep 5) mostantól a teljes tartományt is kiírja (≥40M$ sávok + 3000$-os zónák + a lefedett ártartomány) |
| dec. 23. | A Telegram-válasz késett: a 06:15-ös (HU) üzenetre 06:42-kor indult a munka, pedig „percen belüli” választ ígértem. Az ok nem ismert (a munkamenet ébredése késett) | nem mért válaszidőt ígértem | #6: a tg_inbox.py azonnal visszaigazol; válaszidőre nincs ígéret |
| dec. 23. | A dec. 22-i „a likviditás 24 óra alatt megháromszorozódott” állítás hibás alapú volt: a flowx_deep 5) „±5% (24h előtt)” sora az ár túloldali sávjait is beszámolta, és a régi keretet a mostani árhoz mérte | nem ellenőriztem a sor számítását | #5: a sor javítva, az összevetés kivéve |
| dec. 23. | Az S7-et és az S5 >12%-ot „validáltként” és A/B-szintként közöltem, pedig rövid, költség nélküli mintán nyugodtak | nem volt hosszabb idősoros, költséges ellenőrzés | WF4: a setupot a teljes elérhető idősoron, költséggel, több definícióval is le kell mérni (`tools/bt_audit.py`). S6, S8, S9 még nincs így újramérve (az L3 dec. 23-án megvolt) |
| folyamatos | Kontextusvesztés a hosszú beszélgetésben; a felhasználónak kellett emlékeztetnie | a szabályok a beszélgetésben éltek, nem a repóban | ez a dokumentumrendszer + WF8 |
| dec. 24. | Az S10-jelnél a Telegramon saját számítású belépő-határt írtam (49 120), a rendszeré 49 422 volt, és az ár (49 398) már alatta volt; kb. 10 másodperc múlva javítottam | a kézi `watch.py --no-notify` nem írta ki a határt, fejből pótoltam | a határ mostantól a kimenetben van (`BELÉPŐ-HATÁR` sor); csak onnan másolható, és az árat ehhez kell mérni a TEENDŐ előtt |
| dec. 25. | Telegramon az L3 longra azt írtam, „már érvénytelen”; a felhasználó ezután írta, hogy a longját eldobta. Nem tudtam, hogy van longja (reggel azt írta, lemaradt), és nem kérdeztem rá | a lejárt BELÉPŐ és a nyitott POZÍCIÓ sorsát nem választottam szét | lejárt jelnél mindig ki kell írni: „új belépő nincs; ha már nyitva van, a saját stopja és kiszállási szabálya él” |
| dec. 25. | A „minden adatot átnézek” állítás nem volt igaz: a FlowX Market Data és Bálnaelemzések oldalából hiányzott a 11 tőzsdés OI, a bázis, 10 tárcaszegmens és az SMC-rajz; tévesen azt is írtam, hogy tőzsdénkénti OI nem elérhető | a felderítő csak a terminál `/api/` hívásait nézte, a többi oldalt és a `/trpc/` útvonalat nem | beépítve (flowx_deep 13–16); a `flowx_discover.js` minden nyilvános oldalt és a `/trpc/`-t is nézi; WF1 3a |
| dec. 25. | A 24h CVD-ablak elcsúszhatott 1 órával (`iloc[:-1]` egy lezárt órát dobott el, ha az új óra még hiányzott) | nem idő alapján szűrtem a lezárt gyertyát | `lezart()` a flowx_deep-ben; a kimenet kiírja az ablakot |

## F) A FELHASZNÁLÓ TRADE-JEINEK TANULSÁGAI (részletek: STATE.md 3. pont)

- Jelre, határon belül, fix stoppal: dec. 13. S10 → +0,8R (a maradék); dec. 16. S5 → −1R (a jel a terv része volt, a szabályt utána szigorítottuk).
- Jel nélkül, nagy tőkeáttétellel: dec. 9. (10x, CHoCH↑ ellen) → veszteség. Nov. 26.: belépés, miután a feltétel megszűnt → stop.
- Idő hiánya (dec. 3.: „nem volt időm”) → a jó jelek egy része kimarad. Erre a D3 (előre kihelyezett limit) lehet válasz, ha mérve megéri.

- **Saját hiba, dec. 30.:** a FlowX `/api/liquidations/series` symbol nélkül MINDEN érmét összead; BTC-ként közöltük (06h: 38M$ helyett 11M$ short). Javítva `?symbol=BTCUSDT`-vel. Tanulság: az óránkénti sorok összegének egyeznie kell a 24 órás összeggel, különben más a hatókör.
