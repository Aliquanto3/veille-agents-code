# mutation : trouver les tests faibles d'une story avec la mutation bornée

## Objectif
Muter seulement les lignes qu'une story a modifiées, puis montrer les survivants à un agent qui écrit les tests manquants.

## Public et durée
Consultants collègues, 15 minutes sur une story courte (environ 70 mutants). Mutation mesurée en [T4](../../tests-pratiques/T4/) : 1,7 min et 13,5 min sur deux stories, 24 à 42 min estimées pour les trois autres (arrêtées au budget de 20 min) ; d'où le budget de 10 min de l'étape 2.

## Prérequis et conformité
- Dépôt Python avec `uv`, des tests pytest et un commit précédant la story.
- S'installe dans l'environnement du projet : `cosmic-ray` 8.7.0 (MIT). Exécution entièrement locale, sans réseau ni télémétrie. mutmut (BSD-3) exige WSL ou Linux.

## Étapes
1. Créer une copie jetable du dépôt (la mutation réécrit les sources) puis y installer l'outil (non vérifiée telle quelle ; le test a utilisé `uv pip install cosmic-ray` dans le `.venv`) :
   ```powershell
   git worktree add ..\mutation-jetable <commit-de-la-story>; Set-Location ..\mutation-jetable
   uv sync; uv pip install cosmic-ray
   ```
2. Lancer la mutation bornée (script de [T4](../../tests-pratiques/T4/) ; le test l'a lancé avec `python`, la forme `uv run` est non vérifiée) :
   ```powershell
   uv run python <dossier-veille-agents-code>\tests-pratiques\T4\mutation_story.py --worktree . --base <commit-avant-la-story> --modules <fichiers-src,séparés-par-des-virgules> --tests <tests-de-la-story> --story <id> --out <dossier-rapport> --budget-min 10 --timeout-test 60
   ```
3. Lire `<dossier-rapport>/<id>.json` : mutants tués et survivants (ligne, opérateur, diff).
4. Donner à un agent la liste des survivants dédoublonnés (fichier, ligne, diff d'une ligne) avec la consigne d'écrire un test qui tue chacun, ou d'indiquer « équivalent » avec la raison.
5. Après un arrêt par échéance, des sources de la copie peuvent rester mutées : la jeter depuis le dépôt d'origine (`git worktree remove --force ..\mutation-jetable`), sans toucher aux fichiers du dépôt de travail.

## Résultat attendu
- [T4](../../tests-pratiques/T4/) : un vrai trou de test dans 5 stories sur 5 ; seule 1 story sur 5 tient sous 10 minutes (1,7 min) ; pas de porte de CI.
- [T10](../../tests-pratiques/T10-hypothesis/) (T10b) : l'agent tue 134 survivants non équivalents sur 134, contre 59 % avec une simple consigne de renforcement, pour 0,22 $ par exécution ; il reconnaît seul les 8 équivalents.

## Pièges connus
- `uv run --with cosmic-ray` donne un faux « 0 % de survie » : la ligne de base échoue sans message.
- Chemin court Windows (`UTILIS~1`) : écritures refusées ; utiliser le chemin long.
- Le script suppose Windows (`.venv\Scripts`, `taskkill`).

## Pour aller plus loin
Client contraint : outil local en MIT, mais ne montrer à l'agent que des diffs de code autorisé à sortir ; en CI, un job nocturne non bloquant par fichier plutôt qu'une porte de fusion.
