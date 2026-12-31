# KERESKEDÉSI KÉZIKÖNYV – „úgy gondolkodni, mint a profik, de csak azt használni, ami a mérésen átment”

> Forrás: Chento (FlowX-készítő) és Cryptophase streamjei (2026. dec. 3., 7. és 8.) + a saját validálásaink (STATE.md 1. pont).
> Szabály: amit egy profi mond, az **hipotézis**. Döntés csak akkor lesz belőle, ha az adataink igazolják.

> **Kiegészítés és javítások mind a 7 átiratból: `docs/CHENTO_TELJES.md` (kötelező olvasmány a Chento-kérdésekhez).**

## 1. Gondolkodásmód (a profiktól – ezt mind átvesszük)

| Elv | Profi mondás | Nálunk |
|---|---|---|
| **A trade jön hozzánk** | „We don't go to the trade, the trade comes to us.” | Csak a figyelő jelére lépünk be. Nincs üldözés. |
| **Kockázat előbb, méret utána** | „Előbb a stop %-a, abból a tőkeáttétel és a méret.” | Méret = számla × 1–2% ÷ stop-távolság%. |
| **A stophoz nem nyúlunk** | „Then don't f… touch the stop loss.” | Stop fix; csak T1 után break-even. |
| **Kis veszteség, nagy nyerő** | „Eat like a bird, … like an elephant.” | 1R / 2R célok. **TODO:** runner-teszt az 1:4 felé. |
| **A méretet ki kell érdemelni** | „Több méret = több stressz.” | Fix kockázat; veszteség után nincs duplázás. |
| **Túlkereskedés** | „Jó nap után az »egy utolsó« trade a csapda.” | Csak jelre; egy irányban egy pozíció. |
| **Hedge kulcsszinten** | „Long a mélyről + kisebb short a szinten, a stop break-evenre.” | Ritkán, csak validált lábbal, összkockázat ≤ 2R. |
| **Tőzsdeminőség** | „Ha az OI a forgalom < 20%-a → B-book / wash.” | A forgalom-alapú (taker) jel gyengébb, az OI-alapú erősebb. |
| **Bizonyosság = gyanús** | ~54%-os többség rendben, minél magasabb, annál óvatosabb (dec. 25-én javítva). | Tömeg-L/S: újramérve gyenge → csak info, méretet feleződik. |
| **A mélypont nem esemény, hanem folyamat** | „Még nem láttam elég embert kiszállni.” | Mélypont-vételnek nincs mért éle; az L4 kísérleti. |

### Dec. 8-i stream – új tanulságok
| Elv | Chento | Nálunk |
|---|---|---|
| **Tőkeáttétel a volatilitáshoz** | „A pozíciónak a napi mozgás 2×-ét kell bírnia. 10%-os napi mozgásnál max 5x.” | ✅ beépítve: minden riasztásban „Max tőkeáttétel = 100 ÷ (2 × napi ATR%)”. Dec. 9-én ATR 8,1% → max 6x. |
| **Kockázat → stop → tőkeáttétel** | „Előbb: mennyit vesztek a stopnál. Abból jön a tőkeáttétel és a méret.” | már szabály (méret = számla × 1–2% ÷ stop%) |
| **Domináns pozíció + kisebb hedge-létra** | Long **41 723** (domináns, 100; dec. 25-én javítva, korábban tévesen 48,5k) + short-hedge 70%-os méretben a szinteken: 50,6k → 52,4k → 53,9k → 56,7k; flip-szint 56k. A hedge célja NEM a profit, hanem a domináns pozíció és a nyereség védelme. Mindkét láb BE-stoppal. | Csak akkor értelmes, ha VAN egy nyerő domináns pozíció. Validált long-lábunk most nincs → nincs hedge. A szintjei diszkrecionálisak (nem mért). |
| **Lefelé skálázás** | Ha lefelé megy: long-újrapróbák 40,6k / 36k / 32k / 28k, a short-nyereség terhére; 40k alatti szintek: ~33k („exponenciális gyertya”) | L4 (40,8–42,0k) kísérleti; a mélyebb szintek nem mértek |
| **Rövid távú szintek (dec. 8.)** | 47 859 tartott szint; lent 45,8k / 44,2k (long 44,2k-n, ha nincs pozíció) | info |
| **Draw-blokkok 4H-n** | „4H-n működik a legjobban” | ❌ nálunk a 4H dwell ~0 él (n=52–313); napin validált (S8/S9) |
| **Abszorpció** | „A negatív nyomás csak 200M, a pozitív 1,5 Mrd 24h alatt” → nem kell mélyre menni | ❌ dec. 16-án lemérve (FlowX /api/ohlc, Binance 1H, aug. 31 – dec. 16): a bálna/közepes/kisbefektetői nettó áramlás és a CVD 4h–72h előre NEM jelez (|t| < 1,4) → csak leíró info |
| **NY-nyitás első 15 perc** | „Adj neki 15 percet” | ❌ mérve: 0 él (n=138) |
| **Makró-esemény** | „Holnap FOMC” | ✅ esemény-ablak felvéve (dec. 9. 19:00 UTC ±3h) → ilyenkor nincs „tökéletes” belépő |
| **Pszichológia** | „Ha a stophoz akarsz nyúlni, már vesztettél”; „a százalék számít, nem a dollár”; 50% veszteség = 100% kell vissza | szabály: stop fix, nincs átlagolás veszteségbe |

