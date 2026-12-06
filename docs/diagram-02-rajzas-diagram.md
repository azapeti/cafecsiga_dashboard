# Diagramkártya 02 · Rajzás-diagram (beeswarm)

> Minden elem egy pötty, a vízszintes helyzet az érték; a pöttyök fizikailag ütköznek, így a sűrűsödés kirajzolja az eloszlást. Csoportváltáskor animáltan átrendeződnek, a sávmagasság a csoport tényleges szóródásából számolódik. Egy HTML-fájl, Canvas 2D, külső könyvtár nélkül. Ez az md a HTML-diagramkártya teljes információs csomagja.
> Készítette: Udvari István, Data Analyst, Claude-dal (Fable 5.2 + Opus 5.5) · 2026. 11. 10. · Előzmény: „Ábratípusok · haladó galéria v2 (Fable)”, 6. ábra.

## 1. Mit mutat

- **Példa:** 220 üzlet 12 havi tagmegtartási aránya (%), kitalált adat. Pötty = üzlet, méret = taglétszám (sugár a gyökével arányos), szín = formátum (Hipermarket, Szupermarket, Kisbolt), függőleges vonal = a csoport mediánja.
- **Csoportosítás:** Együtt / Régió szerint (6 csoport) / Formátum szerint (3 csoport).
- **A függőleges kitérésnek nincs jelentése**, csak helyet ad a pöttyöknek.

### Mikor jó
- Üzletek, kampányok, partnerek, tagok összevetése, ha az átlag mögötti szórás a kérdés: kik a kilógók, melyik csoport szorosabb.
- Kb. 30 és 1 000 elem között, legfeljebb 6–8 csoporttal.

### Mikor nem
- Néhány ezer elem fölött: hisztogram vagy dobozdiagram.
- Húsz elem alatt: rendezett sávdiagram.
- Ha elemenként a pontos érték kell: táblázat.

### Eltérés a Fable-referenciától
A Fable-ábra fix 960 × 520-as vásznán régió szerint a 6 sáv egyenként kb. 72 egység magas, a pöttyök ennél jobban szóródnak, ezért a szintek összecsúsznak. Itt a sávmagasságot előszimuláció méri ki, és a vászon magassága animálva követi.

## 2. Hogyan készül (6 lépés)

1. **Célhely:** x = érték (tartomány az adatból, 5-ös kerekítéssel), y = a csoport sávjának közepe.
2. **Rugó:** kx 0,06, ky 0,035 (egy csoportnál 0,012), csillapítás 0,72/képkocka.
3. **Ütközés:** 3 kör/képkocka, minden átfedő pár szétlökve, min. távolság r₁ + r₂ + 1; vízszintesen 0,25-ös súllyal.
4. **Sávmagasság:** csoportosításonként egyszer, csoportonként 160 lépéses előszimuláció ugyanazzal a fizikával; sáv = max(64, 2·max|y − közép| + 22); vászon = 36 + Σsáv + 58, animálva.
5. **Rajz:** rács 5-ösével, felirat 10-esével; csoportnév, darabszám, medián; medián-vonal; sávelválasztó; pöttyök palettaszínnel.
6. **Interakció:** legközelebbi pötty kiemelve, tooltip a pontos értékkel; pontossági sor (vízszintes eltolódás átlaga és maximuma).

## 3. Adatbemenet

```json
{
  "valueLabel": "megtartási arány", "unit": "%", "decimals": 1, "sizeLabel": "tag",
  "fields": { "regio": ["Budapest","Közép-Dunántúl","…"], "formatum": ["Hipermarket","Szupermarket","Kisbolt"] },
  "colorBy": "formatum",
  "groupings": [ { "key": null, "label": "Együtt" }, { "key": "regio", "label": "Régió szerint" }, { "key": "formatum", "label": "Formátum szerint" } ],
  "items": [ { "label": "Budapest 1.", "value": 62.4, "size": 2310, "regio": 0, "formatum": 1 } ]
}
```
A mezőérték index a `fields` listájában.

