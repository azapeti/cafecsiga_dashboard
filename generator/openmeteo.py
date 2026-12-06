"""Open-Meteo kliens (stdlib). Nem kereskedelmi ingyenes API: a dashboardon attribúció kell, éles üzleti használathoz fizetős csomag."""
import json, urllib.parse, urllib.request
from . import config

ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
FORECAST = "https://api.open-meteo.com/v1/forecast"
HOURLY = "temperature_2m,wind_speed_10m,precipitation,sunshine_duration"

def url(kind, start, end):
    q = dict(latitude=config.LAT, longitude=config.LON, start_date=str(start), end_date=str(end), hourly=HOURLY,
             timezone=config.TZ, wind_speed_unit="kmh")
    return (ARCHIVE if kind == "archive" else FORECAST) + "?" + urllib.parse.urlencode(q)

def parse(payload):
    """Open-Meteo JSON -> [(ts_hour, temp, wind, precip, sunshine_min)]; hiányzó (null) órák kimaradnak."""
    h = payload["hourly"]; out = []
    for i, t in enumerate(h["time"]):
        v = [h[k][i] for k in ("temperature_2m", "wind_speed_10m", "precipitation", "sunshine_duration")]
        if v[0] is None: continue
        out.append((t.replace("T", " "), v[0], v[1] or 0.0, v[2] or 0.0, round((v[3] or 0.0) / 60.0, 0)))
    return out

def fetch(kind, start, end, timeout=30):
    with urllib.request.urlopen(url(kind, start, end), timeout=timeout) as r:
        return parse(json.loads(r.read().decode("utf-8")))
