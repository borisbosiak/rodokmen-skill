#!/usr/bin/env python3
"""Rodinná kniha k tisku (PDF A4, kroužková vazba) z dat rodokmenu – reference/kniha.md.

Použití (z kořene projektu):
  python3 -I tools/kniha.py init                        založí kniha/varianty.json a kniha/texty/
  python3 -I tools/kniha.py <varianta> [<varianta> …]   kniha → kniha/vystup/kniha_<varianta>.pdf
  python3 -I tools/kniha.py vse                         všechny varianty
Volby:
  --bez-pdf   jen HTML (kniha/vystup/<varianta>/kniha.html) – rychlá kontrola bez Chromu
  --jazyk cs|sk   přebije jazyk z kniha/varianty.json

Kniha = všichni předkové osoby `ego` (Kekulého číslo) z data/osoby.py. Ručně psané texty jsou v kniha/texty/
(úvod, rody, příběhy, životopisy); co chybí, generátor poskládá z dat sám. PDF tiskne Google Chrome (headless)
v několika průchodech, aby seděla čísla stran v obsahu a v odkazech „(s. N)“ a kapitoly začínaly vpravo.
Potřeba: Google Chrome nebo Chromium, poppler (pdftotext, pdfinfo), ImageMagick (magick) na zmenšení obrázků.
Claude Code na macOS: Chrome v sandboxu nenastartuje – krok s PDF spusť mimo sandbox.
"""
import datetime, html, json, math, os, re, shutil, subprocess, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jistota  # noqa: E402  – stav, rok narození a osoby vícekrát podle reference/certainty.md
KN = os.path.join(ROOT, "kniha")
TEXTY = os.path.join(KN, "texty")
VYSTUP = os.path.join(KN, "vystup")

CHROME = next((c for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                           "/Applications/Chromium.app/Contents/MacOS/Chromium",
                           "C:/Program Files/Google/Chrome/Application/chrome.exe",
                           "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
                           "google-chrome", "chromium", "chromium-browser")
               if os.path.exists(c) or shutil.which(c)), None)
MAGICK = shutil.which("magick") or shutil.which("convert")
E = html.escape

ST_ZNAK = {"doc": "✓", "prob": "≈", "plow": "?", "fam": "◆", "mh": "?", "unk": "·"}
FARBY = ["#7a3b2e", "#2f5d50", "#9a6b1f", "#3d4f7a", "#6b4a7a", "#4f6b2f", "#a0522d", "#2e6b7a",
         "#8a3d5c", "#5c5c3d", "#3d6b5c", "#7a5c3d", "#5c3d7a", "#3d7a3d", "#7a3d3d", "#3d5c7a"]

# ───────────────────────── texty rozhraní (cs / sk) ─────────────────────────
T = {
 "cs": dict(
  druh={"N": "Křest", "O": "Sňatek", "Z": "Úmrtí", "I": "Rejstřík", "S": "Sčítání", "J": "Jiný záznam", "D": "Dokument"},
  zaznam="Záznam",
  st={"doc": "doloženo", "prob": "pravděpodobně", "plow": "málo jisté", "fam": "podle rodiny",
      "mh": "z cizího rodokmenu", "unk": "neznámé"},
  legenda={"doc": "údaj jsme přečetli přímo v zápisu v matrice nebo v úředním dokladu.",
           "prob": "vše sedí (jméno, místo, věk, rodiče, kmotři), ale přímý doklad spojení chybí.",
           "plow": "jen jedna z možností; uvádíme ji, aby bylo vidět, kam stopa vede.",
           "fam": "podle rodinných dokladů a vzpomínek."},
  k_uvod="Jak číst tuto knihu", k_rody="Odkud pocházíme", k_mapa="Kde žili", k_pribehy="Příběhy",
  k_predkove="Předkové", k_prilohy="Přílohy", obsah="Obsah",
  p_zoznam="Seznam předků", p_pramene="Prameny", p_obrazky="Zdroje obrázků",
  obalka_pre="Předkové {genitiv}",
  titul_cisla="{n} předků · {doc} doloženo přímo zápisem · {g} pokolení nazpět",
  titul_tiraz="Sestaveno z farních matrik, sčítání lidu, urbářů a rodinných dokumentů.",
  jen_rodina="Jen pro rodinu – kniha obsahuje údaje o žijících příbuzných.",
  zadna="Sestaveno z rodokmenu rodiny.", zadna2="Jen pro rodinu.",
  uvod_vychozi=("Tato kniha vypráví o předcích {genitiv} – o {pocet} lidech, jejichž jména se podařilo najít ve farních "
                "matrikách, sčítáních lidu a rodinných dokladech.\n\nNe všechno je stejně jisté. Tehdejší matriky neznaly "
                "rodná čísla, lidé měli stejná jména a farář se ve věku často spletl o celé roky. Proto má každý údaj "
                "značku, jak moc mu můžeme věřit:"),
  vejar="Vějíř předků {genitiv} do 6. pokolení. Zelené políčko = doloženo zápisem, béžové = pravděpodobné, "
        "světlé = málo jisté, prázdné = zatím neznáme.",
  rod_nazov="{p} a příbuzné rody", rod_vetev="Větev {x}. Obce: {o}.", nezname="neznámé",
  linia="Linie po meči", najstarsi="Nejstarší, které známe", dolozeni="doložení:",
  starsi="pravděpodobně ještě starší:", obce="Obce:", hlbsie="Hlubší minulost – jen pravděpodobně",
  mapa_lead="Obce, ve kterých jsme předky našli v matrikách. Barva podle toho, ke kterému prarodiči větev patří; "
            "čím větší kroužek, tím víc předků v obci.",
  mapa_po="{vztah} – {meno}",
  mapa_pop="Podklad: řeky a hranice Natural Earth (volné dílo); polohy obcí OpenStreetMap.",
  mapa_pop_bez="Polohy obcí: OpenStreetMap.",
  mapa_detail="Zblízka: {m} a okolí", stare_mapy="Na starých mapách",
  stare_mapy_lead="Výřezy ze starých map – tak vypadal kraj, ve kterém předkové žili.",
  pribehy_lead="Co se z matrik a dokladů dá vyčíst o životě předků – a co se tehdy dělo kolem nich. "
               "Kde není jistota, píšeme „pravděpodobně“.",
  dejiny="Co se tehdy dělo",
  predkove_lead="Každý předek, kterého jsme našli – pokolení po pokolení. U každého jsou zápisy, ze kterých o něm víme: "
                "výřez z matriky, datum, místo a co zápis říká. Číslo v kroužku je číslo v knize: otec osoby s číslem "
                "<i>n</i> má číslo 2<i>n</i>, matka 2<i>n</i>+1.",
  gen={1: "Rodiče", 2: "Prarodiče", 3: "Praprarodiče", 4: "Prapraprarodiče"}, gen_n="{g}. pokolení",
  gen_pod="{n} předků, narozeni zhruba {a}–{b}",
  dvakrat="v rodokmenu dvakrát", vickrat="v rodokmenu {n}×", jeho="jeho", jej="její", syn="syn", dcera="dcera",
  zije="Žijící osoba – v knize uvádíme jen jméno a rok narození.", narozeni="narození: ",
  k_dnes="Rodina dnes", k_muj="Můj příběh",
  muj_uvod="Tyto stránky jsou pro vás. Zapište, co si pamatujete – jednou to budou číst ti, kdo přijdou po vás.",
  muj_otazky=("Kde a kdy jsem se narodil(a) a kde jsem vyrůstal(a)", "Na koho z rodiny nejraději vzpomínám",
              "Co mi vyprávěli prarodiče", "Co bych chtěl(a), aby o mně věděla vnoučata"),
  snimek="snímek", dalsie="Další zápisy:", pri="u", zapisy="Zápisy:", side="Sourozenci a blízcí",
  tab=("č.", "jméno", "roky", "pok.", "s."), pocet_z=("zápis", "zápisy", "zápisů"),
  pramene_text="Matriky a soupisy, ze kterých pocházejí zápisy v této knize.",
  obrazky_text="Výřezy zápisů: snímky matrik z digitálních archivů; mapa obcí: Natural Earth a OpenStreetMap.",
  obr="obr.", s="s.", podle_rodiny="(podle rodiny)",
  vztah=dict(o="otec", m="matka", o2="dědeček", m2="babička", pre="pra", o_n="předek v {g}. pokolení",
             m_n="předkyně v {g}. pokolení"),
 ),
 "sk": dict(
  druh={"N": "Krst", "O": "Sobáš", "Z": "Úmrtie", "I": "Register", "S": "Sčítanie", "J": "Iný záznam", "D": "Dokument"},
  zaznam="Záznam",
  st={"doc": "doložené", "prob": "pravdepodobne", "plow": "málo isté", "fam": "podľa rodiny",
      "mh": "z cudzieho rodokmeňa", "unk": "neznáme"},
  legenda={"doc": "údaj sme prečítali priamo v zápise v matrike alebo v úradnom doklade.",
           "prob": "všetko sedí (meno, miesto, vek, rodičia, krstní), ale priamy doklad spojenia chýba.",
           "plow": "len jedna z možností; uvádzame ju, aby bolo vidno, kam stopa vedie.",
           "fam": "podľa rodinných dokladov a spomienok."},
  k_uvod="Ako čítať túto knihu", k_rody="Odkiaľ pochádzame", k_mapa="Kde žili", k_pribehy="Príbehy",
  k_predkove="Predkovia", k_prilohy="Prílohy", obsah="Obsah",
  p_zoznam="Zoznam predkov", p_pramene="Pramene", p_obrazky="Zdroje obrázkov",
  obalka_pre="Predkovia {genitiv}",
  titul_cisla="{n} predkov · {doc} doložených priamo zo zápisu · {g} pokolení dozadu",
  titul_tiraz="Zostavené z farských matrík, sčítaní ľudu, urbárov a rodinných dokumentov.",
  jen_rodina="Len pre rodinu – kniha obsahuje údaje o žijúcich príbuzných.",
  zadna="Zostavené z rodokmeňa rodiny.", zadna2="Len pre rodinu.",
  uvod_vychozi=("Táto kniha rozpráva o predkoch {genitiv} – o {pocet} ľuďoch, ktorých mená sa podarilo nájsť vo "
                "farských matrikách, sčítaniach ľudu a rodinných dokladoch.\n\nNie všetko je rovnako isté. Vtedajšie "
                "matriky nepoznali rodné čísla, ľudia mali rovnaké mená a farár sa pri veku často mýlil o celé roky. "
                "Preto má každý údaj značku, ako veľmi mu môžeme veriť:"),
  vejar="Vejár predkov {genitiv} do 6. pokolenia. Zelené políčko = doložené zápisom, béžové = pravdepodobné, "
        "svetlé = málo isté, prázdne = zatiaľ nepoznáme.",
  rod_nazov="{p} a príbuzné rody", rod_vetev="Vetva {x}. Obce: {o}.", nezname="neznáme",
  linia="Línia po meči", najstarsi="Najstarší, ktorých poznáme", dolozeni="doložení:",
  starsi="pravdepodobne ešte starší:", obce="Obce:", hlbsie="Hlbšia minulosť – len pravdepodobne",
  mapa_lead="Obce, v ktorých sme predkov našli v matrikách. Farba podľa toho, ku ktorému starému rodičovi vetva "
            "patrí; čím väčší krúžok, tým viac predkov v obci.",
  mapa_po="{vztah} – {meno}",
  mapa_pop="Podklad: rieky a hranice Natural Earth (voľné dielo); polohy obcí OpenStreetMap.",
  mapa_pop_bez="Polohy obcí: OpenStreetMap.",
  mapa_detail="Zblízka: {m} a okolie", stare_mapy="Na starých mapách",
  stare_mapy_lead="Výrezy zo starých máp – tak vyzeral kraj, v ktorom predkovia žili.",
  pribehy_lead="Čo sa z matrík a dokladov dá vyčítať o živote predkov – a čo sa vtedy dialo okolo nich. "
               "Kde nie je istota, píšeme „pravdepodobne“.",
  dejiny="Čo sa vtedy dialo",
  predkove_lead="Každý predok, ktorého sme našli – pokolenie po pokolení. Pri každom sú zápisy, z ktorých o ňom vieme: "
                "výrez z matriky, dátum, miesto a čo zápis hovorí. Číslo v krúžku je číslo v knihe: otec osoby s číslom "
                "<i>n</i> má číslo 2<i>n</i>, matka 2<i>n</i>+1.",
  gen={1: "Rodičia", 2: "Starí rodičia", 3: "Prastarí rodičia", 4: "Praprastarí rodičia"}, gen_n="{g}. pokolenie",
  gen_pod="{n} predkov, narodení zhruba {a}–{b}",
  dvakrat="v rodokmeni dvakrát", vickrat="v rodokmeni {n}×", jeho="jeho", jej="jej", syn="syn", dcera="dcéra",
  zije="Žijúca osoba – v knihe uvádzame len meno a rok narodenia.", narozeni="narodenie: ",
  k_dnes="Rodina dnes", k_muj="Môj príbeh",
  muj_uvod="Tieto strany sú pre vás. Zapíšte, čo si pamätáte – raz to budú čítať tí, čo prídu po vás.",
  muj_otazky=("Kde a kedy som sa narodil(a) a kde som vyrastal(a)", "Na koho z rodiny najradšej spomínam",
              "Čo mi rozprávali starí rodičia", "Čo by som chcel(a), aby o mne vedeli vnúčatá"),
  snimek="snímka", dalsie="Ďalšie zápisy:", pri="pri", zapisy="Zápisy:", side="Súrodenci a blízki",
  tab=("č.", "meno", "roky", "pok.", "s."), pocet_z=("zápis", "zápisy", "zápisov"),
  pramene_text="Matriky a súpisy, z ktorých pochádzajú zápisy v tejto knihe.",
  obrazky_text="Výrezy zápisov: snímky matrík z digitálnych archívov; mapa obcí: Natural Earth a OpenStreetMap.",
  obr="obr.", s="s.", podle_rodiny="(podľa rodiny)",
  vztah=dict(o="otec", m="matka", o2="starý otec", m2="stará matka", pre="pra", o_n="predok v {g}. pokolení",
             m_n="predkyňa v {g}. pokolení"),
 ),
}

