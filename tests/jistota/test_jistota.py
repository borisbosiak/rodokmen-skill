"""Testy tools/jistota.py (stav, rok narození, osoby vícekrát) a tools/rozpory.py (kontrola rozporů).

Z kořene repozitáře:
  python3 -I tests/jistota/test_jistota.py
Nic nestahuje. Data jsou vymyšlená (rodina Novákových z Obce A).
"""
import importlib.util, json, os, subprocess, sys, tempfile, textwrap

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(REPO, "skills", "rodokmen", "tools")
sys.path.insert(0, TOOLS)
import jistota as J  # noqa: E402

vysledky = []


def ok(nazev, podminka, detail=""):
    vysledky.append(bool(podminka))
    print(("OK   " if podminka else "CHYBA"), nazev, "" if podminka else detail)


# ---------- stav ----------
ok("stav: doc", J.stav({"st": "doc"}) == "doc")
ok("stav: prob-low je skutečná hodnota", J.stav({"st": "prob-low"}) == "prob-low")
ok("stav: starý zápis (prob + značka)", J.stav({"st": "prob", "note": "Kmotři sedí (prob-low); soupeř nevyloučen."}) == "prob-low")
ok("stav: SPORNÉ = prob-low", J.stav({"st": "prob", "note": "SPORNÉ: dva Matějové"}) == "prob-low")
ok("stav: volná slova stav nemění", J.stav({"st": "prob", "note": "len možné spojenie"}) == "prob")
ok("stav: volná slova hlásí slabe_slovo", J.slabe_slovo({"st": "prob", "note": "len možné spojenie"}) == "len možné")
ok("stav: neznámý → unk", J.stav({"st": "xyz"}) == "unk" and J.stav({}) == "unk" and J.stav(None) == "unk")
ok("stav: plow (vnitřní klíč knihy) → prob-low", J.stav({"st": "plow"}) == "prob-low")
ok("stara_znacka", J.stara_znacka({"st": "prob", "note": "(prob-low)"}) and not J.stara_znacka({"st": "prob-low"}))

# ---------- rok narození ----------
P = {
    1: {"n": "Petr Novák", "y": "* 1980", "st": "fam"},
    2: {"n": "Milan Novák", "y": "1950–2010", "st": "doc"},
    4: {"n": "Ivan Novák", "y": "asi 1920–1990", "st": "doc"},
    8: {"n": "Oto Novák", "y": "", "st": "prob", "f": ["× 1905 Obec A, Ema Malá"]},
    16: {"n": "Viktor Novák", "y": "", "st": "prob", "f": []},
    32: {"n": "Rudolf Novák", "y": "? – před 1850", "st": "prob-low", "f": []},
    9: {"n": "Ema Malá", "y": "", "st": "fam", "f": ["* 12. 3. 1884 Obec A"]},
}
ok("rok: z y", J.rok_narodenia(2, P) == dict(rok=1950, asi=False, zaklad="údaj"))
ok("rok: asi z y", J.rok_narodenia(4, P)["asi"] is True and J.rok_narodenia(4, P)["rok"] == 1920)
ok("rok: z faktu *", J.rok_narodenia(9, P)["rok"] == 1884 and not J.rok_narodenia(9, P)["asi"])
ok("rok: ze sňatku − 25", J.rok_narodenia(8, P)["rok"] == 1880 and J.rok_narodenia(8, P)["asi"])
ok("rok: z dítěte − 30", J.rok_narodenia(16, P)["rok"] == 1850, J.rok_narodenia(16, P))
ok("rok: přes dvě generace", J.rok_narodenia(32, P)["rok"] == 1820, J.rok_narodenia(32, P))
ok("rok: „? – před 1850“ není rok narození", J.rok_explicitny(P[32]) == (None, False))
ok("najstarsi: s odhadem", J.najstarsi([2, 4, 8, 16, 32], P) == (1820, True, [32]))

