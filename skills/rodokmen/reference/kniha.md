# Family book for print (`tools/kniha.py`)

A print-ready A4 book of one person's ancestors, built from `data/`. It suits a gift for relatives who will
never open the website. Output is a PDF for ring binding along the long edge: mirrored margins with a wider
inner margin, an even page count, every chapter starting on a right-hand page, the cover as page 1 with a blank
reverse, and a back page last.

## What is in the book

1. Cover (an old map or photo), title page with counts, contents with real page numbers.
2. **How to read this book** – intro text, the evidence marks (✓ `doc`, ≈ `prob`, ? `prob-low`, ◆ `fam`; defined in
   `reference/certainty.md`, read through `tools/jistota.py`) and a
   half-circle fan chart to 6 generations, coloured by status.
3. **Where we come from** – one section per branch: an ancestor at absolute generation `uroven_rodu` (default 5
   = Kekulé 32–63, the same keys for every variant). Each has hand-written text from `kniha/texty/rody/<n>.md` or a
   generated line, the paternal line, the oldest documented and probable ancestors, the villages, and an optional
   "deeper past – only probable" box. Branches with no text and fewer than 3 people are skipped.
4. **Where they lived** – an SVG map of the villages from `data/mista.json`, coloured by grandparent, with circle
   size set by the number of ancestors. A close-up map is added automatically when the villages cluster. Old maps
   come from `dokumenty.json` (images whose name starts with `mapa`).
5. **Stories** – `kniha/texty/pribehy/*.md`; a story is included only when a person from its `osoby:` header is in
   this variant's tree.
6. **Ancestors** – generation by generation. A full entry is used up to generation 4, for every `doc` person, and
   for anyone with a biography up to generation 6. A full entry has the biography, facts, record crops cut to the
   `zvyrazneni.json` boxes, family documents (`dok_*`) and siblings. Others get a short two-column entry.
7. **Rodina dnes** (optional) – a small tree from the reader down: partner, children, grandchildren, and the
   reader's siblings with their families. Names and years only. From `kniha/texty/rodina_dnes.json`.
8. **Můj příběh / Môj príbeh** (optional) – lined pages with one prompt each, for the reader's own memories.
9. **Appendices** – list of ancestors with page numbers, sources (volumes, counted), image credits.

**Living people** (note "Žijící…", or no death and born within the last 100 years) are controlled by `zijici`
(see Configuration). The default, `"jmeno"`, prints the name and birth year only, with no facts or records, as on
the web. `"udaje"` prints their facts too (birth, marriage, town), and the generator removes street addresses and
phone numbers from them. **Ask the user which they want**; don't carry the web rule over silently. Many families
want full facts in a book that stays at home. Either way, don't put street addresses or phone numbers into
`osoby.py`. Inline references `[[128]]` become "name (p. 57)" with the page checked in the PDF.

## Run it

```
python3 -I tools/kniha.py init            # kniha/varianty.json, kniha/texty/{rody,pribehy}/, kniha/obrazky/
python3 -I tools/kniha.py <variant>       # → kniha/vystup/kniha_<variant>.pdf
python3 -I tools/kniha.py vse             # all variants
python3 -I tools/kniha.py <variant> --bez-pdf    # HTML only, kniha/vystup/<variant>/kniha.html
```

Requirements:
- Google Chrome or Chromium (Edge on Windows) for headless print to PDF;
- poppler (`pdftotext`, `pdfinfo`) to measure page numbers;
- ImageMagick (`magick`) to shrink and crop images. Without it, images go in at full size and uncropped.

