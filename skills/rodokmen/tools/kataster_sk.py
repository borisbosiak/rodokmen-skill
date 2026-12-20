#!/usr/bin/env python3
"""Dom na Slovensku: adresa -> súpisné číslo, poloha, parcely registra C a E, firmy na adrese, staré mapy.

Dejiny domu sa na Slovensku sledujú po PARCELE, nie po čísle domu (reference/dom-sk.md). Nástroj nájde
dnešnú parcelu a list vlastníctva (LV) k adrese a k nej odkazy na staré mapy. Mená vlastníkov nevracia
(otvorené služby ich nemajú) – LV si pozri na katasterportal.sk a mená žijúcich nikdy nedávaj na web.

  python3 -I tools/kataster_sk.py adresa "Hlavná 120, Obec A"                         -> poloha, súp. č., parcely C/E
  python3 -I tools/kataster_sk.py bod 48.1000 18.2000                             -> parcely C/E v bode (WGS84)
  python3 -I tools/kataster_sk.py firmy "Obec A" "Hlavná" [číslo] [--aj-osoby]
                                                                                  -> firmy a spolky so sídlom na adrese
  python3 -I tools/kataster_sk.py mapa 48.1000 18.2000 [--uloz priečinok] [--m 250]
                                                                                  -> výrez: dnešný kataster, 3. vojenské
                                                                                     mapovanie (revízia 1920–34) a dnešná
                                                                                     ortofotomapa, všetko v tom istom výreze
  python3 -I tools/kataster_sk.py supisne "Obec A" 45                            -> budova so súpisným číslom 45 dnes:
                                                                                     poloha, parcela, stojí na nej budova?
  python3 -I tools/kataster_sk.py odkazy "Obec A" [--hu "A falu"] [--de "A-Dorf"] [LAT LON]
                                                                                  -> odkazy na hľadanie (bez sťahovania):
                                                                                     Hungaricana (katastrálna pozemková kniha
                                                                                     1880/1908, plány obce s domami, plány
                                                                                     miest s ulicami), Street View, ZBGIS
  python3 -I tools/kataster_sk.py ortofoto 48.1000 18.2000 [--uloz priečinok] [--m 250]
                                                                                  -> dnešná ortofotomapa + odkaz na
                                                                                     historickú (1949, len prezeranie)
  Prepínač --json vypíše surové údaje (pre data/domy.py alebo ďalší skript).

Zdroje (licencia):
  - poloha a súpisné/orientačné číslo: OpenStreetMap Nominatim (ODbL; 1 dotaz/s, žiadne hromadné dopyty).
    Adresné body ZBGIS (RA_Adresne_body) sú presnejšie, ale skriptu vracajú stránku „veľký počet dopytov“ / 503 –
    nástroj ich nepoužíva; súp. č. over v mapovom klientovi ZBGIS v prehliadači.
  - parcely: ÚGKK SR, WMS katastra kn_wms_norm (register C) a uo_wms_norm (register E), CC BY 4.0.
  - firmy: Register právnických osôb ŠÚ SR, api.statistics.sk/rpo/v1 (CC BY 4.0). Živnostníkov a SHR
    (fyzické osoby, často žijúce) nástroj skryje; --aj-osoby ich ukáže len na tvoje lokálne poznámky.
  - staré mapy: ÚGKK SR, 3. vojenské mapovanie (HM_III_VM), CC BY 4.0. Na web pridaj riadok o zdroji.
  - súpisné číslo: OpenStreetMap cez Overpass API (addr:conscriptionnumber, ODbL), pri preťažení Nominatim.
    Vracia len budovu a parcelu, nikdy vlastníkov. Pôvodné číslo mohlo byť prečíslované – over na mape (dom-sk.md §4a).
  - ortofotomapa dnes: ÚGKK SR / GKÚ, ZBGIS WMS Ortofoto, CC BY 4.0. Historická ortofotomapa 1949 (portál TUZVO,
    licencia GEODIS) je len na prezeranie – nástroj dá odkaz, nič z nej nesťahuje ani nedáva na web.
Všetky dopyty idú cez brzdu slusne.py (pri 403/429/503 sa web zastaví a nástroj skončí kódom 3).
"""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda proti zablokování archivem (společný limit dotazů, tools/slusne.py)

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

