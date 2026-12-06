"""Küszöbök igazságforrása: generator/stock_settings.json.
  python -m generator.stock_settings --global 15 | --set "Beefeater=25" | --unset "Beefeater" | --show
Érvényes küszöb = overrides (JSON) > stock_items.csv reorder_pct > global_reorder_pct (JSON)."""
import argparse, csv, json, sys
from . import config

PATH = config.GEN / "stock_settings.json"
DEFAULT = {"global_reorder_pct": 10, "overrides": {}}

def load():
    d = dict(DEFAULT, overrides={})
    if PATH.exists():
        j = json.loads(PATH.read_text(encoding="utf-8"))
        d["global_reorder_pct"] = check(j.get("global_reorder_pct", 10))
        d["overrides"] = {k: check(v) for k, v in (j.get("overrides") or {}).items()}
    return d

def check(v):
    v = float(v)
    if not 0 <= v <= 100: raise ValueError(f"A küszöb 0–100 között lehet, kapott: {v}")
    return int(v) if v == int(v) else v

def save(d):
    PATH.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def item_names():
    with open(config.GEN / "stock_items.csv", encoding="utf-8") as f:
        return [r["stock_item"] for r in csv.DictReader(f)]

def resolve(name):
    names = item_names()
    if name in names: return name
    c = [n for n in names if name.lower() in n.lower()]
    if len(c) == 1: return c[0]
    raise ValueError(f"'{name}': " + ("nincs ilyen készletelem" if not c else "nem egyértelmű: " + "; ".join(c[:8])))

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--global", dest="glob", type=float)
    ap.add_argument("--set", action="append", default=[]); ap.add_argument("--unset", action="append", default=[]); ap.add_argument("--show", action="store_true")
    a = ap.parse_args(argv); d = load()
    try:
        if a.glob is not None: d["global_reorder_pct"] = check(a.glob)
        for s in a.set:
            n, _, v = s.rpartition("="); d["overrides"][resolve(n)] = check(v)
        for n in a.unset: d["overrides"].pop(resolve(n), None)
    except ValueError as e:
        print("Hiba:", e); return 1
    if a.glob is not None or a.set or a.unset: save(d)
    print(json.dumps(d, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__": sys.exit(main())
