# Access policy: brake, budgets, bot checks

Upstream's `slusne.py` brake and `hlidac_site.py` guard stay. v2 adds **daily budgets**, a stricter **FamilySearch**
policy learned from an account suspension, and a **blocked queue**.

## 1. Principles

1. **Human pace, single items.** Fetch the specific image or query you need. Never bulk-browse books or collections.
2. **Budgets are daily, not only per second.** Bot protection (Imperva, Cloudflare) counts cumulative requests,
   index calls and metadata calls included.
3. **First block signal = full stop** for that host, for every script, helper and browser loop:
   - HTTP 401 (repeated), 403, 429 or 503;
   - "Pardon Our Interruption";
   - a CAPTCHA;
   - a JSON `incidentId`;
   - hourly forced logouts;
   - a warning in the browser ("Příliš mnoho požadavků", "varování 1 z 5"): no more work on that archive that day;
   - an image file that is really HTML.

   Then:
   - run `slusne.py zastav <host> "<reason>"`;
   - reload the tab to kill in-page loops;
   - tell the user.
4. **Never solve, bypass or route around** a block:
   - no CAPTCHA solving;
   - no new network, VPN or mobile data;
   - no other account;
   - no "just one more".
5. **Never retry automatically.** Resume only after the user says the site lets them in again **and** gives a
   fresh OK in this session.
6. If the safety classifier refuses a large queued download, don't work around it. Ask the user for a policy.

## 2. Budgets (defaults; the user may tighten them)

| Host | Queries | Images | Notes |
|---|---|---|---|
| familysearch.org | 1 per ~15 s, still counted in the day | **≈90 per day** (the block came at about 100), ≥30–60 s apart | Big page-by-page batches only when no cheaper test is queued, announced in chat |
| MNL AdatbázisokOnline | Slow; 429 after a batch | — | Resume next day |
| Hungaricana | No limit observed | ≥10 s browser pacing | Still single items |
| Slovakiana | **1 per 10 s**, API included; retries only on IncompleteRead | **1 per 10 s** | Public domain. robots.txt: `Crawl-delay: 10`, no `?search=`, `?filter=` or `?page=` addresses for scripts (use the browser for those). The brake enforces the pace. |
| kramerius.cbvk.cz, kramerius.svkpk.cz | 1 per 10 s | 1 per 10 s | 403 for an hour after about 15 queries in 20 min |
| images.soalitomerice.cz | — | one image at a time, ≥8 s apart | 429 after a series, then a block of up to 8 h; the brake doesn't pace this, you do |
| Czech archives | per upstream `slusne.py` LIMITY / ZAKAZ | per upstream | e.g. MZA 10–15 images/day; Opava about 50/day; Třeboň, eBadatelna, AHMP browser only |

**Tool todo:** add `familysearch.org` and `*.familysearch.org` to `slusne.py` LIMITY, with a **daily counter**
(state in `~/.cache/rodokmen_slusne/`). Expose `slusne.py rozpocet <host>`, which prints how many are left today,
and make in-browser fetch helpers call a local `slusne.py tik <host>` before each request.

## 3. Verifying downloads

After every download:
- run `file <img>`;
- check the size. Many identical small sizes (e.g. 6 KB) mean an HTML block page.

Keep a SHA-256 per file (`cache.py` does this). One HTML-as-jpg means a block: go to §1.3.

## 4. FamilySearch specifics

- **Use the browser the user is logged into.** Never extract cookies or tokens to use outside the page. In-page
  `fetch(…, {credentials:'include'})` from the user's tab is the upstream method.
- **List a whole film with one call:**
  - `GET /platform/records/waypoints/<code>:<path>?cc=<collection>` returns the children of a node, or the image
    ARKs of a volume (pages of 100);
  - `POST /search/filmdatainfo/image-data` → `dgsNum`, then `film-data` → all ARKs.

  Don't step through image metadata one by one: 70 next/prev calls triggered a block.
- **Index search API** (`/service/search/hr/v2/personas`). Quirks:
  - `q.anyPlace` *ranks* but doesn't filter;
  - date ranges were ignored;
  - `f.sex` is a real filter, and splitting by it gets around the 1000-result cap;
  - burial and marriage index rows with an estimated birth year and no place disappear under a place filter, so
    query them separately;
  - use death-type place filters for deaths.
- **Under each image, the "Image Index" table** gives names, ages, parents and the year of the whole page. That is
  quick for sample-and-bisect.
- **Full-text (handwriting) search:** test with rare names before trusting it (R38).
- **Restricted films** ("images not available") open only in a FamilySearch centre. Put them in
  `archivni_dotazy.md`.
- **Getting files into the project:**
  - The viewer's Download button saves to `~/Downloads`, which the sandbox can't read, so the user moves the
    files.
  - Scripted saving goes through `cache.py uloz` (upstream).
  - A local receiver needs the user's terminal, because the sandbox can't bind ports. Chrome blocks https →
    127.0.0.1 fetches (Private Network Access), and `window.open` needs a real click.
  - Run loops from a static FS page, not the viewer, because the viewer SPA reload kills loops.

- **Upstream's `portaly.md` is looser here, so this file wins:** after a 401 or 403 on an image, don't switch to
  reading it from the screen or to the Download button. A 401 means signed out: ask the user to sign in. A 403 is a
  block: §1.3.

## 5. Blocked queue

`pracovni/fs_fronta.md`, from `templates/blocked-queue.md`:
- A table of pending work: task | book key | images (samples first) | purpose | theory.
- Ranges computed from samples.
- A dated **status log** of each block and unblock event, with images fetched per day.
- A **daily plan** within budget, in priority order.
- At the top: **"Don't retry automatically."**

Ledger cells that wait on it read `A (FS-blocked)`.

## 6. Other sites

- Paywalled or login sites (Ancestry, MyHeritage, Arcanum): leads from free snippets only. No account creation.
  403 to automation means browser only, by the user.
- **One exception to "any 403 stops the host":** Kramerius answers 403 for the pages of a single work that isn't
  public. The brake recognises exactly those addresses and doesn't stop the host. Leave that work alone.
- Unknown portals: browser first; find the image source (IIIF, DeepZoom or Zoomify); check robots.txt and the
  terms; single images only; write a small tool later; note it in `poznamky_pro_skill.md`.
