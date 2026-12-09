# Café Csiga Dashboard

> ## ▶ Élő demó: **[cafecsiga.hu/dashboard](https://cafecsiga.hu/dashboard)**
>
> A dashboard a valós, rendszeresen frissülő adatokkal itt tekinthető meg – nem kell telepíteni semmit.

Vendéglátóipari **forgalom-, készlet- és üzleti elemző dashboard** (szintetikus vagy valós Fruitsys adatokból → SQLite → JSON export → önálló, külső JS-könyvtárak nélküli statikus HTML/Canvas/WebGL felület).

---

## Mi a végtermék?

Egyetlen statikus weboldal ([`web/index.html`](web/index.html)), amely bármilyen egyszerű tárhelyen vagy helyi szerveren fut, sötét/világos témával, reszponzív (mobilbarát) nézettel és közös, görgetéskor is elérhető időszakszűrővel:

* **G01 · Forgalom:** főbb KPI-k, órás/napi/heti/havi bevételi idősor, Top 10 / Leggyengébb 10 termék, interaktív 3D/2D domborzati hőtérkép (hét napja × óra), főcsoport- és kategória-megoszlás, pincér-összevetés, számlaérték- és napi bevétel-eloszlás (**F1–F2**), valamint napi kosárérték- és alkoholarány-rajzás (**F3–F4**).
* **G02 · Készlet:** szeszesital-készlet figyelése, rendelési állapotok (`OK`, `RENDELVE`, `RENDELNI KELL`, `ELFOGYOTT`), „mi lenne, ha” globális küszöb-szimulátor és tételes készletszint-grafikon.
* **G03 · Elemzések:**
  * **Kosárelemzés (K1–K2):** tételszám/fizetés és együtt vásárolt termékpárok (lift és gyakoriság).
  * **Időjárás és forgalom:** napi átlaghőmérséklet és csapadék hatása a forgalomra.
  * **Termékportfólió (ABC/Pareto):** A/B/C bevétel-koncentráció kereshető táblázattal.
  * **Bevételváltozás – vízesés (W1–W2):** két időszak közti különbség bontása főcsoportra/termékre és volumen/kosárérték hatásra.
  * **Beosztás és forgalom (S1–S2):** műszakonkénti létszám és egy főre jutó termelékenység.
  * **Menümátrix:** népszerűség × egységár/összbevétel 4-negyedes nézetben (nem lineáris és lineáris skálával, főcsoport-szűrővel).
  * **Időjárás és termékmix (I1–I2):** főcsoportok aránya hőmérséklet szerint, valamint esős vs. száraz napok eltérése kategóriánként.
  * **Pincér értékesítési profil (Up-sell mátrix):** tételszám/fizetés × átlagos tételár nap és napszak szerinti szűréssel.

---

## Adatok újragenerálása és futtatás helyben

Követelmény: **Python 3.9+** (a `paramiko` csak az SFTP-feltöltéshez kell).

```bash
# 1. Függőségek telepítése
pip install -r requirements.txt

# 2. Adatbázis inicializálása és 366 nap szintetikus adat legenerálása
python3 -m generator.init_db --reset
python3 -m generator.backfill --force

# 3. JSON export elkészítése a dashboardhoz (export/ mappába)
python3 -m generator.export --all

# 4. Helyi webszerver indítása → http://localhost:8000
python3 -m generator.serve
```

### További hasznos parancsok
* **Élő adatfolyam szimulálása:** `python3 -m generator.live --once`
* **Tesztek futtatása:** `python3 -m unittest discover -s tests`
* **Készlet-küszöbök kezelése:** `python3 -m generator.stock_settings --show`
* **Feltöltés tárhelyre (SFTP):** `python3 -m generator.export --upload` (beállítások: `.env`, részletek: `docs/deploy.md`)

---

## Projektfelépítés

* `web/` – a statikus dashboard (`index.html`)
* `generator/` – adatbázis-kezelő, szintetikus adatgenerátor, JSON-exportáló és SFTP-feltöltő
* `deploy/` – Raspberry Pi telepítő szkriptek
* `docs/` – diagram-specifikációk és telepítési leírás
* `tests/` – egységtesztek és dashboard-ellenőrzések
* `data/` és `export/` – lokálisan generált adatbázis és JSON-fájlok (`.gitignore`-ban, nem kerülnek Gitbe)
