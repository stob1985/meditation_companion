# CHENTO + FLOWX MESTERLISTA – minden, amit Chento tanított vagy a FlowX-ben használ

> **Kötelező minden helyzetképnél (WF1) és minden új tananyagnál (WF6).** Minden sor vagy benne van a kimenetben (`elemzes.py` / `flowx_deep.py`), vagy a „Hol” oszlop megmondja, miért nincs.
> Új Chento-állítás → új sor (WF6). Új FlowX-funkció → a `tools/flowx_discover.py` jelzi (az `elemzes.py` 0b) blokkja 6 óránként lefuttatja) → vizsgálat → új sor + `docs/flowx_api_ismert.txt`.
> Státusz: ✅ validált (döntésbe mehet) · ℹ️ info (nincs mérve, csak kontextus) · ❌ lemérve, nincs él · 🔎 tesztelendő · ⛔ nem elérhető.

## 1. Piaci adatok (FlowX és saját források)

| # | Chento / FlowX elem | Hol látjuk | Státusz |
|---|---|---|---|
| 1 | Dwell-blokkok és -szintek (idő az áron), flip = long, reject = short | elemzes 1), S8/S9 | ✅ napi short (S8 +0,58R, S9 +0,18R) · ❌ 4H · ❌ long oldal |
| 2 | Likvidációs hőtérkép, minden tőzsde (18+ tőzsde OI + pozíciótörténet + könyv alapján) | elemzes 2), flowx_deep 5) – a TELJES tartomány is (dec. 19.; a nyilvános API ~±25%-ot ad, 5x a legkisebb modellezett tőkeáttétel) | ℹ️ HOL reagálhat az ár, nem MERRE (az aszimmetria ❌ mint irány) |
| 3 | Sávgyűrűk ±2/3/5/8/10% („hol a fal”) | elemzes 2) | ℹ️ 🔎 napló dec. 16-tól |
| 4 | 24h vs 7 napos hőtérkép-nézet | flowx_deep 12) | ℹ️ |
| 5 | Hőtérkép 24h változás (épült / elfogyott) | flowx_deep 5) | ℹ️ |
| 6 | Valós likvidáció vs. ármozgás („4% fel, csak 200M short likv. = gyenge squeeze”) | elemzes 3), flowx_deep 4) | ℹ️ 🔎 |
| 7 | Likvidációs kaszkád, legnagyobb egyedi likvidációk | flowx_deep 4) | ℹ️ |
| 8 | CVD spot/perp, összesítve és tőzsdénként („minden tőzsde lefelé nyom”, „OKX és Binance együtt mozog”) | flowx_deep 3) (óra/4h/24h), 10) (15 perc) | ❌ előrejelzőként (|t|<1,4) · ℹ️ leírásra |
| 9 | Pénzáramlás méretosztályonként (bálna / közép / kisbefektető) | flowx_deep 3) (Binance), flowx_snap (felület) | ❌ előrejelzőként · ℹ️ |
| 10 | Order feed / nagy agresszív tételek („43M$ vevő a Binance-en”) | flowx_deep 10) (15 perc, 1 mp-es tételek, tőzsdénként) | ℹ️ (dec. 17-től) |
| 11 | Elnyelés és volumen a kulcsszinten (footprint) | flowx_deep 11) (Binance+Bybit+OKX perp, 1H árszintenként) + elnyelés-detektor | ℹ️ 🔎 (dec. 17-től; csak néhány óra visszamenőleg) |
| 12 | Orderbook-falak | flowx_deep 6) | ℹ️ |
| 13 | Funding tőzsdénként (spot vs futures különbség) | flowx_deep 2) | ℹ️ |
| 14 | Tőzsdeminőség: OI/forgalom < 20% → B-book / wash | flowx_deep 1) (forgalom) + 13) (OI 11 tőzsdén) | ℹ️ (dec. 25-től teljes; a korábbi „nincs nyilvános OI-végpont” TÉVES volt) |
| 15 | ETF-áramlás (alaponként is) | flowx_deep 7), watch.py info-sor | ✅ 5 nap < −1 Mrd$ → +10 nap −6,7% (trendfüggő) |
| 16 | Hyperliquid smart money (pnl-exceptional) | flowx_deep 8), hl_log napló | ℹ️ 🔎 validálás ~2027 jan. közepe |
| 17 | Volumenprofil (POC/VAH/VAL), VWAP, előző nap/hét H/L | flowx_deep 9) | ℹ️ |
| 18 | Gazdasági naptár (FlowX menüpont) | ⛔ bejelentkezés kell → az eseményeket kézzel vesszük fel (`watch_levels.yaml: events`) | ⛔ |
| 19 | Legacy felület (legacy.flowx.trade) | ugyanazok a végpontok (+ /api/prices, /api/liquidations) | ℹ️ |
| 47 | Market Data: nyitott kötésállomány, 11 tőzsde (összes + tőzsdénként, 1/4/12/24h) | flowx_deep 13) – BTC-ben nézd, a $-változásban az ár is benne van | ℹ️ 🔎 (dec. 25-től) |
| 48 | Market Data: bázis (Binance perp–spot), agresszív vétel aránya | flowx_deep 14) | ℹ️ 🔎 (dec. 25-től) |
| 49 | Bálnaelemzések: 11 tárcaszegmens long/short (nyereség és számlaméret szerint), összes érme | flowx_deep 15) | ℹ️ 🔎 (dec. 25-től) |
| 50 | Terminál-grafikon SMC (order block, Weak High) | flowx_deep 16) közelítés + elemzes 4b2) szerkezet; a pontos FlowX-rajz csak képernyőképről | ℹ️ NEM validált (dec. 25-től) |
| 51 | Market Data: átlagos hozam órák / hétnapok szerint (1M) | `tools/bt_orak_napok.py` | ❌ n=79 hónap: az előző havi legjobb és legrosszabb óra/nap között a következő hónapban 0,00% a különbség |
| 52 | Market Data: kereskedési időszak hozama (USA / Európa / Ázsia) | a felületen; az irány-állítás a 39. sorban lemérve | ❌ irányként |

