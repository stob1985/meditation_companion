# CHENTO + CRYPTOPHASE – TELJES TANÍTÁS-KIEGÉSZÍTÉS (dec. 25., mind a 7 átirat végigolvasva)

> Ami a `PLAYBOOK.md`-ben és a `docs/CHENTO_FLOWX.md`-ben nincs vagy pontatlan volt. Saját szavas kivonat, nem átirat. **Amit mond, hipotézis**; döntést csak mért setup ad.
> Stream-dátumok (a beillesztés egy nappal később volt): dec. 3. (közös, Cryptophase-zel) · dec. 7. · dec. 8. · dec. 10–11-i videók (a dec. 8-i stream részletei, új tanítás nincs) · dec. 14. · **dec. 16. (szerda; korábbi jegyzeteinkben tévesen „dec. 17-i”)** · dec. 22.

## 0. Javított félreértések
| Régi jegyzet | Helyesen |
|---|---|
| Fő long 48,5k-ról | A fő (domináns) **long 41 723** (később 41,6–41,8k), a **short 48 501** |
| „Ha a szavazás 90%-ban egy irányba megy → ellentétes” | Két külön állítás: a Twitter-szavazásain a győztes oldal 90–95%-ban eltalálta (szerinte); ~54% tetszik neki, magasabb aránynál egyre óvatosabb |
| „London Ázsia ellen megy” | London **többnyire folytatja** Ázsiát; a NY-nyitás ELŐTT jön egy ellentétes hamis mozgás, a NY első mozgása után visszaáll az ázsiai irány. A mérésünk (n=629, 50%) nem pontosan ezt tesztelte |
| „CVD-divergenciát csak 1H/2H/4H/1D-n néz” | Nem néz CVD-divergenciát; ha nézne, ezeken az idősíkokon |
| „A stopot mindig hagyom ütni” | Többnyire igen, de ha egyértelmű okot lát, előbb csökkenti a kockázatot |
| „A hedge mindig kisebb (≤70%)” | Ez a tankönyvi szabálya; a gyakorlatban dec. 16-án a hedge-long kétszer akkora volt, mint a short, dec. 22-én a short volt a nehezebb |
| OKX = B-book-gyanú | Ugyanazon a streamen „A-booknak” is nevezi. Az állítás ellentmondásos, nem használjuk |
| Long 40 850-ről | Ez a felhasználó dec. 7-i közlése, az átiratokban nincs benne |

## 1. Dwell-vonal: hogyan rajzolja, és mire jó
- **Definíció:** csak az számít, mennyi időt töltött ott az ár. Kézzel húzza, a FlowX-ben nincs benne; a 4H-t tartja a legjobbnak.
- **Módszer:** 1) sűrűn látogatott terület kijelölése (kanóc és gyertyatest együtt); 2) vonal oda, ahol a legtöbb érintés van; 3) ellenőrzés visszafelé: érintések, oldalazás, pontos fordulók. Frissen tartott szint még nem dwell, ahhoz idő kell.
- **Teljes jel:** dwell-szint + konszolidáció + likvidációs csomó EGYÜTT. A flip/reject önmagában kevés.
- **Rés:** ahol az ár egy lendülettel átrohant, ott nincs dwell, így ott gyorsan mozoghat. Ezért tartotta az 53k-t kulcsszintnek (53–57k = a legnagyobb rés); 33k alatt szintén kevés a kapaszkodó.
- **Túllövés:** a szintet gyakran túllövik, mielőtt fordul. **Előreelőzés:** más limitek az övé előtt teljesülnek; dec. 3-án 16–17 dollárral kerülték el az 50 800-as limitjét, máskor 4 hét alatt 11 ordere maradt ki.
- **Tipikus menet:** szint → elutasítás → visszateszt → esetleg átbillenés → a valódi mozgás a visszateszt után.
- **Fenntartás:** a vonalait átrajzolja, „amint nem működnek” → a visszanézve tökéletes szintek utólagos kiválasztást hordoznak.
- A POC szerinte „nagyjából” működik; AVWAP-ot és volumenprofilt dec. 22-én már nem használ. A trendvonalat értéktelennek tartja.