# ---------- osoby vícekrát ----------
SAME = {40: 20, 80: 20, 41: 21}
ok("kanon", J.kanon(80, SAME) == 20 and J.kanon(20, SAME) == 20 and J.kanon(5, SAME) == 5)
ok("vyskyty", J.vyskyty(SAME) == {20: [20, 40, 80], 21: [21, 41]})
ok("pocet_vyskytu", J.pocet_vyskytu(80, SAME) == 3 and J.pocet_vyskytu(21, SAME) == 2 and J.pocet_vyskytu(5, SAME) == 1)
ok("kanon: smyčka nezamrzne", J.kanon(1, {1: 2, 2: 1}) in (1, 2))
# počet cest: dítě č. 4 je ve stromu dvakrát (alias 6 → 4, bez zapsaných rodičů) – jeho předci 8, 9, 16 tedy taky
PC = {1: {}, 2: {}, 3: {}, 4: {}, 5: {}, 8: {}, 9: {}, 16: {}, 7: {}}
SC = {6: 4}
pc = J.pocty_v_strome(PC, SC, 1)
ok("cesty: dítě dvakrát (vlastní alias)", pc[4] == 2, pc)
ok("cesty: jeho předci dvakrát i bez aliasu", pc[8] == 2 and pc[9] == 2 and pc[16] == 2, pc)
ok("cesty: ostatní jednou", pc[2] == 1 and pc[5] == 1 and pc[7] == 1, pc)
ok("cesty: od jiného ega", J.pocty_v_strome(PC, SC, 2).get(8) == 1 and J.pocty_v_strome(PC, SC, 3).get(8) == 1)
ok("cesty: alias se zapsanými rodiči se nepočítá dvakrát", J.pocty_v_strome({1: {}, 2: {}, 3: {}, 4: {}, 12: {}, 13: {}}, {6: 4}, 1).get(4) == 2
   and J.pocty_v_strome({1: {}, 2: {}, 3: {}, 4: {}, 12: {}, 13: {}}, {6: 4}, 1).get(12) == 1)
ok("pocet_vyskytu s P = cesty", J.pocet_vyskytu(16, SC, PC) == 2 and J.pocet_vyskytu(16, SC) == 1)
P2 = {1: {"n": "A", "y": "* 1980"}, 2: {"n": "B", "y": "1950–2000"}, 5: {"n": "C", "y": ""},
      10: {"n": "D", "y": "", "f": []}, 20: {"n": "E", "y": ""}}
ok("rok: přes alias potomka", J.rok_narodenia(20, P2, {20: 4})["rok"] in (1890, 1920), J.rok_narodenia(20, P2, {20: 4}))

# ---------- rozpory na vymyšleném projektu ----------
tmp = tempfile.mkdtemp(prefix="jistota_test_")
os.makedirs(os.path.join(tmp, "data"))
os.makedirs(os.path.join(tmp, "kniha", "texty", "rody"))
open(os.path.join(tmp, "data", "osoby.py"), "w", encoding="utf-8").write(textwrap.dedent('''
    P = {
     1: {"n": "Petr Novák", "y": "* 1990", "st": "fam", "f": ["* 1990 Obec A"], "note": "Žijící – údaje jen základní."},
     2: {"n": "Milan Novák", "y": "* 1960", "st": "fam", "f": ["* 1960 Obec A", "× 12. 5. 1985 Obec A, Ema Malá"]},
     3: {"n": "Ema Malá", "y": "* 1962", "st": "fam", "f": ["* 1962 Obec B"], "note": "Žijící – údaje jen základní."},
     4: {"n": "Ivan Novák", "y": "1930–2001", "st": "doc", "f": ["* 3. 4. 1930 Obec A", "× 1958 Obec A, Ema Malá st."], "r": ["krest_ivan_1930"]},
     5: {"n": "Zora Kovárová", "y": "1934–2010", "st": "fam", "f": ["* 1934 Obec B"], "r": ["scitani_obec_b_1940"]},
     8: {"n": "Oto Novák", "y": "1900–1970", "st": "prob", "f": ["* 1900 Obec A"], "note": "Sedí kmotři (prob-low)."},
     9: {"n": "Vera Malá", "y": "1905–1980", "st": "prob", "f": [], "note": "Len možné spojenie, vek nesedí."},
     16: {"n": "Viktor Novák", "y": "1870–1930", "st": "doc", "f": ["× 1899 Obec A, Vera Bielá"], "r": ["krest_ivan_1930"]},
     17: {"n": "Hana Hlavná", "y": "", "st": "prob", "f": ["× 1899 Obec A"]},
     32: {"n": "Rudolf Novák", "y": "", "st": "prob", "f": []},
     34: {"n": "Rudolf Novák", "y": "asi 1840", "st": "doc", "f": ["× 1868 Obec A"]},
     35: {"n": "Lea (Nová ?)", "y": "", "st": "doc", "f": []},
     33: {"n": "Lea Nová", "y": "", "st": "prob", "f": []},
    }
    SAME = {34: 32, 35: 33}
    SIDE = [
     dict(k=2, n="Sára Nováková (* 1988)", t="Sestra. Bývá na Hlavnej ulici v Obci C, manžel Ivo."),
     dict(k=2, n="Kamil Novák (* 1992)", t="Žijúci."),
    ]
'''))
json.dump([{"klic": "krest_ivan_1930", "druh": "N"}, {"klic": "scitani_obec_b_1940", "druh": "S"}],
          open(os.path.join(tmp, "data", "zaznamy.json"), "w", encoding="utf-8"))