## 2. Időzítés és makró

| # | Állítás | Hol | Státusz |
|---|---|---|---|
| 20 | NY-nyitás: 15/30 perc után fordul | elemzes 5) | ❌ (n=1030) |
| 21 | Hét napja: szerda/csütörtök fordulónap, K–Sze–Cs a legtisztább, H/P kerülendő (dec. 17.) | elemzes 5), `tools/bt_napok.py` | ❌ (n=466: 50%; 2025-10 óta a szerda 33%-ban fordul, inkább folytat; a hatékonyság H–P 0,42–0,46, egyforma) |
| 22 | Nasdaq/S&P-vel erős a korreláció; a DXY emelkedése medvés | `engine/macro.py` (Yahoo) | 🔎 nincs mérve; dec. 14–15-én nem jött be |
| 23 | FOMC / lejárat körül nincs belépő | watch.py esemény-ablak | ✅ szabály |

## 3. Kockázat, kezelés, gondolkodás

| # | Elv | Nálunk | Státusz |
|---|---|---|---|
| 24 | Kockázat → stop → tőkeáttétel; a pozíció bírja a napi mozgás 2×-ét | max = 100 ÷ (2 × napi ATR%) | ✅ |
| 25 | A stophoz nem nyúlunk; a profitot részletekben veszi ki | T1 50% + BE, T2 | ✅ szabály |
| 26 | Domináns pozíció + kisebb hedge-létra, BE-stoppal | `hedge_calc.py`, csak validált lábbal | ✅ szabály (ritkán) |
| 27 | Hedge-belépőhöz nem kell megerősítés, egyszerű (nem hedge) pozícióhoz kell (dec. 17.) | nálunk minden belépő megerősített (lezárt gyertya) | ℹ️ összhangban |
| 28 | Ha az ár sokáig megy a szintig → több likviditás épül → nagyobb a nyomás → fél kockázat (dec. 17.) | – | 🔎 tesztelendő („lassú odaérés → áttörés”) |
| 29 | Megerősített áttörés: többnyire a 2. visszateszt után (dec. 17.) | S6 = 1. visszateszt | 🔎 |
| 30 | Kulcsszint fölött záró (elfogadás) kell a longhoz (dec. 17.: 44,2–44,3k) | L3 = EMA20 fölötti napi záró | ℹ️ |
| 31 | Három számla: 2–3% „elveszíthető”, 5–10% aktív/intraday, a többi swing 1–3x-os tőkeáttétellel; a nyereség a fő számlára megy (dec. 17.) | gondolkodásmód → PLAYBOOK | ℹ️ a felhasználó döntése |
| 32 | A mélypont folyamat; a mély közelében hedge-elt long, hogy ne maradjon ki | L4 kísérleti; medvében a long-belépőknek nincs mért éle | 🔎 |
| 33 | A sáv közepe no-trade | részben a regime-szűrő | 🔎 |
| 34 | Követés hiánya egy elutasító gyertya után = elnyelés | – | 🔎 |
| 35 | Szűk sáv → nagy kitörés, ellene ne | `tools/bt_szuk_sav.py` (dec. 31.): felfelé 24h +0,04%, 72h +0,29% (n=288); lefelé −0,19 / −0,45% (n=232) → a követés nem él; az ellene-short (S10) ilyenkor +0,01R (n=55), máskor +0,14R (n=164), a különbség nem szignifikáns | ❌ követésként · 🔎 S10-szűrőként |
| 36 | Egy setupot ne egy hívás alapján ítélj meg, hanem elég adat és backteszt alapján (dec. 17.) | ez a módszerünk (WF4) | ✅ |
| 37 | Bosszú-kereskedés: ha „muszáj” érzés van → ki | CLAUDE.md: jel nélkül nincs belépés | ✅ szabály |
| 38 | Kockázatkezelés > minden („ha ezt tudod, már nyereséges vagy”) | fix kockázat/trade | ✅ |

