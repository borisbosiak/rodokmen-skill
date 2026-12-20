# Evidence: ratings, reading, ages, identity

Sources: upstream `metodika.md` (identity rule), genealogy-research (independence groups, citation layers,
reading protocol, conflict steps) and family-line practice (`prob-low`, age inflation, counter-tests).

## 1. Ratings

### 1.1 Per fact and per parent link (v2)

Upstream rates a **person**. v2 also rates each **fact** (`*`, `×`, `†` line) and each **parent edge** (child →
father, child → mother). The person's `st` is the rating of the edge that ties them to the tree, so a `doc`
ancestor can't sit above a `prob` link without that showing.

| Rating | Use when | Must have |
|---|---|---|
| `doc` | The fact or link is **stated** in an entry that the **main session read on the image**, and the entry identifies the person unambiguously; **or** such an entry agrees with family documents / a family book / family memory and together they identify the person (`certainty.md` §2b) | Record key, image ID, the "verified from image" log row; for 2b also the family source |
| `prob` | Data agree (name, parents, place, ages, godparents, house) but no single entry states the link; rivals in the searched window are excluded | A note saying why, the rivals considered, and the range searched |
| `prob-low` | Plausible on **one** soft argument: age off by 2+ years, one godparent pair, a rival not excluded, or years not fully read | A note naming the **rival or gap**, and the test that would upgrade it |
| `fam` | Family memory or family documents | Who said it and when (verbatim in `udaje_od_rodiny.md`) |
| `mh` | Someone else's online tree or a DNA match | The profile URL; use it only if it cites a source we can check |
| `unk` | Placeholder | — |
| SPORNÉ | Disputed: kept but **not built on** until a deciding test runs | The deciding test |

This table summarises `reference/certainty.md`, which is the single definition for research, web and book.

Storage:
- `prob-low` is a real value: `st='prob-low'`. Older data with `st='prob'` and a "(prob-low)" tag in the note is
  still read as `prob-low` by `tools/jistota.py`; `tools/rozpory.py` lists it for migration.
- Edge ratings go in `osoby.py` as `P[n]['link'] = 'doc'|'prob'|…` (the link to the parents). Facts keep their
  source in `data/zdroje_faktov.json`.

**Promotion:**
- index → image read → `prob-low`, then `prob` once the rival is excluded, then `doc` once a stating entry is read;
- `prob-low` → `prob` needs an **independent** second clue (see §2).

**Demotion / revert:**
- a later conflict (age, house, missing dispensation, a second same-name man) sends the link back to a note;
- keep the reverted link visible ("reverted Nxxx; rival …"), and move dropped ancestors to `SIDE`.

### 1.2 Theory-file tags (not data ratings)

- `[doc]`: checked fact.
- `[gen]`: general history, not checked in our records.
- `[guess]`: worth a test.

## 2. Independence

Count **chains**, not URLs. Give each record an `independence_group`, a short token for the originating chain.

One chain:
- the register entry;
- its FamilySearch index row;
- its AI transcript;
- a tree copied from the index;
- several readings of one image.

Not one chain:
- the original register and the state duplicate (*druhopis*) agree, but upstream says a duplicate is not
  independent. Treat it as **the same group for the entry's content**, useful only for legibility.
- Two entries of different events written by different priests years apart are independent even in one book.

"Three records repeating one informant count once." A census that copies the priest's household list is not
independent of the soul list.

## 3. Reading protocol (anti-hallucination)

1. **Map the page before reading words:** columns, row bands, ditto marks, blank cells, and where the form
   changes. Recalibrate whenever the column headers change.
2. Read from **full-resolution crops** (`overit.py` halves, about 1900 px). Never use AI upscaling. Adjust
   contrast only on a copy (`vyrez.py --kontrast`).
3. Mark uncertain letters with `(?)`. **Never complete a name by inference.** Compare disputed letters with the
   same hand on the same page.
4. Flag expectation bias: "I expected X here". For critical readings, do a blind re-read without the hypothesis,
   or ask the user with the crop.
5. Short high-risk words get a second look: *filius / filia, uxor, vidua / viduus, gener, socer, privignus,
   defunctus, legitimus*.
6. **Volume titles lie** and films hold several books. Open the first images and the target frames before you
   trust the catalogue label.
7. Helper readings are leads. Log them as "helper reading, unverified" until the main session writes "verified
   from image <ID>".
8. A row of a list (index, census line) is read **together with side 2 or continuation sheets**. Census sheets
   have two sides.

