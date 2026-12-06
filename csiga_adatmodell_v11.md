# Csiga dashboard v11 – adatmodell és vizualizációs térkép

## 1. Táblák (SQLite)

| Tábla | Tartalom | Kapcsolat | Sor |
|---|---|---|---|
| `products` | Étlap: főcsoport, kategória, alkategória, név, variáns, térfogat, ár, étel/alkohol, hőfokosztály | PK product_id | 188 |
| `staff` | Személyzet: név, szerep, kedvelt műszak, sebesség, upsell | PK staff_id | 11 |
| `shifts` | Napi beosztás (dátum, műszak, dolgozó) | staff_id → staff | 2 718 |
| `payments` | Egy fizetés: időbélyeg, asztal (0 = elvitel), pincér, végösszeg, tételszám | staff_id → staff | 58 120 |
| `payment_items` | Fizetés sorai: termék, db, egységár | payment_id → payments.id; product_id → products | 141 500 |
| `weather_hourly` | Óránként: hőmérséklet, szél, csapadék, napsütés | PK ts_hour | 8 832 |
| `stock_items` | Készletelem: kategória, kiszerelés, teli db, küszöb %, szállítási idő | PK id | 60 |
| `product_stock` | Termék → készletelem leképezés (ml/egység) | product_id → products; stock_item_id → stock_items | 125 |
| `stock_levels` | Aktuális szint (ml) | stock_item_id → stock_items | 60 |
| `stock_movements` | Mozgás (ml): sale / waste / delivery / adjustment | stock_item_id → stock_items; payment_id → payments (csak sale) | 56 550 |
| `stock_orders` | Rendelések: leadás, várható érkezés, db, státusz, kiszállítás | stock_item_id → stock_items | 934 |
| `meta / settings / sim_state` | Belső kulcs-érték; napi kulcsok: arrivals:, turned_away:, stockout_lost: | – | – |
| `v_sales_lines (view)` | payments ⋈ items ⋈ products: dátum, óra, termék, csoport, pincér, asztal, db, bevétel | – | – |

## 2. Összekapcsolás

```
staff ──< payments ──< payment_items >── products ──< product_stock >── stock_items
  │                 │                                                     │
  └──< shifts       └── payments.ts  ≈ weather_hourly.ts_hour             ├── stock_levels
                        (óra: substr(ts,1,13))                            ├──< stock_orders
 stock_movements.stock_item_id → stock_items                              └──< stock_movements
 stock_movements.payment_id    → payments  (csak type='sale')
 shifts: payments.ts dátum + óra → műszak (reggeli 9-15 / napközbeni 12-18 / esti 17-24)
 Asztal: nincs külön tábla, csak payments.table_no (0 = elvitel)
```

## 3. Dashboardon van / nincs

| | Mi | Forrás |
|---|---|---|
| ✔ | Bevétel idősor (óra/nap/hét/hó), fizetésszám, kosárérték, eladott tétel + előző időszak | payments, payment_items |
| ✔ | Top 10 / leggyengébb 10 termék, el nem adott termékek | payment_items, products |
| ✔ | Hőtérkép: hét napja × óra (átl. bevétel) | payments |
| ✔ | Főcsoport fánk, 8 legnagyobb kategória | products |
| ✔ | Pincér-tábla: bevétel, fizetés, kosárérték, tétel/fizetés (csak átlag) | payments, staff |
| ✔ | **F1–F4 (v11.1):** számlaérték-violin óránként · napi bevétel-violin a hét napja szerint · pincér-beeswarm · alkoholarány-beeswarm | payments (+ export `bills`), payment_items, products, staff |
| ✔ | Időjárás: napi hőm. és csapadék vs. relatív forgalom (korreláció) | weather_hourly |
| ✔ | Készlet: szint %, küszöb, hátralévő nap, rendelés/ETA, 90 napos szintgörbe, elmaradt eladás 30 nap | stock_* |
| ✘ | Asztal / elvitel (table_no) – exportálva van, nincs megjelenítve | payments |
| ✘ | Beosztás, létszám/műszak – nincs exportálva | shifts |
| ✘ | Szél, napsütés – exportálva van, nincs használva | weather_hourly |
| ✘ | Alkohol/hideg-meleg osztály, térfogat, alkategória – nincs exportálva | products |
| ✘ | Pazarlás (waste), leltári eltérés, szállítások – csak a szintgörbében látszik | stock_movements |
| ✘ | Rendelési ciklus / gyakoriság – nincs exportálva | stock_orders |
| ✘ | Vendégforgalom: beérkezők, elküldöttek, napi elmaradt eladás – nincs exportálva | meta (arrivals, turned_away, stockout_lost) |
| ✘ | Pincér-teljesítmény eloszlása, műszak szerinti bontás, ünnepnap-hatás | payments, shifts, hu_days.py |

## 4. Új ábrák (mintaadaton legenerálva)

