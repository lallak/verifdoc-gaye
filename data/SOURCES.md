# Sources du corpus

## `sortedcontainers.jsonl`

- **Bibliothèque** : [sortedcontainers](https://pypi.org/project/sortedcontainers/)
- **Version** : 2.4.0
- **Licence** : Apache-2.0. Vérifiée dans `donnees/BIBLIOTHEQUES.md` (licence publiée sur PyPI au 2 décembre 2026) et dans les métadonnées du paquet installé (`License: Apache 2.0`, classifieur `License :: OSI Approved :: Apache Software License`). Elle autorise la reprise de la documentation, avec citation de la source.
- **Provenance** : fichier copié tel quel depuis `donnees/corpus/sortedcontainers.jsonl` (documentation extraite fournie dans le kit du projet), placé dans `data/corpus/`.
- **Nettoyage** : aucun pour l'instant (à compléter : ce qui est retiré ou corrigé, et pourquoi).
- **Modules couverts** : `sortedcontainers`, `sortedcontainers.sortedlist`, `sortedcontainers.sorteddict`, `sortedcontainers.sortedset`
- **Format** : JSON Lines, une entrée par symbole documenté
- **Champs d'une entrée** : `id`, `type`, `module`, `signature`, `doc`, `version`

## Taille du corpus

Mesurée avec `src/verifdoc/stats_corpus.py` (concaténation des champs texte de chaque entrée) :

| Mesure                       | Valeur |
|------------------------------|-------:|
| Entrées (symboles documentés) |     75 |
| Caractères                   | 36 430 |
| Mots                         |  4 777 |
| Taille du fichier            | 42 986 octets |

Répartition des entrées par `type` :

| Type        | Entrées |
|-------------|--------:|
| `methode`   |      57 |
| `classe`    |       7 |
| `propriete` |       5 |
| `module`    |       4 |
| `fonction`  |       2 |

Pour reproduire :

```bash
python src/verifdoc/stats_corpus.py data/corpus/sortedcontainers.jsonl
```
