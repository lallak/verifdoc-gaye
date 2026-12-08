"""Lot 3 — Deux quantifications du même modèle : débit, mémoire, latence, pass@1.

Usage (machine sans autre calcul en cours, pour ne pas fausser le débit) :
    python src/verifdoc/quantification.py
Sorties :
  - resultats/quantification.jsonl : essais bruts (format taches.jsonl + tokens, tokens_s) ;
  - resultats/quantification.json  : synthèse par modèle (mémoire chargée, taille du fichier, débit médian,
    latence médiane et p95, pass@1).
Chaque modèle est déchargé avant le suivant (keep_alive=0) ; une génération de chauffe précède la mesure.
"""
import json
import statistics
import subprocess
import sys
import urllib.request
from pathlib import Path

MODELES = ["qwen3:1.7b", "qwen3:1.7b-q8_0"]
SORTIE = "resultats/quantification.jsonl"


def api(chemin, corps=None):
    req = urllib.request.Request(f"http://localhost:11434{chemin}",
                                 json.dumps(corps).encode() if corps is not None else None,
                                 {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=900).read())


def main():
    synthese = {}
    tailles_fichier = {m["name"]: m["size"] for m in api("/api/tags")["models"]}
    for m in MODELES:
        for autre in MODELES:  # décharger tous les modèles
            api("/api/generate", {"model": autre, "keep_alive": 0})
        api("/api/generate", {"model": m, "prompt": "Bonjour", "stream": False, "think": False,
                              "options": {"num_predict": 5}})  # chauffe + chargement
        charge = [p for p in api("/api/ps")["models"] if p["name"] == m][0]
        subprocess.run([sys.executable, "src/verifdoc/decodage.py", "--modele", m,
                        "--temperatures", "0", "--sortie", SORTIE], check=True)
        lignes = [json.loads(l) for l in Path(SORTIE).read_text(encoding="utf-8").splitlines() if l.strip()]
        r = [l for l in lignes if l["config"] == f"{m}_t0.0"]
        lat = sorted(l["latence_s"] for l in r)
        synthese[m] = {
            "taille_fichier_go": round(tailles_fichier[m] / 1e9, 3),
            "memoire_chargee_go": round(charge["size"] / 1e9, 3),
            "contexte_charge": charge.get("context_length"),
            "essais": len(r),
            "pass@1": round(sum(l["reussi"] for l in r) / len(r), 3),
            "debit_median_tokens_s": round(statistics.median(l["tokens_s"] for l in r), 2),
            "latence_mediane_s": round(statistics.median(lat), 2),
            "latence_p95_s": lat[min(len(lat) - 1, int(0.95 * len(lat)))],
        }
        print(m, synthese[m], flush=True)
    Path("resultats/quantification.json").write_text(json.dumps(synthese, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
