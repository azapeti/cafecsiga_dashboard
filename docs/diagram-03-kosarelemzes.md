# G03 · Kosárelemzés – implementációs összefoglaló

## 1. Archiválás (visszaállítási pont)

A módosítás előtti `web/index.html` elmentve a sorszámozott archívumba:
- `archive_no6/web/index.html`

Visszaállítás parancsa, ha bármi nem tetszik:
```bash
cp archive_no6/web/index.html web/index.html
```

---

## 2. Mit csináltam

### A) Előszámított adat export (`export/basket.json`)
Mivel a havi JSON exportok (`export/YYYY-MM.json`) napi-órai aggregátumokat tartalmaznak és nem fizetésenkénti tételsorokat, a `data/csiga.db` SQLite adatbázisból előállítottuk a `export/basket.json` fájlt:
- **`basket_dist`**: kosárméret-eloszlás (`1`, `2`, `3`, `4`, `5`, `6+` tétel), darabszámmal és %-kal (`total_payments = 59 326`, átlag `2,51` tétel/kosár).
- **`top_pairs`**: Top 15 termékpár `lift` szerint rendezve, minimum `50` közös kosár (support ≥ 0,08%) szűréssel, `co`, `support`, `lift`, `freqA`, `freqB`, `ga`, `gb` mezőkkel.

### B) Dashboard UI és chartok (`web/index.html`)
A meglévő Canvas-alapú rajzolórendszerhez igazodva (SVG helyett egységesen a dashboard saját `prep()` / `hook()` / `lerpHex()` Canvas segédeivel) elkészült az új **G03 · Kosárelemzés** fül:
1. **Navigáció és szekció (`#tab-basket`)**:
   - Új fül a menüben: `G03 · Kosárelemzés` (`data-tab="basket"`).
   - **Szimulált-adat figyelmeztetés (`#bkWarn`)**: automatikusan látható, ha `manifest.json` alapján `demo === true`.
2. **Kosárméret-eloszlás (`#cvBkDist`, `basketDist()`)**:
   - Oszlopdiagram `1`–`6+` tételszámra, százalékos címkékkel és hover tooltippel (pontos fizetésszám + arány).
3. **Top termékpárok (`#cvBkPairs`, `basketPairs()`)**:
   - Vízszintes sávdiagram `lift` szerint rendezve (min. 50 közös kosár).
   - A sáv hossza a `support` (előfordulási arány), a színe a `lift` erősségét jelzi (`--a5` → `--a1`), mellette `lift`, `co` darabszám, `support %` és kategória-jelvény (`ga + gb`).
   - Hover tooltipben: teljes párnév, lift, co-occurrence, support, egyedi gyakoriságok és kategóriák.
4. **Adatbetöltés és újrarendezés**:
   - `loadBasket()` a `data/basket.json` útvonalról tölti be az adatot (a meglévő `data/manifest.json` és `data/stock.json` mintájára).
   - `redraw()`, `redrawAll()`, `window.__csiga.renderBasket` bekötve.

---

## 3. Parancsok

### `export/basket.json` újragenerálása az aktuális `data/csiga.db`-ből
```bash
python3 - << 'PYEOF'
import sqlite3, json

db = sqlite3.connect('data/csiga.db')

basket_dist = db.execute("""
  SELECT items_count, COUNT(*) cnt
  FROM payments
  GROUP BY items_count
  ORDER BY items_count
""").fetchall()

dist, overflow = [], 0
for ic, cnt in basket_dist:
    if ic <= 5:
        dist.append({"size": ic, "count": cnt})
    else:
        overflow += cnt
if overflow:
    dist.append({"size": 6, "count": overflow, "label": "6+"})

total_payments = sum(d["count"] for d in dist)
for d in dist:
    d["pct"] = round(100.0 * d["count"] / total_payments, 1)

N = db.execute("SELECT COUNT(*) FROM payments").fetchone()[0]
pairs_data = db.execute("""
  WITH pairs AS (
    SELECT a.product_id AS p1, b.product_id AS p2, COUNT(*) AS co
    FROM payment_items a
    JOIN payment_items b ON a.payment_id=b.payment_id AND a.product_id<b.product_id
    GROUP BY a.product_id, b.product_id
    HAVING COUNT(*) >= 50
  ),
  freqs AS (
    SELECT product_id, COUNT(*) AS freq FROM payment_items GROUP BY product_id
  ),
  N AS (SELECT COUNT(*) AS total FROM payments)
  SELECT
    pr1.name_hu, pr2.name_hu,
    pr1.main_group, pr2.main_group,
    p.co,
    ROUND(1.0*p.co/N.total, 5) AS support,
    ROUND((1.0*p.co/N.total) / ((1.0*f1.freq/N.total)*(1.0*f2.freq/N.total)), 3) AS lift,
    f1.freq, f2.freq
  FROM pairs p
  JOIN freqs f1 ON f1.product_id=p.p1
  JOIN freqs f2 ON f2.product_id=p.p2
  JOIN products pr1 ON pr1.product_id=p.p1
  JOIN products pr2 ON pr2.product_id=p.p2
  CROSS JOIN N
  ORDER BY lift DESC
  LIMIT 15
""").fetchall()

pairs = [{
    "a": r[0], "b": r[1], "ga": r[2], "gb": r[3],
    "co": r[4], "support": r[5], "lift": r[6], "freqA": r[7], "freqB": r[8]
} for r in pairs_data]

avg_basket = db.execute("SELECT ROUND(AVG(items_count),2) FROM payments").fetchone()[0]
result = {
    "v": 1,
    "generated_at": db.execute("SELECT MAX(ts) FROM payments").fetchone()[0],
    "total_payments": N,
    "avg_basket_size": avg_basket,
    "basket_dist": dist,
    "top_pairs": pairs,
    "note": "Szimulált adat – a termékpárosítások közel egyenletesek"
}
with open('export/basket.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
PYEOF
```

### Tesztek futtatása
```bash
node tests/dashboard_harness.js
```

### Helyi megtekintés böngészőben
```bash
python3 -c "
import http.server, socketserver, os
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path.startswith('/data/'):
            return os.path.join(os.getcwd(), 'export', path[6:].split('?')[0])
        return os.path.join(os.getcwd(), 'web', path.lstrip('/').split('?')[0] or 'index.html')
socketserver.TCPServer(('127.0.0.1', 8080), H).serve_forever()
"
```
Ezután nyisd meg: `http://127.0.0.1:8080` → **G03 · Kosárelemzés** fül.
