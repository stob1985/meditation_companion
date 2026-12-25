# WF3 – Élő figyelés egy közeli szintnél („figyelj oda, közel vagyunk”)

**Cél:** percre pontosan észrevenni a söprést / triggert / érvénytelenítést, és azonnal szólni, akkor is, ha az óránkénti routine még nem futott.

**Eszköz:** `tools/level_watch.py` (a háttérben, `run_in_background`). Percenként nézi a 1m-es csúcsot; minden óra :01-kor lefuttatja a `watch.py --no-notify`-t.

**Bemenet:** a figyelt szint és setup (watch.py számítása), az érvénytelenítő szint, a figyelés időtartama.

**Kimenet:** rövid üzenet: mit figyelek, meddig; esemény esetén azonnali jelentés a TEENDŐ-sorral.

## Lépések
1. Határozd meg a figyelt eseményeket a watch.py logikájával (pl. S10: Hh = a lezárt 1H [-54:-6] csúcsa; söprés: 1m csúcs > Hh × 1,001; érvénytelenítés: 4H záró a szint fölött).
2. Indítás: `python3 tools/level_watch.py --mode sweep --invalid-4h-above <szint>` (háttérben, időkorlátot te adj, pl. `timeout 7200`). A futás az első eseménynél kilép.
3. Mondd meg a felhasználónak: mit figyel, melyik szintet, meddig, és hogy a Telegram-routine is fut.
4. Esemény esetén:
   - **söprés** → jelezd, hogy ez még NEM belépő; a belépőhöz az 1H záró kell vissza a szint alá. Indítsd újra `--mode close`-zal (csak a RIASZTÁS-t és az érvénytelenítést figyeli).
   - **RIASZTÁS** → WF2.
   - **érvénytelenítés** → TEENDŐ: semmi, a forgatókönyv megszűnt.
   - **időkorlát** → jelezd; a Telegram-routine tovább figyel.
5. Ha a szint gördül (pl. a 2 napos csúcs kiesik az ablakból), mondd meg, mikor és mire változik.

## Kötelező szabályok
- A figyelő csak olvas, Telegramot nem küld (a `watch.py --no-notify`-t hívja).
- Egyszerre egy figyelő fut; újraindítás előtt a régit le kell állítani.
- Az idő mindig UTC és magyar idő szerint is meg van adva.

## Tiltott
- A söprést belépőnek nevezni. Ugyanazt a figyelőt kétszer futtatni.
- Azt állítani, hogy figyelek, ha a háttérfolyamat már leállt (ellenőrizd a kimeneti fájlt).

## Ellenőrzőlista
- [ ] A figyelő fut (a kimeneti fájlban friss sor van).
- [ ] A szintek egyeznek a watch.py számításával.
- [ ] A felhasználó tudja, milyen esemény esetén mit kell tennie.
