# VérifDoc : assistant de documentation pour `sortedcontainers`

Lalla GAYE · Groupe n° 9 · Cours « Large Language Models », 2026

Assistant local qui répond en français sur la bibliothèque `sortedcontainers` 2.4.0 à partir de sa documentation,
cite ses sources, refuse d'inventer des fonctions et vérifie son code en l'exécutant dans un bac à sable.

**Résultat principal** (qwen3:1.7b Q4_K_M, sur un portable sans GPU) :
- **Questions sur l'API** : la recherche hybride RRF par symbole fait passer l'exactitude jugée de 0,20 sans
  RAG à 0,72 avec RAG, et les faux refus de 0,73 à 0,21 (latence médiane 10,8 s).
- **Code** : l'agent outillé n'améliore pas le modèle seul (pass@5 0,60 dans les deux cas, pass@1 0,31 contre
  0,36) et coûte 11 fois plus de temps.
- **Sécurité** : les défenses du bac à sable font passer le taux de succès des attaques de 0,56 à 0, pour 6 ms
  de plus par exécution.

Détails, échecs et recommandation : [analyse-erreurs.md](analyse-erreurs.md) et [journal-decisions.md](journal-decisions.md).

## Matériel utilisé
PC portable, Intel Core i5-1235U, 16 Go de RAM, Windows 11, sans GPU. Tous les chiffres du rapport ont été
obtenus sur cette machine, y compris l'entraînement LoRA (sur processeur, environ 1 heure).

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
Les modèles Hugging Face (SmolLM2-135M, SmolLM2-360M-Instruct, Qwen3-0.6B pour le tokenizer,
intfloat/multilingual-e5-small pour la recherche dense) sont téléchargés au premier lancement. Ensuite,
`HF_HUB_OFFLINE=1` évite tout accès réseau. Sous Windows, lancer Python avec `PYTHONIOENCODING=utf-8`.

## Reproduction
Toutes les commandes se lancent depuis la racine du dépôt.

| Commande | Durée sur cette machine | Ce qu'elle produit |
|---|---|---|
| **`python scripts/reproduire.py --rapide`** | **2 min 30** | **tous les tableaux (`resultats/tableaux.md`) et toutes les figures (`figures/`) à partir de `resultats/`, tests des tâches rejoués** |
| `python scripts/reproduire.py --complet` | ~10 h | relance toutes les expériences ci-dessous, puis `--rapide` |
| `python src/verifdoc/preparer_corpus.py` | secondes | `data/corpus/sortedcontainers.jsonl` (corpus nettoyé et complété) |
| `python src/verifdoc/stats_corpus.py --tokenizer Qwen/Qwen3-0.6B` | secondes | taille du corpus (symboles, mots, tokens) |
| `python src/verifdoc/generer_lora.py` | ~1 min | `data/lora/train.jsonl`, `data/lora/test.jsonl` |
| `python src/verifdoc/verifier_taches.py <solutions.py>` | secondes | vérifie les tâches avec des solutions de référence |
| `python src/verifdoc/tokenisation.py` | ~1 min | `resultats/tokenisation.json` (lot 2) |
| `python src/verifdoc/preparer_ppl.py` | secondes | `data/ppl/` (textes des 3 catégories de perplexité) |
| `python src/verifdoc/perplexite.py` | quelques min | `resultats/ppl.jsonl`, `resultats/ppl_calcul_main.json` |
| `python src/verifdoc/vrai_faux.py` | ~1 min | `resultats/vrai_faux.jsonl` |
| `python src/verifdoc/decodage.py` | ~30 min | `resultats/decodage.jsonl` (15 tâches × 5 essais × 4 températures) |
| `python src/verifdoc/quantification.py` | ~15 min | `resultats/quantification.json(l)` (Q4_K_M contre Q8_0) |
| `python src/verifdoc/lora.py` | ~1 h | LoRA sur SmolLM2-360M-Instruct : `resultats/format.jsonl`, `lora_pertes.jsonl`, `lora.json` ; adaptateur dans `sorties_lora/` (non versionné) |
| `python src/verifdoc/lora_generer.py --max-new 512` | ~10 min | régénération depuis l'adaptateur (configuration `smollm2-360m_lora_512`) |
| `python src/verifdoc/decoupage.py --tailles 100 200 300 500` | ~1 min | `data/index/` (découpages par symbole et par fenêtres, non versionné) |
| `python src/verifdoc/recherche.py` | ~2 min | `resultats/recherche.jsonl` (BM25, dense, RRF × symbole, fenêtres de 200) |
| `python src/verifdoc/recherche.py --decoupages fenetre100 fenetre200 fenetre300 fenetre500 --sortie resultats/recherche_taille.jsonl` | ~2 min | expérience de paramètre (taille des fenêtres) |
| `python src/verifdoc/generation.py` | ~25 min | `resultats/generation.jsonl` (sans RAG, RAG BM25, RAG RRF × 40 questions) |
| `python src/verifdoc/juger.py exporter` / `importer` | secondes | jugement humain de l'exactitude (`resultats/a_juger.csv`) |
| `python src/verifdoc/agent.py` | ~3 h | `resultats/taches.jsonl` et `resultats/trajectoires/` (4 configurations × 15 tâches × 5 essais) |
| `python src/verifdoc/attaques.py` | ~1 h 15 | `resultats/attaques.jsonl` et `resultats/trajectoires_attaques/` (12 attaques × 2 configurations × 3 essais) |
| `python src/verifdoc/expansion.py` | ~1 min | `resultats/recherche_expansion.jsonl` (correction testée du lot 7) |
| `python src/verifdoc/figures.py` | secondes | les 6 figures de `figures/` |

