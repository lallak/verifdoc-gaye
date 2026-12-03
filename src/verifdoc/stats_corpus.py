import json, sys
from pathlib import Path

chemin = Path(sys.argv[1] if len(sys.argv) > 1 else "data/corpus/sortedcontainers.jsonl")
lignes = [json.loads(l) for l in chemin.read_text(encoding="utf-8").splitlines() if l.strip()]
textes = [" ".join(str(v) for v in d.values() if isinstance(v, str)) for d in lignes]
tout = "\n".join(textes)
print("entrées (symboles documentés) :", len(lignes))
print("caractères :", len(tout))
print("mots :", len(tout.split()))
print("champs d'une entrée :", list(lignes[0].keys()))