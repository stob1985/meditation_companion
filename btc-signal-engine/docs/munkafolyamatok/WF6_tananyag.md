# WF6 – Új tananyag feldolgozása (stream-átirat, videó, poszt)

**Cél:** a profi gondolkodást átvenni, de csak azt beépíteni, ami méréssel igazolható.

**Bemenet:** átirat / szöveg / kép a felhasználótól (forrás és dátum).

**Eszközök:** PLAYBOOK.md, TAPASZTALATOK.md, STATE.md 1. pont; méréshez WF4.

**Kimenet:** táblázat „állítás → mérve? → eredmény / teendő” + a frissített dokumentumok listája.

## Lépések
1. Olvasd végig a teljes anyagot. Ha nem érhető el (pl. a YouTube a felhőből blokkolja a feliratot), mondd ki, és kérd a szöveget.
2. Bontsd állításokra: szint / szabály / gondolkodásmód / piaci vélemény.
3. Minden állításnál: már mértük? (TAPASZTALATOK.md, STATE.md 1. pont) → ha igen, az eredményt írd mellé.
4. Ha mérhető és még nem mértük → TAPASZTALATOK D) (tesztelendő), vagy azonnal WF4, ha egyszerű.
4b. **Minden új elem új sor a `docs/CHENTO_FLOWX.md`-ben** (# / állítás / hol látjuk / státusz). Ha új FlowX-funkciót említ: `python3 tools/flowx_discover.py --force`, és nézd meg, elérhető-e nyilvánosan.
5. Gondolkodásmód (kockázat, pszichológia) → PLAYBOOK.md 1. pont, ha összhangban van a szabályokkal.
6. Az aznapi konkrét szintjei: csak info, dátummal.
7. Válasz: táblázat „állítás → mérve? → eredmény / teendő”.

## Tiltott
- Egy profi állítását szabályként beépíteni mérés nélkül.
- Elhallgatni, ha a mérésünk ellentmond neki (pl. NY-nyitás fade: nincs él).

## Ellenőrzőlista
- [ ] Minden állítás besorolva (mérve+él / mérve, nincs él / tesztelendő / nem mérhető).
- [ ] CHENTO_FLOWX.md + PLAYBOOK.md + TAPASZTALATOK.md frissítve, push megvolt.
- [ ] Ami azonnal mérhető (pl. időzítési állítás), az még ebben a munkamenetben le van mérve (WF4).
