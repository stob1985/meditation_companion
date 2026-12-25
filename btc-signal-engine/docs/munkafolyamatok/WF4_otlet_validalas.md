# WF4 – Ötlet / profi állítás validálása (backteszt)

**Cél:** eldönteni egy állításról, hogy mérhető-e és van-e éle, mielőtt bármi döntésbe kerül.

**Bemenet:** az állítás pontosan (forrás, idő, szó szerint), a releváns adat (OKX 1H/4H/napi, Binance archívum, FlowX ohlc / napló).

**Eszközök:** OKX API (gyertyák), data.binance.vision, FlowX `/api/ohlc`, `data/` naplók, pandas; minta-scriptek: scratchpad `bt/` → a véglegeset a repóba.

**Kimenet:** táblázat (sáv / n / nyerő% / átl. R / félidők) + egymondatos ítélet + mit építünk be.

## Lépések
1. **Fogalmazd meg tesztelhetően, MIELŐTT az eredményt látod:** trigger (mely gyertya, mely szint), belépő, stop, cél (R), tartási idő, regime-szűrő. Írd le a scratchpadbe.
2. Adat: a lehető leghosszabb idősor (OKX 2018/2021-től). Ha csak rövid van (pl. FlowX bálna-mezők 2026-08 óta), mondd ki, hogy kicsi a minta.
3. Futtatás: nem átfedő minták; lebontás regime szerint (medve/bika, 60n mélytől 0–5 / 5–12 / >12%), félidők szerint; alapráta (véletlen belépő) összehasonlításnak.
4. Eredmény: n, nyerési arány, átlagos R, a félidők iránya, t-érték, ha értelmes.
5. Ítélet:
   - **bizonyított**: átlag > +0,15R, a félidők egy irányba mutatnak, n ≥ ~10, logikus;
   - **gyenge**: pozitív, de instabil → legfeljebb fél méret vagy info;
   - **nincs él** / **eldönthetetlen** (n túl kicsi).
6. Dokumentálás: STATE.md 1. pont (részletes sor), TAPASZTALATOK.md (1 sor a megfelelő kategóriába), PLAYBOOK.md (ha profi állítás volt). Ha bizonyított és beépítjük → WF7.
7. A felhasználónak: az eredmény, nem a véleményem. Ha beépíthető, kérdezd meg, akarja-e (pl. új riasztástípus).

## Kötelező szabályok
- Ugyanaz az adatforrás és a gyertyadefiníció, mint élesben (OKX perp, lezárt gyertya).
- **Költséggel (0,1% oda-vissza) mérünk**, a teljes elérhető idősoron, és összevetjük egy véletlen belépővel (dec. 23–24-i tanulság).
- Az eredmény akkor is bekerül a dokumentumokba, ha negatív (a „nincs él” is tudás).

## Tiltott
- A paraméterek hangolása, amíg szép nem lesz (túlillesztés). Ha mégis több változatot próbáltál, mondd meg, hányat.
- Átfedő ablakok független mintaként; előretekintő adat (pl. a jövő gyertya a triggerben).
- „Bejött tegnap” mint bizonyíték (n=1).

## Ellenőrzőlista
- [ ] A definíció rögzítve volt az eredmény előtt.
- [ ] n, R, félidők, regime-bontás, alapráta megvan.
- [ ] Az ítélet kategóriája egyértelmű.
- [ ] STATE.md + TAPASZTALATOK.md (+ PLAYBOOK.md) frissítve, push megvolt.
- [ ] A backteszt scriptje a repóban van, ha később újra kell futtatni.