### Chento-videók (dec. 10–11.): „How to Hedge”, „My Guide To Risk Management”, „Why 90% of Traders Lose Money in This Market”
A feliratot a YouTube a felhőből nem engedi letölteni (bot-ellenőrzés). A leírások szerint ezek a dec. 8-i stream részletei (hedge-létra, kockázat előbb, tőkeáttétel a volatilitáshoz), lásd fent.
**Lemérve (OKX napi, 2020–2026):**
- „A napi mozgás megduplázódott”: **IGAZ.** A napi sáv átlaga az utolsó 7 napban 7,2%, 30 napban 6,7%, 1 évben 3,5%. Az ATR14 most 8,4%, 90 napja 2,9% volt.
- Likvidációs kockázat stop nélkül, hasonló volatilitásnál (ATR 6,5–10%, 222 nap), a záróáron belépve:

| Tőkeáttétel | 1 nap | 3 nap | 7 nap |
|---|---|---|---|
| 5x | 0–1% | 2–3% | 9% |
| 6x | 0–1% | 3–5% | 10–15% |
| **10x** | **4–5%** | **14–19%** | **21–33%** |
| 20x | 28–30% | 51–53% | 64% |

→ Ebben a piacban több napos tartásra **legfeljebb 5x**; a 10x hét napon belül minden 3–5. esetben likvidálódik.

### Hedge-mechanika (videó-átirat, dec. 11.) → `hedge_calc.py`
- Domináns pozíció (pl. long 100) + kisebb hedge (short ≈ 70%) a szinteken; mindkét láb BE-stoppal, nagy réssel a két belépő között.
- **Feltétel:** ha a hedge stopja üt, a domináns láb addigi nyeresége nagyobb legyen, mint a hedge vesztesége → „csak a nyereségből eszik, sosem veszteség”.
- Ha lefelé fordul: a short-nyereség finanszírozza a long-újrapróbákat (Chento: 40,6k / 36k / 32k / 28k, próbánként fix kockázat). Lejjebb ugyanannyi pénzből több BTC (41k→32k: −22%; vissza: +28%; 250 → ~333 BTC ugyanannyi pénzből 40k vs 30k).
- **Nálunk:** csak akkor, ha VAN nyerő domináns pozíció; a hedge-láb validált jelből jöjjön; a kalkulátor ellenőrzi a 70%-ot és a „nettó ≥ 0 a hedge-stopnál” szabályt.
  `python3 hedge_calc.py --side long --entry 48500 --size 100 --h-entry 50600 --h-size 70 --h-stop 52400 --price <ár>`

