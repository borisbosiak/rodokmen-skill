# House history in Slovakia (house mode)

Use this when the user asks about a **house** rather than a person: who built it, who owned it, who lived there,
what stood there before. It complements `sources-sk-hu.md` (people) and `archive-requests.md` (letters). Access
rules come from `access-policy.md`; where a date or fee below says *recheck*, verify it before quoting it to the
user or in a letter.

Idea from the Czech house-history skill *dejiny-domu* (vzoha/dejiny-domu-skill, MIT), adapted to Slovak and
Hungarian sources.

## 1. Anchor on the parcel, not the house number

House numbers in Upper Hungary are unreliable across time:
- **Conscription numbers** were painted on houses from **1 Nov 1784** and **revoked in Jan 1790**; registers
  record them only sporadically afterwards (*recheck* for the county).
- Villages and towns were **renumbered** several times in the 19th and 20th centuries; a 1930 census number
  often differs from today's *súpisné číslo* (documented mismatches exist).
- Today's address has two numbers: **súpisné** (register number, unique in the municipality) and **orientačné**
  (street number). Written together as `súpisné/orientačné`, e.g. `120/5`.

The **parcel number** and its **cadastral territory (k. ú.)** are the stable key. Work backwards parcel by
parcel; use house numbers only to cross into censuses and parish registers of the same era.

## 2. Today: address → parcel → title sheet

```
python3 -I tools/kataster_sk.py adresa "Hlavná 120, Obec A"
```
gives the position, *súpisné/orientačné* (from OpenStreetMap, when mapped), the **register C parcel** (today's
surveyed parcel), any **register E parcel** (older land-book parcel not yet surveyed anew) and the **LV number**
(*list vlastníctva*, title sheet). Then:
- open the LV on **katasterportal.sk** (free view). It lists **today's owners by name**.
- **Privacy:** LV owners and anyone living in the house are usually living people. Their names go only into local
  notes (`data/`), never on the web or into the book, unless the user decides otherwise for a deceased owner.
- `kataster_sk.py bod LAT LON` when the address is unknown to OpenStreetMap: find the point in the ZBGIS map
  viewer (browser) and copy the coordinates.
- `kataster_sk.py firmy "<obec>" "<ulica>" [číslo]` lists **firms, co-operatives and associations** seated at the
  address, with name changes and dates back to the 1950s–70s (Register právnických osôb, CC BY 4.0). Sole
  traders and farmers (natural persons) are hidden unless `--aj-osoby`; keep those local only.

The ZBGIS address-point service (`RA_Adresne_body`, field `PROPERTYREGISTRATIONNUMBER` = súpisné číslo) is the
official source, but scripted queries get a "veľký počet dopytov" page or HTTP 503: treat that as a block
(`access-policy.md` §1.3) and use the browser viewer instead.

## 3. The owner chain, newest to oldest

