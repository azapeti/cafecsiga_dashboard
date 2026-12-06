"""Időjárás: DB-ből olvas; hiányzó órákra determinisztikus szintetikus tartalék."""
import math, random
from datetime import date, datetime, timedelta
from functools import lru_cache
from . import config

@lru_cache(maxsize=None)
def _knot(k, salt): return random.Random(f"{config.SEED}:wx:{salt}:{k}").gauss(0, 1)
def _smooth(x, salt):
    k = math.floor(x); f = x - k; f = f * f * (3 - 2 * f)
    return _knot(k, salt) * (1 - f) + _knot(k + 1, salt) * f

def synthetic_day(d):
    doy, x = d.timetuple().tm_yday, d.toordinal()
    seas = 11.5 + 11.5 * math.sin(2 * math.pi * (doy - 110) / 365)
    anom = 4.2 * _smooth(x / 3.5, "t")
    amp = 3.0 + 1.5 * math.sin(2 * math.pi * (doy - 110) / 365)
    wet = _smooth(x / 2.5, "p"); cloud = _smooth(x / 2.0, "c")
    dl = 12 + 4.3 * math.sin(2 * math.pi * (doy - 80) / 365)
    clear = min(1.0, max(0.0, .55 - .35 * cloud)) * (.25 if wet > .55 else 1.0)
    out = []
    for h in range(24):
        t = seas + anom + amp * math.sin(2 * math.pi * (h - 9) / 24)
        r = random.Random(f"{config.SEED}:wxh:{d}:{h}")
        p = round(max(0.0, (wet - .55)) * 3.2 * r.random(), 1) if (wet > .55 and r.random() < .5) else 0.0
        w = max(1.0, 10 + 5 * _smooth(x / 1.5, "w") + 2 * math.sin(2 * math.pi * (h - 10) / 24))
        up = 1.0 if abs(h + .5 - 12.5) < dl / 2 else 0.0
        out.append(dict(temp_c=round(t, 1), wind_kmh=round(w, 1), precip_mm=p, sunshine_min=round(60 * clear * up, 0), source="synthetic"))
    return out

def key(d, h): return f"{d} {h:02d}:00"

def get_day(conn, d):
    """24 órás lista az adott napra; hiányzó órák szintetikusan pótolva és eltárolva."""
    rows = {r["ts_hour"]: r for r in conn.execute("SELECT * FROM weather_hourly WHERE ts_hour BETWEEN ? AND ?", (key(d, 0), key(d, 23)))}
    syn, out, ins = None, [], []
    for h in range(24):
        r = rows.get(key(d, h))
        if r is None:
            syn = syn or synthetic_day(d); s = syn[h]
            ins.append((key(d, h), s["temp_c"], s["wind_kmh"], s["precip_mm"], s["sunshine_min"], "synthetic")); out.append(s)
        else:
            out.append(dict(temp_c=r["temp_c"], wind_kmh=r["wind_kmh"], precip_mm=r["precip_mm"], sunshine_min=r["sunshine_min"], source=r["source"]))
    if ins:
        conn.executemany("INSERT OR IGNORE INTO weather_hourly VALUES(?,?,?,?,?,?)", ins)
    return out
