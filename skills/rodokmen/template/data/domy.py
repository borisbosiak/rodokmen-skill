# Domy, ve kterých předci žili (nepovinné). Každý dům dostane na webu vlastní stránku /dum/<klíč>/ s časovou
# osou držitelů a obyvatel, grafem „kdo tu kdy byl“ a porovnáním starých a dnešních map. Postup: reference/dom-sk.md.
# Upraveno ze skillu dejiny-domu (github.com/vzoha/dejiny-domu-skill, MIT).
#
# Stav doložení `st` jako u osob:  doc = přečteno v prameni (matrika, pozemková kniha, katastr, sčítání)
#   lit = z literatury (uveďte kde v `note`/`zdroj`)   prob = pravděpodobné   fam = od rodiny   unk = neznámé
# `r` = klíče zápisů z data/zaznamy.json, `k` = číslo osoby z data/osoby.py (propojí dům se stránkou předka).
# Roky jako text: "1786", "12. 5. 1811", "asi 1850", "1920–34" – web řadí podle prvního čtyřčíslí.
#
# "obec-cislo": dict(
#     adresa="Obec A č. 120",              # nadpis stránky; na Slovensku súpisné/orientačné („Hlavná 120/4, Obec A“)
#     nazev="U Nováků",                    # jméno domu po domácku (nepovinné)
#     obec="Obec A",
#     druh="kovárna",                      # roľnícky dom / chalupa / mlyn / krčma / kováčska dielňa…
#     st="doc",
#     popis="2–4 věty: co je to za dům a proč je pro rodinu důležitý.",
#     lat=48.1000, lon=18.2000,            # python3 -I tools/kataster_sk.py adresa "…" (SK) / tools/mista.py (CZ)
#     parcela="C 1234, k. ú. Obec A",      # z kataster_sk.py; list vlastníctva na web nedávejte (žijící vlastníci)
#     cisla=[("1784", "č. 45"), ("od 1850", "súp. č. 120")],   # čísla domu v čase (přečíslování!)
#     drzitele=[dict(n="Milan Novák", k=16, od="1786", do="1822", jak="sňatkem s dcerou majitele", st="doc", r=[…])],
#     obyvatele=[dict(n="Ema Malá", k=17, od="1786", do="1830", role="manželka hospodáře", y="1764–1830", st="doc")],
#     udalosti=[dict(rok="1855", text="Cholera; zemřel hospodář.", st="doc", r=[…], zdroj="")],
#     mapy=[dict(soubor="obec-cislo_hm3_1920_34.png", rok="1920–1934", nazev="3. vojenské mapování",
#                zdroj="ÚGKK SR, CC BY 4.0", url="", vyrez="48.10000,18.20000,250")],
#     existencia=dict(stav="stoji", dokaz="Obrys na mapě 1920–34 se kryje s dnešní budovou na parcele C 1234; "
#                     "súp. č. 120 dnes v katastru.", datum="2026-12", r=[]),
#                                          # stoji / asi_stoji / nahradeny / zaniknuty / nezname (dom-sk.md §4a)
#     note="rozpory, odkud údaje",
# ),
# Mapy leží ve složce mapy/ (ne v data/). Slovensko: python3 -I tools/domy.py mapy <klíč> je stáhne a vypíše řádky.
# Mapy se stejným `vyrez` (stejný střed a rozsah) jde na webu prolínat posuvníkem, ostatní jen vedle sebe.
# U předka stačí k= (jméno a roky života se vezmou z data/osoby.py), n= je pro lidi mimo rodokmen.
# Držitel bez `do` drží dům do příchodu dalšího; obyvatel bez `od`/`do` se řídí roky života `y`.
# Žijící lidé: jen jméno, bez dat narození a bez listu vlastnictví.

D = {
}
