# TODO – Café Csiga dashboard v13.1: desktop layout

> Élő lépésnapló · frissítve: 2026-12-08 22:35 CET · branch: `desktop-layout`
> A 0–6. pont elkészült. Csak a **valódi Firefox / iPhone Safari / Android Chrome kézi ellenőrzése** maradt hátra (a környezetben csak Chromium volt elérhető).

## Állapot / azonosítók

- Repo: `/home/summer/Documents/csiga-dashboard`
- Branch: `desktop-layout`
- Első commit (változtatás előtti állapot): `77416362a10e14299559c6396ccfbc3f2da7a337b32b6b674708f5c66d9b2a27`
- Kiindulás (`main`): `3d3e5c655ddc6fbf913542e8976bbe3ac851542f175e76d097f0ceeec0a7d999`
- Archívum: `archive/dashboard-v13.0-20261208-2129/` + `.tar.gz`
- Visszaállítás: `archive/dashboard-v13.0-20261208-2129/ROLLBACK.md`
- CSS-feltérképezés: `archive/dashboard-v13.0-20261208-2129/SOURCE.md`
- A v13.0 `web/index.html` SHA-256: `88729ec75986beb9789eb83a0a8a60d8cc79f422e9d5cb4eda7d71d496d5d081`
- Archiváláskor 3 nem commitelt javítás volt; ezek az első commitban megőrizve.
- `herdr-pkg/` külön repo: nem érintsd.
- `VERSION` (`v11.2`) és `generator/config.py:VERSION` (`v11.3`) adatverziók, szándékosan változatlanok. A dashboard verziója a HTML `DASH_VERSION` konstansból jön.

## 0. Előkészítés — KÉSZ ✅

- [x] Teljes forrás archiválva (71 fájl, konziszens SQLite backup), `checksums.sha256`, `.tar.gz`.
- [x] `desktop-layout` branch, első commit = változtatás előtti állapot.
- [x] v13.0 → v13.1 a HTML fejlécében és a láblécben (`DASH_VERSION`).

## 1. Töréspontok — KÉSZ ✅

- [x] `min-width:761px` (tablet), `min-width:1024px` (desktop), `min-width:1600px` (nagy kijelző). A mobilszabályok (`max-width:640/760`) érintetlenek.
- [x] Minden új szabály `@media (min-width:…)`-ben, a `<style>` blokk végén (a régi `max-width` szabályok után).
- [x] A régi `@media(min-width:1024px)` `max-width:none` felülírása középre igazított `max-width:1600px` konténerrel.

## 2. Elrendezés — KÉSZ ✅

- [x] Konténer: `max-width:1600px`, középre igazítva az oldalsáv mellett, `padding:28px`.
- [x] KPI: 2×2 tableten, 4 egy sorban desktopon; `.summary-line` 17 px, 75ch.
- [x] `#tab-sales/#tab-research/#tab-stock/#tab-staff` grid 2 oszlop ≥1024, 3 oszlop ≥1600; széles blokkok `grid-column:1/-1`; `#salesMore` 1600+ -on 3 oszlop.
- [x] Oldalsáv ≥1024, alsó tabbar csak ≤760 (változatlan).
- [x] Szűrősáv egy sor, `flex-wrap:nowrap`; 1024–1279 között a ritkább bontás/CSV rejtve, 1280+ minden látszik.
- [x] Készlet: desktop `<table class="st-table">` (név/készlet/minimum/állapot/napi fogyás/teendő), 5 rendezhető `th[data-sort]`, `#stSort` kibővítve; mobilon `.st-item` lista változatlan.
- [x] Felszolgálói nézet: waiters + swarm két oszlopban, upsell teljes sor.
- [x] `DESKTOP_OPEN=new Set(['series','top','heat','bottom','sttable','waiters','swarm'])` + `applyColl()`: ezek desktopon alapból nyitva, ha nincs mentett felhasználói döntés; „További részletek” gyűjtők zárva maradnak.
- [x] `placeFocalBlocks()`: a „Leggyengébb 10 termék” a Top testvére desktopon (2 oszlop), mobilon visszakerül a Részletekbe. 1600+ -on a gyengébb listája 2 oszlopot ölel fel; a felszolgálói kosárábrák szintén 2 oszlopot (1+2 a 3-ból).

