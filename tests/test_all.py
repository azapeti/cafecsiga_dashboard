import json, os, re, shutil, subprocess, sys, tempfile, unittest
from datetime import timedelta
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from generator import config, db, init_db, simulate, stock as ST, stock_settings, upload, openmeteo, hu_days, export as EXP
from datetime import date


class Threshold(unittest.TestCase):
    def test_boundary_is_order(self):      # pontosan a küszöbön = RENDELNI KELL
        self.assertEqual(ST.status(1000, 10000, 10, False), ST.ORDER)
        self.assertEqual(ST.status(1001, 10000, 10, False), ST.OK)
    def test_open_order(self):
        self.assertEqual(ST.status(500, 10000, 10, True), ST.ORDERED)
        self.assertEqual(ST.status(5000, 10000, 10, True), ST.OK)
    def test_out(self):
        self.assertEqual(ST.status(0, 10000, 10, True), ST.OUT)
    def test_global_vs_override(self):
        c = db.connect(":memory:"); init_db.build(c)
        orig = stock_settings.load
        try:
            stock_settings.load = lambda: {"global_reorder_pct": 15, "overrides": {"Beefeater (0,7 l)": 25}}
            thr, src, g = ST.thresholds(c); ids = {r["name"]: r["id"] for r in c.execute("SELECT id,name FROM stock_items")}
            self.assertEqual((thr[ids["Beefeater (0,7 l)"]], src[ids["Beefeater (0,7 l)"]]), (25, "override"))
            self.assertEqual((thr[ids["Tanqueray (0,7 l)"]], src[ids["Tanqueray (0,7 l)"]], g), (15, "global", 15))
            c.execute("UPDATE stock_items SET reorder_pct=30 WHERE name='Tanqueray (0,7 l)'")   # CSV-érték
            self.assertEqual(ST.thresholds(c)[0][ids["Tanqueray (0,7 l)"]], 30)
            stock_settings.load = lambda: {"global_reorder_pct": 15, "overrides": {"Tanqueray (0,7 l)": 5}}  # JSON felülírja a CSV-t
            self.assertEqual(ST.thresholds(c)[0][ids["Tanqueray (0,7 l)"]], 5)
        finally: stock_settings.load = orig
    def test_validation(self):
        with self.assertRaises(ValueError): stock_settings.check(101)
        with self.assertRaises(ValueError): stock_settings.check(-1)
        self.assertEqual(stock_settings.resolve("beefeater"), "Beefeater (0,7 l)")


class Config(unittest.TestCase):
    def test_all_alcohol_mapped(self):
        c = db.connect(":memory:"); init_db.build(c); self.assertTrue(init_db.report(c))
        self.assertEqual(c.execute("SELECT COUNT(*) FROM products").fetchone()[0], 188)
        self.assertEqual(c.execute("SELECT COUNT(*) FROM products WHERE is_alcohol=1").fetchone()[0], 125)


class Sim(unittest.TestCase):
    def run_once(self, days=25):
        f = tempfile.NamedTemporaryFile(suffix=".db", delete=False); f.close(); os.unlink(f.name)
        c = db.connect(f.name); init_db.build(c)
        now = config.now(); start = now.date() - timedelta(days=days)
        db.meta_set(c, "start_date", start); db.meta_set(c, "last_complete_date", start - timedelta(days=1))
        simulate.run_to(c, simulate.load_catalog(c), now)
        return c, f.name
    def test_levels_consistent_and_deterministic(self):
        c, p = self.run_once(); c2, p2 = self.run_once()
        sig = lambda x: (tuple(x.execute("SELECT COUNT(*),SUM(total_huf) FROM payments").fetchone()), tuple(x.execute("SELECT COUNT(*),SUM(delta_ml) FROM stock_movements").fetchone()))
        self.assertEqual(sig(c), sig(c2))
        for r in c.execute("SELECT i.id, i.container_ml*i.full_containers fullml, l.current_ml cur FROM stock_items i JOIN stock_levels l ON l.stock_item_id=i.id"):
            s = c.execute("SELECT COALESCE(SUM(delta_ml),0) FROM stock_movements WHERE stock_item_id=?", (r["id"],)).fetchone()[0]
            self.assertEqual(r["cur"], r["fullml"] + s); self.assertTrue(0 <= r["cur"] <= r["fullml"])
        os.unlink(p); os.unlink(p2)
    def test_live_continuation_matches(self):
        """Részleges nap + későbbi pótlás ugyanazt adja, mint a folyamatos futás."""
        c, p = self.run_once(10); a = c.execute("SELECT COUNT(*),SUM(total_huf) FROM payments").fetchone()
        simulate.run_to(c, simulate.load_catalog(c), config.now())
        b = c.execute("SELECT COUNT(*),SUM(total_huf) FROM payments").fetchone(); self.assertEqual(tuple(a), tuple(b)); os.unlink(p)


