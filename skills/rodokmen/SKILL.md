---
name: rodokmen
description: >
  Research a family tree from Central European parish and civil registers (Czech lands, Slovakia,
  the former Kingdom of Hungary, Austria) and build a private family website. Use it when the user wants to
  start or continue a rodokmen or ancestor search; read, transcribe or verify a register entry (matrika,
  anyakönyv, Matrikel); find where a line goes next; plan archive requests; or work on the family story or web.
  Also traces the history of a house in Slovakia (owners, parcels, old maps). Triggers: "rodokmen",
  "předci / predkovia", "matriky", "FamilySearch", "who were the parents of", "história domu", "kto býval v našom dome".
---

# rodokmen v2

> Fork of upstream rodokmen, merged up to 0.13.1 (MIT, © Jindřich Šaršon) with a research-method layer on top. Upstream's
> Czech beginner guide is kept verbatim in `reference/upstream-skill.md`: use it for the details of phases 0, 1,
> 3, 4 and 5 (setup, family interview, story, web, publishing) and for the tone with beginners. Upstream's
> Czech reference files (`matriky.md`, `portaly.md`, `metodika.md`, `data.md`, `web.md`, `pribehy.md`,
> `scitani.md`, `instalace.md`, `soukromi.md`) are unchanged and linked from here. **Where an upstream file is looser
> than this file, `reference/certainty.md` or `reference/access-policy.md`, the stricter rule here wins.** Two places
> where upstream is stricter and this fork decided otherwise: a birth stated in a census that you read on the image
> can be `doc` (`certainty.md` §2, not `scitani.md`), and Slovakiana may be read by script or in the browser
> (`access-policy.md` §2, not `portaly.md`). What v2 adds is listed in `V2.md` at the repository root.
>
> The skill also runs in **Codex** (trial). Where the text says Claude, it applies to Codex too, except that the
> network guard hook doesn't work there: nothing stops a direct download, so rule 5 rests on you alone.

## 0. Ground rules (always)

1. **Language.** Answer in the user's language. Quote records verbatim in their own language and script, and keep
   the transcription separate from the translation. Tool messages may stay Czech.
2. **Nothing is a fact until it has been read on the image by the main session.** Index hits, AI transcripts,
   helper readings and online trees are pointers. A fact is `doc` when an entry read on the image states it, **or**
   when an entry read on the image agrees with family documents, a family book or family memory and together they
   identify the person; family sources alone are `fam`. Don't lower such a `doc` again without a real conflict.
   The one definition for research, web and book is `reference/certainty.md`.
3. **Certainty is per fact and per parent link, not only per person.** Use `doc · prob · prob-low · fam · mh ·
   unk` (`prob-low` is a real value of `st`), plus SPORNÉ (disputed: kept, never built on). A link is never
   stronger than its weakest edge. Tools read the status only through `tools/jistota.py`.
4. **Every search is logged, including failures, with the exact range read.** A negative without a range doesn't
   exist. An index "not found" is not a negative until the pages were read. See `reference/search-validation.md`.
5. **Be gentle with sources.** All network access goes through the brake (`tools/slusne.py`). FamilySearch has
   its own pace and restart rules (`access-policy.md` §4). On any 401, 403, 429, CAPTCHA or "Pardon Our Interruption", stop every script
   and helper for that host. **Never bypass, never retry automatically, never switch network.** Wait for the
   user's fresh OK. See `reference/access-policy.md`.
6. **Never send, publish or create accounts.** Letters, e-mails, issues, deploys and sign-ups are drafted only.
   The user sends or approves them in the same session. The same goes for **portal terms** (holocaust.cz, Arolsen):
   show the user the full text printed by `<tool> souhlas`, and run `souhlas ano` only after their explicit yes.
