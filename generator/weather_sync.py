"""python -m generator.weather_sync --days 365 | --recent"""
import argparse
from datetime import timedelta
from . import config, db, openmeteo, weather

def sync(conn, start, end, log=print):
    """Valós adat (archive >80 napnál régebbi, forecast az utolsó ~80 napra és előre); hiba esetén szintetikus tartalék."""
    today = config.now().date(); cut = today - timedelta(days=80)
    ranges = []
    if start < cut: ranges.append(("archive", start, min(end, cut - timedelta(days=1))))
    if end >= cut: ranges.append(("forecast", max(start, cut), end))
    real = 0
    for kind, a, b in ranges:
        try:
            rows = openmeteo.fetch(kind, a, b)
            conn.executemany("INSERT OR REPLACE INTO weather_hourly VALUES(?,?,?,?,?,'open-meteo')", rows)
            real += len(rows)
        except Exception as e:
            log(f"[weather] Open-Meteo hiba ({kind} {a}..{b}): {e} -> szintetikus tartalék")
    d, syn = start, 0
    while d <= end:
        n = conn.execute("SELECT COUNT(*) FROM weather_hourly WHERE ts_hour BETWEEN ? AND ?", (weather.key(d, 0), weather.key(d, 23))).fetchone()[0]
        if n < 24: weather.get_day(conn, d); syn += 24 - n
        d += timedelta(days=1)
    conn.commit()
    log(f"[weather] {start}..{end}: valós {real} óra, szintetikus pótlás {syn} óra")
    return real, syn

def recent(conn, log=print):
    t = config.now().date(); return sync(conn, t - timedelta(days=3), t + timedelta(days=2), log)

def main():
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--days", type=int); g.add_argument("--recent", action="store_true")
    a = ap.parse_args(); c = db.connect(); c.executescript(db.SCHEMA)
    if a.recent: recent(c)
    else:
        t = config.now().date(); sync(c, t - timedelta(days=a.days), t + timedelta(days=2))

if __name__ == "__main__": main()
