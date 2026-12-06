# Projektbrief · 3 új elemzés a G03 · Elemzések fülhöz

> **Cél:** a Café Csiga dashboard `web/index.html` fájljában a **G03 · Elemzések** fül kapjon három új, önállóan megépíthető elemzést. A brief szerzője a meglévő kódot és a `data/csiga.db`-t nézte át; az itt leírt számok a 2026-12-04-i adatbázisból származnak, ellenőrző értékként használhatók.
>
> **Akitől a brief származik:** az előző körben javasolt három téma. **A brief nem tartalmaz kész kódot**, csak a pontos specifikációt, adatforrásokat, algoritmusokat és elfogadási feltételeket — a megvalósítás a végrehajtó agent feladata.
>
> **Alapállapot:** v11.3 (G03 fül, ragadó szűrősáv, érték-animáció, napi kosárexport). A repóban a `VERSION` fájl jelenleg `v11.2`-t ír, a manifest `v11.3` — ez ismert eltérés, nem kell javítani, hacsak a felhasználó nem kéri.

---

## Helyzetkép · hol tart a munka (frissítve: 2026-12-05)

> Ezt a szakaszt a végrehajtó agent olvassa el **először**: megmondja, mit nem kell újra megépíteni.

| Elemzés | Állapot | Hol van a kód |
|---|---|---|
| **E1 · ABC/Pareto** (§3) | **KÉSZ** – plusz a K3 terméklista (chipek, kereső, táblázat) is | `web/index.html`: `abcData()`, `abcCurve()`, `abcClass()`, `abcTable()`, `abc()`; canvas `cvAbcCurve`, `cvAbcClass`; `#abcFilter`, `#abcSearch`, `#abcTable`; blokk `data-blk="abc"` |
| **E2 · Beosztás vs. forgalom** (§5) | **KÉSZ** – az export `shifts` mezőjével együtt | `web/index.html`: `schData()`, `shiftRate()`, `shiftScatter()`, `schedule()`, `SHIFT_WIN`/`SHIFT_LABEL`/`SHIFT_COLOR`; canvas `cvShiftRate`, `cvShiftScatter`; `#bsShift`, `#shiftSrc`; blokk `data-blk="shift"`; `S.sh` betöltése a `load()`-ban |
| **E3 · Waterfall** (§4) | **KÉSZ** – W1 főcsoport/top termék váltóval, W2 faktorokkal, cache-el, híd zár | `web/index.html`: `wfPeriod()`, `wfData()`, `wfWaterfall()`, `wfFactors()`, `waterfall()`, `setWfMode()`; canvas `cvWf`, `cvWfFactor`; `#bsWf`, `#wfSrc`, `#wfFactorNote`; blokk `data-blk="waterfall"` |

**Kiinduló kód:** a `web/index.html` (2260 sor) tartalmazza mindhárom elemzést; a jelenlegi állapot sha256-ja az `archive_no12.sha256`-ban van. Az E3 előtti (E2 utáni) állapot az `archive_no10/` checkpoint, sha256: `d3c26eeed49fa205786e8bde824157388be594bb5ae6f63f79511b246b1e5f7a`.

**Ami már eldőlt (az E3-nál is tartsd tiszteletben):**

- A blokkok száma **18** (`data-blk=` előfordulás a `web/index.html`-ben); a `tests/test_all.py` ezt ellenőrzi. Ha valamelyik kártya alá külön `data-blk`-ot adsz, a szám ennek megfelelően nőjön, és a tesztet is írd át.
- A fül sorrendje most már a brief szerinti: `abc` → `waterfall` → `shift`; a `renderResearch()` és a `drawTweenables()` mindhármat hívja.
- Az ABC-besorolás szabálya: `r.cls = r.prev<80 ? 0 : r.prev<95 ? 1 : 2` — az **osztályhatárt átlépő termék az előző osztályban marad** (`prev` = a termék *előtti* kumulált %). Ezért az A sáv kumuláltja 80% fölé eshet; ez nem hiba.
- Az E1 valós értékei a **2026-12-05-i** exporton: **62 / 67 / 59** termék, **80,13% / 95,02%**, top 10 **34,86%** (kijelzés 34,9%). A 2026-12-04-i mérés 80,14 / 34,84 volt; a december 4. nap teljessé válása miatt tolódott el, ezért a harness két ABC-értéke is ehhez igazodik. A §8.4/1 pont 80,15 / 95,03 / 34,9-et ír — kerekítés, **ne „javítsd”**.
- Tesztek jelenleg zöldek: `node tests/dashboard_harness.js` → **95 ellenőrzés** (ebből 8 az E2, 12 az E3), `python3 -m unittest discover -s tests` → **25 teszt**. Kiinduló állapotként ezt várjuk el, ne ronts rajta.
- **E2 mért értékei** (teljes időszak, friss export): **18 678 / 25 248 / 18 698 Ft/fő/óra**, **+1 fő ≈ +17%** óránkénti forgalom, **376 teljes nap** (a részleges mai nap kimarad), plusz létszámú napok: **54 / 107**. A §5/§8.4 18 681 / 25 280 / 18 743-at, 377 napot és 54 / 108-at ír — az eltérés a részleges nap kizárásából és kerekítésből jön, **ne „javítsd”**.
- Böngészős (vizuális) ellenőrzés E1-re és E2-re **nem történt** – a harness csak stub DOM-ot használ. Ha te nyitsz böngészőt (1440 / 360 px, világos / sötét), arra érdemes ránézni, de a kész kártyák átalakítása nem feladat.