# Poznání jazyka dat (překlad faktů jen tehdy, když se jazyk knihy liší od jazyka dat).
DETEKUJ = {
 "cs": re.compile(r"[ěřůĚŘŮ]|\b(narozen|pokřt|křest|sňat|zemřel|podle|jen|také|bydliště|dcera|nebo|čteno|snímk|"
                  r"rodiče|kmotř|zápis o|pohřb|svatb)", re.I),
 "sk": re.compile(r"[äôĺľŕÄÔĹĽŔ]|\b(narodil|pokrsten|krst|sobáš|zomrel|podľa|len|tiež|bydlisko|dcéra|alebo|čítané|"
                  r"snímk|rodičia|krstn|zápis o|pochov)", re.I),
}
# Drobné náhrady v cílovém jazyce (zkratky, které překlad nechytí).
DROBNE = {"cs": {"Index FS": "Index FamilySearch", "index FS": "index FamilySearch", "FS indexu": "indexu FamilySearch"},
          "sk": {"před": "pred", "tištěný": "tlačený", "formulář": "formulár", "ř.-k.": "r.-k.",
                 "Index FS": "Index FamilySearch", "index FS": "index FamilySearch", "FS indexe": "indexe FamilySearch"}}
CHYBAJUCE = {}


# ───────────────────────── konfigurace a data ─────────────────────────
def jload(p, default):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def nacitaj_konfig():
    p = os.path.join(KN, "varianty.json")
    if not os.path.exists(p):
        sys.exit("Chybí kniha/varianty.json – založ ho: python3 -I tools/kniha.py init")
    k = json.load(open(p, encoding="utf-8"))
    k.setdefault("jazyk", "cs")
    k.setdefault("jazyk_dat", "cs")
    k.setdefault("uroven_rodu", 5)
    k.setdefault("informatori", [])
    try:   # výchozí volba pro žijící = volba projektu v data/web.json (SKILL.md pravidlo 7), jinak "jmeno"
        web = json.load(open(os.path.join(ROOT, "data", "web.json"), encoding="utf-8-sig"))
    except (OSError, ValueError):
        web = {}
    k.setdefault("zijici", web.get("zijici") if web.get("zijici") in ("jmeno", "udaje") else "jmeno")
    # žijící v knize: "jmeno" (jen jméno a rok) nebo "udaje" (fakta bez adres a telefonů)
    return k


def nacitaj(konf):
    ns = {}
    exec(open(os.path.join(ROOT, "data", "osoby.py"), encoding="utf-8").read(), ns)
    j = lambda n, dflt: jload(os.path.join(ROOT, "data", n), dflt)
    d = dict(P=ns["P"], SIDE=ns.get("SIDE", []), LINES=ns.get("LINES", {}), SAME=ns.get("SAME", {}),
             HYPOTEZY=ns.get("HYPOTEZY", []), ISSUES=ns.get("ISSUES", []),
             Z={z["klic"]: z for z in j("zaznamy.json", [])}, SVAZKY=j("svazky.json", {}),
             ZVYR=j("zvyrazneni.json", {}), DOK=j("dokumenty.json", []), MISTA=j("mista.json", {}))
    d["BIO"] = {}
    if os.path.isdir(TEXTY):
        for f in sorted(os.listdir(TEXTY)):
            if f.startswith("zivotopisy") and f.endswith(".json"):
                d["BIO"].update({int(k): v for k, v in jload(os.path.join(TEXTY, f), {}).items() if not k.startswith("_")})
    d["MAPA"] = jload(os.path.join(TEXTY, "mapa.json"), {})
    for k, v in jload(os.path.join(TEXTY, "mista_doplnek.json"), {}).items():
        if k.startswith("_"):
            continue
        if k in d["MISTA"] and "re_doplnek" in v:
            d["MISTA"][k] = dict(d["MISTA"][k], re=f'(?:{d["MISTA"][k]["re"]})|(?:{v["re_doplnek"]})')
        elif k not in d["MISTA"]:
            d["MISTA"][k] = v
    d["GEO"] = jload(os.path.join(KN, "geo.json"), {})
    d["KONF"] = konf
    return d


def v_strome(n, koren):
    while n > koren:
        n //= 2
    return n == koren


def gen(n):
    return n.bit_length() - 1


def stav(p):
    """Stav podle reference/certainty.md (tools/jistota.py); „plow“ je jen vnitřní klíč knihy pro prob-low."""
    s = jistota.stav(p)
    return "plow" if s == "prob-low" else s


def zije(p):
    """Žijící: poznámka „Žijící/Žijúci“, nebo bez úmrtí a narozen v posledních 100 letech (jako export_web.py)."""
    if re.search(r"Žij[íú]c", p.get("note", "") + " " + p.get("y", "")):
        return True
    y = p.get("y", "")
    if "–" in y or "-" in y.strip("* ") or any("†" in f for f in p.get("f", [])):
        return False
    m = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", y)
    return bool(m) and int(m.group(1)) > datetime.date.today().year - 100


ADRESA = re.compile(r"(?:\+?\d(?:[ /-]?\d){8,})|(?:\b(?:ul\.|ulice|ulica|nám\.|námestie|náměstí|tel\.|telefon)\s*[^,;)]*)",
                    re.I)


def bez_adresy(t):
    """Fakta žijících: pryč s ulicí, číslem domu a telefonem (obec a rok zůstanou)."""
    t = ADRESA.sub("", t)
    return re.sub(r"\s*,\s*(?=[,;)]|$)|\(\s*\)", "", t).strip(" ,;")


# ───────────────────────── jazyk a čištění žargonu ─────────────────────────
class Jazyk:
    def __init__(self, jazyk, jazyk_dat, informatori):
        if jazyk not in T:
            sys.exit(f"Neznámý jazyk knihy: {jazyk} (umím: {', '.join(T)})")
        self.j, self.jd, self.t = jazyk, jazyk_dat, T[jazyk]
        self.preklady = jload(os.path.join(KN, f"preklady_{jazyk}.json"), {}) if jazyk != jazyk_dat else {}
        self.detekuj = DETEKUJ.get(jazyk_dat)
        # kmen jména, aby sedělo skloňování (Jana → Jan: „podle Jany“, „od Jany“)
        jm = "|".join(re.escape(x[:-1] if len(x) > 3 and x[-1] in "aeiouyáéíóúýě" else x) for x in informatori)
        # Výzkumný žargon z faktů a shrnutí zápisů pryč: deník, snímky, pomocníci, teorie, FS index, odkazy na č. osob.
        self.cisti_re = [
            (re.compile(r"\s*\((?:[^()]*?(?:deník|denník|snímk|update|pomocník|helper|N\d{2,}|FS |index|teori|teóri|"
                        r"ověřen|overen|ledger|log \d)[^()]*)\)", re.I), ""),
            (re.compile(r",?\s*(?:čteno|čítané|ověřeno|overené) ze? snímk[yu](?:\s*\d+)?\b"), ""),
            (re.compile(r"\s*(?:Deník|Denník|Log) \d+[^.;]*[.;]?"), ""),
            (re.compile(r"\s*(?:Pomocník|Helper) [^.]*?(?:přečetl|prečítal|četl|čítal|čte|read)[^.]*\."), ""),
            (re.compile(r"\s*\((?:viz |pozri |=\s*)?č\. \d+[^()]*\)"), ""),
            (re.compile(r"\s*(?:Čteno|Čítané|Ověřeno|Overené) ze? snímk[yu](?:\s*\d+)?\.?"), ""),
            (re.compile(r"\s*\((?:[^()]*\([^()]*\))*[^()]*(?:FS |FamilySearch|film)[^()]*(?:\([^()]*\)[^()]*)*\)"), ""),
        ]
        if jm:   # „(Jana 2025)“, „(podle Jany)“ – kdo z rodiny co řekl → „(podle rodiny)“
            self.cisti_re[:0] = [
                (re.compile(rf"\s*\((?:{jm})[^()]*\d{{4}}[^()]*\)"), " " + self.t["podle_rodiny"]),
                (re.compile(rf"\s*\((?:podle|podľa|od) (?:{jm})\w*[^()]*\)"), " " + self.t["podle_rodiny"]),
            ]

    def drobne(self, t):
        for a, b in DROBNE.get(self.j, {}).items():
            t = t.replace(a, b)
        return t

    def preloz(self, text):
        """Text v jazyce knihy: když se liší od jazyka dat, vezme překlad z kniha/preklady_<jazyk>.json."""
        if not text or self.j == self.jd or not (self.detekuj and self.detekuj.search(text)):
            return text
        t = self.preklady.get(text)
        if t:
            return t
        CHYBAJUCE.setdefault(self.j, {})[text] = ""
        return text

    def cisti(self, t):
        for r, z in self.cisti_re:
            t = r.sub(z, t)
        return self.drobne(re.sub(r"\s{2,}", " ", t).strip())