```sql
-- T-SQL, példa táblanevekkel: 12 havi megtartás üzletenként
WITH bazis AS (
  SELECT DISTINCT StoreId, MemberId FROM dbo.Transactions
  WHERE TxDate >= '2024-10-01' AND TxDate < '2025-10-01'
), kovetes AS (
  SELECT DISTINCT StoreId, MemberId FROM dbo.Transactions
  WHERE TxDate >= '2025-10-01' AND TxDate < '2026-10-01'
)
SELECT s.StoreName AS label, s.Region AS regio, s.Format AS formatum,
       COUNT(*) AS size, 100.0 * COUNT(k.MemberId) / COUNT(*) AS value
FROM bazis b
JOIN dbo.Stores s ON s.StoreId = b.StoreId
LEFT JOIN kovetes k ON k.StoreId = b.StoreId AND k.MemberId = b.MemberId
GROUP BY s.StoreName, s.Region, s.Format
HAVING COUNT(*) >= 50;
```

## 4. Paletták

A színek a `colorBy` mező értékeihez sorban rendelődnek. Az „Egyéni” kategóriánként egy színválasztót ad. 4–5 kategória fölött a csoportosítás vigye a kategóriát, ne a szín.

| Paletta | Színek | Mikor |
|---|---|---|
| Nitro (Fable-referencia) | `#4db5dc` `#fcaf17` `#f0643c` `#b8c2cf` `#7ccf8a` `#c79bdc` | Nitro-anyag sötét színpadon; a Fable-galéria színei. |
| Nitro Design System | `#6cbbdd` `#fcaf17` `#e8eef2` `#f07a4a` `#8496ac` `#b8c2cf` | A Design System chart-1…6 sötét módú értékei, előírt sorrendben. |
| Okabe–Ito | `#e69f00` `#56b4e9` `#009e73` `#f0e442` `#0072b2` `#d55e00` `#cc79a7` | Színtévesztő-barát; ha a közönség nem ismert, vagy ügyfélnek megy. |
| Tableau 10 | `#4e79a7` `#f28e2b` `#e15759` `#76b7b2` `#59a14f` `#edc948` `#b07aa1` | Semleges, ismerős üzleti paletta; arculat nélküli anyagba. |
| Egyéni | kategóriánként 1 szín | Ügyfél-arculat, kampányszín. |

## 5. Specifikáció