## 4. Ages and dates

- **Age inflation:**
  - Death ages of the old are usually **too high**, often by 5–10 years and sometimes by 15–20. When the window
    comes from a death age, widen it **later**, not symmetrically.
  - Census ages run high too.
  - Ages at death are sometimes rounded down (a stated "80" can be 88).
- **Anchor order:** baptism date > marriage age > census > death age. Recompute windows from the marriage age
  first.
- **Family bias (R37):**
  - Measure how far each household's stated ages miss on members with known baptisms. Some families run −2 to
    −5, others +9.
  - Set the window with that bias, not ±2.
  - **Three independent agreeing records beat the bias argument.**
- **Window arithmetic** (from genealogy-research):
  - stated age `a` in year `y` → `y−a−1 … y−a`, widened to −3/+2 before bias;
  - eldest child → `y−45 … y−18`;
  - first marriage → `y−35 … y−16`.
  - Intersect the windows. Store results as `ABT`/`BET`, never as exact dates.
- **Plausibility flags:**
  - parent under 15 or mother over 50 at a birth;
  - marriage under 15;
  - a child born after the mother's death;
  - same-name siblings with birth years less than 2 apart (necronym: the earlier one probably died).
- **Calendar:** Hungary used Gregorian from 1587. Latin months appear as `7bris`=Sep, `8bris`=Oct, `9bris`=Nov,
  `Xbris`=Dec. Archaic Hungarian month names are in `names-dates-hu.md`. Keep a table, because both a helper and
  the main model misread one.

## 5. Identity (same-name people)

- Link only on **two independent features** (house number, both parents, spouse, godparent circle, exact birth
  date), each from a different record (upstream).
- Before declaring identity:
  - **list the rivals** in the parish and why each fails;
  - state what would falsify the link.
- **R11 consistency:** ages at marriage, death and census must agree within a few years. A conflict means **two
  people**, not "a bit off". Implied birth years 6–10 apart are doubtful, and more than 10 apart means two
  people.
- **House numbers** across generations mark one family. Josephine numbering (from about 1770–1786) can be
  renumbered later, so check that.
- **Godparent sibling test:** the same sponsor pair at two couples' baptisms ties the households.
  - **Counter-test:** the rival household must *not* use the same sponsors.
  - One "two couples" pattern turned out to be one remarried man.
- **Same-day weddings (R31)** can link siblings, but **check ages**: two same-name fathers can marry off children
  the same day.
- **Elimination:** a child of the same name who never appears again probably died. Look for the burial.
- Kinship is built **edge by edge**:
  - a child is not attached to the father's wife unless her maternity is shown;
  - co-residence ≠ marriage;
  - a shared surname ≠ siblings.

## 6. Conflicts

1. Log the conflict as its own item in `ISSUES`. Never average.
2. Ask whether two people are involved.
3. Compare when each record was made, who the informant was, and whether it is original and direct.
4. Ask whether both can be true: born vs baptised, hamlet vs parish seat, old vs new jurisdiction.
5. Look for a third record with a discriminating attribute.
6. When a reading is corrected:
   - keep both readings with the locator;
   - re-check every dependent person, link and export;
   - **re-run the searches that used the wrong value**.

## 7. Citations (what was viewed)

Each record citation has three layers:
1. the record: register, volume, folio/page, entry as written;
2. **what was viewed**: image / index entry / transcript / extract, site, stable URL or ARK, image number,
   access date;
3. the archive reference in its native form.

Rules:
- An index hit is cited as "index entry, original image not viewed".
- A file name is not a folio, and `folio.py` maps between them.
- In v2 every fact line has a source in `data/zdroje_faktov.json` with these prefixes:

  | Prefix | Source |
  |---|---|
  | `z:` | record key |
  | `fs:` | FamilySearch ARK |
  | `d:` | log row |
  | `img:` | image |
  | `rod:` | family statement |
  | `dok:` | family document |
  | `sc<year>:` | census |
  | `u<year>:` | urbarial / tax list |

  The web shows them as superscripts.

## 8. Privacy pre-flight (before anything leaves the machine)

1. People with no death record who were born less than about 100 years ago are treated as living.
2. Replace living people, including informants, with initials.
3. Strip contact details.
4. Run a full-text scan of notes, captions and file names.
5. Look at the images themselves.
6. No face recognition and no people-finder sites.
7. Report sensitive findings (illegitimacy, adoption, crime, illness) neutrally, quoting the record. Upstream
   `kontrola.py` CITLIVÉ handles the web.