## 3. Grafikonok és szövegek — KÉSZ ✅

- [x] `prep()` desktopon min 320 px, `#cvMatrix` 480 px; hőtérkép `.ht-stage canvas` 480–560 px.
- [x] `window.resize → redraw` + `ResizeObserver(<main>)`, töréspontváltásra `applyColl()` + `redraw()`.
- [x] Törzs 15 px, `.expl` 16 px / 75ch, `.fig-ex` 15 px, `.kpi .v` 34/38 px.
- [x] Hover tooltip a meglévő `pointermove`-vel (kattintás nélkül), mobilon érintés marad; 3D alapnézet megmaradt, „Sima 2D” gomb kiemelve.

## 4. Átnézendő — KÉSZ ✅

- [x] Grid `gap:16px`, kártya-margin 0 a rácsokban; nincs >100 px üres sáv.
- [x] `100vw` csak a `margin-left:calc(...)` képletben szerepel (nemelem szélesség); `.hscroll-cv` desktopon `overflow:visible`.
- [x] `#upd` a fejlécben; footer vékony sáv.

## 5. Tesztelés — KÉSZ ✅ (Chromium; valódi Firefox/mobil eszköz még kézi)

- [x] `python3 -m unittest discover -s tests` → 26/26 OK.
- [x] `node tests/dashboard_harness.js` → 5 új v13.1-check OK; 1 ismert HIBA maradt: „ABC kumulált 80,13% / 95,01%”, v13.0 előtt is fennállt (élő adathoz kötött).
- [x] `node --check` a beágyazott JS-re → OK; CSS zárójel-egyensúly 415/415.
- [x] **Képernyőképek 375 / 768 / 1024 / 1280 / 1440 / 1920 / 2560 px** → `archive/screenshots/v13.1/` (a felhasználó telepítette a Playwright-ot: `/tmp/opencode/pwvenv/bin/python`). Van még `-stock`, `-research`, `-staff` desktopon, `-stock` mobilon, és egy 30 napos hőtérképes kép; mérések: `layout-checks.json`.
- [x] Playwright/Chromiumvizsgálat: minden szélességen `scrollWidth==clientWidth`, 0 túlcsorduló elem, 0 JS-hiba; nav nem takar tartalmat (a 375-ös `navOverlapMain` a fix alsó sáv miatt várható; a footer `padding-bottom:84px`).
- [x] Hőtérkép 480/490/560 px (30 napos nézetben 3D WebGL-vel renderel), menümátrix 480 px / teljes szélesség.
- [ ] Valódi Firefox desktop, iPhone Safari és Android Chrome mobil ellenőrzése – ehhez külön eszköz kell; a mobil CSS változatlan.

## 6. Átadás — KÉSZ ✅ (képek nélkül)

- [x] `CHANGES.md`: v13.1 szakasz, fájl/szabály/miért táblázat.
- [x] `archive/dashboard-v13.0-20261208-2129/ROLLBACK.md`: v13.0 visszaállítás + a ténylegesen megváltozott fájlok.
- [x] Commitok a `desktop-layout` branch-en: `7741636` (archív állapot) → `93accec` (verzió + lépésnapló) → `02e4155` (1–6. pont) → `4a46104` (TODO). A képek utáni utolsó javítások (fő blokkok nyitása, `placeFocalBlocks`, dokumentáció) még commitolandók.
- [x] Az archívum `checksums.sha256` és `.tar.gz` frissítve a módosított `ROLLBACK.md` miatt; `sha256sum -c` minden fájlra OK. A `screenshots/` kívül esik az archívum `source/`-án, de a `.tar.gz`-be bekerül.

## Figyelembe veendő döntések

- A mobil CSS-t nem érintjük; közös javítás csak `min-width:761px` alá.
- A v13.0 archívum és az első commit érintetlen marad.
- A lábléc a `DASH_VERSION`-t mutatja, nem az adatmanifest `v11.3`-as verzióját; ha a megrendelő mást kér, kérdés nélkül ne változtass.
