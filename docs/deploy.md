# Deploy – Café Csiga dashboard

A dashboard **egyetlen statikus HTML-fájl** (`web/index.html`), nincs build lépés, nincs csomagoló, nincs szerveroldali kód. A tárhelyen két dolog van:

```
<CSIGA_FTP_DIR>            pl. www/dashboard/data   ← az exportált JSON-ok (a Pi tölti fel 5 percenként)
<CSIGA_FTP_DIR>/../index.html                       ← a dashboard (ez az egy fájl, amit kézzel viszel fel)
```

A `data/` tartalmát a `csiga-export.timer` frissíti; a **dashboard fájlt csak akkor kell feltölteni, ha a HTML változott**.

## 0. Előtte: helyi ellenőrzés

```bash
cd ~/Documents/csiga-dashboard

# 1) adat export (ha még nincs / frissíteni akarod)
python3 -m generator.export

# 2) tesztek: 19 egységteszt + HTML-lint (+ node --check, ha van node)
python3 -m unittest discover -s tests

# 3) dashboard-logika stub DOM-mal (opcionális, node kell)
node tests/dashboard_harness.js

# 4) helyi nézet: http://localhost:8000
python3 -m generator.serve
```

A 4. lépésben nézd meg: a domborzati hőtérkép megjelenik-e (3D / 2D / cellás), a blokkok csukhatók-e, és a konzol hibamentes-e.

## 1. Első telepítés (Pi)

```bash
cd ~/Documents/csiga-dashboard
bash deploy/install.sh
```

A vezetett telepítő végigvisz: útvonal + Python, `.env` kitöltése (SFTP/FTP adatok), kapcsolat-teszt (`--test`), készlet-küszöbök, backfill, systemd szolgáltatások (`csiga-live.service`, `csiga-export.timer`), első export + feltöltés, majd az `index.html` feltöltése a `data/` **fölé**. Újrafuttatható; minden lépés csak a hiányzót pótolja.

Kézi feltöltés ugyanerre:

```bash
python3 -m generator.upload --test     # kapcsolat ellenőrzése
python3 -m generator.upload --index    # index.html a data/ mellé (felülírás előtt kérdez)
```

Ha a tárhelyen már van `index.html`, a `--index` megáll; felülírás: `--index --force`. Előtte töltsd le a régit (helyi visszaállítási pontok: `archive_no1/` a domborzat előtti, `archive_no2/` a v10.1 előtti, `archive_no3/` a v11.0 restyle előtti, `archive_no4/` a v11.1 F1–F4 előtti állapot).

## 2. Frissítés (csak a dashboard változott)

1. Másold fel a `web/index.html`-t a tárhelyen a `data/` mappa **fölé**, ugyanazzal a névvel:

   ```bash
   python3 -m generator.upload --index --force
   ```

   (FileZillával ugyanez: `web/index.html` → `www/dashboard/index.html`.)

2. Böngészőben **kemény újratöltés** (`Ctrl+Shift+R`, telefonon az oldal bezárása/újranyitása), mert a tárhely a HTML-t cache-elheti. Az adat kérésére a dashboard amúgy is `?t=<időbélyeg>`-et tesz, azt nem cache-eli.

3. Ellenőrzés a lapon:
   - lábléc: `Frissítve: …` és a verzió,
   - „Készlet” fülön a badge és a riasztás-sáv,
   - a domborzati kártya fejléce: `Csúcs: péntek 20–21 · 83 784 Ft/nap` (12 hónapos nézetben),
   - `Mind csukva` gombbal minden blokk összecsukható, újratöltés után is megmarad,
   - WebGL nélküli gép: a kártya üzenetet és 7×24 táblázatot mutat, nem áll meg.

## 2b. v10.1 – címke-olvashatóság (korábbi frissítés)

Csak a `web/index.html` változott; exportot vagy szolgáltatás-újraindítást nem igényel (a Pi timerje továbbra is 5 percenként tölti a `data/`-t).

1. Helyi ellenőrzés a feltöltés előtt:

   ```bash
   python3 -m unittest discover -s tests
   node tests/dashboard_harness.js      # node nélkül kimarad; a Python-tesztek attól még futnak
   python3 -m generator.serve           # http://localhost:8000 → 2D / cellás nézet
   ```

2. Feltöltés és kemény újratöltés:

   ```bash
   python3 -m generator.upload --index --force
   ```

   Böngészőben `Ctrl+Shift+R`, telefonon az oldal bezárása/újranyitása.

