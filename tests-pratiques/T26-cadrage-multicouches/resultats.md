# T26 : journal et résultats

## Écarts au protocole

- **2026-12-23, délai d'une session porté de 45 à 120 minutes**, pour toutes les étapes et les deux bras. `libr-9-6`, bras A, développement : session coupée à 45 minutes pendant de longues suites de tests, ralenties par la validation des 30 stories qui tournait en même temps. L'étape est rejouée depuis le début ; l'essai coupé (environ 1,53 $) compte dans le plafond, pas dans le coût du bras. Aucun jugement n'avait encore été rendu.
- **2026-12-23, plafond du pilote porté de 150 à 220 $** par Anaël, après les quatre premières sessions, plus chères que prévu.
- **2026-12-23, plafond du pilote porté de 220 à 245 $** par Anaël, après 7 stories jugées (environ 18 $ par story). Les résultats intermédiaires avaient été regardés ; aucun critère n'a changé.
- **2026-12-23, extension à 30 stories** acceptée par Anaël avant la lecture à 12, avec un plafond total de 580 $ (environ 8 % du quota hebdomadaire). Pour finir plus tôt, les stories 13 à 18 démarrent pendant le pilote, dans un lot à part ; 3 stories au plus en parallèle au lieu de 2. La lecture à 12 porte sur les 12 premières seulement.
- **2026-12-23, réserve avant plafond portée de 6 à 18 $ par story en parallèle** : le plafond n’est vérifié qu’avant de commencer une story.
- **2026-12-23, 8 h, pause avant un redémarrage du PC** demandé par Anaël. Aucune session coupée : chaque lot s'est arrêté après avoir enregistré son étape. Les stories commencées reprennent à l'étape suivante.

## Reprise après le redémarrage

1. Mesurer la RAM libre et le pool non paginé (4,6 Go avant le redémarrage).
2. Stories 1 à 12 : `t26.py lot 12 --max 2 --plafond 562`.
3. En parallèle, stories 13 à 18 : `t26.py lot 18 --depuis 13 --max 2 --plafond 562` (`--max 1` si la RAM libre est courte).
4. Après la lecture à 12 : `t26.py lot 30 --depuis 19 --max 2 --plafond 562`.
5. Prévenir Anaël si le quota hebdomadaire atteint 80 %.

Pour refaire une pause propre : créer un fichier illisible `donnees/sessions/_pause/pause.json`, attendre la fin des lots, puis le supprimer.