json.dump({"4": "Ivan Novák sa narodil 5. apríla 1930 v Obci A. Pravdepodobne: otec bol kováč.",
           "8": "Oto Novák je v rodokmeni trikrát, lebo sa rody stretli.",
           "16": "Viktor Novák sa oženil dvakrát."},
          open(os.path.join(tmp, "kniha", "texty", "zivotopisy_1.json"), "w", encoding="utf-8"), ensure_ascii=False)
os.makedirs(os.path.join(tmp, "kniha", "texty", "pribehy"))
open(os.path.join(tmp, "kniha", "texty", "pribehy", "1.md"), "w", encoding="utf-8").write(
    "Rudolf a Lea ([[32|Rudolf]], [[33|Lea]]) sú našimi predkami až **štyrikrát**. "
    "[[34|Rudolf]] je v rodokmeni **dvakrát**. Viktor je v rodokmeni najmenej trikrát [[16|Viktor]].\n")
open(os.path.join(tmp, "kniha", "texty", "rody", "8.md"), "w", encoding="utf-8").write(
    "Najstarší doložený predok je [[17|Hana Hlavná]]. Doložený je aj [[16|Viktor]].\n")



def spust():
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "rozpory.py"), "--json"],
                       capture_output=True, text=True, encoding="utf-8", cwd=tmp)
    return r, json.loads(r.stdout or "[]")


# nastavení žijících: bez volby a při "udaje" se žijící nehlásí; při "jmeno" ano (SKILL.md pravidlo 7)
WEB = os.path.join(tmp, "data", "web.json")
_, bez = spust()
ok("žijící: bez nastavení se nehlásí", not [n for n in bez if n["druh"] == "ŽIJÍCÍ"], bez)
json.dump({"zijici": "udaje"}, open(WEB, "w", encoding="utf-8"))
_, udaje = spust()
ok("žijící: \"udaje\" se nehlásí", not [n for n in udaje if n["druh"] == "ŽIJÍCÍ"], udaje)
os.remove(WEB)
os.makedirs(os.path.join(tmp, "kniha"), exist_ok=True)
json.dump({"zijuci": "meno", "varianty": {}}, open(os.path.join(tmp, "kniha", "varianty.json"), "w", encoding="utf-8"))
_, z_knihy = spust()
ok("žijící: volba z kniha/varianty.json (\"meno\")", [n for n in z_knihy if n["druh"] == "ŽIJÍCÍ"], z_knihy)
os.remove(os.path.join(tmp, "kniha", "varianty.json"))
json.dump({"zijici": "jmeno"}, open(WEB, "w", encoding="utf-8"))

r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "rozpory.py"), "--json"],
                   capture_output=True, text=True, encoding="utf-8", cwd=tmp)
