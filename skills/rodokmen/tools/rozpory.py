#!/usr/bin/env python3
"""Kontrola rozporů mezi daty, webem a texty knihy (reference/certainty.md).

Spouští se na konci každého kola výzkumu (SKILL.md §3, krok 8 – volá ji i tools/kontrola.py) a před každou
stavbou knihy (tools/kniha.py). Nic nemění, jen hlásí:

  python3 -I tools/rozpory.py            data/ a (je-li) kniha/texty/
  python3 -I tools/rozpory.py --json     totéž strojově

Hlídá:
  SAME     osoba v rodokmenu vícekrát: alias s jiným stavem, roky, jménem nebo sňatkem než kanonické číslo
  STAV     starý zápis prob-low (st="prob" + značka v poznámce), slova o nízké jistotě u prob, fam se zápisem z matriky
  ROK      nejstarší generace bez roku (kniha by jako „nejstarší“ vzala mladšího předka s rokem)
  ŽIJÍCÍ   jen když projekt zvolil "zijici": "jmeno" (data/web.json, jinak kniha/varianty.json): žijící lidé
           s víc než jménem a rokem narození. Při "udaje" nebo bez nastavení se nehlásí nic – co o žijících
           smí do dat a na web, rozhoduje uživatel (SKILL.md, pravidlo 7).
  KNIHA    texty knihy: ✓ (doc) a „Pravdepodobne:“, „doložený“ u ne-doc osoby, „dvakrát/trikrát“ vs SAME,
           jiný den narození v životopise než v datech
Návratový kód 1, když je co opravit (ŽIJÍCÍ při "jmeno", SAME se stavem, KNIHA); jinak 0.
"""
import datetime, glob, json, os, re, sys

if sys.argv[1:2] in (["-h"], ["--help"]):
    sys.exit(__doc__.strip())
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import jistota as J  # noqa: E402

MESICE = {m: i + 1 for i, ms in enumerate([
    ("januára", "ledna", "január", "leden"), ("februára", "února", "február", "únor"), ("marca", "března", "marec", "březen"),
    ("apríla", "dubna", "apríl", "duben"), ("mája", "května", "máj", "květen"), ("júna", "června", "jún", "červen"),
    ("júla", "července", "júl", "červenec"), ("augusta", "srpna", "august", "srpen"),
    ("septembra", "září", "september"), ("októbra", "října", "október", "říjen"),
    ("novembra", "listopadu", "november", "listopad"), ("decembra", "prosince", "december", "prosinec"),
]) for m in ms}
DATUM = re.compile(r"\b(\d{1,2})\.\s*(?:(\d{1,2})\.|(" + "|".join(sorted(MESICE, key=len, reverse=True)) + r"))\s*(1[4-9]\d\d|20\d\d)\b")
ZIJE = re.compile(r"Žij[íú]c")
DOLOZENY = re.compile(r"dolo[žz]en[ýáéíaoy]?\b|dolo[žz]en[ýá] zápis", re.I)
PRAVDEPODOBNE = re.compile(r"Pravd[eě]podobn[eě]\s*:", re.I)
POCET = {"dvakrát": 2, "dvakrat": 2, "trikrát": 3, "třikrát": 3, "štyrikrát": 4, "čtyřikrát": 4}
ODKAZ = re.compile(r"\[\[(\d+)\|")
_SLOVA = "|".join(POCET)
VICKRAT = re.compile(r"v rodokmen\w*\s+(?:je\s+|sú\s+|jsou\s+)?(?:\w+\s+){0,2}?(" + _SLOVA + r")\b|\b(" + _SLOVA
                     + r")\s+v rodokmen", re.I)


def nacti(root):
    ns = {}
    exec(open(os.path.join(root, "data", "osoby.py"), encoding="utf-8-sig").read(), ns)
    zaz = os.path.join(root, "data", "zaznamy.json")
    druhy = {}
    if os.path.exists(zaz):
        druhy = {z["klic"]: z.get("druh", "J") for z in json.load(open(zaz, encoding="utf-8-sig"))}
    return ns.get("P", {}), ns.get("SIDE", []), ns.get("SAME", {}), druhy


