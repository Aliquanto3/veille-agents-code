# T26 : cadrage BMAD contre fiche courte, stories multi-couches

Protocole et critère de décision : `protocole.md`. Depuis ce dossier :

```powershell
uv run --no-project python -I t26.py plan 12                 # gratuit : ce qui serait lancé
uv run --no-project python -I t26.py lot 12 --plafond 150    # PAYANT : pilote
uv run --no-project python -I t26.py arbitrage               # liste à trancher
uv run --no-project python -I t26.py analyse                 # décision
```

Les dépôts sources sont cherchés à côté de `veille-agents-code` (`T26_DEPOTS` pour un autre dossier). Les dossiers jetables vont dans `_hors-depot/t26`. Les sessions brutes ne sont pas versionnées.
