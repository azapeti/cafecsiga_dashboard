"""python -m generator.live [--once] [--interval N]  – valós időben folytatja a szimulációt."""
import argparse, time
from . import config, db, simulate, weather_sync

def tick(conn, log=print):
    cat = simulate.load_catalog(conn); n = simulate.run_to(conn, cat, config.now())
    return n

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--once", action="store_true"); ap.add_argument("--interval", type=int, default=30)
    a = ap.parse_args(); conn = db.connect(); conn.executescript(db.SCHEMA); last_w = 0.0
    while True:
        try:
            if time.time() - last_w > 3600:
                weather_sync.recent(conn); last_w = time.time()
            tick(conn)
        except Exception as e:
            print("[live] hiba:", repr(e), flush=True)
            if a.once: raise
        if a.once: break
        time.sleep(a.interval)

if __name__ == "__main__": main()