## 2. Belépés és kilépés
- 4H adja a szintet, 5 perces chart a belépőt; magasabb idősíkon érdemes megvárni a zárót.
- **Részletekben lép be:** limit-létra lefelé növekvő mérettel (pl. 50 800 / 50 600 / 50 200, 29 / 40 / 60 BTC); a dec. 7-i shortot 47,8k-tól átlagolta 48,5k-ra.
- **Megérkezés módja:** heves esés oldalazás nélkül → a szintről pattanás; több gyenge kísérlet → óvatosság.
- **Mikor száll ki break-evenen:** lassú odaérés, nincs lendület, kevés likvidáció a szinten, nincs zöld volumen.
- **Limit visszavonása**, ha az ár a megbízás nélkül kb. 2%-ot elment. Üldözött, rossz belépőt hamar zár (25%, majd 35%).
- Szintről szintre játszik, távoli célt (pl. 39k) nem ajánl. Menet közben kis részeket (kb. 10%) zár. Stopot nem tesz túl korán break-evenre.
- Összeomlás utáni óriásgyertyáknál rendes esetben nem kereskedne. Nagy esemény előtt stop be, és el a képernyőtől (Cryptophase); a nyerő fő pozíciót viszont az FOMC-n át is tartja.
- **Üldözés mechanizmusa:** aki kergeti az árat, az első visszatesztnél már mínuszban van, ezért zár túl korán. Aki végigült egy nagy mínuszt, nullán száll ki → a régi átlagárak ellenállást adnak.

## 3. Kockázat és tőkeáttétel
- **Képlet:** letét% × tőkeáttétel × stop% = kockázat. Példa: 4%-os stop 5x-szel = −20% a letéten; a számla 50%-ával ez 10% kockázat.
- **Fenntartó fedezet:** 0,5–2% × tőkeáttétel. A likvidáció ezért a képletnél közelebb van: **távolság ≈ 100/L − MMR%** (200x-nál, 2%-nál már a letét −60%-ánál).
- A tőkeáttétel-csúszkát letét felszabadítására is használja, ezért a kiírt tőkeáttétele nem a kockázata. Cross módban a nyerő láb messzire tolja a likvidációt, de csak addig, amíg a másik láb nyereségben van.
- **Alapkezelői skálázás:** 1% → 2% → … → 9% kockázat, a nagyobb csak realizált haszon után. Saját 20–50%-os kockázatát maga is rossz példának nevezi; másnak fix 3/5/10%-ot mond (nálunk 0,5–2%).
- 95%-os nyerési arány mellett is lehet csődbe menni. 50% veszteséghez 100% nyereség kell.
- Reális hozam: a legjobb alap is évi kb. 39% nettó; a napi 3% abszurd. Megélhetéshez min. 50k$, 10k$/hó egy 500k-s számlán évi 20–25%.
- Számlaosztás-példa 10k-ra: 7k fő, 2–2,5k aktív, 200–500$ kicsi. A lélektani határ is kockázat (1M$-nál kétszer egy trade-ben bukta el).
- A stop egy tőzsdén rendkívüli helyzetben nem mindig teljesül.

## 4. Hedge – számpélda és okok
- 250-es számla, long 100, short 70. Az új short kockázata kb. 20, a long közben kb. 30-at hoz → nettó +10. A short-nyereséget 4 egyenlő részben teszi kockára a következő szinteken.
- A szintek közti 3–5 ezer dolláros résben fedezetlen marad: ott van az igazi nyereség.
- Azért is hedge-el, hogy ne kelljen korán profitot zárnia. Medvében a kivárás is nyereség: ugyanannyi pénz több BTC-t vesz.