class Misc(unittest.TestCase):
    def test_manifest_last_and_state(self):
        d = tempfile.mkdtemp(); fs = []
        for n in ("manifest.json", "a.json", "stock.json"):
            open(os.path.join(d, n), "w").write(n); fs.append((os.path.join(d, n), n))
        self.assertEqual(upload.pending(fs, {})[-1][1], "manifest.json")
        st = {"a.json": upload.sha(fs[1][0])}; self.assertNotIn("a.json", [r for _, r in upload.pending(fs, st)])
    def test_env_inline_comments(self):
        f = tempfile.NamedTemporaryFile("w", suffix=".env", delete=False, encoding="utf-8")
        f.write("# komment\nA=x   # megj\nB=\nC=\"q w\"\nD=pa#ss\n"); f.close()
        e = upload.load_env(f.name); self.assertEqual((e["A"], e["B"], e["C"], e["D"]), ("x", "", "q w", "pa#ss")); os.unlink(f.name)
        e = upload.load_env(str(config.ROOT / ".env.example")); self.assertEqual((e["CSIGA_PROTO"], e["CSIGA_FTP_PORT"], e["CSIGA_FTP_DIR"]), ("sftp", "", ""))
    def test_openmeteo_parse(self):
        j = {"hourly": {"time": ["2026-01-01T00:00", "2026-01-01T01:00"], "temperature_2m": [1.5, None], "wind_speed_10m": [3, 4], "precipitation": [0, 0.2], "sunshine_duration": [0, 1800]}}
        self.assertEqual(openmeteo.parse(j), [("2026-01-01 00:00", 1.5, 3, 0, 0.0)])
    def test_holidays(self):
        self.assertTrue(hu_days.is_holiday(date(2026, 4, 3))); self.assertTrue(hu_days.day_info(date(2026, 12, 25))["closed"])
        self.assertEqual(hu_days.day_info(date(2026, 12, 24))["close_h"], 14); self.assertEqual(hu_days.day_info(date(2026, 1, 1))["open_h"], 12)