# ───────────────────────── model knihy ─────────────────────────
class Kniha:
    def __init__(self, vid, d, jazyk):
        self.vid, self.d, self.L = vid, d, jazyk
        self.t = jazyk.t
        self.v = d["KONF"]["varianty"][vid]
        self.ego = self.v["ego"]
        P = d["P"]
        alias = d["SAME"]
        self.osoby = sorted(n for n in P if n != self.ego and v_strome(n, self.ego) and n not in alias)
        # předek dvakrát: alias ve stromu, kanonické číslo mimo → přidej kanonické
        for a, c in alias.items():
            if v_strome(a, self.ego) and c not in self.osoby and c in P:
                self.osoby.append(c)
        self.osoby.sort()
        if not self.osoby:
            sys.exit(f"{vid}: osoba č. {self.ego} nemá v data/osoby.py žádné předky")
        self.mnoz = set(self.osoby)
        # kolikrát stojí předek v tomto stromu (kanonické číslo + aliasy pod výchozí osobou knihy)
        # všetky cesty od ego (aj nad aliasom potomka bez zapísaných rodičov) – jistota.pocty_v_strome
        pocty = jistota.pocty_v_strome(P, alias, self.ego)
        self.dvakrat = {c: n for c in self.osoby if (n := pocty.get(c, 0)) > 1}
        self.g0 = gen(self.ego)
        self.strany = {}      # kotva → číslo strany
        self.obrazky = []     # (soubor, popis) – do seznamu zdrojů
        self.pouzite_dok = set()
        self.zijici = self.v.get("zijici") or d["KONF"].get("zijici", "jmeno")

    def skryt(self, p):
        """Žijící, o kterém kniha uvádí jen jméno a rok (nastavení "zijici": "jmeno")."""
        return zije(p) and self.zijici != "udaje"

    def rel_gen(self, n):
        return gen(n) - self.g0

    def vztah(self, n):
        g, muz, v = self.rel_gen(n), n % 2 == 0, self.t["vztah"]
        if g == 1:
            return v["o"] if muz else v["m"]
        if g <= 5:
            return v["pre"] * (g - 2) + (v["o2"] if muz else v["m2"])
        return (v["o_n"] if muz else v["m_n"]).format(g=g)

    def plne(self, n):
        p = self.d["P"][n]
        return self.rel_gen(n) <= 4 or stav(p) == "doc" or n in self.d["BIO"] and self.rel_gen(n) <= 6

    def cislo(self, n):
        """Číslo osoby v knize (adresát = 1)."""
        g = self.rel_gen(n)
        return (1 << g) + (n - (self.ego << g))

    def meno(self, n):
        return self.d["P"][n]["n"]

    def roky(self, n):
        p = self.d["P"][n]
        if self.skryt(p) and n != self.ego:   # jen rok narození, jak slibuje text „zije“
            m = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", p.get("y", ""))
            return f"* {m.group(1)}" if m else ""
        return self.L.drobne(p.get("y", ""))

    def fmt(self, text):
        """Dosadí {genitiv}, {pocet} … do ručně psaného textu; neznámé {…} nechá být."""
        hod = dict(self.v, pocet=len(self.osoby))
        return re.sub(r"\{(\w+)\}", lambda m: str(hod.get(m.group(1), m.group(0))), text)


# ───────────────────────── jednoduchý markdown ─────────────────────────
def inline(t, kn):
    t = E(t, quote=False)
    t = re.sub(r"\[\[(\d+)(?:\|([^\]]+))?\]\]", lambda m: odkaz(kn, int(m.group(1)), m.group(2)), t)
    t = re.sub(r"\[([^\]]+)\]\((?:/osoba/[^)]*|https?://[^)]*)\)", r"\1", t)  # odkazy z webu → text
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\w)\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<em>\1</em>", t)
    return t


def odkaz(kn, n, text=None):
    if n in kn.d["SAME"]:
        n = kn.d["SAME"][n]
    if n not in kn.d["P"]:
        return E(text or "?")
    t = text or E(kn.meno(n))
    if n in kn.mnoz:
        return (f'<span class="ref">{t}<span class="sref" data-o="o{n}">&nbsp;({kn.t["s"]}&nbsp;'
                f'{kn.strany.get("o%d" % n, "000")})</span></span>')
    return t


def md(text, kn):
    out, odst, zoznam = [], [], []

    def flush():
        if odst:
            out.append("<p>" + inline(" ".join(odst), kn) + "</p>")
            odst.clear()
        if zoznam:
            out.append("<ul>" + "".join(f"<li>{inline(x, kn)}</li>" for x in zoznam) + "</ul>")
            zoznam.clear()

    box = None
    for line in text.split("\n"):
        s = line.rstrip()
        if s.startswith(":::"):
            flush()
            if box is None:
                box = s[3:].strip() or "ramik"
                out.append(f'<aside class="box {E(box.split()[0])}">')
                if len(box.split(None, 1)) > 1:
                    out.append(f"<h4>{inline(box.split(None, 1)[1], kn)}</h4>")
            else:
                out.append("</aside>")
                box = None
            continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", s)
        if m:
            flush()
            out.append(obrazok(kn, m.group(2), m.group(1)))
            continue
        if not s:
            flush()
        elif s.startswith("### "):
            flush(); out.append(f"<h4>{inline(s[4:], kn)}</h4>")
        elif s.startswith("## "):
            flush(); out.append(f"<h3>{inline(s[3:], kn)}</h3>")
        elif re.match(r"^[-•] ", s):
            if odst:
                flush()
            zoznam.append(s[2:])
        elif s.startswith("> "):
            flush(); out.append(f'<blockquote>{inline(s[2:], kn)}</blockquote>')
        else:
            if zoznam:
                flush()
            odst.append(s)
    flush()
    return "\n".join(out)


def citaj_text(path):
    """Soubor s hlavičkou `klíč: hodnota`, řádek `---`, potom markdown."""
    raw = open(path, encoding="utf-8").read()
    meta, telo = {}, raw
    if "\n---\n" in raw:
        hlav, telo = raw.split("\n---\n", 1)
        for l in hlav.splitlines():
            if ":" in l:
                k, v = l.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta, telo.strip()


def cisla(s):
    return [int(x) for x in re.findall(r"\d+", s or "")]


# ───────────────────────── obrázky ─────────────────────────
def zdroj_obrazka(meno):
    for adr in (os.path.join("kniha", "obrazky"), "zdroje", "vyrezy", os.path.join("web", "public", "img")):
        for ext in (".jpg", ".jpeg", ".png", ".webp"):
            p = os.path.join(ROOT, adr, meno + ext)
            if os.path.exists(p):
                return p
    p = os.path.join(ROOT, meno)
    return p if os.path.exists(p) else None


def priprav(kn, zdroj, cielovy, crop=None, sirka=2200):
    """Zmenší (a ořízne) obrázek do výstupní složky. crop = (x0, y0, x1, y1) ve zlomcích."""
    ciel = os.path.join(VYSTUP, kn.vid, "img", cielovy)
    if os.path.exists(ciel) and os.path.getmtime(ciel) > os.path.getmtime(zdroj):
        return "img/" + cielovy
    os.makedirs(os.path.dirname(ciel), exist_ok=True)
    if not MAGICK:   # bez ImageMagick: obrázek beze změny (bez ořezu, PDF bude větší)
        shutil.copyfile(zdroj, ciel)
        return "img/" + cielovy
    args = [MAGICK, zdroj, "-auto-orient"]
    if crop:
        ident = [MAGICK, "identify"] if os.path.basename(MAGICK) == "magick" else ["identify"]
        out = subprocess.run(ident + ["-format", "%w %h", zdroj + "[0]"], capture_output=True, text=True).stdout
        w, h = map(int, out.split()[:2])
        x0, y0, x1, y1 = crop
        args += ["-crop", f"{int((x1-x0)*w)}x{int((y1-y0)*h)}+{int(x0*w)}+{int(y0*h)}", "+repage"]
    args += ["-resize", f"{sirka}x{sirka}>", "-quality", "82", "-strip", ciel]
    subprocess.run(args, check=True)
    return "img/" + cielovy


def obrazok(kn, meno, popis="", trieda="foto"):
    src = zdroj_obrazka(meno)
    if not src:
        print("  POZOR: chybí obrázek:", meno)
        return ""
    dok = next((x for x in kn.d["DOK"] if x["img"] == meno), None)
    plny = dok["popis"] if dok else popis
    kratky = popis or re.split(r" – výřez| – výrez| – (?:Zdroj|zdroj)|\. Zdroj:|\. Současn|\. Súčasn|\. Historick"
                               r"|\. Rodinný doklad", plny)[0]
    if (meno, plny) not in kn.obrazky:
        kn.obrazky.append((meno, plny))
    rel = priprav(kn, src, meno + ".jpg")
    return (f'<figure class="{trieda}"><img src="{rel}" alt=""><figcaption>{inline(kratky, kn)}'
            f'<span class="zdroj-c"> [{kn.t["obr"]} {kn.obrazky.index((meno, plny)) + 1}]</span></figcaption></figure>')


# ───────────────────────── strany ─────────────────────────
def kotva(k):
    # Neviditelná značka: pdftotext ji najde a podle ní se dopočítají čísla stran. Nesmí mít overflow:hidden
    # a musí zůstat i ve finálním PDF – bez ní se sazba posune.
    return f'<span class="kotva" id="{k}">QQ{k}QQ</span>'


def obalka(kn):
    v = kn.v
    src = zdroj_obrazka(v["obalka"]) if v.get("obalka") else None
    rel = priprav(kn, src, "obalka.jpg", sirka=2600) if src else ""
    if src:
        kn.obrazky.append((v["obalka"], next((x["popis"] for x in kn.d["DOK"] if x["img"] == v["obalka"]), v["obalka"])))
    return f'''<section class="strana obalka">
  <div class="obalka-img" style="background-image:url('{rel}')"></div>
  <div class="obalka-titul"><div class="orn">✦</div><h1>{E(v.get("nazev", ""))}</h1>
  <p class="pod">{E(v.get("podnazev", ""))}</p><p class="pre">{E(kn.t["obalka_pre"].format(genitiv=v.get("genitiv", "")))}</p></div>
</section>
<section class="strana prazdna"></section>'''


def titulna(kn):
    v, t = kn.v, kn.t
    doc = sum(1 for x in kn.osoby if stav(kn.d["P"][x]) == "doc")
    najst = max(kn.rel_gen(x) for x in kn.osoby)
    return f'''<section class="strana titulna">
  <div class="orn">✦ ✦ ✦</div>
  <h1>{E(v.get("nazev", ""))}</h1><p class="pod">{E(v.get("podnazev", ""))}</p>
  <p class="venovanie">{E(v.get("venovani", ""))}</p>
  <p class="cisla">{E(t["titul_cisla"].format(n=len(kn.osoby), doc=doc, g=najst))}</p>
  <p class="tiraz">{E(kn.d["KONF"].get("tiraz_titul") or t["titul_tiraz"])}<br>{E(t["jen_rodina"])}</p>
</section>'''


