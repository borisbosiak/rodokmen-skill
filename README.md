# Rodokmeň – skill pre Claude Code (slovenská verzia)

![Rodokmeň z matrík a rodinný web – vejár predkov, mapa a zaujímavosti](docs/banner.jpg)

Claude vás prevedie tvorbou rodokmeňa **od rodinných spomienok cez digitalizované matriky až po rodinný web
a tlačenú rodinnú knihu**. Skill je pre ľudí, ktorí genealógiu nikdy nerobili a neprogramujú: technickú prácu robí
Claude, vy dodávate znalosť rodiny a rozhodujete.

Táto verzia je **upravená pre slovenské a uhorské matriky** a pridáva **rodinnú knihu na tlač (PDF)**.

**Aktuálna verzia: 1.3.0 (vydaná 27. 12. 2026).** Prehľad zmien je v [CHANGELOG.md](CHANGELOG.md), technický
popis úprav v [V2.md](V2.md).

## Pôvod a autorstvo

Skill vychádza zo skillu [**rodokmen-skill**](https://github.com/sarsonj/rodokmen-skill) od Jindřicha Šaršona,
ktorý vznikol pre české matriky a rodinný web. Celý základ – postup práce, nástroje pre české archívy, výrezy
zápisov, kontrola dát, rodinný web s vejárom predkov a mapou – je jeho práca. Táto verzia vznikla na jeho verzii
0.12.3, obsahuje jeho zmeny až po verziu 0.13.1 a vyvíja sa samostatne, **nie je to oficiálna verzia pôvodného autora**. Chyby a otázky k tejto
verzii preto patria [sem](https://github.com/borisbosiak/rodokmen-skill/issues), nie pôvodnému autorovi.

Niektoré postupy sú prevzaté z [sliday/genealogy-research](https://github.com/sliday/genealogy-research)
(podrobnosti v súbore [NOTICE](NOTICE)). Nápad na históriu domu je zo skillu
[vzoha/dejiny-domu-skill](https://github.com/vzoha/dejiny-domu-skill) (MIT), upravený pre slovenské pramene.

## Čo je oproti pôvodnému skillu nové

- **Slovenské a uhorské pramene.** Ako fungovali farnosti, filiálky a stolice v Uhorsku, kde sú matriky
  (FamilySearch, štátne archívy), sčítania ľudu, pozemkové a daňové súpisy, cintoríny, vojenské a vysťahovalecké
  záznamy. Návod na písomné žiadosti do archívov a na matričné úrady.
- **Mená a dátumy v uhorských matrikách.** Latinské, maďarské, slovenské a nemecké podoby krstných mien
  a priezvisk, maďarské názvy obcí, latinské skratky a dátumy podľa sviatkov.
- **Prísnejšia práca s dôkazmi.** Pri každom údaji aj pri každom spojení rodič–dieťa je uvedené, ako je istý
  (doložený, pravdepodobný, málo istý, podľa rodiny). Skill má zoznam 39 overovacích postupov a eviduje, čo už
  bolo pri každom predkovi prehľadané, aby sa nič nehľadalo dvakrát a nič sa nevynechalo. Výskum, web aj kniha
  používajú jednu definíciu istoty ([reference/certainty.md](skills/rodokmen/reference/certainty.md)); doložené
  je aj to, v čom sa zápis z matriky zhoduje s rodinnými dokladmi.
- **Kontrola rozporov.** Po každom kole výskumu a pred stavbou knihy Claude porovná dáta, web a texty knihy: osobu,
  ktorá je v rodokmeni dvakrát s rôznymi údajmi, „doložený“ pri pravdepodobnom predkovi, nesprávne „dvakrát/trikrát“,
  iný dátum narodenia v životopise. Čo smie byť o žijúcich príbuzných, rozhoduje každý projekt sám.
- **Vek v starých záznamoch.** Pravidlá, ako odhadnúť rok narodenia z veku pri úmrtí alebo sobáši, keď ľudia
  vek často preháňali.
- **Pomocníci a dlhý výskum.** Postup, ako Claude rozdelí čítanie veľa snímok medzi pomocníkov a výsledky sám
  overí, a ako viac relácií naraz pracuje na jednom rodokmeni bez toho, aby si prepisovali prácu.
- **Šetrnosť k archívom.** Pomalé, pevné tempo pre FamilySearch a limity pre ďalšie portály, aby účet ani IP adresa neboli
  zablokované.
- **Pramene z pôvodného skillu 0.13.** České sčítania 1857 – 1921, židovské matriky (zayt.org), hroby na cintoriny.sk,
  obete 2. svetovej vojny (holocaust.cz a Arolsen Archives až po vašom súhlase s ich podmienkami, Mauthausen)
  a spoločný prehľad fár a kníh pre všetky vaše rodokmene.
- **Slovenské hroby.** Okrem cintoriny.sk hľadá Claude aj na virtualnycintorin.sk (tam nájde cintoríny, náhrobky si
  otvorí v prehliadači), cemetery.sk a pohrebiska.sk. Nájomcov hrobov, teda žijúcich ľudí, nevypisuje.
- **Rodinná kniha na tlač.** Z rodokmeňa urobí knihu vo formáte A4 na krúžkovú väzbu: vejár všetkých pokolení,
  rody, mapa, kde predkovia žili, životopisy predkov, príbehy, obrázky a registre. Kniha môže byť po slovensky
  alebo po česky a pre rôznych členov rodiny (od koho sa predkovia počítajú). Návod je v
  [reference/kniha.md](skills/rodokmen/reference/kniha.md).
- **História domu na Slovensku.** Kto dom postavil, vlastnil a kto v ňom býval: skill ide po parcele (nie po čísle
  domu, ktoré sa menilo) od dnešného listu vlastníctva cez pozemkovú knihu až po uhorskú katastrálnu mapu
  z 50. rokov 19. storočia. Nástroj `tools/kataster_sk.py` nájde k adrese parcelu, výrezy dnešnej a starej mapy
  a firmy so sídlom v dome; k tomu vzory žiadostí na katastrálny odbor, do ÚAGK a do archívov. Každý dom môže
  mať na rodinnom webe vlastnú stránku: graf, kto dom držal a kto v ňom býval, časová os, tabuľka vlastníkov
  a stará a dnešná mapa vedľa seba (údaje v `data/domy.py`). Claude zistí aj, či dom ešte stojí (dnešná budova so
  starým súpisným číslom, staré mapy a letecké snímky, pozemkové knihy na Hungaricane). Návod je v
  [reference/dom-sk.md](skills/rodokmen/reference/dom-sk.md).

Čo zostalo z pôvodného skillu bez zmeny: nástroje pre české archívy, rodinný web, ochrana súkromia a brzda
proti zablokovaniu archívom. **Web a hlásenia nástrojov sú zatiaľ po česky.**

> **Skôr než začnete**
>
> Tento skill **nenahrádza genealóga** ani skúseného bádateľa. Je to pomôcka, ktorá vie rýchlo prejsť veľa matrík.
> Umelá inteligencia ale robí chyby: zle prečíta meno, zamení dvoch Jánov z tej istej obce alebo spojí rodiny,
> ktoré k sebe nepatria. Skill sa tomu snaží brániť – pri každom údaji je zdroj a výrez pôvodného zápisu, údaje
> sa navzájom kontrolujú a neisté veci sú označené. Za správnosť rodokmeňa ale ručíte vy. Používate ho na vlastnú
> zodpovednosť.
>
> Kto potrebuje rodokmeň, na ktorý sa dá spoľahnúť (dedičstvo, publikácia, sporné prípady), alebo sa zasekne
> tam, kam matriky nestačia, nech sa obráti na genealóga. Začať môžete pri
> [Slovenskej genealogicko-heraldickej spoločnosti](https://www.sghs.sk) alebo v štátnych archívoch.

## Čo budete potrebovať
- **Claude Code** (aplikácia pre Mac/Windows alebo príkazový riadok) a platené predplatné Claude. Rodokmeň je
  dlhá práca a spotrebuje dosť kreditov; na celý rodokmeň počítajte aspoň s najnižším tarifom **Max**.
  Skúšobne funguje aj **Codex** s vlastným predplatným; strážca siete v ňom nefunguje.
- **Počítač s macOS alebo Windows.**
- Programy **Python 3, Node.js, ImageMagick a git**. Claude skontroluje, čo chýba, a pomôže s inštaláciou.
- **Prehliadač pre Clauda** (doplnok Playwright) na portály, ktoré sťahovanie nástrojom nepúšťajú:
  `/plugin install playwright@claude-plugins-official`, potom reštart.
- Bezplatný **účet na FamilySearch** – väčšina slovenských matrík je tam.
- Na rodinnú knihu: **Google Chrome** a nástroje **poppler** (`pdftotext`, `pdfinfo`). V Claude Code na Macu sa
  krok, ktorý robí PDF, musí spustiť mimo sandboxu (Claude sa opýta).

## Inštalácia

### Ako plugin (odporúčané)
V Claude Code napíšte:
```
/plugin marketplace add borisbosiak/rodokmen-skill
/plugin install rodokmen@rodokmen-skill
```
Potom Claude Code reštartujte.

Ak už máte nainštalovaný pôvodný skill od sarsonj, najprv ho odstráňte (`/plugin` → Marketplaces →
`rodokmen-skill` → Remove), oba majú rovnaký názov.

**Aktualizácie:** v `/plugin` na karte **Marketplaces** vyberte `rodokmen-skill` a zapnite automatické
aktualizácie, alebo ručne:
```
claude plugin marketplace update rodokmen-skill
claude plugin update rodokmen@rodokmen-skill
```

### Codex (skúšobne)
```
codex plugin marketplace add borisbosiak/rodokmen-skill
codex plugin add rodokmen@rodokmen-skill
```
Codex štandardne blokuje internet, preto sa vás pri zakladaní projektu opýta, či ho má pre priečinok rodokmeňa povoliť.

### Ručne
Stiahnite repozitár (**Code → Download ZIP**) a skopírujte priečinok `skills/rodokmen` do `~/.claude/skills/`.
Výsledok: `~/.claude/skills/rodokmen/SKILL.md`. Potom Claude Code reštartujte.

## Prvé spustenie
1. Spustite Claude Code a napíšte napríklad:
   > Chcem urobiť rodokmeň svojej rodiny.

   alebo priamo `/rodokmen`.
2. Claude skontroluje programy, založí priečinok projektu a začne sa pýtať na rodinu. Pripravte si, čo viete
   o rodičoch, starých rodičoch a prarodičoch, a rodinné doklady (rodné a sobášne listy, parte, fotky) – stačí ich
   odfotiť mobilom.
3. **Nabudúce otvárajte Claude Code priamo v priečinku projektu.** Claude si prečíta, kde ste skončili, a nadviaže.

## Ako to prebieha
| Fáza | Čo robíte vy | Čo robí Claude |
|---|---|---|
| 0. Príprava | potvrdíte inštaláciu programov | založí projekt |
| 1. Rozhovor | rozprávate, dodáte doklady, opýtate sa príbuzných | zapisuje, číta doklady, navrhuje otázky |
| 2. Matriky | rozhodujete sporné miesta | hľadá knihy, číta zápisy, robí výrezy, prepisy a preklady, vedie denník hľadania |
| 3. Príbehy | doplníte rodinné historky, schválite texty | zbiera zaujímavosti, napíše príbeh rodu |
| 4. Web | pozeráte a hovoríte, čo upraviť | stavia web a ukazuje náhľad |
| 5. Kniha | vyberiete, pre koho a v akom jazyku | pripraví texty, vy ich schválite, urobí PDF na tlač |
| Kedykoľvek: dom | poviete adresu domu | nájde parcelu a staré mapy, pripraví žiadosti na kataster a do archívov |

Matriky idú do archívu až po určitom čase od posledného zápisu v knihe: na Slovensku po 100 rokoch (narodenia, sobáše
aj úmrtia), v Česku narodenia po 100, sobáše a úmrtia po 75 rokoch. O mladšie údaje sa žiada na matričnom úrade. Claude vám povie, kedy je to potrebné.

## Čo je v repozitári
```
skills/rodokmen/
  SKILL.md           návod pre Clauda (fázy, pravidlá)
  reference/         podrobné návody: pramene, čítanie matrík, overovanie, mená a dátumy, história domu, web, kniha, súkromie
  tools/             nástroje v Pythone (archívy, výrezy, kontrola dát, web, evidencia prehľadaného, kataster a staré mapy, kniha)
  templates/         šablóny pre dlhý výskum (hypotézy, zadanie pre pomocníka, odovzdanie práce)
  template/          šablóna projektu: prázdne dáta, ukážková rodina, web (Astro)
.claude-plugin/      inštalácia ako plugin
```

## Súkromie
Projekt obsahuje osobné údaje vašej rodiny a zostáva na vašom počítači. Web je chránený rodinnou otázkou a nie
je indexovaný vyhľadávačmi; je to ľahká ochrana proti náhodným návštevníkom, nie trezor. Čo smie byť na webe
o žijúcich ľuďoch (len meno a rok narodenia, alebo všetky údaje), rozhodujete vy; Claude sa opýta na začiatku. **Rodinná kniha obsahuje žijúcich príbuzných – PDF nikde nezverejňujte**, len
vytlačte alebo pošlite rodine. Ak chcete projekt zálohovať na GitHub, použite **súkromný** repozitár.

## Spätná väzba
Chyby, zle prečítané zápisy alebo nápady prosím [založte ako issue](https://github.com/borisbosiak/rodokmen-skill/issues/new).
Issues sú verejné, preto do nich nepíšte údaje o žijúcich ľuďoch.

Claude si počas práce zapisuje do `poznamky_pro_skill.md` (v projekte), čo by sa dalo zlepšiť – bez údajov
o vašej rodine. Nič sa neposiela samo.

## Bezpečnosť
Skill je obyčajný text (návod pre Clauda) a niekoľko skriptov v Pythone; všetko si môžete pred inštaláciou
pozrieť tu v repozitári. Plugin nemá automaticky spúšťaný kód okrem voliteľného strážcu siete, na ktorého sa
Claude opýta pri zakladaní projektu. Skripty zapisujú do priečinka projektu a do vlastnej vyrovnávacej pamäte
(prehľad fár a kníh a vaše súhlasy s podmienkami portálov sú v `~/.rodokmen_sdilene`; ten nemažte)
a pristupujú len k archívnym portálom, databázam hrobov a obetí, mapovým službám a pri zverejnení webu k hostingu, ktorý
si vyberiete. Čo sa dá nastaviť, je v [docs/nastaveni.md](docs/nastaveni.md).
Podrobnosti sú v pôvodnom [README sarsonj/rodokmen-skill](https://github.com/sarsonj/rodokmen-skill#bezpečnost).

## Licencia
[MIT](LICENSE), rovnako ako pôvodný skill. Zachovajte uvedenie autorov: Jindřich Šaršon (pôvodný skill)
a autori úprav v tomto repozitári.
