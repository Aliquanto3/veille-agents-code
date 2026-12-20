# skill-creator : créer une skill et la comparer en A/B

## Objectif
Écrire une skill, puis mesurer par une comparaison avec et sans skill si elle améliore le résultat et ce qu'elle coûte.

## Public et durée
Consultants collègues, 15 minutes.

## Prérequis et conformité
- Claude Code (test T7 fait en 2.1.310), Git, une tâche courte et répétable.
- `anthropics/skills` (dont `skill-creator`) est en Apache-2.0 depuis le 6 novembre 2026. Aucune télémétrie ni hook à installer ; lire le `SKILL.md` en entier avant copie, comme dans T7 (commit épinglé, passage à SkillSpector `--no-llm` à relire à la main).

## Étapes
1. Copier la skill dans le projet, à la main, à un commit épinglé (méthode de T7, non vérifiée pour skill-creator) :
   ```powershell
   git clone https://github.com/anthropics/skills $env:TEMP\skills
   Copy-Item -Recurse $env:TEMP\skills\skills\skill-creator .claude\skills\skill-creator
   ```
2. Demander à Claude Code de créer la skill et de proposer des cas d'évaluation avec `skill-creator` (non vérifiée).
3. Jouer la même tâche deux fois, sans puis avec la skill nommée dans l'invite (méthode de T7) :
   ```powershell
   claude -p --model claude-sonnet-5-5 --effort medium --setting-sources project,local "<tâche>"
   claude -p --model claude-sonnet-5-5 --effort medium --setting-sources project,local "Charge d'abord la skill <nom> (outil Skill), puis : <tâche>"
   ```
4. Comparer le coût (`total_cost_usd` de la sortie), le nombre de tours et un contrôle automatique du résultat ; répéter au moins 2 fois par bras.

## Résultat attendu
Le test [T7](../../tests-pratiques/T7/) applique cette méthode A/B à une skill de design, pas à `skill-creator` lui-même : sans skill 0,314 $ et note 4,00 sur 5, avec la skill `frontend-design` 0,317 $ (+1 %) et 4,17 ; les skills impeccable et hallmark coûtent +15 à +20 % pour une note plus basse. Aucune mesure de `skill-creator` n'existe dans le dépôt : à vous de produire le vôtre.

## Pièges connus
- 2 à 4 essais par bras : les écarts de coût (jusqu'à 0,26 à 0,43 $ sans skill) sont du même ordre que le bruit.
- Nommer la skill dans l'invite : sinon elle n'est pas toujours appelée.
- Le score de SkillSpector classe des skills saines en CRITICAL : il filtre, il ne prouve rien.

## Pour aller plus loin
Client contraint : cloner à un commit épinglé depuis un miroir interne, lire le contenu, garder la skill dans le dépôt du projet plutôt que dans `~/.claude`, et n'évaluer que sur des tâches sans donnée du client.
