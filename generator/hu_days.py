"""Magyar munkaszüneti napok. Az áthelyezett napok táblája ÉVENTE FRISSÍTENDŐ (REST_DAYS, WORK_SATURDAYS)."""
from datetime import date, timedelta

FIXED = {(1, 1): "Újév", (3, 15): "Nemzeti ünnep", (5, 1): "Munka ünnepe", (8, 20): "Államalapítás",
         (10, 23): "Nemzeti ünnep", (11, 1): "Mindenszentek", (12, 25): "Karácsony", (12, 26): "Karácsony 2. napja"}
# Áthelyezett pihenőnapok / ledolgozós szombatok (2026: több forrás alapján; 2025: emlékezetből, ellenőrizendő!)
# 2026: dec. 24. a törvénymódosítás miatt munkaszüneti nap, dec. 12. nem munkanap.
REST_DAYS = {2025: {(5, 2), (10, 24), (12, 24)}, 2026: {(1, 2), (8, 21), (12, 24)}}
WORK_SATURDAYS = {2025: {(5, 17), (11, 8), (12, 13)}, 2026: {(1, 10), (8, 8)}}


def easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mo, da = divmod(h + l - 7 * m + 114, 31)
    return date(y, mo, da + 1)


def holiday_name(d):
    n = FIXED.get((d.month, d.day))
    if n: return n
    e = easter(d.year)
    return {e - timedelta(2): "Nagypéntek", e: "Húsvétvasárnap", e + timedelta(1): "Húsvéthétfő",
            e + timedelta(49): "Pünkösdvasárnap", e + timedelta(50): "Pünkösdhétfő"}.get(d)


def is_rest_day(d): return (d.month, d.day) in REST_DAYS.get(d.year, ())
def is_holiday(d): return holiday_name(d) is not None
def is_workday(d):
    """Szállítási munkanap: hétfő–péntek, nem ünnep, nem áthelyezett pihenőnap."""
    return d.weekday() < 5 and not is_holiday(d) and not is_rest_day(d)


def day_info(d):
    """-> dict(open_h, close_h, closed, factor, name). Nyitvatartás: dec 24: 9–14, dec 25 zárva, jan 1: 12-től."""
    name = holiday_name(d)
    o, c, f, closed = 9, 24, 1.0, False
    if (d.month, d.day) == (12, 25): closed = True; f = 0
    elif (d.month, d.day) == (12, 24): c, f, name = 14, 0.9, name or "Szenteste"
    elif (d.month, d.day) == (1, 1): o, f = 12, 0.8
    elif (d.month, d.day) == (12, 31): f, name = 1.25, name or "Szilveszter"
    elif name in ("Húsvétvasárnap", "Pünkösdvasárnap"): f = 0.75
    elif name == "Nagypéntek": f = 0.8
    elif name: f = 0.85
    elif is_rest_day(d): f, name = 0.95, "Áthelyezett pihenőnap"
    return dict(open_h=o, close_h=c, closed=closed, factor=f, name=name)
