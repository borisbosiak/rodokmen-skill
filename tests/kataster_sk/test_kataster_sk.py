"""Testy tools/kataster_sk.py (dom na Slovensku: adresa, parcely, firmy, mapy).

Z koreňa repozitára:
  python3 -I tests/kataster_sk/test_kataster_sk.py
Nič nesťahuje: odpovede Nominatimu, WMS katastra a RPO sú vpísané v teste, _get() sa nahradí.
Údaje sú vymyslené (Obec A, Novák).
"""
import importlib.util, os, sys, tempfile, urllib.parse

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(REPO, "skills", "rodokmen", "tools")
os.environ.setdefault("SLUSNE_STAV", tempfile.mkdtemp(prefix="kataster_slusne_"))
spec = importlib.util.spec_from_file_location("kataster_sk", os.path.join(TOOLS, "kataster_sk.py"))
k = importlib.util.module_from_spec(spec)
spec.loader.exec_module(k)

vysledky = []


def ok(nazov, podmienka, detail=""):
    vysledky.append(bool(podmienka))
    print(("OK   " if podmienka else "CHYBA"), nazov, "" if podmienka else detail)


NOMINATIM = [{"lat": "48.1000", "lon": "18.2000", "display_name": "Obecný úrad, 120/5, Hlavná, Obec A, Slovensko",
              "address": {"house_number": "120/5", "road": "Hlavná", "village": "Obec A"}, "extratags": {}}]
GFI_C = {"type": "FeatureCollection", "features": [{"properties": {
    "Číslo parcely registra C": "45/2", "Kód katastrálneho územia": "800001", "Názov katastrálneho územia": "Obec A",
    "Výmera SPI v m2": "410", "Názov druhu pozemku": "Zastavaná plocha a nádvorie",
    "Názov spôsobu využívania pozemku": "Pozemok, na ktorom je postavená budova", "Číslo listu vlastníctva": "Null"}}]}
GFI_E = {"type": "FeatureCollection", "features": [{"properties": {
    "Číslo parcely registra E": "112", "Kód katastrálneho územia": "800001", "Názov katastrálneho územia": "Obec A",
    "Výmera SPI v m2": "900", "Číslo listu vlastníctva": "33"}}]}


def adresa_(street, num, reg=None, od="1995-01-01", do=None):
    return {"street": street, "buildingNumber": num, "regNumber": reg or 0, "validFrom": od, "validTo": do}


RPO = {"results": [
    {"fullNames": [{"value": "Družstvo A"}, {"value": "Poľnohospodárske družstvo A"}],
     "identifiers": [{"value": "11111111"}], "establishment": "1975-01-01",
     "sourceRegister": {"value": {"value": "Obchodný register"}},
     "addresses": [adresa_("Hlavná", "120/5", od="1975-01-01", do="1999-12-31"), adresa_("Iná", "7")]},
    {"fullNames": [{"value": "Spolok B"}], "identifiers": [{"value": "22222222"}], "establishment": "2001-05-05",
     "sourceRegister": {"value": {"value": "Register občianskych združení"}},
     "addresses": [adresa_("Hlavná", "121", od="2001-05-05")]},
    {"fullNames": [{"value": "Milan Novák"}], "identifiers": [{"value": "33333333"}], "establishment": "2010-01-01",
     "sourceRegister": {"value": {"value": "Živnostenský register"}},
     "addresses": [adresa_("Hlavná", "120/5", od="2010-01-01")]},
]}

volania = []


def fake_get(url, params, prijmi_json=True):
    volania.append((url, dict(params)))
    if url == k.NOMINATIM:
        return NOMINATIM
    if url == k.WMS_C:
        return GFI_C
    if url == k.WMS_E:
        return GFI_E
    if url == k.RPO:
        return RPO
    raise AssertionError(url)


k._get = fake_get

