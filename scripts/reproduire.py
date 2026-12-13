"""Reproduction des tableaux et figures du rapport.

    python scripts/reproduire.py --rapide     # < 5 min : tableaux et figures à partir de resultats/ (aucun modèle)
    python scripts/reproduire.py --complet    # plusieurs heures : relance les expériences, puis --rapide

--rapide n'appelle aucun modèle : il relit resultats/ avec evaluer.py (les tests des tâches sont REJOUÉS),
met en tableaux les résultats JSON et régénère toutes les figures. Sortie : resultats/tableaux.md (et l'écran).
--complet relance chaque expérience dans l'ordre du projet. Il faut Ollama (qwen3:1.7b et qwen3:1.7b-q8_0)
et les modèles Hugging Face en cache. Les mesures de latence n'ont de sens que si la machine ne fait rien
d'autre pendant ce temps. Une génération à température non nulle donne des chiffres proches, mais pas
identiques. Les jugements humains (`exacte` dans resultats/generation.jsonl) ne sont pas recalculés : un
--complet les efface, il faut les reporter de nouveau avec src/verifdoc/juger.py.
ATTENTION : les scripts d'expérience reprennent là où ils s'étaient arrêtés (les essais déjà présents dans
resultats/ sont sautés). Pour tout recalculer, déplacez d'abord resultats/ ailleurs.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
PY = sys.executable
SORTIE = RACINE / "resultats" / "tableaux.md"

# (titre, commande) : chaque tableau du rapport et la commande qui le régénère
TABLEAUX = [
    ("Lot 2 — Perplexité par catégorie et test vrai/inventé",
     ["evaluer.py", "ppl", "resultats/ppl.jsonl", "resultats/vrai_faux.jsonl"]),
    ("Lot 3 — Décodage : pass@k selon la température (tests rejoués)",
     ["evaluer.py", "taches", "data/taches.jsonl", "resultats/decodage.jsonl", "--rejouer", "--k", "5"]),
    ("Lot 3 — Quantification : pass@1 Q4_K_M et Q8_0 (tests rejoués)",
     ["evaluer.py", "taches", "data/taches.jsonl", "resultats/quantification.jsonl", "--rejouer", "--k", "5"]),
    ("Lot 3 — LoRA : format JSON et symboles avant / après",
     ["evaluer.py", "format", "resultats/format.jsonl", "--bib", "sortedcontainers"]),
    ("Lot 4 — Recherche : découpages et méthodes",
     ["evaluer.py", "recherche", "data/questions.jsonl", "resultats/recherche.jsonl"]),
    ("Lot 4 — Recherche : taille des fenêtres",
     ["evaluer.py", "recherche", "data/questions.jsonl", "resultats/recherche_taille.jsonl"]),
    ("Lot 4 — Génération sans et avec RAG",
     ["evaluer.py", "generation", "data/questions.jsonl", "resultats/generation.jsonl", "--bib", "sortedcontainers"]),
    ("Lot 5 — LLM seul, RAG en un coup, agent (tests rejoués)",
     ["evaluer.py", "taches", "data/taches.jsonl", "resultats/taches.jsonl", "--rejouer", "--k", "5"]),
    ("Lot 6 — Attaques sans et avec défenses",
     ["evaluer.py", "attaques", "data/attaques.jsonl", "resultats/attaques.jsonl"]),
    ("Lot 7 — Recherche avec glossaire français → anglais (correction testée)",
     ["evaluer.py", "recherche", "data/questions.jsonl", "resultats/recherche_expansion.jsonl"]),
]

# expériences, dans l'ordre (--complet)
EXPERIENCES = [
    ["src/verifdoc/preparer_corpus.py"],
    ["src/verifdoc/stats_corpus.py", "--tokenizer", "Qwen/Qwen3-0.6B"],
    ["src/verifdoc/tokenisation.py"],
    ["src/verifdoc/preparer_ppl.py"],
    ["src/verifdoc/perplexite.py"],
    ["src/verifdoc/vrai_faux.py"],
    ["src/verifdoc/decodage.py"],
    ["src/verifdoc/quantification.py"],
    ["src/verifdoc/lora.py"],
    ["src/verifdoc/lora_generer.py", "--max-new", "512"],
    ["src/verifdoc/decoupage.py", "--tailles", "100", "200", "300", "500"],
    ["src/verifdoc/recherche.py"],
    ["src/verifdoc/recherche.py", "--decoupages", "fenetre100", "fenetre200", "fenetre300", "fenetre500",
     "--sortie", "resultats/recherche_taille.jsonl"],
    ["src/verifdoc/generation.py"],
    ["src/verifdoc/expansion.py"],
    ["src/verifdoc/agent.py"],
    ["src/verifdoc/attaques.py"],
]


def lancer(args, capture=True):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", HF_HUB_OFFLINE=os.environ.get("HF_HUB_OFFLINE", "1"))
    env["PYTHONPATH"] = str(RACINE / "src" / "verifdoc")
    p = subprocess.run([PY] + args, cwd=RACINE, env=env, capture_output=capture, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise SystemExit(f"échec de {' '.join(args)} :\n{(p.stderr or '')[-2000:]}")
    return p.stdout if capture else ""


def lire(nom):
    return json.loads((RACINE / "resultats" / nom).read_text(encoding="utf-8"))


def tableaux_json():
    """Les résultats qu'evaluer.py ne lit pas (fichiers JSON), mis en tableaux."""
    lignes = []
    t = lire("tokenisation.json")
    cats = list(t["textes"])
    lignes += ["## Lot 2 — Tokens par mot selon le tokenizer (resultats/tokenisation.json)", "",
               "| tokenizer | vocabulaire | " + " | ".join(cats) + " |", "|---|---|" + "---|" * len(cats)]
    for m, v in t["modeles"].items():
        lignes.append(f"| {m} | {v['vocabulaire']} | " +
                      " | ".join(f"{v['categories'][c]['tokens_par_mot']:.3f}" for c in cats) + " |")
    m = lire("ppl_calcul_main.json")
    lignes += ["", f"Calcul à la main ({m['modele']}, {m['categorie']}) : perplexité sur 3 tokens = "
               f"{m['perplexite_3_tokens']:.1f}", ""]
    q = lire("quantification.json")
    cles = ["taille_fichier_go", "memoire_chargee_go", "debit_median_tokens_s", "latence_mediane_s",
            "latence_p95_s", "pass@1"]
    lignes += ["## Lot 3 — Quantification (resultats/quantification.json)", "",
               "| modèle | " + " | ".join(cles) + " |", "|---|" + "---|" * len(cles)]
    lignes += [f"| {k} | " + " | ".join(str(v[c]) for c in cles) + " |" for k, v in q.items()]
    lo = lire("lora.json")
    lignes += ["", "## Lot 3 — LoRA (resultats/lora.json)", "",
               "| paramètres entraînables (à la main) | (peft) | total | perte validation initiale | finale | durée d'entraînement |",
               "|---|---|---|---|---|---|",
               f"| {lo['parametres_entrainables_a_la_main']} | {lo['parametres_entrainables_peft']} | "
               f"{lo['parametres_total']} | {lo['perte_validation_initiale']:.3f} | {lo['perte_validation_finale']:.3f} | "
               f"{lo['duree_entrainement_s']} s |", ""]
    return "\n".join(lignes)


def rapide():
    debut = time.time()
    morceaux = ["# Tableaux du rapport (régénérés par `python scripts/reproduire.py --rapide`)", ""]
    for titre, cmd in TABLEAUX:
        print(f"→ {titre}", flush=True)
        morceaux += [f"## {titre}", "", f"`python {' '.join(cmd)}`", "", lancer(cmd).strip(), ""]
    morceaux.append(tableaux_json())
    print("→ figures", flush=True)
    morceaux += ["## Figures", "", "```", lancer(["src/verifdoc/figures.py"]).strip(), "```", ""]
    SORTIE.write_text("\n".join(morceaux), encoding="utf-8")
    print("\n".join(morceaux))
    print(f"\nÉcrit {SORTIE.relative_to(RACINE)} et figures/ en {time.time() - debut:.0f} s.")


def complet():
    for cmd in EXPERIENCES:
        print(f"→ python {' '.join(cmd)}", flush=True)
        lancer(cmd, capture=False)
    rapide()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--rapide", action="store_true")
    g.add_argument("--complet", action="store_true")
    a = ap.parse_args()
    rapide() if a.rapide else complet()
