# contexte-fixe : mesurer puis réduire le contexte fixe d'un agent

## Objectif
Voir ce que Claude Code charge avant votre première question, puis retirer les outils jamais appelés d'un sous-agent.

## Public et durée
Consultants collègues, 10 minutes.

## Prérequis et conformité
- Claude Code (test fait en 2.1.310) et un projet avec au moins un agent dans `.claude/agents/`.
- Rien à installer ; aucune télémétrie ajoutée. Pratique de configuration, sans licence propre.

## Étapes
1. Mesurer le contexte d'une session non interactive (le mode `-p` porte moins d'outils que l'interactif) :
   ```powershell
   claude -p "/context"
   ```
2. En session interactive, lancer `/context` et noter le total, les outils système et les outils différés.
3. Pour un plugin, lister ce qu'il charge en permanence (agents, skills, hooks, MCP) :
   ```powershell
   claude plugin details <nom-du-plugin>
   ```
4. Dans l'agent à alléger (`.claude/agents/<agent>.md`), donner une liste `tools:` explicite dans l'en-tête (non vérifiée ici ; le test T1 constate que la liste réduit les définitions) :
   ```yaml
   tools: Read, Write, Edit, Glob, Grep, Bash
   ```
5. Relancer l'agent, puis `/context` : comparer le total avec l'étape 2.

## Résultat attendu
Mesuré sur 257 sessions et 2 109 sous-agents ([T1](../../tests-pratiques/T1/)) :
- contexte total médian d'une session principale : 51,7 k tokens ; d'un sous-agent : 38,2 k ;
- 8 outils appelés dans moins de 10 % des sessions pèsent 17,8 k tokens, dont 10,8 k pour `Artifact` seul ;
- gain attendu en retirant ces outils d'un agent : environ 11 k tokens (27 %) au premier appel, soit 3 à 6 % du coût total en dollars.

## Pièges connus
- Les chiffres de `-p /context` ne reflètent pas une session interactive (25 k contre 51,7 k de contexte total).
- L'effet de `disallowedTools` sur la définition d'un outil n'est pas démontré ; une liste `tools:` l'est.
- Ne pas retirer l'outil du poste : seuls les agents qui n'en ont pas besoin sont concernés.

## Pour aller plus loin
Client contraint : tout se fait en local, sans réseau ni installation, donc sans demande d'autorisation. Seule la liste `tools:` s'ajoute à la configuration versionnée de l'agent ; la faire relire comme un changement de droits (moins d'outils, donc moins de surface).
