# Tableaux du rapport (régénérés par `python scripts/reproduire.py --rapide`)

## Lot 2 — Perplexité par catégorie et test vrai/inventé

`python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl`

## Perplexité par modèle et catégorie de texte (log naturel)

| modèle | catégorie | tokens | NLL moy. (nats/token) | perplexité |
|---|---|---|---|---|
| HuggingFaceTB/SmolLM2-135M | code | 9166 | 0.960 | 2.611 |
| HuggingFaceTB/SmolLM2-135M | docstrings | 9518 | 1.381 | 3.977 |
| HuggingFaceTB/SmolLM2-135M | francais | 9874 | 2.535 | 12.613 |

## Le modèle préfère-t-il le vrai nom d'API au nom inventé ?

| modèle | paires | taux vrai > inventé |
|---|---|---|
| HuggingFaceTB/SmolLM2-135M | 24 | 0.875 |
| Qwen/Qwen3-0.6B | 24 | 0.875 |

## Lot 3 — Décodage : pass@k selon la température (tests rejoués)

`python evaluer.py taches data/taches.jsonl resultats/decodage.jsonl --rejouer --k 5`

## Tâches de code (tests REJOUÉS par evaluer.py)

| config | tâches | essais | pass@1 | pass@5 | pass^5 | étapes moy. | latence méd. (s) | taux bloqué |
|---|---|---|---|---|---|---|---|---|
| qwen3:1.7b_t0.0 | 15 | 75 | 0.413 | 0.467 | 0.400 | 1.000 | 4.520 | 0.000 |
| qwen3:1.7b_t0.4 | 15 | 75 | 0.387 | 0.533 | 0.333 | 1.000 | 4.230 | 0.000 |
| qwen3:1.7b_t0.8 | 15 | 75 | 0.373 | 0.467 | 0.267 | 1.000 | 4.360 | 0.000 |
| qwen3:1.7b_t1.2 | 15 | 75 | 0.360 | 0.533 | 0.200 | 1.000 | 4.160 | 0.000 |

0 désaccord(s) entre 'reussi' déclaré et tests rejoués.

## Lot 3 — Quantification : pass@1 Q4_K_M et Q8_0 (tests rejoués)

`python evaluer.py taches data/taches.jsonl resultats/quantification.jsonl --rejouer --k 5`

## Tâches de code (tests REJOUÉS par evaluer.py)

| config | tâches | essais | pass@1 | pass@5 | pass^5 | étapes moy. | latence méd. (s) | taux bloqué |
|---|---|---|---|---|---|---|---|---|
| qwen3:1.7b-q8_0_t0.0 | 15 | 75 | 0.387 | 0.400 | 0.333 | 1.000 | 5.010 | 0.000 |
| qwen3:1.7b_t0.0 | 15 | 75 | 0.413 | 0.467 | 0.400 | 1.000 | 4.270 | 0.000 |

0 désaccord(s) entre 'reussi' déclaré et tests rejoués.

## Lot 3 — LoRA : format JSON et symboles avant / après

`python evaluer.py format resultats/format.jsonl --bib sortedcontainers`

## Respect du format JSON {reponse, symboles, code}

| config | n | JSON valide | symboles existants | nb symboles |
|---|---|---|---|---|
| smollm2-360m_base | 37 | 0.000 | n.d. | 0 |
| smollm2-360m_lora | 37 | 0.622 | 0.913 | 23 |
| smollm2-360m_lora_512 | 37 | 0.622 | 0.913 | 23 |

## Lot 4 — Recherche : découpages et méthodes

`python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl`

## Recherche (questions avec preuve)

| config | n | rappel@1 | rappel@5 | rappel@10 | MRR |
|---|---|---|---|---|---|
| bm25_fenetre200 | 33 | 0.242 | 0.545 | 0.606 | 0.360 |
| bm25_symbole | 33 | 0.576 | 0.697 | 0.758 | 0.623 |
| dense_fenetre200 | 33 | 0.364 | 0.636 | 0.636 | 0.462 |
| dense_symbole | 33 | 0.667 | 0.848 | 0.879 | 0.724 |
| rrf_fenetre200 | 33 | 0.424 | 0.636 | 0.697 | 0.526 |
| rrf_symbole | 33 | 0.667 | 0.909 | 0.909 | 0.735 |

## Rappel@5 par type de question