def obsah(kn, kapitoly):
    riadky = "".join(f'<li class="u{u}"><span>{E(t)}</span><span class="bod"></span>'
                     f'<span class="cs" data-o="{k}">{kn.strany.get(k, "000")}</span></li>' for k, t, u in kapitoly)
    return f'<section class="kapitola obsah"><h2>{E(kn.t["obsah"])}</h2><ul class="toc">{riadky}</ul></section>'


def uvod(kn):
    t = kn.t
    p = os.path.join(TEXTY, "uvod.md")
    meta, telo = citaj_text(p) if os.path.exists(p) else ({}, t["uvod_vychozi"])
    leg = "".join(f'<li><span class="st {k}">{ST_ZNAK[k]}</span> <b>{t["st"][k]}</b> – {t["legenda"][k]}</li>'
                  for k in ("doc", "prob", "plow", "fam"))
    return (f'<section class="kapitola uvod">{kotva("k-uvod")}<h2>{E(meta.get("nazev") or t["k_uvod"])}</h2>'
            f'{md(kn.fmt(telo), kn)}<ul class="legenda">{leg}</ul>{vejar(kn)}</section>')


def vejar(kn, max_g=6):
    """Půlkruhový vějíř předků (SVG)."""
    W, H = 760, 420
    cx, cy, r0 = W / 2, 400, 52
    dr = [0, 62, 62, 58, 56, 50, 42]
    out = [f'<svg class="vejar" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
    fill = {"doc": "#cfe0c3", "prob": "#efe3c4", "plow": "#f4eee2", "fam": "#e7d3b0", "unk": "#ffffff", "mh": "#f4eee2"}
    out.append(f'<path d="M{cx-r0},{cy} A{r0},{r0} 0 0 1 {cx+r0},{cy} Z" fill="#2f4f45"/>')
    out.append(f'<text x="{cx}" y="{cy-14}" class="v0">{E(kn.v.get("jmeno", kn.meno(kn.ego) if kn.ego in kn.d["P"] else "").split(",")[0])}</text>')
    r = r0
    for g in range(1, max_g + 1):
        r1 = r + dr[g]
        cnt = 1 << g
        for i in range(cnt):
            n = (kn.ego << g) + i
            a0, a1 = math.pi * (1 - i / cnt), math.pi * (1 - (i + 1) / cnt)
            p = kn.d["P"].get(kn.d["SAME"].get(n, n))
            f = fill[stav(p)] if p else "#ffffff"
            pts = lambda rr, a: (cx + rr * math.cos(a), cy - rr * math.sin(a))
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts(r, a0), pts(r1, a0), pts(r1, a1), pts(r, a1)
            out.append(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f} A{r1},{r1} 0 0 1 {x2:.1f},{y2:.1f} '
                       f'L{x3:.1f},{y3:.1f} A{r},{r} 0 0 0 {x0:.1f},{y0:.1f} Z" fill="{f}" stroke="#8b7d62" stroke-width=".6"/>')
            if p:
                am = (a0 + a1) / 2
                rm = (r + r1) / 2
                x, y = pts(rm, am)
                deg = 90 - math.degrees(am)
                meno = p["n"]
                if g <= 2:
                    txt = (f'<tspan x="0" dy="-0.3em">{E(meno.split()[0])}</tspan>'
                           f'<tspan x="0" dy="1.1em">{E(" ".join(meno.split()[1:])[:18])}</tspan>')
                    rot = deg if g == 2 else 0
                else:
                    txt = E(meno if len(meno) < 22 else meno.split()[0][0] + ". " + " ".join(meno.split()[1:])[:20])
                    rot = -math.degrees(am) + (180 if am > math.pi / 2 else 0)
                fs = {1: 11, 2: 9.5, 3: 7.4, 4: 6.2, 5: 4.6, 6: 3.1}[g]
                out.append(f'<text transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})" font-size="{fs}" class="vt">{txt}</text>')
        r = r1
    out.append("</svg>")
    leg = f'<p class="vejar-pop">{E(kn.t["vejar"].format(genitiv=kn.v.get("genitiv", "")))}</p>'
    return '<figure class="vejar-f">' + "".join(out) + leg + "</figure>"


# ── rody (původ) ──
def rody(kn):
    """Větve = předkové na absolutní úrovni `uroven_rodu` (výchozí 5 = Kekulé 32–63) – stejné klíče pro všechny knihy."""
    u = kn.d["KONF"]["uroven_rodu"]
    hl = u if kn.g0 < u else kn.g0 + 1
    korene = [n for n in kn.osoby if gen(n) == hl]
    # větev bez vlastního textu a s méně než 3 osobami se nevypisuje (osoby jsou v části Předkové)
    return [k for k in korene if os.path.exists(os.path.join(TEXTY, "rody", f"{k}.md"))
            or sum(1 for x in kn.osoby if v_strome(x, k)) >= 3]


def muzska_linia(kn, n):
    lin = [n]
    while True:
        o = kn.d["SAME"].get(lin[-1] * 2, lin[-1] * 2)
        if o not in kn.mnoz or o in lin:
            return lin
        lin.append(o)


def najstarsi(kn, koren, st):
    kand = [x for x in kn.osoby if v_strome(x, koren) and stav(kn.d["P"][x]) in st]
    if not kand:
        return []
    g = max(gen(x) for x in kand)
    return [x for x in kand if gen(x) == g]


def miesta(kn, n):
    blob = " ".join(kn.d["P"][n].get("f", []))
    return [m for m, v in kn.d["MISTA"].items() if not m.startswith("_") and v.get("re") and re.search(v["re"], blob)]


def nazov_rodu(kn, k):
    p = os.path.join(TEXTY, "rody", f"{k}.md")
    meta = citaj_text(p)[0] if os.path.exists(p) else {}
    return meta.get("nazev") or kn.t["rod_nazov"].format(p=kn.meno(muzska_linia(kn, k)[-1]).split()[-1])


def kapitola_rody(kn):
    out = [f'<section class="kapitola">{kotva("k-rody")}<h2>{E(kn.t["k_rody"])}</h2>']
    p = os.path.join(TEXTY, "rody", "_uvod.md")
    if os.path.exists(p):
        out.append(md(kn.fmt(citaj_text(p)[1]), kn))
    for k in rody(kn):
        out.append(rod(kn, k))
    out.append("</section>")
    return "\n".join(out)


def rod(kn, k):
    P, t = kn.d["P"], kn.t
    lin = muzska_linia(kn, k)
    path = os.path.join(TEXTY, "rody", f"{k}.md")
    meta, telo = citaj_text(path) if os.path.exists(path) else ({}, "")
    mest = []
    for x in kn.osoby:
        if v_strome(x, k):
            for m in miesta(kn, x):
                if m not in mest:
                    mest.append(m)
    h = [f'<div class="rod">{kotva("r%d" % k)}<h3>{E(nazov_rodu(kn, k))}</h3>']
    if meta.get("podnazev"):
        h.append(f'<p class="rod-pod">{inline(meta["podnazev"], kn)}</p>')
    obr = meta.get("obrazek") or next((x["img"] for x in kn.d["DOK"] if x["img"].startswith("foto_")
                                        and any(o in x.get("osoby", []) for o in lin)), None)
    if obr:
        h.append(obrazok(kn, obr, trieda="foto rod-foto"))
    h.append(md(kn.fmt(telo), kn) if telo else
             f"<p>{t['rod_vetev'].format(x=inline('[[%d]]' % k, kn), o=E(', '.join(mest) or t['nezname']))}</p>")
    riadky = []
    for n in reversed(lin):
        s = stav(P[n])
        riadky.append(f'<li><span class="st {s}">{ST_ZNAK[s]}</span> {odkaz(kn, n)} '
                      f'<span class="roky">{E(kn.roky(n))}</span></li>')
    h.append(f'<div class="rod-stlpce"><div><h4>{E(t["linia"])}</h4><ol class="linia">{"".join(riadky)}</ol></div>')
    doc = najstarsi(kn, k, {"doc"})
    prob = najstarsi(kn, k, {"prob"})
    bx = [f"<div><h4>{E(t['najstarsi'])}</h4>"]
    if doc:
        bx.append(f'<p><span class="st doc">✓</span> {E(t["dolozeni"])} ' + ", ".join(
            f'{odkaz(kn, x)} <span class="roky">{E(kn.roky(x))}</span>' for x in doc[:4]) + "</p>")
    if prob and (not doc or gen(prob[0]) > gen(doc[0])):
        bx.append(f'<p><span class="st prob">≈</span> {E(t["starsi"])} ' + ", ".join(
            f'{odkaz(kn, x)} <span class="roky">{E(kn.roky(x))}</span>' for x in prob[:4]) + "</p>")
    if mest:
        bx.append(f'<p class="obce">{E(t["obce"])} {E(", ".join(mest))}</p>')
    bx.append("</div></div>")
    h += bx
    if meta.get("hlubsi"):
        h.append(f'<aside class="box hlbsie"><h4>{E(t["hlbsie"])}</h4>{md(meta["hlubsi"], kn)}</aside>')
    h.append("</div>")
    return "\n".join(h)


# ── mapa ──
def kapitola_mapa(kn):
    t = kn.t
    vetvy = [n for n in kn.osoby if kn.rel_gen(n) == 2] or [n for n in kn.osoby if kn.rel_gen(n) == 1]
    farba = {v: FARBY[i % len(FARBY)] for i, v in enumerate(vetvy)}
    body = {}
    for n in kn.osoby:
        v = next((x for x in vetvy if v_strome(n, x)), None)
        for m in miesta(kn, n):
            b = body.setdefault(m, {"n": 0, "vetvy": []})
            b["n"] += 1
            if v and v not in b["vetvy"]:
                b["vetvy"].append(v)
    svg = mapa_svg(kn, body, farba)
    if not svg:
        return ""
    detail = zhluk(kn, body)
    leg = "".join(f'<li><span class="bod" style="background:{farba[v]}"></span>'
                  f'{E(t["mapa_po"].format(vztah=kn.vztah(v).capitalize(), meno=kn.meno(v)))}</li>' for v in vetvy)
    out = [f'<section class="kapitola">{kotva("k-mapa")}<h2>{E(t["k_mapa"])}</h2>',
           f'<p class="lead">{E(t["mapa_lead"])}</p>',
           f'<figure class="mapa">{svg}<ul class="mapa-leg">{leg}</ul>'
           f'<figcaption>{E(kn.d["MAPA"].get("popisek") or (t["mapa_pop"] if kn.d["GEO"] else t["mapa_pop_bez"]))}</figcaption></figure>']
    if detail:
        hl = max(detail, key=lambda m: body[m]["n"])
        out.append(f'<h3 class="nova-strana">{E(t["mapa_detail"].format(m=hl))}</h3>'
                   f'<figure class="mapa">{mapa_svg(kn, {m: body[m] for m in detail}, farba, detail=True)}</figure>')
    # staré mapy pro obce v knize: dokumenty.json, img začíná „mapa“
    stare = [x for x in kn.d["DOK"] if x["img"].startswith("mapa") and any(o in kn.mnoz for o in x.get("osoby", []))]
    stare.sort(key=lambda x: x["img"])
    if stare:
        out.append(f'<h3 class="nova-strana">{E(t["stare_mapy"])}</h3>'
                   f'<p class="lead">{E(kn.d["MAPA"].get("stare_mapy_text") or t["stare_mapy_lead"])}</p>')
        out.append('<div class="mrizka2">' + "".join(obrazok(kn, x["img"], trieda="foto mapa-stara") for x in stare[:6]) + "</div>")
    out.append("</section>")
    return "\n".join(out)


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111.32 * math.cos(math.radians(a[1])), (a[1] - b[1]) * 110.57)


