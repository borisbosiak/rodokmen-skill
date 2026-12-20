# Certainty: one definition for research, website and book

This file is the **single source of truth** for the status values in `data/osoby.py`. The research rules
(`SKILL.md` §0, `reference/evidence.md`), the website (`tools/export_web.py`), the printed book (`tools/kniha.py`,
the generate-book skill) and the consistency check (`tools/rozpory.py`) all follow it. Code reads statuses only
through `tools/jistota.py`; nothing guesses a status from words in a note.

## 1. The six values

| `st` | Meaning | Required in the note / data | Book mark | Web label |
|---|---|---|---|---|
| `doc` | Proven: see §2 | record key(s) in `r`; for rule 2b the family source too | ✓ | doloženo |
| `prob` | Data agree (name, parents, place, ages, godparents, house) but no entry states the link; rivals in the searched window excluded | why, rivals considered, range searched | ≈ | pravděpodobné |
| `prob-low` | Plausible on **one** soft argument: age off by 2+ years, one godparent pair, a rival not excluded, years not fully read | the rival or gap, and the test that would upgrade it | ? | málo jisté |
| `fam` | Rests mainly on family memory or family documents; registers only support it | who said it and when (`udaje_od_rodiny.md`) | ◆ | údaj od rodiny |
| `mh` | Someone else's online tree or a DNA match, not checked | the profile URL | ? | jen z cizího rodokmenu |
| `unk` | Placeholder | — | · | neznámé |

`prob-low` is a **real value** of `st` (since 1.2). Older data wrote `st="prob"` with a "(prob-low)" tag in the note;
`jistota.stav()` still reads that tag (and `SPORNÉ`), and `tools/rozpory.py` reports it so it can be migrated.

**SPORNÉ** (disputed) is not a status but a flag in the note: the link is kept, shown like `prob-low`, and never
built on until the deciding test runs.

## 2. When a fact or link is `doc`

A fact or parent link is `doc` when **either**:

- **(a)** it is stated in an entry (register, civil record, census, land book) that the main session **read on the
  image**, and the entry identifies the person unambiguously; **or**
- **(b)** a register or census entry read on the image **agrees** with family documents, a family book or family
  memory (name, dates, parents), and the two together identify the person unambiguously. The note names both.

Not enough for `doc`:
- family sources alone (→ `fam`); gravestones alone (→ `fam`);
- parts of a family compilation that the compiler copied from registers: they are the register's chain, not an
  independent confirmation (→ a note; `evidence.md` §2);
- index rows, AI transcripts, helper readings, other people's trees (→ pointers until read on the image).

Once raised under (b), a `doc` is **not lowered again** by a later session unless a real conflict appears
(`evidence.md` §6). Then the note says what conflicts.

## 3. A person, a fact, a link

`st` on a person is the rating of the **link that ties them to the tree** (child → parent). A `doc` person cannot sit
above a `prob` link without that showing. Facts keep their own source in `r`.

## 4. The same person twice (`SAME`)

When an ancestor appears in more than one slot, `SAME = {alias: canonical}`. The **canonical slot holds the data**:
status, years, facts, note. The alias slot is a stub: `n` plus "= č. X" (or an exact copy). `rozpory.py` reports an
alias whose status, years or name differ from the canonical slot.

**How often a person is in the tree** is the number of **paths** from the book's owner (or č. 1) to them, not the
number of their slots: when a descendant is in the tree twice, everyone above that descendant is there twice too,
without an alias of their own. `jistota.pocty_v_strome(P, SAME, ego)` walks every real position from `ego`; above
an alias with no recorded parents it continues with the canonical number's parents. Books print "dvakrát",
"trikrát" … from this count, and `rozpory.py` checks the words in biographies and stories against it (for č. 1 and
for each book's owner, since the count depends on whose tree it is). "Najmenej / at least" is not checked.

## 5. Birth years and "the oldest ancestor"

`y` holds the years known from the sources. For people with no year, `jistota.rok_narodenia()` **estimates** one, in
this order:
1. the explicit year in `y` or in the `*` fact;
2. the year of the person's own first marriage minus 25;
3. the birth year of their child in the line (explicit or itself estimated) minus 30.

An estimate is always shown as "asi" and never written back into `y` by a tool. "Oldest ancestor" and "oldest year"
in the book and on the web use these estimates, so a deep generation with no written year is not skipped. The oldest
**dated record** is a different measure; label it as such.

## 6. Words in texts

Printed and web texts must match the status: "doložený / doložený zápisom" only for `doc`; "pravdepodobne" for
`prob`; "málo isté / len jedna z možností" for `prob-low`; "podľa rodiny" for `fam`. A `doc` biography does not end
with "Pravdepodobne: …". `rozpory.py` checks these words in `kniha/texty/` before every book build.
