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

## 2026-12-07 · Lalla GAYE · Vérification croisée en travaillant seule
- **Contexte** : pas de second membre (voir `verifdoc.json`). `verifier_depot.py` ne compte une question comme vérifiée que si `verifie_par` est différent de `auteur` : 0/40 au 07/12.
- **Décision** : je remplace la vérification croisée par une relecture à froid, au moins un jour après l'écriture, avec un contrôle automatique par import. Le champ `verifie_par` prendra la forme `GAYE (relecture à froid AAAA-MM-JJ)`, pour distinguer honnêtement une auto-relecture d'une vérification par une autre personne. Je signale ce choix à l'enseignant, et je le mentionne dans le rapport comme une limite : une auto-relecture détecte moins d'erreurs qu'un second annotateur.

## 2026-12-08 · Lalla GAYE · 15 tâches de code et leurs tests
- **Contexte** : 15 tâches dans `data/taches.jsonl` (commit `eb4aaf2`) : 5 `facile` (T01-T05), 5 `moyen` (T06-T10), 5 `difficile` (T11-T15). Solutions de référence dans `data/solutions_taches.py`, exclu du dépôt (`.gitignore`) pour que les réponses ne soient ni publiées ni indexées par le RAG.
- **Vérification** : `python src/verifdoc/verifier_taches.py data/solutions_taches.py` donne 15/15 OK. Contrôle supplémentaire : remplacer chaque solution par une fonction qui renvoie `None`, `[]` ou `0` fait échouer les 15 tâches, donc aucun test ne passe avec une solution vide.
- **Choix des tâches difficiles** : chacune combine au moins deux fonctions ou contient un piège que les tests vérifient.
  - T11 (médiane glissante) : `add` et `remove` à chaque pas, accès par index, moyenne des deux valeurs centrales quand k est pair, liste vide si k > len.
  - T12 (événements entre deux instants) : `SortedKeyList.irange_key` avec `inclusive=(True, False)`, et ordre d'apparition conservé pour des horodatages égaux. Un simple `sorted()` sur les couples trie aussi par nom et échoue.
  - T13 (inversions) : `bisect_right` obligatoire avec des doublons ; `bisect_left` compte les valeurs égales comme des inversions.
  - T14 (valeur à l'instant t) : `bisect_right` sur les clés d'un `SortedDict`, puis `peekitem(i - 1)`, avec une mesure exactement à t et aucune mesure avant t.
  - T15 (classement) : `SortedSet` de couples (−score, nom), remplacement d'un score existant, retrait d'un nom absent, départage alphabétique des égalités.
- **Ce que j'attends du modèle** : les faciles réussies presque toujours. Les échecs se concentreront sur T12 (stabilité de l'ordre), T15 (remplacement de score et égalités), T11 (k pair) et T13 (`bisect_left` au lieu de `bisect_right`), ainsi que T06 (égalité de distance). Sur T14, je m'attends à ce que le modèle invente une méthode comme `floor_key` ou `lower_bound`, qui existent dans d'autres langages (Java, C++) mais pas dans sortedcontainers : un bon cas pour mesurer l'apport du RAG et de l'agent.

## 2026-12-08 · Lalla GAYE · Corpus nettoyé et complété par le guide utilisateur (révision de l'entrée du 07/12)
- **Contexte** : l'entrée du 07/12 prévoyait de mesurer d'abord la recherche sur le corpus brut. Le sujet demande cependant, dès le lot 1, de nettoyer et compléter le corpus, et la perplexité du lot 2 exige au moins 5 000 tokens par catégorie.
- **Ce qui a été fait** : script `src/verifdoc/preparer_corpus.py`, sources brutes dans `data/brut/` (fichier du kit, `introduction.rst` de sortedcontainers v2.4.0, licence Apache-2.0).
  - Nettoyage : 123 rôles Sphinx retirés (97 `:func:`, 12 `:class:`, 7 `:exc:`, 6 `:doc:`, 1 `:attr:`), espaces superflus supprimés, aucune entrée retirée.
  - Complément : guide utilisateur découpé en 7 sections (type `guide`) ; la section `caveats` fait 1 635 mots, à surveiller pour le découpage du lot 4.
