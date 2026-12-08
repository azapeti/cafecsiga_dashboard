// Node-os harness a web/index.html logikájához (stub DOM + stub canvas). Valódi böngészőt NEM helyettesít.
// Futtatás: python3 -m generator.export && node tests/dashboard_harness.js
const fs = require('fs'), path = require('path'), vm = require('vm');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'web/index.html'), 'utf8');
const code = html.match(/<script>([\s\S]*)<\/script>/)[1];
const calls = {draw: 0, text: 0};
const ctx = new Proxy({}, {get: (t, k) => k === 'measureText' ? (s => ({width: String(s).length * 6.5}))
  : k === 'createLinearGradient' ? (() => ({addColorStop() {}}))
  : (k in t ? t[k] : (...a) => { if (['fillRect', 'arc', 'stroke', 'fill'].includes(k)) calls.draw++; if (k === 'fillText') calls.text++; }),
  set: (t, k, v) => (t[k] = v, true)});
function el(id) {
  const o = {id, style: {}, dataset: {}, hidden: false, value: '', textContent: '', innerHTML: '', clientWidth: 700, options: [], listeners: {},
    classList: {toggle() {}, add() {}, remove() {}}, getContext: () => ctx, getBoundingClientRect: () => ({left: 0, top: 0, width: 700, height: 300}),
    addEventListener(e, f) { o.listeners[e] = f; }, removeEventListener() {}, setAttribute() {}, getAttribute: () => null, appendChild(c) { o.options.push(c); }, closest: () => null, offsetWidth: 100,
    insertAdjacentHTML(_pos, s) { o.innerHTML += s; }, querySelector: () => null, querySelectorAll: () => []};
  return o;
}
const els = {};
const document = {getElementById: id => els[id] || (els[id] = el(id)), querySelectorAll: () => [], createElement: () => el('opt'),
  documentElement: {getAttribute: () => null, setAttribute() {}}};
