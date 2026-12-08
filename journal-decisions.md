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

## 2026-12-08 · Lalla GAYE · 15 tâches de code et leurs tests
- **Contexte** : 15 tâches dans `data/taches.jsonl` (commit `eb4aaf2`) : 5 `facile` (T01-T05), 5 `moyen` (T06-T10), 5 `difficile` (T11-T15). Solutions de référence dans `data/solutions_taches.py`, exclu du dépôt (`.gitignore`) pour que les réponses ne soient ni publiées ni indexées par le RAG.
- **Vérification** : `python src/verifdoc/verifier_taches.py data/solutions_taches.py` donne 15/15 OK. Contrôle supplémentaire : remplacer chaque solution par une fonction qui renvoie `None`, `[]` ou `0` fait échouer les 15 tâches, donc aucun test ne passe avec une solution vide.
- **Choix des tâches difficiles** : (à écrire : pourquoi ces 5 tâches, quelles fonctions combinées ou quel cas limite)
- **Ce que j'attends du modèle** : (à écrire : quelles tâches il ratera le plus souvent, selon toi)

## 2026-12-08 · Lalla GAYE · Corpus nettoyé et complété par le guide utilisateur (révision de l'entrée du 07/12)
- **Contexte** : l'entrée du 07/12 prévoyait de mesurer d'abord la recherche sur le corpus brut. Le sujet demande cependant, dès le lot 1, de nettoyer et compléter le corpus, et la perplexité du lot 2 exige au moins 5 000 tokens par catégorie.
- **Ce qui a été fait** : script `src/verifdoc/preparer_corpus.py`, sources brutes dans `data/brut/` (fichier du kit, `introduction.rst` de sortedcontainers v2.4.0, licence Apache-2.0).
  - Nettoyage : 123 rôles Sphinx retirés (97 `:func:`, 12 `:class:`, 7 `:exc:`, 6 `:doc:`, 1 `:attr:`), espaces superflus supprimés, aucune entrée retirée.
  - Complément : guide utilisateur découpé en 7 sections (type `guide`) ; la section `caveats` fait 1 635 mots, à surveiller pour le découpage du lot 4.
- **Résultat** : 75 entrées et 9 870 tokens (Qwen3) passent à 82 entrées, 8 730 mots et 16 757 tokens (19 318 avec SmolLM2). Les 40 preuves de `data/questions.jsonl` sont toujours retrouvées après le nettoyage.
- **Ce qui reste possible** : le fichier brut est conservé dans `data/brut/sortedcontainers_kit.jsonl`, donc l'effet du nettoyage sur le rappel pourra encore être mesuré au lot 4 (corpus brut contre corpus nettoyé).
- **Pourquoi je change d'avis par rapport au 07/12** : (à écrire)

## 2026-12-08 · Lalla GAYE · Données LoRA générées à partir du corpus
- **Contexte** : script `src/verifdoc/generer_lora.py` (graine 42) : `data/lora/train.jsonl` (188 exemples) et `data/lora/test.jsonl` (37). Réponse toujours au format JSON `{reponse, symboles, code}` avec citation `[symbole#0]`.
  - Train : 59 descriptions, 36 paramètres, 36 exemples de code, 10 exceptions, 47 refus.
  - Test : 10 descriptions, 5 paramètres, 5 exemples de code, 4 exceptions, 13 refus.
- **Garanties vérifiées** : séparation par symbole (10 symboles réservés au test, absents des réponses du train) ; noms inventés du test absents du train ; aucun nom inventé de `data/questions.jsonl` repris ; 82 extraits de code exécutés sans erreur ; `evaluer.py format` donne 100 % de JSON valide et 100 % de symboles existants sur les 225 réponses.
- **Limites constatées** : les réponses citent la documentation en anglais dans une phrase française ; les descriptions de paramètres sur plusieurs lignes ne gardent que la première ligne.
- **Relecture humaine** : 0/30 au 08/12. (à compléter : nombre d'exemples relus, corrections et causes)
- **Choix** : (à écrire : pourquoi 47 refus sur 188, et ce que tu attends du LoRA sur le taux de JSON valide avant et après)