UA = "rodokmen-skill/1.0 (genealogy research; github.com/borisbosiak/rodokmen-skill)"
NOMINATIM = "https://nominatim.openstreetmap.org/search"
WMS_C = "https://kataster.skgeodesy.sk/eskn/services/NR/kn_wms_norm/MapServer/WmsServer"
WMS_E = "https://kataster.skgeodesy.sk/eskn/services/NR/uo_wms_norm/MapServer/WmsServer"
WMS_HM3 = "https://zbgisws.skgeodesy.sk/hm_III_vm/service.svc/get"
RPO = "https://api.statistics.sk/rpo/v1/search"
OVERPASS = "https://overpass-api.de/api/interpreter"
WMS_ORTO = "https://zbgisws.skgeodesy.sk/zbgis_ortofoto_wms/service.svc/get"
HOFM_PREHLIADAC = "https://gis.tuzvo.sk/?page_id=1226"   # historická ortofotomapa 1949 – len prezeranie (licencia)
HUNGARICANA = "https://maps.hungaricana.hu/en/search/results/"   # skripty dostanú 403 – len odkazy do prehliadača
ZBGIS_MAPA = "https://zbgis.skgeodesy.sk/mapka/sk/kataster"
# Čo hľadať na Hungaricane (MNL OL, HM HIM) – dom-sk.md §4a a sources-sk-hu.md
HU_HLADANIA = (
    ("katasteri telekkönyve", "katastrálna pozemková kniha 1880 / register 1908 (MNL OL S 79) – stĺpec číslo domu"),
    ("házakkal jelölt településrajz", "plán obce so zakreslenými domami (napr. lesné mapy S 14, okolo 1780–1830)"),
    ("város", "plán mesta (HM HIM, sign. G I h; často so zoznamom ulíc) – staré názvy ulíc → dnešné"),
)
BUDOVA = re.compile(r"postavená budova|budov", re.I)
OSOBY = re.compile(r"živnost|SHR|samostatne hospodáriac", re.I)   # registre fyzických osôb


class Chyba(Exception):
    pass


def _get(url, params, prijmi_json=True):
    u = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "sk"})
    with urllib.request.urlopen(req, timeout=60) as r:
        telo = r.read()
        typ = r.headers.get("Content-Type", "")
    if not prijmi_json:
        return telo, typ
    if "html" in typ or telo.lstrip()[:1] == b"<":
        raise Chyba(f"{urllib.parse.urlsplit(url).hostname} vrátil HTML namiesto dát (preťaženie alebo blokovanie). "
                    "Neopakuj to hneď; skús neskôr alebo v prehliadači.")
    return json.loads(telo)


# ---------- adresa ----------

def rozdel_adresu(text):
    """'Ulica 12, Obec' -> (ulica s číslom, obec). Bez čiarky: celý text ako voľný dopyt."""
    casti = [c.strip() for c in text.split(",") if c.strip()]
    if len(casti) >= 2:
        return casti[0], casti[-1]
    return None, text.strip()


def presun_cislo(ulica):
    """Nominatim chce číslo pred ulicou: 'Školská 4' -> '4 Školská'."""
    m = re.match(r"^(.*?)\s+(\d+[A-Za-z]?(?:/\d+[A-Za-z]?)?)$", ulica or "")
    return f"{m.group(2)} {m.group(1)}" if m else ulica


def cisla(house_number):
    """OSM 'súpisné/orientačné' ('1780/11') -> (súpisné, orientačné); samotné číslo je nejasné."""
    if not house_number:
        return None, None
    if "/" in house_number:
        s, o = house_number.split("/", 1)
        return s.strip(), o.strip()
    return None, house_number.strip()


