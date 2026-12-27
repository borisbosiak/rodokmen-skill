# Sources: Slovakia and the former Kingdom of Hungary

This complements upstream `portaly.md` (Czech archives, Matricula, ANNO, Kramerius). Access rules come from
`access-policy.md`.

## 1. Jurisdiction model (pre-1918 Upper Hungary)

- **Village → parish (mother parish *mater* or filial *filia*) → diocese → county (vármegye / stolica).** Filials
  moved between parishes. New parishes were founded mostly after about 1780. Check which parish served the
  village **in the event year**, using schematisms and visitations (R14). Use the mother parish before the
  parish's own books (R34).
- **Confessions:**
  - Roman Catholic, Greek Catholic, Lutheran (Evangelical A.V.), Reformed and Jewish books are separate.
  - Before toleration (1781) non-Catholic events can sit in Catholic books.
  - Search other confessions for mobile families (R38b).
- **State duplicates** from 1827 (R35). Civil registration from **1 Oct 1895**.
- **Language of registers:** Latin until about the 1840s, then partly Hungarian. Indexes use **Hungarian
  orthography and Hungarian place names**, even for Slovak villages. See `names-dates-hu.md`.
- **Retention:**
  - births older than 100 years, marriages older than 75 and deaths older than 30 are in the state archive;
  - younger ones are at the registry office (*matričný úrad*), for direct descendants with proof.

## 2. Registers

| Source | What | Access | Gotchas |
|---|---|---|---|
| **FamilySearch** "Slovakia, Church and Synagogue Books 1592–1935" | Images of most Slovak parish books. Partial index. | Catalogue → parish (search the village under its Slovak and Hungarian names) → film (DGS) → viewer; waypoints API | Filmed years often end about 1895. Volume titles are mislabeled. Films hold several books. Some films are restricted. The index skips years and record types. |
| FamilySearch Hungary collections | Church and civil records (civil from 1895) | Same | Hungarian place names |
| FamilySearch **1869 census** (Hungary, some counties) | Households with age and birthplace | Same | Online only for some counties. Ages run high. |
| Slovak state archives (ŠA …, workplaces) | Originals, duplicates, younger books, notarial and land records | Written request (`archive-requests.md`) | Group requests by workplace |

## 3. Censuses, tax and estate records

| Source | What | Access | Gotchas |
|---|---|---|---|
| **Slovakiana** censuses 1930 / 1939 / 1940 | Household sheets by municipality, street and house number (not by name) | API chain: `wcm.slovakiana.sk/culturalobject/<id>` → `digitalObjects[0].id` → `wcm.slovakiana.sk/digitalobject/<doid>` → `content[].images[].fileId`; IIIF image `content.slovakiana.sk/imageserver-proxy/public/doid=<doid>_fileid=<fileId>/full/1600,/0/default.jpg` (3000 px for dates). If that proxy URL returns 404, take `content[].images[].full.iiifUrl` from the digitalobject record and replace `info.json` with `full/2200,/0/default.jpg`. | **Each sheet has 2 sides.** Side 2 holds continuations and temporarily absent people. 1940 sheets are partly blacked out. Retry on dropped connections. Pace: one request per 10 s (robots.txt, enforced by the brake), so fetch only the houses you need: the 1930/1940 *Prehľad sčítacieho obvodu* lists houses and owners. For several sheets build montages of about 20 and give helpers one batch each. Reading in the browser is just as fine: `portaly.md` → Slovakiana. **Tool todo:** `slovakiana.py obec/harky/snimek`. |
| **MNL AdatbázisokOnline** | 1828 conscription (N 26, with an AI transcript and image); 1715/1720 tax conscriptions (heads only); WWI casualty index | Web database | 429 after a batch. AI transcripts are leads. Mining-chamber villages are absent from tax lists. The 1715/1720 database has gone offline at times; then use the FS microfilm by bisecting. |
| **Hungaricana** | *Urbaria et conscriptiones* (1550s–1770s); Maria Theresa urbarial tables 1769–71 (heads, holding size); maps (military surveys, cadastral, cadastral land books S 79, town plans); library full text (gazetteers, schematisms, circulars, newspapers) | Browser only: scripts get HTTP 403 | Search Hungarian (and German) place-name forms. Full text often gives 0 hits for Slovak forms. Search URL: `maps.hungaricana.hu/en/search/results/?query=…` (words are ANDed). |
| Josephinian census 1784–87 | Houses and heads | Mostly archive | R27 |
| Parish soul lists, confirmation books, banns books | Households between censuses, children 7–14, both parishes of a marriage | FS films / archive | R22, R23, R36 |