7. **Living people: the project decides.** At setup, ask the user what living relatives may show, and store the
   answer as `"zijici"` in `data/web.json`: `"jmeno"` (name and birth year only, the upstream default) or `"udaje"`
   (all their data). Data, website and book follow it (the book's own `zijici` can differ per variant);
   `tools/rozpory.py` flags living details only under `"jmeno"`. Street addresses and phone numbers stay off the
   web either way. Run the redaction pre-flight before anything leaves the machine (`soukromi.md` +
   `reference/evidence.md` §8).
8. **Don't stop after one round.** Keep going branch by branch until each open end has a logged reason in the
   exhaustion ledger, or only the user can unblock it. Report briefly *while* continuing. See
   `reference/exhaustion-ledger.md`.
9. **Online steps first, then the list.** Before reporting what's left, do every online step that needs no decision
   from the user: census and register images already identified, archive inventories published as PDF, old maps,
   online newspapers and the other free sources in the recipe. The "what's left" list holds only what needs the
   user (questions to the family, sending letters, a login, paid access, a choice between options) or a visit to an
   archive. A list of cheap online steps the session could have done itself is not a report.

## 1. Start of every conversation

1. Read `data/STAV.md`. Its **Now** block holds at most 15 lines: current round, open batches, blockers, PARKED
   state. Then read the last ~40 rows of `data/research_log.md`.
2. Run `python3 -I tools/verze.py` (update check) and `python3 -I tools/slusne.py stav` (active blocks). After a
   project update, run `python3 -I tools/aron_img.py odkazy`: ARON links from older versions open the wrong image, and
   `… odkazy --opravit` fixes them.
3. If `data/teorie.md` has a `# PARKED` section, resume from its ordered list and use **fewer helpers** than
   before.
4. If several sessions share the project, read `data/SESSIONS.md` (who owns which files and number ranges). Write
   only your own files. See `reference/sessions.md`.

## 2. Phases (from upstream; unchanged unless noted)

| Phase | What | Where |
|---|---|---|
| 0 | Setup: Python, Node, ImageMagick, git; `novy_projekt.py` (Codex: add `--codex` only with the user's OK, it opens the network for that project) | `upstream-skill.md`, `instalace.md` |
| 1 | Family interview, documents (originals into `dokumenty/originaly/`, which git skips; convert old `.doc` files locally, never online), GEDCOM import (`fam`, `mh`) | `upstream-skill.md`, `reference/archive-requests.md` §5 |
| 2 | **Registers: the research engine** (below) | this file §3 |
| 3 | Fun facts and story | `pribehy.md` |
| 4 | Local web (`npm run nahled`), rebuilt **every round** | `web.md` |
| 5 | Publishing: opt-in only, never by Claude without an explicit in-session OK | `web.md` |

## 3. The research engine (phase 2)

Phase 2 is a loop of **rounds**. Each round does the following:

1. **Pick work** in this order:
   1. answers the user is waiting for;
   2. tests from the current theory batch (`data/teorie.md`);
   3. the cheapest open column of the exhaustion ledger.
2. **Choose the cheapest path first**, per `reference/recipe.md` §cost-ladder:
   1. what's already on disk (transcriptions, helper indexes, the log);
   2. index queries;
   3. targeted single images;
   4. page-by-page batches (only when nothing cheaper is queued);
   5. archive, family or DNA.
3. **Find the record.** Follow the recipe (`reference/recipe.md`):
   - death first (R1);
   - then the age window, reading every candidate (R2, with the age-inflation rule);
   - then marriage (R3/R4), siblings (R5), godparents (R6), …
   - **Czech lands: first find where the village was registered in that year**, then the book:
     `tools/fary.py hledej <village>`; if it isn't there, search the archive catalogue by *village* through every
     results page and save the finding with `fary.py zapis`. If a record isn't found twice, go back to this question
     instead of browsing another round.
   - Before opening a book, `tools/knihy.py ukaz <key>` shows its index, the image where each year starts and the
     folio conversion. Add what you learn with `knihy.py zapis` (`data.md`). Both overviews are shared by all
     projects in `~/.rodokmen_sdilene`, so **no ancestors' names in them**.
   - Births after about 1910 and whole households: censuses 1857–1921 (`scitani.md`).
   - For portals, use `portaly.md` (Czech) or `reference/sources-sk-hu.md` (Slovakia, Hungary, FamilySearch).
4. **Verify on the image**, using the reading protocol in `reference/evidence.md` §3. Helper readings need
   `overit.py`. Read from crops of a **full-resolution** image, not a shrunken page. Always check the first letter of
   a surname (`matriky.md` → Čtení písma). Go through disputed readings yourself first, from images already on disk
   and with a stronger model if you have one (`matriky.md` → Sporná čtení); only what is left goes to the user.
5. **Write up** with upstream's mandatory 6 steps (`data.md`):
   - volume;
   - record;
   - crop;
   - highlight box;
   - transcription and translation;
   - person.

   After renumbering ancestors, fix references to their numbers too (`data.md` → Odkazy na osoby).

   v2 adds two things: a **source line per fact** (`data/zdroje_faktov.json`) and a **link rating** for each new
   parent edge.
6. **Log** one row per search in `research_log.md`, with the range read and "verified from image" or "helper
   reading, unverified".
7. **Mark** theory results and ledger cells. If a new kind of search worked, add it to the recipe as the next
   R-number and **sweep it across all open ends**.
8. **Close the round:**
   - do the remaining online steps first (rule 9), then report;
   - `kontrola.py` (it also runs `tools/rozpory.py`: aliases out of step, old `prob-low` tags, yearless oldest
     generation, living people with details, book texts that contradict the data). Fix the "OPRAVIT" lines or
     list them for the user;
   - update HYPOTEZY boxes and fun facts;
   - rebuild the local web;
   - fix broken links;
   - commit by explicit path (`deník <N>: …`).

### 3.1 Theories

Anything that needs more than one search becomes a **numbered theory** in `data/teorie.md`. It has:
- a claim;
- the evidence so far;
- an ordered **Test**, cheapest first, with preconditions;
- an **Apply** rule;
- **Odds**.

Theories are generated from:
- the gap audit;
- the frontier pass;
- unused clues in transcriptions already on disk;
- family input;
- the user's ideas.

Run them in batches of 5–20. See `reference/theory-loop.md` and `templates/theory.md`.

### 3.2 Exhaustion

`tools/ledger.py` builds the ancestor × strategy grid from `osoby.py`, the log, the theory file and helper
`cells.txt` files. Close it column by column, cheapest first. A line is "exhausted online" only when no `·` or
`t` cell remains. "Archive-only" doesn't count as exhausted. See `reference/exhaustion-ledger.md`.

### 3.3 Helpers (subagents)

Use helpers to read many images or to mine transcriptions:
- **at most 9 images (double pages) per helper**;
- a common brief (`templates/helper-brief.md`);
- output files `hits.txt`, `progress.txt` and `summary.md` (plus `cells.txt` for ledger work);
- **proof of reading** per image: first and last date, and the first name read.

Rules:
- Helpers never touch `data/` and never use the browser or FamilySearch.
- Use one helper per archive at most.
- Give the helper the book card (`knihy.py ukaz <key>`) and ask back what to add to it. Catalogue searches are read
  to the last results page.
- The main session verifies every hit before rating it.

See `reference/helpers.md`.

### 3.4 Same-name people and links

Before you link two records:
1. list every same-name rival in the parish and why each fails;
2. run R11 (ages agree across all events);
3. check house numbers and the godparent circle, **with the counter-test**: the rival household must not share
   the sponsors;
4. if the line has dispensations or a SAME alias, re-run `tools/pribuznost.py`.

### 3.5 When a line stalls

Use the stalled-line playbook in `reference/recipe.md` §stalled:
1. re-read what you hold;
2. build the timeline;
3. FAN club;
4. collaterals;
5. widen place, then time, then record type, then name form;
6. escalate.

Never fill a gap with a guessed parent.

### 3.6 Family book for print

When the user wants a printed book for relatives (a gift, a reunion), use `tools/kniha.py`. It turns all
ancestors of one person into an A4 PDF for ring binding, with real page numbers, a map, stories, record crops
and biographies. Biographies are written by helpers under the honesty rules in `reference/kniha.md`: the
certainty goes into the sentence, and nothing is added that isn't in `osoby.py`. The PDFs contain living
relatives, so keep them out of git and never publish them. In Claude Code on macOS, run the PDF step outside
the sandbox. See `reference/kniha.md`.

Before building, ask the user two things. First, how much to print about **living relatives** (`zijici`): only the
name and birth year as on the web, or their facts too, without addresses or phone numbers. Second, whether to add
the optional closing chapters "Rodina dnes" (the reader's descendants and siblings) and "Můj příběh" (lined pages for
the reader's memories). "Rodina dnes" needs partners, children and years of the living family, so collect them in
Phase 1 when a book is likely.

`kniha.py` runs `tools/rozpory.py` before every build. Fix or show the user every "OPRAVIT" line first: a ✓
biography that ends "Pravdepodobne", "doložený" for a `prob` person, "trikrát" for someone who is in the tree twice,
a birth date that differs from the data. Statuses, birth years (with estimates for yearless ancestors) and duplicate
people come from `tools/jistota.py`, as in research and on the web (`reference/certainty.md`).

### 3.7 House history (Slovakia)

When the user asks about a **house** (who built or owned it, who lived there, what stood there before), switch to
house mode: `reference/dom-sk.md`. Anchor on the **parcel and its cadastral territory**, not the house number,
which changed in 1784–90 and with later renumbering. Start with `tools/kataster_sk.py adresa "<ulica číslo, obec>"`
(today's parcel, title-sheet number, old-map cut-outs, firms at the address), then draft one request to the district
cadastral office for the land-book history (`reference/archive-requests.md` §6). Owners on today's title sheet and
current residents are living people: keep their names in local notes only. Family members found in the house join
the tree as usual; everyone else stays in the house timeline with a source.

Record each house in `data/domy.py` (format in the template file): owners, residents, events and house numbers over
time, with `k=` linking people to `data/osoby.py`. `tools/domy.py mapy <key>` saves today's cadastre and the
1920–34 military survey around the house into `mapy/` and prints the `mapy=[…]` lines. The website then gets a
**Domy** page and one page per house: a "who was here when" chart, a timeline, an owner table, old and new maps side
by side (overlaid with a slider when the cut-out is the same), and a "Domy" box on each linked ancestor's page.
Run `tools/domy.py kontrola` before rebuilding the site (dom-sk.md §8).

For every house also answer **"does it still stand?"** (dom-sk.md §4a): today's building with the old súpisné číslo
(`kataster_sk.py supisne`), old maps and orthophotos in one window (`mapa`, `ortofoto`), Street View, and the old
land books and village plans on Hungaricana (`kataster_sk.py odkazy` prints the browser searches; Hungaricana refuses
scripts). Record the answer as `existencia` in `data/domy.py`.

## 4. Feedback to the skill maintainer

Keep upstream's mechanism: generic lessons go to `poznamky_pro_skill.md` with no family data. When the user wants
to send them, they go as an issue to this fork (https://github.com/borisbosiak/rodokmen-skill/issues), not to the
original author: this fork is maintained separately.

## 5. Reference map

| File | Contents |
|---|---|
| `reference/certainty.md` | **The one definition of doc / prob / prob-low / fam / mh / unk** (incl. the family-documents rule), duplicates, birth-year estimates, wording; read by research, web and book |
| `reference/evidence.md` | Ratings per fact/link, independence groups, citations, reading protocol, age rules, identity, conflicts, privacy pre-flight |
| `reference/recipe.md` | R1–R38b strategies, cost ladder, stalled-line playbook, K-series enrichment |
| `reference/exhaustion-ledger.md` | Grid, legend, generator, closing order, stop rule |
| `reference/theory-loop.md` | Theory format, statuses, batches, marking, PARKED |
| `reference/helpers.md` | Subagent sizing, brief, output schema, verification, prescreens, full-book indexes |
| `reference/sessions.md` | Multi-session ownership, numbering, handover, notes folder |
| `reference/access-policy.md` | Brake, budgets, bot-check handling, blocked queue, FamilySearch specifics |
| `reference/sources-sk-hu.md` | FamilySearch Slovakia/Hungary, Slovakiana, Hungaricana, MNL, graves, military, emigration |
| `reference/names-dates-hu.md` | Hungarian orthography, Latin/HU/SK/DE name equivalents, alias/vulgo/house names, month names, status terms |
| `reference/search-validation.md` | False-empty checks, coverage tiers, positive controls |
| `reference/archive-requests.md` | Retention rules, payoff ranking, request hygiene, interviews, house-history letters (§6) |
| `reference/dom-sk.md` | House history in Slovakia: parcel-anchored owner chain, house-number pitfalls, maps, `kataster_sk.py`, house pages (`data/domy.py`, `domy.py`) |
| `reference/kniha.md` | Printed family book: variants, texts, biography rules, translation, page-number mechanics, printing |
| `reference/upstream-skill.md` | Upstream 0.13.1 SKILL.md (Czech), verbatim: phases, tone, record write-up details, full tool table |
| `reference/scitani.md` | Upstream: censuses 1857–1921 in the Czech lands, archive by archive (`portafontium.py scitani`) |
| upstream `matriky.md`, `portaly.md`, `metodika.md`, `data.md`, `web.md`, `pribehy.md`, `instalace.md`, `soukromi.md` | unchanged, except one Slovak graves entry in `portaly.md` |

**Upstream tools new in 0.13** (all through the brake; details in `portaly.md`): `zayt.py` (Jewish registers and
*familianti* books), `cintoriny.py` (Slovak graves), `obeti.py`, `arolsen.py`, `mauthausen.py` (victims of WWII; the
first two need the user's consent, rule 6), `brno_encyklopedie.py`, `portafontium.py scitani`, `ahmp_odkaz.py`,
`fary.py`, `knihy.py`. All settings: `docs/nastaveni.md` at the repository root.

**More Slovak graves:** `hroby_sk.py` searches virtualnycintorin.sk (cemeteries only; people and stones in the browser),
cemetery.sk and pohrebiska.sk. What each site covers, how to cite and rate it: `sources-sk-hu.md` §4.1.
