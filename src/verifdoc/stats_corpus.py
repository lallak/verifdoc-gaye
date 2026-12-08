import argparse, json
from collections import Counter
from pathlib import Path

ap = argparse.ArgumentParser(description="Taille du corpus en symboles, mots et tokens.")
ap.add_argument("chemin", nargs="?", default="data/corpus/sortedcontainers.jsonl")
ap.add_argument("--tokenizer", default=None, help="ex. Qwen/Qwen3-0.6B (nécessite transformers)")
a = ap.parse_args()

lignes = [json.loads(l) for l in Path(a.chemin).read_text(encoding="utf-8").splitlines() if l.strip()]
textes = [" ".join(str(v) for k, v in d.items() if isinstance(v, str) and k != "source") for d in lignes]
tout = "\n".join(textes)
print("entrées :", len(lignes))
print("par type :", dict(Counter(d["type"] for d in lignes)))
print("symboles documentés (hors guide) :", sum(d["type"] != "guide" for d in lignes))
print("caractères :", len(tout))
print("mots :", len(tout.split()))
print("champs d'une entrée :", list(lignes[0].keys()))
if a.tokenizer:
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(a.tokenizer)
    print(f"tokens ({a.tokenizer}) :", len(tok.encode(tout)))
