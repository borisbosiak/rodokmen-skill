#!/usr/bin/env python3
"""Společný pomocník pro stav doložení, rok narození a osoby v rodokmenu vícekrát (reference/certainty.md).

Používají ho export webu, kniha, kontrola rozporů (tools/rozpory.py) i skill generate-book – nikdo jiný stav
neodhaduje ze slov v poznámce. Soubor se do skillu generate-book kopíruje beze změny (test hlídá shodu).

  stav(p)                         -> "doc" | "prob" | "prob-low" | "fam" | "mh" | "unk"
  rok_narodenia(k, P, SAME=None)  -> dict(rok=1650, asi=True, zaklad="dítě č. 3146 (* asi 1686) − 30") nebo None
  kanon(k, SAME), vyskyty(SAME)   -> kanonické číslo; {kanonické: [všechna čísla]}
  pocty_v_strome(P, SAME, ego)    -> {osoba: kolikrát je ve stromu ego} – všechny cesty, i nad aliasem potomka
  pocet_vyskytu(k, SAME, P, ego)  -> totéž pro jednu osobu (bez P jen místa v SAME)
"""
import re

STAVY = ("doc", "prob", "prob-low", "fam", "mh", "unk")
POPIS = {
    "cs": {"doc": "doloženo", "prob": "pravděpodobné", "prob-low": "málo jisté", "fam": "údaj od rodiny",
           "mh": "jen z cizího rodokmenu", "unk": "neznámé"},
    "sk": {"doc": "doložené", "prob": "pravdepodobné", "prob-low": "málo isté", "fam": "údaj od rodiny",
           "mh": "len z cudzieho rodokmeňa", "unk": "neznáme"},
}
# Dřívější zápisy: st="prob" a v poznámce značka. Jen výslovné značky – volná slova („len možné“) hlásí rozpory.py.
ZNACKA_PROB_LOW = re.compile(r"\(?\bprob-low\b\)?|\bPROB-LOW\b|\bSPORN[ÉE]\b")
SLABE_SLOVA = re.compile(r"jen možné|len možné|málo jist|málo ist|nejist[éý] (?:spojen|vazb)|neist[éý] (?:spojen|väzb)",
                         re.I)
VEK_SOBASU, VEK_RODICA = 25, 30
_ROK = re.compile(r"\b(1[2-9]\d\d|20\d\d)\b")


def stav(p):
    """Stav osoby podle reference/certainty.md. Dřívější zápis (prob + značka „prob-low“/SPORNÉ v poznámce) → prob-low."""
    p = p or {}
    s = p.get("st") or "unk"
    if s == "plow":
        s = "prob-low"
    if s == "prob" and ZNACKA_PROB_LOW.search(str(p.get("note", ""))):
        return "prob-low"
    return s if s in STAVY else "unk"


def stara_znacka(p):
    """True, když osoba používá starý zápis prob-low (st="prob" + značka v poznámce) – k převodu na st="prob-low"."""
    return (p or {}).get("st") == "prob" and bool(ZNACKA_PROB_LOW.search(str((p or {}).get("note", ""))))


def slabe_slovo(p):
    """Slovo v poznámce, které naznačuje nízkou jistotu, u osoby se stavem prob (k posouzení, ne k automatické změně)."""
    if stav(p) != "prob":
        return None
    m = SLABE_SLOVA.search(str((p or {}).get("note", "")))
    return m.group(0) if m else None


def _rok_v(text):
    m = _ROK.search(str(text or ""))
    return int(m.group(1)) if m else None


def _pribl(text):
    return bool(re.search(r"asi|okolo|kolem|\?|před|pred|po |~|cca|mezi|medzi|≈", str(text or "")))


def rok_explicitny(p):
    """(rok, asi) z pole y nebo z faktu „* …“; (None, False), když rok narození nikde není."""
    p = p or {}
    y = str(p.get("y", "")).strip()
    if y and not y.startswith(("†", "?")) and not re.match(r"^[–-]", y):
        cast = y.split("–", 1)[0] if "–" in y else y
        if not ("†" in cast and "*" not in cast) and not re.match(r"^(po|před|pred)\b", cast.strip()):
            r = _rok_v(cast)
            if r:
                return r, _pribl(cast)
    for f in p.get("f", []):
        if str(f).startswith("*"):
            r = _rok_v(f)
            if r:
                return r, _pribl(f)
    return None, False


