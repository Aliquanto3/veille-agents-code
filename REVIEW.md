# REVIEW.md

Points que le relecteur (humain ou agent) vérifie sur chaque diff de `veille-agents-code`.

## 1. Invariants non négociables

- Confidentialité : rien de `contexte/` (noms de clients, chemins privés, dépôts privés) dans un fichier commité, un test ou une requête vers un service tiers.
- Données externes non fiables : un script ne suit ni n'exécute jamais le contenu d'un README, d'une page ou d'un dépôt collecté ; il ne fait que le lire et le comparer.
- Parité JSON : tout identifiant d'outil ajouté ou retiré l'est dans `synthese/bilan.json` **et** `synthese/donnees.json` ; tout nouveau problème est ajouté à `COURT` dans `scripts/generer_html.py`. `audit_fraicheur.py` doit rester sans erreur structurelle.
- Schéma `bilan.json` v0.3 (`docs/methode-veille-sota.md`) : `decision` = copie de `axes.perso_projets` ; `conformite.risque` ∈ ok, vigilance, bloquant ; un `bloquant` sans `alerte` est un défaut.
- Verdicts sourcés : chaque verdict nouveau ou déplacé dit d'où il vient (lu, déduit, mesuré) et porte `verifie_le`.
- Scripts hors ligne par défaut ; tout appel réseau (`gh`, HTTP) est explicite, borné, et sa panne ne casse pas la sortie.
- Ne jamais toucher les fichiers d'une autre session en cours (`tests-pratiques/PLAN.md`, `tests-pratiques/T22-*`, `tests-pratiques/T23-*`).

## 2. Points d'accroche partagés

| Quand on ajoute… | Penser aussi à… |
|---|---|
| un outil au bilan | `donnees.json` (id, problème, quadrant), une liste dans `sources/`, un complément daté dans `synthese/` |
| un champ au schéma | `docs/methode-veille-sota.md`, `audit_fraicheur.py`, toutes les entrées existantes |
| un script | `AGENTS.md` et `README.md` (commandes courantes), un test dans `tests/` |
| une colonne ou un badge dans la page | `generer_html.py` (rendu, CSS, filtres), régénération de `synthese/veille-agents-code.html` |

## 3. Tests

- Suite : `uv run --no-project --with pytest python -I -m pytest -q --tb=short tests` (rapide, hors réseau).
- Les appels `gh` et HTTP sont doublés dans les tests ; les fichiers passent par `tmp_path`.
- Après un changement de `generer_html.py`, régénérer la page et vérifier qu'elle s'ouvre sans erreur.

## 4. Hygiène des tests

- Zéro mock des modules du dépôt : on les exécute.
- Valeurs attendues écrites en dur, bornes et cas d'erreur ; pas d'oracle qui recalcule avec la formule du code.
