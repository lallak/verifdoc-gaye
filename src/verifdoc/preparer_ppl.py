"""Lot 2 — Prépare les trois catégories de textes de la mesure de perplexité (data/ppl/).

Usage :
    python src/verifdoc/preparer_ppl.py
Sources (voir data/SOURCES.md) :
  - docstrings.txt : champs `doc` des 75 entrées API du corpus nettoyé ;
  - code.txt       : exemples >>> du corpus + data/brut/test_coverage_sortedlist.py (dépôt sortedcontainers v2.4.0) ;
  - francais.txt   : articles de Wikipédia en français (data/brut/wikipedia_fr/, CC BY-SA 4.0).
"""
import glob
import json
import re
from pathlib import Path

corpus = [json.loads(l) for l in Path("data/corpus/sortedcontainers.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
api = [e for e in corpus if e["type"] != "guide"]

docstrings = "\n\n".join(e["doc"] for e in api)
exemples = "\n".join(l.strip()[4:] for e in corpus for l in e["doc"].splitlines()
                     if l.strip().startswith((">>> ", "... ")))
code = exemples + "\n\n" + Path("data/brut/test_coverage_sortedlist.py").read_text(encoding="utf-8")
articles = []
for f in sorted(glob.glob("data/brut/wikipedia_fr/*.json")):
    page = json.loads(Path(f).read_text(encoding="utf-8"))["query"]["pages"][0]
    texte = re.sub(r"\n=+ .*? =+\n", "\n", page["extract"])  # retire les titres de section
    articles.append(texte.strip())
francais = "\n\n".join(articles)

Path("data/ppl").mkdir(parents=True, exist_ok=True)
for nom, t in [("docstrings", docstrings), ("code", code), ("francais", francais)]:
    Path(f"data/ppl/{nom}.txt").write_text(t + "\n", encoding="utf-8")
    print(f"data/ppl/{nom}.txt : {len(t.split())} mots")
