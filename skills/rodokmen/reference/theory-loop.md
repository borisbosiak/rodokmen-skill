# Theory loop

Upstream has `HYPOTEZY` (display boxes) and `ISSUES` (questions). v2 adds a **working theory file**,
`data/teorie.md`, which drives research. HYPOTEZY on the web are summaries generated from it, written by hand
each round.

## 1. Numbering

| Prefix | Use |
|---|---|
| `N###` | Theories. Sub-steps get letter suffixes (`N<a>b`) |
| `C#` | Unlinked candidates: people who might be ours |
| `K#` | Enrichment tasks (`recipe.md` §K) |
| `R#` | Recipe steps |

**One session owns numbering.** Others draft with `N?` and get numbers when the batch is sent (see
`sessions.md`).

## 2. Format

Use `templates/theory.md`:

```
### N<a> – <claim in one line, e.g. "č. N is the daughter of X and Y of village Z">
Evidence so far: <facts with log numbers / record keys>, rivals: <…>
Test (order):
  (a) <cheapest – on disk / index>            [on disk | index | light FS | images with OK]
  (b) only if (a) gives <condition>: <…>
  (c) …
Apply: (a)+(b) agree and (c) doesn't contradict → prob; only (a) → prob-low (rival: …); else note only.
Odds: low | medium | good        Tags: [doc]/[gen]/[guess]   Test codes: O online, A archive, F family, D DNA
```

Rules:
- **Write preconditions explicitly:** "Don't start (b) if (a) gives …". A conditional step that runs before its
  precondition wastes a batch.
- Every theory ends with an **Apply** rule decided *before* the test. This prevents rating creep after the fact.
- Name the **rival** explanation and how the test separates them.

## 3. Lifecycle

```
draft → sent (batch U, order k) → running → confirmed | negative | partial | not online → A (archive) | parked
                                         ↘ follow-ups (new N###) ↗
```

**Marking** happens in the theory file:

```
Log <n> → N<a> confirmed (Apply: prob) ✔
Log <n+1> → N<b> negative (<years> read, images <from>–<to>)
Log <n+2> → N<c> not online → A (archivni_dotazy L<k>)
```

The ✔ means the decision has been applied to `osoby.py`.

**Updates** to the theory file are headed:

```
# Update <date> (<U>): log <N…> and theories N<a>–N<b>
```

Each update holds:
- a short report: confirmed / negative / not online;
- follow-ups;
- decisions ("Decision → apply prob to č. N");
- any recipe addition.

The research session applies the decisions and logs "theory decisions (update U)".

## 4. Where theories come from

1. **Gap audit and frontier pass** (`exhaustion-ledger.md`).
2. **Unused clues on disk.** This is the biggest yield: full death indexes, godparent lines and margins in
   transcriptions that were made for another question.
3. **Per-ancestor recipe pass:** for each open end, which R-steps could still apply?
4. **Family input and the user's questions.** Asking "any other resource?" produced whole new strategy series.
5. **Follow-ups on newly found generations.** Every confirmed parent opens the next generation's R1–R6.

## 5. Batches

- 5–20 theories per batch, with an **Order** line, cheapest first:
  1. on disk;
  2. index;
  3. targeted images;
  4. large batches;
  5. archive.
- Group theories that read the same film or book, so each image is fetched once.
- Say how long the batch will take at the FamilySearch pace (~40 s per page, `access-policy.md` §4) before sending.

## 6. PARKED (usage limits, outside waits)

When the account nears its usage limit, or the work waits on the outside world, put a section **at the top** of
the theory file:

```
# PARKED until <date/time> – do not forget
1. <next test, with its preconditions>
2. …
Waiting on: <archive replies, family answers, FS unblock, user decisions>
Resume with: one session, ≤2 helpers.
```

Mirror it in the `STAV.md` **Now** block. Remove it when resumed.

## 7. Recipe growth

When a theory succeeds through a kind of search not yet in the recipe:
1. add it as the next R-number in `recipe.md` (project copy) and add the ledger keyword;
2. sweep it across **all open ends**, by helper with a ledger brief;
3. put a `v2:` or `upstream:` note in `poznamky_pro_skill.md`.