def zhluk(kn, body, r=12):
    """Obce nahuštěné na malém území (aspoň 4 do r km) a celá mapa mnohem větší → podrobná mapa."""
    M = kn.d["MISTA"]
    pts = {m: (M[m]["lon"], M[m]["lat"]) for m in body if m in M and "lat" in M[m]}
    if len(pts) < 5:
        return []
    naj = max(pts, key=lambda m: (sum(1 for q in pts.values() if km(pts[m], q) <= r), body[m]["n"]))
    blizko = [m for m in pts if km(pts[naj], pts[m]) <= r * 1.25]
    rozpatie = max(km(a, b) for a in pts.values() for b in pts.values())
    return blizko if len(blizko) >= 4 and rozpatie > 3.5 * r else []


def mapa_svg(kn, body, farba, detail=False):
    M = kn.d["MISTA"]
    pts = {m: (M[m]["lon"], M[m]["lat"]) for m in body if m in M and "lat" in M[m]}
    if not pts:
        return ""
    lons, lats = [p[0] for p in pts.values()], [p[1] for p in pts.values()]
    pad = 0.04 if detail else 0.12
    x0, x1 = min(lons) - pad - (0.03 if detail else 0.1), max(lons) + pad + (0.08 if detail else 0.25)
    y0, y1 = min(lats) - pad, max(lats) + pad
    k = math.cos(math.radians((y0 + y1) / 2))
    sx, sy = (x1 - x0) * k, (y1 - y0)
    A = 1.25 if detail else 0.95   # poměr šířka : výška (skoro celá strana)
    if sx < A * sy:
        dx = (A * sy - sx) / k / 2; x0 -= dx; x1 += dx
    else:
        dy = (sx / A - sy) / 2; y0 -= dy; y1 += dy
    W = 760
    sc = W / ((x1 - x0) * k)
    H = (y1 - y0) * sc

    P = lambda lon, lat: ((lon - x0) * k * sc, (y1 - lat) * sc)
    o = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" class="mapa-svg">',
         f'<rect width="{W:.0f}" height="{H:.0f}" fill="#f6f1e4"/>']
    geo = kn.d["GEO"]
    for seg in geo.get("hranice", []):
        o.append('<polyline points="' + " ".join("%.1f,%.1f" % P(*c) for c in seg) +
                 '" fill="none" stroke="#a89878" stroke-width="1.2" stroke-dasharray="5 3"/>')
    for segs in geo.get("reky", geo.get("rieky", {})).values():
        for seg in segs:
            o.append('<polyline points="' + " ".join("%.1f,%.1f" % P(*c) for c in seg) +
                     '" fill="none" stroke="#8fb3c4" stroke-width="1.6"/>')
    for r in kn.d["MAPA"].get("reky", []):   # popisky řek (volitelné)
        x, y = P(r["lon"], r["lat"])
        if 0 < x < W and 0 < y < H:
            o.append(f'<text x="{x:.0f}" y="{y:.0f}" class="m-rieka">{E(r["jmeno"])}</text>')
    obsadene = []
    for m in kn.d["MAPA"].get("mesta", []):   # orientační města (jen když nejsou mezi obcemi)
        if m["jmeno"] in pts:
            continue
        x, y = P(m["lon"], m["lat"])
        if 10 < x < W - 10 and 10 < y < H - 10:
            o.append(f'<rect x="{x-2.5:.1f}" y="{y-2.5:.1f}" width="5" height="5" fill="#8b7d62"/>'
                     f'<text x="{x+6:.0f}" y="{y+4:.0f}" class="m-mesto">{E(m["jmeno"])}</text>')
            obsadene.append((x - 3, y - 8, x + 8 + 6.2 * len(m["jmeno"]), y + 6))
    for m, (lon, lat) in pts.items():   # nejdřív kroužky, aby je popisky nepřekryly
        x, y = P(lon, lat)
        r = min(4 + 1.8 * math.sqrt(body[m]["n"]), 18 if detail else 12)
        obsadene.append((x - r, y - r, x + r, y + r))
    for m, (lon, lat) in sorted(pts.items(), key=lambda t: -body[t[0]]["n"]):
        x, y = P(lon, lat)
        r = min(4 + 1.8 * math.sqrt(body[m]["n"]), 18 if detail else 12)
        vs = body[m]["vetvy"] or [None]
        for i, v in enumerate(vs):
            a0, a1 = 2 * math.pi * i / len(vs), 2 * math.pi * (i + 1) / len(vs)
            c = farba.get(v, "#555")
            if len(vs) == 1:
                o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}" stroke="#fff" stroke-width="1.2"/>')
            else:
                xa, ya = x + r * math.sin(a0), y - r * math.cos(a0)
                xb, yb = x + r * math.sin(a1), y - r * math.cos(a1)
                o.append(f'<path d="M{x:.1f},{y:.1f} L{xa:.1f},{ya:.1f} A{r:.1f},{r:.1f} 0 {1 if a1-a0>math.pi else 0} 1 '
                         f'{xb:.1f},{yb:.1f} Z" fill="{c}" stroke="#fff" stroke-width="1"/>')
    for m, (lon, lat) in sorted(pts.items(), key=lambda t: -body[t[0]]["n"]):
        x, y = P(lon, lat)
        r = min(4 + 1.8 * math.sqrt(body[m]["n"]), 18 if detail else 12)
        w, hh = 6.6 * len(m), 12
        vlastny = (x - r, y - r, x + r, y + r)
        kandidati = [(r + 3, 4), (-r - 3 - w, 4), (-w / 2, -r - 4), (-w / 2, r + 12), (r + 3, -8), (r + 3, 15),
                     (-r - 3 - w, -8), (-r - 3 - w, 15), (r + 3, -18), (-w / 2, -r - 16), (-w / 2, r + 24)]
        for dx, dy in kandidati:
            bb = (x + dx, y + dy - hh + 2, x + dx + w, y + dy + 2)
            if not any(q != vlastny and not (bb[2] < q[0] or bb[0] > q[2] or bb[3] < q[1] or bb[1] > q[3]) for q in obsadene) \
                    and 0 < bb[0] and bb[2] < W:
                break
        else:
            dx, dy = kandidati[0]
            bb = (x + dx, y + dy - hh + 2, x + dx + w, y + dy + 2)
        obsadene.append(bb)
        o.append(f'<text x="{x+dx:.0f}" y="{y+dy:.0f}" class="m-obec">{E(m)}</text>')
    dk = 2 if detail else 10   # měřítko
    L = dk * sc / 110.57
    o.append(f'<line x1="20" y1="{H-20:.0f}" x2="{20+L:.0f}" y2="{H-20:.0f}" stroke="#555" stroke-width="2"/>'
             f'<text x="20" y="{H-26:.0f}" class="m-mesto">{dk} km</text>')
    o.append("</svg>")
    return "".join(o)


# ── příběhy ──
def kapitola_pribehy(kn):
    adr = os.path.join(TEXTY, "pribehy")
    if not os.path.isdir(adr):
        return None
    out, kap = [], []
    for f in sorted(os.listdir(adr)):
        if not f.endswith(".md"):
            continue
        meta, telo = citaj_text(os.path.join(adr, f))
        ost = cisla(meta.get("osoby"))
        if ost and not any((kn.d["SAME"].get(o, o)) in kn.mnoz for o in ost):
            continue
        k = "p-" + re.sub(r"[^\w-]", "", f[:-3])
        kap.append((k, meta.get("nazev", f)))
        roky = f'<p class="roky-kap">{E(meta["roky"])}</p>' if meta.get("roky") else ""
        dej = (f'<aside class="box dejiny"><h4>{E(kn.t["dejiny"])}</h4>{md(meta["dejiny"].replace(" | ", chr(10)), kn)}</aside>'
               if meta.get("dejiny") else "")
        out.append(f'<article class="pribeh">{kotva(k)}{roky}<h3>{E(meta.get("nazev", f))}</h3>{dej}{md(kn.fmt(telo), kn)}</article>')
    if not out:
        return None
    return (f'<section class="kapitola">{kotva("k-pribehy")}<h2>{E(kn.t["k_pribehy"])}</h2>'
            f'<p class="lead">{E(kn.t["pribehy_lead"])}</p>' + "\n".join(out) + "</section>"), kap


# ── předkové ──
def kapitola_predkovia(kn):
    t = kn.t
    out = [f'<section class="kapitola">{kotva("k-predkovia")}<h2>{E(t["k_predkove"])}</h2>'
           f'<p class="lead">{t["predkove_lead"]}</p>']
    kap, pouzite = [], {}
    for g in range(1, max(kn.rel_gen(n) for n in kn.osoby) + 1):
        ludia = [n for n in kn.osoby if kn.rel_gen(n) == g]
        if not ludia:
            continue
        nz = t["gen"].get(g, t["gen_n"].format(g=g))
        k = f"g{g}"
        kap.append((k, nz))
        out.append(f'<div class="pokolenie">{kotva(k)}<h3 class="gen">{E(nz)}</h3>')
        if g >= 5:
            roky = [int(m) for n in ludia for m in re.findall(r"1[5-9]\d\d", kn.d["P"][n].get("y", ""))]
            if roky:
                out.append(f'<p class="gen-pod">{E(t["gen_pod"].format(n=len(ludia), a=min(roky), b=max(roky)))}</p>')
        kratke = []
        for n in ludia:
            if kn.plne(n):
                if kratke:
                    out.append('<div class="kratke">' + "".join(kratke) + "</div>")
                    kratke = []
                out.append(osoba_plna(kn, n, pouzite))
            else:
                kratke.append(osoba_kratka(kn, n, pouzite))
        if kratke:
            out.append('<div class="kratke">' + "".join(kratke) + "</div>")
        out.append("</div>")
    out.append("</section>")
    return "\n".join(out), kap


def hlavicka_osoby(kn, n):
    p, t = kn.d["P"][n], kn.t
    s = stav(p)
    pocet = kn.dvakrat.get(n, 0)
    dv = (f'<span class="dvakrat">{E(t["dvakrat"] if pocet == 2 else t["vickrat"].format(n=pocet))}</span>'
          if pocet > 1 else "")
    c = n // 2
    det = (f' · {t["jeho"] if n % 2 == 0 else t["jej"]} {t["syn"] if c % 2 == 0 else t["dcera"]} {odkaz(kn, c)}'
           if c in kn.mnoz and c != kn.ego else "")
    return (f'<div class="o-hl">{kotva("o%d" % n)}<span class="cislo">{kn.cislo(n)}</span>'
            f'<h4>{E(p["n"])} <span class="roky">{E(kn.roky(n))}</span></h4>'
            f'<span class="st-stitok {s}">{ST_ZNAK[s]} {t["st"][s]}</span>{dv}</div>'
            f'<p class="vztah">{E(kn.vztah(n))} {E(kn.v.get("genitiv", ""))}{det}</p>')


