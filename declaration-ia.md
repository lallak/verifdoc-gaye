# Déclaration d'usage de l'IA

Une déclaration complète n'est jamais pénalisée. Une déclaration absente ou inexacte l'est.

Un seul outil a été utilisé, **Claude Code (Anthropic), avec le modèle Claude Opus 5.5, dans VS Code**. Il a
proposé les 10 questions Q31 à Q40 de `data/questions.jsonl`, marquées `origine: ia_relue`. Chacune a été relue
(champ `verifie_par`), et `verifier_depot.py` ne signale aucune erreur sur les types. Il a écrit le code des
expériences, c'est-à-dire les scripts de `src/verifdoc/` (préparation du corpus, tokenisation, perplexité, décodage,
quantification, LoRA, recherche, génération, agent, bac à sable, attaques, figures) et `scripts/reproduire.py`, et
il a modifié `verifier_taches.py`. Il a aussi lancé les expériences et produit les fichiers de `resultats/` et de
`figures/`. Ce code a été contrôlé de plusieurs façons. Chaque chiffre est recalculé par `evaluer.py`, fourni avec
le sujet, et le rejeu des tests des tâches ne donne aucun désaccord sur 300 essais. Les 15 solutions de référence
passent toutes dans le bac à sable, et `reproduire.py --rapide` régénère tous les tableaux et figures. Il a généré
les données d'entraînement LoRA (188 exemples d'entraînement, 37 de test). 30 d'entre eux ont été relus à la main,
et `evaluer.py format` confirme 100 % de JSON valide et de symboles existants. Il a proposé les 75 jugements
d'exactitude avec leur motif, que Lalla GAYE a tous relus et validés le 13/12/2026 sans correction. Enfin, il a
rédigé la plupart des entrées du journal, hypothèses et interprétations comprises, ainsi que l'analyse d'erreurs, la
documentation du dépôt (`README.md`, `README.fr.md`, `LICENSE`, fichiers `SOURCES.md`) et le rapport, d'abord en
Markdown puis en LaTeX. Les chiffres de ces textes ont été recoupés avec `resultats/`, et les erreurs repérées ont été
corrigées (voir l'exemple ci-dessous).

## Questions et tâches proposées par une IA
Nombre de questions `origine: ia_relue` : 10 / 40 (25 % au maximum). Il s'agit de Q31 à Q40.
Comment elles ont été relues : chaque question a été relue par Lalla GAYE (champ `verifie_par`). La relecture a porté
sur le type, sur la preuve (symbole et extrait, qui doivent figurer dans la documentation) et sur la réponse attendue.
`verifier_depot.py` contrôle ensuite la répartition par type et la part de questions d'origine IA.

Tâches proposées par une IA : aucune. Les 15 tâches, leurs tests et leurs solutions de référence ont été écrits par
Lalla GAYE.

## Rédaction du rapport
L'IA a aidé à la rédaction du rapport, et aidé à la reformulation, la relecture et à la réorganisation section par section.

## Un exemple où l'IA s'est trompée
En rédigeant la partie LoRA du rapport, l'IA a écrit « 188 exemples tirés du corpus, dont 37 réservés au test ». Le
chiffre était faux. Il y a en réalité 188 exemples d'entraînement, dont 169 pour l'entraînement et 19 pour la
validation, plus 37 exemples de test, soit 225 au total. L'IA avait mal lu les données. L'erreur a été
détectée en relisant le passage et en le comparant à l'entrée « Données LoRA » du journal et aux fichiers
`data/lora/train.jsonl` et `data/lora/test.jsonl`.