def zije(p):
    """Žijící: poznámka „Žijící/Žijúci“, nebo bez úmrtí a narozen v posledních 100 letech."""
    if ZIJE.search(str(p.get("note", "")) + " " + str(p.get("y", ""))):
        return True
    y = str(p.get("y", ""))
    if "–" in y or "†" in y or any(str(f).startswith("†") for f in p.get("f", [])):
        return False
    r, _ = J.rok_explicitny(p)
    return bool(r) and r > datetime.date.today().year - 100


def _datum_tuple(text):
    m = DATUM.search(text)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)) if m.group(2) else MESICE[m.group(3)], int(m.group(4))


def kontrola_same(P, SAME):
    out = []
    for a, c in sorted(SAME.items()):
        pa, pc = P.get(a), P.get(c)
        if pa is None or pc is None:
            continue
        sa, sc = J.stav(pa), J.stav(pc)
        if pa.get("st") and sa != sc and pa.get("st") != "unk":
            out.append(("SAME", True, f"č. {a} (alias) má stav {sa}, kanonické č. {c} {sc} – sjednoť "
                                      f"(alias jen jméno a „= č. {c}“, data v č. {c})"))
        ya, yc = str(pa.get("y", "")).strip(), str(pc.get("y", "")).strip()
        if ya and yc and ya != yc:
            out.append(("SAME", False, f"č. {a} (alias) má roky „{ya}“, č. {c} „{yc}“"))
        sob_a = [f for f in pa.get("f", []) if str(f).startswith("×")]
        sob_c = [f for f in pc.get("f", []) if str(f).startswith("×")]
        for f in sob_a:
            r = J._rok_v(f)
            if r and not any(J._rok_v(g) == r for g in sob_c):
                out.append(("SAME", False, f"sňatek „{f}“ je jen u aliasu č. {a}, ne u kanonického č. {c}"))
        na, nc = re.sub(r"\s*\(.*?\)", "", pa.get("n", "")).strip(), re.sub(r"\s*\(.*?\)", "", pc.get("n", "")).strip()
        if na and nc and na != nc and "?" in pa.get("n", "") + pc.get("n", ""):
            out.append(("SAME", False, f"č. {a} „{pa.get('n')}“ vs č. {c} „{pc.get('n')}“ – jinak jisté jméno"))
    return out


def kontrola_stavu(P, druhy):
    out = []
    stare = [k for k, p in P.items() if J.stara_znacka(p)]
    if stare:
        out.append(("STAV", False, f"{len(stare)} osob má starý zápis prob-low (st=\"prob\" + značka v poznámce), "
                                   f"převeď na st=\"prob-low\": č. {', '.join(map(str, sorted(stare)[:15]))}"
                                   + (" …" if len(stare) > 15 else "")))
    for k, p in sorted(P.items()):
        w = J.slabe_slovo(p)
        if w:
            out.append(("STAV", False, f"č. {k} je prob, ale poznámka říká „{w}“ – není to prob-low?"))
        if p.get("st") not in (None,) + J.STAVY + ("plow",):
            out.append(("STAV", True, f"č. {k}: neznámý stav st=„{p.get('st')}“ (platí {', '.join(J.STAVY)})"))
        if J.stav(p) == "fam":
            reg = [r for r in p.get("r", []) if druhy.get(r) in ("N", "O", "Z", "S")]
            if reg:
                out.append(("STAV", False, f"č. {k} je fam, ale má zápis {', '.join(reg[:3])} – pokud se shoduje "
                                           "s rodinou, je to doc (certainty.md §2b)"))
    return out


