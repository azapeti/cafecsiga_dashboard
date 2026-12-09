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

## v13.1 – asztali / nagy kijelzős elrendezés (2026-12-08, branch `desktop-layout`)

Cél: a ≥1024 px-es nézet ne „felnagyított telefon” legyen. A mobil (≤760 px) CSS-t nem érintettük: minden új szabály `@media (min-width:761px)`, `(min-width:1024px)` vagy `(min-width:1600px)` blokkban van, és a szabályok a stíluslap **végén** vannak, így felülírják a korábbi alapértelmezéseket.

| Terület | Változás (fájl / szabály) | Miért |
|---|---|---|
| Verzió | `web/index.html`: CSS-fejléc `v13.1`; új `DASH_VERSION='v13.1'` konstans, amit a `chrome()` a láblécbe ír a `m.version` (adatverzió, `v11.3`) helyett | A kért verziószám megjelenjen a láblécben is anélkül, hogy az adatgenerátor verzióját és a manifestet megváltoztatnánk. |
| Konténer | `@media (min-width:1024px)`: `header, main, .filterbar, footer` → `max-width:1600px`, középre igazítva a bal oldalsáv mellett (`margin-left:calc(240px + max(0px,(100vw - 240px - 1600px)/2))`), oldalt 28 px padding; a régi `max-width:none` felülírva | 1440 px felett ne nyúljon szét teljes szélességben; 24–32 px belső margó. |
| Töréspontok | Új `min-width:761px` (tablet), `min-width:1024px` (desktop), `min-width:1600px` (nagy kijelző) szabályok | A mobilszabályok érintetlenek maradnak; a táblázat/grid csak a megfelelő szélességtől él. |
| KPI-k | `#kpis, #stKpis` → `repeat(2,…)` tableten, `repeat(4,…)` desktopon; `.kpi .v` 34 px (1600 px felett 38 px); `.summary-line` 17 px, `max-width:75ch` | Négy kártya egy sorban, nagyobb számok, olvasható összefoglaló. |
| Grafikon-rács | `#tab-sales, #tab-research, #tab-stock, #tab-staff` → CSS grid 2 oszlop ≥1024 px-en, 3 oszlop ≥1600 px-en; a széles blokkok (idősor, hőtérkép, kosár, ABC, vízesés, menümátrix, részletek, készlet) `grid-column:1/-1`; `#salesMore` 1600 px felett 3 oszlopos | A kis blokkok egymás mellé kerülnek, a széles ábrák teljes szélességet kapnak; nincs >100 px üres sáv (közös `gap:16px`, kártya-margin 0). |
| Felszolgálói nézet | `#tab-staff`: összefoglaló és teljesítmény teljes sor, „Pincér-összevetés” és „Napi kosárérték” két oszlop | Táblázat és ábrák egymás mellett. |
| Navigáció | A meglévő fix bal oldalsáv (≥1024 px) marad; az alsó tabbar továbbra is csak `@media(max-width:760px)`-ben él | Nem takarja a tartalmat, mobilon változatlan. |
| Szűrősáv | Desktopon `.filterbar .bar{flex-wrap:nowrap}`, `#filterToggle{display:none}`, `.filter-extra` inline flex; 1024–1279 px között a bontás és a CSV rejtve | Egy sor, „Több” kinyitva is elfér; 1024 px-en a 208 px oldalsáv miatt kevesebb a hely. |
| Készlet | `renderStock()` desktopon `<table class="st-table">`-t renderel (név, készlet, minimum, állapot, napi fogyás, teendő), mobilon változatlan `.st-item` lista; új `th[data-sort]` fejlécek (név/készlet/minimum/állapot/napi fogyás) + `#stSort` új opciói és kattintásos rendezés | Asztali gépen áttekinthető, rendezhető táblázat; mobilon marad az érintésbarát lista. |
| Alapból nyitott blokkok | `DESKTOP_OPEN=new Set(['series','top','heat','bottom','sttable','waiters','swarm'])`, `applyColl()` desktopon ezeket nyitja, ha nincs elmentett felhasználói döntés; `placeFocalBlocks()` a „Leggyengébb 10 termék” blokkot desktopon a Top mellé teszi, mobilon vissza a Részletekbe; töréspontváltáskor mindkettő újra alkalmazódik | A fő blokkok (idősor, csúcsidők, top/leggyengébb termékek, készlet-tábla, pincér-tábla + kosárábrák) látszanak; a „További részletek” gyűjtők zárva maradnak. |
| Ábrák mérete | `prep()` desktopon minimum 320 px magasság (menümátrix `#cvMatrix`: mérve 480 px, ~1070/1470 px szélességben), `.ht-stage canvas` mérve 480–560 px; `.hscroll-cv` desktopon nem görget, `canvas{min-width:0}` | Nincs levágott ábra és nincs vízszintes görgetés asztali gépen. |
| Újrarajzolás | A meglévő `window.resize → redraw` mellé `ResizeObserver` a `<main>`-re (3 px-es változási küszöbbel, 150 ms debounce-szal); töréspontváltáskor `applyColl()` + `redraw()` | A canvas/SVG ábrák követik a konténer szélességét. |
| Szöveg / tooltip | Desktopon törzs 15 px, `.expl` 16 px / `max-width:75ch`, `.fig-ex` 15 px; a hover tooltipot a meglévő `pointermove` kezeli kattintás nélkül; a „Sima 2D” gomb keretet és vastag betűt kap | Olvashatóság és felfedezhetőség; mobilon az érintéses tooltip marad. |
| Lábléc | `footer` desktopon vékony, felső vonallal tagolt sáv, azonos konténer-margóval; „Utolsó frissítés” továbbra is a fejlécben | Ne lógjon külön sorba. |
| Tesztek | `tests/dashboard_harness.js`: 5 új ellenőrzés (verzió, töréspontok/KPI-grid, rendezhető asztali táblázat, desktop alapnyitás, resize/újrarajzolás) | A desktop viselkedés is ellenőrzött marad. |
| Képernyőképek | `archive/screenshots/v13.1/`: 375/768/1024/1280/1440/1920/2560 px + készlet/elemzések/felszolgálói nézetek desktopon, és `layout-checks.json` mérések | Minden töréspont rögzítve Chrome/Chromium headless-szel; a mérések alapján nincs horizontális görgetés, nincs túlcsordulás, a nav nem takar tartalmat. |

