# Running several sessions on one project

Long projects ran best with 3–4 parallel Claude sessions, each owning its own files. This file is optional:
a single-session project ignores it.

## Roles

| Session | Owns (writes) | Does |
|---|---|---|
| **Research** | `data/` (except `teorie.md`), `web/`, `dopisy/`, `pracovni/` | Searches, downloads, helpers, verification, the log, applying decisions to `osoby.py`, rebuilding the web, commits |
| **Theory** | `data/teorie.md`, recipe and ledger outputs | Reads data and transcriptions; writes numbered theories in batches; marks results; grows the recipe; makes **decisions** that research applies |
| **QA / family** | `pribehy/`, `data/udaje_od_rodiny.md` (verbatim family input only) | Answers the user's questions, audits people (date plausibility, stale notes, conflicts), drafts family question lists and archive strategy |
| Side quests | Their own `pracovni/<tag>/` folder | One portal or topic outside the main flow, e.g. Hungaricana or graves |

## Conventions

- `data/SESSIONS.md` lists each session, its owned paths and its **number ranges**. The theory session owns
  `N###`; others draft with `N?`.
- Commit **only your own files, by explicit path**. Never sweep in someone else's work-in-progress.
- Never add a remote, push, publish, send or create accounts. That holds for every session.
- **Notes folder outside the repo**, for status files, generated ledgers and prescreen reports that are not
  project data:
  - `<session>_status.md`: a running status for restarts, with dated bullets, newest last;
  - generated `ledger.md` / `ledger_v2.md`;
  - `handover_<session>_<date>.md` when a session is replaced.

## Handover document

1. Unfinished work: theories sent and pending, batches running.
2. The user's open questions.
3. Questions waiting for the family.
4. Conventions this session followed that the next one must keep.

## Restart protocol (any session)

1. Read `data/STAV.md` (the **Now** block).
2. Read the end of `research_log.md`.
3. Read your status file in the notes folder.
4. Read the PARKED section, if any.
5. Continue.

## STAV.md hygiene

Keep a short **Now** block at the top, at most 15 lines. Move older dated bullets to `## History` (or
`data/STAV_archiv.md`) every few rounds. A long "Rozpracováno" history made restarts slow.
