# Diagramkártya 01 · Domborzati hőtérkép (terrain heatmap)

> A hét napja × óra mátrix domborzatként: a magasság és a szín ugyanazt jelenti, az átlagos bevételt egy adott napon és órában. Húzással forgatható, három nézetben (3D domborzat / sima 2D / cellás), szintvonalakkal, paletta- és magasságválasztóval. A Café Csiga dashboard beépített kártyája: egy HTML-fájl, WebGL 1, külső könyvtár nélkül. Ez az md a kártya teljes információs csomagja.
> Készült a Café Csiga dashboardhoz (v10–v11.0) · 2026. 11. 23. · Helye: `web/index.html` (a `Terrain` core és a `terrain()` / `bindHT()` / `heatMatrix()` függvények).

## 1. Mit mutat

- **Példa:** a Café Csiga 12 havi forgalma (szintetikus demó, 2025-11-22 – 2026-11-23). Egy cella = a hét egy napja + egy óra; az érték az adott nap+óra **átlagos bevétele / nap** (Ft/nap): a cellába eső összes fizetés összege osztva a hét azon napjainak számával az időszakban.
- **Tengelyek:** vízszintesen a nap 24 órája (0–23), mélységben a hét napja (hétfő elöl, vasárnap hátul). A 0–8 óra zárva, ott a mátrix értéke 0.
- **Magasság és szín:** ugyanaz az érték; a magasság a domborzat, a szín a paletta. A csúcs a kiválasztott időszak legmagasabb cellája, a jelmagyarázat 0 … csúcs.
- **Amit nem mutat:** darabszámot, kosárértéket, terméket. Arra a többi kártya való. A cella átlag, nem összeg: a hónapok hossza nem torzít.
- **Mért példák a jelenlegi demón:** 12 hónap csúcsa péntek 20:00 (83 784 Ft/nap), a leggyengébb nyitott óra vasárnap 9:00 (2 310 Ft/nap), nyitvatartási átlag 51 398 Ft/nap; 30 napon a csúcs csütörtök 13:00 (100 748 Ft/nap).

### Mikor jó
- Napi/heti ritmus bemutatása egy pillantással: mikor van a két húzó sáv, melyik nap melyik órája gyenge.
- Vezetői riport, műszakbeosztás, akciók időzítése; élő adaton a trend a dátumválasztóval követhető.

### Mikor nem
- Kevés teljes nap (1 hét alatt): nincs értékelhető átlag, a kártya ezt ki is írja.
- Pontos szám kell sok cellára: a 7×24 adattábla (a kártyán belül) vagy export.
- Összehasonlítás két időszak között: két kártya egymás mellett, azonos palettával.

## 2. Hogyan készül (6 lépés)

1. **Adat:** a dashboard betöltött fizetéseiből (`S.pay`) a `[nap, óra]` kulcsú cellákba gyűjtés; a részleges (mai) nap kimarad; naponkénti darabszám (`dc`) a nevező. `values[j][i] = round(összeg / dc[j])`, Ft/nap.
2. **Mező:** a core Catmull–Rom felületet számol a 7×24 rácspontból, az óra-tengely **ciklikus** (`wrap: [false, true]`): 23 óra és 0 óra között nincs leszakadás; a napok nem ciklikusak.
3. **Háló:** felület + talapzat (a perem 0,06 egységgel lejjebb), 6×6 részfelosztás cellánként, gradiens-alapú normálvektor; a talapzat sötétebb.
4. **Szín:** 256×1 paletta-textúra; a fragment shader a magasságot vagy a cellaértéket keveri (`uCell`), szintvonalak `fwidth`-del, cellahatárok a top nézetben, a kijelölt cella fehér kiemelése.
5. **Nézetek:** `3d` (ferde, forgatható) → `2d` (felülnézet, sima felület) → `cells` (felülnézet, cellánként éles szín). Átmenet képkockánkénti közelítéssel (0,06–0,12); `prefers-reduced-motion` esetén azonnali.
6. **Feliratok és interakció:** tengelyfeliratok HTML-elemek, a vetített mátrixszal mozgatva; a 7×24 érték csak felülnézetben, a **mért** cellaszélesség szerint: ≥ 36 px teljes (`83 784`), 23–36 px tömör (`84e` = ezer Ft/nap), 23 px alatt nincs; a 0 értékű (zárt) cellák címkéje mindig rejtve; egérrel húzás = forgatás, mozgatás = legközelebbi cella + tooltip (érték, a csúcs %-a); „Nézet vissza” = alap kamerára állás.

## 3. Adatbemenet

A core bemenete egyetlen objektum; a dashboard ezt a `heatMatrix()`-ből állítja elő.

