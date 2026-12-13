"""Lot 7 — Correction testée d'un échec de recherche : questions en français, documentation en anglais.

    python src/verifdoc/expansion.py
    python evaluer.py recherche data/questions.jsonl resultats/recherche_expansion.jsonl

BM25 ne peut pas relier « retirer » à `remove` ni « liste triée » à `SortedList` : sur les reformulations, son
rappel@5 est nul. On ajoute à la requête la traduction anglaise des mots français qu'elle contient, à partir
d'un glossaire GÉNÉRIQUE de vocabulaire des structures triées. Il a été écrit à partir du vocabulaire de la
documentation, pas des réponses attendues : aucune entrée ne nomme une méthode précise d'une question.
Configurations écrites : bm25glossaire_symbole et rrfglossaire_symbole (le dense garde la question d'origine),
à comparer à bm25_symbole et rrf_symbole de resultats/recherche.jsonl.
"""
import json
import re
from pathlib import Path

from recherche import Recherche, rrf

GLOSSAIRE = {
    r"listes? triées?": "SortedList sorted list",
    r"dictionnaires? triés?": "SortedDict sorted dict",
    r"ensembles? triés?": "SortedSet sorted set",
    r"\bclés?\b": "key keys",
    r"\bvaleurs?\b": "value values",
    r"retir\w*|supprim\w*|enlev\w*": "remove discard pop delete",
    r"ajout\w*|insér\w*": "add insert update",
    r"\bpositions?\b|\bindices?\b|\bindex\b": "index position",
    r"compt\w*|combien": "count number occurrences",
    r"parcour\w*|itér\w*": "iterate iterator range",
    r"plus petit\w*|minimum": "smallest minimum first",
    r"plus grand\w*|maximum": "largest maximum last",
    r"doublons?": "duplicate values",
    r"\blire\b|\bobtenir\b|récupér\w*": "get return peek",
    r"\bentre\b|bornes?|intervalle": "between minimum maximum range",
    r"erreur|exception": "raises error",
    r"\bcoup\b|plusieurs|toutes?\b": "all iterable",
}


def etendre(question):
    q = question.lower()
    ajouts = [en for motif, en in GLOSSAIRE.items() if re.search(motif, q)]
    return question + " " + " ".join(ajouts)


def main():
    questions = [json.loads(l) for l in Path("data/questions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    moteur = Recherche("symbole")
    sortie = Path("resultats/recherche_expansion.jsonl")
    with open(sortie, "w", encoding="utf-8") as h:
        for q in questions:
            bm25 = moteur.classement(etendre(q["question"]), "bm25")
            dense = moteur.classement(q["question"], "dense")
            for config, ordre in (("bm25glossaire_symbole", bm25), ("rrfglossaire_symbole", rrf([bm25, dense]))):
                passages = [{k: moteur.passages[i][k] for k in ("id", "symbole", "texte")} for i in ordre[:10]]
                h.write(json.dumps({"qid": q["id"], "config": config, "passages": passages}, ensure_ascii=False) + "\n")
    print(f"écrit {sortie}")


if __name__ == "__main__":
    main()
