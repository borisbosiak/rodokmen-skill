#!/usr/bin/env python3
"""Domy, ve kterých žili předci: data/domy.py → stránky domů na rodinném webu.

Použití (z kořene projektu):
  python3 -I tools/domy.py prehled               domy, držitelé, obyvatelé a mapy v data/domy.py
  python3 -I tools/domy.py kontrola              chyby v data/domy.py (osoby, zápisy, roky, chybějící mapy)
  python3 -I tools/domy.py mapy KLÍČ [--m 250]   jen Slovensko: stáhne výřez dnešního katastru a 3. vojenského
                                                 mapování kolem domu (tools/kataster_sk.py) do mapy/ a vypíše
                                                 řádky `mapy=[…]` pro data/domy.py

Web stránky domů staví tools/export_web.py (npm run data) – tento modul jen načítá a kontroluje data/domy.py
a skládá z něj časovou osu. Formát data/domy.py je popsaný v template/data/domy.py.

Datový model (držitelé, obyvatelé, čísla domu v čase, časová osa, porovnání map) je převzatý a upravený
ze skillu dejiny-domu (github.com/vzoha/dejiny-domu-skill, licence MIT).
"""
import os, re, shutil, sys

if sys.argv[1:2] in (["-h"], ["--help"]):
    sys.exit(__doc__.strip())
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
MAPY = os.path.join(ROOT, "mapy")
STAVY = {"doc": "doloženo pramenem", "lit": "z literatury", "prob": "pravděpodobné", "prob-low": "málo jisté",
         "fam": "údaj od rodiny",
         "mh": "jen z cizího rodokmenu", "unk": "neznámé"}
POLE_DOMU = {"nazev", "adresa", "obec", "druh", "st", "popis", "lat", "lon", "parcela", "cisla", "udalosti",
             "drzitele", "obyvatele", "mapy", "note", "r", "poradi", "existencia"}
# Stojí dům dodnes? (reference/dom-sk.md §4a) – stav a jeho popis na webu
EXISTENCIA = {"stoji": "stojí dodnes", "asi_stoji": "pravděpodobně stojí", "nahradeny": "na jeho místě stojí jiná stavba",
              "zaniknuty": "zanikl", "nezname": "nevíme"}
OBRAZKY = (".png", ".jpg", ".jpeg", ".webp")


class Chyba(Exception):
    pass


def nacti(cesta=None):
    """Vrátí slovník D z data/domy.py (prázdný, když soubor není)."""
    cesta = cesta or os.path.join(ROOT, "data", "domy.py")
    if not os.path.exists(cesta):
        return {}
    ns = {}
    try:
        exec(open(cesta, encoding="utf-8-sig").read(), ns)
    except SyntaxError as e:
        raise Chyba(f"data/domy.py, řádek {e.lineno}: {e.msg}")
    D = ns.get("D", {})
    if not isinstance(D, dict):
        raise Chyba("data/domy.py: D musí být slovník {klíč: dict(…)}")
    return D


def rok(text):
    """První čtyřmístný rok v textu („asi 1850“, „1. 11. 1784“, „1920–34“) nebo None."""
    m = re.search(r"\b(1[0-9]\d\d|20\d\d)\b", str(text or ""))
    return int(m.group(1)) if m else None


def razeni(text):
    """Číslo pro řazení: rok·10000 + měsíc·100 + den („12. 5. 1811“, „5/1811“, „1811“); bez roku na konec."""
    t = str(text or "")
    r = rok(t)
    if r is None:
        return 99999999
    zbytek = re.findall(r"\d+", t.replace(str(r), "", 1))
    d, m = (zbytek[0], zbytek[1]) if len(zbytek) >= 2 and int(zbytek[1]) <= 12 else (0, zbytek[0] if zbytek and int(zbytek[0]) <= 12 else 0)
    return r * 10000 + int(m) * 100 + int(d)


def _seznam(h, pole):
    v = h.get(pole) or []
    return v if isinstance(v, list) else []


def doplnit_jmena(D, P):
    """Držitel nebo obyvatel s k= a bez n= dostane jméno (a roky života) z data/osoby.py. Vrací nový slovník."""
    out = {}
    for klic, h in D.items():
        if not isinstance(h, dict):
            out[klic] = h
            continue
        h = dict(h)
        for pole in ("drzitele", "obyvatele"):
            if isinstance(h.get(pole), list):
                h[pole] = [dict(e, n=e.get("n") or (P or {}).get(e.get("k"), {}).get("n", ""),
                                **({"y": (P or {}).get(e["k"], {}).get("y", "")} if pole == "obyvatele" and not e.get("y")
                                   and e.get("k") in (P or {}) else {}))
                           if isinstance(e, dict) else e for e in h[pole]]
        out[klic] = h
    return out


