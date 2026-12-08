# TODO – Café Csiga dashboard v13.1: desktop layout

> Élő lépésnapló. Ha a token elfogy, innen folytasd: a **0. pont kész**, az 1–6. hátra van.
> Frissítve: 2026-12-08 21:30 CET · branch: `desktop-layout` · kiindulás: v13.0

## Állapot / fontos azonosítók

- Repo: `/home/summer/Documents/csiga-dashboard`
- Branch: `desktop-layout`; első commit (változás előtti állapot): `77416362a10e14299559c6396ccfbc3f2da7a337b32b6b674708f5c66d9b2a27`
- Kiindulás (`main`): `3d3e5c655ddc6fbf913542e8976bbe3ac851542f175e76d097f0ceeec0a7d999`
- Archívum: `archive/dashboard-v13.0-20261208-2129/` + `archive/dashboard-v13.0-20261208-2129.tar.gz` (7,0 MB)
- Visszaállítási leírás: `archive/dashboard-v13.0-20261208-2129/ROLLBACK.md`
- CSS-feltérképezés: `archive/dashboard-v13.0-20261208-2129/SOURCE.md`
- A v13.0 `web/index.html` SHA-256: `88729ec75986beb9789eb83a0a8a60d8cc79f422e9d5cb4eda7d71d496d5d081`
- Archiváláskor 3 nem commitelt javítás volt (Összevetés-szín, KPI `vcls`, harness-teszt, CHANGES.md-sor) – ezek megőrizve az első commitban, ne veszítsd el őket.
- A `herdr-pkg/` külön git-repo, nem érintsd.
- A `VERSION` fájl `v11.2`, a `generator/config.py` `v11.3` – ezek **adatverziók**, nem a dashboardé. A feladat csak a HTML fejlécét és láblécét kérte v13.1-re, ezért ezeket nem módosítottuk.

## 0. Előkészítés — KÉSZ ✅

- [x] Teljes forrás archiválva (71 fájl, SQLite backup API-val készült konziszens `csiga.db`), `checksums.sha256` ellenőrizve.
- [x] `.tar.gz` létrehozva és listázva (92 bejegyzés).
- [x] `desktop-layout` branch létrehozva, első commit = változtatás előtti állapot.
- [x] Verzió v13.0 → v13.1: `web/index.html` CSS-fejléce (11. sor) **és** lábléc.
  - Döntés: a lábléc régen `m.version`-t írt ki (az adatmanifestból, jelenleg `v11.3`). Bevezettük a `DASH_VERSION='v13.1'` konstanst a `<script>` elején, és azt használja a `chrome()`; a generátor/adatManifest változatlan maradt. Ha a megrendelő mást akar (pl. generátor VERSION-emelés + manifest-regenerálás), kérdezz vissza, ne találgass.
  - A `VERSION` és `generator/config.py:VERSION` változatlan (adatverzió).

## 1. Töréspontok — hátra ⬜

- [ ] Mobil: ≤760 px **érintetlen marad**. Tablet: 761–1023. Desktop: ≥1024. Nagy: ≥1440.
- [ ] Minden új szabály `@media (min-width: …)` blokkban legyen. A meglévő mobilszabályokat (`max-width:640/760`) ne módosítsd.
- [ ] Ügyelj a meglévő `@media(min-width:1024px)` blokkra (kb. 390–402. sor): most `max-width:none; margin-left:240px` – ezt kell konténeresíteni (l. lent).

## 2. Elrendezés — hátra ⬜

- [ ] Konténer desktopon `max-width:1600px; margin:0 auto; padding:24–32px`; ne `max-width:none`.
- [ ] KPI-k: 4 egy sorban ≥1024, 2×2 tableten (761–1023); összefoglaló (`.summary-line`) fölött, nagyobb betűvel.
- [ ] Grafikonok: CSS grid 2 oszlop ≥1024, 3 oszlop ≥1600 (csak kis blokkoknál); széles ábrák (hőtérkép, idősor, menümátrix, vízesés) `grid-column:1/-1`.
- [ ] Navigáció: fix oldalsáv desktopon (már van), alsó sáv CSAK ≤760 px-en (már úgy van – ellenőrizd, ne törd el).
- [ ] Szűrősáv: egy sor, `flex-wrap:nowrap`, a „Több” kinyitva is elfér; sticky, nem takar tartalmat.
- [ ] Készlet: asztali táblázat (név, készlet, minimum, állapot, napi fogyás, teendő), rendezhető oszlopokkal; mobilon marad a `.st-list` listanézet.
- [ ] Felszolgálói nézet: táblázat + ábrák két oszlopban.
- [ ] Alapból nyitva desktopon: Bevétel-idősor, Forgalmi csúcsidők, Top/leggyengébb termékek; „Részletek” blokkok zárva maradnak. (A `[data-collapsed]` attribútumot a JS `bindColl()` kezeli – nézd meg a `data-collapsed` és `data-keep-open` logikát, mielőtt módosítod.)

