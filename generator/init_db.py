"""python -m generator.init_db [--reset]  – séma + étlap + személyzet + készlet-konfig betöltése."""
import argparse, csv, os
from . import config, db, staff, stock_settings

def rows(name):
    with open(config.GEN / name, encoding="utf-8", newline="") as f: return list(csv.DictReader(f))

def load_menu(conn):
    conn.execute("DELETE FROM products")
    for r in rows("menu.csv"):
        conn.execute("INSERT INTO products VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                     (int(r["product_id"]), r["main_group"], r["category"], r["subcategory"], r["name_hu"], r["name_en"], r["variant"],
                      int(r["volume_ml"] or 0), int(r["price_huf"]), int(r["is_food"]), int(r["is_alcohol"]), r["temp_class"], r["note"]))

def load_staff(conn):
    conn.execute("DELETE FROM staff")
    conn.executemany("INSERT INTO staff VALUES(?,?,?,?,?,?)", staff.STAFF)

def load_stock(conn):
    """stock_items.csv + stock_map.csv + stock_settings.json -> DB (a készletszinteket 100%-ra állítja)."""
    for t in ("stock_items", "product_stock", "stock_levels"): conn.execute(f"DELETE FROM {t}")
    ids = {}
    for i, r in enumerate(rows("stock_items.csv"), 1):
        ids[r["stock_item"]] = i
        conn.execute("INSERT INTO stock_items VALUES(?,?,?,?,?,?,?,?,1)", (i, r["stock_item"], r["category"], int(r["container_ml"]), r["container_label"],
                     int(r["full_containers"]), float(r["reorder_pct"]) if r["reorder_pct"].strip() else None, int(r["lead_time_days"])))
        conn.execute("INSERT INTO stock_levels VALUES(?,?,NULL)", (i, int(r["container_ml"]) * int(r["full_containers"])))
    for r in rows("stock_map.csv"):
        conn.execute("INSERT INTO product_stock VALUES(?,?,?)", (int(r["product_id"]), ids[r["stock_item"]], int(r["ml_per_unit"])))
    conn.execute("INSERT OR REPLACE INTO settings VALUES('global_reorder_pct',?)", (str(stock_settings.load()["global_reorder_pct"]),))

def reload_config(conn):
    load_menu(conn); load_staff(conn); load_stock(conn); conn.commit()

def build(conn):
    conn.executescript(db.SCHEMA); reload_config(conn)

def report(conn):
    n = lambda q: conn.execute(q).fetchone()[0]
    alc = n("SELECT COUNT(*) FROM products WHERE is_alcohol=1")
    mapped = n("SELECT COUNT(*) FROM products p JOIN product_stock s USING(product_id) WHERE p.is_alcohol=1")
    miss = [r[0] for r in conn.execute("SELECT name_hu||' '||variant FROM products p WHERE is_alcohol=1 AND product_id NOT IN (SELECT product_id FROM product_stock)")]
    print(f"termék: {n('SELECT COUNT(*) FROM products')} | személyzet: {n('SELECT COUNT(*) FROM staff')} | alkoholos: {alc}, készletelemre leképezve: {mapped}"
          f" | készletelem: {n('SELECT COUNT(*) FROM stock_items')}")
    if miss: print("HIÁNYZÓ stock_map sorok:", miss)
    return alc == mapped and not miss

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--reset", action="store_true"); a = ap.parse_args()
    if a.reset:
        for suf in ("", "-wal", "-shm"):
            p = str(config.DB_PATH) + suf
            if os.path.exists(p): os.remove(p)
    c = db.connect(); build(c); db.meta_set(c, "epoch", int(db.meta_get(c, "epoch", 0)) + 1); c.commit()
    return 0 if report(c) else 1

if __name__ == "__main__": raise SystemExit(main())