**Claude Code on macOS: Chrome does not start inside the sandbox** (it can't open its socket). The tool then
stops with a message saying so. Build and check with `--bez-pdf` inside the sandbox, then run the PDF step
outside it. A run takes 3–6 Chrome passes; a 170-page book takes a few minutes.

`kniha/vystup/` is git-ignored by `init`: the books contain data on living relatives. **Never upload or publish
the PDFs.** Hand them to the user.

## Configuration: `kniha/varianty.json`

```json
{
 "jazyk": "cs", "jazyk_dat": "cs", "uroven_rodu": 5, "informatori": ["Jana"],
 "pramene_text": "", "obrazky_text": "", "tiraz_titul": "",
 "varianty": {
  "petr": {"ego": 1, "jmeno": "Petr Novák", "genitiv": "Petra", "nazev": "Odkud pocházíme",
           "podnazev": "Novákovi z Holic", "venovani": "Petrovi – Vánoce 2030", "obalka": "mapa_holice",
           "tiraz": "", "jazyk": "cs", "zijici": "udaje", "muj_pribeh": true}
 }
}
```

- **Variant = who the book is for.** `ego` is that person's Kekulé number; the book holds all of their ancestors
  but not them. A spouse or sibling with the same ancestors uses the same `ego` with their own `jmeno`. A book for
  the whole tree uses `ego: 1`.
- `genitiv` is used in "Předkové Petra" and "pradědeček Petra". `obalka` is an image name without extension,
  looked up in `kniha/obrazky/`, `zdroje/`, `vyrezy/` and `web/public/img/`.
- `jazyk` is the book language (`cs` or `sk`; per variant if needed). `jazyk_dat` is the language of the facts in
  `osoby.py`. See Translation below.
- `informatori` lists the first names of relatives quoted in facts as "(Jana 2025)" or "(podle Jany)". In the book
  these become "(podle rodiny)".
- `pramene_text` / `obrazky_text` / `tiraz_titul` override the generic sentences about sources (for example, name
  the portals actually used).
- `zijici` – `"jmeno"` (default) or `"udaje"`, top level or per variant; see Living people above.
- `muj_pribeh: true` (per variant) adds the lined "Můj příběh" pages. The default prompts are four questions
  (where I was born and grew up, whom I remember most fondly, what my grandparents told me, what I'd like my
  grandchildren to know). Replace them with `muj_pribeh_otazky` (list, top level or per variant) and the intro
  sentence with `muj_pribeh_uvod`. Agree the prompts with the user.
- Optional `kniha/styl.css` is appended after the built-in style (fonts, colours).

## Hand-written texts: `kniha/texty/`

Every file is optional. A header of `key: value` lines, a `---` line, then simple markdown: `**bold**`, `*italic*`,
`- list`, `> quote`, `## heading`, `![caption](image)`, boxes `::: class Title … :::`, and person links `[[128]]` or
`[[128|Jana]]` (the page number is added). Text may use `{genitiv}`, `{jmeno}`, `{pocet}` (number of ancestors).

| File | Header keys | Use |
|---|---|---|
| `uvod.md` | `nazev` | Intro before the evidence legend; end it with a sentence that leads into the marks |
| `rody/_uvod.md` | – | Opening of "Where we come from" |
| `rody/<n>.md` | `nazev`, `podnazev`, `obrazek`, `hlubsi` | Branch text; `<n>` = Kekulé number at `uroven_rodu` |
| `pribehy/<nn>-<slug>.md` | `nazev`, `roky`, `osoby` (Kekulé numbers), `dejiny` (lines split by ` \| `) | Story chapter; `dejiny` → "What was happening then" box |
| `zivotopisy*.json` | – | `{"<Kekulé>": "biography text"}`; any number of files, merged |
| `mapa.json` | – | `{"mesta": [{"jmeno","lat","lon"}], "reky": [{"jmeno","lat","lon"}], "popisek": "", "stare_mapy_text": ""}` – orientation towns and river labels |
| `mista_doplnek.json` | – | Book-only villages missing from `mista.json` (`{"Obec": {"re","lat","lon"}}`) or extra name forms (`{"Obec": {"re_doplnek": "…"}}`) |

Story files are sorted by name, so number them (`10-…`, `20-…`) for chronological order.

**`rodina_dnes.json`** (or `rodina_dnes_<variant>.json` for one variant) adds the "Rodina dnes" chapter:

```json
{"veta": "Všechny cesty v této knize vedou až sem.",
 "ja": {"n": "Petr Novák", "y": "* 1980", "partner": {"n": "Alena Nováková", "y": "* 1981"},
        "deti": [{"n": "Ondřej Novák", "y": "* 2008", "deti": [{"n": "Ema Nováková", "y": "* 2030"}]}]},
 "surodenci": [{"n": "Jana Malá", "y": "* 1983", "partner": {"n": "Karel Malý"}, "deti": []}]}
```

`ja` is the reader; `nazev` overrides the chapter title. Names and years only, never addresses. The data comes
from the family, so **ask for it in Phase 1**: partners, children and their years for the user, their siblings
and their parents' siblings. Show the user the tree and the sentence under the title before building.

## Writing biographies (helpers)

Biographies are where a book can quietly overstate the research. Brief helpers (`reference/helpers.md`) with
these rules, one generation or branch per helper, and give them `osoby.py` entries rather than the web:

- Use only facts in `P[n]['f']`, `note`, linked records (`r`) and `SIDE`. Add no dates, trades, causes of death or
  places that are not in the data. Add no general history unless it is marked as context ("At that time…").
- **Write the certainty into the sentence**:
  - `doc`: plain statements.
  - `prob`: a sentence beginning "Pravděpodobně: …" / "Pravdepodobne: …", or "probably" on the link itself.
  - `prob-low`: "Jen málo jisté: …" / "Len málo isté: …", and name the alternative if the note names one.
  - `fam`: "Podle rodiny…".
- Ages: give the recorded age and the calculated one when they differ; never silently "correct" a register.
- No research jargon: no film or image numbers, diary/log numbers, helper names, theory IDs or Kekulé numbers.
  Write "(p. N)" links as `[[n]]`.
- No biography text for living people; the generator ignores it anyway.
- 60–120 words for full entries and 25–50 for short ones. Use the book language. Use the past tense.
- Output JSON `{"<Kekulé>": "text"}` into `kniha/texty/zivotopisy_<part>.json`. Read a sample against `osoby.py`
  before building: one invented date in a printed book can't be fixed later.

## Translation (data in one language, book in another)

When `jazyk` ≠ `jazyk_dat`, facts, record summaries, sibling lines and image captions that look like the data
language are looked up in `kniha/preklady_<jazyk>.json` (`{"original text": "translation"}`). Missing ones are
listed in `kniha/vystup/chybejici_preklady_<jazyk>.json` after each run. Translate that file (helpers, in batches
of ~300 lines, with dates, numbers, house numbers and names unchanged), merge it into `preklady_<jazyk>.json`, and
rebuild. The cache keys are the exact original strings, so editing a fact re-lists only that fact.

## Research jargon

Facts and summaries in `osoby.py` carry working notes. The generator strips these:
- parentheses containing diary/log, image, update, helper, N-number, FS/index, theory or verification words;
- "čteno ze snímku N";
- "(viz č. N)";
- FamilySearch/film references;
- informant names from `informatori`, which become "(podle rodiny)".

Check the HTML with `--bez-pdf` and search it for leftovers: `deník`, `snímek`, `FS`, `N1`, `č. `. A project with
its own shorthand should clean the data or widen the patterns in `Jazyk.cisti_re` in its copy of the tool.

## How page numbers work (for fixing it)

Each chapter, branch, story, generation and person has an invisible marker `QQ<key>QQ` (1 px, transparent).
After each Chrome pass, `pdftotext` finds the page of every marker. The HTML is rebuilt with those numbers, and a
blank page goes before any chapter that would start on an even (left) page. This repeats until nothing moves
(3–6 passes). Pitfalls:
- **The markers must stay in the final PDF.** Removing them shifts the layout by a page.
- A marker inside `overflow: hidden` is invisible to `pdftotext`, so don't wrap one in such a box.
- Chrome ignores `break-before: right`, so blank pages are inserted from the measured numbers.
- "POZOR: čísla stran ve finálním PDF nesedí" means run it again; a layout change near a boundary needs one more
  pass.

## Map

`kniha/geo.json` (rivers and borders) is optional. Build it once with
`python3 -I tools/kniha_geo.py <file.geojson> …` from Natural Earth 1:10m (public domain). Give it, in any order,
"Rivers + lake centerlines", the "Rivers, Europe supplement" (it has the smaller rivers; the global file alone has
only the largest) and "Admin 0 – Boundary lines". The GeoJSON versions are in
github.com/nvkelso/natural-earth-vector, folder `geojson/` (`ne_10m_rivers_lake_centerlines`,
`ne_10m_rivers_europe`, `ne_10m_admin_0_boundary_lines_land`; about 12 MB together, download once). The tool tells
rivers from borders by Natural Earth's `featurecla`, drops duplicate segments and keeps only the parts within the
villages' bounding box (a few kB). River names on the map come from `kniha/texty/mapa.json`, not from Natural
Earth (which uses English or local names such as "Elbe").

Village matching uses the `re` stems from `mista.json` against the facts. A short stem also matches other villages
("Lhota" vs "Dolní Lhota"), so check the map against the villages list and tighten the stem in
`mista_doplnek.json`.

## Printing

Copy shops print A4 PDFs as they are. Ask for:
- double-sided printing;
- 120–170 g paper for the inside;
- a heavier cover (first sheet different from the inner sheets);
- ring binding on the long edge.

The inner margin is 24 mm. Check a proof of the first pages before printing several copies.

## Checklist before handing over

1. Build with `--bez-pdf` and read the HTML for jargon, untranslated lines and missing images ("POZOR: chybí
   obrázek").
2. Check the biographies against `osoby.py`, then check `prob`/`prob-low` wording.
3. Build the PDF outside the sandbox. Check that there's no page-number warning, the page count is even, and the
   chapters start on odd pages.
4. Look at the cover, contents, map and two ancestor pages as images, e.g. `pdftoppm -r 50 -f 1 -l 12`.
5. If `zijici` is `"udaje"`, read every living person's entry: no street, house number or phone left.
6. Give the PDF to the user. Don't publish it or upload it anywhere.