### 20 hetes mozgóátlag → pozícióméret (dec. 11., mérve)
OKX napi 2018–2026 + a setupjaink visszatesztje (S5 n=56, S7 n=29, L3 n=34), távolság a 20 hetes SMA-tól (csak lezárt hetek):
| Távolság a 20W MA-tól | Shortok (S5+S7) | L3 long | Minden nap: köv. 14 nap |
|---|---|---|---|
| < −20% | **+0,11R** (n=31, 48% nyerő) | +0,35R (n=7) | < −30%: **+3,6%, 60% fel, átl. max kitérés FEL 13,1%** / le 8,6% |
| −20…0% | **+0,29R** (n=46, 59%) | +0,09R (n=27) | −10…0%: −0,4% |
| > 0% | +0,29R (n=8) | – | – |
**Szabály (beépítve a watch.py-ba):** ha az ár >20%-kal a 20 hetes MA alatt van → **SHORT csak FÉL méret (számla 0,5–1% kockázat)**; long normál (1–2%). A minták kicsik (n=7–46), ezért csak méretet módosít, nem tilt.
Dec. 11.: 20W MA 72 692, az ár −35% → shortnál fél méret. (50W 73 045 · 200W 68 475 · 21W EMA 70 562)

### Dec. 14-i stream (hétfő) – új tanulságok
| Elv | Chento | Nálunk |
|---|---|---|
| **Stop a csomó mögött** | A short-jelét 4× kiadta, stop **49 568** | ✅ megerősítés: a mi S10-stopunk 49 450 volt (a 48,73–49,39k-s csomó mögött) – ugyanaz a logika |
| **NY-nyitás: „30 perc után vakon az ellenkezője”** | „Állítsd be az órát: 30 perccel a NY-nyitás után csináld az ellenkezőjét annak, amit addig csinált” | ❌ **lemérve, nincs él.** Binance 5m, 2023–2026, n=1030 kereskedési nap: a fade 60 percen 52%-ban nyer (+1,8 bp, t=0,88), 2 órán 50%, zárásig 50% (−4,7 bp). 2026-ban a nagy nyitómozgás inkább **folytatódik** zárásig (fade −32 bp, 46% nyerő, n=134). A 15 perces változat (régi állítás): 51%, +1,0 bp. → **érmefeldobás, nem használjuk** |
| **Likviditás sávgyűrűnként** | Nem csak ±2%-ot néz: „2–3%-nál fent több, 5%-nál lent 1,34 Mrd vs fent 0,9 Mrd, 8%-nál egyforma, 10%-nál lent több → a dip-vevők aktívan longoznak, 3–5%-nál fal van” | ✅ beépítve az `elemzes.py`-ba (±2/3/5/8/10% + gyűrűk 0–2/2–3/3–5/5–8/8–10%, ▲▼ jelöléssel). **NEM validált** – a FlowX-napló (dec. 6. óta) kiértékelésekor mérjük |
| **„Senki földje” – a sáv közepe** | 40k és 50k között, 44–47k a közép: „ez no-trade zóna, csak a sáv szélein kereskedj” | 🔎 **figyelendő.** Részben fedi a regime-szűrő (medvében 5–12%-kal a 60n mély fölött nincs short). A „7/30 napos sáv közepén nincs belépő” szabály még nincs lemérve |
| **Követés hiánya = elnyelés** | Egy 0,4%-os elutasító gyertya után a következő NEM megy tovább egy nem-szinten → valaki elnyeli → fordulás jöhet | 🔎 figyelendő; az elnyelés-detektorunk rokon (ELNYELÉS/ELOSZTÁS), külön nem mértük |
| **Nasdaq/S&P vs BTC** | „Amíg a Nasdaq és az S&P megy fel, a BTC nem tud tovább esni” → zárást javasolt | 🔎 figyelendő, nincs mérve (nincs részvényadat-forrásunk). **Dec. 14–15-én nem jött be:** a NY-nyitás után (~46,8k) a BTC 44,1k-ig, majd 43,7k-ig esett, miközben a likviditás-olvasata („a 44,5k-t viszik el”) bejött. n=1 |
| **Szűk sáv → nagy kitörés** | Ünnepek előtt a market maker mindkét oldalon likviditást gyűjt, aztán 1 Mrd+ likvidációval kitör; a mozgások 30–40%-ot mennek V-alakú visszatérés nélkül | ❌ dec. 31-én mérve: a kitörés követésének nincs éle; az ellene-short (S10) ilyenkor +0,01R (n=55) → `tools/bt_szuk_sav.py` |
| **Volatilitás → kisebb tőkeáttétel** | „Az átlagos napi mozgás jóval az átlag fölött van – vegyél vissza a tőkeáttételből” | ✅ már szabály (max = 100 ÷ (2 × napi ATR%)) |
| **Kergetés → túlexponálás** | „Aki kergeti a belépőt, már víz alatt van, túl nagy a pozíció, és az első kis nyereségnél kiszáll – a valódi mozgás előtt”; „nem kell mindig pozícióban lenni” | ✅ szabály: a riasztás „ne lépj be X alatt/fölött” határa után nincs belépő; egy jel = egy belépés (a dec. 13-i háromszoros belépés ellen a watch.py is javítva) |
| **„A piac tartozik nekem”** | „Ha azt érzed, hogy a piac tartozik neked, és ezért maradsz – a legbölcsebb a kiszállás” | ✅ szabály: a stop fix; érzésből nem tartunk és nem nyitunk |
| **Stop vs. profit** | „A stopot hagyom ütni – a rossz az rossz. A profitot viselkedés alapján részletekben veszem ki.” | ✅ nálunk: T1-nél 50% + stop break-evenre, T2-nél a maradék |
| **Elveszíthető pénz** | „Csak olyan pénzzel kereskedj, amit nyugodtan elveszíthetsz – különben a stressz rossz döntésekhez vezet” | ✅ kockázat/trade a számla 0,5–2%-a |

