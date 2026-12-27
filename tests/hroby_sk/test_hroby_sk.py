"""Testy tools/hroby_sk.py (virtualnycintorin.sk, cemetery.sk, pohrebiska.sk).

Z koreňa repozitára:  python3 -I tests/hroby_sk/test_hroby_sk.py
Nič nesťahuje: odpovede portálov sú v teste (skutočný tvar HTML, vymyslení ľudia a obce), get() sa nahradí.
"""
import importlib.util, os, sys, tempfile, unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest import mock

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(REPO, "skills", "rodokmen", "tools")
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="hroby_slusne_")   # brzda nesiaha na skutočný stav
sys.path.insert(0, TOOLS)
spec = importlib.util.spec_from_file_location("hroby_sk", os.path.join(TOOLS, "hroby_sk.py"))
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)

VC = ('<input name="s"><section id="vysledky"><table><thead><tr><th>Mesto/Obec</th></tr></thead><tbody>'
      '<tr><td><a href="/zosnuli/11?s=Novak" title="x">Obec A - Cintor&#237;n</a></td><td><a href="/okres/1">Okres Alf&#225;</a></td>'
      '<td>120</td><td>3</td><td class="poslzm">1.1.2020</td></tr>'
      '<tr><td><a href="/zosnuli/12?s=Novak">Obec B - Dol&#253;</a></td><td><a href="/okres/2">Beta</a></td>'
      '<td>80</td><td>1</td><td class="poslzm">-</td></tr></tbody></table></section>')
VC_NIC = '<section id="vysledky"><p>Ľutujeme, zosnulý s daným menom nebol nájdený.</p></section>'
VC_OBEC = ('<section id="vysledky"><table><tbody>'
           '<tr><td><a href="/cintorin/21">Obec A - Cintorín</a></td><td>00000</td><td><a href="/okres/1">Alfá</a></td><td>120</td><td>300</td><td>1.1.2020</td></tr>'
           '<tr><td><a href="/cintorin/22">Obec A - Beta</a></td><td>00000</td><td><a href="/okres/1">Alfá</a></td><td>-</td><td>-</td><td>-</td></tr>'
           '</tbody></table></section>')


def cem_riadok(cid, meno, vek, miesto, datum):
    return (f'<tr class="core" style=""> \n<td style="padding-left: 5px;"><a href="?gr_id={cid}&amp;pid=620">{meno}</a></td>\n'
            f'<td class="cent">{vek}</td>\n<td style="padding-left: 5px;">{miesto}</td>\n<td>{datum}</td>\n<td class="cent">&nbsp;</td></tr>')


CEM1 = ('<div>počet nájdených <b>Novak</b> : 3</div><table>' + cem_riadok(1, "Novák Xaver", 78, "Mesto A - Krematórium", "23.04.2003")
        + cem_riadok(2, "Nováková Zoja", 0, "Obec B", "00.05.1987")
        + '</table><A HREF="?pid=640&amp;s=1&amp;t=QUJD=="><img src="__inc/__images/sipka_prava.gif" width=70></a>')
CEM2 = '<table>' + cem_riadok(3, "Novák Oldo", 5, "Obec C", "00.00.1933") + '</table><img src="sipka_prava.gif">'
CEM_KARTA = ('<table><tr><td class="fial1" colspan=2><span class="t">&nbsp;ID 1</span></td><td class="core">titul:</td><td class="core"><span class="t">&nbsp;</span></td>'
             '<td class="core">priezvisko:</td><td class="core"><span class="t">Nováková</span></td></tr>'
             '<tr><td colspan=3>meno:</td><td><span class="t">Zoja</span></td><td>rodné priezvisko:</td><td><span class="t">Malá</span></td></tr>'
             '<tr><td colspan=3>dátum úmrtia:</td><td>&nbsp;</td><td>vek:</td><td><span>0</span></td></tr>'
             '<tr><td colspan=3>dátum pohrebu-kremácie:</td><td>00.05.1987</td><td>miesto pochovania:</td><td>Obec B</td></tr>'
             '<tr><td colspan=2>zdroj:</td><td colspan=4>Denník</td></tr></table>')

PH_KRAJ = ('<td><a href="vyhladanie.jsp?plocha=7" class="ax" target="main">\n Obec A</a>&nbsp;(AA)&nbsp;</td>'
           '<td><a href="vyhladanie.jsp?plocha=8" class="ax" target="main">\n Test</a>&nbsp;(AA)&nbsp;</td>')
PH_HLADAT = ("<SCRIPT>function detail(i,p) {}</SCRIPT><table><tr class=\"trh\"><td>Meno</td></tr>"
             "<tr onmouseout=\"x\">\n<td class=\"tds\">Zoja&nbsp;</td>\n<td class=\"tds\">Nováková &nbsp;</td>\n<td class=\"tds\"> &nbsp;</td>\n"
             "<td class=\"tds\">Malá &nbsp;</td>\n<td class=\"tdc\" align=\"center\" onclick=\"detail('5','7');\">info</td></tr></table>")


