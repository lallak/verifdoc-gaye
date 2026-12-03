# Documentation déjà extraite des bibliothèques du projet

Extraite le 2 décembre 2026 avec `outils/extraire_doc.py` (docstrings et signatures des symboles publics).
C'est votre **point de départ** : vous n'avez pas besoin d'internet pour commencer le lot 1. Copiez dans votre
dépôt, sous `data/corpus/`, le ou les fichiers de VOTRE bibliothèque, puis nettoyez-les et complétez-les.

Pour que `evaluer.py` vérifie les symboles et que le code s'exécute, installez **exactement** la version
ci-dessous (`pip install pint==0.26.2`, etc.). Si `pip` refuse cette version sur votre Python, installez la
plus récente compatible, relancez `python outils/extraire_doc.py <module> data/corpus/<module>.jsonl` et notez
la version dans `verifdoc.json`.

| Groupe | Paquet pip | Version | Licence (PyPI) | Fichier(s) | Symboles | Mots |
|---|---|---|---|---|---|---|
| 1 | `pint` | 0.26.2 | BSD-3-Clause | `corpus/pint.jsonl` | 338 | 12544 |
| 2 | `uncertainties` | 3.2.3 | BSD | `corpus/uncertainties.jsonl` | 84 | 6366 |
| 3 | `simpy` | 4.1.2 | MIT | `corpus/simpy.jsonl` | 100 | 3663 |
| 4 (trinôme) | `networkx` | 3.7 | BSD-3-Clause | `corpus/networkx.algorithms.shortest_paths.jsonl`, `corpus/networkx.algorithms.flow.jsonl` | 82 | 23512 |
| 5 | `tenacity` | 9.2.1 | Apache-2.0 | `corpus/tenacity.jsonl` | 66 | 1291 |
| 5 | `cachetools` | 8.0.5 | MIT | `corpus/cachetools.jsonl` | 46 | 505 |
| 6 | `more-itertools` | 11.2.1 | MIT | `corpus/more_itertools.jsonl` | 183 | 16188 |
| 7 | `python-dateutil` | 2.9.0.post0 | Apache-2.0 / BSD (double licence) | `corpus/dateutil.jsonl` | 92 | 7046 |
| 8 | `jsonschema` | 4.26.0 | MIT | `corpus/jsonschema.jsonl` | 40 | 2259 |
| 9 | `sortedcontainers` | 2.4.0 | Apache-2.0 | `corpus/sortedcontainers.jsonl` | 75 | 4339 |
| 10 | `toolz` | 1.2.0 | BSD-3-Clause | `corpus/toolz.jsonl` | 81 | 5277 |
| 11 | `marshmallow` | 4.4.0 | MIT | `corpus/marshmallow.jsonl` | 113 | 6438 |
| 12 | `click` | 8.5.0 | BSD-3-Clause | `corpus/click.jsonl` | 215 | 15746 |
| réserve | `pyparsing` | 3.1.1 | MIT | `corpus/pyparsing.jsonl` | 257 | 19641 |
| réserve | `boltons` | 26.2.0 | BSD | `corpus/boltons.iterutils.jsonl`, `corpus/boltons.strutils.jsonl`, `corpus/boltons.timeutils.jsonl` | 100 | 8004 |
| réserve | `glom` | 25.12.0 | BSD | `corpus/glom.jsonl` | 118 | 12041 |
| réserve | `lark` | 1.3.1 | MIT | `corpus/lark.jsonl` | 233 | 8882 |
| réserve | `cattrs` | 26.2.1 | MIT | `corpus/cattrs.jsonl` | 121 | 3822 |
| réserve | `parse` | 1.22.4 | MIT | `corpus/parse.jsonl` | 25 | 1000 |
| réserve | `tabulate` | 0.10.0 | MIT | `corpus/tabulate.jsonl` | 8 | 2093 |

Format d'une ligne : `{"id", "type", "module", "signature", "doc", "version"}`. L'`id` est le nom
complet du symbole (par exemple `pint.UnitRegistry.wraps`) : c'est lui que vous mettez dans le champ `symbole`
des preuves de vos questions et des passages de vos résultats.

Ce que l'extraction ne contient PAS, et que vous pouvez ajouter (licence à vérifier, à noter dans `data/SOURCES.md`) :
le guide utilisateur et les tutoriels de la documentation en ligne, les exemples du dépôt de la bibliothèque,
le journal des modifications (pour les questions sur ce qui a changé entre deux versions).
