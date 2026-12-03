# Plan imposé du rapport (PDF, 12 pages maximum hors annexes)

Page de garde : titre, noms, bibliothèque, **URL du dépôt et hash du commit tagué v1.0**.

1. **Résumé** (½ page) : le problème, le système, 3 chiffres clés, la recommandation.
2. **Données** (1 p.) : corpus (taille en symboles, en mots et en tokens), questions et tâches par type,
   vérification croisée (combien d'annotations corrigées, pourquoi).
3. **Comprendre le modèle** (1,5 p.) : tokenisation (tokens/mot par type de texte et par tokenizer, coût d'un
   contexte RAG), perplexité par catégorie, test vrai/inventé. Interprétation reliée au cours (séance 1).
4. **Inférence et adaptation** (2 p.) : décodage (température → pass@1, pass@5), quantification (latence,
   mémoire, qualité), LoRA (paramètres entraînables calculés à la main ET comptés par le code, courbes de perte,
   format et symboles avant/après). Séance 2.
5. **RAG** (2 p.) : découpages, recherches, tableau par type de question, génération (citations, symboles
   existants, refus, exactitude humaine), expérience de paramètre avec courbe. Séance 3.
6. **Agent et sécurité** (2 p.) : outils, boucle, comparaison LLM seul / RAG / agent (pass@1, pass^5, étapes,
   latence) ; modèle de menace ; attaques ; ASR avant/après ; coût des défenses. Séance 4.
7. **Analyse d'erreurs** (1,5 p.) : au moins 15 échecs réels classés (tokenisation, recherche, génération,
   outil, boucle, sécurité, annotation), chacun avec sa cause et une correction testée ou argumentée.
8. **Recommandation et limites** (1 p.) : configuration retenue, pour quel usage, ce qu'il ne faut pas confier
   à l'assistant, ce qui changerait avec plus de moyens.
9. **Reproductibilité** (½ p.) : pour CHAQUE tableau et figure, la commande exacte qui le régénère.

Annexes (hors limite) : exemples de trajectoires d'agent, prompts complets, tableau complet des attaques.

Règles : chaque chiffre doit se retrouver dans `resultats/` avec `evaluer.py` ; chaque figure a un titre, des axes
nommés avec unités et une phrase d'interprétation ; toute référence citée est réelle et vérifiable.