def fakty(kn, n):
    p = kn.d["P"][n]
    if kn.skryt(p):
        return f'<p class="zije">{E(kn.t["zije"])}</p>'
    fs = [kn.L.cisti(kn.L.preloz(f)) for f in p.get("f", [])]
    if zije(p):   # i s plnými údaji: bez ulic a telefonů
        fs = [bez_adresy(f) for f in fs]
    fs = [re.sub(r"^\* ", kn.t["narozeni"], f) for f in fs if f]
    return "<ul class=\"fakty\">" + "".join(f"<li>{inline(f, kn)}</li>" for f in fs) + "</ul>" if fs else ""


def zaznamy_osoby(kn, n):
    return [r for r in kn.d["P"][n].get("r", []) if r in kn.d["Z"]]


def zaznam_fig(kn, r, maly=False):
    z = kn.d["Z"][r]
    src = os.path.join(ROOT, "vyrezy", r + ".jpg")
    img = ""
    if os.path.exists(src):
        boxes = kn.d["ZVYR"].get(r, {}).get("boxes") or []
        crop = None
        if boxes:   # ořez na zvýrazněný zápis (± 5 % výšky)
            y0 = max(0, min(b[1] for b in boxes) - 0.05)
            y1 = min(1, max(b[3] for b in boxes) + 0.05)
            if y1 - y0 < 0.95:
                crop = (0, y0, 1, y1)
        rel = priprav(kn, src, "z_" + r + ".jpg", crop=crop if MAGICK else None, sirka=1500)
        img = f'<img src="{rel}" alt="">'
    sv = kn.d["SVAZKY"].get(z.get("svazek"), {})
    pram = kn.L.drobne(sv.get("svazek") or sv.get("archiv") or "")
    druh = kn.t["druh"].get(z.get("druh"), kn.t["zaznam"])
    sn = f', {kn.t["snimek"]} {z["snimek"]}' if z.get("snimek") not in (None, "", 0) else ""
    return (f'<figure class="zaznam{" maly" if maly else ""}">{img}<figcaption><b>{E(druh)} · {E(str(z.get("datum", "")))}</b> – '
            f'{inline(kn.L.cisti(kn.L.preloz(z.get("shrnuti", ""))), kn)}<span class="pramen">{E(pram)}{E(sn)}</span>'
            f'</figcaption></figure>')


def osoba_plna(kn, n, pouzite):
    p, t = kn.d["P"][n], kn.t
    h = ['<article class="osoba plna">', hlavicka_osoby(kn, n)]
    if not kn.skryt(p):
        bio = kn.d["BIO"].get(n)
        if bio:
            h.append(f'<p class="bio">{inline(bio, kn)}</p>')
    h.append(fakty(kn, n))
    if not kn.skryt(p):
        zz = zaznamy_osoby(kn, n)
        nove = [r for r in zz if r not in pouzite]
        stare = [r for r in zz if r in pouzite and pouzite[r] != n]
        for i, r in enumerate(nove):
            pouzite[r] = n
            h.append(zaznam_fig(kn, r, maly=i >= 2))
        if stare:
            h.append(f'<p class="dalsie">{E(t["dalsie"])} ' + "; ".join(
                f'{E(t["druh"].get(kn.d["Z"][r].get("druh"), ""))} {E(str(kn.d["Z"][r].get("datum", "")))} – '
                f'{t["pri"]} {odkaz(kn, pouzite[r])}' for r in stare) + "</p>")
        for x in kn.d["DOK"]:   # rodinné doklady (img začíná „dok_“) u první osoby z knihy, které se týkají
            if x["img"].startswith("dok_") and next((o for o in x.get("osoby", []) if o in kn.mnoz), None) == n \
                    and x["img"] not in kn.pouzite_dok:
                kn.pouzite_dok.add(x["img"])
                h.append(obrazok(kn, x["img"], trieda="foto dokument"))
        side = [s for s in kn.d["SIDE"] if s.get("k") == n]
        if side:
            h.append(f'<div class="side"><h5>{E(t["side"])}</h5><ul>' + "".join(
                f'<li><b>{inline(kn.L.cisti(kn.L.preloz(s["n"])), kn)}</b></li>' for s in side[:6]) + "</ul></div>")
    h.append("</article>")
    return "\n".join(h)


def osoba_kratka(kn, n, pouzite):
    p, t = kn.d["P"][n], kn.t
    bio = kn.d["BIO"].get(n)
    h = ['<article class="osoba kratka">', hlavicka_osoby(kn, n)]
    h.append(f'<p class="bio">{inline(bio, kn)}</p>' if bio and not kn.skryt(p) else fakty(kn, n))
    if not kn.skryt(p):
        zz = zaznamy_osoby(kn, n)
        nove = [r for r in zz if r not in pouzite]
        if nove:
            pouzite[nove[0]] = n
            h.append(zaznam_fig(kn, nove[0], maly=True))
            for r in nove[1:]:
                pouzite[r] = n
        if len(zz) > 1:
            h.append(f'<p class="dalsie">{E(t["zapisy"])} ' + "; ".join(
                f'{E(t["druh"].get(kn.d["Z"][r].get("druh"), ""))} {E(str(kn.d["Z"][r].get("datum", "")))}' for r in zz) + "</p>")
    h.append("</article>")
    return "\n".join(h)


# ── závěrečné kapitoly (volitelné) ──
def rodina_dnes_data(kn):
    """kniha/texty/rodina_dnes_<varianta>.json, jinak rodina_dnes.json; None = kapitola se vynechá."""
    for f in (f"rodina_dnes_{kn.vid}.json", "rodina_dnes.json"):
        x = jload(os.path.join(TEXTY, f), None)
        if x:
            return x
    return None


def dnes_uzel(kn, o, hlavni=False):
    if not isinstance(o, dict) or not o.get("n"):
        return ""
    jm = f'<b>{E(o["n"])}</b>' if hlavni else E(o["n"])
    roky = f' <span class="roky">{E(kn.L.drobne(o.get("y", "")))}</span>' if o.get("y") else ""
    par = o.get("partner")
    par = f' <span class="sobas">⚭</span> {E(par["n"])}' + (f' <span class="roky">{E(par.get("y", ""))}</span>' if par.get("y") else "") \
        if isinstance(par, dict) and par.get("n") else ""
    deti = "".join(dnes_uzel(kn, d) for d in o.get("deti", []))
    return f'<li><span class="uzol">{jm}{roky}{par}</span>' + (f"<ul>{deti}</ul>" if deti else "") + "</li>"


def kapitola_dnes(kn):
    x = rodina_dnes_data(kn)
    if not x:
        return None
    veta = f'<p class="dnes-veta">{E(kn.fmt(x["veta"]))}</p>' if x.get("veta") else ""
    strom = dnes_uzel(kn, x.get("ja") or {}, hlavni=True)
    sur = "".join(dnes_uzel(kn, s) for s in x.get("surodenci", []))
    sur = f'<h5>{E(kn.t["side"])}</h5><ul class="dnes">{sur}</ul>' if sur else ""
    return (f'<section class="kapitola">{kotva("k-dnes")}<h2>{E(x.get("nazev") or kn.t["k_dnes"])}</h2>{veta}'
            f'<ul class="dnes">{strom}</ul>{sur}</section>')


def kapitola_muj(kn):
    """Linkované strany na vlastní vzpomínky; varianta "muj_pribeh": true (otázky volitelně "muj_pribeh_otazky")."""
    if not kn.v.get("muj_pribeh"):
        return None
    K, t = kn.d["KONF"], kn.t
    otazky = kn.v.get("muj_pribeh_otazky") or K.get("muj_pribeh_otazky") or t["muj_otazky"]
    strany = "".join(f'<div class="linky-strana"><h4>{E(q)}</h4>' + '<div class="linka"></div>' * 22 + "</div>"
                     for q in otazky)
    return (f'<section class="kapitola muj">{kotva("k-muj")}<h2>{E(t["k_muj"])}</h2>'
            f'<p class="dnes-veta">{E(kn.fmt(K.get("muj_pribeh_uvod") or t["muj_uvod"]))}</p>{strany}</section>')


# ── přílohy ──
def kapitola_prilohy(kn):
    P, t, K = kn.d["P"], kn.t, kn.d["KONF"]
    riadky = []
    for n in kn.osoby:
        s = stav(P[n])
        riadky.append(f'<tr><td class="c">{kn.cislo(n)}</td><td><span class="st {s}">{ST_ZNAK[s]}</span> {E(P[n]["n"])}</td>'
                      f'<td>{E(kn.roky(n))}</td><td class="c">{kn.rel_gen(n)}</td>'
                      f'<td class="c"><span data-o="o{n}" class="cs">{kn.strany.get("o%d" % n, "000")}</span></td></tr>')
    hl = "".join(f"<th>{E(x)}</th>" for x in t["tab"])
    vyvod = (f'<div class="priloha">{kotva("k-zoznam")}<h3>{E(t["p_zoznam"])}</h3><table class="vyvod"><thead><tr>{hl}'
             f'</tr></thead><tbody>{"".join(riadky)}</tbody></table></div>')
    sv = {}
    for n in kn.osoby:
        if kn.skryt(P[n]):
            continue
        for r in zaznamy_osoby(kn, n):
            k = kn.d["Z"][r].get("svazek")
            sv[k] = sv.get(k, 0) + 1
    pr = []
    for k, c in sorted(sv.items(), key=lambda x: -x[1]):
        s = kn.d["SVAZKY"].get(k, {})
        slovo = t["pocet_z"][0 if c == 1 else 1 if c < 5 else 2]
        pr.append(f'<li>{E(kn.L.drobne(s.get("archiv") or str(k)))}{" – " + E(kn.L.drobne(s["svazek"])) if s.get("svazek") else ""} '
                  f'<span class="roky">({c} {slovo})</span></li>')
    pramene = (f'<div class="priloha">{kotva("k-pramene")}<h3>{E(t["p_pramene"])}</h3>'
               f'<p>{E(K.get("pramene_text") or t["pramene_text"])}</p><ul class="pramene">{"".join(pr)}</ul></div>')
    obr = "".join(f'<li><b>[{t["obr"]} {i}]</b> {inline(kn.L.preloz(p), kn)}</li>' for i, (m, p) in enumerate(kn.obrazky, 1))
    zdroje = (f'<div class="priloha">{kotva("k-obrazky")}<h3>{E(t["p_obrazky"])}</h3><ul class="pramene">{obr}'
              f'<li>{E(K.get("obrazky_text") or t["obrazky_text"])}</li></ul></div>')
    return (f'<section class="kapitola prilohy">{kotva("k-prilohy")}<h2>{E(t["k_prilohy"])}</h2>{vyvod}{pramene}{zdroje}</section>',
            [("k-zoznam", t["p_zoznam"]), ("k-pramene", t["p_pramene"]), ("k-obrazky", t["p_obrazky"])])


def zadna(kn):
    return (f'<section class="strana zadna"><div class="orn">✦</div><p>{E(kn.v.get("tiraz") or kn.t["zadna"])}'
            f'<br>{E(kn.t["zadna2"])}</p></section>')