def geokoduj(text):
    ulica, obec = rozdel_adresu(text)
    p = {"format": "jsonv2", "addressdetails": 1, "extratags": 1, "limit": 3, "countrycodes": "sk"}
    if ulica:
        p.update(street=presun_cislo(ulica), city=obec)
    else:
        p["q"] = obec
    vysl = _get(NOMINATIM, p)
    out = []
    for x in vysl:
        a = x.get("address", {})
        et = x.get("extratags") or {}
        sup, ori = cisla(a.get("house_number"))
        out.append({
            "lat": float(x["lat"]), "lon": float(x["lon"]), "nazov": x.get("display_name"),
            "supisne": et.get("addr:conscriptionnumber") or sup,
            "orientacne": et.get("addr:streetnumber") or ori,
            "obec": a.get("city") or a.get("town") or a.get("village"),
            "ulica": a.get("road") or a.get("square") or a.get("place"),
        })
    return out


# ---------- parcely ----------

def _bbox(lat, lon, d=0.00025):
    return f"{lat - d},{lon - d},{lat + d},{lon + d}"   # WMS 1.3.0 + EPSG:4326 = poradie lat,lon


def _hodnota(v):
    return None if v in (None, "", "Null", "null") else v


def parcely(lat, lon):
    vysl = []
    for url, vrstvy, reg in ((WMS_C, "5", "C"), (WMS_E, "0", "E")):
        d = _get(url, {
            "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetFeatureInfo", "LAYERS": vrstvy,
            "QUERY_LAYERS": vrstvy, "STYLES": "", "CRS": "EPSG:4326", "BBOX": _bbox(lat, lon),
            "WIDTH": 101, "HEIGHT": 101, "I": 50, "J": 50,
            "INFO_FORMAT": "application/geo+json", "FEATURE_COUNT": 3})
        for f in d.get("features", []):
            pr = f.get("properties", {})
            cislo = next((v for k, v in pr.items() if k.startswith("Číslo parcely")), None)
            vysl.append({
                "register": reg, "parcela": cislo,
                "ku": pr.get("Názov katastrálneho územia"), "ku_kod": pr.get("Kód katastrálneho územia"),
                "lv": _hodnota(pr.get("Číslo listu vlastníctva")), "vymera_m2": pr.get("Výmera SPI v m2"),
                "druh": pr.get("Názov druhu pozemku"), "vyuzitie": pr.get("Názov spôsobu využívania pozemku"),
            })
    return vysl


def stoji_budova(ps):
    """True, keď na niektorej parcele registra C dnes stojí budova (spôsob využívania), None, keď to nevieme."""
    c = [p for p in ps if p.get("register") == "C"]
    if not c:
        return None
    return any(BUDOVA.search(str(p.get("vyuzitie") or "")) or "Zastavan" in str(p.get("druh") or "") for p in c)


# ---------- súpisné číslo ----------

def _cislo_ok(cislo):
    c = str(cislo).strip()
    if not re.fullmatch(r"\d{1,5}[a-zA-Z]?", c):
        raise Chyba(f"súpisné číslo „{cislo}“ – čakám číslo, napr. 45 alebo 45a")
    return c