```json
{
  "unit": "Ft",
  "rows": ["Hétfő","Kedd","Szerda","Csütörtök","Péntek","Szombat","Vasárnap"],
  "rowsShort": ["H","K","Sze","Cs","P","Szo","V"],
  "cols": ["0","1","…","23"],
  "values": [[0,0,0,0,0,0,0,0,0,1200,"…"], "… 7 sor …"],
  "wrap": [false, true]
}
```

`values[j][i]` = a `j`. nap `i`. órájának átlaga (bármilyen egységben, a tooltip a `unit`-ot írja). A `cols` csak a tooltiphez kell; a tengelyfeliratok pozicionálisak (0 / 6 / 12 / 18 / 24), ezért **24 oszlop kötelező**.

```sql
-- SQLite (data/csiga.db): cellánkénti átlag Ft/nap; a legutolsó (részleges) nap kimarad
WITH cellak AS (
  SELECT date(ts) AS nap, CAST(strftime('%H', ts) AS INTEGER) AS ora, SUM(total_huf) AS osszeg
  FROM payments
  WHERE date(ts) < (SELECT date(MAX(ts)) FROM payments)
  GROUP BY 1, 2
)
SELECT
  CASE strftime('%w', nap) WHEN '0' THEN 6 ELSE CAST(strftime('%w', nap) AS INTEGER) - 1 END AS het_napja,
  ora,
  CAST(ROUND(AVG(osszeg)) AS INTEGER) AS ft_nap,
  COUNT(*) AS napok
FROM cellak
GROUP BY 1, 2;
```

A `napok` a nevező: ennyi teljes nap adja az adott nap+óra átlagát (a dashboard ezt `dc[]`-ként számolja).

## 4. Paletták

Alapértelmezés (v11.0): **Pörkölő (téma)** – a `--heat-lo → --heat-mid → --heat-hi` tokenekből, a stage pedig a téma `--panel2 → --panel → --bg` színeit használja. A paletta a domborzatot és a jelmagyarázatot egyszerre váltja; az „Egyéni” három színválasztót ad.

| Paletta | Színek | Mikor |
|---|---|---|
| Pörkölő (téma, alap) | `--heat-lo` `--heat-mid` `--heat-hi` | Pörkölő Lab arculat; a téma váltásakor a paletta is frissül. |
| Nitro mélység | `#21406a` `#007899` `#fcaf17` | Nitro-arculat, sötét színpad. |
| Nitro hő | `#ffffff` `#fcaf17` `#d84b13` | Világos háttérre, 2D nézetbe, riportba. |
| Viridis | `#440154` `#3b528b` `#21918c` `#5ec962` `#fde725` | Semleges, egyenletes világosodás; pontos olvasás. |
| Cividis | `#00224e` `#35456c` `#666970` `#948e77` `#c8b866` `#fee838` | Színtévesztő-barát, ismeretlen közönségnél. |
| Magma | `#000004` `#3b0f70` `#8c2981` `#de4968` `#fe9f6d` `#fcfdbf` | Drámai, sötét háttérre; prezentáció. |
| Terep | `#1b5e20` `#7cb342` `#f4e19c` `#a1662f` `#ffffff` | Klasszikus térkép-hatás (völgy zöld, csúcs havas). |
| Szürke | `#20242c` `#f2f2f2` | Fekete-fehér nyomtatás, hangsúlyos más szín mellett. |
| Egyéni | 3 színválasztó | Ügyfél-arculat, kampányszín. |

## 5. Specifikáció