## 3b. Dec. 22-i stream (NY-nyitás előtt/alatt, a 45,4k→49,6k kilövés ELŐTT; méréshez: `tools/bt_kimaradt.py`)

| # | Állítás | Mérés / hol | Státusz |
|---|---|---|---|
| 39 | Ázsia adja az irányt, London többnyire folytatja, NY-nyitás előtt ellentétes hamis mozgás, utána NY Ázsia irányában folytat (a mérés a régi, „London ellene” olvasatot tesztelte) | n=629 nap (2020–26): +0,05%, 50% | ❌ |
| 40 | Csúcs → visszaesés → alacsonyabb csúcs, nincs folytatás → short | n=890: −0,06R; 20W MA alatt >12%: +0,02R (n=207) | ❌ (ebben a formában) |
| 41 | „Ha a Nasdaq esik és a BTC nem hajlandó esni, kilő” | NQ ≤ −0,5% (14–17 UTC) és BTC ≥ 0: n=23, +24h +0,48% (61% fel, t 1,5); minden nap −0,06% | 🔎 az irány stimmel, kevés eset |
| 42 | A „fent/lent több a likviditás” nem irány („market doesn't care”) | egyezik a mérésünkkel (2. sor) | ❌ mint irány |
| 43 | A trendvonal nem él, csak a vízszintes szint | nem mértük | 🔎 |
| 44 | OI esik az árral együtt = zárás/profitkivétel, nem gyengeség | nem mértük | 🔎 |
| 45 | Hedge csak nyereséges első lábra; ha az első láb veszít, ne hedge-elj | kockázati elv | ℹ️ |
| 46 | FlowX-ben először: pénzáramlás, CVD, forgalom, és ezek eltérése | flowx_deep 3), 9) | ❌ előrejelzőként · ℹ️ |
| 53 | Konszolidáció → heves mozgás → 50% visszahúzás → folytatás; belépés csak megerősítés után (dec. 28., kép) | `tools/bt_50_visszateszt.py`, 1H: long n=757 −0,03R, short n=841 −0,13R; 5 percesen nincs mérve | ❌ |
| 54 | „Ha nem hajlandó lemenni, felmegy” (dec. 29-i stream) | `tools/bt_szuk_sav.py` 3): ±2%-os kilépés 72 órán belül; ha az ár a sáv felső harmadában van és ≥2 próba volt lent: fel 52% / le 37% (n=321), kontroll 45 / 46% (n=378); alsó és középső harmadban nincs különbség | 🔎 gyenge, 12 bontásból 1 |
| 55 | 50,6k áttörése → 57k (dec. 29., feltételes; a saját tippje akkor lefelé szólt) | szint-előrejelzés, nem mérhető | ℹ️ az 50,6k dec. 31-én áttört |
| 56 | „Január hozza a mélypontot” | előrejelzés, később ellenőrizhető | ℹ️ |
| 57 | Az algoritmusok évente 4-szer változnak (ünnepek körül); most a likvidációk állnak a középpontban | nem mérhető, nincs forrás | ℹ️ |
| 58 | A díj a TELJES pozícióra számolódik: a skalpolást a díj viszi el, nem a rossz irány | számtan; a méréseink 0,1% oda-vissza költséggel futnak | ✅ szabály |
| 59 | NY-nyitáskor hír nélküli nagy gyertya = nem megbízható, nyitáskor nem kereskedik | a 15/30 perces fordulat ❌ (20. sor); az 5 perces gyertya mérése 5m adatot kér | 🔎 |
| 60 | A tőzsdék ára között több tíz dollár az eltérés (példája: egy tőzsde kb. 60–70 $-ral a többi fölött) | a stop és a belépő a SAJÁT tőzsdéd árán teljesül; a jelünk OKX-ár | ✅ szabály |

## 4. Teendő minden helyzetképnél (WF1 3. lépés)

- [ ] Az `elemzes.py` lefutott, és a 0b) FlowX-újdonság sor rendben van (vagy az új elemet megvizsgáltam).
- [ ] Az 1–19. és a 47–50. sor adatai benne vannak a válaszban (vagy jelölve, mi hiányzik).
- [ ] A 20–23. sor: van-e esemény vagy NY-nyitás a következő órákban (és hogy ezek ❌ / ✅).
- [ ] A 🔎-sorokhoz megfigyelés (pl. elnyelés a footprintben a kulcsszinten) → csak „info / NEM validált” címkével.
