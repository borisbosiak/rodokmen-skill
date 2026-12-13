# Helpers (subagents)

Helpers do two kinds of work:
- **reading** many images;
- **mining** text already on disk.

They never decide ratings. The main session verifies every hit and writes the data.

## 1. Sizing and models

- **At most 9 images (double pages) per helper.** One helper given about 20 spreads lost image access partway
  through and silently skipped half. Another took 40 minutes for 20.
- 2–4 helpers in parallel. **One per archive or host** at most, and **none in the browser** or on FamilySearch.
- Models:
  - Sonnet-class for routine reading.
  - A stronger model for blind listing of unindexed books, bad handwriting and disputed readings (upstream #279).
  - A cheaper model is fine for text-only mining of transcriptions.
- Before a usage pause, or when resuming from PARKED, use fewer helpers.

## 2. Folder and output contract

Each task gets its own folder `pracovni/pom_<tag>/`. Helpers write **only** there.

| File | Content |
|---|---|
| `hits.txt` | One line per hit: `image | L/R | x0,y0,x1,y1 (fractions of the WHOLE image) | date | exact transcription with (?)` |
| `progress.txt` | Per image: `first date – last date | first name read | read fully / skipped as duplicate / not reached` |
| `summary.md` | Findings, **coverage caveats** (what was *not* read and why), and leads |
| `cells.txt` | For ledger work: `č. N Rk: value (reason with source)` |

The `progress.txt` line is the **proof of reading**. Without it a negative doesn't count, and it is how silent
skips become visible. Refilmed duplicate frames are listed as duplicates, not as "read".

Boxes are given as fractions of the whole image. `ramecek.py` wants coordinates relative to the **crop**, so the
main session converts them. (A `--cela` option on `ramecek.py` is a v2 tool todo.)

## 3. The brief

Use `templates/helper-brief.md`. It holds:
- **Context:**
  - parish and villages;
  - image folder layout and image ranges;
  - the register format **by period** (e.g. "before Oct 1789 the parents column has no father surname");
  - known same-name households to keep apart.
- **One precise question**, and what counts as a hit.
- **Rules:**
  - write only to your folder; never touch `data/`;
  - use `python3 -I`, and `magick` for crop and zoom;
  - view crops with Read, downscaling anything over about 1500 px; crop page halves or row bands to 1100–1800
    px;
  - there is no OCR, so read visually;
  - mark uncertain letters `(?)`;
  - don't stop at the first hit; finish the range;
  - if the range is too big, mark it "not reached" rather than skimming;
  - be honest about coverage.

## 4. Return path

1. Read `summary.md` and `hits.txt`. Check `progress.txt` for gaps.
2. **Verify each key hit on the image** (`overit.py`). Log it "verified from image <ID>", or note the correction.
   About 20 helper misreads were caught this way in one project, including invented hits.
3. Record it (`zapis.py`, `vyrez.py`, `ramecek.py`). For many records at once, write a small batch script that
   calls these tools. Edits to `osoby.py` must assert a unique anchor before replacing it, and back up the file
   first.
4. Log one row per helper range: the range read, negatives, and what was not reached.

## 5. Text-only work (prescreens)

Before any image work, mine what's already transcribed:
- **godparent network** (R25);
- **crisis-year tables** (deaths ≥ 1.8 × the median of y−2…y+2 in one comparable series; prefer register totals
  over index-row counts);
- **coverage per volume or village**.

Each prescreen starts with a **Method and caveats** section and ends with `Test:` lines for the research session.

## 6. Full-book indexes

When one book is central (a whole parish death book, say), download it once, slowly, and have helpers produce a
complete index (`pom_<book>_index/index_*.md` with place, house, date, name, status, age, note). Later questions
on that parish search the index instead of downloading again.

**Record the filter.** An index that keeps only adults over 30 plus surname hits is *not* complete. Write the
filter at the top of each index file. Counts from filtered indexes are floors.

## 7. Side sessions vs helpers

A helper's result comes back in the same turn. A **side session** (`sessions.md`) is for a parallel strand with
its own files, such as theory writing, QA or a separate portal. Don't use side sessions for single reading
tasks.
