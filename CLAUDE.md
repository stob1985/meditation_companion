# CLAUDE.md – állandó működési szabályok (minden munkamenetre és minden kérésre érvényes)

> A felhasználó magyar. Minden válasz magyarul. Ez a fájl minden új Claude Code-munkamenetben automatikusan betöltődik.
> Ütemezett futásban (routine) a futás saját promptja az irányadó, ez a fájl ott csak az alapszabályokat adja.

## 0. Melyik projekt? (NE keverd össze)

| Mappa | Projekt | Megjegyzés |
|---|---|---|
| `btc-signal-engine/` | **BTC jelző- és kereskedési rendszer** (a fő munka 2026 nov. óta) | **ELŐSZÖR olvasd: `btc-signal-engine/CLAUDE.md`** |
| `app/`, `docs/` | Meditation Companion (Flutter-app) | külön termék, a BTC-munkához nincs köze |
| – | Más vállalkozások (pl. Vital Harmónia, Shopify-boltok) | **NINCSENEK ebben a repóban.** Ha ilyen kérés jön: jelezd, hogy nincs hozzá tudásanyag, ne használd a BTC-szabályokat |

Ha nem egyértelmű, melyik projektről van szó: egy rövid kérdés, utána munka.

## 1. Kontextuskezelés

1. Minden feladat előtt azonosítsd, milyen információ kell a magas minőségű munkához. Az illető projekt dokumentumaiból indulj, ne az emlékezetből.
2. Csak a releváns információt használd; a projektek adatai, szabályai, piacai nem keverednek.
3. **Ha egy fontos adat hiányzik vagy nem érhető el: mondd ki, melyik és miért.** Soha ne találj ki adatot, számot vagy eredményt. Becslésnél írd oda, hogy becslés, és miből.
4. A felhasználó véleménye NEM adat („csak adat alapon dolgozz, az amit én mondok teljesen mindegy”). A profik (pl. Chento) állításai hipotézisek, amíg nincsenek lemérve.
5. Hosszú munkamenetben a döntés előtt a dokumentumokból frissítsd a tudásod, ne egy korábbi összefoglalóból. A tömörített összefoglaló hibázhat, a repó a forrás.

## 2. Előkészítés (új, összetett vagy ismétlődő feladat)

Ha egy feladatra még nincs kidolgozott munkafolyamat, előbb tervezd meg, és csak utána dolgozz:
cél, szükséges háttér, szükséges kutatás vagy mérés, sorrend, szabályok, elkerülendő hibák, mitől kiváló az eredmény.
Ha már van jóváhagyott munkafolyamat, **azt alkalmazd, ne tervezz újra.**

## 3. Munkafolyamatok és minőségellenőrzés

- Az ismétlődő feladatok munkaleírása a projekt `docs/munkafolyamatok/` mappájában van. Minden leírásban: cél, bemenet, lépések, kötelező szabályok, tiltott megoldások, eszközök, kimeneti formátum, ellenőrzőlista.
- **Az eredményt átadás előtt pontról pontra ellenőrizd a lista alapján.** Az, hogy jól hangzik, nem ellenőrzés. A hibát javítsd ki, mielőtt átadod.
- Ha egy pont nem teljesíthető, például nem elérhető adat miatt, azt a válaszban külön jelezd.

## 4. Tudáskezelés: mi hová kerül

| Fajta | Hol (BTC-projekt) |
|---|---|
| Állandó tények (setupok, szabályok, adatforrások, infrastruktúra) | `btc-signal-engine/docs/ALLANDO.md` |
| Munkafolyamatok | `btc-signal-engine/docs/munkafolyamatok/` |
| Kommunikációs szabályok | `btc-signal-engine/docs/KOMMUNIKACIO.md` |
| Tapasztalatok (bizonyított / feltételezés / sikertelen / tesztelendő / saját hibák) | `btc-signal-engine/docs/TAPASZTALATOK.md` |
| Részletes mérési napló + trade-napló + aktuális állapot | `btc-signal-engine/STATE.md` |
| Profiktól tanult gondolkodás (forrás + mérési eredmény) | `btc-signal-engine/PLAYBOOK.md` |
| Vásárlói kutatás (a jelzések mint termék) | **még nincs**: a felhasználótól hiányzik a cél, a célcsoport és az ár |

## 5. Folyamatos fejlődés

- Új, igazolt tapasztalatnál: fogalmazd meg a tanulságot, sorold be (bizonyított / feltételezés / sikertelen / tesztelendő), és **írd be a megfelelő dokumentumba még ugyanabban a munkamenetben.**
- **Tartósan mentett = commitolva ÉS pusholva a branchre.** Amíg ez nem történt meg, ne mondd, hogy elmentetted. A konténer ideiglenes, a scratchpad elveszhet.
- Egy Claude.ai-projekt beállításait vagy a felhasználó más eszközeit innen nem tudom módosítani. Ha ilyesmi kell, mondd meg pontosan, mit kell bemásolnia.

## 6. Hatékonyság

- Ne kérdezz feleslegesen. Ha az alapértelmezés egyértelmű, csináld, és mondd meg, mit választottál.
- Ne adj általános, semmitmondó választ: szám, szint, idő, forrás.
- Cél: egyre kevesebb kézi irányítással egyre jobb munka. Az ismétlődő lépés legyen script vagy munkafolyamat, ne emlékezet.

## 7. Git és biztonság (minden projektre)

- Munka-branch: `claude/blissful-meitner-1u3fp`. Commit: `git -c commit.gpgsign=false commit`. Push előtt: `git fetch -q origin claude/blissful-meitner-1u3fp && git merge --no-edit -q FETCH_HEAD` (a naplózó session is pushol). Push: `git push -q -u origin claude/blissful-meitner-1u3fp`. PR csak kérésre.
- Commit-üzenetbe és a repóba nem kerül modell-azonosító.
- **Titok (token, jelszó) soha nem kerül a repóba, a chatbe vagy egy kimenetbe.** A felhasználó e-mail-címe nem mehet külső szolgáltatásnak. Bejelentkezést igénylő szolgáltatásba (pl. FlowX-fiók) nem lépünk be, és jelszót nem kérünk.