3. Ellenőrzés asztali ablakban (2D vagy cellás nézet, „Számok” bekapcsolva):
   - széles ablakban teljes szám (`83 784`), keskenyebb ablakban tömör (`84e`), a jelmagyarázat jobb végén `e = ezer Ft/nap`;
   - a 0–8 óra celláiban nincs szám;
   - a számok nem lógnak egymásra; sötét cellán világos, világos cellán sötét szöveg vékony halo-val.

4. Ellenőrzés telefonon:
   - 2D/cellás: a hőtérkép 880 px széles és oldalra húzható; a „Húzd oldalra a teljes héthez →” tipp látszik; a cellák ~27 px-esek, a tömör számok olvashatók;
   - 3D: nincs vízszintes görgetés, a függőleges lapozás megmarad;
   - a „Számok” kapcsoló kikapcsolva minden értéket elrejt.

5. Visszavonás (ha a címkék vagy a görgetés nem tetszik): lásd a 4. szakaszt, `archive_no2/`.

## 2c. v11.0 – Pörkölő Lab restyle (ez a frissítés)

Csak a `web/index.html` és a verziószám változott; exportot vagy szolgáltatás-újraindítást nem igényel. A DOM ID-k, a `data-tab`/`data-q` attribútumok és a JS-logika változatlanok, ezért a meglévő adatok és a `localStorage`-beállítások megmaradnak.

1. Helyi ellenőrzés:

   ```bash
   python3 -m unittest discover -s tests
   node tests/dashboard_harness.js
   python3 -m generator.serve           # http://localhost:8000
   ```

2. Feltöltés és kemény újratöltés:

   ```bash
   python3 -m generator.upload --index --force
   ```

   Böngészőben `Ctrl+Shift+R`, telefonon az oldal bezárása/újranyitása.

3. Ellenőrzés:
   - fejléc: pörkölőzöld alapon `CAFÉ CSIGA`, `[BAR 9.0 // PÖRKÖLŐ LAB]` plakett, zöld LED-es `ÜZEM` kapszula;
   - a jobb oldali rocker kapcsolóval válts világos/sötét témára: a LED és a csúszka átbillen, minden vászon újrarajzolódik, az oldal újratöltés után is megtartja a választást (`localStorage: csiga_theme`);
   - a Google Fonts (Archivo + JetBrains Mono) betöltődik; offline a rendszerfontokra esik vissza, a layout nem törik;
   - KPI-modulok G-01–G-04: monospace cím, jobb felső plakett, Archivo-szám, alsó 5 px-es nyomássáv (zöld / crema / sárgaréz / kék);
   - kártyafejlécek: `M-01…M-12` kódplakett, LED, csavar, teljes szélességű `--panel2` sáv;
   - grafikonok: oszlopdiagram csúcsoszlopa sárgaréz, a mai részleges nap 45°-os vonalkázású, a vízszintes sávok teljes szélességű sínben futnak, a donut 36 radiális ticket és 2 px-es réseket kap, az időjárásnál szaggatott kereszt (átlaghőmérséklet, 100%) és tömör sárgaréz trendvonal, a készletgrafikonon 12%-os kitöltés, 9%-os védőzóna és gyémánt jelölésű szállítás látszik;
   - készlet: `#stAlert` 45°-os szervizcsíkos riasztás, LED-pöttyös pirulák, potenciométer `%`-kal.

4. Visszavonás: lásd a 4. szakaszt, `archive_no3/`.

## 2d. v11.1 – F1–F4 eloszlás- és rajzás-diagramok (ez a frissítés)

**Két dolog változott:** a `web/index.html` (két új blokk + `Violin` és `Swarm` core) és az export (`generator/export.py` új `bills` mezője a számlaérték-hisztogramhoz). Emiatt ez az egyetlen frissítés, ahol az **adatot is fel kell tölteni**, nem csak a HTML-t.

1. Helyi ellenőrzés:

   ```bash
   python3 -m generator.export --all          # 13 hó újra a bills mezővel (~+400 KB)
   python3 -m unittest discover -s tests      # 19 teszt
   node tests/dashboard_harness.js            # F1–F4: rajz, fejléc, jelmagyarázat, csoportosítás
   python3 -m generator.serve                 # http://localhost:8000
   ```

   A böngészőben nézd meg: a „Forgalom” fülön a **Pincér-összevetés** után két új kártya van („Eloszlás – … F1 · F2” és „Rajzás – … F3 · F4”), mindkettő csukható, a fejléc sorukban `F1 … számla · medián …` / `F3 … · F4 átlag …%` áll, a F3 fölötti legördülő váltja a csoportosítást (pincér / szerep / együtt), és a konzol hibamentes.

