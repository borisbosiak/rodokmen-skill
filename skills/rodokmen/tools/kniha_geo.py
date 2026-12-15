#!/usr/bin/env python3
"""Podklad mapy pro rodinnou knihu: řeky a hranice z Natural Earth → kniha/geo.json (reference/kniha.md).

Použití (z kořene projektu):
  python3 -I tools/kniha_geo.py <reky.geojson> [<hranice.geojson>] [--okraj 0.6]

Natural Earth je volné dílo (public domain), naturalearthdata.com → Downloads → 1:10m Physical „Rivers + lake
centerlines“ (a pro Evropu „Rivers, Europe supplement“) a 1:10m Cultural „Admin 0 – Boundary lines“. Stáhni ZIP se
shapefilem a převeď na GeoJSON (např. `ogr2ogr -f GeoJSON reky.geojson ne_10m_rivers_europe.shp`), nebo stáhni
GeoJSON verzi z github.com/nvkelso/natural-earth-vector (složka geojson/).
Nástroj vezme jen úseky uvnitř obdélníku kolem obcí z data/mista.json (+ okraj ve stupních) – výsledek má desítky kB.
Bez kniha/geo.json kniha vyjde taky, mapa je jen bez řek a hranic.
"""
import json, os, sys
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def linie(gj):
    """(jméno, [[lon, lat], …]) pro každou čáru v GeoJSON."""
    for f in gj.get("features", []):
        g = f.get("geometry") or {}
        jm = (f.get("properties") or {}).get("name") or (f.get("properties") or {}).get("NAME") or ""
        if g.get("type") == "LineString":
            yield jm, g["coordinates"]
        elif g.get("type") == "MultiLineString":
            for c in g["coordinates"]:
                yield jm, c


def orez(body, bb):
    """Rozdělí čáru na úseky uvnitř obdélníku (bod mimo = konec úseku; první bod venku se ponechá kvůli plynulosti)."""
    x0, y0, x1, y1 = bb
    uvnitr = lambda p: x0 <= p[0] <= x1 and y0 <= p[1] <= y1
    out, cur = [], []
    for i, p in enumerate(body):
        if uvnitr(p):
            if not cur and i > 0:
                cur.append(body[i - 1])
            cur.append(p)
        elif cur:
            cur.append(p)
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [[[round(a, 4), round(b, 4)] for a, b, *_ in s] for s in out if len(s) > 1]


def main():
    argv = sys.argv[1:]
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__.strip())
    okraj = 0.6
    if "--okraj" in argv:
        i = argv.index("--okraj")
        okraj = float(argv[i + 1])
        del argv[i:i + 2]
    args = argv
    mista = json.load(open(os.path.join(ROOT, "data", "mista.json"), encoding="utf-8"))
    pts = [(v["lon"], v["lat"]) for k, v in mista.items() if not k.startswith("_") and "lat" in v]
    if not pts:
        sys.exit("data/mista.json nemá obce se souřadnicemi – nejdřív mista.py")
    bb = (min(p[0] for p in pts) - okraj, min(p[1] for p in pts) - okraj,
          max(p[0] for p in pts) + okraj, max(p[1] for p in pts) + okraj)
    geo = {"zdroj": "Natural Earth 1:10m (volné dílo), naturalearthdata.com", "reky": {}, "hranice": []}
    for jm, c in linie(json.load(open(args[0], encoding="utf-8"))):
        for s in orez(c, bb):
            geo["reky"].setdefault(jm or "?", []).append(s)
    if len(args) > 1:
        for _, c in linie(json.load(open(args[1], encoding="utf-8"))):
            geo["hranice"] += orez(c, bb)
    os.makedirs(os.path.join(ROOT, "kniha"), exist_ok=True)
    p = os.path.join(ROOT, "kniha", "geo.json")
    json.dump(geo, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{p}: {sum(len(v) for v in geo['reky'].values())} úseků řek ({len(geo['reky'])} řek), "
          f"{len(geo['hranice'])} úseků hranic, {os.path.getsize(p) // 1024} kB")


if __name__ == "__main__":
    main()
