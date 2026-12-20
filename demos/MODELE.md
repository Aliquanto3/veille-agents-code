# Modèle de fiche de démonstration

Une fiche `demos/<id>/README.md` rend un outil recommandé aux collègues reproductible en atelier. `<id>` est l'identifiant de l'outil dans `synthese/bilan.json`. Soixante lignes au plus. Les sept titres ci-dessous sont obligatoires, dans cet ordre, au niveau `##` : `tests/test_demos.py` les vérifie.

Règles :
- les commandes sont en PowerShell, prêtes à copier, reprises des protocoles de `tests-pratiques/` (lecture seule) ; une commande qui n'apparaît dans aucun test est suivie de « non vérifiée » ;
- le résultat attendu est chiffré, tiré du test pratique, avec un lien relatif vers son dossier (`../../tests-pratiques/T…/`) ;
- aucun nom de client, aucun chemin privé, aucun chemin absolu.

Squelette à copier :

```markdown
# <Outil> : <intitulé de la démo>

## Objectif
Une phrase.

## Public et durée
Consultants collègues, 15 minutes au plus.

## Prérequis et conformité
Versions, ce qui s'installe, licence, télémétrie à couper.

## Étapes
1. ...

## Résultat attendu
Chiffres du test, lien vers `../../tests-pratiques/T…/`.

## Pièges connus
- ...

## Pour aller plus loin
Variante pour un client contraint.
```
