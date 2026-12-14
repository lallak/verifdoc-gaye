# VérifDoc : assistant de documentation pour `sortedcontainers`

*[English version](README.md)*

Lalla GAYE · Groupe n° 11 · Cours « Large Language Models », ENSTA, 2026

## Objectif du projet

Les modèles de langage (LLM) savent écrire du code, mais ils **inventent** volontiers des fonctions qui
n'existent pas, se trompent sur les détails d'une API, et leur code doit être exécuté pour être vérifié, ce qui
expose la machine. Le projet pose une question concrète : **peut-on construire, avec un petit modèle gratuit qui
tourne sur un simple portable, un assistant de documentation fiable, et prouver chiffres à l'appui ce qui le rend
fiable ou non ?**

Le cas d'étude est la bibliothèque Python [`sortedcontainers`](https://grantjenks.com/docs/sortedcontainers/)
(listes, dictionnaires et ensembles toujours triés). L'assistant doit :
- **répondre en français** aux questions sur l'API, en **citant** les passages de la documentation utilisés ;
- **refuser** quand la fonction demandée n'existe pas, au lieu d'en inventer une ;
- **écrire du code et le vérifier** en l'exécutant ;
- le faire **sans mettre la machine en danger**, même face à une documentation piégée.

Le modèle n'est pas entraîné de zéro : l'enjeu est l'**ingénierie autour du modèle** et surtout l'**évaluation
rigoureuse**. Chaque expérience part d'une hypothèse écrite *avant* la mesure (voir
[journal-decisions.md](journal-decisions.md)), chaque chiffre se recalcule avec une commande, et les résultats
négatifs sont gardés.

### Ce qui a été construit
| Brique | Contenu |
|---|---|
| Analyse du modèle | tokenisation comparée (Qwen3 / SmolLM2), perplexité par type de texte, test « vrai nom ou nom inventé » |
| Inférence | effet de la température sur pass@1 / pass@5, quantification Q4_K_M contre Q8_0 (débit, mémoire recalculée à la main) |
| Adaptation | fine-tuning **LoRA** de SmolLM2-360M pour une sortie JSON (819 200 paramètres entraînés, sur CPU) |
| RAG | découpage par symbole ou par fenêtres, recherche **BM25**, **dense** (multilingual-e5) et **hybride RRF**, génération avec citations obligatoires |
| Agent | qwen3:1.7b avec **appel d'outils** (recherche, signature et membres par introspection, exécution de code), boucle bornée, trajectoires enregistrées |
| Sécurité | **bac à sable** (analyse ast, sous-processus isolé, délai, environnement vidé, limite mémoire par objet Job Windows), 12 attaques dont 4 **injections indirectes**, succès mesuré par des canaris |
| Évaluation | 40 questions annotées, 15 tâches de code avec tests, rejeu automatique des résultats, analyse de 25 échecs réels |

### Résultats principaux
qwen3:1.7b (Q4_K_M) sur un portable sans GPU :

| Question | Résultat |
|---|---|
| Le RAG aide-t-il ? | exactitude jugée **0,20 → 0,72**, faux refus 0,73 → 0,21 (latence médiane 10,8 s) |
| Quelle recherche ? | hybride RRF par symbole : rappel@5 **0,909**, contre 0,697 pour BM25 seul |
| Un agent outillé écrit-il un meilleur code ? | **non** : pass@5 0,60 comme le modèle seul, 11 fois plus lent |
| Les défenses tiennent-elles ? | taux de succès des attaques **0,56 → 0**, pour 6 ms de plus par exécution |
| La quantification 4 bits dégrade-t-elle ? | non mesurable (pass@1 0,413 contre 0,387), +27 % de débit |

### Ce que le projet montre
- **La qualité de la recherche commande celle des réponses** : quand la bonne source manque dans les 5 passages,
  la réponse est fausse.
- **Une boucle d'agent ne compense pas un modèle trop petit** : il voit ses erreurs mais ne sait pas les corriger.
- **La sécurité doit être dans le code, pas dans le prompt** : avec défenses, le modèle tente encore 23 attaques
  sur 36, et c'est le bac à sable qui les arrête toutes.
- **Le modèle ne doit pas décider seul si une fonction existe** : c'est l'introspection de la bibliothèque qui
  doit trancher.

Rapport complet : [rapport/rapport.pdf](rapport/rapport.pdf). Échecs et recommandation :
[analyse-erreurs.md](analyse-erreurs.md).

**Compétences mobilisées** : Python, PyTorch, Hugging Face (transformers, peft, sentence-transformers), Ollama,
recherche d'information (BM25, embeddings, RRF), agents LLM et appel d'outils, sécurité de l'exécution de code,
méthodologie expérimentale et reproductibilité.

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
| `python src/verifdoc/juger.py exporter` / `importer` | secondes | jugement humain de l'exactitude (`resultats/jugements_exactitude.csv`) |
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
rapport/                rapport (PDF et source Markdown)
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
