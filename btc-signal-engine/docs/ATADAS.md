# ÁTADÁS – dec. 24. (a régi munkamenetből az újba)

> A felhasználó kérése (dec. 24.): „nyiss egy új ablakot, ahol folytathatjuk… Mindent tudjon az új.” Ez a fájl azt tartalmazza, ami a többi dokumentumban nincs benne vagy szétszórva van. A kötelező olvasási sorrend a `CLAUDE.md` 2. pontjában van.

## 1. A felhasználó kérései és döntései (szó szerint, érvényesek)
- „csak adat alapon dolgozz az amit én mondok teljesen mindegy”
- „egyre kevesebb adatot dolgozol fel pedig kértem hogy ne csináld ezt” → helyzetképnél minden adat, teljes fájl beolvasva, likviditás csak FlowX-ből.
- „a lehető legjobb setupok kellnekek nem fér bele több bukás”
- „Csak a pontos belepokez ird meg” (Telegram: rövid; teljes adat csak kérésre) · „ne ragaszkodj a korabbi lehetosegekhez” (dec. 24.)
- „Maradjon csak S10” (nincs LIMIT SHORT előkészítő riasztás) · pozíciókezelési riasztás nincs · „Oke minden szintrol jojjon riasztas” (A+B+C).
- „akarok neked válaszolni telegrammal hogy utána itt csináld meg az ellenőrzéseket” (kétirányú Telegram).
- Panaszai, amelyekre figyelni kell: a rendszer „szinte minden mozgásból” kimarad; „napok óta shortra várunk miközben megy fel a piac”; a Telegram többször megállt. Dec. 22-én joggal kereste a longot (45 660-ról 49 578-ig ment az ár), ezt elismertük.

## 2. Állapot (dec. 24. 21:03 HU, OKX perp)
- Ár 48 334, nincs riasztás. Medve, 60n mély 40 787 (+18,5%), short-tiltósáv 42 826–45 682. Szintek mindig frissen: `python3 tools/szintek.py`.
- **S10 short-jel ma 19:00-kor (HU):** 1H záró 49 571, belépő-határ 49 422, stop 50 464, T1 48 678, T2 47 785. 19:03–20:00 között a legmagasabb ár 49 398 volt (OKX 1 perces), tehát **a határon belül nem lehetett belépni**. T1-et 19:23-kor érte el. Az első Telegram-üzenetemben hibás határ állt (49 120), kb. 10 másodperc múlva javítottam 49 422-re. A felhasználó 22:01-kor írta: „Mar zartam” → **most nincs nyitott pozíciója** (dec. 24. 22:01 HU; belépő, kiszállás, méret nem közölt, megkérdezve).
- **Dec. 25. 01:00 HU: az L3 long jel MEGJÖTT** (belépő 49 209, ne lépj be 49 356 fölött, stop 42 086, T1 56 331, T2 63 453, érvényes 13:00 HU-ig).
- **L3 long, általában:** napi záró (01:00 HU) kb. 48 465 fölött, stop 42 086, max 1–2x; gyenge (+0,25R, n=35, nem jobb a véletlennél).
- Esemény-ablak: dec. 25. 08:00 UTC (09:00 HU) Deribit negyedéves lejárat, ±3 óráig nincs riasztás. Utána a `watch_levels.yaml` következő eseményét be kell írni.

## 3. Nyitott kérdések a felhasználóhoz
0. **Belépett-e a dec. 25. 01:00-s L3 longba?** (belépő 49 209, stop 42 086) 1. Milyen áron lépett be és zárt dec. 24-én este (a naplóba kell)?
2. Betegyük-e kísérleti long-riasztásnak a 4H 55 gyertyás csúcstörést (belépő: 4H záró a csúcs fölött; kiszállás: 4H záró a 20 gyertyás mély alatt)? Teljes időszak +3,22%/trade (n=87), 20W MA alatt +0,91% (n=34, nem bizonyított). **Kétszer ajánlottam, nem válaszolt; igen nélkül ne kapcsold be.**
3. A dec. 24-i angol idézet („Expecting 50+, 51-52k, AFTER a daily close of 48.5k”) forrása. 4. A dec. 19-i short zárási ára. 5. A számla mérete.