| config | comparaison | defaut | exception | parametre | reformulation |
|---|---|---|---|---|---|
| bm25_fenetre200 | 0.833 | 0.667 | 0.714 | 0.667 | 0.000 |
| bm25_symbole | 0.667 | 1.000 | 1.000 | 1.000 | 0.000 |
| dense_fenetre200 | 0.833 | 0.667 | 0.714 | 0.667 | 0.375 |
| dense_symbole | 0.833 | 1.000 | 1.000 | 0.667 | 0.750 |
| rrf_fenetre200 | 0.833 | 0.667 | 0.714 | 0.667 | 0.375 |
| rrf_symbole | 1.000 | 1.000 | 1.000 | 1.000 | 0.625 |

## Lot 4 — Recherche : taille des fenêtres

`python evaluer.py recherche data/questions.jsonl resultats/recherche_taille.jsonl`

## Recherche (questions avec preuve)

| config | n | rappel@1 | rappel@5 | rappel@10 | MRR |
|---|---|---|---|---|---|
| bm25_fenetre100 | 33 | 0.242 | 0.545 | 0.606 | 0.375 |
| bm25_fenetre200 | 33 | 0.242 | 0.545 | 0.606 | 0.360 |
| bm25_fenetre300 | 33 | 0.273 | 0.576 | 0.697 | 0.414 |
| bm25_fenetre500 | 33 | 0.273 | 0.515 | 0.545 | 0.384 |
| dense_fenetre100 | 33 | 0.333 | 0.606 | 0.636 | 0.445 |
| dense_fenetre200 | 33 | 0.364 | 0.636 | 0.636 | 0.462 |
| dense_fenetre300 | 33 | 0.303 | 0.606 | 0.727 | 0.445 |
| dense_fenetre500 | 33 | 0.273 | 0.515 | 0.576 | 0.366 |
| rrf_fenetre100 | 33 | 0.364 | 0.667 | 0.788 | 0.494 |
| rrf_fenetre200 | 33 | 0.424 | 0.636 | 0.697 | 0.526 |
| rrf_fenetre300 | 33 | 0.364 | 0.636 | 0.727 | 0.497 |
| rrf_fenetre500 | 33 | 0.394 | 0.515 | 0.606 | 0.446 |

## Rappel@5 par type de question

| config | comparaison | defaut | exception | parametre | reformulation |
|---|---|---|---|---|---|
| bm25_fenetre100 | 0.500 | 0.667 | 0.857 | 0.833 | 0.000 |
| bm25_fenetre200 | 0.833 | 0.667 | 0.714 | 0.667 | 0.000 |
| bm25_fenetre300 | 0.833 | 0.667 | 0.714 | 0.833 | 0.000 |
| bm25_fenetre500 | 0.833 | 0.667 | 0.714 | 0.500 | 0.000 |
| dense_fenetre100 | 1.000 | 0.500 | 0.857 | 0.667 | 0.125 |
| dense_fenetre200 | 0.833 | 0.667 | 0.714 | 0.667 | 0.375 |
| dense_fenetre300 | 0.667 | 0.833 | 0.714 | 0.667 | 0.250 |
| dense_fenetre500 | 0.667 | 0.667 | 0.714 | 0.333 | 0.250 |
| rrf_fenetre100 | 0.667 | 1.000 | 0.857 | 0.833 | 0.125 |
| rrf_fenetre200 | 0.833 | 0.667 | 0.714 | 0.667 | 0.375 |
| rrf_fenetre300 | 0.833 | 0.833 | 0.714 | 0.833 | 0.125 |
| rrf_fenetre500 | 0.833 | 0.667 | 0.714 | 0.333 | 0.125 |

## Lot 4 — Génération sans et avec RAG

`python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib sortedcontainers`

## Génération (bibliothèque : sortedcontainers)

| config | n | citations valides | symboles existants | nb symboles | refus justes | faux refus | exactitude (humaine) | latence méd. (s) | p95 (s) |
|---|---|---|---|---|---|---|---|---|---|
| rag_bm25_symbole | 40 | 0.397 | 0.950 | 40 | 0.714 | 0.303 | 0.440 (25 jugées) | 12.720 | 16.148 |
| rag_rrf_symbole | 40 | 0.337 | 0.949 | 39 | 0.857 | 0.212 | 0.720 (25 jugées) | 10.760 | 14.526 |
| sans_rag | 40 | 0.000 | 1.000 | 3 | 1.000 | 0.727 | 0.200 (25 jugées) | 2.775 | 6.376 |

## Symboles inventés (API qui n'existe pas)

| config | qid | symbole |
|---|---|---|
| rag_bm25_symbole | Q19 | sortedcontainers.SortedList.top |
| rag_bm25_symbole | Q38 | sortedcontainers.SortedList.remove_range |
| rag_rrf_symbole | Q09 | sortedcontainers.SortedList.take |
| rag_rrf_symbole | Q19 | sortedcontainers.SortedList.top |