| Elem | Előírás |
|---|---|
| Technológia | Egy HTML-fájl, Canvas 2D, vanilla JS, nincs könyvtár/CDN/font-link. Széles nézetben logikai szélesség 960, magasság a csoportosításból; élesség `min(devicePixelRatio, 2)`. |
| Mobil elrendezés | Kötelező: 640 px alatt CSS-képpontos vászon, rajzterület 12 … szélesség − 12, csoportfelirat a sáv fölött egy sorban (30 px fejléc), pöttysugár × clamp(rajzszélesség/730; 0,5; 1), rámutatási sugár +8. |
| Tengely | `[floor(min/5)·5, ceil(max/5)·5]`, rács 5-ösével, felirat 10-esével; rajzterület x 200…930. |
| Pöttyméret | sugár `3,5 + 10·√(méret / max méret)`. |
| Fizika | kx 0,06; ky 0,035 (egy csoportnál 0,012); csillapítás 0,72; ütközés 3 kör, min. táv r₁ + r₂ + 1, vízszintes súly 0,25. |
| Sávmagasság | Kötelező adaptív: 160 lépéses előszimuláció csoportonként; max(64, 2·max kitérés + 22); gyorsítótárazva; vászon animálva (k = 0,12). |
| Feliratok | Név (700, 13 px, fehér) + „n · medián X” (12 px, #B8C2CF) jobbra igazítva x = 174-nél; medián-vonal a pöttyök fölött, fehér 2 px sötét szegéllyel, a sáv 84%-a (max. 120); sávelválasztó fehér 8% alfa. |
| Szín | Kategória-paletta, pötty alfa 0,92, hovernél a többi 0,5; sötét színpad #252D44 → #151A28. |
| Interakció | Legközelebbi pötty (sugár + 4), fehér keret, tooltip: címke, érték, méret. Rajz csak látható állapotban. |
| Pontosság | Másodpercenként: vízszintes eltolódás átlaga és maximuma értékegységben. |
| Elérhetőség | `prefers-reduced-motion`: váltáskor 240 lépés azonnal, animáció nélkül. |

### API
```js
const s = Swarm.mount(canvas, data, { palette: 'nitro', tip: tipElem, onPalette: (colors, names) => {}, onAccuracy: (mean, max) => {} });
s.setGroup('regio' | 'formatum' | null);  s.setPalette('okabeIto' | ['#…', '#…', '#…']);
```
A canvas szülője `position: relative` legyen, benne a `.tip` elem. A CSS a HTML-kártyában található.

### Elfogadási ellenőrzőlista
1. Régió szerint (6 csoport) egyetlen pötty sem lóg át a szomszéd sáv elválasztóján.
2. A medián-vonal a valódi mediánnál áll (páros elemszámnál a két középső átlaga).
3. A legnagyobb vízszintes eltolódás kisebb, mint egy rácsköz.
4. Palettaváltáskor a pöttyök és a jelmagyarázat együtt váltanak; az Egyéni annyi színválasztót ad, ahány kategória van.
5. Telefonon (360 px) a csoportfeliratok a sávok fölött olvashatók, nincs vízszintes görgetés, a konzol hibamentes.

### Buktatók
- **Eltolódás:** sűrű csoportban az ütközés vízszintesen is mozdít; ezért a 0,25-ös súly, a pontossági sor és a pontos tooltip.
- **Kis elemszám:** 50 tag alatti üzlet aránya zajos; szűrd ki vagy jelöld.
- **Túl nagy pöttyök:** ha a legnagyobb sugár > a rácsköz fele, csökkentsd a 10-es szorzót.
- **Teljesítmény:** n² ütközésvizsgálat; ~1 000 elemig jó, fölötte rács-alapú szomszédkeresés.

## 6. Prompt (újragenerálás más adattal)

```text
Készíts egyetlen, önálló HTML-fájlt (külső könyvtár, CDN és font-link nélkül), világos és sötét móddal, egy rajzás-diagrammal (beeswarm) a mellékelt diagramkártya specifikációja és core-kódja (Swarm.mount) alapján. A core-t változtatás nélkül használd.

Adat: [ÍRD BE: mi egy pötty, pl. üzlet / kampány / tag], érték: [mező, egység, tizedes], méret: [mező], színezés: [kategória-mező], csoportosítások: [pl. Együtt / Régió szerint / Formátum szerint]. Az adat: [JSON vagy CSV ide, vagy: „találj ki következetes mintaadatot, és jelöld kitaláltnak”].
Paletta: [Nitro / Nitro DS / Okabe–Ito / Tableau / egyéni: #xxxxxx, …].
Arculat a lap többi részén: [Nitro / ügyfél neve és színei / semleges].

Elvárások:
- Minden elem egy pötty, fizikai ütközéssel; csoportváltáskor animált átrendeződés; a sávmagasság a csoport szóródásából számolódik, a sávok nem csúszhatnak össze.
- Csoportonként név, darabszám, medián és medián-vonal; tooltip a pontos értékkel; palettaválasztó és jelmagyarázat.
- Cím, alcím (mi a pötty, a méret, a szín, a vonal), az adatból számolt egymondatos megállapítás, pontossági sor, forrássor. Számok szóközös ezres tagolással, tizedesvesszővel.
- Telefonon is működjön, prefers-reduced-motion esetén ne animáljon, rajzoljon csak, ha látszik.
```

## 7. Core-kód

```js
/* ===== Rajzás-diagram · core (Canvas 2D, függőség nélkül) ===== */
const Swarm = (() => {
  'use strict';
  const PALETTES = {
    nitro:    { name: 'Nitro (Fable-referencia)', colors: ['#4db5dc', '#fcaf17', '#f0643c', '#b8c2cf', '#7ccf8a', '#c79bdc'], use: 'Nitro-anyag sötét színpadon; a Fable-galéria színei.' },
    nitroDS:  { name: 'Nitro Design System', colors: ['#6cbbdd', '#fcaf17', '#e8eef2', '#f07a4a', '#8496ac', '#b8c2cf'], use: 'A Design System chart-1…6 sötét módú értékei, előírt sorrendben.' },
    okabeIto: { name: 'Okabe–Ito', colors: ['#e69f00', '#56b4e9', '#009e73', '#f0e442', '#0072b2', '#d55e00', '#cc79a7'], use: 'Színtévesztő-barát; ha a közönség nem ismert, vagy ügyfélnek megy.' },
    tableau:  { name: 'Tableau 10', colors: ['#4e79a7', '#f28e2b', '#e15759', '#76b7b2', '#59a14f', '#edc948', '#b07aa1'], use: 'Semleges, ismerős üzleti paletta; arculat nélküli anyagba.' }
  };
  const TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const fmtInt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  const fmtDec = (n, d) => n.toFixed(d).replace('.', ',');
  const median = a => { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
  function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  // FIZIKA: egy lépés (rugó + csillapítás + ütközésfeloldás). P: pöttyök {x,y,vx,vy,rad,tx,ty}
  function step(P, ky) {
    for (const s of P) { s.vx += (s.tx - s.x) * .06; s.vy += (s.ty - s.y) * ky; s.vx *= .72; s.vy *= .72; s.x += s.vx; s.y += s.vy; }
    for (let it = 0; it < 3; it++) for (let a = 0; a < P.length; a++) for (let b = a + 1; b < P.length; b++) {
      const p = P[a], q = P[b], dx = q.x - p.x, dy = q.y - p.y, min = p.rad + q.rad + 1, d2 = dx * dx + dy * dy;
      if (d2 < min * min && d2 > 1e-6) { const d = Math.sqrt(d2), o = (min - d) / 2, nx = dx / d, ny = dy / d; p.x -= nx * o * .25; p.y -= ny * o; q.x += nx * o * .25; q.y += ny * o; }
    }
  }

  function mount(cv, data, opt = {}) {
    const c = cv.getContext('2d'), FONT = getComputedStyle(cv).fontFamily || 'Verdana,sans-serif', BOT = 58;
    const items = data.items, vals = items.map(d => d.value), maxSize = Math.max(...items.map(d => d.size));
    const v0 = Math.floor(Math.min(...vals) / 5) * 5, v1 = Math.ceil(Math.max(...vals) / 5) * 5;
    const R = rng(42), P = items.map(d => ({ d, j1: R(), j2: R(), x: 0, y: 0, vx: 0, vy: 0, tx: 0, ty: 0, rad: 4 }));
    let G = null, key = null, colors = null, LH = 520, LHt = 520, bands = [], cache = {}, mx = -1, my = -1, hov = null;
    const xs = v => G.L + (v - v0) / (v1 - v0) * (G.RGT - G.L);
    const groupOf = p => key == null ? 0 : p.d[key], names = () => key == null ? [opt.allLabel || 'Mind'] : data.fields[key];

    // ELRENDEZÉS: széles (≥ 640 px) = 960 egységes vászon, feliratok balra; keskeny = CSS-képpontos vászon, feliratok a sáv fölött
    function geom() {
      const cw = cv.clientWidth || 960, narrow = cw < 640, LW = narrow ? Math.max(300, Math.round(cw)) : 960;
      const L = narrow ? 12 : 200, RGT = LW - (narrow ? 12 : 30);
      return { narrow, LW, L, RGT, LABX: narrow ? L : 174, HEAD: narrow ? 30 : 0, T: narrow ? 8 : 36, k: narrow ? clamp((RGT - L) / 730, .5, 1) : 1 };
    }
    function applyGeom() {
      const old = G; G = geom();
      P.forEach(p => { p.rad = (3.5 + 10 * Math.sqrt(p.d.size / maxSize)) * G.k; p.tx = xs(p.d.value);
        if (!old) { p.x = G.LW / 2 + (p.j1 - .5) * G.LW * .3; p.y = 200 + (p.j2 - .5) * 100; } else p.x *= G.LW / old.LW; });
      cache = {}; layout(!!old && !calm);
    }
    // SÁVMAGASSÁG: csoportonkénti előszimuláció, gyorsítótárazva
    function bandHeights(k) {
      if (cache[k]) return cache[k];
      const n = k == null ? 1 : data.fields[k].length, ky = n > 1 ? .035 : .012, out = [];
      for (let g = 0; g < n; g++) {
        const r = rng(7 + g), sim = P.filter(p => (k == null ? 0 : p.d[k]) === g).map(p => ({ rad: p.rad, tx: p.tx, ty: 0, x: p.tx + (r() - .5) * 40, y: (r() - .5) * 40, vx: 0, vy: 0 }));
        for (let i = 0; i < 160; i++) step(sim, ky);
        const ext = sim.reduce((m, s) => Math.max(m, Math.abs(s.y) + s.rad), 0);
        out.push(Math.max(64, 2 * ext + 22) + G.HEAD);
      }
      return (cache[k] = out);
    }
    function layout(animate) {
      const hs = bandHeights(key); let y = G.T;
      bands = hs.map((h, i) => { const c0 = y + G.HEAD + (h - G.HEAD) / 2, b = { h, c: c0, cur: animate && bands[i] ? bands[i].cur : c0 }; y += h; return b; });
      LHt = Math.round(y + BOT); if (!animate) LH = LHt;
      names().forEach((n, i) => { const v = P.filter(p => groupOf(p) === i).map(p => p.d.value); Object.assign(bands[i], { n, cnt: v.length, md: v.length ? median(v) : NaN }); });
      if (calm) { bands.forEach(b => b.cur = b.c); P.forEach(p => p.ty = bands[groupOf(p)].c); for (let i = 0; i < 240; i++) step(P, bands.length > 1 ? .035 : .012); }
    }
    function fit() {
      const d = Math.min(devicePixelRatio || 1, 2), pw = Math.max(2, Math.round(cv.clientWidth * d)), ph = Math.round(pw * LH / G.LW);
      if (cv.width !== pw || cv.height !== ph) { cv.width = pw; cv.height = ph; }
      c.setTransform(pw / G.LW, 0, 0, ph / LH, 0, 0);
    }
    const setPalette = p => { const base = Array.isArray(p) ? p : PALETTES[p].colors, n = data.fields[data.colorBy].length;
      colors = Array.from({ length: n }, (_, i) => base[i % base.length]); opt.onPalette && opt.onPalette(colors, data.fields[data.colorBy]); };

    const ptr = e => { const r = cv.getBoundingClientRect(); mx = (e.clientX - r.left) / r.width * G.LW; my = (e.clientY - r.top) / r.height * LH; };
    cv.addEventListener('pointermove', ptr); cv.addEventListener('pointerdown', ptr); cv.addEventListener('pointerleave', () => { mx = -1; });
    let vis = false, accT = 0; new IntersectionObserver(es => vis = es[0].isIntersecting, { rootMargin: '80px' }).observe(cv);
    new ResizeObserver(() => { const g = geom(); if (G && (g.narrow !== G.narrow || (g.narrow && g.LW !== G.LW))) applyGeom(); }).observe(cv);

    function frame(ms) {
      requestAnimationFrame(frame); if (!vis) return;
      LH = calm ? LHt : (Math.abs(LHt - LH) < .5 ? LHt : LH + (LHt - LH) * .12);
      const k = LH === LHt ? 1 : .12;
      bands.forEach(b => b.cur = b.cur + (b.c - b.cur) * (calm ? 1 : k));
      P.forEach(p => p.ty = bands[groupOf(p)].cur);
      if (!calm) step(P, bands.length > 1 ? .035 : .012);
      fit();
      const { LW, L, RGT, LABX, HEAD, T, narrow } = G, B = LH - BOT, u = data.unit || '';
      const bg = c.createLinearGradient(0, 0, 0, LH); bg.addColorStop(0, '#252d44'); bg.addColorStop(1, '#151a28'); c.fillStyle = bg; c.fillRect(0, 0, LW, LH);
      c.textBaseline = 'middle'; c.font = '12px ' + FONT;
      for (let v = v0; v <= v1; v += 5) { c.strokeStyle = v % 10 ? '#ffffff0d' : '#ffffff1f'; c.lineWidth = 1; c.beginPath(); c.moveTo(xs(v), T - (narrow ? 0 : 10)); c.lineTo(xs(v), B + 6); c.stroke();
        if (v % 10 === 0) { c.fillStyle = '#b8c2cf'; c.textAlign = 'center'; c.fillText(v + u, clamp(xs(v), L + 14, RGT - 14), B + 22); } }
      c.fillStyle = '#8496ac'; c.textAlign = 'right'; c.fillText((data.valueLabel || 'érték') + ' →', RGT, B + 40);
      // sávok: elválasztó + feliratok
      bands.forEach((b, i) => {
        const top = b.cur - HEAD - (b.h - HEAD) / 2, stat = fmtInt(b.cnt) + ' ' + (data.itemLabel || 'elem') + ' · medián ' + fmtDec(b.md, data.decimals ?? 1) + u;
        if (i > 0) { c.strokeStyle = '#ffffff14'; c.lineWidth = 1; c.beginPath(); c.moveTo(narrow ? 0 : 16, top); c.lineTo(narrow ? LW : RGT, top); c.stroke(); }
        if (narrow) { c.textAlign = 'left'; c.fillStyle = '#fff'; c.font = '700 13px ' + FONT; c.fillText(b.n, LABX, top + 16);
          const w = c.measureText(b.n).width; c.font = '12px ' + FONT; c.fillStyle = '#b8c2cf'; c.fillText(' · ' + stat, LABX + w, top + 16); }
        else { c.textAlign = 'right'; c.fillStyle = '#fff'; c.font = '700 13px ' + FONT; c.fillText(b.n, LABX, b.cur - 8);
          c.font = '12px ' + FONT; c.fillStyle = '#b8c2cf'; c.fillText(stat, LABX, b.cur + 9); }
      });
      // pöttyök
      hov = null; let best = 1e9; if (mx >= 0) for (const p of P) { const d = Math.hypot(p.x - mx, p.y - my); if (d < p.rad + (narrow ? 8 : 4) && d < best) { best = d; hov = p; } }
      for (const p of P) { c.globalAlpha = hov && hov !== p ? .5 : .92; c.fillStyle = colors[p.d[data.colorBy]]; c.beginPath(); c.arc(p.x, p.y, p.rad, 0, TAU); c.fill();
        if (p === hov) { c.globalAlpha = 1; c.strokeStyle = '#fff'; c.lineWidth = 2; c.stroke(); } }
      c.globalAlpha = 1;
      // medián-vonalak a pöttyök fölött, sötét szegéllyel
      bands.forEach(b => { const hh = Math.min(60, (b.h - HEAD) * .42), x = xs(b.md);
        [['#151a28', 4], ['#fff', 2]].forEach(([col, w]) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(x, b.cur - hh); c.lineTo(x, b.cur + hh); c.stroke(); }); });
      // tooltip
      const tip = opt.tip;
      if (tip) { if (hov) { const W = cv.clientWidth, s = W / LW, d = hov.d;
          tip.innerHTML = '<b>' + d.label + '</b>' + (data.valueLabel || 'érték') + ': ' + fmtDec(d.value, data.decimals ?? 1) + u + '<br>' + fmtInt(d.size) + ' ' + (data.sizeLabel || '');
          tip.style.display = 'block'; tip.style.transform = 'translate(' + clamp(hov.x * s + 14, 4, W - tip.offsetWidth - 4) + 'px,' + clamp(hov.y * s - 54, 4, cv.clientHeight - 60) + 'px)'; }
        else tip.style.display = 'none'; }
      // pontosság (másodpercenként), értékegységben
      if (opt.onAccuracy && ms - accT > 1000) { accT = ms; const dv = P.map(p => Math.abs(p.x - p.tx) / (RGT - L) * (v1 - v0)); opt.onAccuracy(dv.reduce((a, b) => a + b, 0) / dv.length, Math.max(...dv)); }
    }
    setPalette(opt.palette || 'nitro'); applyGeom(); requestAnimationFrame(frame);
    return { setGroup: k => { key = k; layout(true); }, setPalette, groups: () => bands.map(b => ({ name: b.n, n: b.cnt, median: b.md })) };
  }
  return { mount, PALETTES, median, fmtInt, fmtDec };
})();
```
