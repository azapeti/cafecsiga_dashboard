"""Közös beállítások. Hangolható: SEED, VOLUME_SCALE (és a profiles.py)."""
import os, pathlib
from datetime import datetime
VERSION = "v11.3"
ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN, DATA, WEB = ROOT / "generator", ROOT / "data", ROOT / "web"
EXPORT_DIR = ROOT / "export"
DB_PATH = pathlib.Path(os.environ.get("CSIGA_DB") or DATA / "csiga.db")
SEED = 42
VOLUME_SCALE = 1.2
LAT, LON = 47.4885, 19.0765            # közelítő (Rákóczi tér / Vásár utca)
TABLES = 10
OPEN_H, CLOSE_H, KITCHEN_END_H = 9, 24, 22
BACKFILL_DAYS = 365                     # + a mai nap = 366 nap
TREND_PER_YEAR = 0.08
TZ = "Europe/Budapest"
ATTRIBUTION = "Weather data by Open-Meteo.com (CC BY 4.0)"


def now():
    """Helyi (budapesti) idő, időzóna nélkül."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo(TZ)).replace(tzinfo=None, microsecond=0)
    except Exception:
        return datetime.now().replace(microsecond=0)
from datetime import date as _date
TREND_ORIGIN = _date(2026, 5, 18)       # itt a trend-szorzó = 1.0 (a backfill-ablak közepe)