def _z_overpass(obec, cislo):
    o = obec.replace("\\", "").replace('"', "")
    q = (f'[out:json][timeout:25];area["boundary"="administrative"]["name"="{o}"]->.a;'
         f'(nwr(area.a)["addr:conscriptionnumber"="{cislo}"];'
         f'nwr(area.a)["addr:housenumber"~"^{cislo}(/|$)"][!"addr:conscriptionnumber"];);out center tags 20;')
    try:
        d = _get(OVERPASS, {"data": q})
    except urllib.error.HTTPError as e:
        if e.code in (502, 504):
            raise Chyba("Overpass API je preťažené (HTTP %d)" % e.code)
        raise
    out = []
    for e in d.get("elements", []):
        t = e.get("tags", {})
        pol = e.get("center") or {"lat": e.get("lat"), "lon": e.get("lon")}
        if pol.get("lat") is None:
            continue
        sup, ori = cisla(t.get("addr:housenumber"))
        out.append({"lat": float(pol["lat"]), "lon": float(pol["lon"]),
                    "supisne": t.get("addr:conscriptionnumber") or sup or t.get("addr:housenumber"),
                    "orientacne": t.get("addr:streetnumber") or ori,
                    "ulica": t.get("addr:street") or t.get("addr:place"), "obec": t.get("addr:city") or obec,
                    "budova": t.get("building"), "zdroj": f"OSM {e.get('type')}/{e.get('id')}"})
    return out


def _z_nominatim(obec, cislo):
    d = _get(NOMINATIM, {"q": f"{cislo}, {obec}, Slovensko", "format": "jsonv2", "addressdetails": 1,
                         "extratags": 1, "countrycodes": "sk", "limit": 10})
    out = []
    for x in d:
        a, et = x.get("address", {}), x.get("extratags") or {}
        hn = str(a.get("house_number") or "")
        sup, ori = cisla(hn)
        sup = et.get("addr:conscriptionnumber") or sup or (hn if hn and "/" not in hn else None)
        if str(sup or "") != cislo:
            continue
        out.append({"lat": float(x["lat"]), "lon": float(x["lon"]), "supisne": sup,
                    "orientacne": et.get("addr:streetnumber") or ori, "ulica": a.get("road") or a.get("place"),
                    "obec": a.get("city") or a.get("town") or a.get("village") or obec, "budova": x.get("type"),
                    "zdroj": f"OSM {x.get('osm_type')}/{x.get('osm_id')} (Nominatim)"})
    return out


def supisne(obec, cislo):
    """Dnešná budova so súpisným číslom v obci: [dict(lat, lon, supisne, orientacne, ulica, obec, budova, zdroj)].
    Najprv Overpass (addr:conscriptionnumber), pri preťažení alebo prázdnom výsledku Nominatim."""
    cislo = _cislo_ok(cislo)
    try:
        out = _z_overpass(obec, cislo)
    except Chyba:
        out = []
    return out or _z_nominatim(obec, cislo)


# ---------- odkazy na hľadanie (nič nesťahuje) ----------

def odkazy(obec, hu=None, de=None, lat=None, lon=None):
    """[(popis, url)] – vyhľadávania na Hungaricane pod slovenským, maďarským aj nemeckým názvom obce, Street View
    a mapový klient ZBGIS v bode. Hungaricana skripty odmieta (403), preto len odkazy do prehliadača."""
    out = []
    mena = [m for m in dict.fromkeys(x for x in (hu, de, obec) if x)]
    for fraza, popis in HU_HLADANIA:
        for m in mena:
            out.append((f"Hungaricana – {popis}: {m}",
                        HUNGARICANA + "?" + urllib.parse.urlencode({"query": f"{m} {fraza}"})))
    if lat is not None and lon is not None:
        out.append(("Google Street View – dnešný pohľad z ulice (len pozrieť, dátum snímky si zapíš)",
                    "https://www.google.com/maps/@?" + urllib.parse.urlencode(
                        {"api": 1, "map_action": "pano", "viewpoint": f"{lat:.6f},{lon:.6f}"})))
        out.append(("ZBGIS mapový klient – kataster v bode (over súpisné číslo a parcelu)",
                    f"{ZBGIS_MAPA}?pos={lat:.6f},{lon:.6f},19"))
        out.append(("Historická ortofotomapa 1949 (len prezeranie, licencia)", HOFM_PREHLIADAC))
    return out


# ---------- firmy (RPO) ----------

def _platne(polozky):
    return polozky[-1]["value"] if polozky else ""


