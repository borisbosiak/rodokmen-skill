# Search validation: when "not found" is real

Adapted from genealogy-research (`search-validation-and-continuity.md`) and merged with upstream's
"with evidence vs orientational" rule.

## 1. Log every search like this

`| # | date | source (collection, film/DGS, image range) | range read | what was sought (č., name forms) | result | citation |`

The result is one of:
- **found**: "verified from image <ID>", or "helper reading, unverified";
- **negative (with evidence)**: the pages were read, and the range is given;
- **negative (orientational)**: index-only, or a partial read. This **doesn't** stop future searches;
- **not indexed / not online / coverage unknown / blocked**: never "absent".

## 2. Nine checks before logging a negative

1. **Applicability:** does the query cover what you think? A groom-surname marriage query is not a list of all
   marriages. After a name correction, re-run every search that used the old value.
2. **Field meaning:** an index "birth place" may be the residence or the registration place.
3. **Page loaded?** JavaScript tables and counters can show 0 before the rows load.
4. **Parameters applied?** Some APIs silently ignore filters (FS date ranges, `anyPlace`).
5. **Positive control:** query a record you know exists in the same collection. Check the encoding: diacritics
   folded, or mojibake?
6. **Degraded responses:** soft rate-limiting returns empty or short pages. That means blocked, not negative
   (`access-policy.md`).
7. **Pagination:** result caps (FS 1000), page boundaries, "load more".
8. **Match unit:** act vs page vs volume. One index row may cover a whole page.
9. **Paywall placeholders:** blurred or dummy values are not data.

## 3. Coverage tiers per archival unit

For each book or film, record how far it has been worked, in `svazky.json` (`pokryti`) or in the ledger notes:

1. **located**: it exists, and the catalogue entry is known;
2. **accessible**: images are reachable or downloaded;
3. **triaged**: skimmed, or a montage of one column across frames (`scan_montage`-style);
4. **read in full**: for specific years or folios, with gaps noted.

A negative "with evidence" requires tier 4 for the years in question.

## 4. Continuity

- Read the live tracker files, not old summaries.
- Use real timestamps.
- Large scan runs go in small batches, each with an exact **resume frame**.
- Write registers atomically, and only through `zapis.py` for `data/*.json`.
- With parallel workers:
  - one writer per shared file;
  - disjoint number ranges;
  - if any worker hits a block, **all** workers stop on that host.
- A queued patch is not a verified update.