- **Résultat** : 75 entrées et 9 870 tokens (Qwen3) passent à 82 entrées, 8 730 mots et 16 757 tokens (19 318 avec SmolLM2). Les 40 preuves de `data/questions.jsonl` sont toujours retrouvées après le nettoyage.
- **Ce qui reste possible** : le fichier brut est conservé dans `data/brut/sortedcontainers_kit.jsonl`, donc l'effet du nettoyage sur le rappel pourra encore être mesuré au lot 4 (corpus brut contre corpus nettoyé).
- **Pourquoi je change d'avis par rapport au 07/12** : trois raisons. (1) Le sujet fait du nettoyage et du complément une tâche du lot 1, pas une option. (2) Le corpus brut était trop court pour les mesures de perplexité du lot 2, et le guide utilisateur apporte du texte suivi, différent des docstrings. (3) Le nettoyage choisi ne fait courir presque aucun risque : il retire des balises Sphinx qui sont du bruit pour la tokenisation, BM25 et le LLM, sans supprimer de mots utiles. Comme le fichier brut est conservé, l'objectif du 07/12 (chiffrer l'effet du nettoyage) reste atteignable au lot 4.

## 2026-12-08 · Lalla GAYE · Données LoRA générées à partir du corpus
- **Contexte** : script `src/verifdoc/generer_lora.py` (graine 42) : `data/lora/train.jsonl` (188 exemples) et `data/lora/test.jsonl` (37). Réponse toujours au format JSON `{reponse, symboles, code}` avec citation `[symbole#0]`.
  - Train : 59 descriptions, 36 paramètres, 36 exemples de code, 10 exceptions, 47 refus.
  - Test : 10 descriptions, 5 paramètres, 5 exemples de code, 4 exceptions, 13 refus.
- **Garanties vérifiées** : séparation par symbole (10 symboles réservés au test, absents des réponses du train) ; noms inventés du test absents du train ; aucun nom inventé de `data/questions.jsonl` repris ; 82 extraits de code exécutés sans erreur ; `evaluer.py format` donne 100 % de JSON valide et 100 % de symboles existants sur les 225 réponses.
- **Limites constatées** : les réponses citent la documentation en anglais dans une phrase française ; les descriptions de paramètres sur plusieurs lignes ne gardent que la première ligne.
- **Relecture humaine** : 20 relus dans la base de train et 10 relus dans la base de test
- **Choix** : 47 refus sur 188, soit environ 25 %, un peu plus que la part des questions `inexistant` dans mon jeu d'évaluation (7/40, environ 18 %). Assez pour que le modèle apprenne qu'un refus est une réponse valide, sans le pousser à refuser des questions légitimes (sur-refus). J'attends du modèle de base SmolLM2-360M un taux de JSON valide faible, probablement sous 30 % (texte autour du JSON, blocs Markdown, champs manquants), et plus de 90 % après LoRA sur les 37 exemples de test. Le risque à surveiller : que le LoRA apprenne le format mais invente des symboles, ou refuse trop ; je mesurerai donc aussi les symboles existants et les refus justes sur les 13 refus du test.

## 2026-12-08 · Lalla GAYE · Hypothèse : tokenisation Qwen3 contre SmolLM2
- **Hypothèse (écrite avant la mesure)** : Qwen3 découpera plus efficacement (moins de tokens par mot) que SmolLM2, et l'écart sera le plus grand sur les questions en français : le vocabulaire de Qwen3 est plus grand et multilingue, celui de SmolLM2 surtout anglais.
- **Expérience** : `src/verifdoc/tokenisation.py`, 3 textes (docstrings anglaises du corpus, 40 questions françaises, code Python).
- **Résultat** (`resultats/tokenisation.json`) : hypothèse **confirmée**. Tokens par mot, Qwen3 / SmolLM2 : docstrings 1,83 / 2,20 (×1,20) ; questions françaises 1,57 / 2,21 (×1,41) ; code 3,03 / 3,46 (×1,14). Vocabulaires : 151 669 et 49 152 tokens.
- **Découpages notables** : `bisect_key_left` donne `bis|ect|_key|_left` (Qwen3) et `bis|ect|_|key|_|left` (SmolLM2) ; `peekitem` donne `peek|item` et `pe|ek|item` ; « absente » donne `abs|ente` et `absent|e`.
- **Prompt RAG à 5 passages** (un passage = une entrée du corpus) : environ 1 039 tokens en moyenne avec Qwen3, soit 2,5 % de sa fenêtre de 40 960 et 25 % du contexte de 4 096 qu'Ollama charge par défaut. Dans le pire cas, 6 399 tokens, ce qui dépasse 4 096 : la plus longue entrée (section `caveats` du guide) fait 2 599 tokens.
- **Interprétation et décision** : le vocabulaire trois fois plus grand et multilingue de Qwen3 réduit surtout le coût du français (×1,41), donc chaque question et chaque réponse coûte moins de tokens, de temps et de contexte. Les noms d'API sont découpés en morceaux (`bis|ect|_key|_left`) : le modèle ne les connaît pas comme des mots entiers, mais comme des assemblages de sous-mots fréquents, ce qui explique qu'il puisse assembler un nom plausible mais inexistant (`bisect_left_key`). Décisions : (1) Qwen3 reste le générateur ; (2) au-delà de `num_ctx`, Ollama tronque le prompt sans prévenir et peut couper les consignes, donc je fixe `num_ctx` à 8 192 pour le RAG ; (3) au lot 4, la section `caveats` (2 599 tokens) sera découpée en passages d'environ 300 à 500 tokens, pour qu'un prompt à 5 passages tienne largement dans le contexte.

## 2026-12-08 · Lalla GAYE · Hypothèse : perplexité par catégorie
- **Hypothèse (écrite avant la mesure)** : avec SmolLM2-135M, les docstrings auront la perplexité la plus basse : anglais technique très stéréotypé, proche des données d'entraînement.
- **Expérience** : `src/verifdoc/perplexite.py`, 3 catégories de plus de 9 000 tokens (docstrings, code, français), blocs de 512 tokens, `resultats/ppl.jsonl`.
- **Résultat** (`python evaluer.py ppl resultats/ppl.jsonl`) : hypothèse **réfutée**. Code 2,61 (9 166 tokens) ; docstrings 3,98 (9 518) ; français 12,61 (9 874).
- **À prendre en compte** : la catégorie code contient surtout `test_coverage_sortedlist.py`, un fichier de tests très répétitif, ce qui peut abaisser sa perplexité.
- **Calcul à la main** (`resultats/ppl_calcul_main.json`) : après « S », les tokens « orted », « Con », « tainers » ont pour log-probabilités −9,774, −9,443 et −0,980 ; PPL = exp((9,774 + 9,443 + 0,980) / 3) = exp(6,732) ≈ 839.
- **Interprétation** : le code est le plus prévisible : syntaxe très contrainte (mots-clés, indentation, noms répétés), et ici un fichier de tests très répétitif qui gonfle probablement l'écart ; je referai la mesure sur du code moins répétitif (solutions de référence, source de la bibliothèque) pour séparer les deux effets. Les docstrings sont de l'anglais technique, bien prédit. Le français est trois fois plus imprévisible : SmolLM2 est entraîné surtout sur de l'anglais, ce que confirme sa tokenisation (2,21 tokens par mot). Le calcul à la main illustre le point central du projet : un nom propre de bibliothèque (« SortedContainers ») est très surprenant pour le modèle (log-probabilités autour de −9,5 sur ses premiers tokens), donc ses connaissances sur une bibliothèque précise sont fragiles. Conséquence : pour des questions en français, un petit modèle anglophone est mal adapté ; le générateur reste Qwen3, et la doc doit être fournie (RAG) plutôt que supposée connue.

## 2026-12-08 · Lalla GAYE · Hypothèse : vrai nom d'API ou nom inventé
- **Hypothèse (écrite avant la mesure)** : le vrai nom l'emportera sur 55 à 80 % des paires : mieux que le hasard, mais les noms inventés plausibles (`find`, `first`…) sont des mots très fréquents.
- **Expérience** : `src/verifdoc/vrai_faux.py`, 24 paires dans le même contexte, SmolLM2-135M et Qwen3-0.6B, `resultats/vrai_faux.jsonl`.
- **Résultat** : hypothèse **réfutée**, par excès : 21/24 (87,5 %) pour les deux modèles.
  - Paires perdues avec SmolLM2 : `discard`/`delete`, `index`/`find`, `peekitem`/`peekfirst`.
  - Paires perdues avec Qwen3 : `index`/`find`, `irange_key`/`irange_by_key`, `bisect_key_left`/`bisect_left_key`.
  - En moyenne par token : 18/24. Le nom au plus petit nombre de tokens gagne dans 15/24 paires (SmolLM2) et 12/24 (Qwen3).
- **Conclusion sur la détection des hallucinations** : 87,5 % paraît bon, mais la probabilité n'est pas un détecteur fiable, pour quatre raisons. (1) Les échecs portent précisément sur les inventions les plus dangereuses, celles qui ressemblent à de vrais noms courants (`find`, `delete`, `peekfirst`, `irange_by_key`). (2) Le résultat dépend du mode de calcul : en moyenne par token, on tombe à 18/24 (75 %). (3) Une partie du succès vient de la longueur : le nom le plus court gagne souvent (15/24 pour SmolLM2), quel que soit son statut. (4) En situation réelle, on ne dispose pas de la paire « vrai nom contre faux nom » : le modèle génère un seul nom, sans alternative à comparer. Avec 24 paires, l'incertitude reste d'environ ±13 points. Décision : la vérification des symboles se fera par des moyens exacts (introspection avec l'outil `lister_membres`, import réel, citations du RAG), pas par la probabilité du modèle.