2. Feltöltés:

   ```bash
   python3 -m generator.export --all --upload    # 13 havi JSON + stock + manifest (a manifest utoljára)
   python3 -m generator.upload --index --force   # index.html a data/ mellé
   ```

   A `generator.upload` csak a sha256-juk alapján változott fájlokat viszi fel; a `manifest.json` mindig utolsó. (FileZillával ugyanez: a `web/index.html` → `www/dashboard/index.html`, az `export/*.json` → `www/dashboard/data/`.)

   > **Ezen a gépen (a Pi-n) az adat feltöltése már megtörtént:** a `csiga-export.timer` 5 percenként futtat `python3 -m generator.export --upload`-ot, ami az összes havi JSON-t viszi (nem csak a jelenlegit), így a `bills` mezővel frissített 13 hó már a tárhelyen van – `python3 -m generator.export --all --dry-run` csak a `stock.json` + `manifest.json`-ot mutatja függőben. Ha a timer nem futna (más gépről telepítesz), az első parancs kötelező.

3. Böngészőben **kemény újratöltés** (`Ctrl+Shift+R`, telefonon az oldal bezárása/újranyitása).

4. Ellenőrzés a lapon:
   - lábléc: `… · v11.1`,
   - „Eloszlás” blokk: F1 hegedű számlaértékkel (tengely `e = ezer Ft` / `M = millió Ft`), F2 a hét napjai szerint, forrássor `500 Ft-os binok`,
   - „Rajzás” blokk: F3 pöttyök pincér-színekkel + mediánvonalak, F4 0–100%-os tengelyen, hétvége más színnel, tooltip a pöttyön,
   - dátumváltás (ma / 7 / 90 / 365 nap) és téma-váltás után az ábrák újrarajzolódnak, nincs hiba a konzolban,
   - a korábbi blokkok (hőtérkép, pincér-tábla, készlet) változatlanok.

5. Visszavonás: lásd a 4. szakaszt, `archive_no4/` (a HTML visszacseréje önmagában is elég; a `bills` mezőt a régi lap egyszerűen figyelmen kívül hagyja, a többi mező nem változott).

> A Pi `csiga-export.timer`-je (`--upload`, 5 perc) a **zár hónapokat nem újragenerálja** (epoch-egyezésnél a régit használja), csak feltölti a ténylegesen változott fájlokat – ezért a `bills` mező a régi hónapokba csak ebből az egyszeri `--all` futásból kerül be. Ezután a timer a továbbiakban magától kezeli.

## 2e. Mobil-első átalakítás (ez a frissítés)

Csak a `web/index.html` változott; adat-exportot vagy szolgáltatás-újraindítást nem igényel. Nincs build lépés, nincs új függőség. A részletes változáslista a `CHANGES.md`-ben.

1. Helyi ellenőrzés:

   ```bash
   python3 -m unittest discover -s tests      # 26 teszt
   node tests/dashboard_harness.js            # dashboard-logika stub DOM-mal
   python3 -m generator.serve                 # http://localhost:8000
   ```

2. Feltöltés (a HTML a `data/` fölé megy):

   ```bash
   python3 -m generator.upload --index --force
   ```

   Böngészőben **kemény újratöltés** (`Ctrl+Shift+R`, telefonon az oldal bezárása/újranyitása).