## 3. Grafikonok és szövegek — hátra ⬜

- [ ] Canvas/SVG igazodjon a konténerhez: `ResizeObserver` + újrarajzolás (van globális `window.resize → redraw`, de nem minden ábra; ellenőrizd F1–F4, hőtérkép, menümátrix, vízesés).
- [ ] Magasság: 320–420 px; hőtérkép és menümátrix 480 px+. Nincs levágás, nincs vízszintes görgetés desktopon.
- [ ] Betű: törzs 15–16 px, cím/KPI nagyobb, KPI-érték ≥32 px (jelenleg `clamp(22px,2.6vw,32px)`).
- [ ] `.expl`, `.fig-ex` stb.: `max-width:75ch`.
- [ ] Hover tooltip desktopon kattintás nélkül (`hook()` már használ `pointermove` + `pointerdown` – desktopon a `pointermove` elég, mobilon marad az érintés).
- [ ] 3D hőtérkép marad desktop alapnézet, „2D” gomb jól látható.

## 4. Átnézendő — hátra ⬜

- [ ] Nincs >100 px üres sáv blokkok között; fix magasságok és `100vw`-k desktopon tiltva.
- [ ] Footer / „Utolsó frissítés” (`#upd`) desktopon a fejlécben vagy lábléc-sávban legyen, ne külön sorban (a `#upd` már a fejlécben van).

## 5. Tesztelés — hátra ⬜

- [ ] Szélességek: 375, 768, 1024, 1280, 1440, 1920, 2560 px.
- [ ] Böngészők: Chrome + Firefox desktop, iPhone Safari + Android Chrome mobil.
- [ ] Ellenőrzések: nincs horizontális scroll, nincs levágott ábra/átfedés, hőtérkép + menümátrix teljes szélesség, nav nem takar tartalmat.
- [ ] Képernyőképek minden töréspontról → `archive/screenshots/v13.1/` (mappa még nem létezik).
- [ ] Környezeti megjegyzés: a `command -v chromium/firefox` jelenleg **nem talál** böngészőt. Először nézd meg, van-e telepített `playwright`/`puppeteer` vagy használható headless browser; ha nincs, jelezd a felhasználónál, és ne találj ki képeket.

## 6. Átadás — hátra ⬜

- [ ] `CHANGES.md`: mi változott, melyik fájl/szabály, miért (a meglévő v13.0-s szakaszhoz hozz v13.1 szakaszt – ne töröld a régit).
- [ ] `archive/dashboard-v13.0-20261208-2129/ROLLBACK.md` frissítése a tényleges változtatásokkal; ha kell, root szintű `ROLLBACK.md` is.
- [ ] Újrafuttatás: `node tests/dashboard_harness.js`, `python3 -m unittest discover -s tests`.
- [ ] Commit a `desktop-layout` branchre (külön commitok érdemesek: CSS / JS / docs).

## Hasznos parancsok

```bash
cd /home/summer/Documents/csiga-dashboard
git status --short --branch
node tests/dashboard_harness.js
python3 -m unittest discover -s tests
python3 -m generator.serve          # http://localhost:8000
grep -n '@media\|\.grid\|max-width\|100vw' web/index.html
```

## ismert teszteltérések (a munka előtt is fennálltak)

- `test_all_blocks_collapsible`: elavult bloksszámot vár (18 vs. 21).
- `tests/dashboard_harness.js`: egy ABC-százalék-teszt élő adatokhoz kötött.

## Döntések, amiket ne változtass kérdés nélkül

- A mobil CSS-t nem érintjük; ha valamit közös szabállyal kellene javítani, azt `@media (min-width:761px)`-be tedd.
- A v13.0 archívum és az első commit érintetlen marad – visszaállítás mindig onnan.
