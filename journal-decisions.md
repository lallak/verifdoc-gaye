# Journal de décisions

Une entrée par décision ou expérience, écrite AU MOMENT où elle est prise (le correcteur compare les dates du
journal à celles des commits). Au moins 12 entrées. Une hypothèse réfutée et bien analysée vaut autant
qu'une hypothèse confirmée.

## 2026-12-07 · Lalla GAYE · Corpus utilisé sans nettoyage
- **Contexte** : corpus du kit copié tel quel dans `data/corpus/sortedcontainers.jsonl` (commit `5238471`). Mesures de `src/verifdoc/stats_corpus.py` : 75 entrées (57 méthodes, 7 classes, 5 propriétés, 4 modules, 2 fonctions), 36 430 caractères, 4 777 mots.
- **Décision** : je garde le corpus brut pour l'instant. Il est extrait directement des docstrings de la version 2.4.0 installée, donc cohérent avec la bibliothèque, et il est petit (quelques milliers de tokens). Je préfère mesurer d'abord la recherche (BM25, dense) sur ce corpus brut, puis nettoyer seulement ce qui gêne, pour pouvoir chiffrer l'effet du nettoyage.
- **Ce qui pourrait me faire changer d'avis** : un rappel@5 faible sur un type de question ; des passages renvoyés dominés par le balisage reST (`:func:`, `:param:`), les exemples `>>>` ou les lignes « Runtime complexity » ; des entrées de module trop longues qui écrasent les méthodes dans le classement. Dans ce cas : retirer le balisage, découper les entrées longues, et ajouter des pages du guide utilisateur (avec source et licence dans `data/SOURCES.md`).

## 2026-12-07 · Lalla GAYE · Répartition des 40 questions
- **Contexte** : 40 questions dans `data/questions.jsonl` (commit `134fb7c`) : 6 `parametre`, 6 `defaut`, 7 `exception`, 8 `reformulation`, 7 `inexistant`, 6 `comparaison`. Les minimums du sujet sont de 6 par type, 5 pour `comparaison`.
- **Décision** : les questions en plus vont aux types les plus instructifs pour le projet. `inexistant` (+1) mesure directement les hallucinations, cœur de VérifDoc. `reformulation` (+2) teste la recherche sans le nom de la fonction : c'est là que BM25 devrait échouer et que la recherche dense devrait aider. `exception` (+1) et `comparaison` (+1) demandent un détail précis de la doc, souvent mal restitué de mémoire.
- **Questions que je pense les plus difficiles pour un modèle, et pourquoi** :
  - Q14 (`unique=True`), Q29 (`irange(step=2)`) : options inventées mais plausibles, et `reverse` existe bien pour `irange` ; un modèle risque d'inventer leur comportement plutôt que de refuser.
  - Q12 (`peekfirst`) : la vraie méthode `peekitem` a un nom très proche.
  - Q07 et Q11 (reformulations) : question en français sans le nom de la fonction, documentation en anglais, donc aucun mot commun pour BM25.
  - Q17 : `popitem()` sur un dictionnaire vide lève `KeyError`, pas `IndexError` comme on l'attendrait d'une liste.
  - Q32 et Q40 : différence subtile entre bornes en valeurs (`irange`) et en clés (`irange_key`).

## 2026-12-07 · Lalla GAYE · Questions proposées par une IA
- **Contexte** : Q01 à Q30 générées par moi. Q31 à Q40 sont écrites par IA.
- **Relecture** : pour chacune des questions, j'ai vérifié que le symbole existe (import réel), que l'extrait `contient` figure dans la docstring, et que la réponse attendue correspond au comportement observé dans Python (avec `src/verifdoc/verifier_questions.py` et des essais à la main). 

## 2026-12-07 · Lalla GAYE · Vérification croisée en travaillant seule
- **Contexte** : pas de second membre (voir `verifdoc.json`). `verifier_depot.py` ne compte une question comme vérifiée que si `verifie_par` est différent de `auteur` : 0/40 au 07/12.
- **Décision** : je remplace la vérification croisée par une relecture à froid, au moins un jour après l'écriture, avec un contrôle automatique par import. Le champ `verifie_par` prendra la forme `GAYE (relecture à froid AAAA-MM-JJ)`, pour distinguer honnêtement une auto-relecture d'une vérification par une autre personne. Je signale ce choix à l'enseignant, et je le mentionne dans le rapport comme une limite : une auto-relecture détecte moins d'erreurs qu'un second annotateur.
- **Ce que je compterai** : le nombre d'annotations corrigées à la relecture, classées par cause (réponse fausse, mauvais symbole, extrait `contient` absent, type mal choisi, formulation ambiguë), et le nombre d'erreurs signalées par `verifier_questions.py` avant correction.
