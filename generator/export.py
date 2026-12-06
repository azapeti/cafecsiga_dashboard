"""python -m generator.export [--out DIR] [--all] [--upload [--dry-run]] [--real]"""
import argparse, hashlib, json, math, os
from datetime import date
from . import config, db, stock as ST, upload

def _dump(path, obj):
    b = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    tmp = str(path) + ".tmp"; open(tmp, "wb").write(b); os.replace(tmp, path)
    return len(b), hashlib.sha256(b).hexdigest()

BILLS_BIN = 500  # Ft / számlaérték-bin – a dashboard F1 (violin) ábrájához

def bills_hist(c, a, b):
    """Számlaérték-eloszlás nap × óra bontásban, ritka tárolással.

    Visszatérés: {"bin": 500, "n": binok száma, "rows": [nap, óra, bin, db, …]} –
    a `rows` lapos, csak a nem nulla binok vannak benne (kb. 40 KB/hó a sűrű
    60 KB helyett). A `bin` abszolút (érték // bin); a dashboard a látható
    dátumtartományba eső napokat szűri ki belőle.
    """
    acc, mx = {}, 0
    for d, h, t in c.execute(
            "SELECT CAST(substr(ts,9,2) AS INT), CAST(substr(ts,12,2) AS INT), total_huf "
            "FROM payments WHERE ts>=? AND ts<?", (a, b)):
        if t > mx:
            mx = t
        k = t // BILLS_BIN
        acc[(d, h, k)] = acc.get((d, h, k), 0) + 1
    if not acc:
        return None
    rows = []
    for (d, h, k), n in sorted(acc.items()):
        rows += [d, h, k, n]
    return {"bin": BILLS_BIN, "n": mx // BILLS_BIN + 1, "rows": rows}

BASKET_MIN_SUPPORT = 0.001  # 0,1% – ennél ritkább pár csak zaj (co ≈ 10-es véletlen)
BASKET_TOP = 40             # ennyi párt teszünk a manifestbe lift szerint
BASKET_TOP_CO = 30          # + ennyit gyakoriság szerint (a kliens db-re is rendezhessen)

def _pair_query(c, n, min_co, order, limit):
    """Termékpárok egy fizetésen belül, lift = P(A∩B)/(P(A)·P(B))."""
    return c.execute(
        "WITH pc AS (SELECT product_id, COUNT(*) c FROM payment_items GROUP BY 1),"
        "     pr AS (SELECT i.product_id a, j.product_id b, COUNT(*) co"
        "            FROM payment_items i JOIN payment_items j"
        "              ON j.payment_id = i.payment_id AND i.product_id < j.product_id"
        "            GROUP BY 1, 2)"
        " SELECT pr.a, pr.b, pr.co, 1.0 * pr.co * ? / (pa.c * pb.c) AS lift"
        " FROM pr JOIN pc pa ON pa.product_id = pr.a JOIN pc pb ON pb.product_id = pr.b"
        " WHERE pr.co >= ? ORDER BY " + order + " LIMIT ?",
        (n, min_co, limit)).fetchall()

def basket_stats(c, min_support=BASKET_MIN_SUPPORT):
    """Kosárelemzés a teljes időszakra (a dashboard K1–K2 blokkja).

    - ``sizes``: [db 1 tételes, db 2 tételes, …] – a fizetésenkénti tételszám
      eloszlása. Egy tétel = egy különböző termék (egy számlán nincs duplikátum).
    - ``pairs``: [[a, b, co, lift], …] – a leggyakrabban együtt vett párok.
      A lift 1,0 = a külön-külön vásárlás szintje, >1 = ennél gyakrabban
      veszik együtt.
      Csak a support >= ``min_support`` párok kerülnek be (a co tehát ≥ 0,1%
      × fizetésszám); a lista a top lift + top gyakoriság uniója.
    - ``payments``: a számítás alapja (fizetésszám), a support % kliensoldali
      számításához.

    Az egész időszakra számol, mert egy napra szűkítve a párok statisztikailag
    értelmezhetetlenek lennének (0,1% support ≈ 60 fizetés).
    """
    n = c.execute("SELECT COUNT(*) FROM payments").fetchone()[0]
    if not n:
        return None
    mx = c.execute("SELECT MAX(cnt) FROM (SELECT COUNT(*) cnt FROM payment_items GROUP BY payment_id)").fetchone()[0] or 0
    sizes = [0] * mx
    for cnt, k in c.execute("SELECT cnt, COUNT(*) FROM (SELECT payment_id, COUNT(*) cnt FROM payment_items GROUP BY 1) GROUP BY 1"):
        sizes[cnt - 1] = k
    min_co = max(2, math.ceil(min_support * n))
    seen, pairs = set(), []
    for a, b, co, lift in (_pair_query(c, n, min_co, "lift DESC, pr.co DESC", BASKET_TOP) +
                           _pair_query(c, n, min_co, "pr.co DESC, lift DESC", BASKET_TOP_CO)):
        if (a, b) in seen:
            continue
        seen.add((a, b))
        pairs.append([a, b, co, round(lift, 3)])
    return {"payments": n, "min_support": min_support, "sizes": sizes, "pairs": pairs}

def basket_days(c, ym):
    """Kosárelemzés naponkénti aggregátuma (a dashboard időszak-szűréséhez).

    A teljes időszakú ``basket_stats`` nem alkalmas dátumtartomány-szűrésre,
    ezért a havi export a nyers fizetésekből naponként eltárolja:
      pay: [nap, fizetésszám, ...]
      sz:  [nap, tételszám, db, ...]
      pr:  [nap, termék_id, hány_fizetésben, ...]   (lift nevezője)
      pa:  [nap, a, b, közös_fizetésszám, ...]      (lift számlálója)
    A kliens ezeket a kiválasztott napokra összesíti → pontos lift/support.
    Lapos tömbök: közel 180 ezer pársor az egész adatbázisra (~2–3 MB).
    """
    a, b = f"{ym}-01 00:00:00", f"{ym}-32 00:00:00"
    pays = {}
    for d, n in c.execute("SELECT CAST(substr(ts,9,2) AS INT), COUNT(*) FROM payments "
                          "WHERE ts>=? AND ts<? GROUP BY 1", (a, b)):
        pays[d] = n
    if not pays:
        return {"pay": [], "sz": [], "pr": [], "pa": []}
    sz = []
    for d, k, n in c.execute(
            "SELECT CAST(substr(p.ts,9,2) AS INT), t.cnt, COUNT(*) FROM "
            "(SELECT payment_id, COUNT(*) cnt FROM payment_items GROUP BY 1) t "
            "JOIN payments p ON p.id=t.payment_id WHERE p.ts>=? AND p.ts<? "
            "GROUP BY 1,2 ORDER BY 1,2", (a, b)):
        sz += [d, k, n]
    pr = []
    for d, pid, n in c.execute(
            "SELECT CAST(substr(p.ts,9,2) AS INT), i.product_id, COUNT(DISTINCT p.id) "
            "FROM payments p JOIN payment_items i ON i.payment_id=p.id "
            "WHERE p.ts>=? AND p.ts<? GROUP BY 1,2 ORDER BY 1,2", (a, b)):
        pr += [d, pid, n]
    pa = []
    for d, x, y, co in c.execute(
            "SELECT CAST(substr(p.ts,9,2) AS INT), i.product_id, j.product_id, COUNT(*) "
            "FROM payments p JOIN payment_items i ON i.payment_id=p.id "
            "JOIN payment_items j ON j.payment_id=i.payment_id AND i.product_id<j.product_id "
            "WHERE p.ts>=? AND p.ts<? GROUP BY 1,2,3 ORDER BY 1,2,3", (a, b)):
        pa += [d, x, y, co]
    pay = []
    for d in sorted(pays):
        pay += [d, pays[d]]
    return {"pay": pay, "sz": sz, "pr": pr, "pa": pa}


def month_data(c, ym):
    a, b = f"{ym}-01 00:00:00", f"{ym}-32 00:00:00"
    sales = [list(r) for r in c.execute(
        """SELECT CAST(substr(p.ts,9,2) AS INT), CAST(substr(p.ts,12,2) AS INT), i.product_id, p.staff_id, SUM(i.qty), SUM(i.qty*i.unit_price_huf)
           FROM payments p JOIN payment_items i ON i.payment_id=p.id WHERE p.ts>=? AND p.ts<? GROUP BY 1,2,3,4 ORDER BY 1,2,3,4""", (a, b))]
    pay = [list(r) for r in c.execute(
        """SELECT CAST(substr(ts,9,2) AS INT), CAST(substr(ts,12,2) AS INT), staff_id, COUNT(*), SUM(total_huf), SUM(items_count), SUM(table_no=0)
           FROM payments WHERE ts>=? AND ts<? GROUP BY 1,2,3 ORDER BY 1,2,3""", (a, b))]
    last = c.execute("SELECT MAX(substr(ts,1,10)) FROM payments WHERE ts>=? AND ts<?", (a, b)).fetchone()[0]
    shifts = [list(r) for r in c.execute(
        "SELECT CAST(substr(date,9,2) AS INT), shift, staff_id FROM shifts "
        "WHERE date>=? AND date<? ORDER BY 1,2,3", (f"{ym}-01", f"{ym}-32"))]
    wx = [[int(r[0][8:10]), int(r[0][11:13]), r[1], r[2], r[3], r[4]] for r in c.execute(
        "SELECT ts_hour,temp_c,wind_kmh,precip_mm,sunshine_min FROM weather_hourly WHERE ts_hour>=? AND ts_hour<=? AND CAST(substr(ts_hour,12,2) AS INT) BETWEEN 9 AND 23 ORDER BY ts_hour",
        (a, f"{last} 23:59" if last else a))]
    return {"v": 1, "month": ym, "sales": sales, "pay": pay, "weather": wx, "bills": bills_hist(c, a, b),
            "shifts": shifts, "basket": basket_days(c, ym)}

def run(out=None, all_=False, demo=True, log=print):
    out = out or config.EXPORT_DIR; out.mkdir(parents=True, exist_ok=True)
    c = db.connect(); c.executescript(db.SCHEMA)
    first, last = c.execute("SELECT MIN(ts), MAX(ts) FROM payments").fetchone()
    if not first: raise SystemExit("Nincs adat – futtasd a backfillt.")
    epoch = db.meta_get(c, "epoch", "0"); now = config.now(); cur_ym = now.strftime("%Y-%m")
    old = {}
    mp = out / "manifest.json"
    if mp.exists():
        try: old = {m["month"]: m for m in json.loads(mp.read_text("utf-8")).get("months", [])}
        except Exception: pass
    months, y, m = [], int(first[:4]), int(first[5:7])
    while f"{y:04d}-{m:02d}" <= cur_ym:
        ym = f"{y:04d}-{m:02d}"; closed = ym < cur_ym; fn = f"{ym}.json"; o = old.get(ym)
        if closed and not all_ and o and o.get("closed") and o.get("epoch") == epoch and (out / fn).exists():
            months.append(o)
        else:
            n, sha = _dump(out / fn, month_data(c, ym)); months.append({"month": ym, "file": fn, "bytes": n, "sha256": sha, "closed": closed, "epoch": epoch})
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    snap = ST.snapshot(c, now); c.commit(); sn, ssha = _dump(out / "stock.json", snap)
    products = [{"id": r["product_id"], "name": r["name_hu"], "variant": r["variant"], "group": r["main_group"], "category": r["category"], "price": r["price_huf"]}
                for r in c.execute("SELECT * FROM products ORDER BY product_id")]
    staff = [{"id": r["staff_id"], "name": r["name"], "role": r["role"]} for r in c.execute("SELECT * FROM staff ORDER BY staff_id")]
    man = {"v": 1, "version": config.VERSION, "demo": bool(demo), "generated_at": db.ts(now), "timezone": config.TZ, "first_date": first[:10], "last_payment_ts": last,
           "months": months, "products": products, "staff": staff, "attribution": config.ATTRIBUTION,
           "basket": basket_stats(c),
           "stock": {**ST.summary(snap), "sha256": ssha, "lost_sales_30d": snap["lost_sales_30d"]}}
    _dump(mp, man)
    files = [(out / m["file"], m["file"]) for m in months] + [(out / "stock.json", "stock.json"), (mp, "manifest.json")]
    log(f"export: {len(months)} hónap, stock: {man['stock']['alerts']} rendelni kell / {man['stock']['out']} elfogyott / {man['stock']['ordered']} rendelve -> {out}")
    return files

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out"); ap.add_argument("--all", action="store_true"); ap.add_argument("--upload", action="store_true")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--real", action="store_true"); a = ap.parse_args()
    from pathlib import Path
    files = run(Path(a.out) if a.out else None, a.all, not a.real)
    if a.upload or a.dry_run:
        try: upload.upload(files, dry_run=a.dry_run)
        except SystemExit: raise
        except Exception as e: raise SystemExit(f"Feltöltési hiba: {type(e).__name__}: {e}")

if __name__ == "__main__": main()
