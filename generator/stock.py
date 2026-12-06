"""Készlet-logika: küszöbök, státusz, stock.json, javaslat a full_containers értékekre.
  python -m generator.stock --suggest [--write] [--days 84]"""
import argparse, csv, math, json
from collections import defaultdict
from datetime import datetime, timedelta
from . import config, db, stock_settings

OK, ORDER, ORDERED, OUT = "OK", "RENDELNI KELL", "RENDELVE", "ELFOGYOTT"

def thresholds(conn):
    """-> ({item_id: pct}, {item_id: 'global'|'override'}, global_pct). Sorrend: JSON override > CSV reorder_pct > globális."""
    s = stock_settings.load(); g = s["global_reorder_pct"]; thr, src = {}, {}
    for r in conn.execute("SELECT id, name, reorder_pct FROM stock_items"):
        if r["name"] in s["overrides"]: thr[r["id"]], src[r["id"]] = s["overrides"][r["name"]], "override"
        elif r["reorder_pct"] is not None: thr[r["id"]], src[r["id"]] = r["reorder_pct"], "override"
        else: thr[r["id"]], src[r["id"]] = g, "global"
    return thr, src, g

def at_or_below(current_ml, full_ml, thr_pct):
    """Pontosan a küszöbön is 'rendelni kell' (<=)."""
    return current_ml * 100.0 <= thr_pct * full_ml

def status(current_ml, full_ml, thr_pct, has_open_order):
    if current_ml <= 0: return OUT
    if at_or_below(current_ml, full_ml, thr_pct): return ORDERED if has_open_order else ORDER
    return OK

URG = {OUT: 0, ORDER: 1, ORDERED: 2, OK: 3}

def snapshot(conn, now=None):
    """A stock.json tartalma (6.6)."""
    now = now or config.now(); thr, src, g = thresholds(conn)
    conn.execute("INSERT OR REPLACE INTO settings VALUES('global_reorder_pct',?)", (str(g),))
    since = db.ts(now - timedelta(days=14))
    avg = {r[0]: -r[1] / 14.0 for r in conn.execute("SELECT stock_item_id, SUM(delta_ml) FROM stock_movements WHERE type='sale' AND ts>=? GROUP BY 1", (since,))}
    orders = {}
    for r in conn.execute("SELECT * FROM stock_orders WHERE status='ordered' ORDER BY placed_ts"): orders[r["stock_item_id"]] = r
    lastdel = {r[0]: r[1] for r in conn.execute("SELECT stock_item_id, MAX(ts) FROM stock_movements WHERE type='delivery' GROUP BY 1")}
    items, cur = [], {}
    for r in conn.execute("SELECT i.*, COALESCE(l.current_ml,0) cur FROM stock_items i LEFT JOIN stock_levels l ON l.stock_item_id=i.id WHERE i.active=1 ORDER BY i.id"):
        full = r["container_ml"] * r["full_containers"]; cur[r["id"]] = r["cur"]; o = orders.get(r["id"]); a = avg.get(r["id"], 0.0)
        items.append({"id": r["id"], "name": r["name"], "category": r["category"], "container_ml": r["container_ml"], "container_label": r["container_label"],
                      "full_ml": full, "current_ml": r["cur"], "pct": round(r["cur"] * 100.0 / full, 1), "threshold_pct": thr[r["id"]], "threshold_source": src[r["id"]],
                      "status": status(r["cur"], full, thr[r["id"]], o is not None), "avg_daily_ml_14d": round(a),
                      "days_left": round(r["cur"] / a, 1) if a > 0 else None,
                      "open_order": {"expected_ts": o["expected_ts"], "containers": o["containers"]} if o else None, "last_delivery_ts": lastdel.get(r["id"])})
    items.sort(key=lambda x: (URG[x["status"]], x["pct"]))
    # history: napi záró szint, 90 nap
    today = now.date(); start = today - timedelta(days=89); delta = defaultdict(dict)
    for r in conn.execute("SELECT stock_item_id, substr(ts,1,10), SUM(delta_ml) FROM stock_movements WHERE ts>=? GROUP BY 1,2", (f"{start} 00:00:00",)):
        delta[r[0]][r[1]] = r[2]
    hist = {}
    for it in items:
        lv, out, d = it["current_ml"], [], today
        while d >= start:
            out.append([str(d), lv]); lv -= delta[it["id"]].get(str(d), 0); d -= timedelta(days=1)
        hist[str(it["id"])] = out[::-1]
    lost = sum(int(r[0]) for r in conn.execute("SELECT value FROM meta WHERE key>=? AND key<=?", (f"stockout_lost:{today - timedelta(days=29)}", f"stockout_lost:{today}")))
    return {"v": 1, "generated_at": db.ts(now), "global_reorder_pct": g, "lost_sales_30d": lost, "items": items, "history": hist}

def summary(snap):
    c = lambda s: sum(1 for i in snap["items"] if i["status"] == s)
    return {"file": "stock.json", "alerts": c(ORDER), "out": c(OUT), "ordered": c(ORDERED)}

def suggest(days=84, write=False):
    import sqlite3
    from datetime import date
    from . import init_db, simulate, weather
    conn = db.connect(":memory:"); init_db.build(conn); cat = simulate.load_catalog(conn)
    end = config.now().date() - timedelta(days=1); cons = defaultdict(float)
    for k in range(days):
        d = end - timedelta(days=days - 1 - k)
        res = simulate.simulate_day(cat, d, weather.synthetic_day(d), None, track=False)
        for m in res["movements"]:
            if m[2] == "sale": cons[m[1]] += -m[3]
    path = config.GEN / "stock_items.csv"
    with open(path, encoding="utf-8", newline="") as f: rows = list(csv.DictReader(f)); head = list(rows[0].keys())
    names = {r["name"]: r["id"] for r in conn.execute("SELECT id,name FROM stock_items")}
    print(f"{'készletelem':44s}{'ml/hét':>9s}{'régi':>6s}{'új':>5s}")
    for r in rows:
        cml = int(r["container_ml"]); wk = cons[names[r["stock_item"]]] / days * 7
        n = math.ceil(2 * wk / cml); n = max(n, 1 if cml >= 20000 else 12 if (r["category"] == "Sör" and cml <= 500) else 2)
        print(f"{r['stock_item'][:43]:44s}{wk:9.0f}{r['full_containers']:>6s}{n:5d}"); r["full_containers"] = str(n)
    if write:
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, head, lineterminator="\n"); w.writeheader(); w.writerows(rows)
        print("-> stock_items.csv frissítve")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--suggest", action="store_true"); ap.add_argument("--write", action="store_true"); ap.add_argument("--days", type=int, default=84)
    a = ap.parse_args()
    if a.suggest: suggest(a.days, a.write)

if __name__ == "__main__": main()