| Elem | Előírás |
|---|---|
| Technológia | Egy HTML-fájl, WebGL 1, vanilla JS, nincs könyvtár/CDN/font-link. A core a lap egyetlen `<script>` blokkjában, a fő IIFE előtt. |
| Vászon | A stage `position: relative`, `overflow: hidden`, sötét radiális színpad; a canvas CSS-magassága `clamp(320px, 47vw, 560px)`, élesség `min(devicePixelRatio, 2)`. 760 px alatt 2D/cellás nézetben a stage `min-width: 880px`, `height: 400px`, `overflow-x: auto` wrapperben (vízszintesen húzható); 3D-ben marad a teljes szélesség. |
| Tengely | 24 oszlop (0–23), 7 sor; a feliratok 0 / 6 / 12 / 18 / 24 és a napnevek; 560 px alatt rövid napnevek (H, K, Sze, …). |
| Adat | `values[j][i]` = átlag Ft/nap, egészre kerekítve; részleges nap kizárva; 0–8 óra = 0; 0 értékű cella a táblában „–”. |
| Nézetek | `3d` (alap, húzással forgatható, 0,12…π/2 kitérés), `2d` (felülnézet, sima mező), `cells` (felülnézet, cellánkénti szín + rács). Átmenet 0,06–0,12/képkocka; reduced-motion esetén nincs animáció. |
| Feliratok | Értékcímkék csak felülnézetben (`hK < 0,03`), a vetített cellaszélességtől függően: ≥ 36 px teljes (`83 784`), 23–36 px tömör (`84e` = ezer Ft/nap), < 23 px rejtve; 0 értéknél nincs címke; sötét alapon világos, világos alapon sötét szöveg (luminancia < 140) vékony halo-val; a jelmagyarázat tömör módban `e = ezer Ft/nap`-ot ír. |
| Szín | Paletta-textúra 256×1, szintvonalak 10-es közönként (minden 5. erősebb), cellahatárok a top nézetben, kijelölt cella fehér 35% fedéssel. |
| Interakció | Húzás = forgatás (4 px küszöb), mozgatás = legközelebbi cella; tooltip: nap, óra, érték + a csúcs %-a; érintésre is (`touch-action: pan-y` 3D-ben, így a függőleges görgetés megmarad; 2D/cellás nézetben keskeny képernyőn `auto`, hogy a széles stage vízszintesen húzható legyen). |
| Vezérlők | Nézet (3 gomb), Számok, Szintvonal, Magasság 0,3–2,0×, Paletta + Egyéni színek, Nézet vissza. Minden választás `localStorage`-ban marad (`csiga_ht*`). |
| Összecsukás | A kártya `section.card.blk` + `h2 > button.bh[aria-expanded]` + `div.bb`; csukva a fejléc egysoros, számított összefoglalót mutat (csúcs nap+óra és érték); az állapot `csiga_collapse` alatt marad meg; „Mind csukva / kinyitva” gomb; nyomtatásban minden nyitva. |
| Elérhetőség | `role="img"` + magyar `aria-label` a vásznon; a teljes mátrix `<details>` táblában; WebGL hiányában `.nogl` üzenet és a táblázat; fókuszgyűrű a vezérlőkön. |
| Teljesítmény | Egy rAF-ciklus mountonként, `IntersectionObserver`-ral láthatóságkapcsolás; új mount csak adatváltozáskor (dátum, fizetésszám); a régi vászon `WEBGL_lose_context`-tel szabadul fel. |

### API
```js
const t = Terrain.mount(host, data, { palette: 'porkolo', onPalette: (canvas, stops) => {}, onTier: tier => {} });
t.setView('3d' | '2d' | 'cells'); t.setPalette('viridis' | ['#…', '#…', '#…']);
t.setHeight(1.4); t.setIso(true); t.setLabels(true); t.reset();
Terrain.labelText(v, cellPx); // '' = rejtett, pl. 83784 → '83 784' (≥36 px) / '84e' (23–36 px)
```
A `host` tartalmazza a `<canvas>`-t és a `.tip` elemet, legyen `position: relative`; a core a feliratokat (`.lb`, `.lb.val`) is a hostba teszi. Az `onTier('none' | 'short' | 'full')` a címkefokozat váltásakor hívódik (a jelmagyarázat ebből tudja a `84e` magyarázatot). WebGL hiányában `null`-t ad vissza, és `.nogl` üzenetet szúr be.

### Elfogadási ellenőrzőlista
1. 12 hónapon a csúcs péntek 20:00, a leggyengébb nyitott óra vasárnap 9:00; 30 napon a csúcs csütörtök 13:00 (a látható időszak maximuma).
2. A 0–8 óra minden napon 0, a feliratok a 24 oszlopos tengelyen 0 / 6 / 12 / 18 / 24-nél állnak.
3. Nézetváltáskor a felület folyamatosan billen fel, a felülnézet torzításmentes (nincs trapéz), a cellás nézetben a rács és a számok is megjelennek (szűk cellánál tömör `84e` formában).
4. Hoverkor a tooltip a nyers értéket és a csúcs %-át mutatja; a kijelölt cella kiemelkedik.
5. A paletta váltása a domborzatot és a jelmagyarázatot együtt frissíti; az Egyéni három színválasztót ad.
6. WebGL nélkül (vagy hibás shaderrel) a kártya nem áll meg: üzenet + 7×24 táblázat.
7. Minden blokk csukható a két fülön, az állapot újratöltés után is megmarad, a „Mind” gomb mindet egyszerre csukja/nyitja.
8. Telefonon (360 px) a vezérlők tördelnek; 3D-ben nincs vízszintes görgetés, 2D/cellás nézetben a 880 px-es stage vízszintesen húzható, a cellák ~27 px-esek, a tömör számok (`84e`) olvashatók; a konzol hibamentes.

