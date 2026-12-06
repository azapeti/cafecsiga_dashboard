# v11.0 – Pörkölő Lab restyle

**Dátum:** 2026-11-25 · **Alap:** v10.1 · **Visszaállítási pont:** `archive_no3/`

## Mi változott

- Teljes vizuális arculatváltás a **Pörkölő Lab (Probat & Kazánház · olasz kávépörkölő műszer)** irányba:
  mély pörkölőzöld (`#146947`), patinás sárgaréz (`#A35E06`), espresso crema (`#7A4824`);
  Archivo 500–800 + JetBrains Mono 400–700; 2 px-es keretek, 8 px-es kártyák, 5 px-es vezérlők,
  kemény `4px 4px 0` árnyékok, 20 px-es dupla koordinátás pontrács.
- Fejléc: nyomásmérő-csiga SVG, `CAFÉ CSIGA`, `[BAR 9.0 // PÖRKÖLŐ LAB]` plakett, zöld LED-es
  `ÜZEM` kapszula, rocker-témakapcsoló LED-del.
- Navigáció: `G01 · Forgalom` / `G02 · Készlet` hardveres fülek, `#stockBadge` piros számláló.
- Számozott műszerblokkok (`M-01…M-12`) teljes szélességű `--panel2` fejlécsávval, kódplakettel,
  LED-del és csavarral.
- KPI-modulok `G-01`–`G-04`: monospace cím, jobb felső plakett, Archivo 800 szám, alsó 5 px-es
  nyomássáv (`--a1`, `--a5`, `--a2`, `--a4`).
- Fizikai gombok, 45°-os szervizcsíkos `#stAlert`, LED-pöttyös pirulák, potenciométer `%`-kal.
- Új vászon-rajzolás: 11 px JetBrains Mono, 3 px-es kontrasztos oszloptető, csúcsoszlop sárgaréz,
  részleges mai nap 45°-os vonalkázás, milliméteres skálajelek, teljes szélességű sávsínek,
  36 radiális tickes donut 2 px-es résekkel, szaggatott időjárás-kereszt és sárgaréz trend,
  készletgrafikon 12%-os kitöltéssel, 9%-os védőzónával és gyémánt jelölésű szállítással.
- Témaváltás: `localStorage: csiga_theme`, minden vászon újrarajzolása, `document.fonts.ready` utáni
  újrarajzolás. A hőtérkép alap palettája a téma `--heat-lo → --heat-mid → --heat-hi` tokenjeiből épül.
- A Google Fonts az egyetlen külső hivatkozás; offline a rendszerfontokra esik vissza.

## Változatlan

Minden DOM ID, `data-tab` / `data-q` attribútum és a JS-logika változatlan. A meglévő adatok,
`localStorage`-beállítások és a domborzati hőtérkép minden funkciója megmarad.

## Ellenőrzés

```bash
python3 -m unittest discover -s tests     # 17 teszt: OK
node tests/dashboard_harness.js           # minden ellenőrzés rendben
```

Valódi böngészős vizuális ellenőrzés (világos/sötét, asztali/mobil, kontrasztok, 3D/2D/cellás)
még hátra van – a sandboxban nincs böngésző/WebGL.

## Telepítés / visszavonás

```bash
python3 -m generator.upload --index --force   # majd Ctrl+Shift+R
cp archive_no3/web/index.html web/index.html  # visszavonás
python3 -m generator.upload --index --force
```

Részletek: `docs/deploy.md` 2c. szakasz.

## Csomag tartalma

`csiga-dashboard_v11.0.zip`: README, HANDOFF, ez a release-jegyzet, `VERSION`, `requirements.txt`,
`.env.example`, `web/`, `generator/`, `tests/`, `docs/`, `deploy/`, `export/` (a harnesshez) és
`data/csiga.db` (a forrásadatbázis pillanatképe).

**Szándékosan nincs a csomagban:** `.env` (tárhely-jelszavak), `archive_no1/`–`archive_no3/`
(helyi rollback-pillanatképek; az `archive_no1/` privát `.env`-et is tartalmaz), `data/csiga.db-wal`,
`data/csiga.db-shm`, `data/upload_state.json`, `__pycache__/`, `*.pyc`.

