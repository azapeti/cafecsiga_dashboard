import sqlite3
from datetime import datetime
from . import config

FMT = "%Y-%m-%d %H:%M:%S"
def ts(dt): return dt.strftime(FMT)
def parse(s): return datetime.strptime(s, FMT)

SCHEMA = """
CREATE TABLE IF NOT EXISTS products(product_id INTEGER PRIMARY KEY, main_group TEXT, category TEXT, subcategory TEXT,
  name_hu TEXT, name_en TEXT, variant TEXT, volume_ml INTEGER, price_huf INTEGER, is_food INTEGER, is_alcohol INTEGER,
  temp_class TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS staff(staff_id INTEGER PRIMARY KEY, name TEXT, role TEXT, pref_shift TEXT, speed REAL, upsell REAL);
CREATE TABLE IF NOT EXISTS shifts(date TEXT, shift TEXT, staff_id INTEGER, PRIMARY KEY(date, shift, staff_id));
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, ts TEXT, table_no INTEGER, staff_id INTEGER, total_huf INTEGER, items_count INTEGER);
CREATE INDEX IF NOT EXISTS ix_pay_ts ON payments(ts);
CREATE TABLE IF NOT EXISTS payment_items(payment_id INTEGER, product_id INTEGER, qty INTEGER, unit_price_huf INTEGER);
CREATE INDEX IF NOT EXISTS ix_pi_pay ON payment_items(payment_id);
CREATE TABLE IF NOT EXISTS weather_hourly(ts_hour TEXT PRIMARY KEY, temp_c REAL, wind_kmh REAL, precip_mm REAL, sunshine_min REAL, source TEXT);
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE VIEW IF NOT EXISTS v_sales_lines AS
  SELECT substr(p.ts,1,10) AS date, CAST(substr(p.ts,12,2) AS INTEGER) AS hour, i.product_id, pr.main_group, pr.category,
         p.staff_id, p.table_no, i.qty, i.qty*i.unit_price_huf AS revenue_huf
  FROM payments p JOIN payment_items i ON i.payment_id=p.id JOIN products pr ON pr.product_id=i.product_id;
CREATE TABLE IF NOT EXISTS stock_items(id INTEGER PRIMARY KEY, name TEXT UNIQUE, category TEXT, container_ml INTEGER,
  container_label TEXT, full_containers INTEGER, reorder_pct REAL, lead_time_days INTEGER, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS product_stock(product_id INTEGER PRIMARY KEY, stock_item_id INTEGER, ml_per_unit INTEGER);
CREATE TABLE IF NOT EXISTS stock_levels(stock_item_id INTEGER PRIMARY KEY, current_ml INTEGER, updated_ts TEXT);
CREATE TABLE IF NOT EXISTS stock_movements(id INTEGER PRIMARY KEY, ts TEXT, stock_item_id INTEGER, type TEXT, delta_ml INTEGER,
  payment_id INTEGER, note TEXT);
CREATE INDEX IF NOT EXISTS ix_sm_ts ON stock_movements(ts);
CREATE INDEX IF NOT EXISTS ix_sm_item ON stock_movements(stock_item_id, ts);
CREATE TABLE IF NOT EXISTS stock_orders(id INTEGER PRIMARY KEY, stock_item_id INTEGER, placed_ts TEXT, expected_ts TEXT,
  containers INTEGER, status TEXT, delivered_ts TEXT);
CREATE TABLE IF NOT EXISTS sim_state(date TEXT PRIMARY KEY, state TEXT);
"""

def connect(path=None):
    path = str(path or config.DB_PATH)
    if path != ":memory:":
        config.DATA.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(path, timeout=30)
    c.row_factory = sqlite3.Row
    if path != ":memory:":
        c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=NORMAL")
    return c

def meta_get(c, k, d=None):
    r = c.execute("SELECT value FROM meta WHERE key=?", (k,)).fetchone()
    return r[0] if r else d
def meta_set(c, k, v):
    c.execute("INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)", (k, str(v)))