### Buktatók
- **Pozicionális tengely:** a core a `0, 6, 12, 18, 24` feliratot a 0…24 koordinátára teszi; 9–23 közötti szelet rossz órát írna ki. Ezért 0–23 a tartomány.
- **`.tip` ütközés:** a lap globális `#tip`-je `position: fixed`; a core tooltipje csak a stage-en belül érvényes (`.ht-stage .tip`), különben a kurzor mellé ugrana.
- **Nincs `destroy()`:** a mount nem takarítható; ezért csak adatváltozáskor mountolunk, és a régi vászon kontextusát elveszítjük, hogy ne szivárogjon a GPU-memória.
- **Címkeréteg:** 7×24 = 168 HTML-elem; csak felülnézetben és a mért cellaszélességtől függően látszik (0 értéknél soha), különben a mozgatás lassul. A tömör `84e` formátum a jelmagyarázatban kap magyarázatot.
- **Részleges nap:** a mai nap félig kész; átlagba vétele a mai napot indokolatlanul gyengévé tenné.
- **2D eltolás:** a core a 2D síkot +0,3-mal eltolja (a feliratok helye miatt). Ez szándékos, ne „javítsd” a core-ban.
- **Éles adat:** a „csúcs” mindig a kiválasztott időszak maximuma; két időszakot csak azonos palettával és azonos magassággal hasonlíts.

## 6. Prompt (újragenerálás más adattal)

```text
Készíts egyetlen, önálló HTML-fájlt (külső könyvtár, CDN és font-link nélkül) egy domborzati hőtérkép-kártyával a mellékelt core (Terrain.mount, WebGL 1) változatlan használatával.

Adat: 7×24 mátrix, sor = a hét napja, oszlop = 0–23 óra, érték = [mértékegység]/nap átlag; a részleges mai nap kimarad. Az adat: [JSON vagy SQL, vagy „a dashboard data/*.json fájljaiból számold”].
Paletta: Nitro mélység (#21406a → #007899 → #fcaf17) sötét színpadon (#2B3552 → #141926); választható: Nitro hő, Viridis, Cividis, Magma, Terep, Szürke, egyéni 3 szín.
Arculat a lap többi részén: Café Csiga / Nitro.

Elvárások:
- Három nézet (3D domborzat / sima 2D / cellás), animált váltás, felülnézetben torzításmentes kép, szintvonalak, számok kapcsoló, magasság-csúszka, palettaválasztó és jelmagyarázat, „Nézet vissza”.
- Húzással forgatható; hoverkor tooltip a nyers értékkel és a csúcs %-ával; érintésre is működjön, a függőleges görgetést ne fogja el.
- Cím, alcím (mit jelent a magasság és a szín), az adatból számolt egymondatos megállapítás, forrás-sor, valamint egy összecsukható 7×24 adattábla.
- A kártya legyen csukható (fejlécben számított összefoglalóval), és WebGL nélkül is maradjon használható.
- Számok szóközös ezres tagolással, tizedesvesszővel; prefers-reduced-motion esetén ne animáljon; rajzoljon csak, ha látszik.
```

## 7. Core-kód

A `Terrain` core a `web/index.html` egyetlen `<script>` blokkjában van, a fő IIFE előtt (`/* ===== Domborzati hőtérkép · core ===== */`). Az alábbi másolat onnan származik. A core a fő IIFE-től **egyetlen, jelölt blokkal** tér el: a címkék cellaszélesség-mérése + három fokozata (`labelText`), valamint az `onTier` visszahívás — a domborzat, a shaderek és a kamera változatlan.

