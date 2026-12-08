"""Nettoie et complète le corpus sortedcontainers (lot 1).

Usage :
    python src/verifdoc/preparer_corpus.py

Entrées (data/brut/, voir data/SOURCES.md) :
  - sortedcontainers_kit.jsonl : documentation extraite fournie dans le kit (75 symboles) ;
  - introduction.rst           : guide utilisateur du dépôt sortedcontainers, tag v2.4.0 (Apache-2.0).
Sortie :
  - data/corpus/sortedcontainers.jsonl : entrées API nettoyées + guide découpé par section.

Nettoyage des docstrings :
  - rôles Sphinx retirés, texte gardé : :func:`SortedDict.popitem` -> `SortedDict.popitem` ;
    :doc:`Sorted Containers<index>` -> Sorted Containers ;
  - espaces de fin de ligne et lignes vides multiples supprimés.
Guide :
  - directives reST (.. contents::, .. currentmodule::, cibles de liens) retirées ;
  - liens `texte`_ -> texte ; "::" de bloc littéral -> ":" ;
  - une entrée par section de second niveau, type "guide",
    id "guide.introduction.<section>" (pas de préfixe sortedcontainers : ce n'est pas un symbole).
"""
import json
import re
from pathlib import Path

BRUT = Path("data/brut")
SORTIE = Path("data/corpus/sortedcontainers.jsonl")
VERSION = "2.4.0"


def nettoyer_roles(texte):
    texte = re.sub(r":doc:`([^`<]+?)\s*<[^`>]+>`", r"\1", texte)
    texte = re.sub(r":doc:`([^`<]+)`", r"\1", texte)
    texte = re.sub(r":(?:func|meth|class|exc|attr|mod|data|obj|ref):`~?([^`]+)`", r"`\1`", texte)
    return texte


def nettoyer_espaces(texte):
    lignes = [l.rstrip() for l in texte.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lignes)).strip()


def nettoyer_rst(texte):
    lignes = []
    for l in texte.splitlines():
        s = l.strip()
        if s.startswith(".. ") or s in (":local:",):
            continue  # directives et cibles de liens
        lignes.append(l)
    texte = "\n".join(lignes)
    texte = nettoyer_roles(texte)
    texte = re.sub(r"`([^`<]+?)\s*<[^`>]+>`_", r"\1", texte)  # `texte <url>`_
    texte = re.sub(r"`([^`]+)`_", r"\1", texte)                 # `texte`_
    texte = re.sub(r"::\s*$", ":", texte, flags=re.M)           # bloc littéral
    return nettoyer_espaces(texte)


def sections_guide(texte):
    """Découpe un fichier reST en sections de second niveau (titre souligné par ---)."""
    lignes = texte.splitlines()
    sections, titre, debut = [], None, 0
    for i in range(1, len(lignes)):
        if re.fullmatch(r"-{3,}", lignes[i]) and lignes[i - 1].strip() and len(lignes[i]) >= len(lignes[i - 1].strip()):
            if titre is not None:
                sections.append((titre, "\n".join(lignes[debut:i - 1])))
            titre, debut = lignes[i - 1].strip(), i + 1
    if titre is not None:
        sections.append((titre, "\n".join(lignes[debut:])))
    return sections


def main():
    kit = [json.loads(l) for l in (BRUT / "sortedcontainers_kit.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    sortie = []
    for e in kit:
        e = dict(e)
        e["doc"] = nettoyer_espaces(nettoyer_roles(e["doc"]))
        e["source"] = "kit (donnees/corpus/sortedcontainers.jsonl)"
        sortie.append(e)

    guide = (BRUT / "introduction.rst").read_text(encoding="utf-8")
    for titre, corps in sections_guide(guide):
        slug = re.sub(r"[^a-z0-9]+", "_", titre.lower()).strip("_")
        sortie.append({"id": f"guide.introduction.{slug}", "type": "guide", "module": "sortedcontainers",
                       "signature": "", "doc": f"{titre}\n\n{nettoyer_rst(corps)}", "version": VERSION,
                       "source": "docs/introduction.rst, sortedcontainers v2.4.0 (Apache-2.0)"})

    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8") as h:
        for e in sortie:
            h.write(json.dumps(e, ensure_ascii=False) + "\n")
    n_guide = sum(e["type"] == "guide" for e in sortie)
    print(f"{len(sortie)} entrées écrites dans {SORTIE} ({len(sortie) - n_guide} API, {n_guide} sections de guide)")


if __name__ == "__main__":
    main()
