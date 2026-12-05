---
name: capsule-veille
description: Génère et envoie (ou met en brouillon Gmail) 1 ou plusieurs capsules thématiques de veille de 3–5 minutes depuis synthese/capsules-plan.json et synthese/guide-liens.json, avec contrôle déterministe de fraîcheur GitHub et curseur d'état local.
---

# Skill `capsule-veille` — Digestion progressive de la veille (20 capsules)

Utiliser cette skill quand l'utilisateur demande :
- *« Envoie-moi la prochaine capsule de veille »* / *« Envoie-moi 2 capsules pour le week-end »* ;
- *« Prépare un brouillon Gmail de la prochaine capsule »* ;
- *« Où j'en suis des capsules de veille ? »* ;
- ou lors d'une automatisation planifiée locale (`/automation`).

## Règles impératives

1. **Confidentialité Gmail stricte** :
   - **Autorisé** : noms de dépôts personnels publics/locaux d'Anaël (`pilotage-projets`, `harness-lab`, `agent-cost-kit`, `devsecops-dojo`, `librarian-bench`, `eval-dojo`, `veille-agents-code`).
   - **Interdit** : ne jamais copier dans l'e-mail un nom de client, un contexte confidentiel ou un chemin privé issu de `contexte/projets-locaux.md`.
2. **Contrôle de fraîcheur discipliné (zéro bruit non audité)** :
   - Toujours lancer `--check-gh` pour vérifier de manière déterministe les releases, licences, archivages et advisories GHSA des dépôts de la capsule.
   - Ne lancer de recherche web SOTA supplémentaire **que si** un delta factuel est détecté, si la base a > 30 jours, ou si l'utilisateur le demande explicitement. Tout élément web non contre-expertisé doit être isolé dans un encart explicite **« Signal fraîcheur du jour (non contre-expertisé) »**, sans jamais réécrire silencieusement les verdicts audités.
3. **Sécurité Gmail & mode sans surveillance (`AGY_UNATTENDED`)** :
   - Lire le skill `gmail` avant tout appel CLI.
   - Toujours passer `--html --body-file <chemin_absolu.html>` (jamais `--body` inline sur Windows).
   - **Mode manuel (chat interactif)** : déterminer le compte Gmail connecté via `list_plugin_accounts`, confirmer destinataire, objet et résumé avant `gmail mutate send` (ou demander l'autorisation `ask_custom_permission` si demandée).
   - **Mode automatisation sans surveillance (`AGY_UNATTENDED`)** : `mutate send` est bloqué par le CLI Gmail ; utiliser exclusivement `gmail mutate create-draft --to "<adresse_gmail_connectee>" --subject "<objet>" --html --body-file "<html_path>"`.
4. **Avancement du curseur uniquement après succès** :
   - N'exécuter `--marquer-envoyee` qu'**après** confirmation que `gmail mutate send` ou `gmail mutate create-draft` a réussi (code retour 0).

## Procédure étape par étape

1. **Consulter l'état du parcours** (si demandé) :
   ```powershell
   uv run --no-project python -I scripts/generer_capsules.py --statut
   ```
2. **Générer la ou les N prochaines capsules** (`--nb 1` par défaut, `--nb 2` le week-end ou sur demande) :
   ```powershell
   uv run --no-project python -I scripts/generer_capsules.py --prochaine --nb 1 --check-gh
   ```
   *(Ou `--numero 5` pour une capsule spécifique. Si `--check-gh` retourne `indisponible` en sandbox faute de réseau, relancer uniquement la vérification si nécessaire ou mentionner le mode hors ligne.)*
3. **Lire le fichier `.meta.json` retourné** (`objet`, `html_path`, `numero`, `nb_deltas_gh`).
4. **Envoyer ou créer le brouillon dans Gmail** (en remplaçant `<adresse_gmail_connectee>` par l'adresse retournée par `list_plugin_accounts`) :
   - En mode manuel interactif :
     ```powershell
     gmail mutate send --to "<adresse_gmail_connectee>" --subject "<objet>" --html --body-file "<html_path>"
     ```
   - En mode automatisation planifiée (`AGY_UNATTENDED`) ou si l'utilisateur demande un brouillon :
     ```powershell
     gmail mutate create-draft --to "<adresse_gmail_connectee>" --subject "<objet>" --html --body-file "<html_path>"
     ```
5. **Avancer le curseur local** (uniquement si l'étape 4 a réussi) :
   ```powershell
   uv run --no-project python -I scripts/generer_capsules.py --marquer-envoyee <numero> --mode envoi
   ```
   *(Remplacer `--mode envoi` par `--mode brouillon` si `create-draft` a été utilisé.)*
