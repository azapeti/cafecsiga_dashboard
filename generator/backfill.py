"""python -m generator.backfill [--force]  – 12 hónap (366 nap) szintetikus forgalom + készlet."""
import argparse
from datetime import timedelta
from . import config, db, init_db, simulate, weather_sync

WIPE = ["payments", "payment_items", "shifts", "stock_movements", "stock_orders", "stock_levels", "sim_state"]

def wipe(c):
    for t in WIPE: c.execute(f"DELETE FROM {t}")
    c.execute("DELETE FROM meta WHERE key LIKE 'stockout_lost:%' OR key LIKE 'turned_away:%' OR key LIKE 'arrivals:%' OR key IN ('last_complete_date','start_date','last_commit_ts')")

def run(force=False, log=print):
    c = db.connect(); c.executescript(db.SCHEMA)
    if c.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0: init_db.reload_config(c)
    if c.execute("SELECT COUNT(*) FROM payments").fetchone()[0] and not force:
        log("Már van adat – a pótlást a live végzi (vagy használd: --force)."); return c
    if force:
        wipe(c); init_db.reload_config(c); db.meta_set(c, "epoch", int(db.meta_get(c, "epoch", 0)) + 1)
    now = config.now(); start = now.date() - timedelta(days=config.BACKFILL_DAYS)
    weather_sync.sync(c, start, now.date() + timedelta(days=2), log)
    db.meta_set(c, "start_date", start); db.meta_set(c, "last_complete_date", start - timedelta(days=1)); c.commit()
    cat = simulate.load_catalog(c); n = simulate.run_to(c, cat, now, log)
    log(f"Backfill kész: {n} nap ({start} .. {now.date()}). Zárt havi exportok újraépítéséhez: python -m generator.export --all")
    return c

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--force", action="store_true"); run(ap.parse_args().force)

if __name__ == "__main__": main()
