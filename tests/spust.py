#!/usr/bin/env python3
"""Spustí všechny testy naráz, každý s argumentem, který má mít, a vypíše souhrn.

Z kořene repozitáře:
  python3 -I tests/spust.py            všechny
  python3 -I tests/spust.py web verze  jen soubory, jejichž cesta obsahuje některé z těch slov
Kód 1, když některý test neprojde. PŘESKOČENO = počítač ho neumí spustit (důvod je vypsaný), není to úspěch.
Testy brzdy měří rozestupy v sekundách, proto běží až po ostatních a po jednom.
"""
import concurrent.futures as cf, glob, os, socket, subprocess, sys, tempfile, time

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL, TOOLS = "skills/rodokmen", "skills/rodokmen/tools"
ARG = {"tests/anno/test_ztraty.py": TOOLS, "tests/brzda/test_brzda.py": TOOLS + "/slusne.py",
       "tests/brzda/test_curl.py": TOOLS + "/slusne.py", "tests/brzda/test_mezipamet.py": TOOLS,
       "tests/brzda/test_prohlizec.py": TOOLS, "tests/folio/test_folio.py": TOOLS,
       "tests/kontrola/test_cisla.py": TOOLS + "/kontrola.py", "tests/kontrola/test_pohlavi.py": TOOLS + "/kontrola.py",
       "tests/mapa/test_sloupce.py": TOOLS, "tests/portafontium/test_amtsbuch.py": TOOLS,
       "tests/portafontium/test_obec.py": TOOLS, "tests/portafontium/test_scitani.py": TOOLS,
       "tests/vyrez/test_kontrast.py": TOOLS, "tests/zayt/test_zayt.py": TOOLS}
BEZ_ARGUMENTU = {"arolsen", "brno", "cintoriny", "domy", "drobne", "ebadatelna", "ged_import", "gedcom", "hroby_sk", "jistota",
                 "kataster_sk", "mauthausen", "mista", "obeti", "roky", "souhlas"}
PRES_BRZDU = {"tests/brzda/test_brzda.py", "tests/brzda/test_hlidac.py", "tests/brzda/test_mezipamet.py"}
ADRESA = {"tests/brzda/test_brzda.py": "127.0.0.2", "tests/brzda/test_mezipamet.py": "127.0.0.2",
          "tests/verze/test_verze.py": "127.0.0.1", "tests/web/test_cloudflare.py": "127.0.0.1",
          "tests/web/test_overit.py": "127.0.0.1"}   # adresa, na které si test pustí místní server


def nejde(adresa):
    """Proč na adrese nejde pustit místní server; None, když to jde."""
    try:
        with socket.socket() as s:
            s.bind((adresa, 0))
        return None
    except PermissionError:
        return "sandbox zakazuje místní porty (Claude Code: sandbox.network.allowLocalBinding)"
    except OSError:
        return f"počítač nemá adresu {adresa} (macOS: sudo ifconfig lo0 alias 127.0.0.2, totéž pro 127.0.0.3 až .5)"


def argumenty(test):
    if test in ARG:
        return [ARG[test]]
    bez = test.split("/")[1] in BEZ_ARGUMENTU or test in ("tests/mapa/test_mapa.py", "tests/kontrola/test_denik.py")
    return [] if bez else [SKILL]


def spust(test):
    if test in ADRESA:
        proc = nejde(ADRESA[test])
        if proc:
            return test, None, proc, 0.0
    t0 = time.time()
    prostredi = dict(os.environ, SLUSNE_STAV=tempfile.mkdtemp(prefix="t_brzda_"),
                     RODOKMEN_SNIMKY=tempfile.mkdtemp(prefix="t_snimky_"))   # ne skutečná brzda a mezipaměť
    obal = [TOOLS + "/slusne.py"] if test in PRES_BRZDU else []
    try:
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", *obal, test, *argumenty(test)], cwd=REPO, env=prostredi,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=600)
        return test, r.returncode, r.stdout + r.stderr, time.time() - t0
    except subprocess.TimeoutExpired:
        return test, 124, "VYPRŠEL ČAS (600 s)", time.time() - t0


def main():
    cesty = glob.glob(os.path.join(REPO, "tests", "*", "test_*.py"))
    testy = sorted(os.path.relpath(p, REPO).replace(os.sep, "/") for p in cesty)
    if sys.argv[1:]:
        testy = [t for t in testy if any(a in t for a in sys.argv[1:])]
    merici = [t for t in testy if t.startswith("tests/brzda/")]
    with cf.ThreadPoolExecutor(min(6, os.cpu_count() or 2)) as ex:
        vysl = list(ex.map(spust, [t for t in testy if t not in merici]))
    vysl += [spust(t) for t in merici]
    for test, kod, out, s in sorted(vysl, key=lambda v: v[0]):
        radky = [r for r in out.splitlines() if r.strip()]
        stav = "PŘESKOČENO" if kod is None else "OK" if kod == 0 else f"CHYBA ({kod})"
        print(f"{stav:11} {test}  {s:.0f} s  {radky[-1][:110] if radky else ''}")
    spatne = [v for v in vysl if v[1]]
    for test, kod, out, _ in spatne:
        if len(out) > 14000:   # začátek i konec
            out = out[:5000] + "\n[…]\n" + out[-8000:]
        print(f"\n===== {test} (kód {kod})\n{out}")
    souhrn = (f"{sum(v[1] == 0 for v in vysl)} prošlo, {len(spatne)} neprošlo, "
              f"{sum(v[1] is None for v in vysl)} přeskočeno z {len(vysl)} souborů")
    print("\n" + souhrn)
    if os.environ.get("GITHUB_ACTIONS"):   # souhrn je vidět na stránce běhu i bez otevření záznamu
        print(f"::notice title=Testy::{souhrn}" + "".join(f"; {v[0]}" for v in spatne))
    return 1 if spatne or not vysl else 0


if __name__ == "__main__":
    sys.exit(main())