## 4. Telegram: hogyan működik, és miért áll meg
- **Kimenő riasztás:** külön óránkénti ütemezett feladat (`trig_01V1CZ4p1Z8BTX73CNbhpA1y`, xx:03), saját gépen fut, ettől a munkamenettől független.
- **Bejövő üzenet:** `tools/tg_inbox.py --loop` egy Monitorban (30 perc, lejáratkor újra kell indítani), a munkamenet gépén. **Ha a felhős gép leáll vagy újraindul, a figyelő is leáll**, és csak a következő óránkénti ébresztés (xx:03) vagy egy chatüzenet indítja újra. Dec. 24-én a 19:04 utáni leállásnál a 19:52-es üzenet („Miert alltal le??”) csak 20:03-kor érkezett meg. Az üzenet jellemzően csak késik (ritkán elveszhet, ha a gép pont a feldolgozás közben áll le). Ezt mondd is meg neki őszintén, válaszidőt ne ígérj.
- Monitor-parancs: `cd <repo>/btc-signal-engine && python3 -u tools/tg_inbox.py --loop 2>&1 | grep --line-buffered -E "TELEGRAM ÜZENET|Traceback"`, timeout 1800000, leírás „Telegram-üzenetek a felhasználótól”. **Egyszerre csak egy fusson, és csak egy munkamenetben** (két figyelő ütközik).
- **Jóváhagyást kérő eszköz (Claude_Code_Remote: create_session, get_trigger, list_sessions, get_environment) megállítja a munkamenetet, amíg a felhasználó az appban nem dönt.** Dec. 24–25-én emiatt is állt a Telegram. Csak akkor hívd, ha a felhasználó épp az appban van.
- Válasz: szöveg fájlba, `python3 tools/tg_inbox.py --send <fájl>`; csak a `TELEGRAM_CHAT_ID`-ről jövő üzenet számít. A tokent soha ne írd ki, ne kérd a chatben.

## 5. Mit mértünk (részletek: `docs/TAPASZTALATOK.md`)
- Működik (gyengén): S4 +0,3…+0,8R (n=13–15), S5 csak a 60n mély alatt (n=6–7), S10 +0,08…+0,17R (n=144–162). S7 kikapcsolva. **S6, S8, S9 újramérése hátravan.**
- Nincs éle: likviditási limitek, pump-shortolás, mély-söprés long, kitörés-long, impulzus-long, alacsonyabb csúcs short, napszak-szabály, új 7 napos csúcs követése vagy shortolása, „fent sok a likvidáció” mint long-jel.
- A rendszer szerkezeti gyengéje: a szabályok zöme short, az emelkedésre nincs bizonyított long-szabály.
- Hosszú 1H idősor a mérésekhez: `python3 tools/fetch1h.py <mappa>` (→ `<mappa>/okx1h_full.csv`) (2020-05-től), ezt várják a `tools/bt_*.py` scriptek.

## 6. Munkamód
- Kézi futás: `python3 watch.py --no-notify`; a belépő-határt mindig a `BELÉPŐ-HATÁR` sorból vedd, soha ne fejből, és az árat ehhez mérd, mielőtt SHORT/LONG-ot írsz.
- A selftest egymás után futtatva 100 mp-nél tovább tart: adj neki legalább 250 mp-et, vagy futtasd az eseteket 3 szálon.
- Mindent commitolj és pusholj; push előtt fetch + merge (a naplózó `trig_01MDt5RwRjovixUS2imShLDc` 4 óránként pushol).

## 7. Az átköltözés (dec. 25. 07:40 HU)
- Az új munkamenet kapta a Telegram-figyelést: óránkénti ébresztés `trig_01QusVdELmrDJTPimVnhEa16`; a régi (`trig_017x4AQtSfkvUQd3AnUf79gB`) kikapcsolva, a régi munkamenet figyelője leállítva.
- **Mi van meg Chentótól:** minden bemásolt stream kivonata és mérése: PLAYBOOK.md (dec. 3., 7., 8., 10–11-i videók, 14., 17., képek) és `docs/CHENTO_FLOWX.md` (46 pont, benne a dec. 22-i stream), kiegészítés és javítások mind a 7 átiratból: `docs/CHENTO_TELJES.md`.
- **Mi nincs meg:** a beszélgetés és a stream-átiratok szó szerinti szövege. Ez csak a régi beszélgetésben van („BTC signal engine MVP setup”). Ha szó szerinti idézet kell, ezt mondd meg, és ne találd ki.
- **A repó nyilvános (public).** Szó szerinti stream-átirat, személyes adat, számlaméret ne kerüljön bele. A felhasználónak jelezve dec. 25-én, a döntés nála van.

