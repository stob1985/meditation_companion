# WF5 – Trade után (lezárt pozíció, stop, „ki ütötte a stopot?”)

**Cél:** tárgyilagosan megállapítani, mi történt, a szabály szerint volt-e, és van-e mérhető tanulság. Nem mentegetőzés, nem hibáztatás.

**Bemenet:** a felhasználó adatai (belépő, kiszállás, méret, tőkeáttétel); ami hiányzik, „nem közölt”.

**Eszközök:** `WATCH_NOW` + `WATCH_UNTIL` visszajátszás, OKX 1H/4H gyertyák, FlowX likvidációk.

**Kimenet:** TEENDŐ-sor → tények táblázatban → szabálykövetés → tanulság (bizonyított / feltételezés) → mi változik (ha változik).

## Lépések
1. Tények: belépő, kiszállás, idő, R; melyik jelre (visszajátszás: `WATCH_NOW`); a jel szerinti belépő, stop és határ.
2. Szabálykövetés: a jelre, határon belül, fix stoppal, a megengedett tőkeáttétellel történt?
3. Ha a jel volt rossz: mi a minta? Egy validált setup is veszít (a várható érték számít). Csak akkor változtatunk, ha egy **finomabb mérés** megmutatja, hogy az eset egy gyenge alcsoportba esett (pl. dec. 16.: S5 a 0–5%-os sávban). Ez WF4.
4. Ha az én hibám volt (rossz szám, kimaradt adat, nem jött jel): mondd ki, javítsd ki (WF7), és írd be a TAPASZTALATOK E) pontba.
5. Trade-napló (STATE.md 3. pont) + tanulság (TAPASZTALATOK F) pont) → commit + push.

## Tiltott
- Egyetlen vesztes trade miatt egy validált szabályt módosítani mérés nélkül.
- A felhasználó által közölt számok kiegészítése feltételezéssel (ha nem közölte a kiszállást: „nem közölt”).

## Ellenőrzőlista
- [ ] A tények visszajátszással ellenőrizve.
- [ ] Szabálykövetés: igen/nem, pontonként.
- [ ] Ha változtattunk: van mögötte mérés (n, R).
- [ ] Napló és tanulság beírva, push megvolt.