# ───────────────────────── sestavení ─────────────────────────
# Vzhled (A4, zrcadlové okraje pro kroužkovou vazbu). Je tady, protože novy_projekt.py kopíruje jen .py a .sh;
# úpravy pro jeden projekt patří do kniha/styl.css (připojí se za tento styl).
CSS = r"""/* Rodinná kniha (tools/kniha.py) – A4 na výšku, kroužková vazba po delší straně (vnitřní okraj širší). */
@page {
  size: 210mm 297mm;
  margin: 17mm 16mm 19mm 24mm;
  @bottom-right { content: counter(page); font: 9pt "Iowan Old Style", Palatino, serif; color: #6b5d45; }
}
@page :left {
  margin: 17mm 24mm 19mm 16mm;
  @bottom-right { content: none; }
  @bottom-left { content: counter(page); font: 9pt "Iowan Old Style", Palatino, serif; color: #6b5d45; }
}
@page hola { @bottom-left { content: none; } @bottom-right { content: none; } }
@page obalka { margin: 0; @bottom-left { content: none; } @bottom-right { content: none; } }

:root { --zel: #2f4f45; --hrdz: #7a3b2e; --zlat: #9a7b3f; --kr: #f6f1e4; --siv: #6b5d45; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font: 10.4pt/1.45 "Iowan Old Style", Palatino, "Book Antiqua", serif; color: #231f1a;
       hyphens: auto; text-align: justify; orphans: 3; widows: 3; }
h1, h2, h3, h4, h5 { font-weight: normal; text-align: left; hyphens: manual; break-after: avoid; }
h2 { font-size: 26pt; color: var(--zel); margin: 0 0 6mm; letter-spacing: .02em; }
h2::after { content: "✦"; display: block; font-size: 11pt; color: var(--zlat); margin-top: 2mm; }
h3 { font-size: 16pt; color: var(--hrdz); margin: 8mm 0 3mm; }
h4 { font-size: 11.5pt; margin: 4mm 0 1.5mm; color: var(--zel); font-variant: small-caps; letter-spacing: .04em; }
h5 { font-size: 9.5pt; margin: 2mm 0 1mm; color: var(--siv); font-variant: small-caps; letter-spacing: .05em; }
p { margin: 0 0 2.4mm; }
.lead { font-size: 11pt; color: #3d362c; font-style: italic; }
.kotva { position: absolute; font-size: 1px; color: transparent; white-space: nowrap; line-height: 1px; }
.kapitola { break-before: page; position: relative; }
.strana { break-before: page; position: relative; }
.prazdna { page: hola; height: 10mm; }
.nova-strana { break-before: page; }
strong { font-weight: 600; }

/* obálka */
.obalka { page: obalka; height: 297mm; width: 210mm; position: relative; overflow: hidden; break-before: avoid; }
.obalka-img { position: absolute; inset: 0; background-size: cover; background-position: center; filter: sepia(.25) contrast(.95); }
.obalka-titul { position: absolute; left: 22mm; right: 22mm; top: 70mm; background: rgba(250, 246, 236, .94);
  border: .6mm solid var(--zel); outline: .3mm solid var(--zlat); outline-offset: -2.6mm; padding: 14mm 12mm 12mm; text-align: center; }
.obalka-titul h1 { font-size: 34pt; color: var(--zel); margin: 2mm 0 4mm; text-align: center; letter-spacing: .03em; }
.obalka-titul .pod { font-size: 13pt; font-style: italic; text-align: center; color: var(--hrdz); }
.obalka-titul .pre { margin-top: 8mm; text-align: center; font-variant: small-caps; letter-spacing: .12em; color: var(--siv); }
.orn { text-align: center; color: var(--zlat); font-size: 14pt; letter-spacing: .6em; }

.titulna { page: hola; text-align: center; padding-top: 55mm; }
.titulna h1 { font-size: 30pt; color: var(--zel); text-align: center; margin: 6mm 0 3mm; }
.titulna .pod { text-align: center; font-style: italic; color: var(--hrdz); font-size: 13pt; }
.titulna .venovanie { text-align: center; margin: 30mm 0 8mm; font-size: 15pt; font-style: italic; }
.titulna .cisla { text-align: center; color: var(--siv); font-size: 10pt; }
.titulna .tiraz { text-align: center; color: var(--siv); font-size: 9pt; margin-top: 55mm; }

/* obsah */
.obsah { page: hola; }
.toc { list-style: none; padding: 0; margin: 8mm 0 0; font-size: 11.5pt; }
.toc li { display: flex; align-items: baseline; margin: 0 0 1mm; }
.toc li.u1 { font-size: 12.5pt; color: var(--zel); margin-top: 3mm; }
.toc li.u2 { padding-left: 8mm; font-size: 10pt; }
.toc .bod { flex: 1; border-bottom: .25mm dotted #b5a88c; margin: 0 2mm; transform: translateY(-1mm); }

/* stavové značky */
.st { display: inline-block; width: 4.2mm; height: 4.2mm; line-height: 4.2mm; border-radius: 50%; text-align: center;
  font-size: 7.5pt; color: #fff; vertical-align: .2mm; font-family: "Helvetica Neue", Arial, sans-serif; }
.st.doc { background: #3f7a4f; } .st.prob { background: #b58a2e; } .st.plow { background: #b9ad97; }
.st.fam { background: #7a5c8a; } .st.mh, .st.unk { background: #999; }
.legenda { list-style: none; padding: 0; margin: 4mm 0; }
.legenda li { margin-bottom: 1.6mm; }

/* vějíř */
.vejar-f { margin: 6mm 0 0; break-inside: avoid; }
.vejar { width: 100%; }
.vejar text { font-family: "Iowan Old Style", Palatino, serif; text-anchor: middle; dominant-baseline: middle; fill: #231f1a; }
.vejar .v0 { fill: #fff; font-size: 11px; }
.vejar-pop { font-size: 8.5pt; color: var(--siv); font-style: italic; text-align: center; }

/* rody */
.rod { margin-bottom: 8mm; position: relative; }
.rod + .rod { break-before: page; }
.rod h3 { margin-top: 0; }
.rod-pod { font-style: italic; color: var(--siv); }
.rod-foto { float: right; width: 62mm; margin: 0 0 3mm 5mm; }
.rod-stlpce { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; clear: both; background: var(--kr);
  padding: 2mm 5mm 3mm; border-top: .5mm solid var(--zlat); margin-top: 4mm; break-inside: avoid; font-size: 9.6pt; text-align: left; }
.linia { padding-left: 0; list-style: none; margin: 0; }
.linia li { margin-bottom: 1mm; }
.obce { color: var(--siv); font-style: italic; }
.roky { color: var(--siv); font-size: .92em; white-space: nowrap; }

/* boxy */
.box { background: var(--kr); border-left: 1mm solid var(--zlat); padding: 2.5mm 5mm 1.5mm; margin: 4mm 0; break-inside: avoid; font-size: 9.6pt; }
.box h4 { margin-top: 0; }
.box.dejiny { float: right; width: 66mm; margin: 0 0 3mm 5mm; border-left: none; border-top: 1mm solid var(--hrdz); text-align: left; }
.box.hlbsie { border-left-color: #b9ad97; }
blockquote { margin: 3mm 8mm; font-style: italic; color: #3d362c; }

/* obrázky */
figure { margin: 3mm 0 4mm; break-inside: avoid; }
figure img { display: block; max-width: 100%; margin: 0 auto; }
figcaption { font-size: 8.4pt; color: var(--siv); margin-top: 1.4mm; text-align: left; line-height: 1.35; }
.zdroj-c { color: #a0947b; }
.foto img { border: .3mm solid #d6ccb4; }
.mrizka2 { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }
.mrizka2 img { width: 100%; max-height: 95mm; object-fit: cover; }

/* mapa */
.mapa { break-inside: avoid; }
.mapa-svg { width: 100%; max-height: 192mm; border: .4mm solid #c8bb9c; }
.mapa-svg text { font-family: "Iowan Old Style", Palatino, serif; }
.m-obec { font-size: 11.5px; fill: #231f1a; paint-order: stroke; stroke: #f6f1e4; stroke-width: 3px; }
.m-mesto { font-size: 10px; fill: #7d6f55; font-style: italic; paint-order: stroke; stroke: #f6f1e4; stroke-width: 3px; }
.m-rieka { font-size: 10px; fill: #5d8aa0; font-style: italic; }
.mapa-leg { list-style: none; padding: 0; columns: 2; font-size: 9.4pt; margin: 3mm 0 1mm; }
.mapa-leg .bod { display: inline-block; width: 3.4mm; height: 3.4mm; border-radius: 50%; margin-right: 2mm; vertical-align: -.3mm; }

/* příběhy */
.pribeh { position: relative; margin-bottom: 6mm; }
.pribeh + .pribeh { break-before: page; }
.pribeh h3 { margin-top: 0; }
.roky-kap { font-variant: small-caps; letter-spacing: .12em; color: var(--zlat); margin: 0; }
.pribeh .foto { margin: 4mm 0; }
.pribeh .foto img { max-height: 90mm; }
.ref .sref { color: var(--siv); font-size: .85em; }

/* předkové */
.pokolenie { position: relative; }
.pokolenie + .pokolenie { break-before: page; }
h3.gen { font-size: 20pt; color: var(--zel); margin-top: 0; border-bottom: .4mm solid var(--zlat); padding-bottom: 1mm; }
.gen-pod { color: var(--siv); font-style: italic; }
.osoba { position: relative; margin: 0 0 5mm; }
.osoba.plna { border-top: .3mm solid #d6ccb4; padding-top: 2.5mm; }
.o-hl { display: flex; align-items: baseline; gap: 2.5mm; flex-wrap: wrap; break-after: avoid; }
.o-hl h4 { margin: 0; font-size: 13pt; font-variant: normal; letter-spacing: 0; color: #231f1a; }
.cislo { display: inline-block; min-width: 6.5mm; height: 6.5mm; line-height: 6.5mm; border-radius: 3.25mm; background: var(--zel);
  color: #fff; text-align: center; font-size: 8pt; padding: 0 1.2mm; font-family: "Helvetica Neue", Arial, sans-serif; }
.st-stitok { font-size: 8pt; padding: .4mm 2mm; border-radius: 2mm; font-family: "Helvetica Neue", Arial, sans-serif; color: #fff; }
.st-stitok.doc { background: #3f7a4f; } .st-stitok.prob { background: #b58a2e; } .st-stitok.plow { background: #a89c86; }
.st-stitok.fam { background: #7a5c8a; } .st-stitok.unk, .st-stitok.mh { background: #999; }
.dvakrat { font-size: 8pt; color: var(--hrdz); font-style: italic; }
.vztah { font-size: 9.4pt; color: var(--siv); font-style: italic; margin: .6mm 0 1.6mm; break-after: avoid; }
.bio { margin-bottom: 2mm; }
.fakty { margin: 0 0 2mm; padding-left: 4.5mm; font-size: 9.4pt; text-align: left; }
.fakty li { margin-bottom: .5mm; }
.zaznam { background: #fbf9f3; border: .3mm solid #e2d9c3; padding: 2mm; }
.zaznam img { width: 100%; max-height: 72mm; object-fit: contain; }
.zaznam.maly img { max-height: 42mm; }
.pramen { display: block; color: #a0947b; font-size: 7.6pt; margin-top: .6mm; }
.dalsie { font-size: 8.8pt; color: var(--siv); }
.side { font-size: 8.8pt; }
.side ul { margin: 0; padding-left: 4.5mm; }
.zije { font-style: italic; color: var(--siv); }
.dnes-veta { font-style: italic; color: var(--siv); margin: 0 0 6mm; }
ul.dnes, ul.dnes ul { list-style: none; margin: 0; padding-left: 0; }
ul.dnes ul { padding-left: 7mm; border-left: .3mm solid var(--zlat); margin-left: 1.5mm; }
ul.dnes li { margin: 1.6mm 0; break-inside: avoid; }
ul.dnes .uzol { display: inline-block; }
.sobas { color: var(--zlat); }
.linky-strana { break-before: page; }
.muj .linky-strana:first-of-type { break-before: avoid; }
.linky-strana h4 { margin: 0 0 4mm; color: var(--hrdz); }
.linka { height: 9.5mm; border-bottom: .25mm solid #cdbf9f; }
.kratke { columns: 2; column-gap: 7mm; }
.osoba.kratka { break-inside: avoid; font-size: 9.2pt; border-top: .25mm solid #e2d9c3; padding-top: 1.6mm; margin-bottom: 4mm; }
.osoba.kratka .o-hl h4 { font-size: 10.6pt; }
.osoba.kratka .zaznam img { max-height: 34mm; }
.osoba.kratka .fakty { font-size: 8.6pt; }

/* přílohy */
.priloha { position: relative; }
.priloha + .priloha { break-before: page; }
.vyvod { width: 100%; border-collapse: collapse; font-size: 8.6pt; }
.vyvod th { text-align: left; color: var(--siv); font-weight: normal; border-bottom: .3mm solid var(--zlat); }
.vyvod td { border-bottom: .2mm solid #ece4d0; padding: .5mm 1mm; text-align: left; }
.vyvod td.c, .vyvod th:first-child { text-align: right; }
.vyvod .st { width: 3.4mm; height: 3.4mm; line-height: 3.4mm; font-size: 6pt; }
.pramene { font-size: 8.8pt; padding-left: 4mm; text-align: left; }
.pramene li { margin-bottom: 1.2mm; }

.zadna { page: hola; padding-top: 220mm; text-align: center; color: var(--siv); font-size: 9pt; }
.zadna p { text-align: center; }
.dokument { width: 62%; margin-left: auto; margin-right: auto; }
.dokument img { max-height: 110mm; }
"""