try:
    nalezy = json.loads(r.stdout)
except ValueError:
    nalezy = []
    ok("rozpory: JSON", False, r.stdout[-500:] + r.stderr[-500:])
txt = "\n".join(f"{n['druh']}|{n['oprava']}|{n['text']}" for n in nalezy)


def ma(nazev, *kusy, oprava=None):
    hit = [n for n in nalezy if all(k in n["text"] for k in kusy) and (oprava is None or n["oprava"] == oprava)]
    ok(f"rozpory: {nazev}", hit, txt)


def nema(nazev, *kusy):
    ok(f"rozpory: {nazev}", not [n for n in nalezy if all(k in n["text"] for k in kusy)], txt)


ok("rozpory: návratový kód 1 (je co opravit)", r.returncode == 1, r.stderr[-300:])
ma("SAME různý stav", "č. 34 (alias) má stav doc", "č. 32 prob", oprava=True)
ma("SAME sňatek jen u aliasu", "jen u aliasu č. 34")
ma("SAME nejisté jméno", "č. 35 „Lea (Nová ?)“")
ma("STAV starý zápis prob-low", "starý zápis prob-low", "č. 8")
ma("STAV slabé slovo", "č. 9 je prob", "Len možné")
ma("STAV fam se zápisem → možná doc", "č. 5 je fam", "scitani_obec_b_1940")
ma("ROK nejstarší bez roku", "nejstarší předci nemají rok", "č. 32, 33 (asi 1840")
ma("ŽIJÍCÍ fakta navíc", "č. 2 žije", "× 12. 5. 1985", oprava=True)
ma("ŽIJÍCÍ chybí poznámka", "č. 2 je podle let asi žijící")
nema("ŽIJÍCÍ: stejné jméno, sňatek před narozením žijící osoby se nehlásí", "č. 4: „× 1958")
ma("ŽIJÍCÍ SIDE s podrobnostmi", "SIDE „Sára Nováková (* 1988)“", oprava=True)
nema("ŽIJÍCÍ SIDE jen „Žijúci.“ je v pořádku", "Kamil Novák (* 1992)“ (k=2) žije")
ma("KNIHA ✓ a Pravdepodobne", "č. 4: osoba je doc", oprava=True)
ma("KNIHA jiný den narození", "narození 5. 4. 1930, v datech 3. 4. 1930", oprava=True)
ma("KNIHA trikrát vs data", "č. 8: text říká „trikrát“, v datech je 1×", oprava=True)
nema("KNIHA „oženil sa dvakrát“ se nehlásí", "č. 16: text říká")
ma("KNIHA doložený u prob", "„doložený“ u č. 17, který je prob", oprava=True)
nema("KNIHA doložený u doc se nehlásí", "„doložený“ u č. 16")
ma("KNIHA příběh: „až **štyrikrát**“ vs data", "pribehy/1.md: text říká „štyrikrát“", oprava=True)
nema("KNIHA příběh: „**dvakrát**“ u aliasu 34→32 sedí", "pribehy/1.md: text říká „dvakrát“")
nema("KNIHA příběh: „najmenej trikrát“ se nekontroluje", "pribehy/1.md: text říká „trikrát“")

# kontrola.py spouští rozpory na konci
ok("kontrola.py volá rozpory.py", "rozpory.py" in open(os.path.join(TOOLS, "kontrola.py"), encoding="utf-8").read())
ok("kniha.py volá rozpory.py", "rozpory.py" in open(os.path.join(TOOLS, "kniha.py"), encoding="utf-8").read())

# kniha.py ani export nesmí stav hádat ze slov
for f in ("kniha.py", "export_web.py", "fan_chart.py", "ged_export.py"):
    src = open(os.path.join(TOOLS, f), encoding="utf-8").read()
    ok(f"{f}: stav přes jistota.py", "jistota" in src and "málo jist" not in src.split("TX =")[0] if "TX =" in src else "jistota" in src)

print(f"\n{sum(vysledky)}/{len(vysledky)} v pořádku")
sys.exit(0 if all(vysledky) else 1)