Visszaállítás: `archive/dashboard-v13.0-20261208-2129/ROLLBACK.md`. Részletes lépésnapló: `TODO-desktop-layout.md`.

## Fontos döntések

- **Nincs bejelentkezés.** A statikus tárhelyen a kliensoldali PIN csak látszatvédelmet ad, ezért a kérésre teljesen kimaradt. A felszolgálói adatok külön fülön vannak, de a `data/*.json` továbbra is letölthető a tárhelyről – valódi védelemhez szerveroldali auth kellene.
- **Nincs új függőség.** A meglévő, függőség nélküli rajzoló kódra épül minden; a Google Fonts maradt az egyetlen külső hivatkozás.
- **A régi „Mi lenne, ha:” csúszka** „Készletküszöb beállítása” néven, összecsukva maradt meg (meglévő funkció).

## Ellenőrzés

- `python3 -m unittest discover -s tests` → 26 teszt OK (a korábban elavultnak hitt blokkszám-teszt most is rendben).
- `node tests/dashboard_harness.js` → az új v13.1-ellenőrzések rendben; egyetlen HIBA maradt: „ABC kumulált 80,13% / 95,01% (részleges nap nélkül)”. Ez a v13.0 archiválásakor is fennállt, élő adatokhoz kötött, nem a desktop-layout okozta.
- `node --check` a beágyazott szkriptre → szintaktikailag tiszta.
- A `<style>` blokk kapcsos zárójel-egyensúlya: 415/415; 14 `@media` blokk.
- Helyi kiszolgálás: `python3 -m generator.serve 8123` → `GET /` 200, `GET /data/manifest.json` 200.

**Vizuális ellenőrzés (Playwright + Chromium, headless, 2026-12-08):**

- Képek: `archive/screenshots/v13.1/dashboard-{375,768,1024,1280,1440,1920,2560}.png`, kiegészítve `-stock`, `-research`, `-staff` (desktop), `-stock` (375), valamint egy 30 napos `dashboard-1440-heatmap-30d.png`; mérések: `layout-checks.json`.
- Minden szélességen: `scrollWidth == clientWidth` (nincs horizontális görgetés), `overflowCount = 0`, nincs JS-hiba.
- KPI-oszlopok: 1 (375), 2 (768), 4 (1024+); KPI-érték 24 px mobilon, 34 px 1024–1440, 38 px 1600+; a fül-rács 2 oszlop 1024–1440, 3 oszlop 1920+.
- Hőtérkép vászonmagasság: 480 (1024/1280), 490 (1440), 560 (1920/2560); 30 napos tartományban a 3D domborzat ténylegesen megjelenik (`data-view="3d"`, WebGL-hiba nélkül).
- Menümátrix: 480 px magas, 1070 px (1440) / 1470 px (1920) széles, teljes konténer-szélességben.
- A mobilos `navOverlapMain=true` a fix alsó sáv miatt várható; a lábléc `padding-bottom:84px`-el és az alsó sáv nem takarja el a tartalmat.
- Chrome/Firefox asztali és iPhone Safari/Android Chrome mobil külön kézi ellenőrzése még hátra van (a környezetben csak Chromium érhető el); a mobilos CSS változatlan, így az kockázat minimális.

## v13.1 – „Elemzések” fül kiemelése (2026-12-09, branch `desktop-layout`)

A mobilos alsó sávban és az asztali oldalsávban az **Elemzések** fül kap egy 5 másodpercenként ismétlődő, körbefutó fénycsíkot, hogy észrevehető legyen: kattintható fül. Csak akkor fut, ha az Elemzések fül nincs kiválasztva (`.on`), és `prefers-reduced-motion:reduce` esetén álló körvonalra vált.

| Terület | Változás | Fájl |
|---|---|---|
| CSS | `@property --tabAng` + `nav button[data-tab=research]:not(.on)::after`: conic-gradient gyűrű `mask-composite:exclude`-dal, `tabSweep 5s linear infinite` (0,2 s alatt beúszik, 2,3 s alatt 360°-ot fut, kifakulás közben is tovább mozog, majd 5 s-nél újraindul – nincs megállás a futás közben; v13.1.1 finomítás) | `web/index.html` |
| Hatás | Csak díszítő elem: `pointer-events:none`, a DOM és a JS érintetlen; mobilon és desktopon a gomb saját `border-radius`-ját örökli | `web/index.html` |

Ellenőrzés: `python3 -m unittest discover -s tests` → 26/26 OK; `<style>` kapcsos zárójel-egyensúly 428/428; Chromium headless képernyőképek 300/500/700/1000/1200/1600 ms-nál (mobil 380 px, asztali 1150 px) → a fény végigfut a körvonalon, 1,6 s után eltűnik. Firefox/Safari kézi ellenőrzés nem történt.