def kontrola(D, P=None, zaznamy=None, mapy_dir=MAPY):
    """Seznam problémů v datech domů (prázdný = v pořádku). P = osoby z data/osoby.py, zaznamy = množina klíčů."""
    chyby = []
    D = doplnit_jmena(D, P)
    for klic, h in D.items():
        kde = f"dům {klic}"
        if not isinstance(h, dict):
            chyby.append(f"{kde}: musí být dict(…)")
            continue
        for pole in sorted(set(h) - POLE_DOMU):
            chyby.append(f"{kde}: neznámé pole „{pole}“ (překlep?)")
        if not (h.get("adresa") or h.get("nazev")):
            chyby.append(f"{kde}: chybí adresa i název – na webu by neměl nadpis")
        if h.get("st", "unk") not in STAVY:
            chyby.append(f"{kde}: neznámý stav st=„{h.get('st')}“ (doc/lit/prob/fam/mh/unk)")
        ex = h.get("existencia")
        if ex is not None:
            stav = ex if isinstance(ex, str) else ex.get("stav") if isinstance(ex, dict) else None
            if stav not in EXISTENCIA:
                chyby.append(f"{kde}: existencia – stav „{stav}“ neznám ({'/'.join(EXISTENCIA)})")
            elif stav not in ("nezname",) and not (isinstance(ex, dict) and ex.get("dokaz")):
                chyby.append(f"{kde}: existencia „{stav}“ bez dokladu – doplň dokaz=\"…\" (mapa, katastr, ortofoto)")
            for r in (ex.get("r", []) if isinstance(ex, dict) and zaznamy is not None else []):
                if r not in zaznamy:
                    chyby.append(f"{kde}: existencia cituje zápis „{r}“, který v data/zaznamy.json není")
        if (h.get("lat") is None) != (h.get("lon") is None):
            chyby.append(f"{kde}: lat a lon patří k sobě")
        for pole in ("cisla", "udalosti", "drzitele", "obyvatele", "mapy"):
            if h.get(pole) is not None and not isinstance(h.get(pole), list):
                chyby.append(f"{kde}: {pole} musí být seznam […]")
        for i, c in enumerate(_seznam(h, "cisla")):
            if not (isinstance(c, (tuple, list)) and len(c) == 2):
                chyby.append(f"{kde}: cisla[{i}] má být dvojice („od 1850“, „čp. 112“)")
        for pole, nutne in (("udalosti", ("rok", "text")), ("drzitele", ("n",)), ("obyvatele", ("n",))):   # n i z k=
            for i, e in enumerate(_seznam(h, pole)):
                if not isinstance(e, dict):
                    chyby.append(f"{kde}: {pole}[{i}] musí být dict(…)")
                    continue
                for n in nutne:
                    if not e.get(n):
                        chyby.append(f"{kde}: {pole}[{i}] nemá „{n}“" + (" (ani osobu k= z data/osoby.py)" if n == "n" else ""))
                if e.get("st", "doc") not in STAVY:
                    chyby.append(f"{kde}: {pole}[{i}] neznámý stav st=„{e.get('st')}“")
                if pole != "udalosti" and not any(rok(e.get(x)) for x in ("od", "do", "y")):
                    chyby.append(f"{kde}: {pole}[{i}] ({e.get('n')}) nemá žádný rok (od/do/y) – na časovou osu nepůjde")
                od, do = rok(e.get("od")), rok(e.get("do"))
                if od and do and do < od:
                    chyby.append(f"{kde}: {pole}[{i}] ({e.get('n')}) končí ({do}) dřív, než začíná ({od})")
                k = e.get("k")
                if k is not None and P is not None and k not in P:
                    chyby.append(f"{kde}: {pole}[{i}] odkazuje na osobu k={k}, která v data/osoby.py není")
                for r in e.get("r", []) if zaznamy is not None else []:
                    if r not in zaznamy:
                        chyby.append(f"{kde}: {pole}[{i}] cituje zápis „{r}“, který v data/zaznamy.json není")
        for r in h.get("r", []) if zaznamy is not None else []:
            if r not in zaznamy:
                chyby.append(f"{kde}: cituje zápis „{r}“, který v data/zaznamy.json není")
        for i, m in enumerate(_seznam(h, "mapy")):
            if not isinstance(m, dict) or not m.get("soubor"):
                chyby.append(f"{kde}: mapy[{i}] potřebuje dict(soubor=…, rok=…, nazev=…, zdroj=…)")
                continue
            if not m["soubor"].lower().endswith(OBRAZKY):
                chyby.append(f"{kde}: mapa {m['soubor']} – jen obrázky {', '.join(OBRAZKY)}")
            elif mapy_dir and not os.path.exists(os.path.join(mapy_dir, m["soubor"])):
                chyby.append(f"{kde}: mapa {m['soubor']} chybí ve složce mapy/")
            if not m.get("zdroj"):
                chyby.append(f"{kde}: mapa {m['soubor']} nemá zdroj (na webu musí být řádek o původu a licenci)")
    return chyby


