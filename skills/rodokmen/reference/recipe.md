# Recipe: proof strategies R1–R38b

Each step was proven at least once in a real Slovak/Hungarian-register project. When a new kind of search works,
**append it** with the next free R-number, add a ledger column for it, and **sweep it across every open end**, not
only where a theory pointed. Numbers are stable IDs; don't renumber them.

## Cost ladder (always cheapest first)

1. **On disk:**
   - transcriptions (`prepisy.json`);
   - helper indexes;
   - the log;
   - records already found (re-read them: R10, R21).
2. **Index queries:** FamilySearch personas, Matricula/Geneteka indexes, MNL, Kramerius full text. One at a time,
   paced.
3. **Targeted single images.** Find the frame with **sample-and-bisect**:
   - fetch 2–5 sample images;
   - map image number → page/year (for example "left page = 2 × image − 24");
   - fetch only the computed range.
4. **Page-by-page batches.** Use these only when no cheaper test is queued, at the slow pace (see
   `access-policy.md`), and announce them.
5. **Archive, family, DNA.** These go to `archivni_dotazy.md` / the family question list.

## The steps

| R | Strategy | Notes |
|---|---|---|
| R1 | **Death first** (person and spouse) | Age → birth window. From about 1870 the death entry often gives the exact birth date and parents. |
| R2 | **Age window → read every candidate baptism** | Exclude candidates by death crosses (†) in margins, later marriages, and deaths of same-name children. Apply the age-inflation rule (`evidence.md` §4). |
| R3 | **Read the marriage entry fully** | Parents; *defunctus* (a deceased parent); origin; service (*in servitio apud*); witnesses; dispensation; a widow's previous husband. |
| R4 | **Marriage not found** | Try the bride's parish, the town parish, years before the book starts, and remarriages (*viduus/vidua*) of either spouse. |
| R5 | **Siblings** | All children of the couple. Their marriages and deaths name the parents and the mother's maiden name. Include half-siblings. |
| R6 | **Godparents and witnesses** | Recurring sponsors are siblings or in-laws. Mutual sponsorship ties households. A sponsor from the mother's kin reveals her family. Always run the counter-test. |
| R7 | **Aliases and house names** | Search under both names. Aliases separate same-name men. |
| R8 | **House numbers** | The same house over generations means the same family; it also identifies widows. |
| R9 | **Censuses and tax lists** | 1869 (age, birthplace); 1828; 1715 and 1720 (heads only); 1769–71 urbarial tables; estate surveys; 1930/1939/1940. Use them for birth years, presence and separating same-name people. |
| R10 | **Margins and register details** | Death or marriage notes in baptism margins; *legitimatus*; inserted entries; parent-column markers. |
| R11 | **Consistency across all events** | A conflict means two people (`evidence.md` §5). |
| R12 | **Dispensations → common ancestor** | Tree-wide scan with `tools/pribuznost.py`. |
| R13 | **Indexes, always followed by the image** | Never log an index "not found" without a page read. Indexes skip years, mis-date entries, and cover only some record types. |
| R14 | **Parish geography** | Which parish served the village *in that year*: filials, parish foundations, moves, schematisms, visitations. Verify the place on the image, because similar village names get confused. |
| R15 | **Family documents and memory** | Anchors for the youngest generations. Family printed trees are good maps: verify the youngest baptisms first. |
| R16 | **Emigration and military records of siblings** | Passenger lists, naturalisations, draft cards, casualty lists give birth dates and villages. |
| R17 | **Name forms** | Latin, Hungarian, German and Slovak forms and diminutives. Indexes use **Hungarian orthography** (`names-dates-hu.md`). |
| R18 | **Epidemics and accidents** | Explain clusters of deaths and missing entries. Crisis year = deaths ≥ 1.8 × the median of y−2…y+2. |
| R19 | **Widows and office-holders in urbaria and tax lists** | "Widow of N." dates a man's death. A sworn elder or full holding marks a settled family. |
| R20 | **One father, two wives** | The same man is father in two marriages with different wives → look for his remarriage as *viduus*. This can hide a pedigree collapse. |
| R21 | **Kinship words in an entry** | *generis N.*, *gener* (son-in-law), *socer* (father-in-law), *privignus* (stepson), *vitricus* (stepfather). |
| R22 | **Soul lists** (status animarum) | House-by-house lists with ages between censuses. |
| R23 | **Confirmation registers** | Children aged 7–14 with sponsors, sometimes with father and village. Places a child born in a gap year. |
| R24 | **DNA matches** | Leads only (`mh`). The oldest living relative's test reaches furthest. The user decides. |
| R25 | **Godparent network mining** (machine pass) | Parse all transcriptions for sponsor surnames recurring at one couple, reciprocal sponsorship, and sponsors matching unknown maiden-name slots. Output a ranked list with `file:line`. Counts are floors. |
| R26 | **Rare-surname origin search** | Map the index distribution of an in-married rare surname by county and time. A cluster elsewhere before the first local appearance names the origin parish. Few, gentle queries. |
| R27 | **Josephinian census 1784–87 and land registers** | Bridge 1769 → 1828. Mostly archive-only. |
| R28 | **Graves and cemetery lists** | Death years → unlock R1. Shared graves show family composition. Mainly useful for the 20th century. Slovakia: `cintoriny.py` and `hroby_sk.py`, men's, women's and birth names; which portal covers what: `sources-sk-hu.md` §4.1. |
| R29 | **Dispensation degree as an equation** | Compute the implied degree for each candidate assignment and keep the one that matches the record. A missing dispensation where the tree implies 3rd/4th degree is weak negative evidence. It is stronger if the parish recorded degrees in nearby years. |
| R30 | **Naming patterns** | Rare first names repeat after grandparents when the godparent doesn't explain the name. The first son or daughter is often named after the parents' parents. |
| R31 | **Same-day weddings** | Children of one father often married on one day. **Check ages.** |
| R32 | **Which surname a woman is written under** | Her own, her mother's, a house name, or a scribe's slip. **The marriage entry is the authority.** |
| R33 | **Alias as patronymic or house name** | Forms like "-oje / -ovie / -ových" mean "of X's house". Decode them to the father's name and house. Before about 1789 the mother may appear under the husband's feminised name with no father surname. |
| R34 | **Mother-parish books before the parish's own books** | The older parish that served the village holds the generation "before the books". |
| R35 | **Second filming and duplicates** | Parish original vs archive duplicate (state duplicates from 1827). A page missing in one may be filmed in the other. |
| R36 | **Banns books** (liber promulgationum) | Kept separately; name both parishes; survive where marriage books have gaps. |
| R37 | **The family's own age bias** | See `evidence.md` §4. |
| R38 | **Machine-read full-text search** (FS handwriting search) | Test coverage with a few **rare** names first. If it covers the films, re-run it for every open end; otherwise mark it n/a. |
| R38b | **Follow the flock** (mobile shepherds, estate servants) | Build a trail table of every household event by date and estate farm (*puszta*). Use the 1869 birthplace column for every co-resident. Then the employer's other farms and their parishes; then the trade network of godparents; then other confessions (Reformed/Lutheran books). |

