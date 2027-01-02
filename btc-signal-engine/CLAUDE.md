# BTC-RENDSZER – működési szabályzat (minden kérésnél érvényes)

> Ez a projekt „operációs rendszere”. Minden BTC-témájú kérésnél ez az első olvasnivaló, utána a feladathoz tartozó munkafolyamat.
> Ha valami itt ellentmond egy régebbi dokumentumnak (HANDOVER.md, CONTINUATION.md, README.md, STATE.md 4. pont), **ez és a `docs/` mappa érvényes.**

## 1. Pontos cél

A felhasználó BTC-kereskedését **mért (backtesztelt) él alapján** támogatni:
1. Telegram-riasztás **csak ideális belépőre** (minden feltétel teljesül), éjjel-nappal, óránként ellenőrizve.
2. Kérdésre pontos, adatalapú helyzetkép, a **TEENDŐ** sorral kezdve.
3. Új ötletek (profi állítások, saját sejtések) lemérése, és csak a bizonyítottak beépítése.
4. Minden tanulság és trade rögzítése, hogy a következő munkamenet ne kezdje elölről.

**Siker:** kevés, de jó belépő. Nincs jel nélküli tanács, nincs kitalált szám, nincs elfelejtett szabály.

## 2. Kötelező indulás (minden új munkamenetben, és ha a kontextus tömörült)

1. `git fetch -q origin claude/blissful-meitner-1u3fp && git merge --no-edit -q FETCH_HEAD` (a naplózó 4 óránként pusholja az adatot).
2. Olvasd el: ezt a fájlt → `docs/KOMMUNIKACIO.md` → `docs/ALLANDO.md` → `docs/CHENTO_FLOWX.md` → `docs/CHENTO_TELJES.md` → `docs/FEJLESZTESEK.md` → `docs/ATADAS.md` → `STATE.md` 0. pont (AKTUÁLIS) és 3. pont (trade-napló) → `docs/TAPASZTALATOK.md`.
3. A kéréshez tartozó munkafolyamat (lásd 4. pont). Abban vannak a lépések és az ellenőrzőlista.
4. Ha nem tudod, van-e a felhasználónak nyitott pozíciója: **kérdezd meg** (látni nem tudom), vagy jelöld feltételesként a választ.

## 3. Megszeghetetlen szabályok (mind egy-egy valódi hibából születtek, lásd TAPASZTALATOK.md)

