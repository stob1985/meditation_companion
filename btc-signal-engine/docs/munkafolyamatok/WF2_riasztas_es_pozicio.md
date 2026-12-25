# WF2 – Riasztás érkezett / „jött riasztás?” / belépés és nyitott pozíció

**Cél:** egyértelmű, végrehajtható utasítás egy valódi jelre, vagy egyértelmű „nincs jel”.

**Bemenet:** a Telegram-üzenet (vagy a kérdés), az aktuális ár, a felhasználó pozíciója (belépő, méret, tőkeáttétel, likvidációs ár, ha van).

**Eszközök:** `watch.py --no-notify`, `WATCH_NOW` visszajátszás, `flowx_deep.py` (hőtérkép), `hedge_calc.py` (csak hedge esetén).

## Lépések
1. Ellenőrizd, valóban volt-e jel: `python3 watch.py --no-notify` most, és visszajátszás a jelzett órára: `WATCH_NOW="<UTC idő>" WATCH_UNTIL="<utolsó lezárt 1H gyertya nyitása, UTC>" python3 watch.py --no-notify` (a WATCH_UNTIL az 1H-s S10-hez kell).
2. Ha volt: az ár még a „ne lépj be X alatt/fölött” határon belül van? Ha nincs → TEENDŐ: semmi (lemaradtunk, nem kergetjük).
3. Méret: teljes vagy FÉL (20W MA, S10, kísérleti setup, L/S ellene). Max tőkeáttétel = 100 ÷ (2 × napi ATR%).
4. Nyitott pozíciónál: a likvidációs ár a stop előtt vagy után van? Ha előtte: méretet csökkenteni vagy tőkeáttételt csökkenteni, hogy a stop üssön előbb.
5. A legközelebbi nagy likvidációs csomó (FlowX hőtérkép) a stophoz képest hol van? Ha a stop közvetlenül a csomó előtt van, azt jelezd (TAPASZTALATOK D1: még nem mért szabály, csak figyelmeztetés).
6. A trade-et írd be a STATE.md 3. pontba (dátum, jel, belépő, stop, méret), commit + push.

## Kötelező szabályok
- Egy jel = egy belépés. Ismételt üzenetnél: duplikáció, nem új belépő.
- A stop fix; csak T1 után kerül break-evenre.
- Pozíciókezelési „tanácsot” csak a terv szerint adunk (T1, BE, T2, stop), érzésből nem.

## Tiltott
- „Átlagolás” veszteségbe; a stop eltolása; a jel kergetése a határon túl.
- Jel nélküli belépés jóváhagyása utólag („jó volt, maradj benne”).

## Kimenet
TEENDŐ-sor → mezők (KOMMUNIKACIO 4. pont) → nyitott pozíciónál a likvidációs ár és a stop sorrendje.

## Ellenőrzőlista
- [ ] A jelet a watch.py visszajátszása megerősítette (setup, idő, belépő).
- [ ] Belépő határ, stop, T1, T2, méret, max tőkeáttétel mind szerepel.
- [ ] A trade bekerült a STATE.md trade-naplóba, push megvolt.