def _osoba(e, slugs):
    k = e.get("k")
    return slugs.get(k) if k is not None and slugs else None


def casova_osa(h, slugs=None, stavy=STAVY):
    """Události domu, držitelé, obyvatelé a změny čísla v jednom seznamu seřazeném podle data."""
    osa = []

    def pridej(kdy, druh, text, e=None, kdo="", detail=""):
        e = e or {}
        osa.append(dict(year=str(kdy), sort=razeni(kdy), kind=druh, text=text, name=kdo, detail=detail,
                        person=_osoba(e, slugs), st=e.get("st", "doc"), status=stavy.get(e.get("st", "doc"), ""),
                        records=list(e.get("r", [])), source=e.get("zdroj", "")))

    for kdy, cislo in _seznam(h, "cisla"):
        if rok(kdy):
            pridej(kdy, "cislo", f"Dům má číslo {cislo}")
    for e in _seznam(h, "udalosti"):
        pridej(e.get("rok", ""), "udalost", e.get("text", ""), e)
    for e in _seznam(h, "drzitele"):
        if rok(e.get("od")):
            pridej(e["od"], "drzitel", "Držitelem domu se stává", e, e["n"], e.get("jak", ""))
    for e in _seznam(h, "obyvatele"):
        kdy = e.get("od") or e.get("y")
        if rok(kdy):
            pridej(e.get("od") or str(rok(e.get("y"))), "obyvatel", "V domě žije", e, e["n"], e.get("role", ""))
    osa.sort(key=lambda x: (x["sort"], ["cislo", "drzitel", "obyvatel", "udalost"].index(x["kind"])))
    return osa


def pruhy(h, slugs=None):
    """Úseky pro graf „kdo dům držel a kdo v něm žil“: od–do v letech. Držitel bez „do“ končí příchodem dalšího;
    poslední otevřený úsek (open=True) sahá na konec osy."""
    radky = []
    drz = [e for e in _seznam(h, "drzitele") if rok(e.get("od")) or rok(e.get("do"))]
    drz.sort(key=lambda e: razeni(e.get("od") or e.get("do")))
    for i, e in enumerate(drz):
        od, do = rok(e.get("od")), rok(e.get("do"))
        dalsi = next((rok(x.get("od")) for x in drz[i + 1:] if rok(x.get("od"))), None)
        radky.append(dict(name=e["n"], person=_osoba(e, slugs), role="držitel", detail=e.get("jak", ""),
                          start=od or do, end=do or dalsi, open=not (do or dalsi), st=e.get("st", "doc")))
    for e in _seznam(h, "obyvatele"):
        zivot = re.findall(r"\b1[0-9]\d\d\b|\b20\d\d\b", str(e.get("y", "")))
        od = rok(e.get("od")) or (int(zivot[0]) if zivot else None)
        do = rok(e.get("do")) or (int(zivot[-1]) if len(zivot) > 1 else None)
        if od or do:
            radky.append(dict(name=e["n"], person=_osoba(e, slugs), role="obyvatel", detail=e.get("role", ""),
                              start=od or do, end=do, open=not do, st=e.get("st", "doc")))
    roky = [x for r in radky for x in (r["start"], r["end"]) if x]
    roky += [rok(e.get("rok")) for e in _seznam(h, "udalosti") if rok(e.get("rok"))]
    if not roky:
        return dict(rows=[], start=None, end=None)
    zacatek, konec = min(roky), max(roky)
    if konec - zacatek < 10:
        konec = zacatek + 10
    for r in radky:
        if r["open"]:
            r["end"] = konec
        r["end"] = max(r["end"], r["start"])
    return dict(rows=radky, start=zacatek, end=konec)