R15 and R16 apply only to 19th–20th-century generations. R12 and R19 are tree-wide passes (✓ in the ledger).

## Stalled-line playbook

Use this when a line has no open theory. It merges genealogy-research's playbook with the recipe.

1. **Re-read what you hold:** witnesses, godparents, margins, house numbers, "son of the late", widow status
   (R3, R6, R10, R21). Re-check readings on the image.
2. **Build a dated timeline** of every event in the household. Merged namesakes and gaps show up there (R11).
3. **FAN club:** family, associates, neighbours; repeated witnesses (R6, R25).
4. **Collaterals:** siblings' marriages and deaths, a second marriage, siblings born after a register reform
   (R5, R20).
5. **Widen the place:** neighbouring and filial parishes, the mother parish, the bride's parish, the same
   landowner's villages (R4, R14, R34, R38b).
6. **Widen the time:** age drift, delayed registration (R37).
7. **Change the record type:** census, urbarium, tax, soul list, confirmation, banns, land, court, probate,
   military, emigration, graves, newspapers (R9, R19, R22, R23, R27, R28, R36).
8. **Change the name form** (R7, R17, R32, R33).
9. **Escalate:** archive request, family, DNA (`archive-requests.md`).

Never repeat a zero-hit search with the same parameters. Look for **contradicting evidence first**: an earlier
death of the candidate, or a second namesake.

## Enrichment series (K1–K8): context, not just parents

Use these when the parent hunt stalls:

| K | Task |
|---|---|
| K1 | Completeness: death, baptism and siblings for every ancestor in filmed eras |
| K2 | Epidemics measured from your own death books |
| K3 | Wars, per man |
| K4 | Occupation and status per head of household |
| K5 | Photos and maps (always with a source line) |
| K6 | Newspapers |
| K7 | Emigrants among the siblings |
| K8 | Graves and family questions |