def firmy(obec, ulica, cislo=None, aj_osoby=False):
    d = _get(RPO, {"addressMunicipality": obec, "addressStreet": ulica})
    out, skryte = [], 0
    for r in d.get("results", []):
        register = (((r.get("sourceRegister") or {}).get("value") or {}).get("value")) or ""
        if OSOBY.search(register) and not aj_osoby:
            skryte += 1
            continue
        adr = [a for a in r.get("addresses", []) if (a.get("street") or "").casefold() == ulica.casefold()]
        if cislo:
            adr = [a for a in adr if _sedi_cislo(cislo, a)]
            if not adr:
                continue
        out.append({
            "nazov": _platne(r.get("fullNames", [])),
            "nazvy": [n["value"] for n in r.get("fullNames", [])],
            "ico": _platne(r.get("identifiers", [])),
            "register": register, "vznik": r.get("establishment"), "zanik": r.get("termination"),
            "adresy": [{"cislo": a.get("buildingNumber"), "supisne": a.get("regNumber") or None,
                        "od": a.get("validFrom"), "do": a.get("validTo")} for a in adr],
        })
    out.sort(key=lambda f: min((a["od"] or "9999") for a in f["adresy"]) if f["adresy"] else "9999")
    return out, skryte


def _sedi_cislo(cislo, a):
    cislo = str(cislo).strip()
    bn = str(a.get("buildingNumber") or "")
    kusy = [k.strip() for k in bn.split("/")]
    return cislo in kusy or cislo == str(a.get("regNumber") or "")


# ---------- staré mapy ----------

def mapa_url(sluzba, vrstvy, lat, lon, m=150, px=1000):
    d_lat = m / 111320.0
    d_lon = m / (111320.0 * max(0.2, abs(__import__("math").cos(lat * 3.14159265 / 180))))
    return sluzba + "?" + urllib.parse.urlencode({
        "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": vrstvy, "STYLES": "",
        "CRS": "EPSG:4326", "BBOX": f"{lat - d_lat},{lon - d_lon},{lat + d_lat},{lon + d_lon}",
        "WIDTH": px, "HEIGHT": px, "FORMAT": "image/png", "TRANSPARENT": "TRUE"})


def mapy(lat, lon, m=150):
    return {
        "kataster_C": mapa_url(WMS_C, "5,10", lat, lon, m),
        "kataster_E": mapa_url(WMS_E, "0,2", lat, lon, m),
        "hm3_1920_34": mapa_url(WMS_HM3, "1", lat, lon, m),
        "ortofoto_dnes": mapa_url(WMS_ORTO, "1", lat, lon, m),
    }


def uloz_mapy(lat, lon, priecinok, m=150):
    os.makedirs(priecinok, exist_ok=True)
    ulozene = []
    for meno, url in mapy(lat, lon, m).items():
        telo, typ = _get(url.split("?")[0], dict(urllib.parse.parse_qsl(url.split("?", 1)[1], keep_blank_values=True)), prijmi_json=False)
        if not typ.startswith("image/") or telo[:4] != b"\x89PNG":
            raise Chyba(f"{meno}: služba nevrátila PNG ({typ}). Neopakuj to hneď.")
        cesta = os.path.join(priecinok, f"{meno}_{lat:.5f}_{lon:.5f}.png")
        with open(cesta, "wb") as f:
            f.write(telo)
        ulozene.append(cesta)
    return ulozene


# ---------- výpis ----------

