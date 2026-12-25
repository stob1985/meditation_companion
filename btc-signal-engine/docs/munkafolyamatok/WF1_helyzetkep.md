# WF1 – Helyzetkép / „mit látunk most?” / mélyelemzés

**Cél:** pontos, teljes, adatalapú kép arról, van-e most belépő, és mi a következő trigger. Tanács csak validált jelből.

**Bemenet:** a felhasználó kérdése; nyitott pozíciója (ha nem tudjuk: kérdezzük, vagy a választ feltételesen adjuk); `STATE.md` 0. pont.

**Eszközök:** `watch.py --no-notify`, `elemzes.py` (benne a FlowX-mélyelemzés), `flowx_deep.py`, OKX API.

## Lépések
1. `git fetch` + merge (friss napló és szintek).
2. `python3 watch.py --no-notify` → az első sor RIASZTÁS vagy NINCS RIASZTÁS; a setupok állapota; regime-távolság; 20W MA; ATR → max tőkeáttétel.
3. `python3 elemzes.py` (2–4 perc) → MINDEN blokkot nézz át. **Kötelező adatlista (mind szerepeljen, vagy mondd ki, hogy hiányzik):**
   - ár, napi H/L, 4H/1H struktúra (OKX)
   - regime: távolság a 60 napos mélytől (%), melyik sávban vagyunk; 20W MA
   - minden validált setup: mennyire van a triggertől (szint + feltétel)
   - ETF 5 napos összeg és alaponként (FlowX)
   - funding tőzsdénként, OI-változás
   - CVD perp/spot tőzsdénként (**buy − sell**, nem a halmozott mező)
   - likvidációk 24h tőzsdénként + a legnagyobb események
   - likvidációs hőtérkép: ±2/3/5/8/10%, gyűrűk, a legközelebbi nagy csomók fent és lent
   - orderbook-falak (±3/10%)
   - Hyperliquid smart money
   - L/S, Coinbase-prémium (info)
   - esemény-ablak (lejárat, FOMC, CPI)
   - order-flow az utolsó 15 percben tőzsdénként + nagy tételek (flowx_deep 10)
   - footprint: elnyelés/volumen a kulcsszinteken (flowx_deep 11)
   - hőtérkép 24h vs 7 nap (flowx_deep 12)
   - **nyitott kötésállomány 11 tőzsdén (flowx_deep 13), bázis és agresszív vételi arány (14), Hyperliquid-tárcák 11 szegmensben (15), order blockok (16)** – dec. 25., a felhasználó kérése: „hogy mindig nézze meg őket”
   - 15m/1H/4H szerkezet: BOS/CHoCH (elemzes 4b2)
   - Chento legutóbbi szintjei és pozíciói (elemzes 4c, info)
3a. **Ha a felhasználó FlowX-képernyőképet vagy PDF-et küld:** minden képet és oldalt nagyítva, végig olvass el; vesd össze a saját számokkal; ami nálunk nincs meg, azt mondd ki, keresd meg a nyilvános végpontját, és építsd be. Eltérésnél előbb az időablakot nézd (kezdő gyertya, lezárt/futó óra).
3b. **Menj végig a `docs/CHENTO_FLOWX.md` mesterlistán** (4. pont ellenőrzőlista). Ha a 0b) sor új FlowX-elemet jelez: vizsgáld meg (WF6), és ha hasznos, építsd be még ebben a munkamenetben.
4. Vesd össze: a validált setup mit mond (döntés), a kontextus mit mond (info). Ha ellentmondanak, a setup dönt, az ellentmondást megemlíted.
5. Írd meg a választ a KOMMUNIKACIO.md szerint.
6. Ha új, tartós tény derült ki (pl. szintváltozás, új esemény): STATE.md 0. pont + commit.

## Kötelező szabályok
- Első sor TEENDŐ; SHORT/LONG csak élő RIASZTÁS vagy friss, határon belüli Telegram-jel esetén.
- A következő trigger pontos feltétele (gyertya, szint, idő), és az is, ami érvényteleníti.

## Tiltott
- Belépési javaslat jel nélkül („szerintem innen jó short”).
- Egy forrás kihagyása szó nélkül; becsült szám valósként.
- A FlowX `cvd*` mezők óránkénti deltaként olvasása.
- **Az elemzes.py kimenetéből csak részletet beolvasni** (sed/head sorrész). A kimenetet fájlba írjuk, és a TELJES fájlt olvassuk be. Dec. 17.: a 36–93. sor (FlowX 1–9) kimaradt → hiányos válasz.
- A watch.py OKX-becslésű likviditását a FlowX-hőtérkép helyett közölni.

## Kimenet
TEENDŐ-sor → 2–4 mondat lényeg → „Mi kell a belépőhöz” (setup, trigger, stop, célok) → adattáblázat forrással → nem mért vagy nem elérhető elemek.

## Ellenőrzőlista
- [ ] A watch.py és az elemzes.py ebben a válaszban futott (nem egy korábbi kimenet).
- [ ] A kötelező adatlista minden eleme szerepel, vagy jelölve, hogy hiányzik.
- [ ] A CHENTO_FLOWX mesterlista ellenőrizve; a FlowX-újdonság sor rendben (vagy az új elem megvizsgálva).
- [ ] A regime-sáv és a 20W MA hatása a méretre ki van írva.
- [ ] Validált és info szét van választva.
- [ ] Időpontok: magyar idő, és ahol kell, UTC is.
- [ ] Nincs ellentmondás egy korábbi, még érvényes válasszal. Ha van, a javítást kimondtam.