## 5. Likviditás és order-flow
- **Mi mozgatja az árat:** likviditás, nettó nyomás, az orderek összege ÉS **száma** (100 × 0,5 BTC jobban mozgat, mint 1 × 100 BTC), likvidációk, nyitás/zárás.
- **Méretosztályok:** dec. 3.: kisbefektető <100k$, közép 100k–1M$, bálna >1M$; dec. 22-én a középre 200–500k$-t mond.
- **Elnyelési ráta** = a spot vétel és eladás eltérése a CVD-ben.
- **Gyenge áttörés jele:** új mély csak kis likvidációval (11M$), megállás az egyenlő mélyeknél. 4 óra alatt 32M$ likvidáció kevés.
- Lent ritkuló likviditás → nincs, ami megfogja az esést. Eladói nyomás letörés nélkül → hosszú kanóc, zöldre fordulhat.
- Rövid, 25 másodperces erős eladás, majd semmi = bizonytalanság. Az olcsóbb oldal védett: vagy az eladó áll le, vagy a vevő lép be.
- NY-nyitáskor gyakran mindenki elad, és csak a kisbefektető vesz.
- **B-book:** a tőzsde a partner, és célozhatja a pozíciót. DEX-en (Hyperliquid) ezért és a felelősség hiánya miatt nem kereskedik.

## 6. Időzítés és makró
- A 15 perces fordulat indoka szerinte: ekkor indul az opciós kereskedés. A 30 perces fordulat csak akkor értelmezhető, ha volt első irány. (Mérve: nincs él.)
- Nasdaq: 30 percig egyik irány, utána a session nagy részében az ellenkező. **Kilövés jele:** az eladók kétszer sem visznek új mélyre, és enyhül a Nasdaq nyomása.
- A korreláció időben változik: dec. 3-án „kiment az ablakon”, dec. 16-án „nagyon erős”. Dollár és részvény együtt is emelkedhet.
- Péntek felé az intézmények leépítenek; karácsony előtt illikvid a piac. A négyéves ciklust már nem tartja érvényesnek. Szezonalitás (Cryptophase): jan.–máj. jó, nyár vége a legrosszabb.
- Saylor/MicroStrategy nem vezeti az árat, de a legnagyobb iparági kockázat.

## 7. Cryptophase mintái (szubjektív, nem mérjük)
Spider lines: heti charton nagy esés után a legfelső záró gyertyából egy középső csúcsra húzott vonal · „Jesus take the wheel”: két kéz + lapos, kerek közép = bika, hegyes vagy többfejű = medve · „lobster claw” = medve · mintakönyv vezetése, Heikin-Ashi gyertyán.

## 8. Pozíciói és előrejelzései, utólag nézve
| Stream | Mit mondott | Mi lett |
|---|---|---|
| dec. 3. | vételi zóna 48k–36k; limit 50 800 | 16–17 dollárral elkerülték |
| dec. 7. | long 41 723, short 48 501; a 45k-t lesöprik, majd magasabb mély | dec. 11-ig 45 621 volt a mély → a 45k alá nem ment |
| dec. 14. | short a csúcsról (~4M$), stop 49 568; zárási tanács +2,4%-nál | az ár tovább esett, dec. 16-ig 43 392 (Binance) |
| dec. 16. | hedge-long 42,9k, stop 1,13%, 4,7R; „menj ki break-evenen” | a stop kitartott (mély 42 489), a ~45 180-as cél másnap teljesült |
| dec. 22. | short 45,6k (128 BTC), long 44,2k; aznapra lefelé várt; két út: 57k, majd új mély, vagy +14%-os kilövés 55–60k-ra | aznap 49 580-ig ment fel |

**Hitelesség:** a biztosnak érzett trade-jeit teszi ki, a veszteségesek többnyire a nem közöltek (ő mondja) → a közölt eredményei túlélési torzítást hordoznak. A P&L% a tőkeáttétel-csúszkával bármekkorára állítható. A 3 napos másolószámla (30 trade, 28 nyerő) nem bizonyíték. Az AI szerinte adatfeldolgozásra jó, stratégiát nem talál ki.