# --- pomocné funkcie ---
ok("rozdel_adresu s čiarkou", k.rozdel_adresu("Hlavná 120, Obec A") == ("Hlavná 120", "Obec A"))
ok("rozdel_adresu bez čiarky", k.rozdel_adresu("Obec A") == (None, "Obec A"))
ok("presun_cislo dá číslo dopredu", k.presun_cislo("Školská 4") == "4 Školská")
ok("presun_cislo s lomkou", k.presun_cislo("Hlavná 120/5") == "120/5 Hlavná")
ok("cisla súpisné/orientačné", k.cisla("120/5") == ("120", "5"))
ok("cisla samotné číslo je orientačné (nejasné)", k.cisla("7") == (None, "7"))
ok("_hodnota Null -> None", k._hodnota("Null") is None and k._hodnota("12") == "12")

# --- adresa ---
b = k.geokoduj("Hlavná 120/5, Obec A")[0]
ok("geokoduj vráti súpisné číslo", b["supisne"] == "120" and b["orientacne"] == "5", b)
p = volania[-1][1]
ok("Nominatim dostane štruktúrovaný dopyt", p.get("street") == "120/5 Hlavná" and p.get("city") == "Obec A"
   and p.get("countrycodes") == "sk", p)

# --- parcely ---
ps = k.parcely(48.1, 18.2)
ok("parcely C aj E", [x["register"] for x in ps] == ["C", "E"], ps)
ok("parcela C číslo a k. ú.", ps[0]["parcela"] == "45/2" and ps[0]["ku_kod"] == "800001")
ok("LV Null sa zmení na None", ps[0]["lv"] is None and ps[1]["lv"] == "33")
bbox = [v for u, v in volania if u == k.WMS_C][-1]["BBOX"].split(",")
ok("BBOX v poradí lat,lon (WMS 1.3.0)", float(bbox[0]) < 48.1 < float(bbox[2]) and float(bbox[1]) < 18.2 < float(bbox[3]))

# --- firmy ---
fs, skryte = k.firmy("Obec A", "Hlavná", "120")
ok("firmy filtrujú číslo domu", [f["nazov"] for f in fs] == ["Poľnohospodárske družstvo A"], fs)
ok("živnostníci skrytí", skryte == 1)
ok("adresy len na danej ulici", all(a["cislo"] == "120/5" for a in fs[0]["adresy"]))
ok("staré názvy zostanú", fs[0]["nazvy"][0] == "Družstvo A")
fs2, skryte2 = k.firmy("Obec A", "Hlavná", None, aj_osoby=True)
ok("--aj-osoby ukáže fyzické osoby", skryte2 == 0 and len(fs2) == 3)
ok("zoradené podľa najstaršej adresy", fs2[0]["nazov"] == "Poľnohospodárske družstvo A")

# --- mapy ---
m = k.mapy(48.1, 18.2, 200)
q = dict(urllib.parse.parse_qsl(m["hm3_1920_34"].split("?", 1)[1], keep_blank_values=True))
ok("mapy: štyri výrezy vrátane dnešnej ortofotomapy", set(m) == {"kataster_C", "kataster_E", "hm3_1920_34", "ortofoto_dnes"})
qo = dict(urllib.parse.parse_qsl(m["ortofoto_dnes"].split("?", 1)[1], keep_blank_values=True))
ok("ortofoto: ten istý výrez ako stará mapa", qo["BBOX"] == q["BBOX"] and m["ortofoto_dnes"].startswith(k.WMS_ORTO))

# --- súpisné číslo (existuje dom?) ---
OVERPASS = {"elements": [
    {"type": "way", "id": 1, "center": {"lat": 48.1001, "lon": 18.2002},
     "tags": {"addr:conscriptionnumber": "45", "addr:street": "Hlavná", "addr:streetnumber": "3", "building": "house"}},
    {"type": "node", "id": 2, "lat": 48.1100, "lon": 18.2100, "tags": {"addr:housenumber": "45/9", "addr:place": "Obec A"}},
]}
NOMI_45 = [{"lat": "48.1003", "lon": "18.2004", "osm_type": "way", "osm_id": 7, "type": "house",
            "address": {"house_number": "45", "village": "Obec A"}, "extratags": {}},
           {"lat": "48.2", "lon": "18.3", "osm_type": "way", "osm_id": 8, "type": "house",
            "address": {"house_number": "145", "village": "Obec A"}, "extratags": {}}]
