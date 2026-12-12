"""Lot 4 — Trois recherches (BM25, dense multilingue, hybride RRF) sur les découpages de decoupage.py.

Usage :
    python src/verifdoc/recherche.py                                  # 6 configurations -> resultats/recherche.jsonl
    python src/verifdoc/recherche.py --decoupages fenetre100 fenetre200 fenetre300 fenetre500 \
        --methodes rrf --sortie resultats/recherche_taille.jsonl       # expérience de paramètre
Puis : python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl

Bibliothèque : `Recherche(decoupage).chercher(question, methode, k)` est réutilisée par generation.py et l'agent.
  - BM25 (rank_bm25.BM25Okapi) : minuscules, découpe du snake_case et du CamelCase (bisect_left -> bisect left).
  - dense : intfloat/multilingual-e5-small, préfixes "query: " / "passage: ", cosinus sur vecteurs normalisés ;
    les vecteurs des passages sont mis en cache dans data/index/ (ignoré par git).
  - RRF : score(d) = somme sur les classements de 1 / (k_rrf + rang(d)), k_rrf = 60 (Cormack et al., 2009).
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

DOSSIER = Path("data/index")
ENCODEUR = "intfloat/multilingual-e5-small"
_encodeur = None


def encodeur():
    global _encodeur
    if _encodeur is None:
        from sentence_transformers import SentenceTransformer
        _encodeur = SentenceTransformer(ENCODEUR)
    return _encodeur


def mots(texte):
    texte = re.sub(r"([a-z])([A-Z])", r"\1 \2", texte)  # CamelCase -> Camel Case
    return re.findall(r"[a-zà-ÿ0-9]+", texte.lower())   # le _ sépare aussi les mots


def rrf(classements, k=60):
    scores = {}
    for classement in classements:
        for rang, i in enumerate(classement, 1):
            scores[i] = scores.get(i, 0.0) + 1.0 / (k + rang)
    return sorted(scores, key=scores.get, reverse=True)


class Recherche:
    def __init__(self, decoupage="symbole"):
        self.decoupage = decoupage
        chemin = DOSSIER / f"chunks_{decoupage}.jsonl"
        self.passages = [json.loads(l) for l in chemin.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.bm25 = BM25Okapi([mots(p["texte"]) for p in self.passages])
        self._vecteurs = None

    def vecteurs(self):
        if self._vecteurs is None:
            cache = DOSSIER / f"e5_{self.decoupage}.npy"
            if cache.exists() and np.load(cache).shape[0] == len(self.passages):
                self._vecteurs = np.load(cache)
            else:
                self._vecteurs = encodeur().encode(["passage: " + p["texte"] for p in self.passages],
                                                   normalize_embeddings=True, batch_size=16)
                np.save(cache, self._vecteurs)
        return self._vecteurs

    def classement(self, question, methode, k_rrf=60):
        if methode == "bm25":
            return list(np.argsort(-self.bm25.get_scores(mots(question)), kind="stable"))
        if methode == "dense":
            q = encodeur().encode(["query: " + question], normalize_embeddings=True)[0]
            return list(np.argsort(-(self.vecteurs() @ q), kind="stable"))
        if methode == "rrf":
            return rrf([self.classement(question, "bm25"), self.classement(question, "dense")], k_rrf)
        raise ValueError(methode)

    def chercher(self, question, methode="rrf", k=5, k_rrf=60):
        return [self.passages[i] for i in self.classement(question, methode, k_rrf)[:k]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--decoupages", nargs="+", default=["symbole", "fenetre200"])
    ap.add_argument("--methodes", nargs="+", default=["bm25", "dense", "rrf"])
    ap.add_argument("--k-rrf", type=int, default=60)
    ap.add_argument("--sortie", default="resultats/recherche.jsonl")
    a = ap.parse_args()
    questions = [json.loads(l) for l in Path("data/questions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    Path(a.sortie).parent.mkdir(exist_ok=True)
    with open(a.sortie, "w", encoding="utf-8") as h:
        for d in a.decoupages:
            r = Recherche(d)
            for m in a.methodes:
                for q in questions:
                    passages = r.chercher(q["question"], m, k=10, k_rrf=a.k_rrf)
                    h.write(json.dumps({"qid": q["id"], "config": f"{m}_{d}", "passages": passages},
                                       ensure_ascii=False) + "\n")
                print(f"{m}_{d} : {len(questions)} questions", flush=True)


if __name__ == "__main__":
    main()