def kontrola_roku(P, SAME):
    cisla = [k for k in P if k > 1 and k not in SAME and not str(P[k].get("n", "")).startswith(("otec neuveden",
                                                                                               "matka neuvedena"))]
    s_rokem = [k for k in cisla if J.rok_explicitny(P[k])[0]]
    if not s_rokem:
        return []
    r_rok = min(J.rok_explicitny(P[k])[0] for k in s_rokem)
    r_odh, _, kdo = J.najstarsi(cisla, P, SAME)
    if r_odh is None or r_odh >= r_rok:
        return []
    bez = [k for k in kdo if not J.rok_explicitny(P[k])[0]]
    if not bez:
        return []
    z = J.rok_narodenia(bez[0], P, SAME)["zaklad"]
    return [("ROK", False, f"nejstarší předci nemají rok: č. {', '.join(map(str, bez[:8]))} (asi {r_odh}, {z}); "
                           f"nejstarší rok v datech je {r_rok}. Kniha a web mají počítat s odhadem (certainty.md §5), "
                           "nebo doplň y=\"asi …\".")]


def kontrola_zijicich(P, SIDE):
    out = []
    zijici = {k for k, p in P.items() if zije(p)}
    jmena = {re.sub(r"\s*\(.*?\)", "", P[k].get("n", "")).strip(): k for k in zijici}
    narozen = {k: J.rok_explicitny(P[k])[0] for k in zijici}
    for k in sorted(zijici):
        p = P[k]
        navic = [f for f in p.get("f", []) if not re.match(r"^\*\s*\d{4}\b", str(f)) and not str(f).startswith(("provd", "roz."))]
        if navic:
            out.append(("ŽIJÍCÍ", True, f"č. {k} žije – na webu jen jméno a rok, ale má fakta: {'; '.join(map(str, navic[:3]))}"))
        if not ZIJE.search(str(p.get("note", ""))):
            out.append(("ŽIJÍCÍ", False, f"č. {k} je podle let asi žijící, ale nemá poznámku „Žijící – údaje jen základní.“"))
    for k, p in sorted(P.items()):
        if k in zijici:
            continue
        for f in p.get("f", []):
            if str(f).startswith("×") and DATUM.search(str(f)):
                for jm, kz in jmena.items():
                    r_sob = J._rok_v(str(f))
                    if jm and jm in str(f) and narozen.get(kz) and r_sob and r_sob >= narozen[kz] + 14:
                        out.append(("ŽIJÍCÍ", True, f"č. {k}: „{f}“ – datum sňatku žijící osoby č. {kz}; nech jen „× {jm}“"))
    for s in SIDE:
        n, t = str(s.get("n", "")), str(s.get("t", ""))
        roky = [int(x) for x in re.findall(r"\b(19\d\d|20\d\d)\b", n)]
        ziva = ZIJE.search(n + " " + t) or (roky and "†" not in n + t and "–" not in n and
                                            min(roky) > datetime.date.today().year - 100)
        if not ziva:
            continue
        if len(t.strip()) > 0 and not re.fullmatch(r"\s*Žij[íú]c[íiaá][^.]*\.?\s*", t):
            out.append(("ŽIJÍCÍ", True, f"SIDE „{n}“ (k={s.get('k')}) žije, ale text má podrobnosti: „{t[:70]}…“"))
        if not ZIJE.search(n + " " + t):
            out.append(("ŽIJÍCÍ", False, f"SIDE „{n}“ je podle let asi žijící – doplň „Žijúci/Žijící“"))
    return out


