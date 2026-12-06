"""Determinisztikus napi szimuláció (nap-seedelt) + készletkezelés + commit az SQLite-ba."""
import bisect, copy, hashlib, heapq, itertools, json, math, random
from datetime import datetime, timedelta
from . import config, db, hu_days, stock as ST, staff as S
from . import profiles as P

def _u(s): return int(hashlib.md5(s.encode()).hexdigest()[:8], 16) % 1000 / 1000.0
def poisson(r, lam):
    if lam <= 0: return 0
    if lam > 40: return max(0, int(round(r.gauss(lam, math.sqrt(lam)))))
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= r.random()
        if p <= L: return k
        k += 1
def bucket(t): return min(9, max(0, int(round((t + 5) / 5.0))))


class Catalog:
    def __init__(self, conn):
        self.products = [dict(r) for r in conn.execute("SELECT * FROM products ORDER BY product_id")]
        self.pids = [p["product_id"] for p in self.products]
        self.prod = {p["product_id"]: p for p in self.products}
        self.items = {}
        for r in conn.execute("SELECT * FROM stock_items WHERE active=1 ORDER BY id"):
            self.items[r["id"]] = dict(id=r["id"], name=r["name"], category=r["category"], cml=r["container_ml"], full=r["container_ml"] * r["full_containers"], lead=r["lead_time_days"])
        self.pstock = {r["product_id"]: (r["stock_item_id"], r["ml_per_unit"]) for r in conn.execute("SELECT * FROM product_stock")}
        self.thr = ST.thresholds(conn)[0]
        groups, catrank = {}, {}
        for i, p in enumerate(self.products): groups.setdefault((p["category"], p["name_hu"]), []).append(i)
        rank = {g: .4 + 1.6 * _u(g[1]) for g in groups}
        for g, r in rank.items(): catrank[g[0]] = catrank.get(g[0], 0) + r
        self.base = [0.0] * len(self.products)
        for g, idx in groups.items():
            vf = [P.VARIANT_W.get(self.products[i]["variant"], 1.0) for i in idx]
            for i, v in zip(idx, vf): self.base[i] = P.CAT_W[g[0]] * rank[g] / catrank[g[0]] * v / sum(vf)
        self.cum = {}
        for dp in range(P.DAYPARTS):
            for b in range(10):
                acc, out = 0.0, []
                for i, p in enumerate(self.products):
                    acc += self.base[i] * P.DP_MULT[p["category"]][dp] * P.temp_factor(p["temp_class"], -5 + 5 * b); out.append(acc)
                self.cum[(dp, b)] = (out, acc)
        self.cat_pids = {}
        for p in self.products: self.cat_pids.setdefault(p["category"], []).append(p["product_id"])
        self.idx = {pid: i for i, pid in enumerate(self.pids)}

def load_catalog(conn): return Catalog(conn)

def fresh_state(cat):
    return {"levels": {i: it["full"] for i, it in cat.items.items()}, "orders": [], "pending": []}


