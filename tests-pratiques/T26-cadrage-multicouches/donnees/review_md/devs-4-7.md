# REVIEW.md : à vérifier sur tout changement

AD-n renvoie à `_bmad-output/planning-artifacts/architecture/architecture-wavedevsecops-2026-10-18/ARCHITECTURE-SPINE.md`. Le spine décrit aussi des modules non livrés (`ci`, `hooks`) : ne pas signaler leur absence. Une seule story par changement ; ce qui dépasse son périmètre est un constat (`CLAUDE.md`).

## 1. Invariants non négociables

- **Dépendances** : personne n'importe `cli`, seul `cli` importe `web` ; `contracts`, `events` et `config` n'importent rien du projet ; seul `procs` crée des processus, appelé par `gitio` et `toolrun` seulement (`tests/static_rules.py`).
- **Un seul écrivain par espace** : toute mutation passe par une `Operation` de la file (`engine/operations.py`), jamais par une route web ni un fil à part. `writes=False` et `validate=False` se justifient : `writes=False` laisse passer l'opération en `quiz_altered` et en `restore_failed`.
- **Ordre des événements** : sortie → `state_projected` → verdict → explication. Une opération n'émet aucun `SEQUENCE_KINDS` ; seule la file publie `step_explanation`.
- **Propriétaires** : `github.json` → `github_sim` ; `progress.json` → `progress` ; `run.json` et `snapshots/` → `engine` (AD-5).
- **Bac à sable** : chemins résolus par `wsfs.confine` (hors `.git/`, sans lien sortant), écriture UTF-8, LF, atomique. Le contrôle statique ne couvre que `scenarios`, `terminal`, `engine` et `github_sim` : relire à la main les écritures ajoutées dans `web` ou ailleurs.
- **git** : environnement hermétique posé par `gitio` seul. La sortie du contexte apprenant n'est jamais analysée pour en tirer un état ; les lectures internes passent par `Git.internal` ou `Git.run` (`LC_ALL=C`).
- **Terminal** : ni shell ni PTY ; toute option git admise figure dans `content/terminal-allowlist.yaml`. Refuser ce qui exécute, sort du dépôt ou accepte une URL (AD-4).
- **Réseau** : aucune sortie hors `llmrun`, lancé seulement avec `confirmed: true` vérifié côté serveur, après un instantané, et jamais déclaré par une étape. Aucune URL externe dans `static/` (AD-13).
- **HTTP** : écoute sur `127.0.0.1` ; `Host`, cookie et `Origin` vérifiés par `protect` (`web/app.py`) ; aucun CORS, CSP conservée. Seul `/osv/` est sans cookie, en `POST` et en lecture.
- **Confidentialité** : ni jeton, ni contenu de fichier de l'apprenant dans `app.log` (`access_log=False` protège le jeton) ; identifiants de proxy masqués au diagnostic ; `llmrun.PASSED_VARIABLES` reste une liste blanche.
- **Le serveur décide, le front dessine** : score, disponibilité, correction et textes (`*_text`) viennent du serveur (AD-2). Une réponse ou une explication n'est pas envoyée avant l'heure (`StepRunner.panel`).
- **Erreurs** : `AppError` (cause et action, en français) ou 409 avec `reason_text` ; jamais de trace Python à l'écran. Réglages lus par `config` seul.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| un `kind` ou un `payload` (`events/catalog.py`) | `PAYLOADS`, valeur par défaut des champs ajoutés (ajout seulement), `SEQUENCE_KINDS`, `static/js/store.js`, `test_events.py` |
| une intention | `register_intents()` idempotent, appel dans `create_app`, `writes`, `engine/intents.py`, refus 404/409/422 |
| `run.json`, `github.json`, `progress.json` | `schema_version`, migration en ajout seulement, refus d'une version future ; anciens fichiers sans la nouvelle clé (`validated` dans `engine/steps.py`) ; rejeu des faits |
| une entrée du dossier d'un espace | `wsfs.Layout`, `SNAPSHOT_ENTRIES`, empreinte, restauration et reprise (`engine/snapshots.py`) |
| un scénario, une op de setup, un gabarit, `FORCED_CONFIG` ou l'empreinte | `content/fingerprints.json`, par `uv run --no-sync python scripts/update_fingerprints.py` ; tout écart doit être expliqué |
| un type d'étape (`scenarios/steps/`) | registre `STEP_TYPES`, `check`, `panel`, lint du chargeur ; ni le moteur ni les scénarios existants ne changent |
| une commande du terminal | YAML de la liste blanche, `read` (admise pendant un quiz), `touches_origin` (rafraîchit les PR), textes de refus |
| une version d'outil ou de dépendance | table Stack du spine, `pyproject.toml`, `uv.lock`, `tools.toml`, `pyproject.toml` et `uv.lock` des deux gabarits, extrait `content/osv/` |
| un fichier commun des gabarits `llm` et `no_ai` | l'autre gabarit : identiques à l'octet près, hors `pyproject.toml` et `uv.lock` (`test_exercise.py`) |
| un `element_id` ou un volet | grammaire dans `contracts`, `elementTypes` et `projection` dans `views.js` ; `workspace.js`, `layout.js` et `store.js` ne nomment aucune vue |
| une couleur ou un style | `tokens.css`, thèmes clair et sombre, contrastes de `test_shell_ui.py` |
| `install.ps1` ou `install.sh` | l'autre installeur, `tools.toml`, le README |

