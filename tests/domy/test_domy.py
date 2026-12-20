"""Testy tools/domy.py a stránek domů v exportu webu (data/domy.py → site.json).

Z kořene repozitáře:
  python3 -I tests/domy/test_domy.py
Nic nestahuje. Data jsou vymyšlená: ukázková rodina Novákových (novy_projekt.py --ukazka) a „Obec A“.
"""
import importlib.util, json, os, subprocess, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILL = os.path.join(REPO, "skills", "rodokmen")
TOOLS = os.path.join(SKILL, "tools")
spec = importlib.util.spec_from_file_location("domy", os.path.join(TOOLS, "domy.py"))
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)

vysledky = []


def ok(nazev, podminka, detail=""):
    vysledky.append(bool(podminka))
    print(("OK   " if podminka else "CHYBA"), nazev, "" if podminka else detail)


# ---------- roky a řazení ----------
ok("rok: první čtyřčíslí", d.rok("asi 1850") == 1850 and d.rok("12. 5. 1811") == 1811 and d.rok("1920–34") == 1920)
ok("rok: bez roku None", d.rok("dnes") is None and d.rok("") is None and d.rok(None) is None)
ok("řazení: den a měsíc", d.razeni("12. 5. 1811") > d.razeni("1. 5. 1811") > d.razeni("1811"))
ok("řazení: bez roku na konec", d.razeni("dnes") > d.razeni("2020"))

# ---------- kontrola ----------
P = {16: {"n": "Milan Novák"}, 17: {"n": "Ema Malá"}}
DOBRY = {"obec-a-120": dict(
    adresa="Hlavná 120, Obec A", obec="Obec A", st="doc", lat=48.1, lon=18.2,
    cisla=[("1784", "č. 45"), ("od 1850", "súp. č. 120")],
    drzitele=[dict(n="Milan Novák", k=16, od="1786", do="1822", jak="kúpa", st="doc", r=["zap_1"]),
              dict(n="Ivan Novák", od="1822", st="prob")],
    obyvatele=[dict(n="Ema Malá", k=17, y="1764–1830", role="manželka", st="doc")],
    udalosti=[dict(rok="1828", text="Súpis: 6 osôb.", st="doc")],
)}
ok("kontrola: dobrý dům bez chyb", d.kontrola(DOBRY, P, {"zap_1"}, mapy_dir=None) == [],
   d.kontrola(DOBRY, P, {"zap_1"}, mapy_dir=None))
SPATNY = {"x": dict(
    st="xyz", lat=48.1, cislo="12",
    drzitele=[dict(n="A", k=99, od="1850", do="1840", r=["nic"]), dict(n="B")],
    mapy=[dict(soubor="chybi.png"), dict(soubor="mapa.pdf", zdroj="z")],
)}
ch = "\n".join(d.kontrola(SPATNY, P, {"zap_1"}, mapy_dir=tempfile.mkdtemp()))
for co, hledej in (("neznámé pole", "neznámé pole „cislo“"), ("bez adresy", "chybí adresa i název"),
                   ("stav", "neznámý stav st=„xyz“"), ("lat bez lon", "lat a lon patří k sobě"),
                   ("neznámá osoba", "k=99"), ("konec před začátkem", "končí (1840) dřív"),
                   ("neznámý zápis", "„nic“"), ("bez roku", "(B) nemá žádný rok"),
                   ("chybí soubor mapy", "chybi.png chybí"), ("mapa bez zdroje", "chybi.png nemá zdroj"),
                   ("jen obrázky", "mapa.pdf – jen obrázky")):
    ok(f"kontrola hlásí: {co}", hledej in ch, ch)

