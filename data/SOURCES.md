# Sources du corpus

Bibliothèque : [sortedcontainers](https://pypi.org/project/sortedcontainers/) **2.4.0**, licence **Apache-2.0**
(vérifiée dans `donnees/BIBLIOTHEQUES.md`, licence publiée sur PyPI au 2 décembre 2026, et dans les
métadonnées du paquet installé : `License: Apache 2.0`, classifieur `License :: OSI Approved :: Apache Software License`).
La licence Apache-2.0 autorise la reproduction et la modification de la documentation, avec conservation de la
notice de licence : elle est copiée dans `data/brut/LICENSE-sortedcontainers`.

| Source | Version | Licence | Fichier brut | Utilisation |
|---|---|---|---|---|
| Documentation extraite de l'API, fournie dans le kit (`donnees/corpus/sortedcontainers.jsonl`) | 2.4.0 | Apache-2.0 | `data/brut/sortedcontainers_kit.jsonl` | corpus RAG, questions, données LoRA |
| Guide utilisateur `docs/introduction.rst` du dépôt [grantjenks/python-sortedcontainers](https://github.com/grantjenks/python-sortedcontainers/tree/v2.4.0), tag `v2.4.0` | 2.4.0 | Apache-2.0 | `data/brut/introduction.rst` | corpus RAG |

## Construction du corpus

Le corpus final `data/corpus/sortedcontainers.jsonl` est produit par :

```bash
python src/verifdoc/preparer_corpus.py
```

Une entrée par ligne, avec les champs `id`, `type`, `module`, `signature`, `doc`, `version` et `source`.

**Nettoyage des 75 entrées de l'API** :
- rôles Sphinx retirés en gardant le texte : `:func:`SortedDict.popitem`` devient `` `SortedDict.popitem` ``, et `:doc:`Sorted Containers<index>`` devient `Sorted Containers` (123 occurrences : 97 `:func:`, 12 `:class:`, 7 `:exc:`, 6 `:doc:`, 1 `:attr:`) ;
- espaces de fin de ligne et lignes vides multiples supprimés ;
- aucune entrée retirée : les 40 preuves de `data/questions.jsonl` restent toutes retrouvées après nettoyage.

**Complément : guide utilisateur** :
- directives reST (`.. contents::`, `.. currentmodule::`, cibles de liens) retirées, liens réduits à leur texte ;
- une entrée par section, de type `guide`, d'identifiant `guide.introduction.<section>` (sans préfixe `sortedcontainers.` puisque ce ne sont pas des symboles) ;
- 7 sections : installation, sorted_list, sorted_key_list, caveats, sorted_dict, sorted_set, migrating.

## Taille du corpus

Mesurée avec `src/verifdoc/stats_corpus.py`, sur la concaténation des champs texte de chaque entrée sauf `source` :

```bash
python src/verifdoc/stats_corpus.py --tokenizer Qwen/Qwen3-0.6B
```

| Mesure | Kit brut | Corpus final |
|---|---:|---:|
| Entrées | 75 | 82 |
| Symboles documentés | 75 | 75 |
| Sections de guide | 0 | 7 |
| Caractères | 36 430 | 63 647 |
| Mots | 4 777 | 8 730 |
| Tokens (tokenizer Qwen3-0.6B) | 9 870 | 16 757 |
| Tokens (tokenizer SmolLM2-135M) | | 19 318 |

Symboles par type : 57 méthodes, 7 classes, 5 propriétés, 4 modules, 2 fonctions.

## Textes de la mesure de perplexité (lot 2)

Produits dans `data/ppl/` par `python src/verifdoc/preparer_ppl.py` ; ils ne font pas partie du corpus RAG.

| Catégorie | Source | Licence | Fichier brut |
|---|---|---|---|
| docstrings | champs `doc` des 75 entrées API du corpus nettoyé | Apache-2.0 | `data/corpus/sortedcontainers.jsonl` |
| code | exemples `>>>` du corpus, et fichier `tests/test_coverage_sortedlist.py` du dépôt sortedcontainers, tag `v2.4.0` | Apache-2.0 | `data/brut/test_coverage_sortedlist.py` |
| français | articles de Wikipédia en français « Algorithme de tri » (révision 241229562) et « Arbre binaire de recherche » (révision 229986906), récupérés le 08/12/2026 par l'API de Wikipédia (`prop=extracts`, texte brut), titres de section retirés | CC BY-SA 4.0 (attribution : contributeurs de Wikipédia) | `data/brut/wikipedia_fr/` |
