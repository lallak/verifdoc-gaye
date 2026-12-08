# VérifDoc : assistant de documentation pour `sortedcontainers`

> Lalla GAYE (travail seule) · Groupe n° 9 · Cours « Grands modèles de langage », 2026

Assistant local qui répond en français sur la bibliothèque `sortedcontainers` 2.4.0 à partir de sa documentation,
cite ses sources, refuse d'inventer des fonctions et vérifie son code en l'exécutant.
(Résultat principal : à compléter à la fin du projet.)

## Matériel utilisé
PC portable, Intel Core i5-1235U, 16 Go de RAM, Windows 11, sans GPU. Tous les chiffres d'inférence du rapport
ont été obtenus sur cette machine (un GPU gratuit Colab sert uniquement à l'entraînement LoRA).

## Installation
```bash
python -m venv .venv && .venv\Scripts\activate      # Windows  (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
```

Ollama (inférence locale, version 0.40.21), modèles utilisés (voir `verifdoc.json`) :
```bash
ollama pull qwen3:1.7b          # Q4_K_M, 1,4 Go
ollama pull qwen3:1.7b-q8_0     # seconde quantification (lot 3)
```

## Reproduction
| Commande | Durée sur cette machine | Ce qu'elle produit |
|---|---|---|
| `python src/verifdoc/preparer_corpus.py` | secondes | `data/corpus/sortedcontainers.jsonl` (corpus nettoyé et complété) |
| `python src/verifdoc/stats_corpus.py --tokenizer Qwen/Qwen3-0.6B` | secondes | taille du corpus (symboles, mots, tokens) |
| `python src/verifdoc/generer_lora.py` | ~1 min | `data/lora/train.jsonl`, `data/lora/test.jsonl` |
| `python src/verifdoc/verifier_taches.py <solutions.py>` | secondes | vérifie les tâches avec des solutions de référence |
| `python src/verifdoc/tokenisation.py` | ~1 min | `resultats/tokenisation.json` |
| `python src/verifdoc/perplexite.py` | quelques min | `resultats/ppl.jsonl` |
| `python src/verifdoc/vrai_faux.py` | ~1 min | `resultats/vrai_faux.jsonl` |
| `python src/verifdoc/decodage.py` | ~30 min | `resultats/decodage.jsonl` (15 tâches × 5 essais × 4 températures) |
| `python src/verifdoc/preparer_ppl.py` | secondes | `data/ppl/` (textes des 3 catégories de perplexité) |
| `python src/verifdoc/quantification.py` | ~15 min | `resultats/quantification.json(l)` (Q4_K_M contre Q8_0, à lancer seul sur la machine) |
| `python src/verifdoc/lora.py` | ~1 h 30 (CPU) | LoRA sur SmolLM2-360M-Instruct : `resultats/format.jsonl`, `resultats/lora_pertes.jsonl`, `resultats/lora.json` ; adaptateur dans `sorties_lora/` (non versionné) |
| `python evaluer.py format resultats/format.jsonl --bib sortedcontainers` | secondes | JSON valide et symboles existants, avant et après LoRA |
| `python src/verifdoc/figures.py` | secondes | `figures/decodage_passk.png`, `figures/lora_pertes.png` |
| `python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl` | secondes | perplexité, vrai/inventé |
| `python evaluer.py taches data/taches.jsonl resultats/quantification.jsonl --rejouer --k 5` | ~1 min | pass@1 par quantification |
| `python evaluer.py taches data/taches.jsonl resultats/decodage.jsonl --rejouer --k 5` | ~1 min | pass@1, pass@5 par température |
| `python scripts/reproduire.py --rapide` | < 5 min | tableaux et figures du rapport (à venir) |

## Organisation du dépôt
```
data/brut/        sources brutes (corpus du kit, guide utilisateur, licence sortedcontainers)
data/corpus/      corpus nettoyé et complété, indexé par le RAG
data/ppl/         textes des trois catégories de la mesure de perplexité
data/lora/        données d'adaptation LoRA (train / test)
data/             questions.jsonl, taches.jsonl, SOURCES.md
src/verifdoc/     scripts du projet
resultats/        sorties brutes des expériences (lues par evaluer.py)
plan/             livrable 1
```

## Limites connues
À compléter au fil des lots (voir le rapport).

## Licences
Code : MIT (fichier LICENSE). Documentation indexée : Apache-2.0 (sortedcontainers, voir `data/SOURCES.md`).
Modèles : voir `verifdoc.json`.
