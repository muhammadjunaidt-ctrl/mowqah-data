"""Builds the static data site (site/v1/...) from prepared JSON:
sales.json, rent.json, price.json, rules.json (from prep.py / prep2.py) and districts.json (simplified boundaries).
Each city gets one small summary file; each district gets its own file of sales and rents."""
import collections, hashlib, json, os, statistics, sys, datetime

IN = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = sys.argv[2] if len(sys.argv) > 2 else "site"
CITIES = ["riyadh", "jeddah", "makkah", "madinah", "dammam", "khobar"]

def load(n):
    return json.load(open(os.path.join(IN, n), encoding="utf-8"))

def dump(path, obj):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))

def fid(key):  # file-name-safe id for an Arabic district key
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]

sales, rent, price, rules, districts = load("sales.json"), load("rent.json"), load("price.json"), load("rules.json"), load("districts.json")

# District price medians (whole period: year 0, and by quarter), residential only, >= 3 deals.
def quarter(d):
    return int(d[:4]), (int(d[5:7]) - 1) // 3 + 1
groups = collections.defaultdict(list)
for r in sales:
    if r["classification"] != "سكني" or r["area_sqm"] < 50 or r["price_sar"] < 10000:
        continue
    ppm = r["price_sar"] / r["area_sqm"]
    if not (100 <= ppm <= 60000):
        continue
    y, q = quarter(r["deal_date"])
    groups[(r["city"], r["district_key"], 0, 0)].append(ppm)
    groups[(r["city"], r["district_key"], y, q)].append(ppm)
stats = collections.defaultdict(list)
for (c, k, y, q), v in groups.items():
    if len(v) >= 3:
        stats[c].append([k, y, q, len(v), round(statistics.median(v), 2)])

by_d_sales = collections.defaultdict(list)
for r in sales:
    by_d_sales[(r["city"], r["district_key"])].append([r["ref"], r["deal_date"], r["classification"], r["units"], r["price_sar"], r["area_sqm"]])
by_d_rent = collections.defaultdict(list)
for r in rent:
    by_d_rent[(r["city"], r["district_key"])].append([r["year"], r["quarter"], r["unit_type"], r["contracts"], r["avg_rent_yearly_sar"], r["rent_per_sqm_sar"]])

names = []
for c in CITIES:
    ds = [d for d in districts if d["city"] == c]
    dump(f"v1/{c}/districts.json", [
        {"k": d["district_key"], "ar": d["name_ar"], "en": d.get("name_en"), "lat": float(d["centroid_lat"]), "lng": float(d["centroid_lng"]),
         "b": json.loads(d["boundary"]) if isinstance(d["boundary"], str) else d["boundary"]}
        for d in ds])
    names += [{"c": c, "k": d["district_key"], "ar": d["name_ar"], "en": d.get("name_en"), "lat": float(d["centroid_lat"]), "lng": float(d["centroid_lng"])} for d in ds]
    dump(f"v1/{c}/city.json", {
        "stats": stats[c],  # [district_key, year, quarter, deals, median SAR/m2]; year 0 = whole period
        "price": [[p["unit_type"], p["year"], p["quarter"], p["deals"], p["avg_price_per_sqm_sar"]] for p in price if p["city"] == c],
        "rules": [r for r in rules if r["city"] == c],
        "files": {k: fid(k) for (cc, k) in (set(by_d_sales) | set(by_d_rent)) if cc == c},  # district_key -> d/<id>.json
    })
keys = set(by_d_sales) | set(by_d_rent)
for (c, k) in keys:
    s = sorted(by_d_sales.get((c, k), []), key=lambda x: x[1], reverse=True)
    dump(f"v1/{c}/d/{fid(k)}.json", {"k": k, "sales": s, "rent": by_d_rent.get((c, k), [])})
dump("v1/names.json", names)
dump("v1/meta.json", {
    "built": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
    "sales": len(sales), "rent": len(rent), "districts": len(districts),
    "sales_from": min(r["deal_date"] for r in sales), "sales_to": max(r["deal_date"] for r in sales),
    "district_file": "v1/<city>/d/<first 12 hex of sha1(district_key)>.json",
})
print("built", len(keys), "district files")
