#!/usr/bin/env python3
"""Hroby na slovenských portáloch virtualnycintorin.sk, cemetery.sk a pohrebiska.sk (cintoriny.sk má vlastný cintoriny.py).

Použitie (z koreňa projektu):
  hroby_sk.py virtualny hladat "J Novák" [--rodne] [--okres "Nové Mesto"]
        -> v ktorých cintorínoch celého Slovenska je zosnulý s tým priezviskom, koľko ich je a odkaz na zoznam.
           Priezvisko musí byť celé (diakritika nevadí), z krstného mena stačí začiatok; Novák aj Nováková hľadaj zvlášť.
           Mená a dátumy vypísať nevie: stránky ľudí a hrobov portál skriptom zakazuje (robots.txt), odkaz otvor v prehliadači.
  hroby_sk.py virtualny obec "Modra"
        -> cintoríny v obci a či majú údaje; „bez údajov“ = portál ich nemá, prázdne hľadanie tam nič neznamená.
  hroby_sk.py cemetery hladat [--priezvisko P] [--rodne R] [--meno M] [--miesto OBEC] [--narodenie-od R] [--narodenie-do R]
                      [--umrtie-od R] [--umrtie-do R] [--stran N]
        -> meno | vek | miesto pochovania | dátum pohrebu | karta ID; N strán po 30 (predvolene 2). Hľadá od začiatku slova.
  hroby_sk.py cemetery karta <ID>
        -> titul, meno, rodné priezvisko, narodenie, úmrtie, vek, pohreb, miesto, zdroj údaja a poznámka
  hroby_sk.py pohrebiska cintoriny [KRAJ]
        -> cintoríny, ktoré portál má, s číslom (KRAJ: BA TT TN NR ZA BB PO KE; bez neho všetky)
  hroby_sk.py pohrebiska hladat <číslo cintorína> <priezvisko> [--rodne]
        -> zosnulí v jednom cintoríne; stačí začiatok priezviska (portál berie najviac 7 písmen); --rodne hľadá rodné
  hroby_sk.py pohrebiska hrob <cintorín:hrob>
        -> dátumy a miesta narodenia, úmrtia a pohrebu. Nájomcu hrobu a zmluvu (žijúci človek) nástroj nikdy nevypíše.

Ide o evidenciu správcov cintorínov, nie o matriku: údaj ber ako `mh`, náhrobok prečítaný na fotografii ako `fam`
(reference/certainty.md) a over ho v matrike. Kto nemá dátum úmrtia, môže ešte žiť (hrob býva kúpený vopred).
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402,F401 – brzda proti zablokovaniu (spoločný limit dopytov, tools/slusne.py)

import html, re, sys, unicodedata, urllib.parse, urllib.request
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup aj na Windows bez -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

VIRTUALNY = "https://www.virtualnycintorin.sk"
CEMETERY = "https://www.cemetery.sk/"
POHREBISKA = "https://www.pohrebiska.sk/"
KRAJE = ("BA", "TT", "TN", "NR", "ZA", "BB", "PO", "KE")
CEM_POLE = {"--priezvisko": "gr_surname", "--rodne": "gr_birthname", "--meno": "gr_name", "--miesto": "gr_placebury",
            "--narodenie-od": "gr_datebirth1", "--narodenie-do": "gr_datebirth2",
            "--umrtie-od": "gr_datedeath1", "--umrtie-do": "gr_datedeath2"}


def get(url, data=None, kodovanie="utf-8"):
    """Jedna stránka; pri chybe siete alebo servera skončí hláškou, neopakuje (blokovanie rieši slusne.py)."""
    telo = urllib.parse.urlencode(data, encoding=kodovanie).encode() if data is not None else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=telo, headers={"User-Agent": "Mozilla/5.0 (rodokmen)"}),
                                    timeout=60) as r:
            return r.read().decode(kodovanie, "replace")
    except OSError as e:
        sys.exit(f"{urllib.parse.urlsplit(url).hostname} neodpovedal ({type(e).__name__}: {str(e)[:100]}). Skús to neskôr.")


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("\xa0", " ")).strip()


def bez_diakritiky(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).casefold()


def zmenil_sa(portal):
    sys.exit(f"{portal} vrátil neočakávanú stránku (zmenil sa?). Hľadaj na ňom v prehliadači.")


# --- virtualnycintorin.sk: len vyhľadávanie (/hladajz, /hladaj); /zosnuli/, /hrob/, /obec/… zakazuje robots.txt ---
def _tabulka(s):
    if 'id="vysledky"' not in s:
        zmenil_sa("virtualnycintorin.sk")
    s = s[s.index('id="vysledky"'):]
    out = []
    for tr in re.findall(r"<tr>(.*?)</tr>", s, re.S):
        a = re.search(r'<a href="/(?:zosnuli|cintorin)/(\d+)[^"]*"[^>]*>(.*?)</a>', tr, re.S)
        if a:
            bunky = [text(x) for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
            out.append((a.group(1), text(a.group(2)), bunky))
    if not out and "Ľutujeme" not in html.unescape(s):
        zmenil_sa("virtualnycintorin.sk")
    return out


def virtualny_hladat(meno, rodne=False, okres=None):
    if len(meno.strip()) < 3:
        sys.exit("Zadaj celé priezvisko (aspoň 3 znaky), napr. \"Novák\" alebo \"J Novák\".")
    dopyt = {"s": meno.strip(), **({"r": "1"} if rodne else {})}
    r = _tabulka(get(f"{VIRTUALNY}/hladajz?{urllib.parse.urlencode(dopyt)}"))
    vsetky = len(r)
    if okres:
        r = [x for x in r if len(x[2]) > 1 and bez_diakritiky(x[2][1]).startswith(bez_diakritiky(okres))]
    for cid, nazov, b in r:
        b += [""] * (5 - len(b))
        print(f"{nazov} | okres {b[1]} | nájdených {b[3]} (hrobov v cintoríne {b[2]}) | {VIRTUALNY}/zosnuli/{cid}?{urllib.parse.urlencode(dopyt)}")
    if r:
        print("Mená, dátumy a fotografie sú až za odkazom – otvor ho v prehliadači (skriptom ich portál zakazuje).", file=sys.stderr)
    elif vsetky:
        print(f"V okrese „{okres}“ nič; inde na Slovensku {vsetky} cintorínov (vynechaj --okres).", file=sys.stderr)
    else:
        print("Nič nenájdené. Priezvisko musí byť celé; skús ženský tvar, iný pravopis a --rodne. Over aj, či portál obec vôbec má: "
              "hroby_sk.py virtualny obec \"Obec\".", file=sys.stderr)


def virtualny_obec(obec):
    r = _tabulka(get(f"{VIRTUALNY}/hladaj?{urllib.parse.urlencode({'s': obec.strip()})}"))
    for cid, nazov, b in r:
        b += [""] * (6 - len(b))
        ma = b[4] not in ("", "-", "0")
        print(f"{nazov} | okres {b[2]} | " + (f"hrobov {b[3]}, zosnulých {b[4]}, zmena {b[5]}" if ma else "bez údajov – hľadanie tu nič nepovie")
              + f" | {VIRTUALNY}/cintorin/{cid}")
    if not r:
        print("Cintorín v takej obci portál nemá (skús iný tvar názvu).", file=sys.stderr)


# --- cemetery.sk ---
def cemetery_hladat(pole, stran):
    if not any(pole.get(k) for k in ("gr_surname", "gr_birthname", "gr_name")):
        sys.exit("Zadaj aspoň --priezvisko, --rodne alebo --meno.")
    data = {k: "" for k in (*CEM_POLE.values(), "gr_agedeath1", "gr_agedeath2", "gr_type")}
    data.update(pole, pid="640")
    url, n, celkom = CEMETERY, 0, 0
    for p in range(stran):
        s = get(url, data if p == 0 else None, "cp1250")
        if p == 0:
            m = re.search(r"počet nájdených.*?:\s*(\d+)", text(s))
            if not m:
                zmenil_sa("cemetery.sk")
            celkom = int(m.group(1))
        for m in re.finditer(r'<a href="\?gr_id=(\d+)&amp;pid=620">(.*?)</a></td>\s*<td[^>]*>(.*?)</td>\s*<td[^>]*>(.*?)</td>\s*<td[^>]*>(.*?)</td>', s, re.S):
            vek, datum = text(m.group(3)), text(m.group(5))
            print(f"{text(m.group(2))} | {vek + ' r.' if vek not in ('', '0') else 'vek ?'} | {text(m.group(4))} | pohreb {_datum(datum)} | karta {m.group(1)}")
            n += 1
        dalej = re.search(r'<a href="(\?[^"]+)"><img[^>]*sipka_prava', s, re.I)
        if not dalej:
            break
        url = CEMETERY + html.unescape(dalej.group(1))   # odkaz „ďalej“ tak, ako ho dal portál
    if not n:
        print("Nič nenájdené. Portál má najmä Košice a Bratislavu a od roku 2018 sa nedopĺňa.", file=sys.stderr)
    elif n < celkom:
        print(f"… celkom {celkom} záznamov, vypísaných {n}; zúž hľadanie (--miesto, --meno, roky) alebo pridaj --stran", file=sys.stderr)


def _datum(d):
    """„00.05.1987“ -> „?. 5. 1987“; „00.00.1933“ -> „1933“ (portál píše nulu tam, kde údaj nepozná)."""
    m = re.fullmatch(r"(\d\d)\.(\d\d)\.(\d{4})", d)
    if not m:
        return d or "?"
    den, mes, rok = m.groups()
    if rok == "0000":
        return "?"
    return rok if mes == "00" else f"{int(den) or '?'}. {int(mes)}. {rok}"


def cemetery_karta(cid):
    s = get(f"{CEMETERY}?{urllib.parse.urlencode({'gr_id': cid, 'pid': '620'})}", None, "cp1250")
    bunky = [text(x) for x in re.findall(r"<td[^>]*>((?:(?!<td).)*?)</td>", s, re.S)]
    udaje = {}
    for i, b in enumerate(bunky[:-1]):
        if b.endswith(":") and b[:-1] in ("titul", "priezvisko", "meno", "rodné priezvisko", "dátum narodenia", "miesto narodenia", "dátum úmrtia",
                                          "vek", "dátum pohrebu-kremácie", "miesto pochovania", "zdroj", "popis osoby", "druh hrobu"):
            udaje.setdefault(b[:-1], bunky[i + 1])
    if "miesto pochovania" not in udaje or not (udaje.get("priezvisko") or udaje.get("meno")):
        sys.exit("Karta s týmto ID sa nenašla (zlé ID, alebo sa portál zmenil).")
    for k, v in udaje.items():
        if v and not (k == "vek" and v == "0"):
            print(f"{k}: {_datum(v) if k.startswith('dátum') else v}")
    print(f"odkaz: {CEMETERY}?gr_id={cid}&pid=620")


# --- pohrebiska.sk ---
def pohrebiska_cintoriny(kraj=None):
    if kraj and kraj.upper() not in KRAJE:
        sys.exit(f"Neznámy kraj „{kraj}“ – použi {' '.join(KRAJE)}.")
    for k in ([kraj.upper()] if kraj else KRAJE):
        s = get(f"{POHREBISKA}vyhladanie_sk_kraj_ma.jsp?kraj={k}", None, "cp1250")
        for cid, nazov, okres in re.findall(r'<a href="vyhladanie\.jsp\?plocha=(\d+)"[^>]*>(.*?)</a>(?:&nbsp;|\s)*\((\w+)\)', s, re.S):
            if text(nazov) != "Test":
                print(f"{cid} | {text(nazov)} | okres {okres} | kraj {k}")


def pohrebiska_hladat(cid, priezvisko, rodne=False):
    p = priezvisko.strip()[:7]   # viac znakov formulár neprijme
    s = get(POHREBISKA + "vyhladanie_ma.jsp", {"plocha": cid, "fil1": "" if rodne else p, "fil2": p if rodne else ""}, "cp1250")
    if "vyhladanie_ma" not in s and "function detail" not in s:
        zmenil_sa("pohrebiska.sk")
    r = re.findall(r"""<tr[^>]*>\s*<td class="tds">(.*?)</td>\s*<td class="tds">(.*?)</td>\s*<td class="tds">(.*?)</td>\s*<td class="tds">(.*?)</td>\s*"""
                   r"""<td[^>]*onclick="detail\('(\d+)','(\d+)'\);?">""", s, re.S)
    for meno, prie, titul, rod, hrob, pl in r:
        cele = " ".join(x for x in (text(titul), text(meno), text(prie)) if x)
        print(cele + (f" (rod. {text(rod)})" if text(rod) else "") + f" | hrob {pl}:{hrob}")
    if r:
        print("Rovnaké číslo hrobu = pochovaní spolu. Dátumy: hroby_sk.py pohrebiska hrob <cintorín:hrob>.", file=sys.stderr)
    else:
        print("Nič nenájdené v tomto cintoríne (každý sa prehľadáva zvlášť; čísla: hroby_sk.py pohrebiska cintoriny).", file=sys.stderr)


def pohrebiska_hrob(arg):
    m = re.fullmatch(r"(\d+):(\d+)", arg.strip())
    if not m:
        sys.exit("Zadaj cintorín:hrob z výpisu `hladat`, napr. 7:5.")
    s = get(f"{POHREBISKA}info.jsp?detail=m&ide={m.group(2)}&plocha={m.group(1)}", None, "cp1250")
    bunky = [text(x) for x in re.findall(r"<td[^>]*>((?:(?!<td).)*?)</td>", s, re.S)]
    nazvy = {"Meno": "meno", "Priezvisko": "priezvisko", "Rodné": "rodne", "Dát-nar.": "nar", "Miesto-nar.": "nar_miesto",
             "Dát-úmrtia": "umr", "Miesto-úmrt.": "umr_miesto", "Dát-pohrebu": "pohreb"}   # Nájomca, zmluva a platba zámerne chýbajú
    lide = []
    for i, b in enumerate(bunky[:-1]):
        kluc = nazvy.get(b.rstrip(":").strip()) if b.endswith(":") else None
        if not kluc:
            continue
        if kluc == "meno":
            lide.append({})
        if lide:
            hodnota = bunky[i + 1]
            lide[-1][kluc] = "" if hodnota.endswith(":") else hodnota
    lide = [o for o in lide if o.get("meno") or o.get("priezvisko")]
    if not lide:
        sys.exit("Hrob sa nepodarilo načítať (zlé číslo, alebo sa portál zmenil).")
    print(f"Hrob {arg.strip()} – pochovaní ({len(lide)}):")
    for o in lide:
        g = lambda k: o.get(k) or ""   # noqa: E731
        umr = g("umr") or g("pohreb")
        print(f"- {g('meno')} {g('priezvisko')}".rstrip() + (f" (rod. {g('rodne')})" if g("rodne") else "")
              + f" | * {g('nar') or '?'}{' ' + g('nar_miesto') if g('nar_miesto') else ''} | † {g('umr') or '?'}{' ' + g('umr_miesto') if g('umr_miesto') else ''}"
              + (f" | pohreb {g('pohreb')}" if g("pohreb") else "") + ("" if umr else " | BEZ DÁTUMU ÚMRTIA – môže ešte žiť"))
    print(f"Odkaz: {POHREBISKA} → Vyhľadanie zosnulých (ukazuje aj nájomcu hrobu, toho do projektu nepíš)")


def main(a):
    def zle():
        sys.exit(__doc__)
    if len(a) < 2:
        zle()
    portal, co, zvysok = a[0], a[1], a[2:]
    if portal == "virtualny" and co == "hladat" and zvysok:
        meno, rodne, okres, i = zvysok[0], False, None, 1
        while i < len(zvysok):
            if zvysok[i] == "--rodne":
                rodne, i = True, i + 1
            elif zvysok[i] == "--okres" and i + 1 < len(zvysok):
                okres, i = zvysok[i + 1], i + 2
            else:
                zle()
        virtualny_hladat(meno, rodne, okres)
    elif portal == "virtualny" and co == "obec" and len(zvysok) == 1 and len(zvysok[0].strip()) > 1:
        virtualny_obec(zvysok[0])
    elif portal == "cemetery" and co == "hladat":
        pole, stran, i = {}, 2, 0
        while i < len(zvysok):
            if i + 1 >= len(zvysok):
                zle()
            k, v = zvysok[i], zvysok[i + 1].strip()
            if k == "--stran" and v.isdigit():
                stran = max(1, int(v))
            elif k in CEM_POLE and ("date" not in CEM_POLE[k] or re.fullmatch(r"\d{4}", v)):
                pole[CEM_POLE[k]] = v
            else:
                zle()
            i += 2
        cemetery_hladat(pole, stran)
    elif portal == "cemetery" and co == "karta" and len(zvysok) == 1 and zvysok[0].isdigit():
        cemetery_karta(zvysok[0])
    elif portal == "pohrebiska" and co == "cintoriny" and len(zvysok) <= 1:
        pohrebiska_cintoriny(zvysok[0] if zvysok else None)
    elif portal == "pohrebiska" and co == "hladat" and len(zvysok) in (2, 3) and zvysok[0].isdigit() and zvysok[1].strip() \
            and zvysok[2:] in ([], ["--rodne"]):
        pohrebiska_hladat(zvysok[0], zvysok[1], len(zvysok) == 3)
    elif portal == "pohrebiska" and co == "hrob" and len(zvysok) == 1:
        pohrebiska_hrob(zvysok[0])
    else:
        zle()


if __name__ == "__main__":
    main(sys.argv[1:])