## 4. Deaths, graves, military, emigration

| Source | Use |
|---|---|
| Grave portals: cintoriny.sk, virtualnycintorin.sk, cemetery.sk, pohrebiska.sk, Find a Grave, BillionGraves → **§4.1** | 20th-century death years → R1. A shared grave shows family composition. |
| **VHÚ WWI fallen** (vhu.dynamit.sk); **Verlustlisten 1914–19** via Kramerius and ANNO; MNL WWI index | Soldiers with birth village and year. OCR is incomplete, so search name variants. |
| Military personnel files (Grundbuchblätter) | Archive: VHA Bratislava / Kriegsarchiv Wien |
| **Ellis Island** (Steve Morse one-step), **Library and Archives Canada**, FS US censuses and WWI draft cards | Emigrant siblings (R16). A draft card can name the mother and home county. |
| Slovak-American newspapers (via FS full text) | Leads |

### 4.1 Grave portals (checked 12/2026)

Search all four Slovak portals; none of them covers the whole country. An empty result only counts if the portal has data for
that village, so check that first and log it.

| Portal | Good for | Limits | How |
|---|---|---|---|
| **cintoriny.sk** | Towns, some villages; plot, dates, who lies together | 1 January is often a placeholder | `cintoriny.py` |
| **virtualnycintorin.sk** | Widest village coverage (about 1,300 cemeteries, 1 million people), photos of stones | Whole surname needed; men's and women's forms are separate searches. Many listed cemeteries hold no data. Some photos are too small to read. | `hroby_sk.py virtualny hladat "J Novák" [--rodne]` lists the cemeteries with matches; `virtualny obec "<village>"` says if there is any data. **People, graves and photos: browser only**, robots.txt bars scripts and the brake refuses. |
| **cemetery.sk** | Mostly Košice and Bratislava, incl. crematoria and burials from about 1900; age and burial date | Not updated since 2018; day or month often unknown; the date is the burial, not the death | `hroby_sk.py cemetery hladat --priezvisko Novák [--miesto …] [--umrtie-od …]`, `cemetery karta <ID>` |
| **pohrebiska.sk** | About 180 cemeteries, mostly villages in the Košice, Žilina, Prešov and Trenčín regions (few in BB and NR); birth name, birth and death dates | One cemetery at a time | `hroby_sk.py pohrebiska cintoriny [ZA]`, `hladat <no.> <surname> [--rodne]`, `hrob <no.:grave>` |
| Find a Grave, BillionGraves | Emigrants, above all in the USA | Almost nothing for Slovak villages; relationships there are added by users | Browser, or the FamilySearch index |

**virtualnycintorin.sk in the browser:** open the link the tool printed → the list of people with dates → click the
person → grave page with everyone in it, plot and photo. Enlarge the photo and read the stone yourself. At least 10 s
between pages. Take a screenshot of the stone if it is evidence.

**Citing:** portal, village and cemetery, plot or card number, link, date read, and whether you read the *database* or the
*stone*. Example: "virtualnycintorin.sk, Village A, sector 2, row 5, grave 14, stone read on photo, 3 May 2026". pohrebiska.sk
has no stable links: give the cemetery and the grave number.