rezim = {"overpass": "ok"}


def fake_get2(url, params, prijmi_json=True):
    volania.append((url, dict(params)))
    if url == k.OVERPASS:
        if rezim["overpass"] == "502":
            raise k.urllib.error.HTTPError(url, 502, "Bad Gateway", {}, None)
        return OVERPASS if rezim["overpass"] == "ok" else {"elements": []}
    if url == k.NOMINATIM:
        return NOMI_45
    return fake_get(url, params, prijmi_json)


k._get = fake_get2
sb = k.supisne("Obec A", "45")
ok("supisne: Overpass – dve budovy", len(sb) == 2 and sb[0]["supisne"] == "45" and sb[0]["orientacne"] == "3", sb)
ok("supisne: 45/9 v housenumber = súpisné 45", sb[1]["supisne"] == "45" and sb[1]["orientacne"] == "9", sb)
dq = [v for u, v in volania if u == k.OVERPASS][-1]["data"]
ok("supisne: dopyt na obec a číslo", '"name"="Obec A"' in dq and '"addr:conscriptionnumber"="45"' in dq, dq)
rezim["overpass"] = "502"
sb = k.supisne("Obec A", "45")
ok("supisne: pri 502 Nominatim, len presné číslo (nie 145)", [x["zdroj"] for x in sb] == ["OSM way/7 (Nominatim)"], sb)
rezim["overpass"] = "prazdne"
ok("supisne: prázdny Overpass -> Nominatim", len(k.supisne("Obec A", "45")) == 1)
try:
    k.supisne("Obec A", '45"]; out;')
    ok("supisne: zlé číslo odmietne", False)
except k.Chyba:
    ok("supisne: zlé číslo odmietne", True)
rezim["overpass"] = "ok"
k.supisne('Obec "A"', "45")
ok("supisne: úvodzovky z názvu obce preč", '"name"="Obec A"' in [v for u, v in volania if u == k.OVERPASS][-1]["data"])

# --- stojí budova? ---
ok("stoji_budova: zastavaná plocha s budovou", k.stoji_budova(ps) is True)
ok("stoji_budova: záhrada nie", k.stoji_budova([{"register": "C", "druh": "Záhrada", "vyuzitie": "Pozemok, ktorý je súčasťou záhrady"}]) is False)
ok("stoji_budova: bez registra C nevieme", k.stoji_budova([{"register": "E"}]) is None)
ok("GetMap má prázdne STYLES (WMS ho vyžaduje)", "STYLES" in q and q["STYLES"] == "")
lat0, _, lat1, _ = map(float, q["BBOX"].split(","))
ok("výrez ±200 m", abs((lat1 - lat0) * 111320 - 400) < 5, q["BBOX"])

# --- odkazy (nič nesťahuje) ---
volania.clear()
od = k.odkazy("Obec A", hu="A falu", de="A-Dorf", lat=48.1, lon=18.2)
urls = [u for _, u in od]
ok("odkazy: nič nesťahujú", volania == [])
ok("odkazy: Hungaricana pod tromi menami × tri hľadania", sum(u.startswith(k.HUNGARICANA) for u in urls) == 9, urls)
ok("odkazy: pozemková kniha pod maďarským menom", any("A+falu+katasteri+telekk%C3%B6nyve" in u for u in urls), urls)
ok("odkazy: Street View a ZBGIS v bode", any("map_action=pano" in u and "48.100000%2C18.200000" in u for u in urls)
   and any(u.startswith(k.ZBGIS_MAPA) and "48.100000,18.200000" in u for u in urls), urls)
ok("odkazy: bez bodu len Hungaricana", all(u.startswith(k.HUNGARICANA) for _, u in k.odkazy("Obec A")))

print(f"\n{sum(vysledky)}/{len(vysledky)} v poriadku")
sys.exit(0 if all(vysledky) else 1)
