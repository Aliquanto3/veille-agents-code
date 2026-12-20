# natif-memoire : un CLAUDE.md court avec les commandes utiles

## Objectif
Écrire un `CLAUDE.md` de 16 lignes qui nomme les commandes de test et de lint, et constater qu'il ne coûte pas plus cher qu'un fichier plus long.

## Public et durée
Consultants collègues, 15 minutes.

## Prérequis et conformité
- Claude Code (test T3 fait avec Sonnet 5.5) et un projet Python géré par `uv` avec des tests.
- Fonction native et locale (fichier `CLAUDE.md`, mémoire automatique) : rien à installer, pas de télémétrie ajoutée, pas de licence propre. Relire régulièrement la mémoire automatique pour y retirer les entrées fausses ou périmées.

## Étapes
1. Mesurer le contexte de départ (le test T3 a vérifié ce qui est chargé avec cette commande) :
   ```powershell
   claude -p "/context"
   ```
2. Créer à la racine un `CLAUDE.md` court : langue du code, commandes, règles qui touchent au code. Modèle de T3 (16 lignes, environ 0,4 k tokens), à adapter :
   ```markdown
   # <projet> (Python, uv)
   ## Commandes
   - Toujours `uv run ...` (jamais `python`, `pytest` ni `ruff` nus).
   - Pendant le développement : tests ciblés, `uv run pytest -q <chemins>`.
   - Une seule fois, à la fin : `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest -q`.
   ## Règles
   - Une seule story : ce qui dépasse son périmètre n'est pas implémenté.
   - Au plus 3 cycles « correctif puis tests » sur un même échec.
   ```
3. Relancer `/context` et noter l'écart de tokens (non vérifiée avec ce fichier précis).
4. Donner à Claude Code une tâche courte et bornée, puis lancer les contrôles de fin :
   ```powershell
   uv run ruff check .; uv run ruff format --check .
   ```

## Résultat attendu
Sur 40 sessions, 4 stories rejouées ([T3](../../tests-pratiques/T3/)) :
- coût : le `CLAUDE.md` minimal (0,4 k tokens) coûte 3,6 % de moins que l'actuel (2,1 k tokens), intervalle de confiance à 95 % de -8 % à +7 % : aucune différence prouvée ;
- réussite aux tests cachés : actuel 85,6 %, minimal 82,8 % ; sans un run aberrant du minimal, actuel 86,0 %, minimal 85,9 % ;
- lint propre (ni erreur `ruff` ni fichier à reformater) : 20 runs sur 20 avec le minimal, 12 sur 20 avec l'actuel.

## Pièges connus
- Il faudrait retirer environ 10 k tokens de `CLAUDE.md` pour gagner 10 % : à 2 k tokens, le raccourcir n'économise rien. Garder les consignes utiles.
- Le gain de lint disparaît si un agent reçoit déjà les commandes dans son prompt.
- Le « fichier actuel » comparé était générique et court ; l'effet d'un fichier de 200 lignes n'est pas mesuré.

## Pour aller plus loin
Client contraint : le fichier est versionné avec le dépôt et relu comme du code. Y mettre des commandes et des règles, jamais de noms de clients, de chemins privés ni de secrets.