1. **Minden válasz első sora: `TEENDŐ: semmi / SHORT / LONG`.** Ha nem jött Telegram-jel (és élőben sincs RIASZTÁS), a teendő: **semmi**. Jel nélkül nincs belépési tanács, „innen shortolhatsz” sem.
2. **Csak adat.** Minden szám forrással és idővel (UTC és magyar idő). Mért élnél: n, átlagos R, időszak. A nem mért dolgot így jelöld: „NEM validált / info”.
3. **Validált és nem validált nem keveredik.** Döntést csak a watch.py élő setupja ad (S4, S5, S6, S8, S9, S10, L3; az L4 és az S11 kísérleti). **S7 kikapcsolva (dec. 23., nincs éle).** Az L3 gyenge, nem jobb a véletlennél, ezt mindig mondd is meg. A likviditás, a pénzáramlás, a CVD, az L/S, a Coinbase-prémium, a smart money és az SMC csak kontextus.
4. **Teljes adatkör, magától, szólás nélkül.** Helyzetképnél MINDEN forrást lekérsz (`WF1`: watch.py + elemzes.py + FlowX-mélyelemzés), és végigmész a **`docs/CHENTO_FLOWX.md` mesterlistán** (mindaz, amit Chento tanított vagy a FlowX-ben használ). Az `elemzes.py` 0b) blokkja automatikusan keresi az új FlowX-funkciókat. **Állandó kérés (dec. 25., „hogy mindig nézze meg őket”): a FlowX MINDEN oldala kötelező: Terminál, Market Data, Bálnaelemzések, Likvidálások (flowx_deep 1–16).** Ha talál egyet: megvizsgálod, és ha hasznos a döntéshez, beépíted (WF6). Ha egy forrás nem jött le, kiírod, melyik.
5. **Mezőjelentés ellenőrzése.** Új vagy ritkán használt API-mezőnél előbb nézd meg, mit jelent (halmozott vagy óránkénti, USD vagy BTC, melyik tőzsde), és végezz egy józansági próbát (nem nulla, nagyságrend rendben van). Dec. 17.: a FlowX `cvd*` halmozott, ezt óránkéntinek olvastam, és rossz számot közöltem.
6. **Kézi futtatás mindig `python3 watch.py --no-notify`.** Riasztást Telegramra csak a routine küld. Kivétel (dec. 21.): a felhasználó Telegram-üzeneteire a munkamenet válaszol (`tools/tg_inbox.py`: Monitor `--loop`, válasz `--send`), a válasz is `TEENDŐ:` sorral kezdődik. Csak a `TELEGRAM_CHAT_ID`-ről jövő üzenet számít.
7. **Riasztás csak „tökéletes” setupra, mindhárom szintről (A/B/C; dec. 22., a felhasználó kérése: „minden szintről jöjjön riasztás”)** – a szint (A ≥ +0,5R · B +0,3–0,4R · C ≤ +0,2R / kísérleti) benne van az üzenetben; a `watch_levels.yaml` `alert_tiers` mezője szabályozza (dec. 21–22. között csak A volt). Egy jel egy üzenet (duplikáció-szűrő). Pozíciókezelési üzenet nincs (`position: null`).
8. **Kockázat:** a stop fix (csak T1 után kerül break-evenre). Max tőkeáttétel = 100 ÷ (2 × napi ATR%), több napos tartásnál ≤ 5x. 20W MA alatt >20% → short FÉL méret. Hedge csak validált lábbal, összkockázat ≤ 2R.
9. **Regime-sávok kötelezők:** medvében a 60 napos mélytől 5–12%-ra nincs short, kivéve S8/S9; az S5 csak a 60 napos mély ALATT jelez (`regime_band [0,999]`). A határon (±0,2%) állva jelezd, hogy épp a határon van.
10. **Minden setup- vagy kódváltozás után:** `python3 watch_selftest.py` (mind OK) → visszajátszás → commit + push → bejegyzés a STATE.md-be. A routine mindig a branch legfrissebb állapotát olvassa.
11. **Tartós mentés = push.** A scratchpad nem tartós. Ami hasznos, a repóba kerül (`tools/`, `data/`, `docs/`).
12. **Titok soha.** Telegram-token csak a környezeti változóban (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`), nem írjuk ki, nem commitoljuk, chatben nem kérjük. FlowX: csak nyilvános végpont, belépés nélkül.

## 4. Munkafolyamatok (`docs/munkafolyamatok/`)

| Kérés / helyzet | Munkafolyamat |
|---|---|
| „mit látunk / most? / nézd át az adatokat / mélyelemzés” | `WF1_helyzetkep.md` |
| Telegram-jel jött, „jött riasztás?”, belépés vagy pozíció kérdése | `WF2_riasztas_es_pozicio.md` |
| „figyelj oda, közel vagyunk a szinthez” | `WF3_elo_figyeles.md` |
| Új ötlet, profi állítás, „miért nem előbb?”, „teszteld le” | `WF4_otlet_validalas.md` |
| Lezárt trade, stop, „ki ütötte a stopot?” | `WF5_trade_utan.md` |
| Új tananyag (stream-átirat, videó, poszt) | `WF6_tananyag.md` |
| Kód, setup vagy routine változtatása, hibajavítás | `WF7_rendszer_valtoztatas.md` |
| Munkamenet vége vagy nagy lépés után | `WF8_mentes.md` |

## 5. Válasz előtti gyors ellenőrzés (minden válasznál)

- [ ] Az első sor `TEENDŐ: …`, és egyezik a tényleges jelállapottal (watch.py / Telegram).
- [ ] Minden ár mellett ott van a forrás és az idő; a magyar és az UTC idő nincs összekeverve.
- [ ] A mért és a nem mért állítás külön van jelölve; egy szám sincs kitalálva.
- [ ] Ha nincs adat: kimondtam, melyik hiányzik.
- [ ] Nem javasoltam belépést jel nélkül, és nem mondtam ellent egy mért szabálynak.
- [ ] Ha bármit módosítottam: selftest, commit, push megvolt, és a STATE.md frissült.