def slug(text):
    import unicodedata
    t = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def pro_web(D, slugs=None, zaznamy=None, stavy=STAVY, P=None):
    """Domy pro web/src/data/site.json (export_web.py). slugs = Kekulé číslo → adresa stránky osoby,
    P = osoby z data/osoby.py (jméno pro záznamy jen s k=)."""
    domy, pouzite = {}, set()
    D = doplnit_jmena(D, P)
    zaznamy = set(zaznamy) if zaznamy is not None else None
    for klic, h in sorted(D.items(), key=lambda kv: (kv[1].get("poradi", 0), str(kv[0]))):
        s = slug(klic) or "dum"
        if s in pouzite:
            s = f"{s}-{len(pouzite)}"
        pouzite.add(s)

        def zap(rs):
            return [r for r in rs if zaznamy is None or r in zaznamy]

        drz = [dict(name=e["n"], person=_osoba(e, slugs), since=e.get("od", ""), until=e.get("do", ""),
                    how=e.get("jak", ""), note=e.get("note", ""), st=e.get("st", "doc"),
                    status=stavy.get(e.get("st", "doc"), ""), records=zap(e.get("r", [])))
               for e in _seznam(h, "drzitele")]
        drz.sort(key=lambda e: razeni(e["since"] or e["until"]))
        oby = [dict(name=e["n"], person=_osoba(e, slugs), years=e.get("y", ""), since=e.get("od", ""),
                    until=e.get("do", ""), role=e.get("role", ""), facts=list(e.get("f", [])), note=e.get("note", ""),
                    st=e.get("st", "doc"), status=stavy.get(e.get("st", "doc"), ""), records=zap(e.get("r", [])))
               for e in _seznam(h, "obyvatele")]
        osa = casova_osa(h, slugs, stavy)
        for e in osa:
            e["records"] = zap(e["records"])
        mapy = [dict(file=m["soubor"], year=str(m.get("rok", "")), title=m.get("nazev", ""), source=m.get("zdroj", ""),
                     url=m.get("url", ""), cut=str(m.get("vyrez", "")))
                for m in _seznam(h, "mapy") if isinstance(m, dict) and m.get("soubor")]
        mapy.sort(key=lambda m: razeni(m["year"]) if rok(m["year"]) else 99999999)
        vse = list(dict.fromkeys(zap(h.get("r", [])) + [r for e in drz + oby for r in e["records"]]
                                 + [r for e in osa for r in e["records"]]))
        lide = list(dict.fromkeys(x["person"] for x in drz + oby if x["person"]))
        ex = h.get("existencia")
        ex = {"stav": ex} if isinstance(ex, str) else ex if isinstance(ex, dict) else None
        existence = (dict(state=ex.get("stav"), label=EXISTENCIA.get(ex.get("stav"), ""), evidence=ex.get("dokaz", ""),
                          checked=str(ex.get("datum", "")), records=zap(ex.get("r", [])))
                     if ex and ex.get("stav") in EXISTENCIA else None)
        domy[s] = dict(slug=s, key=str(klic), title=h.get("adresa") or h.get("nazev"), name=h.get("nazev", ""),
                       address=h.get("adresa", ""), village=h.get("obec", ""), kind=h.get("druh", ""),
                       st=h.get("st", "unk"), status=stavy.get(h.get("st", "unk"), ""), desc=h.get("popis", ""),
                       note=h.get("note", ""), lat=h.get("lat"), lon=h.get("lon"), parcel=h.get("parcela", ""),
                       numbers=[dict(when=c[0], num=c[1]) for c in _seznam(h, "cisla")
                                if isinstance(c, (tuple, list)) and len(c) == 2],
                       owners=drz, residents=oby, events=osa, bars=pruhy(h, slugs), maps=mapy, existence=existence,
                       records=list(dict.fromkeys(vse + (existence["records"] if existence else []))), people=lide)
    return domy


def domy_osob(domy):
    """Adresa stránky osoby → domy, se kterými je spojená (pro sekci „Domy“ na stránce osoby)."""
    out = {}
    for d in domy.values():
        for role, seznam in (("držitel", d["owners"]), ("obyvatel", d["residents"])):
            for e in seznam:
                if e["person"]:
                    zaznam = out.setdefault(e["person"], {}).setdefault(d["slug"], dict(house=d["slug"], title=d["title"],
                                                                                        name=d["name"], roles=[]))
                    if role not in zaznam["roles"]:
                        zaznam["roles"].append(role)
    return {k: list(v.values()) for k, v in out.items()}