3. Teszt-ellenőrzőlista (telefonon 375 px és 414 px szélességen, iPhone Safari / Android Chrome):
   - **Főoldal:** 4 kártya egymás alatt (bevétel, Összevetés, Legjobb termék, Készlet-riasztások), felette egy mondatos összefoglaló, felül `Utolsó frissítés: HH:MM`.
   - **Szűrők:** Ma / Hét / Hónap / 90 nap / 12 hó gombok; a bevétel-kártya felirata és összege, valamint az összefoglaló mondat is átvált az időszakra (pl. „Heti bevétel”, „Az elmúlt 7 napban …”). Az egyéni dátum, a bontás és a CSV a „Több” alatt van.
   - **Navigáció:** alul 3 fül (Forgalom, Készlet, Elemzések); nincs hamburger, nincs „Mind csukva”. A kártyák alapból csukottak, koppintásra nyílnak.
   - **Elemzések:** alapnézetben 3 kártya; a többi a „Részletek – további elemzések” alatt. A vízesés és a műszakelemzés csak 3–5 legnagyobb tételt mutat, a többi „Több” alatt.
   - **Készlet:** lista (nem táblázat), állapotcímkék színei (piros RENDELNI KELL, sárga ELFOGYOTT, zöld OK, kék RENDELVE), „Csak kritikus” kapcsoló, a nagy „Rendelve” gomb átvált és újratöltés után is megmarad.
   - **Felszolgálói nézet:** csak a fejléc „Felszolgálói teljesítmény” gombjával nyílik, a főoldalon és az alapnézetben nem látszik. PIN nincs.
   - **Hibaút:** ha az adat nem töltődik be, a lap tetején hibaüzenet és „Újrapróbálás” gomb jelenik meg.
   - **Görgetés:** hosszú adatsornál az ábra vízszintesen húzható; a szöveg nem lóg ki; a betűk legalább 14 px-esek, a gombok legalább 44×44 px-esek.

4. Visszavonás: lásd a 4. szakaszt és `archive/dashboard-20261207-1433/ROLLBACK.md`.

## 3. Ha csak az adat változott

Semmit nem kell tenned: a Pi `csiga-export.timer`-je 5 percenként exportál és feltölt (`python3 -m generator.export --upload`). Ellenőrzés:

```bash
systemctl --user list-timers csiga-export.timer
systemctl --user status csiga-live.service
journalctl --user -u csiga-export.service -n 50 --no-pager
```

## 4. Visszaállítás (rollback)

A `archive_no1/` a domborzati hőtérkép és az összecsukás **előtti** projekt, az `archive_no2/` a v10.1 címkejavítás **előtti**, az `archive_no3/` a v11.0 restyle **előtti**, az `archive_no4/` a v11.1 F1–F4 **előtti** dashboard (`web/index.html`) 1:1 másolata.

```bash
# a legutóbbi (v11.1 F1–F4) visszavonása – csak a HTML-t cseréli, az adatot nem
cp archive_no4/web/index.html web/index.html
python3 -m generator.upload --index --force

# vagy a v11.0 Pörkölő Lab restyle visszavonása
cp archive_no3/web/index.html web/index.html
python3 -m generator.upload --index --force

# vagy a v10.1 címkék/görgetés előtti állapot
cp archive_no2/web/index.html web/index.html
python3 -m generator.upload --index --force

# vagy a domborzati hőtérkép előtti állapot
cp archive_no1/web/index.html web/index.html
python3 -m generator.upload --index --force

# vagy az egész projekt (óvatosan: az adatot is felülírja)
rsync -a --exclude='archive_no1' --exclude='archive_no2' --exclude='archive_no3' --exclude='archive_no4' archive_no1/ ./
```

Ellenőrzés: `sha256sum archive_no4/web/index.html` = a `archive_no4.sha256` tartalma; a visszaállítás után a `web/index.html` ugyanezt a hash-t adja.

> **Figyelem:** az `archive_no1/.env` másolatot tartalmaz a tárhely-jelszavakról (jogosultság 600). Az `archive_no1/` mappát ne oszd meg, ne tedd fel a tárhelyre és ne tömörítsd külső átadáshoz.

## 5. Tárhely-beállítások (ajánlott)

- `index.html`: `Cache-Control: no-cache` (vagy rövid, 5 perc), hogy a frissítés azonnal látszódjon.
- `data/*.json`: cache-elhető; a dashboard amúgy is időbélyeggel kéri.
- `.json` MIME: `application/json` (a legtöbb tárhelyen alapból jó).
- HTTPS: kötelező, ha `localStorage`-t és WebGL-t használsz élesben (a `localStorage` a beállításokat őrzi).
- A `data/` mappát jelszóval ne védd le, ha a dashboard nyilvános; ha mégis, a dashboard nem tudja majd betölteni.

## 6. Amit NEM kell feltölteni

`generator/`, `tests/`, `docs/`, `deploy/`, `data/csiga.db`, `archive_no1/`, `archive_no2/`, `archive_no3/`, `archive_no4/` – ezek helyben maradnak. A tárhelyre csak `index.html` és a `data/` JSON-jai mennek.
