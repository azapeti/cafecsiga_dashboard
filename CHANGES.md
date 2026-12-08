# Változásnapló – Café Csiga dashboard, mobil-első átalakítás

Dátum: 2026-12-07 · Branch: `mobile-redesign` · Érintett fájl: `web/index.html` (egyetlen statikus dashboard-fájl)

A dashboard továbbra is független a Csiga PWA-tól; a PWA-ban semmi nem változott. Nincs build lépés és nincs új függőség: továbbra is egyetlen HTML-fájl, a WebGL hőtérkép és minden ábra saját, függőség nélküli kód.

## Mi változott és miért

| Terület | Változás | Fájl |
|---|---|---|
| Főoldal | 4 kártya: bevétel, Összevetés (az előző, azonos hosszú időszakkal, % + nyíl), Legjobb termék, Készlet-riasztások száma. Felette egymondatos automatikus összefoglaló. | `web/index.html` |
| Időszűrő | Gombok: Ma / Hét / Hónap / 90 nap / 12 hó. A kártyák felirata és összege is az időszakhoz igazodik (Mai / Heti / Havi / 90 napi / 12 havi bevétel), az összefoglaló mondat is az időszakról szól. Az egyéni dátum, bontás és CSV a „Több” gomb mögött. | `web/index.html` |
| Frissítés | A fejlécben „Utolsó frissítés: HH:MM”. | `web/index.html` |
| Navigáció | Alsó sáv 3 füllel: Forgalom, Készlet, Elemzések. A hamburger menü, a „Mind csukva” gomb és a G01–G03 kódnevek törölve. | `web/index.html` |
| Alapnézet | A legtöbb ábra alapból összecsukva; az Elemzések fülön csak 3 kártya látszik, a többi a „Részletek – további elemzések” alatt. | `web/index.html` |
| Szövegek | Kódnevek (K1, K2, P1, P2, W1, W2, S1, S2, I1, I2) törölve; a zsargon (volumenhatás, kereszt-tag, kumulált, medián) helyett közérthető magyar címke. Példák: „Számlaérték és napi bevétel eloszlása”, „Forgalmi csúcsidők”, „Termékek: népszerűség és ár”, „Bevételváltozás okai”, „Termékek bevétel szerinti osztályai”. | `web/index.html` |
| Grafikonok | Alapértelmezett 2D/oszlop/vonal; a hőtérképnél a fejlesztői paletta-, magasság- és izometria-vezérlők eltávolítva az éles felületről, a 3D domborzat desktopon alapnézet (mobilon 2D). Értékek közvetlenül a sávok/pontok fölött, hosszú adatsornál vízszintes görgetés. 14 px-es minimum betű és 44×44 px érintési célok mobilon. | `web/index.html` |
| Készlet | A táblázat helyett kártyás lista: név, készlet, minimum, állapotcímke (piros RENDELNI KELL, sárga ELFOGYOTT, zöld OK, kék RENDELVE). „Csak kritikus” kapcsoló, nagy „Rendelve” gomb (érintéssel jelölhető, `localStorage`-ban marad). | `web/index.html` |
| Felszolgálói nézet | Külön fül, a fejléc „Felszolgálói teljesítmény” gombjával nyitható; a főoldalon és az alapnézetben nem jelenik meg. A felszolgálónkénti kosárérték-ábra és a „Pincér-összevetés” táblázat is itt van. **PIN/jelszó nincs** (a tulajdonos kérésére kihagyva). | `web/index.html` |
| Betöltés / hiba | Gyorsítótáras első festés; ha az adat nem tölthető be, látható hibaüzenet és „Újrapróbálás” gomb. | `web/index.html` |
| Export | CSV-letöltés az aktuális szűrésre (a „Több” alatt). PDF-export nem készült el (a feladat második fázisa, opcionális). | `web/index.html` |
| Tesztek | A Python-tesztek és a node-os harness az új mobil-első elvárásokhoz igazítva; a kivett vezérlőkre (paletta, magasság, PIN) negatív, a visszahozott 3D-re és pincér-táblára pozitív ellenőrzés. | `tests/test_all.py`, `tests/dashboard_harness.js` |
| Dokumentáció | Ez a fájl, deploy-lépések és teszt-checklist a `docs/deploy.md`-ben. | `CHANGES.md`, `docs/deploy.md` |

## Utólagos javítás (időszakváltás)

- A 90 nap és a 12 hó gombként, közvetlenül a Ma / Hét / Hónap mellett érhető el; a korábbi legördülő (`#moreRange`) megszűnt.
- A főoldali kártyák korábban mindig a mai napot mutatták, ezért a szűrőváltás nem látszott. Most a bevétel-kártya és az összehasonlítás a kiválasztott időszakra számol (az előző, azonos hosszú időszakhoz képest), a Legjobb termék is az időszakból jön, az összefoglaló mondat pedig az időszakot nevezi meg (pl. „Az elmúlt 7 napban 12,3%-kal több a bevétel, mint az előző 7 napban.”).
- Mobilon a gombok saját, teljes szélességű sorba kerültek (40 px magas érintési cél), így görgetés nélkül látszanak.

## Utólagos javítás (pincérek + 3D domborzat)

- A mobil-átalakításnál kikerült **Pincér-összevetés** táblázat visszakerült: a felszolgálói nézetben, a kosárérték-ábra fölött látható (név, szerep, bevétel, fizetésszám, kosárérték, tétel/fizetés; bevétel szerint csökkenő sorrendben, a kiválasztott időszakra szűrve). A `waiters()` újra lefut a felszolgálói fül megnyitásakor és az időszakváltáskor.
- Az **Összevetés** kártyán a nagy százalékérték kap színt: növekedésnél zöld (▲ +x%), csökkenésnél piros (▼ −x%); a leírás sor már nem színezett.
- A hőtérkép **3D domborzat** nézete visszakerült a nézetválasztóba. Desktopon ez az alapnézet, mobilon a 2D marad; a „Sima 2D” és a „Cellás” továbbra is választható. A régi, csak 2D/cellás felületről mentett beállítást egyszeri átállás semlegesíti, hogy desktopon a 3D jelenjen meg.

## Fontos döntések

- **Nincs bejelentkezés.** A statikus tárhelyen a kliensoldali PIN csak látszatvédelmet ad, ezért a kérésre teljesen kimaradt. A felszolgálói adatok külön fülön vannak, de a `data/*.json` továbbra is letölthető a tárhelyről – valódi védelemhez szerveroldali auth kellene.
- **Nincs új függőség.** A meglévő, függőség nélküli rajzoló kódra épül minden; a Google Fonts maradt az egyetlen külső hivatkozás.
- **A régi „Mi lenne, ha:” csúszka** „Készletküszöb beállítása” néven, összecsukva maradt meg (meglévő funkció).

## Ellenőrzés

- `python3 -m unittest discover -s tests` → 26 teszt OK.
- `node tests/dashboard_harness.js` → minden ellenőrzés rendben.
- `node --check` a beágyazott szkriptre → szintaktikailag tiszta.
- Helyi kiszolgálás: `python3 -m generator.serve` → `GET /` 200.

Nem volt böngészős/telefonos vizuális ellenőrzés (a környezetben nincs Chrome); a 375/414 px-es nézetet a felhasználónak érdemes ránézésre ellenőriznie a lenti checklist szerint.
