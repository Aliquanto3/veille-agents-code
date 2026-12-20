# playwright-mcp : vérifier un écran dans un vrai navigateur

## Objectif
Faire parcourir par un agent les critères d'acceptation d'une story front dans un navigateur sans interface, pour trouver ce que pytest ne voit pas.

## Public et durée
Consultants collègues, 15 minutes.

## Prérequis et conformité
- Claude Code, Node.js, une application web qui tourne en local et une fiche de critères à parcourir.
- S'installe : `@playwright/mcp` (Apache-2.0, Microsoft ; test fait en 0.0.83) et un Chromium de Playwright, téléchargés par npm. Vérifier la provenance du paquet (`npm audit signatures`) ; lire le README avant d'installer.
- Navigation vers des sites externes à borner : `--allowed-origins` ne bloque pas les redirections.

## Étapes
1. Démarrer l'application à vérifier, par exemple `uv run <commande-du-projet>` (non vérifiée ici).
2. Déclarer le serveur dans un fichier `mcp.json` du dossier de travail (forme non vérifiée ; le test a utilisé `--headless --isolated`) :
   ```json
   {"mcpServers": {"playwright": {"command": "npx", "args": ["@playwright/mcp@0.0.83", "--headless", "--isolated"]}}}
   ```
3. Lancer la vérification avec le seul outil autorisé (le test donnait les droits `Read` et `mcp__playwright`) :
   ```powershell
   claude -p --model claude-sonnet-5-5 --effort medium --strict-mcp-config --mcp-config mcp.json --allowedTools "Read,mcp__playwright" "Parcours chaque critère de fiche.md et rends un JSON PASS, FAIL ou NA par critère, avec une preuve."
   ```
4. Relire les FAIL ; ne corriger le code que s'il y en a au moins un.

## Résultat attendu
- [T12](../../tests-pratiques/T12-front/) : 22 défauts d'interface semés sur 25 trouvés (88 %, intervalle 70 à 96 %), 0 faux positif sur 8 exécutions témoins, 0,141 $ par vérification (60 s). pytest : 0 sur 25 ; axe-core : 0 sur 26.
- [T7](../../tests-pratiques/T7/) : parcours de 7 étapes réussi 6 fois sur 6, 0,091 $ en moyenne, 22 s.

## Pièges connus
- Une correction renvoyée à la session de développement coûte 0,61 à 1,57 $ même si tout est PASS : ne la lancer que sur un FAIL.
- La fiche de vérification doit être la spec de l'agent de développement, sinon des écarts imaginaires apparaissent.
- Trois défauts manqués : l'agent a lu l'attribut DOM au lieu du rendu.

## Pour aller plus loin
Client contraint : en CI, `@playwright/cli` avec `@axe-core/playwright` (4 fois moins de tokens sur les parcours multi-étapes), en conteneur ou derrière un proxy qui borne les origines.