# ---------- příkazy ----------

def _osoby():
    cesta = os.path.join(ROOT, "data", "osoby.py")
    if not os.path.exists(cesta):
        return None
    ns = {}
    exec(open(cesta, encoding="utf-8-sig").read(), ns)
    return ns.get("P", {})


def _zaznamy():
    import json
    cesta = os.path.join(ROOT, "data", "zaznamy.json")
    if not os.path.exists(cesta):
        return None
    return {z["klic"] for z in json.load(open(cesta, encoding="utf-8-sig"))}


def prikaz_prehled(D):
    if not D:
        print("data/domy.py zatím žádné domy nemá.")
        return
    for klic, h in D.items():
        print(f"{klic}: {h.get('adresa') or h.get('nazev')}" + (f" – {h['nazev']}" if h.get("adresa") and h.get("nazev") else "")
              + (f" ({h['druh']})" if h.get("druh") else ""))
        print(f"   držitelé {len(_seznam(h, 'drzitele'))}, obyvatelé {len(_seznam(h, 'obyvatele'))}, "
              f"události {len(_seznam(h, 'udalosti'))}, mapy {len(_seznam(h, 'mapy'))}, "
              f"dnes: {EXISTENCIA.get((h.get('existencia') or {}).get('stav') if isinstance(h.get('existencia'), dict) else h.get('existencia'), 'neověřeno')}"
              + ("" if h.get("lat") is not None else ", BEZ POLOHY"))


NAZVY_MAP = {
    "hm3_1920_34": ("1920–1934", "3. vojenské mapování (revize 1920–1934)"),
    "kataster_E": ("dnes", "Katastrální mapa, register E (původní parcely)"),
    "kataster_C": ("dnes", "Katastrální mapa, register C (dnešní parcely)"),
    "ortofoto_dnes": ("dnes", "Ortofotomapa (letecký snímek)"),
}


def prikaz_mapy(D, klic, m):
    if klic not in D:
        raise Chyba(f"dům „{klic}“ v data/domy.py není (klíče: {', '.join(map(str, D)) or 'žádné'})")
    h = D[klic]
    if h.get("lat") is None:
        raise Chyba(f"dům {klic} nemá lat/lon – zjisti je: python3 -I tools/kataster_sk.py adresa \"…\"")
    sys.path.insert(0, TOOLS)
    import kataster_sk   # Slovensko (ÚGKK SR); českou katastrální mapu a císařské otisky stáhni ručně (reference/dom-sk.md)
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        ulozene = kataster_sk.uloz_mapy(h["lat"], h["lon"], tmp, m)
        os.makedirs(MAPY, exist_ok=True)
        vyrez = f"{h['lat']:.5f},{h['lon']:.5f},{m}"
        radky = []
        for cesta in ulozene:
            jmeno = os.path.basename(cesta)
            druh = next((n for n in NAZVY_MAP if jmeno.startswith(n)), jmeno.rsplit(".", 1)[0])
            cil = f"{slug(klic)}_{druh}.png"
            shutil.move(cesta, os.path.join(MAPY, cil))
            r, nazev = NAZVY_MAP.get(druh, ("", druh))
            radky.append(f'    dict(soubor="{cil}", rok="{r}", nazev="{nazev}", zdroj="ÚGKK SR, CC BY 4.0", vyrez="{vyrez}"),')
    radky.sort(key=lambda r: ("dnes" in r, r))   # nejstarší první
    print(f"Uloženo do mapy/ ({len(radky)} map, výřez ±{m} m). Do data/domy.py k domu {klic} doplň:\n    mapy=[")
    print("\n".join(radky))
    print("    ],")


def main(argv):
    if not argv:
        sys.exit(__doc__.strip())
    try:
        D = nacti()
        if argv[0] == "prehled":
            prikaz_prehled(D)
        elif argv[0] == "kontrola":
            chyby = kontrola(D, _osoby(), _zaznamy())
            for c in chyby:
                print("POZOR:", c)
            print(f"{len(D)} domů, {len(chyby)} problémů")
            return 1 if chyby else 0
        elif argv[0] == "mapy" and len(argv) >= 2:
            m = int(argv[argv.index("--m") + 1]) if "--m" in argv else 250
            prikaz_mapy(D, argv[1], m)
        else:
            sys.exit(__doc__.strip())
    except Chyba as e:
        print("CHYBA:", e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