# ---------- časová osa a pruhy ----------
slugs = {16: "milan-novak-1760", 17: "ema-mala-1764"}
osa = d.casova_osa(DOBRY["obec-a-120"], slugs)
ok("osa: seřazená podle roku", [e["year"] for e in osa] == ["1764", "1784", "1786", "1822", "1828", "od 1850"], [e["year"] for e in osa])
ok("osa: držitel s odkazem na osobu", any(e["kind"] == "drzitel" and e["person"] == "milan-novak-1760" and e["detail"] == "kúpa" for e in osa))
ok("osa: obyvatel bez od podle roku narození", osa[0]["kind"] == "obyvatel" and osa[0]["name"] == "Ema Malá")
ok("osa: změna čísla domu", [e["text"] for e in osa if e["kind"] == "cislo"] == ["Dům má číslo č. 45", "Dům má číslo súp. č. 120"])
p = d.pruhy(DOBRY["obec-a-120"], slugs)
rows = {r["name"]: r for r in p["rows"]}
ok("pruhy: rozsah osy", p["start"] == 1764 and p["end"] == 1830, p)
ok("pruhy: držitel do", rows["Milan Novák"]["start"] == 1786 and rows["Milan Novák"]["end"] == 1822)
ok("pruhy: poslední držitel otevřený až na konec osy", rows["Ivan Novák"]["open"] and rows["Ivan Novák"]["end"] == 1830)
ok("pruhy: obyvatel podle let života", rows["Ema Malá"]["start"] == 1764 and rows["Ema Malá"]["end"] == 1830)
ok("pruhy: bez let prázdné", d.pruhy({"drzitele": [dict(n="X")]}) == dict(rows=[], start=None, end=None))

# ---------- jméno z osoby.py ----------
JEN_K = {"d": dict(adresa="x", drzitele=[dict(k=16, od="1800")], obyvatele=[dict(k=17, od="1800")])}
PY = {16: {"n": "Milan Novák", "y": "1760–1822"}, 17: {"n": "Ema Malá", "y": "1764–1830"}}
ok("k= bez n=: kontrola bez chyb", d.kontrola(JEN_K, PY, set(), mapy_dir=None) == [], d.kontrola(JEN_K, PY, set(), mapy_dir=None))
ok("k= neznámé a bez n=: chyba", any("nemá „n“" in c for c in d.kontrola({"d": dict(adresa="x", drzitele=[dict(k=5, od="1800")])}, PY, set(), None)))
w = d.pro_web(JEN_K, slugs, set(), P=PY)["d"]
ok("k= bez n=: jméno z osoby.py", w["owners"][0]["name"] == "Milan Novák" and w["residents"][0]["name"] == "Ema Malá")
ok("k= bez n=: roky života obyvatele z osoby.py", w["residents"][0]["years"] == "1764–1830" and w["bars"]["end"] == 1830, w["bars"])

# ---------- pro_web ----------
web = d.pro_web(DOBRY, slugs, {"zap_1"})
h = web["obec-a-120"]
ok("pro_web: adresa stránky", list(web) == ["obec-a-120"] and h["title"] == "Hlavná 120, Obec A")
ok("pro_web: zápisy domu", h["records"] == ["zap_1"], h["records"])
ok("pro_web: předci domu", h["people"] == ["milan-novak-1760", "ema-mala-1764"], h["people"])
ok("pro_web: domy osob", d.domy_osob(web)["milan-novak-1760"][0]["roles"] == ["držitel"])
web2 = d.pro_web(DOBRY, slugs, set())
ok("pro_web: neznámé zápisy vynechá", web2["obec-a-120"]["records"] == [] and web2["obec-a-120"]["owners"][0]["records"] == [])

# ---------- stojí dům dodnes? ----------
EX = {"d": dict(adresa="Obec A č. 45", existencia=dict(stav="stoji", dokaz="Obrys na mapě 1920–34 = dnešní budova.",
                                                       datum="2026-12", r=["zap_1"]))}
ok("existencia: dobrá bez chyb", d.kontrola(EX, {}, {"zap_1"}, mapy_dir=None) == [], d.kontrola(EX, {}, {"zap_1"}, None))
for co, ex, hledej in (("neznámý stav", dict(stav="mozno"), "neznám"), ("bez dokladu", dict(stav="zaniknuty"), "bez dokladu"),
                       ("neznámý zápis", dict(stav="stoji", dokaz="x", r=["nic"]), "„nic“")):
    ch = "\n".join(d.kontrola({"d": dict(adresa="x", existencia=ex)}, {}, {"zap_1"}, None))
    ok(f"existencia: kontrola hlásí {co}", hledej in ch, ch)
ok("existencia: „nezname“ bez dokladu je v pořádku", d.kontrola({"d": dict(adresa="x", existencia="nezname")}, {}, set(), None) == [])
w = d.pro_web(EX, {}, {"zap_1"})["d"]
ok("existencia: na web stav, popis, doklad, datum", w["existence"] == dict(state="stoji", label="stojí dodnes",
   evidence="Obrys na mapě 1920–34 = dnešní budova.", checked="2026-12", records=["zap_1"]), w["existence"])