class ExportBills(unittest.TestCase):
    """F1: a havi export számlaérték-hisztogramja (nap × óra, 500 Ft-os bin)."""
    def test_hist_shape(self):
        c = db.connect(":memory:"); init_db.build(c)
        rows = [("2026-05-01 09:10:00", 900), ("2026-05-01 09:30:00", 2240),
                ("2026-05-02 21:00:00", 34150), ("2026-05-02 21:30:00", 34150)]
        for ts, tot in rows:
            c.execute("INSERT INTO payments(ts,table_no,staff_id,total_huf,items_count) VALUES(?,0,1,?,1)", (ts, tot))
        h = EXP.bills_hist(c, "2026-05-01 00:00:00", "2026-06-01 00:00:00")
        self.assertEqual(h["bin"], 500)
        self.assertEqual(h["n"], 34150 // 500 + 1)
        self.assertEqual(len(h["rows"]) % 4, 0)
        self.assertEqual(sum(h["rows"][3::4]), len(rows))          # minden számla benne van
        self.assertEqual(sorted(set(h["rows"][0::4])), [1, 2])      # nap
        self.assertEqual(sorted(set(h["rows"][1::4])), [9, 21])     # óra
        self.assertIn(900 // 500, h["rows"][2::4])                  # bin-index
        self.assertIsNone(EXP.bills_hist(c, "2027-01-01 00:00:00", "2027-02-01 00:00:00"))


class ExportBasketDays(unittest.TestCase):
    """K1–K2: napi kosáraggregátumok az időszak-szűréshez."""
    def test_daily_shape_and_counts(self):
        c = db.connect(":memory:"); init_db.build(c)   # a menu.csv termékei (1, 2 is) már betöltve
        for i, ts in enumerate(("2026-05-01 09:10:00", "2026-05-01 09:30:00", "2026-05-02 21:00:00")):
            c.execute("INSERT INTO payments(id,ts,table_no,staff_id,total_huf,items_count) VALUES(?,?,0,1,100,2)", (i + 1, ts))
            for pid in (1, 2):
                c.execute("INSERT INTO payment_items(payment_id,product_id,qty,unit_price_huf) VALUES(?,?,1,50)", (i + 1, pid))
        b = EXP.basket_days(c, "2026-05")
        self.assertEqual(b["pay"], [1, 2, 2, 1])                       # nap → fizetésszám
        self.assertEqual(b["sz"], [1, 2, 2, 2, 2, 1])                   # nap → tételszám → db
        self.assertEqual(b["pr"], [1, 1, 2, 1, 2, 2, 2, 1, 1, 2, 2, 1])  # nap → termék → fizetésszám
        self.assertEqual(b["pa"], [1, 1, 2, 2, 2, 1, 2, 1])            # nap → pár → közös db
        self.assertEqual(EXP.basket_days(c, "2027-01")["pay"], [])


class ExportShifts(unittest.TestCase):
    """E2: a havi export beosztás-sorai [nap, műszak, staff_id] formában."""
    def test_month_shifts(self):
        c = db.connect(":memory:"); init_db.build(c)
        c.executemany("INSERT INTO shifts(date,shift,staff_id) VALUES(?,?,?)",
                      [("2026-05-01", "reggeli", 1), ("2026-05-01", "esti", 2),
                       ("2026-05-02", "reggeli", 1)])
        d = EXP.month_data(c, "2026-05")
        self.assertEqual(d["shifts"], [[1, "esti", 2], [1, "reggeli", 1], [2, "reggeli", 1]])
        self.assertEqual(EXP.month_data(c, "2027-01")["shifts"], [])


class Dashboard(unittest.TestCase):
    """A dashboard egyetlen HTML-fájl, külső hivatkozás nélkül; domborzati kártya + összecsukható blokkok."""
    html = open(config.ROOT / "web" / "index.html", encoding="utf-8").read()

    def test_one_script_and_no_external_deps(self):
        self.assertEqual((self.html.count("<script"), self.html.count("</script>")), (1, 1))
        for bad in ("@import", "src=", "integrity="):
            self.assertNotIn(bad, self.html, bad)
        # Az egyetlen engedélyezett külső hivatkozás a Google Fonts (Archivo + JetBrains Mono).
        for url in re.findall(r'https?://[^"\'\s<>]+', self.html):
            ok = (url in ("https://fonts.googleapis.com", "https://fonts.gstatic.com",
                          "https://uiverse.io/MRez321/strong-skunk-73",
                          "http://www.w3.org/2000/svg") or
                  url.startswith("https://fonts.googleapis.com/") or
                  url.startswith("https://fonts.gstatic.com/"))
            self.assertTrue(ok, url)

    def test_terrain_core_inside_the_single_script(self):
        self.assertLess(self.html.index("const Terrain = (() =>"), self.html.index("(function(){\nconst $=id=>document.getElementById"))
        for need in ("Terrain.mount(stage,data,", "PALETTES", "paletteCanvas", "'nitroMelyseg'", "values:m.values,wrap:[false,true]"):
            self.assertIn(need, self.html)
        self.assertNotIn("cvHeat", self.html); self.assertNotIn("function heat()", self.html)

    def test_all_blocks_collapsible(self):
        blocks = re.findall(r'<section class="card blk" data-blk="[a-z]+"(?: data-collapsed)?>', self.html)
        self.assertEqual(len(blocks), 21)
        self.assertEqual(self.html.count('<button class="bh" type="button">'), 21)
        self.assertEqual(self.html.count('<span class="bs" id="bs'), 21)
        self.assertEqual(len(re.findall(r'<div class="bb" id="bb', self.html)), 21)
        # a mobil-első nézetben a legtöbb blokk alapból csukva indul
        self.assertGreaterEqual(len(re.findall(r'data-blk="[a-z]+" data-collapsed', self.html)), 10)
        for k in ("csiga_collapse", "toggleAttribute('data-collapsed'", "aria-expanded", "function collState()", "function bindColl()"):
            self.assertIn(k, self.html)

    def test_abc_block(self):
        """E1 ABC/Pareto: kártya, két vászon, összefoglaló és számítás."""
        for need in ('data-blk="abc"', 'id="cvAbcCurve"', 'id="cvAbcClass"', 'id="bsAbc"', 'id="abcSrc"',
                     'id="abcFilter"', 'id="abcSearch"', 'id="abcTable"', 'function abcTable()',
                     'function abcData()', 'function abcCurve()', 'function abcClass()', 'function abc()', 'abc();'):
            self.assertIn(need, self.html)
        self.assertLess(self.html.index('data-blk="abc"'), self.html.index('<section id="tab-stock"'))

    def test_waterfall_block(self):
        """E3 bevételváltozás-waterfall: két ábra, módváltó, cache, híd és faktorok."""
        h = self.html
        for need in ('data-blk="waterfall"', 'id="cvWf"', 'id="cvWfFactor"', 'id="bsWf"', 'id="wfSrc"',
                     'id="wfFactorNote"', 'data-wfmode="group"', 'data-wfmode="product"',
                     'function wfData()', 'function wfWaterfall()', 'function wfFactors()',
                     'function waterfall()', 'function setWfMode(', 'csiga_wfmode', 'wfPeriod()',
                     'wfWaterfall();wfFactors()', 'WFCACHE.key=\'\''):
            self.assertIn(need, h)
        self.assertLess(h.index('data-blk="abc"'), h.index('data-blk="waterfall"'))
        self.assertLess(h.index('data-blk="waterfall"'), h.index('data-blk="shift"'))
        self.assertLess(h.index('data-blk="shift"'), h.index('<section id="tab-stock"'))
        self.assertIn('basket();weather();abc();waterfall();schedule()', h)
        self.assertIn('kpis();series();products();waiters();basket();weather();abc();waterfall();schedule()', h)
        self.assertIn('waterfall,wfData,wfWaterfall,wfFactors,setWfMode', h)
        # két bázis: a híd sales, a faktorok pay – nem keveredhetnek egy hídon belül
        self.assertIn('sales (vízesés) és pay (faktorok)', h)
        self.assertIn('Forrás: sales sorok', h)

    def test_shift_block(self):
        """E2 beosztás vs. forgalom: kártya, két vászon, összefoglaló és számítás."""
        for need in ('data-blk="shift"', 'id="cvShiftRate"', 'id="cvShiftScatter"', 'id="bsShift"',
                     'id="shiftSrc"', 'function schedule()', 'function schData()', 'SHIFT_WIN',
                     'scFit(', 'shiftRate();shiftScatter()', 'function shiftScatter()'):
            self.assertIn(need, self.html)
        h = self.html
        self.assertLess(h.index('data-blk="abc"'), h.index('data-blk="shift"'))
        self.assertLess(h.index('data-blk="shift"'), h.index('<section id="tab-stock"'))
        self.assertIn("sh:(j.shifts||[])", h)
        self.assertIn('S.sh=S.sh.concat(x.sh||[])', h)
        for k in ('reggeli', 'napkozbeni', 'esti'):
            self.assertIn(k, h)

    def test_f1_f4_blocks(self):
        """F1–F4 a csiga_adatmodell_v11.md-ből: két új blokk, Violin + Swarm core."""
        for need in ('data-blk="dist"', 'data-blk="swarm"', 'id="cvF1"', 'id="cvF2"', 'id="cvF3"', 'id="cvF4"',
                     'id="bsDist"', 'id="bsSwarm"', 'id="f3Group"', 'id="stageF3"', 'id="tipF3"',
                     'const Swarm = (() =>', 'function violin(', 'function billHist(', 'function dailyHist(',
                     'function f3Data(', 'function f4Data(', 'destroy: () =>', 'data.domain', 'data.step'):
            self.assertIn(need, self.html)
        # a Swarm core a Terrain után, a fő IIFE előtt van (a Terrain mintájára)
        self.assertLess(self.html.index("const Swarm = (() =>"),
                        self.html.index("(function(){\nconst $=id=>document.getElementById"))
        # nincs kép, nincs külső függőség: az ábrák vászonból rajzolódnak
        self.assertNotIn("fig/", self.html)
        self.assertEqual(self.html.count("<img"), 0)

    def test_sticky_filterbar_and_g03_tab(self):
        """A dátumszűrő minden fülön ragad; a kutatós blokkok a G03 fülön vannak."""
        h = self.html
        self.assertLess(h.index("<nav>"), h.index('<div class="filterbar">'))
        self.assertLess(h.index('<div class="filterbar">'), h.index("<main>"))
        self.assertIn("position:sticky;top:0", h)
        self.assertIn('id="quick"', h)
        self.assertIn('id="from"', h)
        self.assertIn('id="to"', h)
        self.assertIn('data-tab="research"', h)
        self.assertLess(h.index('<section id="tab-research"'), h.index('<section id="tab-stock"'))
        self.assertLess(h.index('<section id="tab-research"'), h.index('data-blk="basket"'))
        self.assertLess(h.index('<section id="tab-research"'), h.index('data-blk="weather"'))
        for need in ("function animV(", "function changeRange(", "function basketRange(",
                     "function drawTweenables(", "function restoreScroll(", "overflow-anchor:none"):
            self.assertIn(need, h)

    def test_heatmap_controls_and_fallbacks(self):
        for need in ('data-htview="3d"', 'data-htview="2d"', 'data-htview="cells"', 'id="htLbl"', 'id="htLeg"', 'id="htIns"', 'id="htTbl"',
                     'ht-scroll', 'ht-swipe', 'const labelText = (v, cellPx) =>', 'function htDefaultView()', 'data-view="3d"'):
            self.assertIn(need, self.html)
        # a desktop 3D domborzat visszakerült; a paletta/magasság/izometria fejlesztői vezérlők továbbra sem kellenek
        for gone in ('id="htIso"', 'id="htH"', 'id="htPal"', 'id="htReset"'):
            self.assertNotIn(gone, self.html)
        self.assertIn("[hidden]{display:none!important}", self.html)
        self.assertIn("@media print{.blk[data-collapsed] .bb{display:block}", self.html)

    def test_mobile_first_spec(self):
        """A mobil-első átalakítás fő elemei: 4 kártya, 3 fül, külön felszolgálói nézet, PIN nélkül."""
        h = self.html
        for need in ('Mai bevétel', 'Összevetés', 'Legjobb termék', 'Készlet-riasztások',
                     'id="daySummary"', 'data-q="today"', 'data-q="7"', 'data-q="30"',
                     'data-q="90"', 'data-q="365"',
                     'Utolsó frissítés: ', 'id="loadErr"', 'id="retryBtn"',
                     'Csak kritikus', 'data-order=', 'class="st-list"', 'id="tab-staff"',
                     'Felszolgálói teljesítmény', 'data-blk="waiters"', 'id="waiters"', 'function waiters()'):
            self.assertIn(need, h)
        # a hamburger menü, a „Mind csukva” és a PIN-es kapu nem maradhatott bent
        for gone in ('navToggle', 'navMenu', 'foldAll', 'loginGate', 'pinInput', 'AUTH_OK', 'readAuth'):
            self.assertNotIn(gone, h)
        # a 90 nap és a 12 hó gombként érhető el, nem legördülőben
        self.assertNotIn('id="moreRange"', h)
        self.assertEqual(len(re.findall(r'<button data-q="[^"]+"', h)), 5)
        self.assertIn('function rangeLabel(', h)
        self.assertEqual(len(re.findall(r'<button data-tab="(?:sales|stock|research)"', h)), 3)
        # a felszolgálói ábrák nem a Forgalom fülön vannak
        self.assertLess(h.index('<section id="tab-staff"'), h.index('data-blk="swarm"'))
        self.assertGreater(h.index('data-blk="swarm"'), h.index('<section id="tab-staff"'))

    @unittest.skipUnless(shutil.which("node"), "node nélkül kihagyva")
    def test_script_syntax_with_node(self):
        m = re.search(r"<script>([\s\S]*)</script>", self.html)
        f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
        try:
            f.write(m.group(1)); f.close()
            r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
        finally:
            f.close(); os.unlink(f.name)

if __name__ == "__main__": unittest.main()
