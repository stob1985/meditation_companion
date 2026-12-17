# WF8 – Mentés és átadás (munkamenet vége, nagy lépés után, kontextus-tömörítés előtt)

**Cél:** a következő munkamenet (vagy egy tömörítés után én) mindent megtaláljon a repóban, semmi ne vesszen el.

**Bemenet:** a munkamenet változásai (`git status`, `git diff --stat`), futó háttérfolyamatok.

**Eszközök:** git, STATE.md, TAPASZTALATOK.md.

**Kimenet:** egy sor a felhasználónak: mi lett mentve (commit), és mi maradt nyitva.

## Lépések
1. STATE.md **0. pont (AKTUÁLIS)** frissítése: dátum és idő, ár, regime-sáv, a felhasználó pozíciója, élő triggerek, futó figyelők, nyitott döntések.
2. Új tanulság → TAPASZTALATOK.md; új mérés → STATE.md 1. pont; trade → STATE.md 3. pont.
3. Hasznos scratchpad-script → `tools/` vagy a backteszt mellé (a scratchpad elveszhet).
4. `git status` → minden szándékos változás commitolva; fetch + merge; push; `git log origin/... -1` ellenőrzés.
5. A felhasználónak csak akkor mondd, hogy „elmentve”, ha a push sikerült.

## Kötelező szabályok
- A push előtt fetch + merge (a naplózó session is pushol).
- A commit-üzenetben nincs modell-azonosító, a repóban nincs titok.

## Tiltott
- „Elmentettem”, mielőtt a push sikerült.
- Fontos fájl a scratchpadben hagyva.
- `git push --force` a közös branchre.

## Ellenőrzőlista
- [ ] STATE.md 0. pont naprakész.
- [ ] Nincs commitolatlan, fontos fájl.
- [ ] Push sikeres.