**Munkamenet állapota:** E1 → E2 → E3 elkészült, a checkpointok `archive_no9` (E1) / `archive_no10` (E2) / `archive_no11` (E3) / `archive_no12` (időjárás-jelmagyarázat + beosztás-példa). Nyitva: böngészős vizuális ellenőrzés (a harness csak stub DOM), műszakablak-megerősítés (E2), és az opcionális A függelék.

---

## 0. Egy mondatban

Épüljön három új, összecsukható kártya a G03 fülre: **(E1) ABC/Pareto termék-koncentráció**, **(E3) bevételváltozás-waterfall két időszak között**, valamint **(E2) beosztás vs. forgalom** — utóbbihoz a havi exportba be kell tenni a `shifts` tábla adatait.

Sorrend a fülön: **E1 → E3 → E2** (az első kettő exportbővítés nélkül működik, a harmadik függ az exporttól).

---

## 1. Kiinduló állapot

### 1.1 Érintett fájlok

| Fájl | Szerep |
|---|---|
| `web/index.html` | a teljes dashboard (2260 sor): CSS, egy `<script>`, benne a `Terrain`, `Swarm`, `Violin` core és a fő IIFE |
| `generator/export.py` | havi JSON-export; a `month_data()` adja a `sales`/`pay`/`weather`/`bills`/`basket` mezőket |
| `data/csiga.db` | SQLite forrás (products, staff, shifts, payments, payment_items, weather_hourly) |
| `export/` | `manifest.json`, `YYYY-MM.json`, `stock.json` — a dashboard `data/` útvonalon tölti |
| `generator/serve.py` | helyi kiszolgálás: `python3 -m generator.serve` (http://localhost:8000) |
| `tests/test_all.py` | 22 egységteszt + HTML-lint + `node --check` |
| `tests/dashboard_harness.js` | stub DOM-os dashboard-harness, `node tests/dashboard_harness.js` |
| `docs/deploy.md` | üzemeltetés; a tesztek és az export parancsai |

**Ne módosítsd** a meglévő `basket` (K1–K2) és `weather` blokkok működését, a `Terrain`/`Swarm`/`Violin` core-t, és ne nyúlj írásból a `data/csiga.db`-hez.

### 1.2 Architektúra és konvenciók

- **Egyetlen HTML-fájl, nulla külső függőség** (a Google Fonts link kivétel; kép, CDN, `src=` nem lehet). Minden ábra Canvas 2D-vel, a meglévő segédekkel készül.
- A fő kód egy IIFE-ben van: `(function(){ const $=id=>document.getElementById... })()`. A három új elemzés is ide kerül.
- **Adatmodell a kliensen:**
  - `S.pay` sorok: `[nap, óra, staff_id, fizetésszám, bevétel, tételszám, elviteles_fizetésszám]`
  - `S.sales` sorok: `[nap, óra, product_id, staff_id, db, bevétel]`
  - `S.wx` sorok: `[nap, óra, hőmérséklet, szél, csapadék, napsütés]`
  - `S.prod[product_id] = {id,name,variant,group,category,price}`
  - `S.staff[staff_id] = {id,name,role}`
  - `S.first`, `S.last`: az első/utolsó nap sorszáma (`di('YYYY-MM-DD')`); `S.partial`: a részleges mai nap sorszáma vagy `-1`.
  - `R = {from,to,gran,q}`: az aktuális szűrés; `rng(S.pay,R.from,R.to)` adja a tartományba eső sorokat.
- **Segédek, amelyeket használj (ne írj újat helyettük):**
  - `prep(cv,h)` → `{c,w,h}` (DPR-t kezeli), `hook(cv)` → tooltip (`cv._hit = (x,y)=>html`), `hbars(cv,rows,color,fmtv)` vízszintes sávokhoz
  - `animV(key,target,base)`, `css('--a1')`, `fmt`, `dec`, `ft`, `short`, `esc`, `ds`, `wd`, `niceMax`, `lerpHex`, `prodName(id)`, `activeDays(a,b)`
  - CSV-szerű, szóközös ezres tagolás és tizedesvessző a magyar megjelenítéshez.
- **Újrarajzolás:** `renderSales()` és `renderResearch()` hívja a rajzolókat; dátumváltáskor `changeRange()` → `drawTweenables()` fut, ami **minden fül minden animálható ábráját** újrarajzolja. Az új elemzéseket is fel kell venni a `drawTweenables()`-be, különben animáció közben nem frissülnek.
- **Összecsukás:** minden kártya `section.card.blk[data-blk="..."]`, fejléce `h2 > button.bh`, törzse `div.bb`; a `data-blk` kulcs egyedi, a csukásállapot `localStorage: csiga_collapse` alatt marad meg. Új CSS nem kell hozzá.
- **Animáció:** sávoknál `animV('egyedi:kulcs', cél, 0)`; vonal/pont diagramnál elég a azonnali újrarajzolás, de a tengely maximuma animálható. `prefers-reduced-motion` esetén az `animV` magától kikapcsol.
- **Forrás- és állapotsor:** minden blokk fejlécében `#bs...` (szöveges összefoglaló), a blokk alján `.fig-src` (időszak, fizetésszám, adatforrás, szimulált adat jelzése).
- **Demo adat:** `S.man.demo === true` esetén a szöveges forrásban jelezni kell: „szimulált adat”. A kosárblokk külön `alert`-et használ; az új blokkoknál elég a forrásor, ne szaporítsd a piros figyelmeztetéseket.

### 1.3 Adattények (2026-12-04, teljes adatbázis)

| Tény | Érték |
|---|---|
| Fizetések | **60 238** (2025-11-22 – 2026-12-04, a mai nap részleges) |
| Termékek | **188** (mind volt eladás; 125 alkohol) |
| Főcsoportok | 4: `Étel`, `Alkohol`, `Egyéb ital`, `Kávé` |
| Személyzet | 11 fő; `staff.speed` / `staff.upsell` létezik az adatbázisban, de nincs exportálva |
| Beosztás | **2 808 shiftsor**, 378 nap, napi 7–9 fő |
| Műszakok | `reggeli` (mindig 2 fő), `napkozbeni` (2 vagy 3 fő), `esti` (3 vagy 4 fő) |
| Bevétel | 290 466 870 Ft; top 10 termék = **34,9%** |
| ABC-töréspontok | 62 termék → **80,15%**, 129 termék → **95,03%** |
| Elviteles fizetés | 13 428 / 60 238 = **22,3%** (a `pay` 7. mezője, jelenleg kihasználatlan — lásd A függelék) |

---

## 2. Közös követelmények mindhárom kártyára

1. **Markup-minta** (a meglévő blokkok stílusában):

```html
<section class="card blk" data-blk="abc">
  <h2><button class="bh" type="button"><span class="chev" aria-hidden="true"></span>
    <span class="bt">Termékportfólió – ABC/Pareto</span><span class="bs" id="bsAbc"></span></button></h2>
  <div class="bb" id="bbAbc">
    <p class="expl">…1–2 mondat, mit mutat…</p>
    <div class="g2"> …két .fig, benne .fig-cap és canvas… </div>
    <div class="fig-src" id="abcSrc"></div>
  </div>
</section>
```

2. **Canvas:** `role="img"` + magyar `aria-label`; a `prep()` állítja a magasságot. Mobilon (640 px alatt) a két oszlop egy oszlopba törjön (`.g2` ezt már tudja). A vászon magassága 260–320 px között legyen, a szélső címkék ne lógjanak ki.
3. **Üres/kevés adat:** ha nincs elég adat, a vászonra írj egy rövid magyar üzenetet (`css('--dim')`, `FONT`), állítsd `cv._hit=null`-ra, és a fejléc-összefoglaló legyen `–` vagy `nincs adat`. **Soha ne dobj hibát.**
4. **Részleges nap:** minden számításból hagyd ki a `S.partial` napot (a `activeDays()` már így tesz). A két időszak összevetésénél is.
5. **Tooltip:** a `hook(cv)` + `cv._hit` mintát használd; a tooltipben legyen a dátum/termék neve, az érték Ft-ban, és amit a számítás jelent (pl. kumulált %, lift, fő/óra).
6. **Animáció:** a sávok/pontok értéke `animV`-vel animáljon; a szöveg-összefoglaló a **végértéket** mutassa, ne az animált köztes értéket.
7. **Forrásor:** `Forrás: … · időszak: 2025-11-22 – 2026-12-04 · N fizetés · szimulált adat` (ha `S.man.demo`).
8. **Ne használj** új könyvtárat, képet, SVG-t, külön CSS-fájlt; a meglévő tokeneket (`--a1`, `--ok`, `--warn`, `--dim`, `--line-strong`, `--panel2`) használd.
9. **Nyomtatás/összecsukás:** külön munka nem kell, a meglévő szabályok lefedik; ellenőrizd, hogy csukott állapotban nem rajzol feleslegesen (a `ResizeObserver`/`IntersectionObserver` a `Swarm`-nál már megoldott, itt nem kötelező).

---

## 3. E1 · ABC/Pareto termék-koncentráció

### Kérdés

„A bevétel mekkora részét hozza néhány termék, és hol van a haszon nélküli farok?” Ez a választék-menedzsment alapkérdése: mely termékek érdemelnek helyet az étlapon, és melyek azok, amelyek csak viszik a helyet.

### Adat és számítás

Csak a **már betöltött** `S.sales` kell; **exportbővítés nélkül** működik.

```js
function abcData(){
  const m=new Map();
  for(const s of rng(S.sales,R.from,R.to)){
    if(s[0]===S.partial) continue;
    m.set(s[2],(m.get(s[2])||0)+s[5]);      // s[5] = bevétel
  }
  const rows=[...m].map(([id,rev])=>({id,rev})).sort((a,b)=>b.rev-a.rev);
  const tot=rows.reduce((s,r)=>s+r.rev,0);
  let acc=0;
  rows.forEach((r,i)=>{
    acc+=r.rev;
    r.share=100*r.rev/tot;
    r.cum=100*acc/tot;
    r.cls = r.cum<=80 ? 0 : r.cum<=95 ? 1 : 2;   // A/B/C
  });
  return {rows,tot};
}
```

**Osztályozási konvenció:** a termék abba az osztályba kerül, amelynek a kumulált határát **elérése után** teljesíti (a 80%-ot átlépő termék még A). Ezért lesz A = 62 termék és 80,15% (nem 61 / 79,x%). Ezt a forrásorban vagy a feliratban egy rövid mondat magyarázza el.

### Két ábra

**P1 – Kumulatív görbe (Pareto)**
- x: termékek rangsora 1…N; y: kumulált bevétel-részesedés 0–100%.
- A görbe alatti terület halvány `--a1` (alfa ~0,10), a vonal 2 px `--a1`.
- Vízszintes szaggatott vonalak 80%-nál és 95%-nál, a jobb szélen „80%” / „95%” felirattal.
- A két töréspontnál pont + felirat: „A: 62 termék”, „B: 67”, „C: 59” (az osztályok színe: A `--a1`, B `--a5`, C `--a4`).
- Tengely: 0%, 25%, 50%, 75%, 100%; x-en 1, 50, 100, 150, N (ha fér).
- Tooltip: rangsor, `prodName`, bevétel (`ft`), részesedés %, kumulált %.

**P2 – Osztályok: darabszám vs. bevétel**
- Két 100%-os vízszintes sáv egymás alatt: „Termékek száma” és „Bevétel”.
- Mindkettő A/B/C szegmensekre osztva; a szegmensben a % felirat, ha elég széles (≥ 34 px), különben kívül.
- Alatta/vagy a kártya fejlécében: jogmagyarázat „A: a bevétel 80%-áig, B: 95%-ig, C: a farok”.
- Ez a második ábra mutatja meg a lényeget: a termékek 33%-a adja a bevétel 80%-át.

### Összefoglaló és forrás

`#bsAbc`: `62 termék (33%) adja a bevétel 80,2%-át · top 10: 34,9%`
`#abcSrc`: `Forrás: sales sorok · 188 termék · 2025-11-22 – 2026-12-04 · 60 238 fizetés · [szimulált adat]`

### Elfogadási értékek (teljes 12 hónapos nézet)

- A = 62 termék, B = 67, C = 59 (összesen 188).
- Kumulált: 80,15% / 95,03% / 100%.
- Top 10 részesedés: 34,86% → kijelzés 34,9%.
- 30 napos szűrésnél a görbe meredekebb lehet (kevesebb termék éri el a 80%-ot); az összeg mindig 100% legyen, és a három osztály darabszáma adja ki az N-et.

### Buktatók

- **Ne** a `pay` bevételéből számolj, mert a termékenkénti bontás a `sales`-ból jön; a kettő néhány ezer Ft-tal eltérhet (kerekítés/jutalék miatt). Az E1-en belül **végig a `sales`** az igazság.
- Ha egy terméknek nincs `S.prod` bejegyzése, a `prodName()` `#id`-t ad — ez elfogadható.
- A görbe 188 pontja sűrű lehet; a vonal sima, pont csak a töréspontoknál legyen.

---

## 4. E3 · Bevételváltozás-waterfall

### Kérdés

„Miért változott a bevétel az előző időszakhoz képest: mely termékek/főcsoportok húzták le vagy fel, és ebből mennyi a forgalom (fizetésszám) és mennyi a kosárérték hatása?”

### Adat és időszakok

- Aktuális időszak: `[R.from, R.to]`, hossza `n = R.to-R.from+1`.
- Előző, azonos hosszúságú időszak: `[R.from-n, R.from-1]`.
- Csak akkor rajzolj, ha `R.from-n >= S.first` és `n >= 7`; különben üzenet: „Nincs elég korábbi adat az összevetéshez.”
- Mindkét időszakból hagyd ki a `S.partial` napot.

**Fontos:** a vízesés a **`sales` sorokból** számol (a termék-/főcsoport-bontás miatt), a kezdő- és végérték is a `sales` összege, így a híd pontosan zár. A „fizetés × kosár” bontás viszont a **`pay` sorokból** jön (fizetésszám, bevétel); ez a két bázis néhány ezer Ft-tal eltérhet — a forrásorban jelezd, hogy a vízesés `sales`, a faktorok `pay` alapon számolnak.

### W1 – Waterfall (fő nézet)

- Bontás kapcsoló: **Főcsoport** (alapértelmezett) / **Top termék**. `data-wfmode="group" | "product"`, `localStorage: csiga_wfmode`.
- Kulcsonként számold ki a két időszak bevételét, a különbséget, rendezd `|Δ|` szerint csökkenőbe.
- A **top 8** kulcs kap saját oszlopot; a többi egy „Egyéb (N)” oszlopba összevontan. (Főcsoportnál 4 kulcs van, ott nincs Egyéb.)
- Oszlopok sorrendje: `Előző` (kezdőérték), a 8/Egyéb Δ-k, `Most` (végérték). A köztes oszlopok a futó egyenlegből indulnak, és a Δ-vel tolódnak; közöttük szaggatott összekötő vonal.
- Színek: növekedés `--ok`, csökkenés `--warn`, kezdő/vég `--a2`; a „Most” oszlop tetején a teljes érték.
- y-tengely: a futóértékek min/max-ja, 5%-os ráhagyással; feliratok `short()` (pl. `22,4 M`). Ne kényszerítsd 0-ra.
- Oszlopfeliratok: 10 px, max. 2 sor, szükség esetén levágva `…`-tal; a főcsoportok nevei rövidek, a termékneveknél a `prodName()` első ~14 karaktere.
- Tooltip: kulcs neve, előző érték, mostani érték, Δ (előjellel, `ft`), részesedés a teljes Δ-ból.
- Értékcímke az oszlopok fölött/alatt csak akkor, ha ≥ 44 px széles; különben csak tooltip.

### W2 – Fizetés × kosár felbontás

Legyen `p0,n0` az előző, `p1,n1` a mostani időszak bevétele/fizetésszáma, `b0=p0/n0`, `b1=p1/n1`, `Δ=p1-p0`.

```
volumenhatás = (n1-n0)·b0
kosárhatás   = n0·(b1-b0)
kereszt-tag  = (n1-n0)·(b1-b0)
```
A három tag összege pontosan `Δ`. Három vízszintes, nullától jobbra/balra nyúló sáv + egy „Összes változás” sor. A sávok mellett Ft-érték, a végén a Δ. A kártya alján egy mondat: pl. „A visszaesés 93%-a a kevesebb fizetésből jött, a kosárérték érdemben nem változott.”

### Összefoglaló és forrás

`#bsWf`: `2026-10 → 2026-11 · −4,18 M Ft · volumen −3,89 M · kosár −0,34 M`
`#wfSrc`: `Forrás: sales (vízesés) és pay (faktorok) · előző: 2026-09-04 – 2026-10-03 · mostani: 2026-10-04 – 2026-11-02 · [szimulált adat]`

### Elfogadási értékek (2026-10 → 2026-11)

- Δ = **−4 183 400 Ft**.
- Volumenhatás = **−3 894 619 Ft**, kosárhatás = **−338 307 Ft**, kereszt = **+49 527 Ft**.
- Főcsoportos bontás: Étel −1 040 660 · Alkohol −2 672 760 · Kávé +681 930 · Egyéb ital −1 152 880 (a `sales`-alapú összeg a kerekítés miatt ~1 e Ft-tal térhet a `pay` Δ-től; a híd a `sales`-on belül zár).
- A vízesés oszlopai (kezdő + Δ-k) összege pontosan a záróérték; ellenőrizd a belső konzisztenciát a kódban, ne szemre.

### Buktatók

- **Ne** keverd a `sales` és `pay` bázist egy hídon belül.
- Új termék (az előző időszakban 0) és eltűnt termék (most 0) ugyanúgy Δ-t ad; a „Top 8” válogatás után az „Egyéb” tartalmazza őket.
- Rövid időszaknál (7–14 nap) a hétvége-összetétel torzíthat; a forrásorban a két dátumtartomány mindig látszódjon.
- Az y-tengely ne 0-tól induljon, mert 20+ M Ft-os értékeknél minden oszlop olvashatatlan lenne; a tengelyfelirat és a tooltip adják a pontos értéket.

---

## 5. E2 · Beosztás vs. forgalom

### Kérdés

„Melyik műszak mennyi bevételt hoz egy főre vetítve, és mit hoz a plusz ember?” A dashboard eddig nem használta a `shifts` táblát; ez az elemzés a létszám és a forgalom kapcsolatát mutatja meg.

### Szükséges exportbővítés (kötelező)

A `generator/export.py` `month_data()` függvényében add hozzá:

```python
shifts = [list(r) for r in c.execute(
    "SELECT CAST(substr(date,9,2) AS INT), shift, staff_id FROM shifts "
    "WHERE date>=? AND date<? ORDER BY 1,2,3",
    (f"{ym}-01", f"{ym}-32"))]
```

és a visszatérési dictbe: `"shifts": shifts`. A forma: `[nap, 'reggeli'|'napkozbeni'|'esti', staff_id]`, nap = a hónap napja (1–31), mint a többi mezőnél. A `v` mezőt nem kell emelni; a kliens hiányzó mezőre `||[]`-sel készüljön.

Ezután **kötelező** a teljes újraexportálás, mert a zárt hónapok gyorsítótárazottak:

```bash
python3 -m generator.export --all
```

A kliens betöltése a `load()`-ban:

```js
sh: (j.shifts||[]).map(r=>[base+r[0], r[1], r[2]]),
```

és a `S` objektumba `sh:[]`, a ciklusban `S.sh=S.sh.concat(x.sh)`. Régi (mező nélküli) exportnál a blokk **ne omoljon össze**: mutasson üzenetet, hogy „Az exportban nincs beosztás-adat; futtasd: `python3 -m generator.export --all`”.

### Műszakablakok

A `shifts` tábla csak a műszak nevét tárolja, kezdő/vég órát nem. A számításhoz konstans ablakok kellenek; a 2026-12-04-i óránkénti forgalom alapján javasolt:

```js
const SHIFT_WIN={reggeli:[9,13],napkozbeni:[14,17],esti:[18,23]};
const SHIFT_LABEL={reggeli:'Reggeli',napkozbeni:'Napközbeni',esti:'Esti'};
const SHIFT_COLOR={reggeli:'--a5',napkozbeni:'--a1',esti:'--a3'};
```

A forrásorban írd oda: „műszakablak: reggeli 9–13, napközbeni 14–17, esti 18–23 (feltételezés)”. Ha a felhasználó később pontosítja a műszakidőket, csak ezt a három konstanst kell átírni. **Ez nyitott kérdés** (lásd 9. pont).

### Számítás

Naponta és műszakonként:

- `n` = az adott műszakban dolgozók száma a `shifts` sorokból;
- `rev` = a `S.pay` sorok bevételének összege az ablak óráiban (a hiányzó óra = 0);
- `hours` = az ablak hossza (reggeli 5, napközbeni 4, esti 6);
- `rate = rev/hour` (Ft/óra), `perHead = rev/(n·hours)` (Ft/fő/óra).

Csak **teljes napok**: `activeDays(R.from,R.to)` (a részleges mai nap kimarad). Legalább 14 ilyen nap kell; különben üzenet. A számítás a kiválasztott időszakra vonatkozik, tehát a szűrősávval együtt változik.

### Két ábra

**S1 – Egy főre jutó bevétel műszakonként**
- Három vízszintes sáv: Reggeli / Napközbeni / Esti.
- Hossz: súlyozott `Σrev / Σ(n·hours)` (nem a napi arányok átlaga), Ft/fő/óra.
- Felirat a sáv végén: érték + „(n fő)” és a napok száma a tooltipben.
- A sávok színe a műszak színe; szaggatott vonal a három érték átlagánál.
- Cím alatt egy sor: „Egy fő egy órája ennyi bevételt hozott.”

**S2 – Létszám és forgalom (szórásdiagram)**
- Egy pont = egy nap × egy műszak. x = aznapi létszám abban a műszakban (1–5, ±0,18 jitterrel), y = `rev/hour`.
- Szín a műszak szerint; a pontok alfa ~0,45, méret 3 px.
- Csoportonként nagyobb átlagjelölő (karika + vízszintes vonal), mellette a műszak neve és a létszám.
- Illesztett egyenes csak ott, ahol legalább két különböző létszám szerepel (napközbeni, esti); a reggeli fix 2 fő, ott csak átlagvonal.
- Tooltip: dátum, műszak, létszám, `rev/hour`, `perHead`.
- Tengelyfeliratok: „fő” és „Ft/óra”; y `niceMax`-szal.
- Kis elemszámnál (adott létszámra < 20 nap) a pontok mellett megjegyzés a forrásorban: „a plusz létszámú napok száma kicsi (54 / 108), az összefüggés indikatív”.

### Összefoglaló és forrás

`#bsShift`: `Reggeli 18,7 · Napközbeni 25,3 · Esti 18,7 e Ft/fő/óra · +1 fő ≈ +17% forgalom/óra`
`#shiftSrc`: `Forrás: shifts + pay · 377 teljes nap · műszakablak: reggeli 9–13, napközbeni 14–17, esti 18–23 (feltételezés) · [szimulált adat]`

### Elfogadási értékek (teljes adat, 2026-12-04)

- Súlyozott Ft/fő/óra: **reggeli ≈18 681**, **napközbeni ≈25 280**, **esti ≈18 743**.
- Létszám szerint (napi átlagos Ft/fő/óra): napközbeni 2 fő ≈26 468, 3 fő ≈20 558; esti 3 fő ≈19 542, 4 fő ≈17 243.
- Forgalom óránként: napközbeni 2 fő ≈52 605 Ft/óra → 3 fő ≈61 675 Ft/óra (**+17,2%**); esti 3 fő ≈58 192 → 4 fő ≈68 333 (**+17,4%**).
- A plusz létszámú napok: napközbeni 54, esti 108 (a 378-ból) — ezért kell a kis mintára figyelmeztetés.
- A szórásdiagramon a napközbeni és esti illesztett egyenes pozitív meredekségű; a reggeli pontjai függőleges vonalban állnak (fix 2 fő).

### Értelmezés (a kártya szövegében)

- A plusz ember **növeli az óránkénti forgalmat, de csökkenti az egy főre jutó termelékenységet** → a döntés kérdése, hogy a csúcsidőben a vendégélmény/gyorsaság vagy a munkaerőköltség a fontosabb.
- **Nem kauzalitás:** a beosztás és a forgalom is a naptár/ünnepnapok szerint alakul; a szövegben egy rövid „megfigyelés, nem oksági bizonyíték” mondat kell.
- A reggeli 2 fő fix, ezért ott a létszámhatás nem vizsgálható; ezt a forrásor vagy a felirat mondja ki.

### Buktatók

- **Ne** a napi összlétszámot használd (az 7–9 között alig változik, és elfedja a műszakon belüli különbséget).
- A `shifts` napja `YYYY-MM-DD`; a `substr(date,9,2)` a nap sorszáma, amit a kliens az epoch-offszettel (`base`) állít nap-sorszámmá.
- Ha egy napra nincs pay sor egy ablakban (zárva/ünnepnap), a bevétel 0; az ilyen napot ne vedd bele az arányba, ha a `shifts`-ben sincs sor. Az `activeDays` és a `shifts` kulcsainak metszete a biztonságos.
- Régi exportnál a `S.sh` üres → a blokk üzenete és a `bs` „nincs adat”; semmiképp ne `NaN`-t írj a vászonra.

---

## 6. Integráció a dashboardba

### 6.1 DOM

A `#tab-research` szekcióban, a `weather` blokk **után**, ebben a sorrendben:

1. `data-blk="abc"` — E1
2. `data-blk="waterfall"` — E3
3. `data-blk="shift"` — E2

Ajánlott azonosítók (a tesztek és a harness miatt):

| Elemzés | blokk | canvasok | fejléc | forrás |
|---|---|---|---|---|
| E1 | `abc` | `cvAbcCurve`, `cvAbcClass` | `bsAbc` | `abcSrc` |
| E3 | `waterfall` | `cvWf`, `cvWfFactor` | `bsWf` | `wfSrc` |
| E2 | `shift` | `cvShiftRate`, `cvShiftScatter` | `bsShift` | `shiftSrc` |

Az E3 kapcsolója: `<button data-wfmode="group" class="on">Főcsoport</button> <button data-wfmode="product">Top termék</button>`; az E2-nél nincs új vezérlő (a szűrősáv az időszakot adja).

### 6.2 JS-függvények

```js
function abc(){ … }            // E1 teljes kártya
function waterfall(){ … }      // E3 teljes kártya
function schedule(){ … }       // E2 teljes kártya (a név ne ütközzön a beépített shift-tel)
function renderResearch(){renderInputs();basket();weather();abc();waterfall();schedule()}
function drawTweenables(){kpis();series();products();waiters();basket();weather();abc();waterfall();schedule();if(S.stock)renderStock()}
```

- Az E1/E3 számításait külön, cache-elhető függvénybe tedd (`abcData()`, `wfData()`), mert a `changeRange()` animáció alatt több tucatszor futnak. Cache-kulcs: `ds(R.from)+'|'+ds(R.to)` (+ az E3 bontásmódja). A cache-t a `load()` után üríteni kell (a `BKCACHE` mintájára).
- A `window.__csiga` exportba vedd fel: `abc, waterfall, schedule` (és ha van, `abcData`, `wfData`), hogy a Node-harness tudja hívni.
- A `data-wfmode` gombok kezelése a `[data-pair]` mintájára történjen (osztály + `aria-pressed` + újrarajzolás).

### 6.3 Animáció

- E1: az osztály-sávok százalékai és a görbe töréspontjai `animV`-vel; a görbe pontjait a cél-kumuláltból rajzold (nem kell külön interpolálni minden pontot).
- E3: a vízesés Δ-oszlopai `animV('wf:'+kulcs, delta, 0)`; a kezdő/záró érték fix. A faktor-sávok szintén.
- E2: a három rate-sáv `animV('shiftRate:'+műszak, érték, 0)`; a szórásdiagram pontjai statikusak (a szűrés után újrarajzolódnak).
- A fejléc-összefoglalók a végértéket mutassák, ne az animáltat.

---

## 7. Export- és adatváltozások összefoglalva

| Változás | Hol | Forma | Kötelező? |
|---|---|---|---|
| `shifts` mező a havi JSON-ban | `generator/export.py` `month_data()` | `[[nap, shift, staff_id], …]` | igen (E2) |
| `S.sh` betöltése | `web/index.html` `load()` | `[nap, shift, staff_id]` | igen (E2) |
| `staff.speed` / `staff.upsell` export | manifest `staff` | nem szükséges | nem (opcionális későbbi elemzéshez) |
| Elvitelarány | nincs exportváltozás | `S.pay[r][6]` | nem (A függelék) |

Parancsok a fejlesztés végén:

```bash
python3 -m generator.export --all
python3 -m unittest discover -s tests
node tests/dashboard_harness.js
python3 -m generator.serve     # http://localhost:8000 – kézi ellenőrzés
```

---

## 8. Tesztelés és elfogadási lista

### 8.1 Új egységtesztek (`tests/test_all.py`)

- **Export:** in-memory DB-be szúrj be egy `shifts` sort, hívd a `EXP.month_data(c,'2026-05')`-t, és ellenőrizd: `d["shifts"] == [[1,"reggeli",1]]`; üres hónapnál `[]`; a sorrend nap → shift → staff.
- **HTML-lint:** a három `data-blk`, a hat canvas-id, a három `bs`/`src` id, a `function abc(`, `function waterfall(`, `function schedule(`, a `SHIFT_WIN`, a `data-wfmode` jelen van; a blokkok a `#tab-research`-en belül vannak; nincs `<img`, nincs `src=`.
- **Sorrend:** az `abc` blokk a `basket`/`weather` után, a `waterfall` az `abc` után, a `shift` a `waterfall` után legyen a HTML-ben; a `renderResearch` hívja mindhármat.

### 8.2 Harness (`tests/dashboard_harness.js`)

- A betöltés után `__csiga.abc()`, `__csiga.waterfall()`, `__csiga.schedule()` ne dobjon hibát; a fejléc-szövegek ne legyenek üresek (ha van adat).
- Dátumváltás (`setRange(30)` + RAF-flush) után is fussanak le, és a számok változzanak.
- Régi export szimulálása: ideiglenesen töröld a `shifts` mezőt a betöltött hónapokból (vagy egy külön stub), és ellenőrizd, hogy az E2 „nincs adat” üzenetet ad, nem `NaN`-t.

### 8.3 Kézi ellenőrzés böngészőben

- Világos/sötét téma, asztali (1440 px) és mobil (360 px) szélesség.
- Mindhárom kártya csukható/nyitható, állapot újratöltés után megmarad.
- A szűrősávval 7 / 30 / 90 / 365 nap: mindhárom elemzés frissül, animál, a forrásor dátumai egyeznek.
- E3: a „Főcsoport” és „Top termék” váltás működik; a vízesés zár (kezdő + Δ-k = záró).
- E2: friss export után három sáv és szórásdiagram; régi exportnál üzenet.
- Konzol hibamentes; nyomtatásban minden blokk nyitva.

### 8.4 Elfogadási lista (Definition of Done)

1. A teljes 12 hónapos nézetben E1: **62 / 67 / 59** termék, **80,15% / 95,03%**, top 10 **34,9%**.
2. E2 friss exporttal: **18,7 / 25,3 / 18,7 e Ft/fő/óra**, és a plusz létszám **+17%** körüli óránkénti forgalom-növekedést mutat; kis mintára figyelmeztet.
3. E3 a 2026-10 → 2026-11 példán: **−4,18 M Ft**, ezen belül **−3,89 M volumen**, **−0,34 M kosár**, **+0,05 M kereszt**; a híd zár.
4. Egyik elemzés sem használ külső függőséget, nem törli a meglévő blokkokat, és a részleges mai napot kihagyja.
5. `python3 -m unittest discover -s tests` és `node tests/dashboard_harness.js` zöld; a HTML egyetlen `<script>`-et tartalmaz.
6. A három kártya szövege magyar, közérthető, és megmondja, **mit érdemes kezdeni** az eredménnyel (nem csak számokat mutat).

---

## 9. Verziózás, rollback, nyitott kérdések

### Rollback

A projekt konvenciója szerint minden mérföldkő után készül visszaállítási pont. Az `archive_no1` … `archive_no12` foglalt (`no9` = E1+K3, `no10` = E2 utáni állapot, `no11` = E3 utáni, `no12` = E3 + időjárás-jelmagyarázat + beosztás-példa). A checkpoint készítése:

```bash
mkdir -p archive_no12/web
cp web/index.html archive_no12/web/index.html
sha256sum web/index.html > archive_no12.sha256
```

Visszaállítás E3 utáni, de a magyarázatok előtti állapotra: `cp archive_no11/web/index.html web/index.html`; E3 előtti (E2 utáni) állapotra: `cp archive_no10/web/index.html web/index.html`; E2 előtti (E1 utáni) állapotra: `cp archive_no9/web/index.html web/index.html`. Az E3 minden kódváltozása a `web/index.html`-ben van; az export a `python3 -m generator.export --all` paranccsal újragenerálható.

Verzióemelés (`VERSION`, `manifest.version`, HANDOFF) **csak a felhasználó jóváhagyásával** történjen; a feladat önmagában nem kéri.

### Nyitott kérdések (a felhasználóval egyeztetendő)

1. **Műszakablakok:** a `shifts` csak neveket tárol. A javaslat: reggeli 9–13, napközbeni 14–17, esti 18–23. Erősítsd meg, mert a `reggeli` valójában 9–14 is lehet; a konstansok egy helyen legyenek, hogy egy sor legyen átírni.
2. **ABC-küszöbök:** 80/95% fix, vagy legyen állítható (pl. 70/90)? A brief a 80/95-öt írja le; állíthatóvá tenni plusz munka.
3. **Waterfall alapbontás:** főcsoport (4 kulcs, áttekinthető) vagy termék (top 8, részletesebb)? A brief a főcsoportot teszi alapértelmezetté, váltóval.
4. **Elvitelarány:** az A függelék opcionális; csak akkor építsd meg, ha a három kész és a felhasználó kéri.

---

## A függelék · Elvitelarány (opcionális, nem része a 3 elemzésnek)

A `pay` sorok 7. mezője (`r[6]`) az elviteles fizetések száma, már betöltve, de sehol nem használt. Export nélkül, kis munkával megépíthető:

- **Napi elvitelarány** (elviteles fizetés / összes fizetés) idővonalon, 7 napos mozgóátlaggal.
- **Óránkénti elvitelarány**, a hét napja × óra hőtérkép helyett egyszerű vonal vagy sáv.
- **Összefoglaló:** „A fizetések 22,3%-a elvitel; csúcs 12–14 óra között.”
- Ügyelj rá, hogy a részleges mai napot itt is hagyd ki, és hogy a `r[6]` a fizetések **számát** jelenti, nem a tételekét.

Ez a blokk csak akkor kerüljön be, ha a három fő elemzés már zöld; különben feleslegesen növeli a felületet.

---

## B függelék · Ellenőrző SQL-ek

```sql
-- ABC: termékbevétel és kumulált részesedés
WITH p AS (
  SELECT i.product_id, SUM(i.qty*i.unit_price_huf) rev
  FROM payment_items i GROUP BY 1
), c AS (
  SELECT product_id, rev,
         -- kumulált részesedés AZ ADOTT TERMÉK ELŐTT (a dashboard: az átlépő termék még az előző osztályba tartozik)
         100.0*COALESCE(SUM(rev) OVER (ORDER BY rev DESC
           ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING),0)
           / SUM(rev) OVER () AS prevcum
  FROM p
)
SELECT COUNT(*) FILTER (WHERE prevcum<80) AS a,
       COUNT(*) FILTER (WHERE prevcum>=80 AND prevcum<95) AS b,
       COUNT(*) FILTER (WHERE prevcum>=95) AS c
FROM c;

-- Beosztás: műszakonkénti létszám-eloszlás
SELECT shift, COUNT(*) AS napok, MIN(n) AS min_fo, MAX(n) AS max_fo
FROM (SELECT date, shift, COUNT(*) n FROM shifts GROUP BY 1,2)
GROUP BY shift;

-- Waterfall példa: havi bevétel és fizetésszám
SELECT substr(ts,1,7) AS honap, SUM(total_huf) AS rev, COUNT(*) AS fizetes
FROM payments GROUP BY 1 ORDER BY 1;
```
