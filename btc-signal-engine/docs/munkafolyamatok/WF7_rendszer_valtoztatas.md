# WF7 – Rendszer-változtatás (watch.py, setup, szint, routine, hibajavítás)

**Cél:** úgy módosítani, hogy semmi ne törjön el, és a routine a következő órában már az új verziót futtassa.

**Bemenet:** a WF4 mérés eredménye vagy a hiba leírása (mi történt, mikor, visszajátszás).

**Eszközök:** `watch.py`, `watch_levels.yaml`, `watch_selftest.py`, `WATCH_NOW`, git.

**Kimenet:** commit-hash + egy mondat: mi változott, miért, és mit mutat a selftest.

## Lépések
1. Ok és mérés: miért változtatunk (WF4 eredmény vagy hiba). Írd le.
2. Módosítás a lehető legkisebb körben (`watch.py`, `watch_levels.yaml`).
3. `python3 watch_selftest.py` → minden sor OK. Ha egy régi eset megváltozik, az szándékos? (pl. dec. 17.: a dec. 16-i S5 visszajátszva „NEM tökéletes” → szándékos.)
4. Visszajátszás azokra az órákra, amelyeket a változás érint (`WATCH_NOW`).
5. Ha a változás hibára válasz: adj hozzá egy selftest-esetet.
6. `docs/ALLANDO.md` (ha setup, végpont vagy infrastruktúra változott) + STATE.md (dátum, mit és miért) + TAPASZTALATOK.md.
7. Commit (`git -c commit.gpgsign=false`), fetch + merge, push. Ellenőrizd: `git log origin/claude/blissful-meitner-1u3fp -1`.

## Kötelező szabályok
- Egy változás = egy ok = egy commit, érthető magyar üzenettel.
- A selftest mindig a push ELŐTT fut, és minden sora OK.
- A szintek az OKX perp árán vannak.

## Tiltott
- Push selftest nélkül. Kézi futás `--no-notify` nélkül.
- Titok a kódban vagy a commitban. A routine promptjának módosítása innen (nem engedélyezett, a routine saját sessionjében kell).

## Ellenőrzőlista
- [ ] Selftest OK, visszajátszás rendben.
- [ ] Dokumentumok frissítve (ALLANDO / STATE / TAPASZTALATOK).
- [ ] A push sikeres, és az origin legfrissebb commitja az enyém (vagy a merge).