_Az ábrák a v11 generátorral futtatott 366 napos mintaadatból készültek (az időjárás szintetikus: a futtató környezetben nincs Open-Meteo hozzáférés). Az alakzatok illusztratívak, valódi Fruitsys-adatnál mások lesznek. Az „export kell?” kérdés: ami a táblák közül nincs a havi JSON-okban, ahhoz az export.py bővítése szükséges._

> **Megvalósítás (v11.1):** F1–F4 a dashboardon **kép nélkül, közvetlen canvasból** rajzolódik (a `fig/*.png` fájlok nincsenek a projektben): két új blokk a „Forgalom” fülön – *Eloszlás* (F1 · F2, új `Violin` core) és *Rajzás* (F3 · F4, a `docs/diagram-02-rajzas-diagram.md` §7 `Swarm` core-ja). F1-hez a `generator/export.py` `bills` mezője (`{bin:500, n, rows:[nap,óra,bin,db,…]}`, ritka tárolás) kellett; F2–F4 a meglévő exportból számol. F5–F7 nincs még megépítve.

### F1 Violin – számlaérték napszakonként
![F1 Violin – számlaérték napszakonként](fig/f1.png)
Források: payments. Mutatja a farkakat (nagy asztali számlák), amit az átlag elfed.

### F2 Violin – napi bevétel a hét napja szerint
![F2 Violin – napi bevétel a hét napja szerint](fig/f2.png)
Források: payments. Nem csak átlag, hanem szórás/kétcsúcsúság napokra.

### F3 Beeswarm – napi kosárérték pincérenként
![F3 Beeswarm – napi kosárérték pincérenként](fig/f3.png)
Források: payments, staff. Minden pont egy nap; látszik a konzisztencia és a kiugrók.

### F4 Beeswarm – alkoholarány napi bontásban
![F4 Beeswarm – alkoholarány napi bontásban](fig/f4.png)
Források: payment_items, products. Hétvégi/hétköznapi mix, ünnepnapok kiugrói.

### F5 Scatter + illesztés – hőmérséklet vs. hideg italok aránya
![F5 Scatter + illesztés – hőmérséklet vs. hideg italok aránya](fig/f5.png)
Források: items, products, weather_hourly. Termékmix-hatás, nem csak teljes forgalom; eső/száraz színezéssel.

### F6 Oszlop – pazarlás aránya kategóriánként
![F6 Oszlop – pazarlás aránya kategóriánként](fig/f6.png)
Források: stock_movements, stock_items. Waste a teljes kiadáshoz viszonyítva.

### F7 Violin – napi fizetésszám asztalonként
![F7 Violin – napi fizetésszám asztalonként](fig/f7.png)
Források: payments. Asztalkihasználtság, elvitel súlya (kb. 22%).

## 5. További ötletek

| Összefüggés | Táblák | Plot | Miért |
|---|---|---|---|
| Hőtérkép asztal × óra | payments | heatmap | Melyik asztal mikor telik |
| Óránkénti forgalom napokra bontva | payments | ridgeline (joyplot) | Napi profilok összehasonlítása hétköznap/hétvége |
| Naptár-hőtérkép (GitHub-stílus) | payments + hu_days | calendar heatmap | Ünnepnapok, szezon, kiugró napok |
| ABC / Pareto termékelemzés | payment_items, products | Pareto (oszlop + kumulált vonal) | Mely tételek adják a bevétel 80%-át |
| Kosárelemzés: mi fogy együtt | payment_items | lift heatmap | Upsell, kombinált ajánlatok |
| Pincér-rangsor alakulása | payments, staff | bump chart / slope chart | Havi rangváltozás |
| Létszám vs. bevétel / dolgozó-óra | shifts + payments | scatter + boxplot műszakonként | Túl-/alulstaffolt műszakok |
| Hőm. × csapadék × bevétel | payments + weather | hexbin / 2D sűrűség, facet: szél, napsütés | A jelenlegi egyszerű scatter kibővítése |
| Napok a kifogyásig | stock.json | lollipop / dumbbell | Mit kell először rendelni |
| Készletszint fűrészfog, több tétel | stock_movements | small multiples (facet line) | Rendelési ciklus, szállítási minta |
| Rendelések közti idő | stock_orders | violin / ECDF | Rendelési ritmus kategóriánként |
| Ár × db × bevétel | products + items | bubble chart | Olcsó-nagy vs. drága-kis tételek |
| Elmaradt eladás + elküldött vendég | meta | area / stacked bar, funnel | Kifogyás valódi ára, kapacitáshiány |
| Havi összevetés | payments | slope chart / waterfall | Mi hozta a változást hónapról hónapra |

**Javasolt sorrend:** F3 (beeswarm) és F1/F2 (violin) → a pincér-tábla és KPI-k mellé; utána asztal×óra hőtérkép és naptár-hőtérkép; a készlethez napok-a-kifogyásig lollipop.