def rok_sobasu(p):
    roky = [_rok_v(f) for f in (p or {}).get("f", []) if str(f).startswith(("×", "⚭", "∞"))]
    roky = [r for r in roky if r]
    return min(roky) if roky else None


def kanon(k, SAME=None):
    seen = set()
    while SAME and k in SAME and k not in seen:
        seen.add(k)
        k = SAME[k]
    return k


def vyskyty(SAME):
    """{kanonické číslo: [kanonické + všechna jeho alias čísla]} – jen osoby, které jsou v rodokmenu víckrát."""
    out = {}
    for a in SAME or {}:
        c = kanon(a, SAME)
        out.setdefault(c, [c])
        if a not in out[c]:
            out[c].append(a)
    return {c: sorted(v) for c, v in out.items()}


def pocty_v_strome(P, SAME=None, ego=1):
    """{kanonické číslo: kolikrát je osoba ve stromu předků osoby ego} – počet cest od ego. Projde všechna skutečná
    místa ve stromu; nad aliasem bez zapsaných rodičů pokračuje rodiči kanonického čísla. Předek osoby, která je ve
    stromu dvakrát, je tam tedy dvakrát i bez vlastního aliasu (certainty.md §4)."""
    SAME = SAME or {}
    pocty, zasobnik, kroku = {}, [ego], 0
    while zasobnik and kroku < 2_000_000:
        kroku += 1
        m = zasobnik.pop()
        c = kanon(m, SAME)
        pocty[c] = pocty.get(c, 0) + 1
        for k in (0, 1):
            q = 2 * m + k
            if q not in P and q not in SAME and m in SAME:
                q = 2 * c + k
            if q in P or q in SAME:
                zasobnik.append(q)
    return pocty


def pocet_vyskytu(k, SAME, P=None, ego=1):
    """Kolikrát je osoba v rodokmenu (2 = „dvakrát“). S P: počet cest od ego (pocty_v_strome); bez P jen počet
    jejích míst v SAME (kanonické číslo + aliasy)."""
    if P is not None:
        return pocty_v_strome(P, SAME, ego).get(kanon(k, SAME), 0)
    return len(vyskyty(SAME).get(kanon(k, SAME), [k]))


def rok_narodenia(k, P, SAME=None, _hloubka=0):
    """Rok narození osoby k: výslovný, jinak odhad (vlastní sňatek − 25, narození dítěte v linii − 30).
    Vrací dict(rok, asi, zaklad) nebo None. Odhad se nikdy nezapisuje zpět do dat."""
    c = kanon(k, SAME)
    p = P.get(c) or P.get(k)
    if p is None:
        return None
    for kk in dict.fromkeys((c, k)):
        r, asi = rok_explicitny(P.get(kk))
        if r:
            return dict(rok=r, asi=asi, zaklad="údaj")
    sob = rok_sobasu(p) or rok_sobasu(P.get(k))
    if sob:
        return dict(rok=sob - VEK_SOBASU, asi=True, zaklad=f"sňatek {sob} − {VEK_SOBASU}")
    if _hloubka < 40:
        for slot in vyskyty(SAME).get(c, [k]):   # dítě v linii u kteréhokoli výskytu osoby
            if slot <= 1:
                continue
            dite = slot // 2
            d = rok_narodenia(dite, P, SAME, _hloubka + 1)
            if d:
                return dict(rok=d["rok"] - VEK_RODICA, asi=True,
                            zaklad=f"dítě č. {dite} (* {'asi ' if d['asi'] else ''}{d['rok']}) − {VEK_RODICA}")
    return None


def najstarsi(cisla, P, SAME=None):
    """Nejstarší předci podle (i odhadnutého) roku narození: (rok, asi, [čísla]) nebo (None, False, [])."""
    roky = {}
    for k in cisla:
        r = rok_narodenia(k, P, SAME)
        if r:
            roky[kanon(k, SAME)] = r
    if not roky:
        return None, False, []
    m = min(r["rok"] for r in roky.values())
    kdo = sorted(k for k, r in roky.items() if r["rok"] == m)
    return m, any(roky[k]["asi"] for k in kdo), kdo
