# Archive requests, family input, interviews

## 1. `data/archivni_dotazy.md` structure

Group offline items **by where to go**: archive workplace, registry office, library, FamilySearch centre,
diocese, municipality. Give each item:
- a code (`L1`, `N1`, `B1` …);
- ⭐ if it is expected to add ancestors;
- **who** it concerns (č. numbers);
- the record wanted;
- why;
- log references.

At the end of the file:
- a closed-questions list;
- an "online sources done" inventory;
- per branch, a verdict on whether a **trip** is worth it: keep / shorten to an e-mail / cancel.

Items that later become reachable online are struck through with "(back online – N###)", not deleted.

## 2. Rank by payoff

Most branches stop at **one missing 20th-century link** (an administrative gap, or a record still under
retention). Finding it can open 4–6 generations of online research. Rank requests by how much of the tree they
unlock, not by age or convenience.

## 3. Strategy order (cheapest first)

1. Family documents and questions to relatives.
2. **Free availability e-mails:** does the record exist, where is it, what does a scan cost?
3. A FamilySearch-centre visit for restricted films.
4. **One merged, paid written request per archive**, not one per person.
5. Registry offices (for descendants, with proof of descent).
6. Trips.

## 4. Request hygiene

- Choose the custodian by **event-year jurisdiction**, and verify the current official address. Mark unverified
  addresses `[overiť]`. Never guess e-mail addresses.
- Write in the **archive's language** and file it in `dopisy/`.
- Include:
  - exact names in the period's forms;
  - the parish;
  - the years;
  - the record type;
  - the extra fields wanted (parents, house number, margin notes);
  - whether scans already exist;
  - a **cost-confirmation clause**.
- For unknown children, ask for a search by the parents' names. Never put a placeholder name in a required field.
- **Drafting never authorises sending.** The user sends everything. Log the date, recipient and text once sent.
- **Replies are records:**
  - log them;
  - a clerk's summary is in the same independence group as the scan;
  - a negative reply covers only what the archive says it searched.

## 5. Family input

- Keep one question list per parent line, in the family's language. Strike answered items.
- Record statements **verbatim** in `udaje_od_rodiny.md`, with who said it and when.
- Interviews:
  - start with an open narrative, then ask follow-ups;
  - ask "how do you know?" to separate memory from hearsay;
  - keep the hypothesis out of the opening question;
  - pin down whose "grandma" is meant.
- Family printed trees are good maps (`fam`). Verify the youngest baptisms first, in order.

## 6. House-history letters (Slovakia)

Drafts for `reference/dom-sk.md`. Fill the `<…>` fields, check the current address and fees (`[overiť]`), file
the letter in `dopisy/`. The user sends it. Parcel numbers always with the **cadastral territory and its code**.

### 6.1 District cadastral office (LV history, land book, deed collection)

> **Okresný úrad `<okres>`, katastrálny odbor** `[overiť adresu]`
>
> Vec: Žiadosť o výpis z pozemkovej knihy a kópie listín – parcela `<č.>`, k. ú. `<názov>` (`<kód>`)
>
> Dobrý deň,
> skúmam históriu domu súp. č. `<súpisné>` v obci `<obec>` (dnes parcela registra C `<č.>`, LV `<č.>`, k. ú.
> `<názov>`). Prosím o:
> 1. históriu vlastníctva k tejto parcele a k pôvodnej parcele (register E `<č.>`, ak je), vrátane čísla
>    pozemnoknižnej vložky (PKV);
> 2. kópiu (sken) PKV `<č., ak je známe>` – listy A, B a C;
> 3. kópie listín zo zbierky listín, na základe ktorých sa vlastníctvo menilo, najmä z rokov `<od–do>`;
> 4. ak existuje, spis ROEP k týmto parcelám.
>
> Ide o rodinný a historický výskum, nie o právny úkon. Prosím o oznámenie poplatku pred vyhotovením
> (sadzobník `[overiť]`). Kópie stačia elektronicky.
>
> S pozdravom, `<meno, adresa, e-mail>`

### 6.2 ÚAGK – Hungarian cadastral survey (map sheet, house-owner list)

> **Ústredný archív geodézie a kartografie**, Geodetický a kartografický ústav Bratislava `[overiť adresu]`
>
> Vec: Kópie katastrálnej mapy a písomného operátu – k. ú. `<názov>` (`<kód>`), mapovanie `<rok, napr. 185x>`
>
> Dobrý deň,
> prosím o informáciu, či máte pre k. ú. `<názov>` (historicky `<maďarský názov obce>`, stolica `<stolica>`):
> 1. originálnu katastrálnu mapu (1 : 2880) – mapový list s parcelou/domom `<č. parcely z mapy alebo popis
>    polohy>`;
> 2. písomný operát: parcelný protokol a zoznam vlastníkov domov pre túto obec.
>
> Ak áno, prosím o cenu kópií (sken) alebo termín v bádateľni. Ide o rodinný výskum histórie domu.
>
> S pozdravom, `<…>`

### 6.3 SNA / state archive – estate fond or confiscation files

> **`<Slovenský národný archív | Štátny archív v … , pracovisko …>`** `[overiť adresu]`
>
> Vec: Bádateľská otázka – `<panstvo …>` / konfiškácia podľa nariadenia SNR č. 104/1945, obec `<obec>`
>
> Dobrý deň,
> skúmam históriu domu `<súp. č. / parcela>` v obci `<obec>` (`<maďarský názov>`). Prosím o informáciu:
> - či fond `<názov fondu, napr. panstvo … / Povereníctvo pôdohospodárstva a pozemkovej reformy 1945–1951>`
>   obsahuje pre túto obec `<urbáre, súpisy domov, nájomné zoznamy | konfiškačné spisy, zoznamy
>   konfiškovaného majetku>` za roky `<od–do>`;
> - pod akými signatúrami / v ktorých škatuliach, a či je možné objednať skeny a za akú cenu.
>
> Hľadané osoby (ak sú známe): `<meno v dobovej podobe, rok>`.
>
> S pozdravom, `<…>`