def ph_osoba(meno, priezvisko, rodne, nar, umr, pohreb):
    return (f"<tr><td>Meno:</td><td>{meno}</td><td>Dát-nar.:</td><td>{nar}</td><td>Miesto-nar.:</td><td></td></tr>"
            f"<tr><td>Priezvisko:</td><td>{priezvisko} &nbsp;</td><td>Dát-úmrtia:</td><td>{umr}</td><td>&nbsp;&nbsp;Miesto-úmrt.:</td><td></td></tr>"
            f"<tr><td>Rodné:</td><td>{rodne}</td><td>&nbsp;Dát-pohrebu:</td><td>{pohreb}</td></tr>")


PH_HROB = ("<body><table><tr><td>HM:</td><td>A ( 0 , 0 ) 5</td></tr>" + ph_osoba("Xaver", "Novák", "", "1.2.1900", "3.4.1970", "5.4.1970")
           + ph_osoba("Zoja", "Nováková", "Malá", "6.7.1940", "", "")
           + "<tr><td>Nájomca:</td><td>Tajný Nájomník</td></tr><tr><td>Cís-zmluvy:</td><td>Z999</td><td>Zapl-do:</td><td>2031</td></tr></table></body>")


def spust(argv, *odpovede):
    """Spustí nástroj s pripravenými odpoveďami; vráti (stdout, stderr, dopyty, ukončenie)."""
    dopyty, fronta, out, err, kod = [], list(odpovede), StringIO(), StringIO(), None

    def fake_get(url, data=None, kodovanie="utf-8"):
        dopyty.append((url, data))
        return fronta.pop(0)

    with mock.patch.object(h, "get", fake_get), redirect_stdout(out), redirect_stderr(err):
        try:
            h.main(argv)
        except SystemExit as e:
            kod = str(e.code)
    return out.getvalue(), err.getvalue(), dopyty, kod


class Virtualny(unittest.TestCase):
    def test_vypise_cintoriny_pocty_a_odkaz_do_prehliadaca(self):
        out, err, dopyty, _ = spust(["virtualny", "hladat", "J Novák", "--rodne"], VC)
        self.assertEqual(dopyty, [("https://www.virtualnycintorin.sk/hladajz?s=J+Nov%C3%A1k&r=1", None)])
        self.assertEqual(out.splitlines()[0], "Obec A - Cintorín | okres Okres Alfá | nájdených 3 (hrobov v cintoríne 120) | "
                                              "https://www.virtualnycintorin.sk/zosnuli/11?s=J+Nov%C3%A1k&r=1")
        self.assertIn("v prehliadači", err)

    def test_okres_bez_diakritiky_a_mimo_okresu(self):
        out, _, _, _ = spust(["virtualny", "hladat", "Novák", "--okres", "béta"], VC)
        self.assertEqual([r.split(" |")[0] for r in out.splitlines()], ["Obec B - Dolý"])
        out, err, _, _ = spust(["virtualny", "hladat", "Novák", "--okres", "Tretí"], VC)
        self.assertEqual(out, "")
        self.assertIn("inde na Slovensku 2", err)

    def test_prazdny_vysledok_a_zmenena_stranka(self):
        self.assertIn("Nič nenájdené", spust(["virtualny", "hladat", "Novák"], VC_NIC)[1])
        self.assertIn("neočakávanú", spust(["virtualny", "hladat", "Novák"], "<html>údržba</html>")[3])
        self.assertIn("neočakávanú", spust(["virtualny", "hladat", "Novák"], '<section id="vysledky">iné</section>')[3])

    def test_obec_bez_udajov(self):
        r = spust(["virtualny", "obec", "Obec A"], VC_OBEC)[0].splitlines()
        self.assertIn("hrobov 120, zosnulých 300", r[0])
        self.assertIn("bez údajov", r[1])

    def test_brzda_nepusti_stranky_ludi_a_hrobov(self):
        for cesta in ("/zosnuli/11?s=x", "/hrob/5", "/obec/3", "/pdf/1", "/hladajz/../hrob/5"):
            with redirect_stderr(StringIO()) as e, self.assertRaises(SystemExit) as x:
                h.slusne.zakaz("www.virtualnycintorin.sk", "https://www.virtualnycintorin.sk" + cesta)
            self.assertEqual(x.exception.code, h.slusne.KOD, cesta)
            self.assertIn("robots.txt", e.getvalue())
        for cesta in ("/hladajz?s=Novak", "/hladaj?s=x", "/robots.txt", "/"):
            h.slusne.zakaz("www.virtualnycintorin.sk", "https://www.virtualnycintorin.sk" + cesta)


