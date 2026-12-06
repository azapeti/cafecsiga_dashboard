"""Hangolható forgalmi profilok és kosár-súlyok (a generátor 'tekerőgombjai')."""
BASE_PARTIES = 134.0            # átlagos napi érkezés (kalibrált; * VOLUME_SCALE)
MONTH_F = {1: .88, 2: .92, 3: .98, 4: 1.02, 5: 1.08, 6: 1.10, 7: 1.05, 8: 1.00, 9: 1.07, 10: 1.05, 11: .98, 12: 1.10}
WEEKDAY_F = [.93, .96, .98, 1.03, 1.12, 1.14, .88]       # hétfő..vasárnap
HOURS = list(range(9, 24))
_SHARE = {
    "hetkoznap": [2, 5, 7, 9, 9, 7, 6, 7, 8, 10, 11, 9, 6, 3, 1],
    "pentek":    [2, 4, 6, 8, 8, 7, 6, 7, 8, 10, 12, 11, 8, 4, 2],
    "szombat":   [1, 3, 6, 8, 9, 8, 7, 7, 8, 10, 12, 11, 8, 4, 2],
    "vasarnap":  [1, 3, 6, 9, 10, 9, 8, 8, 8, 9, 9, 8, 6, 3, 1]}
def hour_share(wd):
    k = "pentek" if wd == 4 else "szombat" if wd == 5 else "vasarnap" if wd == 6 else "hetkoznap"
    s = _SHARE[k]; t = float(sum(s)); return {h: v / t for h, v in zip(HOURS, s)}

COUNTER_P = {9: .35, 10: .32, 11: .28, 12: .22, 13: .22, 14: .25, 15: .25, 16: .25, 17: .22, 18: .18, 19: .15, 20: .15, 21: .15, 22: .15, 23: .12}
PARTY_SIZES, PARTY_W = [1, 2, 3, 4, 5, 6], [.30, .38, .14, .10, .05, .03]
SPLIT_P = 0.10
ITEMS_PER_PERSON = [1.02, 1.2, 1.15, 1.42, 1.52]        # napszakonként (reggel, ebéd, délután, este, késő)
DAYPARTS = 5
def daypart(h): return 0 if h < 12 else 1 if h < 15 else 2 if h < 18 else 3 if h < 22 else 4

# kategória-súlyok (relatív) és napszak-szorzók (reggel, ebéd, délután, este, késő)
CAT_W = {"Kávé": 20, "Extra": 1.6, "Meleg ital": 7, "Egészségedre": 4, "Limonádé": 5, "Üdítő": 8, "Sör (alkoholmentes)": 1,
         "Sör": 12, "Long drink": 11, "Vodka": 1.4, "Gin": 3, "Tequila, mezcal": 1.2, "Rum": 4.5, "Keserű": 3.5, "Vermut": 1.0,
         "Whiskey": 3.5, "Pálinka": 1.0, "Likőr, párlat": 3, "Meleg ital (alkoholos)": 0.9, "Reggeli": 3, "Szendvics, előétel": 4.5,
         "Leves": 3, "Főétel": 4, "Wrap": 4.5, "Desszert": 4}
_COFFEE, _HOT, _SOFT = [3.0, 1.4, 1.5, .6, .2], [1.3, 1.0, 1.4, .8, .5], [.8, 1.2, 1.3, .9, .4]
_SPIRIT = [.02, .1, .4, 1.8, 2.6]
DP_MULT = {"Kávé": _COFFEE, "Extra": _COFFEE, "Meleg ital": _HOT, "Egészségedre": _SOFT, "Limonádé": _SOFT, "Üdítő": _SOFT,
           "Sör (alkoholmentes)": _SOFT, "Sör": [.05, .5, .9, 1.8, 2.0], "Long drink": [.02, .3, .7, 2.0, 2.4],
           "Meleg ital (alkoholos)": [0, .2, .6, 1.5, 1.8], "Reggeli": [4, .8, .1, 0, 0],
           "Szendvics, előétel": [.3, 3, 1.2, 1.4, 0], "Wrap": [.3, 3, 1.2, 1.4, 0], "Főétel": [.3, 3, 1.2, 1.4, 0],
           "Leves": [.2, 3, 1.2, 1.2, 0], "Desszert": [.6, 1.2, 2.8, 1.0, 0]}
for _c in ("Vodka", "Gin", "Tequila, mezcal", "Rum", "Keserű", "Vermut", "Whiskey", "Pálinka", "Likőr, párlat"): DP_MULT[_c] = _SPIRIT
VARIANT_W = {"30 ml": .62, "50 ml": .38, "csésze": .6, "tál": .4, "szimpla": .65, "dupla": .35, "500 ml": .5, "300 ml": .5}

import math
def temp_factor(cls, t):
    if cls == "hot": return min(1.8, max(.55, math.exp(-(t - 12) / 22)))
    if cls == "cold": return min(2.2, max(.4, math.exp((t - 12) / 16)))
    return 1.0
def weather_traffic_factor(t, precip):
    f = 1.0
    if precip >= .5: f *= .88
    if t < 0: f *= .92
    elif t < 5: f *= .96
    elif 15 <= t <= 26: f *= 1.06
    elif t > 30: f *= .92
    return f