ok("existencia: zápis i mezi zápisy domu", "zap_1" in w["records"])
ok("existencia: bez pole None", d.pro_web({"d": dict(adresa="x")})["d"]["existence"] is None)

# ---------- export ukázkového projektu ----------
tmp = tempfile.mkdtemp(prefix="domy_test_")
projekt = os.path.join(tmp, "projekt")
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "novy_projekt.py"), projekt, "--ukazka", "--bez-hlidace"],
                   capture_output=True, text=True, encoding="utf-8")
ok("ukázkový projekt založen", r.returncode == 0, r.stderr[-500:])
mapy = sorted(f for f in os.listdir(os.path.join(projekt, "mapy")) if not f.startswith("."))
ok("ukázka: mapy zkopírované", mapy == ["holice-112_dnes.png", "holice-112_stara.png"], mapy)
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(projekt, "tools", "domy.py"), "kontrola"],
                   capture_output=True, text=True, encoding="utf-8", cwd=projekt)
ok("ukázka: domy.py kontrola bez chyb", r.returncode == 0 and "0 problémů" in r.stdout, r.stdout + r.stderr)
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(projekt, "tools", "export_web.py")],
                   capture_output=True, text=True, encoding="utf-8", cwd=projekt)
ok("ukázka: export proběhl", r.returncode == 0 and "2 domů" in r.stdout, r.stdout[-500:] + r.stderr[-500:])
ok("ukázka: export bez upozornění k domům", "domy.py" not in r.stdout, r.stdout)
site = json.load(open(os.path.join(projekt, "web", "src", "data", "site.json"), encoding="utf-8"))
kov = site["houses"].get("holice-112", {})
ok("site.json: dva domy", sorted(site["houses"]) == ["holice-112", "holice-41"], list(site["houses"]))
ok("site.json: 7 držitelů kovárny", len(kov.get("owners", [])) == 7)
ok("site.json: mapy se stejným výřezem", [m["cut"] for m in kov.get("maps", [])] == ["ukazka-112", "ukazka-112"])
ok("site.json: osa začíná 1761", kov["events"][0]["year"] == "asi 1761", kov["events"][0])
ok("site.json: osoba ví o domu", site["people"]["jan-novak-1890"].get("houses", [{}])[0].get("house") == "holice-112")
ok("site.json: osoba bez domu má prázdný seznam", site["people"][site["root"]]["houses"] == [])
ok("site.json: zápis ví o domu", any("holice-112" in x.get("houses", []) for x in site["records"]))
ok("site.json: kovárna stojí, statek nahrazen", kov.get("existence", {}).get("state") == "stoji"
   and site["houses"]["holice-41"].get("existence", {}).get("state") == "nahradeny")
ok("web/public/mapy", sorted(os.listdir(os.path.join(projekt, "web", "public", "mapy"))) == ["holice-112_dnes.png", "holice-112_stara.png"])

# projekt bez data/domy.py: web beze změny, žádné domy
os.remove(os.path.join(projekt, "data", "domy.py"))
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(projekt, "tools", "export_web.py")],
                   capture_output=True, text=True, encoding="utf-8", cwd=projekt)
site = json.load(open(os.path.join(projekt, "web", "src", "data", "site.json"), encoding="utf-8"))
ok("bez domy.py: export proběhl, 0 domů", r.returncode == 0 and site["houses"] == {}, r.stderr[-300:])
ok("bez domy.py: staré mapy z webu smazané", os.listdir(os.path.join(projekt, "web", "public", "mapy")) == [])

# chybná syntaxe: srozumitelná chyba, ne traceback
open(os.path.join(projekt, "data", "domy.py"), "w", encoding="utf-8").write("D = {\n  'a': dict(adresa='x',\n")
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(projekt, "tools", "export_web.py")],
                   capture_output=True, text=True, encoding="utf-8", cwd=projekt)
ok("syntaktická chyba: CHYBA s řádkem", r.returncode != 0 and "CHYBA: data/domy.py, řádek" in r.stderr and "Traceback" not in r.stderr, r.stderr[-400:])

print(f"\n{sum(vysledky)}/{len(vysledky)} v pořádku")
sys.exit(0 if all(vysledky) else 1)
