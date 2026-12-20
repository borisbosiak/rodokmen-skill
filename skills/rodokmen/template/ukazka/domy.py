# UKÁZKOVÁ DATA – domy vymyšlené rodiny Novákových (jména, data, zápisy i mapy jsou smyšlené).
# Formát viz template/data/domy.py. Předci jsou zapsaní jen číslem k= – jméno a roky se vezmou z osoby.py.

D = {
    "holice-112": dict(
        adresa="Holice čp. 112",
        nazev="Kovárna",
        obec="Holice",
        druh="kovárna s obytným domem",
        st="doc",
        popis="Kovárna na kraji náměstí, kde kuli Ryšaví a po nich pět generací Nováků. Výheň vyhasla v roce 1944, "
              "dům ale v rodině zůstal.",
        lat=50.0668, lon=15.9851,
        parcela="st. 112 (ukázka)",
        cisla=[("1771", "čp. 112")],
        drzitele=[
            dict(k=258, od="asi 1761", do="1789", jak="po otci", st="prob",
                 note="Kdy kovárnu převzal, nevíme – rok podle jeho sňatku."),
            dict(k=128, od="1789", do="1822", jak="sňatkem s dcerou majitele (1786), po tchánově smrti",
                 st="doc", r=["holice_snatek_vaclav_novak_katerina_rysava_1786"]),
            dict(k=64, od="1822", do="1855", jak="po otci", st="doc"),
            dict(k=32, od="1855", do="1880", jak="po otci, který zemřel na choleru", st="doc",
                 r=["holice_snatek_jan_novak_marie_urbanova_1857"]),
            dict(k=16, od="1880", do="1921", jak="po otci", st="doc"),
            dict(k=8, od="1921", do="1944", jak="po otci", st="doc"),
            dict(k=4, od="1944", jak="po otci; kovárnu už neprovozoval", st="fam"),
        ],
        obyvatele=[
            dict(k=129, y="1764–1830", role="dcera kováře, pak manželka nového kováře", st="doc"),
            dict(k=65, od="1823", do="1870", role="manželka hospodáře", st="doc"),
            dict(k=33, od="1857", do="1905", role="manželka hospodáře", st="doc"),
            dict(k=17, od="1884", do="1930", role="manželka hospodáře", st="doc"),
            dict(k=9, od="1919", do="1972", role="manželka hospodáře", st="doc"),
            dict(n="kovářský tovaryš (jméno nečitelné)", od="1890", do="1890", role="podle sčítání 1890",
                 st="prob", note="Jen ze sčítacího archu; jméno nečitelné."),
        ],
        udalosti=[
            dict(rok="1786", text="Kovář ze sousední vsi se přiženil do kovárny.", st="doc",
                 r=["holice_snatek_vaclav_novak_katerina_rysava_1786"]),
            dict(rok="1855", text="Epidemie cholery; zemřel hospodář.", st="doc"),
            dict(rok="asi 1875", text="Do Holic přijela železnice; kovárna kove i kola vozů pro cukrovar.", st="fam"),
            dict(rok="1944", text="Výheň vyhasla – poslední kovář zemřel.", st="fam"),
        ],
        mapy=[
            dict(soubor="holice-112_stara.png", rok="asi 1840", nazev="Historická mapa (ukázka – kresba, ne skutečná mapa)",
                 zdroj="vymyšlená ukázka", vyrez="ukazka-112"),
            dict(soubor="holice-112_dnes.png", rok="dnes", nazev="Dnešní katastr (ukázka – kresba, ne skutečná mapa)",
                 zdroj="vymyšlená ukázka", vyrez="ukazka-112"),
        ],
        existencia=dict(stav="stoji", dokaz="Obrys domu na historické mapě se kryje s dnešní budovou na parcele; "
                                           "na dnešním katastru na ní stojí budova (ukázka).", datum="2026-12"),
        note="Ukázka. Pozemková kniha by doložila i převody, které matriky neukážou (reference/dom-sk.md).",
    ),
    "holice-41": dict(
        adresa="Holice čp. 41",
        obec="Holice",
        druh="selská usedlost",
        st="doc",
        popis="Statek rolnického rodu z matčiny strany.",
        lat=50.0655, lon=15.9880,
        cisla=[("1771", "čp. 41")],
        drzitele=[
            dict(k=40, od="asi 1858", do="1903", jak="po otci", st="prob"),
            dict(k=20, od="1903", do="1918", jak="po otci", st="doc"),
            dict(k=10, od="1918", do="1961", jak="po otci", st="doc", r=["holice_umrti_vaclav_kral_1961"]),
        ],
        obyvatele=[
            dict(k=41, od="1858", do="1906", role="manželka hospodáře", st="doc"),
            dict(k=21, od="1892", do="1943", role="manželka hospodáře", st="doc"),
            dict(k=11, od="1924", do="1980", role="manželka hospodáře", st="doc"),
        ],
        udalosti=[
            dict(rok="1952", text="Pole statku přešla do družstva.", st="fam"),
        ],
        existencia=dict(stav="nahradeny", dokaz="Podle rodiny statek zbořili v 70. letech; na parcele dnes stojí "
                                                "novější dům s jiným obrysem (ukázka).", datum="2026-12"),
    ),
}