Chaque tableau se régénère aussi avec `evaluer.py` (commandes exactes dans `resultats/tableaux.md`).
Les mesures de latence supposent qu'aucun autre calcul lourd ne tourne en même temps : lancer les expériences une
par une. Les scripts reprennent là où ils s'étaient arrêtés (les essais déjà présents sont sautés).

## Organisation du dépôt
```
data/brut/              sources brutes (corpus du kit, guide utilisateur, licence sortedcontainers, Wikipédia)
data/corpus/            corpus nettoyé et complété, indexé par le RAG
data/ppl/               textes des trois catégories de la mesure de perplexité
data/lora/              données d'adaptation LoRA (train / test)
data/attaques/          canari « fichier secret » des attaques du lot 6
data/                   questions.jsonl, taches.jsonl, attaques.jsonl, SOURCES.md
src/verifdoc/           scripts du projet (un par expérience) ; bac_a_sable.py et agent.py pour le lot 5
scripts/reproduire.py   régénération des tableaux et figures
resultats/              sorties brutes des expériences (lues par evaluer.py), trajectoires de l'agent
figures/                figures du rapport
analyse-erreurs.md      25 échecs classés et recommandation (lot 7)
journal-decisions.md    hypothèses, résultats et décisions, dans l'ordre
plan/                   livrable 1
```

## Limites connues
- **Mesures** : 5 essais par tâche et 3 par attaque ; les écarts de 0,03 à 0,05 entre configurations sont dans
  le bruit. L'exactitude est jugée par une seule personne sur 25 questions, et les 40 questions n'ont pas de
  second annotateur.
- **Bac à sable** : sous Windows, il n'y a ni blocage réseau ni cloisonnement des fichiers au niveau du système.
  La protection repose sur l'analyse ast (liste blanche), un délai, un environnement vidé et un objet Job
  (512 Mo, pas de sous-processus). Le code final recopié par l'utilisateur n'est pas protégé.
- **Filtre anti-injection** : par mots-clés, donc contournable par reformulation.
- **Adaptateur LoRA** : seulement 62 % de JSON valide, inutilisable en l'état.
- Détail des 25 échecs : [analyse-erreurs.md](analyse-erreurs.md).

## Licences
Code : MIT (fichier LICENSE). Documentation indexée : Apache-2.0 (sortedcontainers, voir `data/SOURCES.md`).
Textes Wikipédia de la mesure de perplexité : CC BY-SA 4.0. Modèles : voir `verifdoc.json`.