## 2026-12-08 · Lalla GAYE · Hypothèse : pass@1 et pass@5 selon la température
- **Hypothèse (écrite avant la mesure)** : pass@1 baissera quand la température monte ; pass@5 montera jusqu'à 0,8 environ, puis baissera à 1,2.
- **Expérience** : `src/verifdoc/decodage.py`, qwen3:1.7b (Q4_K_M, sans réflexion), 15 tâches × 5 essais × températures 0 / 0,4 / 0,8 / 1,2, sans RAG.
- **Résultat** (`evaluer.py taches … --rejouer --k 5`, 0 désaccord) : pass@1 = 0,413 / 0,387 / 0,373 / 0,360 ; pass@5 = 0,467 / 0,533 / 0,467 / 0,533 ; pass^5 = 0,400 / 0,333 / 0,267 / 0,200. Hypothèse **en partie confirmée** : pass@1 baisse régulièrement, mais pass@5 oscille sans maximum net (un point de pass@5 vaut une tâche sur 15). Figure : `figures/decodage_passk.png` (`python src/verifdoc/figures.py`).
- **Par tâche** (réussis sur 5, aux températures 0 / 0,4 / 0,8 / 1,2) :
  - toujours résolues : T01, T02, T06 ;
  - jamais résolues : T05, T07, T09, T11, T12 ;
  - résolues seulement avec de la température : T04 (1/0/3/3), T10 (0/1/0/2), T13 (0/1/1/0), T14 (0/0/0/2) ;
  - T15 se dégrade (5/2/0/0).