### Dec. 16-i stream (szerda; korábbi jegyzetekben „dec. 17-i”) – új tanulságok
| Elv | Chento | Nálunk |
|---|---|---|
| **Három számla** | 2–3% „elveszíthető” (hetente feltölti), 5–10% aktív/intraday („challenge”), a többi a fő swing-számla 1–3x-os tőkeáttétellel, DCA-val és hedge-dzsel. A kis számla nyereségét hetente átteszi a főbe. Spotot nem tart, 99%-ban stablecoinban van | ℹ️ gondolkodásmód, nem mérhető; a felhasználó döntése. Nálunk: fix kockázat/trade, a validált jelek a fő döntés |
| **Hét napja** | „A szerda a hét közepi fordulat, K–Sze–Cs a legtisztább, a hétfőt (hírek) és a pénteket kerüld” | ❌ **lemérve, nincs él** (OKX napi 2018–26): a szerda 50%-ban fordul az előző 2 naphoz képest (n=466), medvében 46%, **2025-10 óta 33%** (inkább folytat); a Sze+Cs a H+K ellen 50%, fade −0,18% (t −0,75). A napi hatékonyság H–P 0,42–0,46, egyforma. `tools/bt_napok.py` |
| **Kulcsszint elfogadása** | 44,2–44,3k: „long csak, ha fölötte elfogadás van, és elnyelést meg volument látok a szinten” | ℹ️ a footprint (árszintenkénti vétel/eladás) mostantól a flowx_deep 11) blokkjában van; a szabály nincs mérve |
| **Likviditás ±5/8/10%, 24h és 7 nap** | „−5%-nál 1,2 Mrd, +5%-nál csak 649M → lent sokkal több; 8%-nál egyforma” → a tömeg agresszíven longol | ℹ️ flowx_deep 12) (24h és 7 nap); az aszimmetria iránynak ❌ |
| **Minden tőzsde nyom** | „Spot CVD aggregált: minden tőzsde lefelé nyom” · „OKX elad – az OKX és a Binance együtt mozog, ha eladnak, a pincében szedjük fel” | ❌ előrejelzőként (CVD |t|<1,4); ℹ️ leírásra: flowx_deep 3) és 10) (15 perc, tőzsdénként, nagy tételek) |
| **Hedge vs egyszerű pozíció** | „Hedge-belépőhöz nem kell megerősítés, egyszerű pozícióhoz kell” · „Ha sokáig tart odaérni a szintig, több likviditás épül → egyszerű pozíciónál fél kockázat” | 🔎 „lassú odaérés → áttörés” tesztelendő (TAPASZTALATOK D8) |
| **Megerősített áttörés** | „Többnyire a 2. visszateszt után” | 🔎 tesztelendő (az S6 az 1. visszateszt) |
| **Nasdaq/S&P, dollár** | „Erősen korrelál, ha a NAS és az S&P esik, a BTC követi”; erős dollár = medvés. Ma: Nasdaq +1,5%, a BTC mégis a mélyhez nyomott | 🔎 nincs mérve; n=1 ellenpélda ma is |
| **Dec. 22. 23:31 (Chento képe, az én olvasatom; ár akkor 48 718)** | Tervezett SHORT: belépő 50 652, stop 51 702 (+2,07%), cél 43 381 (6,9R); az ár 49 578-ig jutott → nem teljesült. Vonalak: 58 421 · 56 951 · 53 911 · 52 411 · 50 647 · 47 860 · 46 362 · 44 275 · 41 967 (piros) · 40 700. **Mérés** (`tools/bt_chento_limit.py`, ≥8%-os kilövés után limit short a csúcs fölött 2,2%-kal): teljesült 38%, 1R+BE/2R kezeléssel n=52 +0,04R; a 6,9R-es céllal n=52 −0,02R, 85% stop → **nincs él** (a vízszintes szint kiválasztását nem tudjuk mérni). |
| **Dec. 28. 05:31 (Chento képe, az én olvasatom)** | „Take 15%”: a dec. 22-i short részleges zárása; a mérés 50 647 → kb. 48 245 (−4,74%). Az OKX-csúcs dec. 25. 11–12 h: 50 686, tehát az 50 652-es limit teljesülhetett, az 51 702-es stop nem ütött. Következő vonala 47 860. **Egy nyerő eset (n=1), a mérést nem írja felül** (n=52, +0,04R, `tools/bt_chento_limit.py`) |
| **Dec. 28. délután (Chento képe, az én olvasatom)** | Minta: konszolidáció → heves mozgás → 50% visszahúzás → folytatás vagy (levágva); belépés megerősítés után. Rajza: kb. 47,7k → 48,5k → 48,05k → felfelé. Jelölése: „Short from 50.6k”, „Long from 44…k”. **Mérve: nincs él** (`tools/bt_50_visszateszt.py`) |
| **Dec. 20–21. (Chento képe Telegramon, az én olvasatom)** | SHORT ~46 980, stop ~47,8–47,9k, cél ~41 350 (≈6R) – szinte azonos a dec. 19-i S10-jelünkkel (47 006 / 47 971). LONG 42 904, stop 42 168, cél 47 825 (a dec. 17-i hedge-long). Vonalak: 50 647 · 47 825 · 46 362 · 44 275 · 41 967 · 40 700. **Mérés:** S10 távoli T2-vel nem jobb (2R +0,37R · 3R +0,39R · 4R +0,32R · 6R +0,30R, a 6R-t 3%-ban éri el; n=66). |
| **Dec. 19. (a felhasználó közlése)** | Short 47,8k (stop, cél, hedge-e: nem ismert). Lemérve analóg helyzetekben (medve, >12%, 24h ≥ +3%, limit +1,8%-kal az ár fölött, stop +1,7%): CHoCH↑ után n=30, +0,17R, 47% stop; CHoCH nélkül n=95, +0,05R → **gyenge, nem validált**. |
| **Szintjei (dec. 17.)** | Long-limit 42,9k (hedge, Coinbase-en teljesült, utána „menj ki break-evenen” – túl lassan ért oda, nem jött zöld volumen); 40,7k a következő; 30,8k „végső kulcsszint”; max pain felfelé 57k; nézete: hosszú, kínzó oldalazás a sávban | ℹ️ elemzes 4c) |
| **Konzisztencia** | „Egy setupot nem egy hívás alapján ítélsz meg, hanem elég adat és backteszt után” | ✅ ez a módszerünk (WF4) |
| **Bosszú-kereskedés** | „Ha úgy érzed, muszáj → azonnal ki” | ✅ szabály: jel nélkül nincs belépés |
| **FlowX** | 18+ tőzsde OI-ja, pozíciótörténete és könyve → hőtérkép · a legacy.flowx.trade-et is használja | ℹ️ a legacy ugyanazokat a végpontokat adja; a footprint és az order-flow nyilvánosan elérhető (dec. 17-től bent van); a gazdasági naptár bejelentkezést kér (⛔) |