class Cemetery(unittest.TestCase):
    def test_hlada_a_ide_na_dalsiu_stranu(self):
        out, err, dopyty, _ = spust(["cemetery", "hladat", "--priezvisko", "Novak", "--umrtie-od", "1930"], CEM1, CEM2)
        self.assertEqual(out.splitlines(), ["Novák Xaver | 78 r. | Mesto A - Krematórium | pohreb 23. 4. 2003 | karta 1",
                                            "Nováková Zoja | vek ? | Obec B | pohreb ?. 5. 1987 | karta 2",
                                            "Novák Oldo | 5 r. | Obec C | pohreb 1933 | karta 3"])
        self.assertEqual((dopyty[0][1]["gr_surname"], dopyty[0][1]["gr_datedeath1"], dopyty[0][1]["pid"]), ("Novak", "1930", "640"))
        self.assertEqual(dopyty[1], ("https://www.cemetery.sk/?pid=640&s=1&t=QUJD==", None))
        self.assertEqual(err, "")

    def test_povie_ze_je_zaznamov_viac(self):
        out, err, dopyty, _ = spust(["cemetery", "hladat", "--priezvisko", "Novak", "--stran", "1"], CEM1)
        self.assertEqual(len(dopyty), 1)
        self.assertIn("celkom 3 záznamov, vypísaných 2", err)

    def test_nic_a_zmenena_stranka(self):
        self.assertIn("Nič nenájdené", spust(["cemetery", "hladat", "--meno", "X"], "<p>počet nájdených : 0</p>")[1])
        self.assertIn("neočakávanú", spust(["cemetery", "hladat", "--meno", "X"], "<p>údržba</p>")[3])

    def test_karta(self):
        out = spust(["cemetery", "karta", "2"], CEM_KARTA)[0]
        self.assertEqual(out.splitlines(), ["priezvisko: Nováková", "meno: Zoja", "rodné priezvisko: Malá",
                                            "dátum pohrebu-kremácie: ?. 5. 1987", "miesto pochovania: Obec B", "zdroj: Denník",
                                            "odkaz: https://www.cemetery.sk/?gr_id=2&pid=620"])
        self.assertIn("nenašla", spust(["cemetery", "karta", "9"], "<table></table>")[3])


class Pohrebiska(unittest.TestCase):
    def test_cintoriny_bez_skusobneho_zaznamu(self):
        self.assertEqual(spust(["pohrebiska", "cintoriny", "ba"], PH_KRAJ)[0], "7 | Obec A | okres AA | kraj BA\n")
        self.assertIn("Neznámy kraj", spust(["pohrebiska", "cintoriny", "XX"])[3])

    def test_hladat_posle_najviac_7_pismen(self):
        out, _, dopyty, _ = spust(["pohrebiska", "hladat", "7", "Nováková"], PH_HLADAT)
        self.assertEqual(out, "Zoja Nováková (rod. Malá) | hrob 7:5\n")
        self.assertEqual(dopyty[0][1], {"plocha": "7", "fil1": "Novákov", "fil2": ""})
        self.assertEqual(spust(["pohrebiska", "hladat", "7", "Malá", "--rodne"], PH_HLADAT)[2][0][1],
                         {"plocha": "7", "fil1": "", "fil2": "Malá"})

    def test_hrob_nikdy_nevypise_najomcu(self):
        out, err, _, _ = spust(["pohrebiska", "hrob", "7:5"], PH_HROB)
        self.assertIn("pochovaní (2)", out)
        self.assertIn("- Xaver Novák | * 1.2.1900 | † 3.4.1970 | pohreb 5.4.1970", out)
        self.assertIn("- Zoja Nováková (rod. Malá) | * 6.7.1940 | † ? | BEZ DÁTUMU ÚMRTIA – môže ešte žiť", out)
        for tajne in ("Tajný", "Nájomník", "Z999", "2031"):
            self.assertNotIn(tajne, out + err)

    def test_prazdny_hrob(self):
        self.assertIn("nepodarilo", spust(["pohrebiska", "hrob", "7:9"], "<body><table></table></body>")[3])


class Argumenty(unittest.TestCase):
    def test_zle_argumenty_ukazu_navod_a_nic_neposlu(self):
        for argv in ([], ["virtualny"], ["virtualny", "hladat"], ["virtualny", "hladat", "Novák", "--xx"], ["cemetery", "hladat", "--priezvisko"],
                     ["cemetery", "hladat", "--umrtie-od", "19x"], ["cemetery", "karta", "abc"], ["pohrebiska", "hladat", "Obec", "Novák"], ["iny", "hladat", "x"]):
            _, _, dopyty, kod = spust(argv)
            self.assertIn("Použitie", kod or "", argv)
            self.assertEqual(dopyty, [])


if __name__ == "__main__":
    unittest.main()
