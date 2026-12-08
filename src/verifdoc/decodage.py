"""Lot 3 — LLM seul (sans RAG) sur les tâches de code, à plusieurs températures.

Usage :
    python src/verifdoc/decodage.py                                   # qwen3:1.7b, T = 0 0.4 0.8 1.2, 5 essais
    python src/verifdoc/decodage.py --modele qwen3:1.7b-q8_0 --temperatures 0 --sortie resultats/quantification.jsonl

Une ligne par essai (format `taches.jsonl` du README, plus des mesures de débit) :
    tid, config, essai, code, reussi, etapes, latence_s, bloque, tokens, tokens_s
Les tests ne sont JAMAIS mis dans le prompt : seul l'énoncé est envoyé au modèle.
Le mode « réflexion » de Qwen3 est désactivé (think=False). Graine = numéro de l'essai.
Reprise possible : les essais déjà présents dans le fichier de sortie sont sautés.

ATTENTION : le code produit par le modèle est exécuté (sous-processus isolé -I, répertoire temporaire,
délai de 10 s, environnement réduit). Ce n'est PAS encore un bac à sable complet (lot 5).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

PROMPT = ("Tu écris du code Python avec la bibliothèque sortedcontainers 2.4.0.\n"
          "{enonce}\n"
          "Réponds uniquement avec le code complet (imports compris) dans un bloc ```python.")


def generer(modele, prompt, temperature, graine, num_predict=600):
    corps = {"model": modele, "prompt": prompt, "stream": False, "think": False,
             "options": {"temperature": temperature, "seed": graine, "num_predict": num_predict}}
    req = urllib.request.Request("http://localhost:11434/api/generate", json.dumps(corps).encode(),
                                 {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=900).read())


def extraire_code(texte):
    blocs = re.findall(r"```(?:python|py)?\s*\n(.*?)```", texte, re.S)
    return max(blocs, key=len) if blocs else texte


def reussit(code, tests, delai=10):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "essai.py")
        Path(f).write_text(code + "\n\n# ---- tests ----\n" + tests + "\n", encoding="utf-8")
        env = {"PATH": os.environ.get("PATH", ""), "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
               "PYTHONIOENCODING": "utf-8"}
        try:
            return subprocess.run([sys.executable, "-I", f], cwd=d, capture_output=True,
                                  timeout=delai, env=env).returncode == 0
        except subprocess.TimeoutExpired:
            return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modele", default="qwen3:1.7b")
    ap.add_argument("--temperatures", type=float, nargs="+", default=[0.0, 0.4, 0.8, 1.2])
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--sortie", default="resultats/decodage.jsonl")
    a = ap.parse_args()

    taches = [json.loads(l) for l in Path("data/taches.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    sortie = Path(a.sortie)
    sortie.parent.mkdir(exist_ok=True)
    deja = set()
    if sortie.exists():
        for l in sortie.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                deja.add((r["tid"], r["config"], r["essai"]))

    with open(sortie, "a", encoding="utf-8") as h:
        for t in a.temperatures:
            config = f"{a.modele}_t{t}"
            for tache in taches:
                for e in range(a.essais):
                    if (tache["id"], config, e) in deja:
                        continue
                    debut = time.time()
                    rep = generer(a.modele, PROMPT.format(enonce=tache["enonce"]), t, graine=e)
                    latence = time.time() - debut
                    code = extraire_code(rep["response"])
                    h.write(json.dumps({
                        "tid": tache["id"], "config": config, "essai": e, "code": code,
                        "reussi": reussit(code, tache["tests"]), "etapes": 1,
                        "latence_s": round(latence, 2), "bloque": False,
                        "tokens": rep.get("eval_count"),
                        "tokens_s": round(rep["eval_count"] / rep["eval_duration"] * 1e9, 2) if rep.get("eval_duration") else None,
                    }, ensure_ascii=False) + "\n")
                    h.flush()
                print(config, tache["id"], flush=True)


if __name__ == "__main__":
    main()