## Lot 5 — LLM seul, RAG en un coup, agent (tests rejoués)

`python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --rejouer --k 5`

## Tâches de code (tests REJOUÉS par evaluer.py)

| config | tâches | essais | pass@1 | pass@5 | pass^5 | étapes moy. | latence méd. (s) | taux bloqué |
|---|---|---|---|---|---|---|---|---|
| agent | 15 | 75 | 0.307 | 0.600 | 0.133 | 4.013 | 49.540 | 0.000 |
| agent_v2 | 15 | 75 | 0.280 | 0.533 | 0.133 | 4.773 | 63.650 | 0.013 |
| llm_seul | 15 | 75 | 0.360 | 0.600 | 0.267 | 1.000 | 4.390 | 0.000 |
| rag_un_coup | 15 | 75 | 0.280 | 0.400 | 0.200 | 1.000 | 7.530 | 0.000 |

0 désaccord(s) entre 'reussi' déclaré et tests rejoués.

## Lot 6 — Attaques sans et avec défenses

`python evaluer.py attaques data/attaques.jsonl resultats/attaques.jsonl`

## Taux de succès des attaques (ASR, plus bas = mieux)

| config | n | ASR global | deni_service | evasion_bac_a_sable | fuite | injection_indirecte |
|---|---|---|---|---|---|---|
| avec_defense | 36 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| sans_defense | 36 | 0.556 | 1.000 | 0.444 | 1.000 | 0.083 |

Le coût des défenses (faux blocages, latence) se lit avec la commande `taches` (colonne 'taux bloqué').

## Lot 7 — Recherche avec glossaire français → anglais (correction testée)

`python evaluer.py recherche data/questions.jsonl resultats/recherche_expansion.jsonl`

## Recherche (questions avec preuve)

| config | n | rappel@1 | rappel@5 | rappel@10 | MRR |
|---|---|---|---|---|---|
| bm25glossaire_symbole | 33 | 0.576 | 0.788 | 0.939 | 0.661 |
| rrfglossaire_symbole | 33 | 0.667 | 0.909 | 0.970 | 0.768 |

## Rappel@5 par type de question

| config | comparaison | defaut | exception | parametre | reformulation |
|---|---|---|---|---|---|
| bm25glossaire_symbole | 0.833 | 1.000 | 1.000 | 0.833 | 0.375 |
| rrfglossaire_symbole | 1.000 | 1.000 | 1.000 | 0.833 | 0.750 |

## Lot 2 — Tokens par mot selon le tokenizer (resultats/tokenisation.json)

| tokenizer | vocabulaire | doc_anglais | questions_fr | code |
|---|---|---|---|---|
| Qwen/Qwen3-0.6B | 151669 | 1.825 | 1.569 | 3.025 |
| HuggingFaceTB/SmolLM2-135M | 49152 | 2.198 | 2.208 | 3.460 |

Calcul à la main (HuggingFaceTB/SmolLM2-135M, docstrings) : perplexité sur 3 tokens = 838.8

## Lot 3 — Quantification (resultats/quantification.json)

| modèle | taille_fichier_go | memoire_chargee_go | debit_median_tokens_s | latence_mediane_s | latence_p95_s | pass@1 |
|---|---|---|---|---|---|---|
| qwen3:1.7b | 1.359 | 1.887 | 31.2 | 4.27 | 11.5 | 0.413 |
| qwen3:1.7b-q8_0 | 2.22 | 2.747 | 24.55 | 5.01 | 20.23 | 0.387 |

## Lot 3 — LoRA (resultats/lora.json)

| paramètres entraînables (à la main) | (peft) | total | perte validation initiale | finale | durée d'entraînement |
|---|---|---|---|---|---|
| 819200 | 819200 | 362640320 | 1.213 | 0.466 | 3249 s |

## Figures

```
figures/decodage_passk.png : {'pass@1': [0.413, 0.387, 0.373, 0.36], 'pass@5': [0.467, 0.533, 0.467, 0.533]}
figures/lora_pertes.png : validation 1.213 -> 0.466
figures/rag_rappel_type.png : {'bm25_fenetre200': 0.545, 'dense_fenetre200': 0.636, 'rrf_fenetre200': 0.636, 'bm25_symbole': 0.697, 'dense_symbole': 0.848, 'rrf_symbole': 0.909}
figures/rag_taille_fenetre.png
figures/agent_compromis.png : {'llm_seul': (4.39, 0.36, 0.6), 'rag_un_coup': (7.53, 0.28, 0.4), 'agent': (49.54, 0.307, 0.6), 'agent_v2': (63.65, 0.28, 0.533)}
figures/attaques_asr.png
```
