# T26 : journal et résultats

## Écarts au protocole

- **2026-12-23, délai d'une session porté de 45 à 120 minutes**, pour toutes les étapes et les deux bras. `libr-9-6`, bras A, développement : session coupée à 45 minutes pendant de longues suites de tests, ralenties par la validation des 30 stories qui tournait en même temps. L'étape est rejouée depuis le début ; l'essai coupé (environ 1,53 $) compte dans le plafond, pas dans le coût du bras. Aucun jugement n'avait encore été rendu.
- **2026-12-23, plafond du pilote porté de 150 à 220 $** par Anaël, après les quatre premières sessions, plus chères que prévu.
- **2026-12-23, plafond du pilote porté de 220 à 245 $** par Anaël, après 7 stories jugées (environ 18 $ par story). Les résultats intermédiaires avaient été regardés ; aucun critère n'a changé.
- **2026-12-23, extension à 30 stories** acceptée par Anaël avant la lecture à 12, avec un plafond total de 580 $ (environ 8 % du quota hebdomadaire). Pour finir plus tôt, les stories 13 à 18 démarrent pendant le pilote, dans un lot à part ; 3 stories au plus en parallèle au lieu de 2. La lecture à 12 porte sur les 12 premières seulement.
- **2026-12-23, réserve avant plafond portée de 6 à 18 $ par story en parallèle** : le plafond n’est vérifié qu’avant de commencer une story.
- **2026-12-23, 8 h, pause avant un redémarrage du PC** demandé par Anaël. Aucune session coupée : chaque lot s'est arrêté après avoir enregistré son étape. Les stories commencées reprennent à l'étape suivante.
- **2026-12-23, 13 h 45, reprise après redémarrage** à 4 stories en parallèle (22 Go de RAM libre, pool non paginé 0,6 Go). Claude Code est passé de 2.1.354 à 2.1.357 ; les deux bras de `serv-4-4`, `usin-6-3` et `libr-9-4` chevauchent ce changement.

## Lecture à 12 stories (2026-12-23, 15 h 10)

Défaut Important : BMAD 5, fiche 6 (fiche seule 1, `devs-9-2` ; BMAD seul 0). Écart +8 points, borne haute +23. Gain de coût de la fiche 9 % (borne basse 6 %). Tests d'origine 39 % dans les deux bras ; 1 régression chez la fiche. 3 constats restent à trancher dans l'ensemble ; aucun arbitrage ne peut déclencher l'arrêt. Décision prévue au protocole : continuer jusqu'à 30.

Le lot 19 à 30 démarre avec un plafond provisoire de 400 $ : au rythme mesuré (3 points de quota pour 100 $), 580 $ dépasseraient les 80 % annoncés à Anaël. Il a ensuite accepté de dépasser 80 % : plafond total rétabli à 580 $.
- **19 h 14, arrêt du lot 27 à 30** : dossier de travail verrouillé un instant par Windows après `devs-1-5` bras A, dont le résultat était déjà enregistré. La suppression est désormais retentée ; aucune session rejouée.
- **Vers 20 h 50, jugement de `libr-9-5` bras B rejoué** : le juge a fini par un commentaire au lieu du JSON demandé. Réponse écartée sans être comptée, session rejouée à l'identique ; son coût compte dans le plafond.

## Reprise après le redémarrage

1. Mesurer la RAM libre et le pool non paginé (4,6 Go avant le redémarrage).
2. Stories 1 à 12 : `t26.py lot 12 --max 2 --plafond 562`.
3. En parallèle, stories 13 à 18 : `t26.py lot 18 --depuis 13 --max 2 --plafond 562` (`--max 1` si la RAM libre est courte).
4. Après la lecture à 12 : `t26.py lot 30 --depuis 19 --max 2 --plafond 562`.
5. Prévenir Anaël si le quota hebdomadaire atteint 80 %.

Pour refaire une pause propre : créer un fichier illisible `donnees/sessions/_pause/pause.json`, attendre la fin des lots, puis le supprimer.