## 8. A közös munka teljes története (2026. június → dec. 25.)
| Időszak | Mi történt | Mi maradt belőle érvényes |
|---|---|---|
| jún.–nov. | Napi BTC-jelentés-motor (`run.py`): dwell, becsült likviditás-térkép, esemény-statisztika, VDB, asztro, makró, opciók, bányászat, OI-alapú likvidáció, tömeg-kapu | háttér; a kompozit irány OOS 46–47% → NEM irányjelző |
| nov. | Hírlevél-PDF (egyszerű, sokképes), angol X-poszt | stílus: **adat alapú**, számokkal; a „nesze semmi” posztot a felhasználó elutasította |
| nov. vége | TradingView: LiqMap, OF-Suite, majd egyben `pine/btc_suite.pine` | lásd lent |
| nov. 26. | Óránkénti figyelő + Telegram-bot | ez fut ma is |
| dec. 2–6. | L/S és Coinbase-prémium leminősítve infóra; S4–S9, L3, L4 bevezetve; regime-tiltósáv 5–12% | `watch_levels.yaml` |
| dec. 6–8. | FlowX nyilvános API, Hyperliquid smart money, Chento/Cryptophase streamek | `flowx_deep.py`, PLAYBOOK, CHENTO_FLOWX |
| dec. 9–13. | TEENDŐ-sor, tőkeáttétel-sapka, 20 hetes MA szabály, hedge-kalkulátor, S10 | CLAUDE.md szabályok |
| dec. 14. | A felhasználó felvetette: a jelzések eladható termékké tehetők | nyitott; hiányzik a cél, a célcsoport, az ár; előbb igazolt eredmény kell |
| dec. 17. | Szabály- és munkafolyamat-rendszer, FlowX-újdonságkereső, footprint, order-flow | a `docs/` mappa |
| dec. 19–23. | FlowX-szintek teljes tartományban, kétirányú Telegram, önellenőrzés: S7 ki, S5 szűkítve, L3 leminősítve | TAPASZTALATOK A), C), E) |
| dec. 24–25. | Trendkövető long mérése, 7 napos csúcs mérése, belépő-határ a kimenetben, átköltözés | ATADAS |

**A felhasználó munkamódja és visszatérő kérései:** rövid, közvetlen magyar üzenetek, sok elütéssel (értelemszerűen olvasd). „most mit látunk” = teljes WF1. „minden adatot” = tényleg mindent, különben szólni fog. Fel szokta tenni: „miért nem előbb?”, „hol a likviditás fent és lent?”, „mikor lépünk be?”. Szereti a likviditás-vadászat gondolatát; a mérés szerint a likviditás azt mutatja, HOL reagálhat az ár, nem azt, MERRE megy. Ezt türelmesen, számmal mondd. Ha igaza volt (dec. 22., long), ismerd el. Gyakran telefonról ír, és nincs mindig ideje belépni.

**TradingView-tudnivalók:** a Pine-kódot innen nem lehet lefordítani, csak a felhasználó tudja kipróbálni; hibánál a hibaüzenet és a sorszám kell. „Your script has 2 declaration statements” = a régi kód is benne maradt (Ctrl+A → Delete, vagy új indikátor-lap). `btc_suite.pine` = `liq_map.pine` + `orderflow_suite.pine` összefésülve: a két forrást módosítsd, és abból készüljön újra. Riasztás: Condition: BTC-Suite → „Any alert() function call”. Orderbook és valós likvidációs feed Pine-ban nincs.

**Egyéb technikai buktatók:** YouTube-felirat a felhőből nem tölthető le (a felhasználó bemásolja) · Binance futures élő (451), Bybit (403), Glassnode és Coinglass nem érhető el · OKX és Binance ára eltér (dec. 7.: a T1 csak a Binance-en teljesült) · e-mailt küldeni nem tudunk · matplotlibben a `$` jelet le kell tiltani (`text.parse_math: False`) · új gépen `python3 -m pip install -r requirements.txt`.

## 9. Tudásvizsga (dec. 25.)
Egy előzmény nélküli példány 30 kérdésre válaszolt csak ezekből a fájlokból. Minden szabályt, mérést és munkafolyamatot megtalált; a feltárt ellentmondásokat (S5, S7, L3, S10, napi záró, visszajátszás, szintek) dec. 25-én javítottuk. Ha két fájl mégis ellentmond: **`CLAUDE.md` > `docs/ALLANDO.md` és `docs/TAPASZTALATOK.md` > `watch_levels.yaml` leírásai > PLAYBOOK > STATE régi sorai**; a tényleges viselkedést mindig a `watch.py` kódja mutatja.
- Nem ismert: számlaméret, tőzsde, díjak, hedge mód; több trade kiszállási ára.
- ~~Pótolandó események~~ → kész dec. 25-én (CPI jan. 13., FOMC jan. 27., Deribit jan. 29.); a jan. 29. utániakat újra pótolni kell.
- Commit: a projekt szabálya szerint modell-azonosító nem kerül a repóba; a keretrendszer által kért attribúciós sor kivétel.
- **ntfy-téma:** a `watch_levels.yaml`-ban lévő téma neve nyilvános, ezért bárki olvashatja vagy hamis üzenetet küldhet rá. **Csak a Telegram-bot üzenete számít jelnek.** A felhasználónak jelezve dec. 25-én.