def vypis_parcely(ps):
    if not ps:
        print("  (v bode nie je žiadna parcela – posuň bod na stred budovy)")
    for p in ps:
        print(f"  register {p['register']}: parcela {p['parcela']}, k. ú. {p['ku']} ({p['ku_kod']}), "
              + (f"LV {p['lv']}, " if "lv" in p else "")
              + f"{p['vymera_m2']} m²" + (f", {p['druh']}" if p.get("druh") else "")
              + (f" – {p['vyuzitie']}" if p.get("vyuzitie") else ""))


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__)
    ako_json = "--json" in argv
    argv = [a for a in argv if a != "--json"]
    prikaz, args = argv[0], argv[1:]

    def volba(meno, pred=None):
        if meno in args:
            i = args.index(meno)
            hodnota = args[i + 1] if i + 1 < len(args) else None
            del args[i:i + 2]
            return hodnota
        return pred

    try:
        if prikaz == "adresa" and args:
            body = geokoduj(" ".join(args))
            if not body:
                sys.exit("Adresu OpenStreetMap nepozná. Skús „Ulica číslo, Obec“, alebo nájdi bod v mapovom klientovi "
                         "ZBGIS a spusti: kataster_sk.py bod LAT LON")
            b = body[0]
            ps = parcely(b["lat"], b["lon"])
            if ako_json:
                print(json.dumps({"adresa": b, "dalsie": body[1:], "parcely": ps, "mapy": mapy(b["lat"], b["lon"])},
                                 ensure_ascii=False, indent=1))
                return
            print(f"{b['nazov']}\n  poloha {b['lat']:.6f}, {b['lon']:.6f}")
            print(f"  súpisné číslo: {b['supisne'] or '? (OSM ho nemá – over v ZBGIS)'}; orientačné: {b['orientacne'] or '-'}")
            vypis_parcely(ps)
            print("Ďalej: LV a parcelu otvor na katasterportal.sk (mená vlastníkov len do lokálnych poznámok);\n"
                  "       parcelu hľadaj v pozemkovej knihe a na mape 1850-tych rokov (reference/dom-sk.md).")
        elif prikaz == "bod" and len(args) >= 2:
            lat, lon = float(args[0]), float(args[1])
            ps = parcely(lat, lon)
            if ako_json:
                print(json.dumps(ps, ensure_ascii=False, indent=1))
            else:
                vypis_parcely(ps)
        elif prikaz == "firmy" and len(args) >= 2:
            aj_osoby = "--aj-osoby" in args
            args = [a for a in args if a != "--aj-osoby"]
            fs, skryte = firmy(args[0], args[1], args[2] if len(args) > 2 else None, aj_osoby)
            if ako_json:
                print(json.dumps({"firmy": fs, "skryte_fyzicke_osoby": skryte}, ensure_ascii=False, indent=1))
                return
            for f in fs:
                adr = "; ".join(f"č. {a['cislo']}" + (f" (súp. {a['supisne']})" if a['supisne'] else "")
                                + f" {a['od'] or '?'}–{a['do'] or ''}" for a in f["adresy"])
                print(f"- {f['nazov']} (IČO {f['ico']}, {f['register']}; vznik {f['vznik'] or '?'}"
                      + (f", zánik {f['zanik']}" if f['zanik'] else "") + f")\n    {adr}")
                if len(f["nazvy"]) > 1:
                    print("    predtým: " + " → ".join(f["nazvy"][:-1]))
            print(f"{len(fs)} záznamov" + (f"; {skryte} živnostníkov/SHR skrytých (fyzické osoby)" if skryte else "")
                  + ". Zdroj: RPO ŠÚ SR, CC BY 4.0. API vracia najviac ~40 výsledkov na ulicu.")
        elif prikaz == "supisne" and len(args) >= 2:
            body = supisne(args[0], args[1])
            vysl = [dict(b, parcely=[{k: v for k, v in p.items() if k != "lv"} for p in parcely(b["lat"], b["lon"])])
                    for b in body[:5]]
            for v in vysl:
                v["stoji_budova"] = stoji_budova(v["parcely"])
            if ako_json:
                print(json.dumps(vysl, ensure_ascii=False, indent=1))
                return
            if len(body) > 1:
                print(f"{len(body)} budov s číslom {args[1]}: súpisné čísla sú jedinečné len v katastrálnom území alebo "
                      "časti obce – vyber podľa k. ú. a polohy" + (f" (ukazujem prvých {len(vysl)})" if len(body) > len(vysl) else "") + ".")
            if not vysl:
                print(f"Súpisné číslo {args[1]} v obci {args[0]} OpenStreetMap nepozná. Dom mohol zaniknúť alebo byť "
                      "prečíslovaný – over v mapovom klientovi ZBGIS (vrstva Kataster) a na starej mape (dom-sk.md §4a).")
            for v in vysl:
                print(f"súp. č. {v['supisne']}" + (f"/{v['orientacne']}" if v['orientacne'] else "")
                      + f", {v['ulica'] or ''} {v['obec']} – poloha {v['lat']:.6f}, {v['lon']:.6f} ({v['zdroj']})")
                vypis_parcely(v["parcely"])
                print("  budova na parcele dnes: " + {True: "áno", False: "nie", None: "nevieme"}[v["stoji_budova"]])
            print("Len budova a parcela – vlastníkov nástroj nevracia. Číslo je dnešné: staré súpisné číslo mohlo byť "
                  "prečíslované, preto porovnaj aj starú mapu (mapa LAT LON).")
        elif prikaz == "odkazy" and args:
            hu, de = volba("--hu"), volba("--de")
            lat, lon = (float(args[1]), float(args[2])) if len(args) >= 3 else (None, None)
            for popis, url in odkazy(args[0], hu, de, lat, lon):
                print(f"- {popis}\n  {url}")
            print("Na Hungaricane hľadaj aj maďarský a nemecký názov obce; snímky čítaj pomaly (≥ 10 s na snímku). "
                  "Zverejnenie skenov MNL potrebuje povolenie archívu – na súkromný rodinný web daj aspoň riadok o zdroji.")
        elif prikaz == "ortofoto" and len(args) >= 2:
            priecinok = volba("--uloz")
            m = float(volba("--m", 250))
            lat, lon = float(args[0]), float(args[1])
            url = mapa_url(WMS_ORTO, "1", lat, lon, m)
            if priecinok:
                os.makedirs(priecinok, exist_ok=True)
                telo, typ = _get(url.split("?")[0], dict(urllib.parse.parse_qsl(url.split("?", 1)[1], keep_blank_values=True)),
                                 prijmi_json=False)
                if not typ.startswith("image/") or telo[:4] != b"\x89PNG":
                    raise Chyba(f"ortofoto: služba nevrátila PNG ({typ}). Neopakuj to hneď.")
                cesta = os.path.join(priecinok, f"ortofoto_dnes_{lat:.5f}_{lon:.5f}.png")
                with open(cesta, "wb") as f:
                    f.write(telo)
                print(cesta)
            else:
                print(f"ortofoto_dnes: {url}")
            print("Zdroj: ÚGKK SR / GKÚ, ZBGIS ortofotomapa, CC BY 4.0.\n"
                  f"Historická ortofotomapa 1949 (len prezeranie, licencia GEODIS – nesťahovať, nedávať na web): "
                  f"{HOFM_PREHLIADAC} – nájdi bod {lat:.5f}, {lon:.5f}.")
        elif prikaz == "mapa" and len(args) >= 2:
            priecinok = volba("--uloz")
            m = float(volba("--m", 250))
            lat, lon = float(args[0]), float(args[1])
            if priecinok:
                for c in uloz_mapy(lat, lon, priecinok, m):
                    print(c)
                print("Zdroj: ÚGKK SR (kataster, 3. vojenské mapovanie, ortofotomapa), CC BY 4.0 – uveď na webe.")
            else:
                for k, v in mapy(lat, lon, m).items():
                    print(f"{k}: {v}")
        else:
            sys.exit(__doc__)
    except Chyba as e:
        sys.exit(f"Chyba: {e}")


if __name__ == "__main__":
    main(sys.argv[1:])
