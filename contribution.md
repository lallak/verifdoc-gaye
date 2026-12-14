# Fiche de contribution

Projet réalisé seule (pas de second membre, voir `verifdoc.json`). La fiche doit être cohérente avec l'historique git.

## Membre A : Lalla GAYE
- Lots dont j'étais responsable : lots 0 à 7 (travail seule).
- Fichiers et fonctions que j'ai écrits (chemins) :
  - écrits moi-même : `data/questions.jsonl` (Q01 à Q30), `data/taches.jsonl` (T01 à T15, avec leurs tests) et
    `data/solutions_taches.py` (solutions de référence, non versionnées) ;
  - écrits avec Claude Code, sous ma direction, puis vérifiés : le code de `src/verifdoc/` et
    `scripts/reproduire.py`, le journal, l'analyse d'erreurs, la documentation et le rapport. Le détail fichier par
    fichier se trouve dans `declaration-ia.md`.
- Questions et tâches que j'ai rédigées (identifiants) / que j'ai vérifiées :
  - rédigées : Q01 à Q30 et T01 à T15 ;
  - vérifiées : Q01 à Q40, dont les 10 questions proposées par l'IA (Q31 à Q40), et T01 à T15. Les 15 solutions de
    référence passent leurs tests (`verifier_taches.py`, 15/15), et aucune solution vide ne les passe. Je les ai aussi
    vérifiées : les 75 jugements d'exactitude proposés par l'IA, validés sans correction, et 30 exemples LoRA
    (20 d'entraînement, 10 de test).
- Une décision du journal que j'ai portée, et pourquoi : remplacer la vérification croisée par une relecture à froid
  (entrée du 07/12). Sans second membre, personne d'autre ne pouvait relire les questions. Plutôt que de remplir
  `verifie_par` avec un faux second nom, j'ai choisi une auto-relecture, faite au moins un jour après l'écriture, et
  je l'ai signalée comme une limite dans le rapport.
- Une chose que je referais autrement : les données d'entraînement LoRA. 59 réponses sur 188 commençaient par
  recopier la docstring entre guillemets, et l'adaptateur a appris cette habitude : 14 sorties invalides sur 37, qui
  recopient la source sans refermer le JSON. J'écrirais des réponses courtes et reformulées en français, et je
  relirais un échantillon avant l'entraînement plutôt qu'après.
- Part estimée du travail total : 100 % de la part humaine (projet seule). Une grande partie du code et de la
  rédaction a été produite avec Claude Code (voir `declaration-ia.md`).

Signé : Lalla GAYE, le 15/12/2026
