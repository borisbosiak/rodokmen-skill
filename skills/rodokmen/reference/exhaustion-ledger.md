# Exhaustion ledger

The ledger makes "exhausted" provable. Without it, "I searched everything" is a feeling. With it, every open
end has a row and every strategy a cell.

## The grid

- **Rows:** every direct ancestor, from generation 4 up, who still lacks a father or mother. A SAME alias counts
  once.
- **Columns:** recipe steps. **v1** has R1–R23 for the classic per-person steps. **v2** adds the later
  strategies: R25 R26 R29 R30 R31 R33 R34 R35 R37 R38. Every new recipe step gets a column.
- **Arch.** column: `A` if the deciding record is known to be offline (from `archivni_dotazy.md`).

### Cell legend

| Mark | Meaning |
|---|---|
| `+` | Done, found something, with a concrete source (record key, image or log row) |
| `−` | Done, negative, **with the range read** |
| `x` | The log mentions this step for this person. Attempted, but not yet classified as + or − |
| `t` | Only a theory exists so far |
| `·` | Nothing yet |
| `✓` | Covered by a tree-wide pass (R12, R19) |
| `A` | Archive-only |
| `A (FS-blocked)` | Waiting in the FamilySearch blocked queue |
| `n/a` | Doesn't apply (e.g. house numbers before about 1780, R16 before the 19th century) |

## Generator: `tools/ledger.py`

```
python3 -I tools/ledger.py                    # writes pracovni/ledger.md and ledger_v2.md
python3 -I tools/ledger.py --recipe tools/ledger_recipe.json --out pracovni/
```

How it fills the grid:
1. It reads `P` and `SAME` from `data/osoby.py`.
2. It maps log rows (`research_log.md`) and theory rows (`data/teorie.md`) to persons by `č. N` references. This
   handles ranges and lists.
3. It matches each step's **keyword regex** (from `ledger_recipe.json`) per person: a log hit gives `x`, a
   theory-only hit gives `t`.
4. **Overrides** from helper cell files (`pracovni/pom_*/cells*.txt`, lines like `č. N R6: + (reason)`) win
   over keyword guesses.
5. It prints the count of open `·`/`t` cells per column, so you can pick the cheapest column to close.

The ledger is **a starting map, not a verdict**. Keyword hits can be false positives. Regenerate it every round.

## Closing order (cheapest first)

Work **by column**, not by person:
1. R10 and R21: re-read entries already found (margins, kinship words).
2. R8: house numbers.
3. R6 and R25: godparents, by machine pass first.
4. R13: page reads where an index said "not found".
5. R17: name forms.
6. R20, then the v2 columns.
7. Steps that need FamilySearch go last, and are queued through `access-policy.md`.

Log each closed cell as `č. N Rk: result (source)`, either in a helper's `cells.txt` or in the log row.

## Stop rule

A line is **exhausted online** when:
- no `·` or `t` cell remains in its row, **including rows marked A**, because archive-only ≠ exhausted;
- every v2 strategy has been swept across all open ends;
- every negative carries its range.

Then the row's remaining hope is an archive, family or DNA item, and that must exist in `archivni_dotazy.md`.

## Helper brief for ledger cells

Give each helper 10–20 rows and the column definitions, using `templates/helper-brief.md` plus this block:

- Fill every `·` cell of your rows. Allowed values are only `+ − n/a A`, plus `A (FS-blocked)`.
- **Never `+` without a concrete source** (record key, image file, log row). Use `n/a` only when the check truly
  doesn't apply. Searched and not found is `−`, with the range.
- Read `prepisy.json` and the helper indexes **first**. Most answers are already transcribed.
- **Don't query FamilySearch.** For FS-dependent cells write `· (query: <surname>, <region>)` or
  `· (catalogue: <parish>, <years>)`. The main session runs those.
- Use the exact format `č. N Rk: <value> (<reason with source>)`. Collect every `+` at the top of `summary.md` as
  leads.

## Audits that feed the ledger

- **Gap audit:** every direct ancestor without parents, grouped by
  - beyond online reach;
  - books on disk but no theory yet;
  - worked hard with one concrete step left.
- **Frontier pass:** every open ancestor whose number appears at most once in the theory file. These are the
  people no theory has touched.
- **Consanguinity audit:** `tools/pribuznost.py` (R12/R29). Re-run it after each new SAME alias, and use it to test
  hypothetical links before applying them.
