"""Lot 4 — Génération avec un LLM local, sans RAG et avec RAG (sources numérotées, citations obligatoires).

Usage (machine sans autre calcul lourd en cours : la latence est mesurée) :
    python src/verifdoc/generation.py
    python src/verifdoc/generation.py --configs sans_rag rag_rrf_symbole --sortie resultats/generation.jsonl
Puis : python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib sortedcontainers

Configurations : `sans_rag` (le modèle répond de mémoire) et `rag_<methode>_<decoupage>` (5 passages de
recherche.py). Une ligne par réponse : qid, config, reponse, code, passages_fournis, refus, exacte, latence_s.
  - refus  : la réponse contient la phrase de refus demandée (« cette fonction ou option n'existe pas ») ;
  - exacte : null — jugement HUMAIN à reporter à la main (au moins 20 réponses par configuration).
Les essais déjà présents dans le fichier de sortie sont sautés (reprise possible).
"""
import argparse
import json
import re
import time
import urllib.request
from pathlib import Path

from recherche import Recherche

MODELE = "qwen3:1.7b"
CONSIGNE_COMMUNE = (
    "Tu es un assistant de documentation de la bibliothèque Python sortedcontainers 2.4.0. "
    "Réponds en français, brièvement. Écris les noms d'API en entier, par exemple sortedcontainers.SortedList.add. "
    "Si la fonction, la méthode ou l'option demandée n'existe pas, réponds exactement : "
    "« Cette fonction ou option n'existe pas dans sortedcontainers. » et n'invente aucune signature. "
    "Si un exemple de code aide, donne-le dans un bloc ```python.")
CONSIGNE_RAG = (
    " Utilise uniquement les sources fournies. Après chaque affirmation, cite la source entre crochets avec son "
    "identifiant exact, par exemple [sortedcontainers.SortedList.add#0]. Si les sources ne contiennent pas ce "
    "qui est demandé, considère que cela n'existe pas.")
REFUS = re.compile(r"cette (fonction|m[ée]thode|option)[^.\n]{0,40}n.existe pas", re.I)


def chat(messages, num_predict=400):
    corps = {"model": MODELE, "messages": messages, "stream": False, "think": False,
             "options": {"temperature": 0, "seed": 0, "num_predict": num_predict, "num_ctx": 8192}}
    req = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(corps).encode(),
                                 {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=900).read())


def extraire_code(texte):
    blocs = re.findall(r"```(?:python|py)?\s*\n(.*?)```", texte, re.S)
    return max(blocs, key=len) if blocs else ""


def repondre(question, config, moteurs, k=5):
    if config == "sans_rag":
        passages = []
        messages = [{"role": "system", "content": CONSIGNE_COMMUNE},
                    {"role": "user", "content": f"Question : {question}"}]
    else:
        _, methode, decoupage = config.split("_", 2)
        moteurs.setdefault(decoupage, Recherche(decoupage))
        passages = moteurs[decoupage].chercher(question, methode, k=k)
        sources = "\n\n".join(f"[{p['id']}]\n{p['texte']}" for p in passages)
        messages = [{"role": "system", "content": CONSIGNE_COMMUNE + CONSIGNE_RAG},
                    {"role": "user", "content": f"Sources :\n\n{sources}\n\nQuestion : {question}"}]
    debut = time.time()
    rep = chat(messages)["message"]["content"].strip()
    return {"reponse": rep, "code": extraire_code(rep),
            "passages_fournis": [{"id": p["id"], "symbole": p["symbole"]} for p in passages],
            "refus": bool(REFUS.search(rep)), "exacte": None, "latence_s": round(time.time() - debut, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", nargs="+", default=["sans_rag", "rag_bm25_symbole", "rag_rrf_symbole"])
    ap.add_argument("--sortie", default="resultats/generation.jsonl")
    ap.add_argument("--limite", type=int, default=0)
    a = ap.parse_args()
    questions = [json.loads(l) for l in Path("data/questions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    questions = questions[:a.limite or None]
    sortie = Path(a.sortie)
    deja = set()
    if sortie.exists():
        deja = {(r["qid"], r["config"]) for r in map(json.loads, sortie.read_text(encoding="utf-8").splitlines()) if r}
    moteurs = {}
    with open(sortie, "a", encoding="utf-8") as h:
        for config in a.configs:
            for q in questions:
                if (q["id"], config) in deja:
                    continue
                ligne = {"qid": q["id"], "config": config, **repondre(q["question"], config, moteurs)}
                h.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                h.flush()
            print(config, "terminé", flush=True)


if __name__ == "__main__":
    main()