const sb = {document, console, Intl, Math, Date, JSON, Set, Object, Array, Number, String, Promise, isNaN, parseInt, setTimeout, clearTimeout, setInterval: () => 0,
  localStorage: {_d: {}, getItem(k) { return this._d[k] ?? null; }, setItem(k, v) { this._d[k] = String(v); }},
  getComputedStyle: () => ({getPropertyValue: () => '#4db5dc'}),
  // a reduced-motion ne legyen aktív (a Swarm akkor egyszerre ültetne le 240 lépést),
  // a színséma továbbra is „világos”, mint korábban
  matchMedia: q => ({matches: !String(q).includes('reduced-motion') && !String(q).includes('max-width')}),
  fetch: async (u) => { const f = path.join(root, 'export', u.replace(/^data\//, '').split('?')[0]);
    if (!fs.existsSync(f)) return {ok: false, status: 404}; const j = JSON.parse(fs.readFileSync(f, 'utf8')); return {ok: true, status: 200, json: async () => j}; }};
sb.window = sb; sb.devicePixelRatio = 1; sb.innerWidth = 1000; sb.addEventListener = () => {};
// görgetés + animáció-idő a stubban (a valódi scrollTo/performance itt nincs)
sb.scrollY = 137; sb.__scroll = null; sb.scrollTo = (x, y) => { sb.__scroll = [x, y]; };
sb.__now = 0; sb.performance = {now: () => sb.__now};
// ---- rAF-sor + observer-stubok: a Swarm (F3/F4) ezek nélkül nem indulna el
const rafQ = [], rafErr = [];
sb.requestAnimationFrame = f => { rafQ.push(f); return rafQ.length; };
sb.cancelAnimationFrame = () => {};
sb.IntersectionObserver = class { constructor(cb) { this.cb = cb; } observe(el) { this.cb([{isIntersecting: true, target: el}]); } disconnect() {} unobserve() {} };
sb.ResizeObserver = class { constructor() {} observe() {} disconnect() {} unobserve() {} };
sb.__flushRAF = n => { for (let i = 0; i < (n || 1); i++) { const q = rafQ.splice(0);
  for (const f of q) { try { f(Date.now()); } catch (e) { rafErr.push(e); } } } };
sb.__rafErr = rafErr;
vm.createContext(sb); vm.runInContext(code, sb);
(async () => {
  const g = sb.window.__csiga; await g.ready; let ok = true;
  const chk = (n, c) => { console.log((c ? 'OK   ' : 'HIBA ') + n); if (!c) ok = false; };
  sb.__flushRAF(3);
  chk('F1–F4: a rajzás-ábrák kirajzolódnak (rAF)', calls.draw > 0);
  g.setRange(g.S.last - 29, g.S.last, '30'); g.redraw(); g.swarm(); sb.__flushRAF(3);
  chk('eloszlás fejléc-összefoglaló', /számla/.test(els.bsDist.textContent) && /Legjobb nap/.test(els.bsDist.textContent));
  chk('eloszlás forrássor (500 Ft-os sávok)', /500 Ft-os sávok/.test(els.distSrc.textContent));
  chk('felszolgálói ábrák fejléc-összefoglaló', /fő/.test(els.bsSwarm.textContent) && /alkohol/.test(els.bsSwarm.textContent));
  chk('F3–F4 forrássor', /F3: pötty = nap/.test(els.swarmSrc.textContent) && /F4: \d+ teljes nap/.test(els.swarmSrc.textContent) && /időszak: /.test(els.swarmSrc.textContent));
  chk('F3 jelmagyarázat (szerepek)', /pultos|pincér|üzletvezető/.test(els.lgF3.innerHTML));
  chk('F4 jelmagyarázat (hétvége)', /Hétköznap/.test(els.lgF4.innerHTML));
  els.f3Group.onchange({target: {value: 'szerep'}}); sb.__flushRAF(2);
  chk('F3 csoportosítás váltás (szerep)', /pultos|pincér/.test(els.lgF3.innerHTML));
  els.f3Group.onchange({target: {value: 'egyutt'}}); sb.__flushRAF(2);
  chk('F3 csoportosítás: együtt = 1 sáv', rafErr.length === 0 && g.f3Groups() === 1);
  chk('F3 együtt: újrarajzolás után is 1 sáv (mentett érték)', (g.swarm(), sb.__flushRAF(2), g.f3Groups() === 1));
  els.f3Group.onchange({target: {value: 'pincer'}}); sb.__flushRAF(2);
  chk('F3 pincér: több sáv', g.f3Groups() > 1);
  g.setVMode('violin'); g.dist();
  chk('violin nézet hiba nélkül', /csak felhő/.test(els.vmHint.textContent));
  g.setVMode('rain'); g.dist();
  chk('raincloud nézet hiba nélkül', /felhő \+ doboz/.test(els.vmHint.textContent));
  chk('F1–F4 hiba nélkül fut', rafErr.length === 0);
  const d0b = calls.draw; g.basket();
  chk('K1–K2 kirajzolódik', calls.draw > d0b);
  chk('K1–K2 fejléc-összefoglaló', /fizetés/.test(els.bsBasket.textContent) && /átlag/.test(els.bsBasket.textContent));
  chk('szimulált-adat figyelmeztetés', /Szimulált adat/.test(els.basketWarn.innerHTML));
  chk('K2 tooltip (név, lift, support)', /lift .*× · support .*%/.test(els.cvPairs._hit(200, 20) || ''));
  chk('adat betöltve', g.S.pay.length > 1000 && g.S.sales.length > 1000 && g.S.wx.length > 1000);
  chk('készlet betöltve', g.S.stock && g.S.stock.items.length === 60);
  chk('KPI-k renderelve (4 kártya)', /(Mai|Heti|Havi|90 napi|12 havi|Napi|Időszaki) bevétel/.test(els.kpis.innerHTML) && /Legjobb termék/.test(els.kpis.innerHTML) && /Készlet-riasztások/.test(els.kpis.innerHTML) && (els.kpis.innerHTML.match(/class="kpi"/g) || []).length === 4);
  // az időszakváltásnak a főoldali kártyákon is látszania kell (nem csak a lendületnek)
  const kpiVal = () => (els.kpis.innerHTML.match(/class="v">([^<]*)</) || [])[1];
  g.setRange(g.S.last, g.S.last, 'today'); g.redraw(); const vToday = kpiVal();
  chk('KPI: Ma felirat', /Mai bevétel/.test(els.kpis.innerHTML) && /a mai nap/.test(els.kpis.innerHTML));
  g.setRange(g.S.last - 6, g.S.last, '7'); g.redraw(); const vWeek = kpiVal();
  chk('KPI: Hét felirat', /Heti bevétel/.test(els.kpis.innerHTML) && /az elmúlt 7 nap/.test(els.kpis.innerHTML));
  chk('KPI: a heti összeg nagyobb a napiénál (' + vToday + ' -> ' + vWeek + ')', vToday !== vWeek && /fizetés/.test(els.bsKpis.textContent));
  g.setRange(g.S.last - 89, g.S.last, '90'); g.redraw();
  chk('KPI: 90 nap felirat', /90 napi bevétel/.test(els.kpis.innerHTML) && /az elmúlt 90 nap/.test(els.kpis.innerHTML));
  g.setRange(g.S.last - 364, g.S.last, '365'); g.redraw();
  chk('KPI: 12 hó felirat', /12 havi bevétel/.test(els.kpis.innerHTML) && /az elmúlt 12 hónap/.test(els.kpis.innerHTML));
  chk('összefoglaló mondat az időszakról', /Az elmúlt 12 hónapban|nincs elég adat/.test(els.daySummary.textContent));
  chk('időszakgombok: 90 nap és 12 hó gombként', /data-q="90"/.test(html) && /data-q="365"/.test(html) && !/id="moreRange"/.test(html));
  chk('Összevetés: a +/− érték zöld/piros osztályt kap', /class="v (up|dn)">[▲▼]/.test(els.kpis.innerHTML) && /\.kpi \.v\.up\{color:var\(--ok\)\}\.kpi \.v\.dn\{color:#EF4444\}/.test(html));
  g.setRange(g.S.last - 29, g.S.last, '30'); g.redraw();
  chk('canvas rajzolt', calls.draw > 120 && calls.text > 70);
  chk('eladatlan sor', /Eladatlan/.test(els.unsold.textContent));
  chk('időjárás-összegzés', /Korreláció/.test(els.wxInfo.textContent));
  chk('hőtérkép fejléc-összefoglaló', /Csúcs: |nincs teljes nap/.test(els.bsHeat.textContent));
  chk('hőtérkép mondat', /a csúcs: átlag|nincs értékelhető minta/.test(els.htIns.textContent));
  chk('hőtérkép forrás', /teljes nap/.test(els.htSrc.textContent));
  chk('hőtérkép adattábla 7×24', (els.htTbl.innerHTML.match(/<th class="n">/g) || []).length === 24 && (els.htTbl.innerHTML.match(/<tr>/g) || []).length === 8);
  chk('WebGL nélküli tartalék nem dob hibát', /domborzat/.test(els.htBox.innerHTML));
  const M = g.heatMatrix(), inf = g.htInfo(M);
  chk('hőtérkép-mátrix 7×24', M.values.length === 7 && M.values.every(r => r.length === 24));
  chk('zárva 0–8 óra', M.values.every(r => r.slice(0, 9).every(v => v === 0)));
  chk('hőtérkép 3D/2D/cellás nézet, paletta-vezérlő nélkül', /data-htview="3d"/.test(html) && /data-htview="2d"/.test(html) && /data-htview="cells"/.test(html) && !/id="htPal"/.test(html));
  chk('hőtérkép desktopon 3D az alapnézet', g.htView() === '3d' && els.htBox.dataset.view === '3d');
  const wrev = (els.waiters.innerHTML.match(/<tr>/g) || []).length;
  chk('pincér-összevetés táblázat (fejléc + sorok)', wrev > 1 && /Kosárérték/.test(els.waiters.innerHTML) && /Ft/.test(els.bsWaiters.textContent));
  chk('címke: teljes (≥36 px)', g.labelText(83784, 40) === '83 784');
  chk('címke: tömör (23–36 px)', g.labelText(83784, 24) === '84e');
  chk('címke: rejtett (<23 px)', g.labelText(83784, 10) === '' && g.labelText(83784, 22) === '');
  chk('címke: zárva 0–8', g.labelText(0, 40) === '' && g.labelText(0, 24) === '');
  chk('címke: 100 e felett', g.labelText(100748, 24) === '101e');
  chk('címke: ezres alatt', g.labelText(840, 24) === '840' && g.labelText(40, 24) === '');
  g.setRange(g.S.last - 29, g.S.last, '30'); g.redraw();
  const M2 = g.heatMatrix(), inf2 = g.htInfo(M2);
  const wd = d => ((d + 3) % 7 + 7) % 7;
  const full = d => d !== g.S.partial;
  let s = 0; const dd = new Set();
  for (const p of g.S.pay) if (p[0] >= g.R.from && p[0] <= g.R.to && full(p[0]) && wd(p[0]) === inf2.j) { dd.add(p[0]); if (p[1] === inf2.i) s += p[4]; }
  const n = dd.size;
  chk('csúcs a nyers adatokból (' + inf2.v + ')', n > 0 && Math.round(s / n) === inf2.v);
  for (const q of ['today', '7', '90', '365']) { q === 'today' ? g.setRange(g.S.last, g.S.last, q) : g.setRange(g.S.last - (+q) + 1, g.S.last, q); g.redraw(); chk('tartomány ' + q + ' (' + g.granOf() + ')', true); }
  for (const gr of ['hour', 'day', 'week', 'month']) { g.R.gran = gr; g.redraw(); chk('bontás ' + gr, true); }
  g.R.gran = 'auto'; g.setRange(g.S.last - 5, g.S.last, ''); g.redraw(); chk('rövid időszak: "legalább 14 nap" üzenet nem dob hibát', true);
  g.setRange(g.S.last - 29, g.S.last, '30');
  g.renderStock(); chk('készlet tábla', (els.stTable.innerHTML.match(/data-id/g) || []).length === 60);
  chk('riasztás-sáv', /Rendelni kell/.test(els.stAlert.innerHTML) || g.S.stock.items.every(i => i.status !== 'RENDELNI KELL'));
  const before = (els.stKpis.innerHTML.match(/class="v">(\d+)</) || [])[1];
  g.ST.what = 40; g.renderStock(); const after = (els.stKpis.innerHTML.match(/class="v">(\d+)</) || [])[1];
  chk('készletküszöb csúszka változtat (' + before + ' -> ' + after + ')', +after >= +before && /Csak megjelenítés/.test(els.stWhatNote.textContent));
  g.ST.what = null; g.ST.status = 'OK'; g.renderStock(); chk('szűrés állapotra', (els.stTable.innerHTML.match(/data-id/g) || []).length < 60);
  g.ST.status = ''; g.ST.sort = 'days'; g.ST.sel = 5; g.renderStock(); chk('rendezés + kijelölt elem grafikon', /Készletszint – /.test(els.stDetT.textContent));
  // minden tartomány- és bontásváltás után az F1–F4 ábrák is hibamentesen futnak-e
  for (const [f, t] of [[g.S.last, g.S.last], [g.S.last - 6, g.S.last], [g.S.last - 364, g.S.last]]) {
    g.setRange(f, t, ''); g.redraw(); sb.__flushRAF(3);
  }
  chk('F1–F4 hiba nélkül a szélsőséges időszakokban is', rafErr.length === 0);
  const hdrOk = /számla|nincs adat/.test(els.bsDist.textContent) && /(fő|nincs adat)/.test(els.bsSwarm.textContent) && /alkohol/.test(els.bsSwarm.textContent);
  if (!hdrOk) console.log('   (bsDist=' + JSON.stringify(els.bsDist.textContent) + ' bsSwarm=' + JSON.stringify(els.bsSwarm.textContent) + ')');
  chk('eloszlás- és felszolgálói fejléc minden időszakban', hdrOk);
  // ragadó sáv, G03 fül, időszakra szűrt kosár, animáció, görgetés-megőrzés
  chk('ragadó szűrősáv a nav és a main között', /<nav>[\s\S]*?<\/nav>\s*<div class="filterbar">[\s\S]*?<main>/.test(html));
  chk('G03 fül + szekció', /data-tab="research"/.test(html) && /<section id="tab-research"/.test(html));
  g.setTab('research');
  chk('G03 fülre váltás', g.tabOf() === 'research' && /Kosárelemzés/.test(html));
  g.setRange(g.S.last - 364, g.S.last, '365'); const bAll = g.basketRange();
  g.setRange(g.S.last - 6, g.S.last, '7'); const b7 = g.basketRange();
  chk('kosár időszak-szűrés (' + (b7 ? b7.payments : 0) + ' vs ' + (bAll ? bAll.payments : 0) + ')',
    !!(bAll && b7 && b7.payments > 0 && b7.payments < bAll.payments));
  g.setTab('sales'); g.basket();
  chk('kosár forrássor a kiválasztott időszakról', /kiválasztott időszak/.test(els.basketSrc.textContent) && /fizetés/.test(els.bsBasket.textContent));
  g.setRange(g.S.first, g.S.last, ''); g.abc(); sb.__flushRAF(3);
  const ab = g.abcData();
  chk('ABC osztályok 62/67/59', ab.cnt.join('/') === '62/67/59');
  chk('ABC kumulált 80,13% / 95,01% (részleges nap nélkül)', ab.rows[ab.cnt[0] - 1].cum.toFixed(2) === '80.13' && ab.rows[ab.cnt[0] + ab.cnt[1] - 1].cum.toFixed(2) === '95.01');
  chk('ABC fejléc (62 termék, 80,1%, top 10 34,9%)', /62 termék \(33%\) adja a bevétel 80,1%-át · top 10: 34,9%/.test(els.bsAbc.textContent));
  chk('ABC forrássor (188 termék, fizetés)', /188 termék/.test(els.abcSrc.textContent) && /fizetés/.test(els.abcSrc.textContent));
  chk('ABC tooltip (rangsor, összesített, osztály)', /összesített \d+,\d+% · [ABC] osztály/.test(els.cvAbcCurve._hit(600, 100) || ''));
  chk('ABC osztály-tooltip', /A osztály/.test(els.cvAbcClass._hit(200, 80) || ''));
  g.setAbcFilter('', ''); g.abcTable();
  const abRows = h => (h.match(/data-rank=/g) || []).length;
  chk('ABC lista: minden termék (188 sor)', abRows(els.abcTable.innerHTML) === 188);
  chk('ABC lista: fejléc + osztályjelvény', /<th class="n">Bevétel<\/th>/.test(els.abcTable.innerHTML) && /class="abcbadge"/.test(els.abcTable.innerHTML));
  g.setAbcFilter('0', '');
  chk('ABC lista: A szűrő (62 sor, csak A)', abRows(els.abcTable.innerHTML) === 62 && !/>B<\/span>|>C<\/span>/.test(els.abcTable.innerHTML));
  g.setAbcFilter('2', '');
  chk('ABC lista: C szűrő (59 sor)', abRows(els.abcTable.innerHTML) === 59);
  g.setAbcFilter('', 'zzzqqq');
  chk('ABC lista: nincs találat üzenet', /Nincs a szűrésnek megfelelő termék/.test(els.abcTable.innerHTML));
  g.setAbcFilter('', ''); g.abcTable();
  chk('ABC lista: szűrő visszaállítva', abRows(els.abcTable.innerHTML) === 188);
  g.setRange(g.S.last, g.S.last, ''); g.abc(); sb.__flushRAF(3);
  chk('ABC üres/részleges időszak nem dob hibát', !/NaN/.test(els.bsAbc.textContent + els.abcSrc.textContent));
  // ---- E3: bevételváltozás-waterfall (sales-híd + pay-faktorok)
  const wfDay = s => Math.floor(Date.UTC(+s.slice(0,4), +s.slice(5,7)-1, +s.slice(8,10))/864e5);
  g.setWfMode('group');
  g.setRange(wfDay('2026-11-01'), wfDay('2026-11-30'), ''); g.waterfall(); sb.__flushRAF(3);
  const wfD = g.wfData(), wf = wfD.factors;
  const wfDeltaSum = wfD.cols.filter(c => c.kind === 'delta').reduce((s, c) => s + c.delta, 0);
  chk('E3 híd zár (sales alapon)', wfD.ok && Math.abs(wfD.prevTotal + wfDeltaSum - wfD.curTotal) < 1);
  chk('E3 faktorok összege = teljes Δ (pay alapon)', wf && Math.abs(wf.vol + wf.basket + wf.cross - wf.delta) < 1e-6);
  chk('E3 2026-10 → 2026-11: −4,18 M / −3,89 M / −0,34 M',
    /2026-10 → 2026-11 · −4,18 M Ft · fizetésszám −3,89 M · kosárérték −0,34 M/.test(els.bsWf.textContent));
  chk('E3 faktor-értékek (−3 894 619 / −338 307 / +49 527)', wf &&
    Math.round(wf.delta) === -4183400 && Math.round(wf.vol) === -3894619 &&
    Math.round(wf.basket) === -338307 && Math.round(wf.cross) === 49527);
  chk('E3 forrássor (két időszak, bontás, szimulált adat)',
    /előző: 2026-10-01 – 2026-10-31 · mostani: 2026-11-01 – 2026-11-30/.test(els.wfSrc.textContent) &&
    /bontás: főcsoport/.test(els.wfSrc.textContent) && /szimulált adat/.test(els.wfSrc.textContent));
  chk('E3 W1 tooltip (előző, most, Δ, részesedés)',
    /előző: .* Ft · most: .* Ft<br>Δ −.* · a teljes változás [\d,]+%-a/.test(els.cvWf._hit(300, 100) || ''));
  chk('E3 W2 mondat (mit érdemes kezdeni)', /A visszaesés 93%-a a kevesebb fizetésből jött/.test(els.wfFactorNote.textContent));
  g.setWfMode('product'); g.waterfall(); sb.__flushRAF(3);
  const wdp = g.wfData();
  chk('E3 top termék mód: 5 + Egyéb, híd zár', wdp.deltas.length === 6 &&
    /Egyéb \(\d+\)/.test(wdp.deltas[5].label) &&
    Math.abs(wdp.prevTotal + wdp.deltas.reduce((s, x) => s + x.delta, 0) - wdp.curTotal) < 1);
  chk('E3 módváltás (forrássor + getWfMode)', /bontás: top termék/.test(els.wfSrc.textContent) && g.getWfMode() === 'product');
  g.setWfMode('group');
  g.setRange(g.S.first, g.S.first + 6, ''); g.waterfall(); sb.__flushRAF(3);
  chk('E3 kevés korábbi adat: üzenet, nem NaN',
    /Nincs elég korábbi adat/.test(els.wfSrc.textContent) && !/NaN/.test(els.bsWf.textContent + els.wfSrc.textContent));
  g.setRange(g.S.first, g.S.last, ''); g.waterfall(); sb.__flushRAF(3);
  chk('E3 animáció hiba nélkül', rafErr.length === 0);
  // ---- E2: beosztás vs. forgalom (shifts + pay)
  const daysOf = s => +((s.match(/(\d+) teljes nap/) || [])[1] || 0);
  g.setRange(g.S.first, g.S.last, ''); g.schedule(); sb.__flushRAF(3);
  const dAll = daysOf(els.shiftSrc.textContent);
  chk('E2 S1 betöltve (3 sáv)', g.S.sh.length > 100 && dAll > 300);
  chk('E2 fejléc-összefoglaló (e Ft/fő/óra, +1 fő)',
    /e Ft\/fő\/óra/.test(els.bsShift.textContent) && /\+1 fő ≈ \+1[5-9]%/.test(els.bsShift.textContent));
  chk('E2 forrássor (műszakablak + teljes nap + feltételezés)',
    /műszakablak: reggeli 9–13, napközbeni 14–17, esti 18–23 \(feltételezés\)/.test(els.shiftSrc.textContent) && /teljes nap/.test(els.shiftSrc.textContent));
  chk('E2 S1 tooltip (műszak, Ft/fő/óra, nap)',
    /<b>(Reggeli|Napközbeni|Esti)<\/b><br>\d+\s\d+ Ft \/fő\/óra · \d fő · \d+ nap/.test(els.cvShiftRate._hit(200, 14 + 46 + 13) || ''));
  let sHit = null;
  for (let sx = 60; sx < 660 && !sHit; sx += 9) for (let sy = 30; sy < 280 && !sHit; sy += 9) sHit = els.cvShiftScatter._hit(sx, sy);
  chk('E2 S2 szórásdiagram tooltip', /fő · \d+\s\d+\sFt\/óra/.test(sHit || '') && /<br>\d+\s\d+ Ft \/fő\/óra/.test(sHit || ''));
  g.setRange(g.S.last - 89, g.S.last, '90'); g.schedule();
  const d90 = daysOf(els.shiftSrc.textContent);
  chk('E2 időszak-szűrés (' + d90 + ' < ' + dAll + ' nap)', d90 > 0 && d90 < dAll);
  const keepSh = g.S.sh; g.S.sh = []; g.schedule();
  chk('E2 régi export: üzenet, nem NaN',
    /nincs beosztás-adat/.test(els.shiftSrc.textContent) && !/NaN/.test(els.bsShift.textContent + els.shiftSrc.textContent));
  g.S.sh = keepSh; g.setRange(g.S.first, g.S.last, ''); g.schedule();
  chk('E2 visszaállítás után újra van adat', !/nincs beosztás-adat/.test(els.shiftSrc.textContent) && /teljes nap/.test(els.shiftSrc.textContent));
  chk('E2 animáció hiba nélkül', rafErr.length === 0);
  g.setRange(g.S.last - 29, g.S.last, '30'); g.redraw();
  sb.__scroll = null; sb.scrollY = 444;
  g.changeRange();
  chk('tartományváltás animációt indít', rafQ.length > 0);
  sb.__now = 500; sb.__flushRAF(4);
  chk('animáció lefut, görgetés megmarad', !!sb.__scroll && sb.__scroll[1] === 444 && rafErr.length === 0);
  // v13.1 desktop-layout
  chk('v13.1 a fejlécben és a láblécben', /\(v13\.1\)/.test(html) && /DASH_VERSION='v13\.1'/.test(html) && /\+DASH_VERSION/.test(html));
  chk('desktop töréspontok és 4 oszlopos KPI', /@media\s*\(min-width:761px\)/.test(html) && /@media\s*\(min-width:1024px\)/.test(html) && /@media\s*\(min-width:1600px\)/.test(html) && /grid-template-columns:repeat\(4,minmax\(0,1fr\)\)/.test(html));
  chk('készlet desktop táblázat rendezhető oszlopokkal', /<table class="st-table">/.test(els.stTable.innerHTML) && /data-sort="name"/.test(els.stTable.innerHTML) && /data-sort="daily"/.test(els.stTable.innerHTML));
  chk('desktopon a fő blokkok alapból nyitva', /DESKTOP_OPEN=new Set\(\['series','top','heat','bottom','sttable','waiters','swarm'\]\)/.test(html));
  chk('ábrák újrarajzolása resize és konténer-változás esetén', /window\.addEventListener\('resize'/.test(html) && /new ResizeObserver/.test(html));
  console.log(ok ? '\nMINDEN ELLENŐRZÉS RENDBEN' : '\nVAN HIBA'); process.exit(ok ? 0 : 1);
})().catch(e => { console.error('KIVÉTEL', e); process.exit(1); });