def _arrivals(d, info, weather, arng, drng, assign):
    base = P.BASE_PARTIES * config.VOLUME_SCALE
    noise = math.exp(drng.gauss(0, .10)); ev = drng.random(); evf = 1.4 if ev < .02 else .7 if ev > .98 else 1.0
    trend = 1 + config.TREND_PER_YEAR * ((d - config.TREND_ORIGIN).days / 365.0)
    dayf = P.MONTH_F[d.month] * P.WEEKDAY_F[d.weekday()] * trend * info["factor"] * noise * evf
    share = P.hour_share(d.weekday()); day0 = datetime(d.year, d.month, d.day); close = day0 + timedelta(hours=info["close_h"])
    arr = []
    for h in range(info["open_h"], info["close_h"]):
        wx = weather[h]; lam = base * dayf * share[h] * P.weather_traffic_factor(wx["temp_c"], wx["precip_mm"])
        for _ in range(poisson(arng, lam)):
            t = day0 + timedelta(hours=h, minutes=arng.randint(0, 59), seconds=arng.randint(0, 59))
            counter = arng.random() < P.COUNTER_P[h]
            size = arng.choices([1, 2], [.8, .2])[0] if counter else arng.choices(P.PARTY_SIZES, P.PARTY_W)[0]
            arr.append((t, counter, size))
    arr.sort(key=lambda x: x[0])
    tables = [day0] * config.TABLES; pays, turned = [], []
    for t, counter, size in arr:
        h = t.hour; ids = S.on_shift(assign, h); sid = arng.choices(ids, [S.BY_ID[i][4] for i in ids])[0]; speed = S.BY_ID[sid][4]
        if counter:
            pay = min(t + timedelta(minutes=arng.uniform(2, 8)), close - timedelta(seconds=30)); tno = 0
        else:
            free = [i for i in range(config.TABLES) if tables[i] <= t]
            if free: i, seat = free[0], t
            else:
                i = min(range(config.TABLES), key=tables.__getitem__); wait = (tables[i] - t).total_seconds() / 60
                if wait <= arng.uniform(4, 14): seat = tables[i]
                else: turned.append(db.ts(t)); continue
            if seat >= close - timedelta(minutes=10): turned.append(db.ts(t)); continue
            mean = [24, 33, 36, 45, 44][P.daypart(h)] + 5 * (size - 1)
            dwell = max(15.0, arng.gauss(mean, 12)) / speed
            pay = min(seat + timedelta(minutes=dwell), close - timedelta(minutes=arng.uniform(1, 10)))
            pay = max(pay, seat + timedelta(minutes=5)); tables[i] = pay + timedelta(minutes=1); tno = i + 1
        parts = [size]
        if size >= 2 and arng.random() < P.SPLIT_P: parts = [(size + 1) // 2, size // 2]
        for k, ps in enumerate(parts):
            pays.append((db.ts(pay + timedelta(seconds=k * arng.randint(20, 120))), tno, sid, ps))
    return [db.ts(a[0]) for a in arr], turned, pays, dayf


def simulate_day(cat, d, weather, start_state, track=True):
    info = hu_days.day_info(d); assign = S.assign(d)
    arng, drng = random.Random(f"{config.SEED}:{d}:arr"), random.Random(f"{config.SEED}:{d}:day")
    brng, srng = random.Random(f"{config.SEED}:{d}:bsk"), random.Random(f"{config.SEED}:{d}:stk")
    form = {s[0]: max(.85, drng.gauss(1, .05)) for s in S.STAFF}
    st = copy.deepcopy(start_state) if (track and start_state) else {"levels": {}, "orders": [], "pending": []}
    lv = st["levels"]
    res = dict(date=str(d), payments=[], movements=[], orders_new=[], deliveries=[], arrive_ts=[], turned_ts=[], lost_ts=[], assign=assign,
               start_levels=dict(lv), start_order_ids={o["key"]: o["id"] for o in st["orders"]}, info=info)
    heap, seq = [], itertools.count()
    push = lambda t, k, x: heapq.heappush(heap, (t, next(seq), k, x))
    day_s, d8 = f"{d} 00:00:00", f"{d} 08:00:00"

    def move(item, typ, delta, ts, pi=None, note=""):
        if track: lv[item] += delta
        res["movements"].append((ts, item, typ, delta, pi, note))

    def schedule(item, ts):
        if not track: return
        it = cat.items[item]
        if any(o["item"] == item for o in st["orders"]) or any(p["item"] == item for p in st["pending"]): return
        if not ST.at_or_below(lv[item], it["full"], cat.thr[item]): return
        days = srng.choices([0, 1, 2, 3], [.35, .30, .20, .15])[0]
        pd = db.parse(ts) + timedelta(minutes=srng.randint(20, 180), days=days)
        if pd.weekday() >= 5 and srng.random() < .7:
            pd = datetime(pd.year, pd.month, pd.day, srng.randint(9, 11), srng.randint(0, 59)) + timedelta(days=7 - pd.weekday())
        st["pending"].append(dict(item=item, place_ts=db.ts(pd)))
        if pd.date() <= d: push(db.ts(pd), "place", item)

    def place(item, ts):
        st["pending"] = [p for p in st["pending"] if p["item"] != item]
        if any(o["item"] == item for o in st["orders"]): return
        it = cat.items[item]; cont = max(1, math.ceil((it["full"] - lv[item]) / it["cml"])); pd = db.parse(ts).date()
        dd = pd + timedelta(days=it["lead"])
        while not hu_days.is_workday(dd) or dd <= pd: dd += timedelta(days=1)
        if srng.random() < .04:
            for _ in range(srng.randint(1, 2)):
                dd += timedelta(days=1)
                while not hu_days.is_workday(dd): dd += timedelta(days=1)
        short = srng.random() < .04
        if short: cont = max(1, round(cont * srng.uniform(.5, .8)))
        o = dict(key=f"{item}@{ts}", id=None, item=item, placed_ts=ts, expected_ts=f"{dd} 08:{srng.randint(0, 40):02d}:00", containers=cont, short=short)
        st["orders"].append(o); res["orders_new"].append(o)

    def deliver(key, ts):
        o = next((x for x in st["orders"] if x["key"] == key), None)
        if not o: return
        st["orders"].remove(o); it = cat.items[o["item"]]; old = lv[o["item"]]
        new = min(it["full"], old + o["containers"] * it["cml"]) if o["short"] else it["full"]
        if new > old: move(o["item"], "delivery", new - old, ts, None, f"szállítás: {o['containers']} egység" + (" (hiányos)" if o["short"] else ""))
        res["deliveries"].append((ts, key)); schedule(o["item"], ts)

    def adjust(ts):
        ids = sorted(cat.items); item = ids[srng.randrange(len(ids))]; it = cat.items[item]
        delta = int(round(srng.uniform(.005, .03) * it["full"] * (-1 if srng.random() < .6 else 1)))
        delta = -min(-delta, lv[item]) if delta < 0 else min(delta, it["full"] - lv[item])
        if delta: move(item, "adjustment", delta, ts, None, "leltári eltérés"); schedule(item, ts)

    def resolve(pid, use):
        if not track or pid not in cat.pstock: return pid
        item, ml = cat.pstock[pid]
        if lv[item] - use.get(item, 0) >= ml: use[item] = use.get(item, 0) + ml; return pid
        if brng.random() < .8:
            c = [q for q in cat.cat_pids[cat.prod[pid]["category"]] if q in cat.pstock and lv[cat.pstock[q][0]] - use.get(cat.pstock[q][0], 0) >= cat.pstock[q][1]]
            if c:
                q = brng.choices(c, [cat.base[cat.idx[x]] for x in c])[0]; use[cat.pstock[q][0]] = use.get(cat.pstock[q][0], 0) + cat.pstock[q][1]; return q
        return None

    def pay(ev):
        ts, tno, sid, persons = ev; h = int(ts[11:13]); dp = P.daypart(h); wx = weather[h]
        cum, tot = cat.cum[(dp, bucket(wx["temp_c"]))]; up = S.BY_ID[sid][5] * form[sid]; lines, use = {}, {}
        for _ in range(persons):
            for _ in range(1 + poisson(brng, max(0.0, P.ITEMS_PER_PERSON[dp] - 1) * up)):
                pid = cat.pids[min(bisect.bisect_right(cum, brng.random() * tot), len(cum) - 1)]
                pid = resolve(pid, use)
                if pid is None: res["lost_ts"].append(ts); continue
                lines[pid] = lines.get(pid, 0) + 1
        if not lines: return
        items = [(pid, q, cat.prod[pid]["price_huf"]) for pid, q in lines.items()]
        pi = len(res["payments"])
        res["payments"].append(dict(ts=ts, table=tno, staff=sid, items=items, total=sum(q * p for _, q, p in items), count=sum(q for _, q, _ in items)))
        for pid, q, _ in items:
            if pid not in cat.pstock: continue
            item, ml = cat.pstock[pid]; it = cat.items[item]
            move(item, "sale", -q * ml, ts, pi)
            for _ in range(q):
                if srng.random() < .007:
                    w = min(int(ml * srng.uniform(.4, 1.5)), lv[item] if track else 10 ** 9)
                    if w > 0: move(item, "waste", -w, ts, None, "kifolyás")
                elif srng.random() < .0004:
                    w = min(it["cml"], lv[item] if track else 10 ** 9)
                    if w > 0: move(item, "waste", -w, ts, None, "törés")
            schedule(item, ts)

    if not info["closed"]:
        wx = weather
        res["arrive_ts"], res["turned_ts"], pays, res["day_factor"] = _arrivals(d, info, wx, arng, drng, assign)
        for p in pays: push(p[0], "pay", p)
    if track:
        for o in st["orders"]:
            if o["expected_ts"][:10] <= str(d): push(max(o["expected_ts"], d8) if o["expected_ts"][:10] == str(d) else d8, "deliver", o["key"])
        for p in list(st["pending"]):
            if p["place_ts"][:10] <= str(d): push(max(p["place_ts"], day_s), "place", p["item"])
        if d.day == 1 and not info["closed"]: push(f"{d} 08:30:00", "adjust", None)
    while heap:
        t, _, k, x = heapq.heappop(heap)
        if k == "pay": pay(x)
        elif k == "deliver": deliver(x, t)
        elif k == "place": place(x, t)
        else: adjust(t)
    res["end_state"] = st
    return res


# ---------------- commit / futtatás ----------------
def commit_day(conn, d, res, cutoff=None, complete=True):
    c = conn; ds, de = f"{d} 00:00:00", f"{d + timedelta(days=1)} 00:00:00"
    c.execute("DELETE FROM payment_items WHERE payment_id IN (SELECT id FROM payments WHERE ts>=? AND ts<?)", (ds, de))
    c.execute("DELETE FROM payments WHERE ts>=? AND ts<?", (ds, de))
    c.execute("DELETE FROM stock_movements WHERE ts>=? AND ts<?", (ds, de))
    c.execute("DELETE FROM stock_orders WHERE placed_ts>=? AND placed_ts<?", (ds, de))
    c.execute("UPDATE stock_orders SET status='ordered', delivered_ts=NULL WHERE delivered_ts>=? AND delivered_ts<?", (ds, de))
    c.execute("DELETE FROM shifts WHERE date=?", (str(d),))
    c.executemany("INSERT INTO shifts VALUES(?,?,?)", [(str(d), sh, i) for sh, ids in res["assign"].items() for i in ids])
    ok = (lambda t: True) if cutoff is None else (lambda t: t <= cutoff)
    pid_of = {}
    for i, p in enumerate(res["payments"]):
        if not ok(p["ts"]): continue
        cur = c.execute("INSERT INTO payments(ts,table_no,staff_id,total_huf,items_count) VALUES(?,?,?,?,?)", (p["ts"], p["table"], p["staff"], p["total"], p["count"]))
        pid_of[i] = cur.lastrowid
        c.executemany("INSERT INTO payment_items VALUES(?,?,?,?)", [(cur.lastrowid, a, q, pr) for a, q, pr in p["items"]])
    lv = dict(res["start_levels"])
    for t, item, typ, delta, pi, note in res["movements"]:
        if not ok(t): continue
        c.execute("INSERT INTO stock_movements(ts,stock_item_id,type,delta_ml,payment_id,note) VALUES(?,?,?,?,?,?)", (t, item, typ, delta, pid_of.get(pi), note))
        lv[item] = lv.get(item, 0) + delta
    ids = dict(res["start_order_ids"])
    for o in res["orders_new"]:
        if ok(o["placed_ts"]):
            ids[o["key"]] = c.execute("INSERT INTO stock_orders(stock_item_id,placed_ts,expected_ts,containers,status) VALUES(?,?,?,?,'ordered')",
                                      (o["item"], o["placed_ts"], o["expected_ts"], o["containers"])).lastrowid
    for t, key in res["deliveries"]:
        if ok(t) and key in ids: c.execute("UPDATE stock_orders SET status='delivered', delivered_ts=? WHERE id=?", (t, ids[key]))
    stamp = cutoff or de
    c.executemany("INSERT OR REPLACE INTO stock_levels VALUES(?,?,?)", [(i, v, stamp) for i, v in lv.items()])
    for key, lst in (("stockout_lost", res["lost_ts"]), ("turned_away", res["turned_ts"]), ("arrivals", res["arrive_ts"])):
        db.meta_set(c, f"{key}:{d}", sum(1 for t in lst if ok(t)))
    if complete:
        stt = res["end_state"]
        for o in stt["orders"]:
            if o["id"] is None: o["id"] = ids[o["key"]]
        c.execute("INSERT OR REPLACE INTO sim_state VALUES(?,?)", (str(d + timedelta(days=1)), json.dumps(stt)))
        db.meta_set(c, "last_complete_date", d)
    db.meta_set(c, "last_commit_ts", cutoff or de)
    c.commit()

def load_state(conn, cat, d):
    r = conn.execute("SELECT state FROM sim_state WHERE date=?", (str(d),)).fetchone()
    if r:
        s = json.loads(r[0]); s["levels"] = {int(k): v for k, v in s["levels"].items()}; return s
    if str(d) == db.meta_get(conn, "start_date"): return fresh_state(cat)
    raise RuntimeError(f"Nincs kiinduló állapot ({d}) – futtasd: python -m generator.backfill --force")

def run_to(conn, cat, upto, log=None):
    """Hézagmentesen szimulál az 'upto' időpontig (a befejezett napokat véglegesíti, a mait részlegesen)."""
    from datetime import date as _d
    last = db.meta_get(conn, "last_complete_date")
    if last is None: raise RuntimeError("Nincs adat – futtasd: python -m generator.backfill")
    d = _d.fromisoformat(last) + timedelta(days=1); n = 0; cu = db.ts(upto)
    from . import weather
    while d <= upto.date():
        complete = d < upto.date()
        res = simulate_day(cat, d, weather.get_day(conn, d), load_state(conn, cat, d))
        commit_day(conn, d, res, None if complete else cu, complete); n += 1
        if log and complete and (n % 30 == 0): log(f"  ... {d}")
        d += timedelta(days=1)
    return n