**Rating** (`certainty.md`): a database entry is `mh`; a stone you read on a photo is `fam`. The register or a certificate
makes it `doc`. A grave alone never proves kinship: a shared grave or surname is a lead for R1. Dates on stones can be
wrong, and an age gives only an estimated birth year.

**Living people:** a name without a death date may be someone who bought the plot ahead. pohrebiska.sk also shows the
**tenant** of the grave with a contract number; that is a living person who did not publish it. Never record the tenant
(the tool never prints it).

## 5. Books, maps, pictures

| Source | Use |
|---|---|
| **DIKDA** (Slovak National Library full text) | Page numbers of surname mentions in village monographs. The texts are reading-room only, so make a "buy/borrow these books" list. |
| Kramerius (CZ/SK) | Newspapers and books. The Slovak instance is sometimes unreachable. |
| **DIFMOE** (kramerius.difmoe.eu, Kramerius 7, public) | German-language press of Upper Hungary: *Preßburger Zeitung* 1764–1929, *Kaschauer Zeitung* 1872–1914, *Karpathen-Post* 1880–1942. Announcements, sales, fires, obituaries. Check the terms before reusing images. |
| Arcanum ADT | Free snippets only; 403 to automation. Civil announcements in local press are leads. |
| Mapire, Hungaricana maps, Wikimedia Commons, Fortepan, Europeana | Maps and photos for the web. On a private site a licence isn't required, but **always add a source line**. |
| **ÚGKK open map services** (CC BY 4.0) | Cadastral WMS (registers C and E), 3rd military survey revised 1920–34, orthophoto. Script: `tools/kataster_sk.py`. House history: `reference/dom-sk.md`. |
| Hungaricana **S 76** cadastral map copies (1904–13) | About 800 Slovak villages, mostly Nyitra, Pozsony, Zemplén. Browser; publishing needs MNL permission. |
| Hungaricana **S 79** cadastral documents of a village (about 1877–1908) | Cadastral land book about 1880 (parcel, owner, residence, owner's house number), alphabetical owner index, owner-sheet summaries, yearly change lists. **Only some items are scanned** ("[N images]" on the item page). Landowners only. Search "<Hungarian village name> katasteri telekkönyve". House history: `dom-sk.md` §3. |
| Hungaricana **S 14** estate forest maps (about 1779–1830) and other MNL map fonds | Village plans **with houses drawn** ("házakkal jelölt településrajz"); often catalogue only, scans on order from MNL. |
| Hungaricana, HM HIM **G I h** town plans (`maps.hungaricana.hu/en/HTITerkeptar/<id>`) | Interwar and later town plans, often with a street index (letter = grid row, number = grid column): old street names → today's streets. Zoom with `bbox=` in the viewer URL. |
| Slovakiana census 1940 **overview forms** (*Prehľad sčítacieho obvodu*) | Owner of every house number in 1940, remarks such as "house pulled down". House history: `dom-sk.md` §3. |
| Slovenský banský archív – land books of mining-chamber villages (before 1851), miners' rolls | Inventories on minv.sk; on site or scans on order. House history: `dom-sk.md` §3. |
| Lists of villages burned in 1944–45 | Why old houses of a settlement are gone; check the village chronicle. |
| Google Street View | Today's look of a house (does it still stand, how old does it look). View only; note the capture date; not for the site. |
| HOFM historical orthophoto 1949–52 (mapy.tuzvo.sk/hofm) | Viewer only; licensed, **no reuse on the public internet**. |
| Public trees (FS Family Tree, Geni, MyHeritage) | `mh`; use only profiles that cite a source, then check that source |

## 6. Query packs

- **Slovak:** matrika, krst / narodení, sobáš, úmrtie / pohreb, sčítanie, súpis, urbár, farský úrad, štátny archív.
- **Hungarian:** anyakönyv, keresztelési, házassági, halotti, népszámlálás, összeírás, úrbéri tabella, plébánia,
  levéltár.
- **Latin:** baptizatorum, copulatorum, defunctorum, conscriptio, status animarum, liber promulgationum.