ZACIATKY = ("k-uvod", "k-rody", "k-mapa", "k-pribehy", "k-predkovia", "k-dnes", "k-muj", "k-prilohy")


def zostav(kn, recto=()):
    """Celé HTML. recto = kotvy kapitol, před které je třeba vložit prázdnou stranu (aby začaly vpravo)."""
    kn.obrazky, kn.pouzite_dok = [], set()
    t = kn.t
    tel = [("k-uvod", uvod(kn), [("k-uvod", t["k_uvod"], 1)])]
    kr = rody(kn)
    if kr:
        tel.append(("k-rody", kapitola_rody(kn), [("k-rody", t["k_rody"], 1)] + [("r%d" % k, nazov_rodu(kn, k), 2) for k in kr]))
    km_ = kapitola_mapa(kn)
    if km_:
        tel.append(("k-mapa", km_, [("k-mapa", t["k_mapa"], 1)]))
    pr = kapitola_pribehy(kn)
    if pr:
        tel.append(("k-pribehy", pr[0], [("k-pribehy", t["k_pribehy"], 1)] + [(k, x, 2) for k, x in pr[1]]))
    pk, pkap = kapitola_predkovia(kn)
    tel.append(("k-predkovia", pk, [("k-predkovia", t["k_predkove"], 1)] + [(k, x, 2) for k, x in pkap]))
    for kotv, fn, nazov in (("k-dnes", kapitola_dnes, "k_dnes"), ("k-muj", kapitola_muj, "k_muj")):
        h = fn(kn)
        if h:
            tel.append((kotv, h, [(kotv, (rodina_dnes_data(kn) or {}).get("nazev") or t[nazov]
                                   if kotv == "k-dnes" else t[nazov], 1)]))
    pp, ppk = kapitola_prilohy(kn)
    tel.append(("k-prilohy", pp, [("k-prilohy", t["k_prilohy"], 1)] + [(k, x, 2) for k, x in ppk]))
    kap = [x for _, _, ks in tel for x in ks]
    body = [obalka(kn), titulna(kn), obsah(kn, kap)]
    for k, h, _ in tel:
        if k in recto:
            body.append('<section class="strana prazdna"></section>')
        body.append(h)
    css = CSS
    vlastni = os.path.join(KN, "styl.css")   # volitelné úpravy vzhledu v projektu
    if os.path.exists(vlastni):
        css += "\n" + open(vlastni, encoding="utf-8").read()
    return (f'<!DOCTYPE html><html lang="{kn.L.j}"><head><meta charset="utf-8"><title>{E(kn.v.get("nazev", ""))}</title>'
            f'<style>{css}</style></head><body>' + "\n".join(body) + "</body></html>")


def chrome_pdf(html_path, pdf_path):
    prof = os.path.join(VYSTUP, ".chrome")
    try:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={prof}",
                        "--run-all-compositor-stages-before-draw", "--virtual-time-budget=20000",
                        f"--print-to-pdf={pdf_path}", "file://" + os.path.abspath(html_path)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        pass
    if not os.path.exists(pdf_path):
        sys.exit("Chrome PDF nevytvořil. V Claude Code na macOS spusť tento krok mimo sandbox "
                 "(Chrome v sandboxu nenastartuje); jinak zkontroluj, že Chrome jde spustit.")


def mapa_stran(pdf):
    txt = subprocess.run(["pdftotext", "-enc", "UTF-8", pdf, "-"], capture_output=True, text=True).stdout
    strany = {}
    for i, s in enumerate(txt.split("\f"), 1):
        for k in re.findall(r"QQ([\w-]+)QQ", s):
            strany.setdefault(k, i)
    return strany


def pocet_stran(pdf):
    out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))


def vyrob(vid, d, jazyk, pdf=True):
    kn = Kniha(vid, d, jazyk)
    adr = os.path.join(VYSTUP, vid)
    os.makedirs(adr, exist_ok=True)
    hp = os.path.join(adr, "kniha.html")
    print(f"{vid}: {len(kn.osoby)} předků")
    recto = set()
    tmp = os.path.join(adr, "_pruchod.pdf")
    for pruchod in range(1, 7):
        open(hp, "w", encoding="utf-8").write(zostav(kn, recto))
        if not pdf:
            print(f"  → {hp}")
            return
        if os.path.exists(tmp):
            os.remove(tmp)
        chrome_pdf(hp, tmp)
        strany = mapa_stran(tmp)
        nove_recto = set(recto) | {k for k in ZACIATKY if k in strany and strany[k] % 2 == 0}
        zmena = strany != kn.strany or nove_recto != recto
        print(f"  průchod {pruchod}: {pocet_stran(tmp)} stran, {len(strany)} kotev")
        kn.strany, recto = strany, nove_recto
        if not zmena:
            break
    # Finální PDF: sudý počet stran, zadní strana poslední. Neviditelné kotvy zůstávají, aby se sazba
    # nezměnila oproti průchodu, ve kterém se měřila čísla stran.
    fin = zostav(kn, recto)
    out = os.path.join(VYSTUP, f"kniha_{vid}.pdf")
    vypln = (pocet_stran(tmp) + 1) % 2   # +1 = zadní strana
    for _ in range(3):
        open(hp, "w", encoding="utf-8").write(fin.replace(
            "</body>", '<section class="strana prazdna"></section>' * vypln + zadna(kn) + "</body>"))
        if os.path.exists(out):
            os.remove(out)
        chrome_pdf(hp, out)
        if pocet_stran(out) % 2 == 0:
            break
        vypln += 1
    if mapa_stran(out) != kn.strany:
        print("  POZOR: čísla stran ve finálním PDF nesedí – spusť znovu")
    os.remove(tmp)
    print(f"  → {out} ({pocet_stran(out)} stran)")


INIT_VARIANTY = {
    "_pozn": "Varianty knihy (reference/kniha.md). ego = Kekulého číslo osoby, pro kterou je kniha: obsahuje všechny "
             "její předky. jmeno/genitiv – na obálce a v textu („Předkové Petra“). obalka = obrázek bez přípony "
             "(kniha/obrazky/, zdroje/ nebo vyrezy/). informatori = křestní jména příbuzných, jejichž údaje jsou ve "
             "faktech v závorce – v knize z nich bude „(podle rodiny)“.",
    "jazyk": "cs", "jazyk_dat": "cs", "uroven_rodu": 5, "informatori": [],
    "varianty": {"hlavni": {"ego": 1, "jmeno": "", "genitiv": "", "nazev": "Odkud pocházíme", "podnazev": "",
                            "venovani": "", "obalka": ""}},
}


def init():
    os.makedirs(os.path.join(TEXTY, "rody"), exist_ok=True)
    os.makedirs(os.path.join(TEXTY, "pribehy"), exist_ok=True)
    os.makedirs(os.path.join(KN, "obrazky"), exist_ok=True)
    p = os.path.join(KN, "varianty.json")
    if os.path.exists(p):
        print("kniha/varianty.json už existuje – nechávám ho být.")
    else:
        json.dump(INIT_VARIANTY, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Založeno: kniha/varianty.json (doplň jmeno, genitiv, podnazev, venovani), kniha/texty/rody/, kniha/texty/pribehy/")
    gi = os.path.join(KN, ".gitignore")
    if not os.path.exists(gi):
        open(gi, "w", encoding="utf-8").write("vystup/\n")
    print("Výstupy (kniha/vystup/) jsou mimo git – obsahují údaje o žijících.")


def main():
    if sys.argv[1:2] in (["-h"], ["--help"], []):
        sys.exit(__doc__.strip())
    if sys.argv[1] == "init":
        return init()
    argv = sys.argv[1:]
    jaz = None
    if "--jazyk" in argv:
        i = argv.index("--jazyk")
        jaz = argv[i + 1]
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    konf = nacitaj_konfig()
    rozpory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rozpory.py")
    if os.path.exists(rozpory):   # před každou stavbou knihy: rozpory dat a textů (reference/certainty.md)
        print("— rozpory (tools/rozpory.py) —")
        sys.stdout.flush()
        subprocess.run([sys.executable, "-I", "-X", "utf8", rozpory], cwd=ROOT)
    pdf = "--bez-pdf" not in argv
    if pdf:
        chybi = [n for n, ok in (("Google Chrome / Chromium", CHROME), ("pdftotext", shutil.which("pdftotext")),
                                 ("pdfinfo", shutil.which("pdfinfo"))) if not ok]
        if chybi:
            sys.exit("Chybí: " + ", ".join(chybi) + " (poppler: brew install poppler / apt install poppler-utils). "
                     "Bez nich jde jen --bez-pdf.")
        if not MAGICK:
            print("POZOR: chybí ImageMagick (magick) – obrázky půjdou do PDF bez zmenšení a ořezu.")
    if args == ["vse"]:
        args = list(konf["varianty"])
    d = nacitaj(konf)
    for vid in args:
        if vid not in konf["varianty"]:
            sys.exit(f"Neznámá varianta: {vid} (možnosti: {', '.join(konf['varianty'])})")
        v = konf["varianty"][vid]
        jazyk = Jazyk(jaz or v.get("jazyk") or konf["jazyk"], konf["jazyk_dat"], konf["informatori"])
        vyrob(vid, d, jazyk, pdf=pdf)
    for j, ch in CHYBAJUCE.items():
        p = os.path.join(VYSTUP, f"chybejici_preklady_{j}.json")
        json.dump(ch, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"POZOR: {len(ch)} textů bez překladu do „{j}“ → {p} (přelož a doplň do kniha/preklady_{j}.json)")


if __name__ == "__main__":
    main()
