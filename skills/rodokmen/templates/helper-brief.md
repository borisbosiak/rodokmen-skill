# Helper brief – pom_<tag>

## Context
- Project root: <path>. Run tools as `python3 -I tools/<tool>`; crop/zoom with `magick`.
- Parish / villages: <…>; confession: <…>; language of the book: <Latin / Hungarian / …>.
- Images: `pracovni/<folder>/` frames <from>–<to> (≤ 9 double pages per helper).
- Register format by period: <e.g. "before Oct 1789 the parents column has no father surname">.
- Known same-name households to keep apart: <house numbers, spouses>.
- Name forms to look for: <Latin / Hungarian / Slovak spellings, aliases, house names>.

## Question
<one precise question; what counts as a hit; what to note as "obviously related">

## Rules
- Write ONLY to `pracovni/pom_<tag>/`. Never touch `data/`. No browser, no FamilySearch, no downloads.
- No OCR – read visually. Downscale images > ~1500 px; crop page halves or row bands to 1100–1800 px.
- Uncertain letters → `(?)`. Never complete a name by guessing.
- Don't stop at the first hit; finish the range. If you can't, mark frames "not reached".

## Output
- `hits.txt`: `image | L/R | x0,y0,x1,y1 (fractions of the WHOLE image) | date | exact transcription`
- `progress.txt` (proof of reading), one line per image:
  `image | first date – last date | first name read | read fully / duplicate / not reached`
- `summary.md`: findings, leads at the top, then **coverage caveats** – be honest about what you did not read.
- (ledger work) `cells.txt`: `č. N Rk: + | − | n/a | A (reason with source)`