| Era | Record | Where | Notes |
|---|---|---|---|
| 1990s → today | **Kataster nehnuteľností**: LV, parcel, deed collection (*zbierka listín*) | Okresný úrad, katastrálny odbor of the district; LV online | Deeds give previous owners and the legal reason (inheritance, sale). |
| 1990s–2000s | **ROEP** files (*register obnovenej evidencie pozemkov*, Act 180/1995) | Same office | Reconstructed ownership, often with inheritance chains back to the land book. |
| 1964–1990s | **Evidencia nehnuteľností** | Same office | Built after the gap; co-operative use often recorded instead of ownership. |
| 1950–1964 | **Gap**: transfers often not recorded | — | Notarial and court files, co-operative records, family papers fill it. |
| 1945–1951 | **Confiscations** under SNR decree **104/1945** (Hungarian, German, "traitor" property) | SNA, fond *Povereníctvo pôdohospodárstva a pozemkovej reformy 1945–51*; district files at ŠA | Lists by village; names of former owners. |
| 1850s–1950 | **Land book** (*pozemková kniha*, PKV = *pozemkovoknižná vložka*) and its **deed collection** | District cadastral office (older books sometimes at ŠA) | Each vložka lists parcels, owners (B-sheet) and charges (C-sheet). Copies are charged; a 2014 fee sheet said **8 € per started 20 parcels** (*recheck*). Written request. |
| 1850s–1880s | **Hungarian cadastral survey**: original maps **1:2880** and the written **operát** (parcel protocols, **house-owner lists**) | **ÚAGK** (Ústredný archív geodézie a kartografie, GKÚ Bratislava) | Reading room, paid copies. The house-owner list links **house number ↔ parcel ↔ owner** for the survey year. |
| 1904–1913 | State copies of cadastral maps (Hungaricana **S 76**, about 800 Slovak villages, mostly Nyitra, Pozsony, Zemplén) | Hungaricana, browser | Publishing needs MNL permission; private site with a source line per `sources-sk-hu.md` §5. |
| 1877–1908 | **Cadastral documents of the village** (MNL OL **S 79 – No. <village>/1–12**): cadastral land book (*katasteri telekkönyv*, about 1880: parcel, owner, residence, **owner's house number** *házszám*, areas), **alphabetical owner index** (*betűsoros névjegyzék*: name, house number, parcels), owner-sheet summaries (1885, 1890), yearly change lists (1890s–1908) | Hungaricana (search "<village> katasteri telekkönyve" or the Hungarian village name; `kataster_sk.py odkazy`). **Only some items are scanned**: the item page shows "[N images]"; without it there is no scan (order from MNL). | Read the **alphabetical index first** (fastest: every landowner with his house number). The house number is the **owner's** house, not the building on the parcel, and the lists hold **landowners only**: a lodger's or tenant's house is missing even if the number existed. A nickname like *újházi* ("of the new house") marks recently built houses. The 1908 item is often only a list of that year's changes. Read slowly (≥ 10 s per image); publishing needs MNL permission. |
| 1940 | **Census overview form** (*Prehľad sčítacieho obvodu*): one row per house number with **the owner's name**, number of flats and people, remarks (e.g. "house pulled down, the owner built elsewhere") | Slovakiana, among the sheets of the village (address "-, -/-"; two sides – side 2 has the higher numbers) | The quickest "who owned number N in 1940" and "did it still stand". Only for territory that belonged to Slovakia in 1940 (not the southern areas annexed to Hungary 1938–45). |
| 1869, 1880–1910 | Censuses by house number | FamilySearch / ŠA | House number of that era → match via the cadastral owner list. |
| 1828 | Conscription (MNL N 26) | MNL AdatbázisokOnline | Heads of household, holding size; no parcels. |
| 1700s–1848 | **Estate** (*panstvo*) records: urbaria, tenant lists, house rolls | ŠA / SNA estate fonds; finding aids as PDF on minv.sk | Search the fond of the landlord of that village. |
| before 1851 | **Land books of mining-chamber villages** (*Pozemková kniha obce …* / *Grundbuch für …*) and miners' rolls (*Knappschaftsbuch*, with index) in the fonds of the mining chambers | Slovenský banský archív, Banská Štiavnica; inventories as PDF on minv.sk (search "Pozemkové knihy" in the inventory of the chamber) | Holders of houses in chamber (mining) settlements before the state land book; often undated (s. d.); on site or scans on order. |
| about 1779–1830 | **Estate forest survey maps** (MNL OL **S 14**, *Erdőtérképek*), often with a **village plan with houses drawn** (*házakkal jelölt településrajz*), mill, roads | Hungaricana catalogue; many records have **no scans** → order a scan from MNL | The oldest picture of the village's houses for some estates. Other MNL map fonds (S 11, S 12, S 16 …) have the same kind of plans; search the phrase. |
| 1767–1771 | **Urbarial tables** (Maria Theresa) | Hungaricana | Tenants and holding size; **no house numbers**. |

Ask the cheapest question first (`archive-requests.md` §3): one district-office request for the LV history,
vložka and deed collection usually reaches back to the 1850s–1890s in one step.

## 4. Maps for the house page

| Map | How | Licence / use |
|---|---|---|
| Today's cadastre (registers C and E) | `domy.py mapy <key>` (or `kataster_sk.py mapa LAT LON --uloz pracovni/mapy`) | ÚGKK SR, CC BY 4.0 – source line |
| 3rd military survey, revised **1920–34** (ZBGIS layer HM_III_VM) | same command | ÚGKK SR, CC BY 4.0 – source line |
| 1st–3rd military surveys, 1850s cadastre (Mapire / Hungaricana) | browser | Private site: source line (`sources-sk-hu.md` §5) |
| Historical orthophoto **1949–52** (HOFM) | viewer only: mapy.tuzvo.sk/hofm (`kataster_sk.py ortofoto` prints the link) | **Licensed: no reuse on the public internet**; describe it, don't copy it |
| Today's orthophoto (ZBGIS) | `kataster_sk.py ortofoto LAT LON --uloz mapy/`, also in `mapa` / `domy.py mapy` | ÚGKK SR / GKÚ, CC BY 4.0 – source line |
| Orthophoto cycles 2017–2025 | ZBGIS viewer | ÚGKK SR |
| **Town plans of the 1900s–1960s** with street indexes (HM HIM, signature **G I h**, e.g. "<town> város <year>. évi állapot szerint") | Hungaricana, browser (`kataster_sk.py odkazy` builds the search) | Match an old street name to today's street by position, direction and cross streets. In the street index **the letter is the grid row, the number the grid column** (numbers along the top edge). The Hungaricana viewer takes `bbox=x1,y1,x2,y2` (image units) in the URL: jump to a window instead of scrolling (fewer tile requests). Houses are often not numbered on these plans. Publishing needs the holder's permission |
| Estate village plans with houses (MNL OL S 14 and others, about 1780–1830) | Hungaricana catalogue, scan on order | As above |

Put the same cut-out (same centre and radius) side by side: today's parcel, the 1920s map, the 1850s map. The
1850s house-owner list plus the 1850s map is usually the oldest place where *this* house can be shown.

## 4a. Does the house still exist?

Answer this for every house before you write its page. Evidence, strongest first:

1. **The old súpisné číslo today.** `kataster_sk.py supisne "<obec>" <číslo>` finds the building that carries the
   number now (OpenStreetMap's register-of-addresses import, Nominatim as fallback). It prints the position, the
   parcel in register C and whether a building stands on it. It returns the **building and parcel only, never
   owners**; don't add owner names from katasterportal to notes that go on the web. Check the hit in the ZBGIS map
   client (cadastre layer) in the browser. A match is strong but not final:
   - **Ask two questions apart.** A: is today's number N the same plot as the old N? B: is the building on it old
     (did it stand in 1950)? Numbers from the 1930/1940 censuses mostly carried over into today's súpisné čísla;
     numbers from the 1800s often did not, because villages renumbered between about 1870 and 1930.
   - **Towns renumbered.** A town house can have had another súpisné číslo in 1930 than today (in a made-up example,
     812 in 1930 and 1405 today), and the street may have been renamed. Find the old street on an interwar town
     plan (below) and match it by position, direction and cross streets; then the orientačné číslo, which changes
     less often, may lead to the house.
   - **One number, several buildings.** Súpisné čísla are unique only within a cadastral area or town part, so a
     town can return several buildings with the same number. Pick by k. ú. and position.
   - **The address point can lie beside the building** (in the yard or garden). Look at the orthophoto before you
     judge "no building".
   - **Villages without street names:** a Nominatim search "<číslo>, <obec>" returns the building whose house number
     is the súpisné číslo. In towns search "<ulica> <orientačné>, <mesto>" – the answer is "súpisné/orientačné".
     Overpass can be overloaded for hours; Nominatim is then a full substitute, not only a fallback.
   - **The use of the parcel is a clue.** The cadastral WMS returns no building numbers, but its "spôsob využívania"
     says residential building, **non-residential building**, yard or garden. A non-residential building on the
     number of an old house usually means the house is gone and an outbuilding stands. Some cadastral areas have
     only register E (no new map): no register C parcel is then not an error.
   - **The old súpisné číslo of a town house:** the 1930 Slovakiana census sheet of a town is titled "<street>,
     <orientačné>/<súpisné>" – search the street (old name) on slovakiana.sk to get the 1930 number of every house
     in it and compare with today's.
   - **Renamed streets from family papers:** sort all addresses of the family by year; the same family at the same
     orientačné číslo under two street names (census 1930, certificate 1950, marriage 1959) shows the renaming.
     Check today's name in the municipality's postal street list and in OSM (forms differ: "Xova" vs "ul. X").
2. **Old maps over today's parcels.** `kataster_sk.py mapa LAT LON --m 250` (or `domy.py mapy <key>`) cuts the
   1920–34 military survey, today's cadastre and today's orthophoto to the **same** window, so the house page can
   overlay them. Compare the footprint, the plot shape and the street line. For older cadastral maps use the
   browser: Hungaricana S 76 copies (1904–13) where they exist; the 1850s cadastre on Mapire/Arcanum shows nothing
   without a subscription (`sources-sk-hu.md` §5). The military survey needs `--m
   1200–1500` to show more than hatching in open country.
3. **Aerial photos.** `kataster_sk.py ortofoto LAT LON --uloz mapy/` saves today's ZBGIS orthophoto (CC BY 4.0)
   and prints a link to the **historical orthophoto of 1949** (the TUZVO map portal, licensed from GEODIS). That one is
   for **viewing only**: describe what you see ("in 1949 a long house stood across the plot"), never download or
   put it on the site. Its resolution is coarse (a house is a light rectangle, position about ±10 m): it shows
   the footprint and orientation, not details. Compare a cut-out of about ±40 m around the address point.
   To get such cut-outs, open the portal in the browser and request them **from the portal page** (its ArcGIS
   service `hofm/hofm_1950c1` answers through the portal's proxy, which refuses requests without the portal as
   referer – HTTP 403), one after another with a pause; put today's ZBGIS orthophoto of the same window next to it.
   The 1:75 000 military survey is too coarse for single houses; use it for the village outline only.
4. **The street today.** Google Street View (`kataster_sk.py odkazy … LAT LON` gives the link) shows whether the
   building looks old: storeys, roof, window frames, a gable house behind a newer front. Note the capture date.
   **Look only**: Street View images are not for the site. A rebuilt front with an older house behind it is
   `nahradeny` or "partly stands" in `dokaz`, not `stoji`.
5. **Old registers of the plot.** The 1880/1908 cadastral land books (MNL OL S 79) give the house number of each
   parcel and its owner; the estate maps of about 1800 (S 14) draw the houses. `kataster_sk.py odkazy "<obec>"
   --hu "<magyar név>" --de "<deutscher Name>"` prints Hungaricana searches under all names (Hungaricana refuses
   scripts, so these are browser links).
6. **People and records**: villages burned in 1944–45 (lists of villages honoured as burned, the village chronicle)
   explain why old houses of a settlement are gone; a census sheet for the address ("the house is pulled down" is a census remark too), a
   demolition or building permit, the family's memory and photos.

Write the result into `data/domy.py` as `existencia=dict(stav=…, dokaz="…", datum="2026-12", r=[…])`:

| `stav` | When | Web line |
|---|---|---|
| `stoji` | the number and the footprint match today's building, **and** a photo, Street View or the family confirms it | stojí dodnes |
| `asi_stoji` | number and footprint (1950 vs today) match, or one strong clue with nothing against | pravděpodobně stojí |
| `nahradeny` | the plot is the same but the building is new (other footprint, family says rebuilt) | na jeho místě stojí jiná stavba |
| `zaniknuty` | no building on the plot today, or the plot is gone (road, dam, mine) | zanikl |
| `nezname` | not enough evidence yet | nevíme |

`dokaz` is one or two sentences naming the evidence. `domy.py kontrola` refuses a state other than `nezname`
without it. The house page shows the answer under the description ("Stojí dům dodnes? …"), and the house list shows
it on each card. Do the online steps above for every house **before** listing what's left (SKILL.md rule 9); the
list then holds only what needs the user or an archive visit, such as asking the family or the building office.

## 5. People in the house

- **Censuses** list the household under that era's house number (Slovakiana 1930/1939/1940 by street and
  number; 1869 FamilySearch; see `sources-sk-hu.md` §3).
- **Parish registers** give the house number at baptisms and deaths from about the 1780s (patchy), more often
  after the 1850s.
- **Newspapers**: local announcements, sales and fires. Slovak and Czech press via Kramerius / DIKDA; German
  press of Upper Hungary via **DIFMOE** (`sources-sk-hu.md` §5).
- **Firms and co-ops** at the address: `kataster_sk.py firmy` (from the 1950s–70s on).
- Record each resident as a person in the tree only if they are family; otherwise keep them in the house's own
  timeline (holder, tenant, firm) with the source.

## 6. Pitfalls

- **Parcel splits and mergers:** follow the parcel *number history* (deed collection, ROEP) before assuming a
  new number is a new plot. Fractions (`45/2`) usually mean a split.
- **Register E vs C:** E parcels follow the old land-book map; they can overlap several C parcels.
- **Two cadastral territories** in one municipality: always quote the k. ú. code with the parcel.
- **House number ≠ the same house:** a 19th-century number may have belonged to a neighbouring building or a
  demolished one. Confirm with a map of the same year.
- **Living owners and residents** stay off the web (`soukromi.md`).

## 7. Letters

Templates in `archive-requests.md` §6: district cadastral office (LV history, vložka, deed collection, ROEP),
ÚAGK (map sheet and house-owner list for the k. ú.), SNA / ŠA (estate fond, confiscation files).

## 7a. Before you report

Do every online step that needs no decision from the user before writing "what's left" (SKILL.md rule 9): the
census sheets for the address (Slovakiana 1930/1940, FamilySearch 1869), archive inventories published as PDF
(`pdftotext` and grep for the village), the old maps (`domy.py mapy`), Hungaricana map descriptions under the
Hungarian and German village names. "What's left" holds only what needs the user or an archive visit: sending the
letters in §7, questions to the family, paid map scans, the land book at the district cadastral office.

## 8. The house on the family website

Houses live in `data/domy.py` (an empty template with the field list is created with every project; the sample
project `novy_projekt.py --ukazka` has two invented houses). One entry per house, keyed by a short id such as
`"obec-a-120"`, which becomes the page address `/dum/obec-a-120/`:

- `adresa`, `nazev`, `obec`, `druh`, `popis`, `lat`/`lon`, `parcela` – what the page header shows. Never put the
  title-sheet (LV) number or today's owners on the page.
- `cisla` – house numbers over time, `("1784", "č. 45")`, `("od 1850", "súp. č. 120")`.
- `drzitele` – owners: `n`, `od`, `do`, `jak` (purchase, inheritance, marriage), `st`, `r`. An owner without `do`
  holds the house until the next owner's `od`.
- `obyvatele` – residents: `n`, `od`/`do` or life years `y`, `role`. Use `k=<Kekulé number>` on owners and
  residents who are in `data/osoby.py`: the person page then links to the house and the house page to the person.
- `udalosti` – events (`rok`, `text`, `st`, `r`, `zdroj`): fire, rebuilding, land reform, census counts.
- `existencia` – does the house still stand (§4a): `stav` (`stoji`, `asi_stoji`, `nahradeny`, `zaniknuty`,
  `nezname`), `dokaz`, `datum`, `r`. Shown under the description on the house page and on the house list.
- `mapy` – files in `mapy/` with `rok`, `nazev`, `zdroj` (required: it is the source line under the map) and
  `vyrez`. Cut-outs with the same `vyrez` (same centre and radius, as `domy.py mapy` makes them) can be overlaid with
  a slider; others are shown side by side only.

`python3 -I tools/domy.py kontrola` reports typos in field names, unknown people or record keys, owners whose end
is before their start, entries with no year, and missing map files or sources. `export_web.py` prints the same
warnings and leaves out maps whose file is missing. The page layout follows *dejiny-domu*'s house page (MIT).