def texty_knihy(root):
    """[(soubor, číslo osoby nebo None, text)] ze složky kniha/texty (životopisy JSON a markdown)."""
    out = []
    base = os.path.join(root, "kniha", "texty")
    for f in sorted(glob.glob(os.path.join(base, "zivotopisy*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8-sig"))
        except (OSError, ValueError):
            continue
        for k, t in d.items():
            if str(k).isdigit() and isinstance(t, str):
                out.append((os.path.relpath(f, root), int(k), t))
    for f in sorted(glob.glob(os.path.join(base, "**", "*.md"), recursive=True)):
        out.append((os.path.relpath(f, root), None, open(f, encoding="utf-8-sig").read()))
    return out


def kontrola_knihy(P, SAME, texty):
    out = []
    for soubor, k, t in texty:
        if k is not None:
            c = J.kanon(k, SAME)
            p = P.get(c)
            if not p:
                continue
            if J.stav(p) == "doc" and PRAVDEPODOBNE.search(t):
                out.append(("KNIHA", True, f"{soubor} č. {k}: osoba je doc (✓), životopis ale končí „Pravdepodobne: …“ – "
                                           "přepiš, nebo vrať stav na prob"))
            for m in VICKRAT.finditer(t):
                slovo = (m.group(1) or m.group(2)).lower()
                if re.search(r"možno|možná|asi|snáď|snad|azda", m.group(0), re.I):
                    continue
                kdo = 2 * c if re.search(r"rodi[čc]i[a]?\s+(?:sú|jsou)?\s*$", t[max(0, m.start() - 25):m.start()], re.I) else c
                skut = J.pocet_vyskytu(kdo, SAME)
                if skut != POCET[slovo]:
                    out.append(("KNIHA", True, f"{soubor} č. {k}: text říká „{slovo}“"
                                               + (" (o rodičích)" if kdo != c else "") + f", v datech je {skut}×"))
            nar = next((J._rok_v(f) and _datum_tuple(str(f)) for f in p.get("f", []) if str(f).startswith("*")), None)
            if nar:
                for m in DATUM.finditer(t):
                    d = (int(m.group(1)), int(m.group(2)) if m.group(2) else MESICE[m.group(3)], int(m.group(4)))
                    if d[1:] == nar[1:] and d[0] != nar[0] and re.search(r"narod", t[max(0, m.start() - 60):m.start()]):
                        out.append(("KNIHA", True, f"{soubor} č. {k}: narození {d[0]}. {d[1]}. {d[2]}, v datech "
                                                   f"{nar[0]}. {nar[1]}. {nar[2]}"))
        for veta in re.split(r"(?<=[.!?])\s+", t):
            if not DOLOZENY.search(veta) or re.search(r"nedolo|nie je dolo|není dolo", veta, re.I):
                continue
            for m in ODKAZ.finditer(veta):
                n = int(m.group(1))
                p = P.get(J.kanon(n, SAME))
                if p and J.stav(p) != "doc":
                    out.append(("KNIHA", True, f"{soubor}: „doložený“ u č. {n}, který je {J.stav(p)} – "
                                               "napiš „najstarší známy/pravdepodobne“, nebo stav zvyš"))
    return out


def nastaveni_zijicich(root):
    """Co projekt zvolil pro žijící: "jmeno" (jen jméno a rok), "udaje" (všechny údaje), None (nezvoleno).
    Čte data/web.json, pak kniha/varianty.json (klíč "zijici" nebo "zijuci")."""
    for cesta in (os.path.join(root, "data", "web.json"), os.path.join(root, "kniha", "varianty.json")):
        try:
            cfg = json.load(open(cesta, encoding="utf-8-sig"))
        except (OSError, ValueError):
            continue
        v = str(cfg.get("zijici") or cfg.get("zijuci") or "").strip().lower()
        if v in ("jmeno", "meno"):
            return "jmeno"
        if v == "udaje":
            return "udaje"
    return None


def kontrola(root):
    P, SIDE, SAME, druhy = nacti(root)
    nalezy = kontrola_same(P, SAME) + kontrola_stavu(P, druhy) + kontrola_roku(P, SAME)
    if nastaveni_zijicich(root) == "jmeno":
        nalezy += kontrola_zijicich(P, SIDE)
    nalezy += kontrola_knihy(P, SAME, texty_knihy(root))
    return [dict(druh=d, oprava=o, text=t) for d, o, t in nalezy]


def main(argv):
    root = os.getcwd()
    if not os.path.exists(os.path.join(root, "data", "osoby.py")):
        root = os.path.dirname(TOOLS)
    nalezy = kontrola(root)
    if "--json" in argv:
        print(json.dumps(nalezy, ensure_ascii=False, indent=1))
    else:
        for n in nalezy:
            print(f"{'OPRAVIT' if n['oprava'] else 'POZOR  '} [{n['druh']}] {n['text']}")
        opr = sum(n["oprava"] for n in nalezy)
        print(f"rozpory: {opr} k opravě, {len(nalezy) - opr} k posouzení" if nalezy else "rozpory: nic")
    return 1 if any(n["oprava"] for n in nalezy) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
