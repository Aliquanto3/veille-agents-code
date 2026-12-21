# Reprise de T25 après le redémarrage du 2026-12-21

Lot arrêté à 09:35 sur l'alerte de mémoire non paginée du noyau (3,0 Go). Décision d'Anaël : redémarrer le PC, puis reprendre.

1. Relever la mémoire non paginée (doit être retombée vers 1 Go) et la RAM libre ; garder le PC éveillé.
2. Depuis `tests-pratiques/T25-moins-ecrire/scripts` :
   `uv run --no-project python -I t25.py lot plan_t25.json --max 3 --plafond 47 --arret 13:14`
   (les runs déjà dans `donnees/runs.jsonl` sont sautés ; il en reste 36).
3. Ensuite : `uv run --no-project python -I rapport.py --controle` (rejouer les invalides), puis `rapport.py`, puis `resultats.md` avec le verdict de chaque bras ; transmettre le verdict à la session `veille-etape3` (local_c11adf17-c7bd-4db6-af38-9f29ff2f86a0, PR #17) pour les fiches ponytail, Chisle et benjamin-plus ; PR de l'étape 4 sur agent-cost-kit si une consigne est retenue (sans fusion) ; puis lancer l'essai Copilot avec modèle local dans slm-quality-bench (accordé par Anaël) ; cocher l'étape 2 du protocole fusionné (kit v0.39.0 publié à 09:00, 24,76 $, 1 h 10).
4. Constat à garder pour le verdict : `s64-b3` (benjamin-plus) n'a pas pu commiter, car sa règle « une seule commande » produit `git -C … add -A && git -C … commit`, refusé par la liste d'autorisations.