## 2. Eszközök – mit néznek ők, és mit mond az adat

> ⚠ Dec. 23-i újramérés felülírja a táblázatot: **S7-nek nincs éle (kikapcsolva)**, S5 csak a 60n mély alatt, L3 +0,25R (nem jobb a véletlennél), S4 +0,3…+0,8R; S6/S8/S9 újramérése hátravan. Érvényes számok: `docs/TAPASZTALATOK.md`, `docs/ALLANDO.md`.

| Eszköz | Profi használat | Mért eredmény | Szerep |
|---|---|---|---|
| **Dwell-vonalak (napi)** | „Flip = long, reject = short.” | **flip↓ +0,58R (n=23), reject↓ +0,18R (n=136)**; long-oldal ~0 | ✅ **S8 / S9 short** |
| Dwell-vonalak (4H) | ugyanaz | ~0 (n=52–313) | ❌ |
| **Likvidációs csomók** | „Hol a likviditás” → célpont | aszimmetria NEM irányjelző; a nagy medencét 180 napon belül 73%-ban eléri | célzóna, info |
| **Letörés a 60 napos mélynél** | – | újramérve +0,3…+0,8R (n=13–15) | ✅ S4 |
| **7 napos mély letörése / visszateszt** | – | S5 csak a 60n mély alatt: +0,9…+1,5R (n=6–7) · S6: +0,44R (nincs újramérve) | ✅ S5 / S6 |
| ~~7 napos csúcs söprése~~ | „Söprés után short” | újramérve n=30: −0,09…−0,17R | ❌ S7 kikapcsolva |
| **Felpattanás-long (napi EMA20)** | – | újramérve +0,25R (n=35), a véletlen long +0,27R | ⚠ L3, C-szint |
| **Kapitulációs visszateszt-long** | Chento 40 850-en vett (a felhasználó közlése, dec. 7.) | +0,8R, de n=5 | 🧪 L4 kísérleti |
| **NY-nyitás: első 10–15 perc után ellentétes** | „Press the opposite button” | **0 él** (n=138; nagy nyitómozgásnál a fade 38% nyerő) | ❌ |
| **Money Flow (bálna/közép/retail)** | 1H/4H/24H nyomás | nincs múltbeli adat (FlowX csak élőben) | info |
| **ETF-áramlás** | „7,8 Mrd$ kiáramlás” | 5n < −1 Mrd$ → +10n −6,7% (trendfüggő) | info + napló |
| **Smart money (HL ≥1M$)** | „Exceptional gains 68% short” | előre naplózva (dec. 6-tól); ~6 hét múlva validálható | info |
| **SMC (BOS/CHoCH, order block)** | OB-k a charton | nincs külön mérve | info (célzóna) |
| **Valós likvidáció vs. ármozgás** | „4% fel, csak 200M$ short likv. = gyenge” | nincs mérve | info |
| **Market Cipher money flow** | „Medvében épp zöldbe ér, lefelé görbül = eladás” | a Cipher B jelek nem adtak élt | ❌ |
| **Alakzatok (Jesus take the wheel, spider lines)** | szórakozás | nem mérhető | ❌ |
| **RSI ≤ 18 / hash ribbon / mélypont-vétel** | – | 2018-ban nem működött / nincs él | ❌ |

## 3. Napi rutin

1. **Reggel 08:03** – Telegram életjel („✅ Figyelő él”). Ha nem jön → hiba.
2. **Teljes kép:** `python3 elemzes.py` (dwell, FlowX-likviditás, valós likvidáció, ETF, smart money, pénzáramlás, SMC, Chento-szintek, időzítés, validált setupok).
3. **Belépés csak Telegram-jelre:** 🔴/🟢 első sor → belépő (határon belül), stop azonnal, T1 felét zárni + BE, T2 maradék.
4. **Napló:** minden trade belépője, stopja, eredménye R-ben → STATE.md trade-napló.
5. **Hetente:** az előre naplózott adatok (smart money, FlowX) újravalidálása, amint elég adat van.