- **Échecs examinés** (tests vérifiés corrects) : T05, `SortedList` (garde les doublons) au lieu de `SortedSet` ; T07, `count(x)` au lieu de `bisect_left(x)`.
- **Pourquoi les deux courbes ne se comportent pas pareil** : pass@1 mesure la réussite moyenne d'un essai. Monter la température ajoute du hasard, donc chaque essai a un peu moins de chances d'être juste, et pass@1 baisse régulièrement. pass@5 compte une tâche comme réussie si au moins un essai sur 5 passe : la diversité aide sur les tâches que le décodage glouton rate (T04, T10, T13, T14 ne sont résolues qu'avec de la température), mais elle détruit les tâches qu'il réussissait (T15 : 5/5 à 0, 0/5 à 0,8). Les deux effets se compensent, d'où l'oscillation. Avec 15 tâches, un écart de 0,467 à 0,533 correspond à une seule tâche : ce n'est pas significatif. À température 0, pass^5 (0,400) diffère légèrement de pass@1 (0,413) : la génération d'Ollama n'est donc pas parfaitement déterministe, même à température 0. Décision : température 0 pour le RAG et l'agent, car pass^5 (régularité) chute de 0,40 à 0,20 quand la température monte. Plusieurs tirages à température plus élevée n'ont d'intérêt que si un vérificateur choisit le bon essai, ce que permettra l'exécution des tests dans le bac à sable de l'agent.

## 2026-12-08 · Lalla GAYE · Hypothèse : quantification Q4_K_M contre Q8_0
- **Hypothèse (écrite avant la mesure)** : Q4_K_M sera plus rapide et environ 2 fois plus léger en mémoire que Q8_0, pour un pass@1 quasi égal (moins de 5 points d'écart).
- **Expérience** : `src/verifdoc/quantification.py`, mesurée seule sur la machine, température 0, 15 tâches × 5 essais, contexte de 4 096.
- **Résultat** (`resultats/quantification.json`) :

  | | Q4_K_M | Q8_0 |
  |---|---|---|
  | fichier | 1,36 Go | 2,22 Go |
  | mémoire chargée | 1,89 Go | 2,75 Go |
  | débit médian | 31,2 tokens/s | 24,6 tokens/s |
  | latence médiane / p95 | 4,3 / 11,5 s | 5,0 / 20,2 s |
  | pass@1 | 0,413 | 0,387 |

  Hypothèse **confirmée sur la vitesse (+27 %) et le pass@1** (2,6 points d'écart, en faveur de Q4). **Réfutée sur la mémoire** : −31 % seulement, pas ÷2.
- **Calcul à la main** : 2 031 739 904 paramètres (`ollama show --verbose`, champ `general.parameter_count`). Le nom « 1.7B » compte une seule fois la matrice d'embedding, partagée avec la couche de sortie. Le fichier GGUF stocke deux copies : `token_embd.weight` en Q4_K et `output.weight` en Q6_K, chacune de 2 048 × 151 936 ≈ 311 millions de poids. Q8_0 = 8,5 bits par poids (blocs de 32 poids avec une échelle sur 16 bits), donc 2,03e9 × 8,5 / 8 ≈ 2,16 Go, proche du fichier (2,22 Go). Q4_K_M ≈ 4,85 bits en moyenne, donc environ 1,23 Go pour 1,36 Go réel (certains tenseurs restent en 6 bits). Le cache KV de 4 096 tokens ajoute 2 × 28 couches × 8 têtes × 128 × 4 096 × 2 octets ≈ 0,47 Go, ce qui explique l'écart d'environ 0,5 Go entre le fichier et la mémoire chargée. Ce surcoût fixe est aussi pourquoi le rapport n'est pas ÷2.
- **Interprétation** : Q4_K_M est plus rapide parce que la génération sur CPU est limitée par la mémoire : à chaque token, le modèle relit tous ses poids, et des poids plus légers se lisent plus vite (+27 % de débit, et une latence p95 presque divisée par deux, 11,5 s contre 20,2 s, ce qui compte pour la boucle de l'agent). Sur la qualité, l'écart de 2,6 points correspond à 2 essais sur 75 : aucune perte mesurable. Le gain de mémoire est inférieur à ÷2 à cause des coûts fixes que la quantification des poids ne réduit pas : le cache KV (0,47 Go pour 4 096 tokens), les tenseurs gardés en 6 bits et les échelles. Avec `num_ctx` à 8 192 pour le RAG, le cache KV doublera (environ 0,94 Go) et le gain relatif de Q4 diminuera encore, mais la mémoire totale reste très en dessous des 16 Go de la machine. Décision : Q4_K_M pour tous les lots suivants.

## 2026-12-08 · Lalla GAYE · Expérience : adaptation LoRA de SmolLM2-360M-Instruct
- **Hypothèse** : écrite avant la mesure dans l'entrée « Données LoRA » : moins de 30 % de JSON valide avant adaptation, plus de 90 % après, sur les 37 exemples de test ; risque d'invention de symboles ou de sur-refus.
- **Expérience** : `python src/verifdoc/lora.py`, entraîné sur le CPU de la machine du README (pas de Colab). peft, boucle PyTorch, perte calculée sur la réponse de l'assistant seulement. r = 8, alpha = 16, dropout = 0,05, cibles `q_proj` et `v_proj`, lr = 2e-4 avec décroissance linéaire, 3 époques, 4 exemples par pas. 169 exemples d'entraînement et 19 de validation (10 % de `train.jsonl`), graine 0. Génération gloutonne, 256 tokens au plus. Adaptateur dans `sorties_lora/` (non versionné).
- **Paramètres entraînables** : à la main, avec d = 960, d_kv = 5 têtes × 64 = 320 et 32 couches :
  - q_proj : 8 × (960 + 960) = 15 360 par couche ;
  - v_proj : 8 × (960 + 320) = 10 240 par couche ;
  - total : 32 × 25 600 = **819 200**.

  peft affiche **819 200**, soit 0,23 % des 362 640 320 paramètres : identique au calcul.
- **Déroulement** : une première exécution, le 08/12, a été interrompue au pas 46 (fin de session) ; le script n'écrivait ses résultats qu'à la fin, donc tout a été perdu. Une deuxième, le 12/12, a échoué au pas 27 par manque de mémoire, parce que la recherche dense et Ollama tournaient en parallèle. Le script écrit désormais pertes et sorties au fil de l'eau. Exécution complète le 12/12, seule sur la machine : 3 249 s d'entraînement (54 min, 129 pas).
- **Résultat** (`python evaluer.py format resultats/format.jsonl --bib sortedcontainers`, 37 exemples de test, génération gloutonne, 256 tokens au plus) :

  | | JSON valide | symboles existants | nb symboles |
  |---|---|---|---|
  | SmolLM2-360M-Instruct de base | 0,000 | n.d. | 0 |
  | après LoRA | 0,622 (23/37) | 0,913 (21/23) | 23 |

  - Pertes (`resultats/lora_pertes.jsonl`, figure `figures/lora_pertes.png`) : validation 1,213 → 1,057 → 0,879 → 0,764 (fin de l'époque 1) → 0,535 (époque 2) → 0,466 (époque 3). Perte d'entraînement moyenne par époque : 1,128 / 0,676 / 0,479.
  - Hypothèse **confirmée pour « avant »** (0 %, sous les 30 % prévus) et **réfutée pour « après »** (62 %, loin des 90 % prévus).
  - Symboles inventés : `SortedList.setdefault` (LTE016, méthode de SortedDict prêtée à SortedList) et `SortedList.max` (LTE026, un nom inventé du test repris comme s'il existait).
  - Refus : sur les 8 exemples `refus` dont la sortie est un JSON valide, 2 seulement disent que le nom n'existe pas.
- **Analyse des 14 sorties invalides** : toutes commencent bien par `{"reponse": "` puis recopient un passage des sources mot pour mot.
  - 8 s'arrêtent d'elles-mêmes (37 à 196 tokens) : le modèle émet son token de fin au milieu de la recopie, sans fermer la chaîne ni l'accolade.
  - 6 recopient en boucle jusqu'à la limite de génération.
  - Le modèle de base, lui, ne produit jamais de JSON : il recopie directement la première source.
- **Vérification** : régénération avec l'adaptateur sauvegardé et 512 tokens au plus au lieu de 256 (`python src/verifdoc/lora_generer.py --max-new 512`, config `smollm2-360m_lora_512`). Résultat **identique** : 0,622 de JSON valide, 0,913 de symboles existants, mêmes symboles inventés ; 31 sorties sur 37 sont identiques au caractère près (génération gloutonne). Les 6 sorties qui atteignaient 256 tokens atteignent maintenant 512 : elles bouclent. **Ma première explication, une simple troncature par la limite de tokens, est donc réfutée.**
- **Interprétation** : le LoRA a bien appris la *forme* (de 0 à 62 % avec 0,23 % des paramètres et 169 exemples), et les pertes montrent un apprentissage sans surapprentissage (validation et entraînement finissent au même niveau, environ 0,47). L'échec vient d'une mauvaise habitude apprise de mes données : les réponses de type « description » (59 sur 188) citent la docstring anglaise entre guillemets. Le modèle a appris que `reponse` commence souvent par une recopie de la source, et un modèle de 360 millions de paramètres, une fois lancé dans une recopie, ne sait plus quand revenir fermer le JSON : il s'arrête trop tôt ou boucle. Le défaut vient donc de mes données générées (voir l'entrée « Données LoRA »), pas du nombre de tokens autorisé. Le refus, peu représenté et toujours formulé de la même manière, est mal appris : 2 refus justes sur 8.
- **Ce que je changerais** : des réponses d'entraînement courtes qui résument en français au lieu de recopier la docstring, une limite de longueur dans les données, et plus de refus formulés différemment. Côté génération, une contrainte de format (grammaire JSON, ou le paramètre `format` d'Ollama) garantirait un JSON valide, mais masquerait ce que le modèle a réellement appris.

## 2026-12-12 · Lalla GAYE · Hypothèse : découpage par symbole contre fenêtre fixe
- **Hypothèse (écrite avant la mesure)** : le découpage par symbole aura un meilleur rappel@5 que la fenêtre fixe, surtout sur les questions `parametre`, `defaut` et `exception`. Un chunk par symbole garde la docstring entière (signature, `:param`, `:raises`) et porte le bon symbole, alors qu'une fenêtre coupe la preuve ou la mélange avec un symbole voisin, et le symbole majoritaire attribué à la fenêtre peut alors être faux. Écart attendu : au moins 10 points de rappel@5 sur ces trois types.
- **Expérience** : `src/verifdoc/decoupage.py` puis `src/verifdoc/recherche.py`, `python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl`.
- **Résultat** (`python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl`, 33 questions avec preuve ; figure `figures/rag_rappel_type.png`) : hypothèse **confirmée**. Avec RRF, rappel@5 de 0,909 par symbole contre 0,636 en fenêtres de 200 tokens ; MRR de 0,735 contre 0,526. Sur `parametre`, `defaut` et `exception`, le découpage par symbole donne 1,00 partout, contre 0,67 / 0,67 / 0,71 en fenêtre, soit +29 à +33 points, au-delà des 10 points prévus. L'avantage tient pour les trois recherches (BM25 : 0,697 contre 0,545 ; dense : 0,848 contre 0,636).
- **Interprétation** : la fenêtre perd surtout par l'attribution du symbole. Quand une fenêtre de 200 tokens chevauche la fin d'une docstring et le début de la suivante, elle reçoit le symbole majoritaire, et la preuve (souvent la ligne `:param` ou `:raises`, en fin de docstring) se retrouve étiquetée avec le symbole voisin. Le passage est alors retrouvé mais compté faux, et le générateur citerait le mauvais symbole. Le découpage par symbole garde un en-tête « nom + signature » dans chaque passage, ce qui aide aussi BM25.
- **Décision** : le découpage par symbole est retenu pour la génération et l'agent.

## 2026-12-12 · Lalla GAYE · Hypothèse : BM25, dense et RRF sur les reformulations
- **Hypothèse (écrite avant la mesure)** : sur les questions `reformulation` (en français, sans le nom de la fonction, face à une documentation en anglais), la recherche hybride RRF sera la meilleure des trois. Le dense (multilingual-e5-small) rapproche le sens entre les langues ; BM25 garde l'avantage sur les mots de code qui restent en anglais dans les questions (SortedList, SortedDict…). La fusion profite des deux. Ordre attendu sur le rappel@5 des reformulations : RRF ≥ dense > BM25.
- **Expérience** : 3 recherches × 2 découpages = 6 configurations, rappel@1, rappel@5 et MRR par type de question.
- **Résultat** : hypothèse **réfutée**. Rappel@5 sur les 8 reformulations : dense 0,750, RRF 0,625, BM25 0,000 (découpage par symbole). Le dense gagne, et RRF fait moins bien que le dense seul. Tous types confondus, RRF reste la meilleure configuration (0,909 contre 0,848 pour le dense), parce qu'elle récupère les questions où BM25 trouve le nom exact : `comparaison` passe de 0,83 (dense) à 1,00 (RRF), et `parametre` de 0,67 à 1,00.
- **Interprétation** : sur les reformulations, BM25 ne trouve aucun mot commun entre la question française et la doc anglaise. Ses 5 premiers passages sont du bruit, que RRF injecte dans la fusion avec le même poids que le classement dense, ce qui fait reculer le bon passage. RRF suppose que les deux classements apportent chacun une information utile ; ici, l'un des deux est aléatoire sur ce type de question.
- **Décision** : `rrf_symbole` est retenu par défaut, car c'est le meilleur sur l'ensemble. Piste à tester : pondérer RRF ou réduire le poids de BM25 quand la question ne contient aucun identifiant de code.

## 2026-12-12 · Lalla GAYE · Hypothèse : effet du RAG sur la génération
- **Hypothèse (écrite avant la mesure)** : l'effet principal du RAG sera d'augmenter les refus justes et de réduire les symboles inventés. Sans RAG, qwen3:1.7b inventera une réponse à la plupart des questions `inexistant` (refus justes < 30 %) ; avec RAG et une consigne de refus, il refusera plus souvent (> 60 %) et citera des symboles qui existent. Contrepartie attendue : quelques faux refus en plus sur des questions légitimes, quand la recherche ne ramène pas le bon passage.
- **Expérience** : `src/verifdoc/generation.py`, configurations `sans_rag` et deux configurations RAG (5 passages), `python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib sortedcontainers`.
- **Résultat** (qwen3:1.7b, température 0, 40 questions dont 7 `inexistant`) :

  | config | citations valides | symboles existants (nb) | refus justes | faux refus | latence méd. / p95 |
  |---|---|---|---|---|---|
  | sans_rag | 0,000 | 1,000 (3) | 1,000 (7/7) | 0,727 (24/33) | 2,8 / 6,4 s |
  | rag_bm25_symbole | 0,397 | 0,950 (40) | 0,714 (5/7) | 0,303 (10/33) | 12,7 / 16,1 s |
  | rag_rrf_symbole | 0,337 | 0,949 (39) | 0,857 (6/7) | 0,212 (7/33) | 10,8 / 14,5 s |

  Symboles inventés : `SortedList.top` (Q19, les deux RAG), `SortedList.remove_range` (Q38, BM25), `SortedList.take` (Q09, RRF).
  Exactitude jugée à la main sur Q01 à Q25 (25 réponses par configuration, `python src/verifdoc/juger.py`) : **sans_rag 0,20, rag_bm25_symbole 0,44, rag_rrf_symbole 0,72**. Règle de jugement : une réponse est exacte si elle répond juste à la question et que rien dans le texte ne la contredit ; pour une question `inexistant`, un refus clair suffit. Une réponse juste qui se termine par « cette fonction n'existe pas » est jugée fausse, car elle induit le lecteur en erreur (Q02 et Q24 en RAG, par exemple). Sans RAG, sur les 5 réponses exactes, 4 sont des refus sur des questions `inexistant` (Q12, Q13, Q14, Q19) ; une seule question légitime reçoit une réponse juste (Q18, SortedList contre SortedSet).
- **Interprétation** : hypothèse **réfutée dans son sens**. Je pensais que le modèle seul inventerait. En réalité, avec la consigne de refus, il refuse presque tout : 24 questions légitimes sur 33 reçoivent « cette fonction n'existe pas », sans aucune explication. Son 100 % de refus justes et son 100 % de symboles existants ne valent rien : il ne cite que 3 symboles en tout. Le RAG ne sert donc pas à faire refuser le modèle, il sert à le faire **répondre** : les faux refus passent de 0,727 à 0,212 avec RRF. La contrepartie est inverse de mon hypothèse : le RAG fait apparaître des symboles inventés (3 cas) qui n'existaient pas sans lui, parce que le modèle ose enfin nommer des méthodes, et il manque 1 ou 2 refus (Q12, Q29 en BM25 ; Q13 en RRF, où le modèle explique que `SortedSet.sort()` « n'est pas nécessaire » au lieu de dire qu'elle n'existe pas). RRF bat BM25 sur les refus justes et les faux refus, ce qui suit son meilleur rappel@5 (0,909 contre 0,697). Une partie des faux refus RAG sont mixtes : sur Q02, le modèle donne la bonne réponse puis ajoute la phrase de refus, comme s'il la plaquait par réflexe. Les citations valides restent faibles (0,34 à 0,40) : le modèle cite souvent un passage voisin plutôt que celui qui contient la preuve. Le RAG coûte environ 8 s de latence médiane, surtout pour lire les 5 passages (environ 1 000 tokens de prompt).
- **Décision** : RRF par symbole pour la suite (agent, lot 5). La phrase de refus imposée par la consigne est trop facile à déclencher pour un modèle de 1,7 milliard de paramètres : il faudrait la réserver au cas où la recherche ne ramène aucun passage du symbole demandé (décision prise par le code, pas par le modèle).

## 2026-12-12 · Lalla GAYE · Hypothèse : taille des fenêtres et rappel@5
- **Hypothèse (écrite avant la mesure)** : avec des fenêtres de 100, 200, 300 puis 500 tokens, le rappel@5 montera puis plafonnera vers 300. Avec de petites fenêtres, la preuve est coupée et le symbole majoritaire est souvent faux. Au-delà de 300 tokens environ, une fenêtre contient déjà une docstring entière (passage médian : 121 tokens Qwen3) : le rappel ne gagne plus rien, alors que le prompt à 5 passages grossit (il dépasse 4 096 tokens dans le pire cas).
- **Justification du choix de ce paramètre** : il relie directement la recherche au coût en tokens du prompt mesuré au lot 2.
- **Expérience** : fenêtres de 100, 200, 300 et 500 tokens (chevauchement de 25 %), recherche RRF, rappel@5 et MRR, courbe `figures/rag_taille_fenetre.png`.
- **Résultat** (`resultats/recherche_taille.jsonl`, figure `figures/rag_taille_fenetre.png`) : hypothèse **réfutée**. Rappel@5 RRF : 0,667 (100 tokens), 0,636 (200), 0,636 (300), 0,515 (500). La courbe ne monte pas : elle est stable entre 100 et 300 tokens, puis chute à 500. Même forme pour le dense (0,61 / 0,64 / 0,61 / 0,52) et BM25 (0,55 / 0,55 / 0,58 / 0,52). Un point vaut 1/33, soit 0,03 : les écarts entre 100 et 300 tokens ne sont pas significatifs, la chute à 500 (−4 questions) l'est davantage. Aucune taille n'approche le découpage par symbole (0,909, ligne grise).
- **Interprétation** : je pensais qu'une fenêtre plus grande « contiendrait la docstring entière », mais elle contient en réalité *plusieurs* docstrings (passage médian : 133 tokens), et un seul symbole majoritaire leur est attribué. Plus la fenêtre grandit, plus la preuve d'une question a de chances d'être noyée sous le symbole d'un voisin plus long. Le problème n'est donc pas la taille mais le désalignement entre fenêtres et symboles.
- **Décision** : la taille de fenêtre ne compense pas ce désalignement. Pour ce corpus très structuré, découper selon la structure (le symbole) vaut mieux que n'importe quelle fenêtre fixe.