```js
/* ===== Domborzati hőtérkép · core (WebGL 1, függőség nélkül) ===== */
const Terrain = (() => {
  'use strict';
  const PALETTES = {
    nitroMelyseg: { name: 'Nitro mélység', stops: ['#21406a', '#007899', '#fcaf17'], use: 'Nitro-anyag, sötét színpadon; ez a Fable-referencia skálája.' },
    nitroHo:      { name: 'Nitro hő', stops: ['#ffffff', '#fcaf17', '#d84b13'], use: 'A Nitro Design System szekvenciális skálája; riportba, 2D nézethez.' },
    viridis:      { name: 'Viridis', stops: ['#440154', '#3b528b', '#21918c', '#5ec962', '#fde725'], use: 'Semleges, egyenletes világosodás: pontos olvasáshoz, bármilyen arculatba.' },
    cividis:      { name: 'Cividis', stops: ['#00224e', '#35456c', '#666970', '#948e77', '#c8b866', '#fee838'], use: 'Színtévesztő-barát; ha a közönség nem ismert.' },
    magma:        { name: 'Magma', stops: ['#000004', '#3b0f70', '#8c2981', '#de4968', '#fe9f6d', '#fcfdbf'], use: 'Drámai, sötét háttérre; prezentáció, nyitódia.' },
    terep:        { name: 'Terep', stops: ['#1b5e20', '#7cb342', '#f4e19c', '#a1662f', '#ffffff'], use: 'Klasszikus térkép-hatás (völgy zöld, csúcs havas); játékos anyagba.' },
    szurke:       { name: 'Szürke', stops: ['#20242c', '#f2f2f2'], use: 'Fekete-fehér nyomtatás, vagy ha egy másik színes elem a hangsúly.' }
  };
  const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); // szóközös ezres tagolás 4 jegyűnél is
  // értékcímke a rendelkezésre álló cellaszélesség szerint: teljes / tömör (ezer Ft/nap) / nincs
  const labelText = (v, cellPx) => {
    if (!(v > 0) || cellPx < 23) return '';
    if (cellPx >= 36) return fmt(v);
    if (v >= 1000) return Math.round(v / 1000) + 'e';
    return v >= 100 ? String(Math.round(v)) : '';
  };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

  /* --- mátrixok (oszlopfolytonos, WebGL-konvenció) --- */
  const M4 = {
    persp(f, a, n, r) { const t = 1 / Math.tan(f / 2); return [t/a,0,0,0, 0,t,0,0, 0,0,(r+n)/(n-r),-1, 0,0,2*r*n/(n-r),0]; },
    mul(a, b) { const o = new Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k*4+r] * b[c*4+k]; o[c*4+r] = s; } return o; },
    rotX(a) { const c = Math.cos(a), s = Math.sin(a); return [1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]; },
    rotY(a) { const c = Math.cos(a), s = Math.sin(a); return [c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1]; },
    trans(x, y, z) { return [1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1]; },
    tp(m, p) { const [x, y, z] = p; return [m[0]*x+m[4]*y+m[8]*z+m[12], m[1]*x+m[5]*y+m[9]*z+m[13], m[2]*x+m[6]*y+m[10]*z+m[14], m[3]*x+m[7]*y+m[11]*z+m[15]]; }
  };

  /* --- sima mező: Catmull–Rom, ciklikus tengelyekkel --- */
  function field(values, wrap) {
    const R = values.length, C = values[0].length, max = Math.max(1, ...values.flat());
    const idx = (i, n, w) => w ? ((i % n) + n) % n : clamp(i, 0, n - 1);
    const at = (r, c) => values[idx(r, R, wrap[0])][idx(c, C, wrap[1])] / max;
    const cr = (p0, p1, p2, p3, t) => 0.5 * (2*p1 + (p2-p0)*t + (2*p0-5*p1+4*p2-p3)*t*t + (3*p1-p0-3*p2+p3)*t*t*t);
    // x: oszlop-koordináta 0…C, y: sor-koordináta 0…R (cellaközép = i+0,5)
    const f = (x, y) => {
      const u = x - .5, i = Math.floor(u), s = u - i, w = y - .5, j = Math.floor(w), t = w - j, row = [];
      for (let k = -1; k <= 2; k++) row.push(cr(at(j+k, i-1), at(j+k, i), at(j+k, i+1), at(j+k, i+2), s));
      return clamp(cr(row[0], row[1], row[2], row[3], t), 0, 1);
    };
    return { f, R, C, max };
  }

  /* --- háló: felület + talapzat; csúcs = [x, v, z, gx, gz, cx, cy, típus] --- */
  function mesh(fl, SX, SZ, sub) {
    const { f, R, C } = fl, nx = C*sub + 1, nz = R*sub + 1, V = [], I = [], e = .02;
    const X = cx => (cx / C - .5) * SX, Z = cy => (cy / R - .5) * SZ;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const cx = i / sub, cy = j / sub, v = f(cx, cy);
      const gx = (f(cx+e, cy) - f(cx-e, cy)) / (2*e) * C / SX, gz = (f(cx, cy+e) - f(cx, cy-e)) / (2*e) * R / SZ;
      V.push(X(cx), v, Z(cy), gx, gz, cx, cy, 0);
    }
    for (let j = 0; j < nz-1; j++) for (let i = 0; i < nx-1; i++) { const a = j*nx + i, b = a + nx; I.push(a, b, a+1, a+1, b, b+1); }
    const edge = pts => { const base = V.length / 8;
      pts.forEach(([cx, cy]) => { const v = f(cx, cy); V.push(X(cx), v, Z(cy), 0, 0, cx, cy, 1, X(cx), v, Z(cy), 0, 0, cx, cy, 2); });
      for (let k = 0; k < pts.length - 1; k++) { const a = base + k*2; I.push(a, a+1, a+2, a+2, a+1, a+3); } };
    const L = (n, fn) => Array.from({ length: n }, (_, k) => fn(k / sub));
    edge(L(nx, c => [c, R])); edge(L(nx, c => [c, 0])); edge(L(nz, r => [0, r])); edge(L(nz, r => [C, r]));
    return { V: new Float32Array(V), I: new Uint16Array(I) };
  }

  /* --- paletta → 256×1 vászon (textúra, jelmagyarázat, címkeszín) --- */
  function paletteCanvas(stops) {
    const c = document.createElement('canvas'); c.width = 256; c.height = 1;
    const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 256, 0);
    stops.forEach((s, i) => g.addColorStop(i / (stops.length - 1), s)); x.fillStyle = g; x.fillRect(0, 0, 256, 1);
    c.px = x.getImageData(0, 0, 256, 1).data; return c;
  }
  const lumAt = (pc, v) => { const i = Math.round(clamp(v, 0, 1) * 255) * 4; return .2126*pc.px[i] + .7152*pc.px[i+1] + .0722*pc.px[i+2]; };

  const VS = `attribute vec3 aP;attribute vec2 aG,aC;attribute float aS;uniform mat4 uMVP;uniform float uH;