## 3. Tests exclus de la boucle rapide

Aucun marqueur pytest n'est déclaré et `addopts` vaut `-ra` : rien n'est exclu par `-m`. Les trous viennent des tests ciblés et des sauts selon le poste ; lire les lignes `SKIPPED`, un saut n'est pas un succès.

- **Suite complète** : `uv run --no-sync pytest -q`. **Règles transverses**, à lancer quel que soit le changement : `uv run --no-sync pytest -q tests/test_architecture.py tests/test_offline_rules.py tests/test_fingerprints.py tests/test_stack_versions.py`. **Style** : `uv run --no-sync ruff check .` et `uv run --no-sync ruff format --check .`.
- **Front** (`test_*_dom.py`, `test_*_js.py`) : sauté sans Node.
- **git** : la fixture `git_path` saute sans git conforme, ou échoue si `CI` est posé.
- **Gabarits verrouillés** : sans variable, `test_exercise.py` utilise l'interpréteur de l'application, sans `httpx`. Voie complète en PowerShell, avec un dossier de données dont `uv-cache` est préchargé : `$env:WDS_EXERCISE_UV='1'; $env:WDS_EXERCISE_DATA='<données>'; uv run --no-sync pytest -q tests/test_exercise.py`.
- **pip-audit réel** : `uv run --no-sync pytest -q tests/test_osv.py -k pip_audit_bout_en_bout` (sauté sans `pip_audit`).
- **Selon l'OS** : `test_install_ps1.py` et les verrous ou jonctions sous Windows ; `test_install_sh.py` et les droits POSIX ailleurs. Dire quel OS n'a pas été vérifié.

## 4. Concurrence et état partagé

- **File** : un fil par espace. Un contrôle fait à la soumission est refait à l'exécution, car l'état a pu changer (`_check_save`, `_write_refusal`, `_check_epoch`). Un résultat produit hors de la file porte l'`epoch` de sa création.
- **Interruption** : toute opération longue déclare `ctx.on_interrupt` et a un délai issu de `Settings` ; `index.lock` n'est supprimé qu'une fois l'arbre de processus arrêté.
- **`run.json`** : relire puis fusionner (`{**run, …}`) sans écraser les clés des autres. Il est écrit avant les faits ; ceux-ci sont idempotents et le premier passage n'est jamais remplacé (AD-14).
- **`progress.json`** : ajouter des faits par `ProgressStore.for_dir(...)`, jamais par une instance directe : le verrou est unique par dossier.
- **Verrous** : `WorkspaceManager._lock` n'est pas tenu pendant l'attente d'une file (`_sleep_all`). Les abonnés d'`EventLog` sont appelés sous son verrou : ni blocage, ni republication. Ouverture d'un espace : vérifier puis créer sous `open_lock`.
- **Boucle asyncio** : disque, git et attentes passent par `asyncio.to_thread` ; `/osv/` ne prend ni verrou ni file (AD-11).
- **Caches du processus** : `get_settings`, liste blanche (`lru_cache`), `_LANGUAGES`, `StepRunner._cache` (clé : date et taille), `INTENTS`, `AFTER_COMMAND_HOOKS`. Vérifier l'invalidation et le double enregistrement.
- **Restauration** : surveillant arrêté, `restoring` écrit avant le premier renommage ; un arrêt à chaque phase doit rester récupérable. Sous Windows, un fichier ouvert bloque le renommage : garder les essais espacés.

## 5. Hygiène des tests

- Aucun réseau ni LLM réel, jamais de lecture de `.env`. La garde de `conftest.py` ne couvre que le processus pytest : contrôler à part chaque sous-processus.
- Données dans `tmp_path` par `Settings(data_dir=...)`, jamais le vrai dossier de l'utilisateur ; environnement modifié par `monkeypatch`.
- Rendre l'état global : `unregister_intent`, `Instance.stop()`, fermeture des moteurs et des flux, y compris si le test échoue.
- Synchroniser par `Event`, `Future` ou attente bornée ; un `sleep` fixe avant une assertion est un constat.
- Comportement git vérifié sur un vrai dépôt (`git_path`), pas sur le texte d'une commande. Un correctif vient avec un test qui échoue sur l'ancien code.
- Une règle de `static_rules.py` garde son exemple fautif ; ne pas l'assouplir, ni régénérer une empreinte, pour faire passer un test.
- Un nouveau saut a une raison explicite et ne masque pas un prérequis en CI.