## 8b. Dec. 29-i stream (a dátum a szövegből következtetve: „tegnap, hétfőn” kijelölt sáv)
- **Piaci kép akkor:** 4%-os, két napja tartó, szűkülő sáv; „sem long, sem short nem jó, csak nézni kell”. A sáv alján (48k alatt) még egy söprést várt; a tippje lefelé szólt, de 50,6k fölött 57k-t (56,9k) mondott. **Ami lett:** dec. 30-án 47 660-ig söpört, majd dec. 31-én 51 724-ig tört ki (OKX) → mindkét irány megjött, a sorrend is az övé.
- **Piacszerkezet-magyarázata:** minden vétellel szemben eladó áll; az árjegyző a vételi–eladási résből, a likvidációkból és a veszteségesen zárókból él, és veszít, ha mások nyereséggel zárnak. A-book = a megbízás kimegy a piacra; B-book = a tőzsde a partner, ott többet tudnak rólad, és könnyebben céloznak meg.
- **„Nem vadásznak rád”:** kiskereskedői méretnél a kiütött stop oka szerinte az, hogy mindenki ugyanoda tesz belépőt és stopot (pl. kerek 50k). Egybevág a „stop a csomó mögött” szabályunkkal.
- **Okt. 10-i összeomlás:** szerinte a legnagyobb árjegyzői API-hozzáférés állt le, és eltűnt a likviditás. Nem ellenőriztük.
- **Fő hiba:** magas nyerési arány mellett is veszteség, mert a nyerők kicsik, a vesztők nagyok.
- **Érdekeltség:** az A-/B-book besorolásait és a tőzsdeajánlásait ajánlói linkekkel és forgalomhoz kötött sorsolással együtt adja → reklámként kezeljük. A sorsolás nagyobb forgalomra ösztönöz, ami a mi szabályunkkal (kevés, jó belépő) ellentétes.

## 8c. Jan. 1-i kép (11:08, ár 49 532)
Short-terv: belépő 51 278, stop 54 396 (6,1%), cél 40 703, R:R 3,4. Hogy teljesült-e, a képből nem látszik. Mérése −4,73% (kb. 51 240 → 48 810, a dec. 31-i mély). Vonalak: 53 911 / 52 411 / 50 647 / 47 860 / 46 362 / 44 275 / 41 967 / 40 700. A felhasználó szerint dec. 31. 16:42 körül 30%-ot zárt. Info, NEM validált.

## 8d. Jan. 2-i Discord-üzenet (16:57-kor továbbítva; a szerző nincs megnevezve, feltehetően Chento)
Amíg 46,4k alatt konszolidál, 44,3k a cél; előtte short squeeze-t vár 47,5k-ig. Akkor az ár 46 830 volt (mély 46 055, visszapattanás 47 200). A 47,5k egybeesik az S6-zónánkkal (47 555–47 650). Info, NEM validált.

## 9. FlowX, amit említett
Likvidációk mérete, négyes nézet, spot és perp külön: most is látható. Tervben: likviditás-indikátora VIP-eknek, session-sávok, saját indikátorkészítő, mobilapp → a `tools/flowx_discover.py` jelezheti.

## 10. Mérési sor ebből (WF4, fontossági sorrend)
1. Túllövés és előreelőzés eloszlása a szinteknél, ATR-ben → ez dönti el a stop és a limit helyét.
2. Dwell-szintek véletlen szintek ellen, érintésszámmal és minimum idővel; S8/S9 bontása csomóval és anélkül.
3. Szintérintés és áttörés nagy vagy kis likvidációval.
4. Kisbefektető vesz, bálna elad órák (`data/flowx_ohlc_binance_1h.csv`, aug. 31. óta).
5. Orderek száma az összeg mellett (order-flow; előre naplózva).
6. Alacsony dwellű rés: gyorsabban halad-e át az ár. 7. Break-even T1 előtt vagy után. 8. „Nasdaq esik, BTC nem” + két sikertelen új mély.