varying float vV,vS;varying vec3 vN;varying vec2 vC;
void main(){vV=aP.y;vC=aC;vS=aS;vN=normalize(vec3(-aG.x*uH,1.,-aG.y*uH));
float y=aS>1.5?-.06:aP.y*uH;gl_Position=uMVP*vec4(aP.x,y,aP.z,1.);}`;
  const FS = d => (d ? '#extension GL_OES_standard_derivatives : enable\n#define FW(x) fwidth(x)\n' : '#define FW(x) (x*0.+.03)\n') +
`precision mediump float;uniform sampler2D uPal,uDat;uniform float uLit,uIso,uCell;uniform vec2 uHi,uDim;
varying float vV,vS;varying vec3 vN;varying vec2 vC;
void main(){float cv=texture2D(uDat,(floor(clamp(vC,vec2(0.),uDim-.001))+.5)/uDim).r,v=mix(vV,cv,uCell);
vec3 c=texture2D(uPal,vec2(clamp(v,0.,1.)*.996+.002,.5)).rgb;
if(vS>.5){gl_FragColor=vec4(c*.42,1.);return;}
float dif=max(dot(normalize(vN),normalize(vec3(-.4,.8,.45))),0.);c*=mix(1.,.55+.6*dif,uLit);
vec3 ink=vec3(.06,.08,.13);
float f=vV*10.,d=abs(fract(f-.5)-.5)/max(FW(f),1e-4),l=floor(f+.5);
c=mix(c,ink,(1.-smoothstep(.5,1.5,d))*step(.5,l)*uIso*(mod(l,5.)<.5?.6:.3));
vec2 e=(.5-abs(fract(vC)-.5))/max(FW(vC),vec2(1e-4));c=mix(c,ink,mix(.35,.85,uCell)*(1.-smoothstep(0.,1.+.6*uCell,min(e.x,e.y))));
if(floor(vC)==uHi)c=mix(c,vec3(1.),.35);gl_FragColor=vec4(c,1.);}`;

  function mount(host, data, opt = {}) {
    const cv = host.querySelector('canvas'), tip = host.querySelector('.tip');
    let gl = null; try { gl = cv.getContext('webgl', { antialias: true, alpha: true }); } catch (_) {}
    if (!gl) { host.insertAdjacentHTML('beforeend', '<div class="nogl">Ez a böngésző vagy gép nem engedi a WebGL-t, ezért a domborzat nem jelenik meg. Az adatok a táblázatban elérhetők.</div>'); return null; }
    const deriv = gl.getExtension('OES_standard_derivatives');
    const prog = (() => { const p = gl.createProgram();
      [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS(deriv)]].forEach(([t, s]) => { const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh);
        if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh)); gl.attachShader(p, sh); });
      gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); return p; })();
    const U = n => gl.getUniformLocation(prog, n), A = n => gl.getAttribLocation(prog, n);
    const SX = 6.4, SZ = 3.0, HMAX = 1.7, V = data.values, R = V.length, C = V[0].length;
    const fl = field(V, data.wrap || [false, false]), m = mesh(fl, SX, SZ, 6);
    const bV = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bV); gl.bufferData(gl.ARRAY_BUFFER, m.V, gl.STATIC_DRAW);
    const bI = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bI); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.I, gl.STATIC_DRAW);
    const dtex = gl.createTexture(), dat = new Uint8Array(R * C); V.forEach((r, j) => r.forEach((v, i) => dat[j*C + i] = Math.round(v / fl.max * 255)));
    gl.bindTexture(gl.TEXTURE_2D, dtex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, C, R, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, dat);
    [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(([k, v]) => gl.texParameteri(gl.TEXTURE_2D, k, v));
    const tex = gl.createTexture(); let pal = null;
    const setPalette = p => { const stops = Array.isArray(p) ? p : PALETTES[p].stops; pal = paletteCanvas(stops);
      gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, pal);
      [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(([k, v]) => gl.texParameteri(gl.TEXTURE_2D, k, v));
      valDirty = true; opt.onPalette && opt.onPalette(pal, stops); };
    const st = { view: '3d', hK: 1, hS: 1, iso: 1, cell: 0, labels: true, yaw: -.45, pitch: .6, vy: 0, vp: 0, drag: false, touched: false, mx: -1, my: -1, hi: [-1, -1] };
    const DEF = { yaw: -.45, pitch: .6 };
    let valDirty = true, valTier = '';

    /* feliratok: tengely + érték (HTML, vetítve) */
    const mk = cls => { const d = document.createElement('div'); d.className = 'lb ' + cls; host.appendChild(d); return d; };
    const axis = data.rows.map((t, j) => ({ el: mk(''), t, s: (data.rowsShort || data.rows)[j], p: [-SX/2 - .14, 0, ((j + .5) / R - .5) * SZ], a: 'r' }))
      .concat([0, 6, 12, 18, 24].filter(h => h <= C).map(h => ({ el: mk(''), t: h + (h === 0 ? ' óra' : ''), p: [(h / C - .5) * SX, 0, SZ/2 + .2], a: 'c' })));
    let short = null;
    const vals = []; for (let j = 0; j < R; j++) for (let i = 0; i < C; i++) { const el = mk('val'); el.textContent = fmt(V[j][i]); vals.push({ el, i, j }); }
    const place = (el, q, W, H, a) => { el.style.transform = `translate(${((q[0]/q[3] + 1) / 2 * W).toFixed(1)}px,${((1 - q[1]/q[3]) / 2 * H).toFixed(1)}px) translate(${a === 'r' ? '-100%' : '-50%'},-50%)`; };

    /* egér: forgatás + kijelölés */
    host.addEventListener('pointerdown', e => { st.drag = true; st.lx = e.clientX; st.ly = e.clientY; st.moved = 0; try { host.setPointerCapture(e.pointerId); } catch (_) {} pos(e); });
    host.addEventListener('pointermove', e => { pos(e); if (!st.drag) return; const dx = e.clientX - st.lx, dy = e.clientY - st.ly; st.moved += Math.abs(dx) + Math.abs(dy);
      if (st.moved < 4) return; st.vy = dx * .006; st.vp = dy * .006; st.lx = e.clientX; st.ly = e.clientY;
      st.yaw += st.vy; st.pitch = clamp(st.pitch + st.vp, .12, Math.PI / 2); st.touched = true; });
    const up = () => st.drag = false; host.addEventListener('pointerup', up); host.addEventListener('pointercancel', up);
    host.addEventListener('pointerleave', () => { st.mx = -1; });
    const pos = e => { const r = host.getBoundingClientRect(); st.mx = e.clientX - r.left; st.my = e.clientY - r.top; };

    let vis = false; new IntersectionObserver(es => vis = es[0].isIntersecting, { rootMargin: '80px' }).observe(host);
    gl.enable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 0);
    const near = (a, b, k) => { const n = a + (b - a) * (calm ? 1 : k); return Math.abs(n - b) < 1e-3 ? b : n; };

    function frame() {
      requestAnimationFrame(frame); if (!vis) return;
      const dpr = clamp(devicePixelRatio || 1, 1, 2), W = cv.clientWidth, H = cv.clientHeight, w = Math.round(W * dpr), h = Math.round(H * dpr);
      if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h);
      // állapot
      st.cell = near(st.cell, st.view === 'cells' ? 1 : 0, .12);
      if (st.view !== '3d') { if (!st.drag) { st.pitch = near(st.pitch, Math.PI / 2, .09); st.yaw = near(st.yaw, 0, .09); } st.hK = near(st.hK, 0, .09); }
      else { if (!st.touched && !st.drag) { st.pitch = near(st.pitch, DEF.pitch, .06); st.yaw = near(st.yaw, DEF.yaw, .06); }
        else if (!st.drag) { st.vy *= .94; st.vp *= .94; st.yaw += st.vy; st.pitch = clamp(st.pitch + st.vp, .12, Math.PI / 2); }
        st.hK = near(st.hK, 1, .07); }
      const uH = st.hK * st.hS * HMAX, fov = .62, asp = W / H, tf = Math.tan(fov / 2);
      const fit = Math.max((SX / 2 + .9) / (tf * asp), (SZ / 2 + .5) / tf) * (1 + .25 * st.hK);
      const mvp = M4.mul(M4.persp(fov, asp, .3, 80), M4.mul(M4.trans(.3 * (1 - st.hK), .1 * st.hK, -fit), M4.mul(M4.rotX(st.pitch), M4.rotY(st.yaw))));
      // legközelebbi cella az egérhez
      st.hi = [-1, -1];
      if (st.mx >= 0 && !(st.drag && st.moved >= 4)) { let best = 1600;
        for (let j = 0; j < R; j++) for (let i = 0; i < C; i++) { const q = M4.tp(mvp, [((i + .5) / C - .5) * SX, V[j][i] / fl.max * uH, ((j + .5) / R - .5) * SZ]);
          const x = (q[0]/q[3] + 1) / 2 * W - st.mx, y = (1 - q[1]/q[3]) / 2 * H - st.my, r = x*x + y*y; if (r < best) { best = r; st.hi = [i, j]; } } }
      if (st.hi[0] >= 0) { const [i, j] = st.hi, v = V[j][i];
        tip.innerHTML = `<b>${data.rows[j]}, ${data.cols[i]}–${+data.cols[i] + 1} óra</b>${fmt(v)} ${data.unit} · a csúcs ${Math.round(v / fl.max * 100)}%-a`;
        tip.style.display = 'block'; tip.style.transform = `translate(${clamp(st.mx + 14, 4, W - tip.offsetWidth - 4)}px,${clamp(st.my - 52, 4, H - 50)}px)`; }
      else tip.style.display = 'none';
      // rajz
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.useProgram(prog);
      gl.bindBuffer(gl.ARRAY_BUFFER, bV); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bI);
      [['aP', 3, 0], ['aG', 2, 12], ['aC', 2, 20], ['aS', 1, 28]].forEach(([n, s, o]) => { const l = A(n); if (l < 0) return; gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, s, gl.FLOAT, false, 32, o); });
      gl.uniformMatrix4fv(U('uMVP'), false, mvp); gl.uniform1f(U('uH'), uH); gl.uniform1f(U('uLit'), Math.min(st.hK * 1.2, 1));
      gl.uniform1f(U('uIso'), st.iso * st.hK * (1 - st.cell)); gl.uniform1f(U('uCell'), st.cell); gl.uniform2f(U('uDim'), C, R); gl.uniform2f(U('uHi'), st.hi[0], st.hi[1]);
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, dtex); gl.uniform1i(U('uDat'), 1);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1i(U('uPal'), 0);
      gl.drawElements(gl.TRIANGLES, m.I.length, gl.UNSIGNED_SHORT, 0);
      // feliratok
      if (short !== W < 560) { short = W < 560; axis.forEach(o => o.el.textContent = short && o.s ? o.s : o.t); }
      axis.forEach(o => place(o.el, M4.tp(mvp, o.p), W, H, o.a));
      // a tényleges cellaszélesség a vetített síkon (2D: két szomszédos cellaközép távolsága)
      const q0 = M4.tp(mvp, [((0 + .5) / C - .5) * SX, 0, 0]), q1 = M4.tp(mvp, [((1 + .5) / C - .5) * SX, 0, 0]);
      const cellPx = Math.abs((q1[0] / q1[3] - q0[0] / q0[3]) / 2 * W);
      const tier = !st.labels || st.hK >= .03 || cellPx < 23 ? 'none' : cellPx >= 36 ? 'full' : 'short';
      if (tier !== valTier) { valTier = tier; opt.onTier && opt.onTier(tier);
        vals.forEach(o => { o.el.textContent = tier === 'none' ? '' : labelText(V[o.j][o.i], cellPx);
          o.el.classList.toggle('compact', tier === 'short'); }); }
      vals.forEach(o => { const show = tier !== 'none' && o.el.textContent; o.el.style.display = show ? '' : 'none'; if (!show) return;
        if (valDirty) o.el.classList.toggle('w', lumAt(pal, V[o.j][o.i] / fl.max) < 140);
        place(o.el, M4.tp(mvp, [((o.i + .5) / C - .5) * SX, 0, ((o.j + .5) / R - .5) * SZ]), W, H, 'c'); });
      if (tier !== 'none') valDirty = false;
    }
    setPalette(opt.palette || 'nitroMelyseg'); requestAnimationFrame(frame);
    return {
      setView: v => { st.view = v; st.vy = st.vp = 0; st.touched = false; },
      setPalette, setHeight: k => st.hS = k, setIso: b => st.iso = b ? 1 : 0, setLabels: b => st.labels = !!b,
      reset: () => { st.touched = false; st.vy = st.vp = 0; }
    };
  }
  return { mount, PALETTES, paletteCanvas, fmt, labelText };
})();
```
