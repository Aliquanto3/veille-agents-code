# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Références : `AD-n` = `_bmad-output/planning-artifacts/architecture/architecture-wavedevsecops-2026-10-18/ARCHITECTURE-SPINE.md`. Périmètre : une seule story (`CLAUDE.md`).

## 1. Invariants non négociables

- **Un seul écrivain par espace** : toute mutation est une `Operation` de la file (`engine/operations.py`). Ordre fixe : sortie → projection → verdict → explication ; les `SEQUENCE_KINDS` sont réservés à la file (AD-1).
- **Dépendances** : `contracts`, `events`, `config` n'importent rien du projet ; seul `cli` importe `web` ; seul `procs` crée des processus, appelé par `gitio` et `toolrun`. `tests/static_rules.py` ne contrôle pas toutes les flèches d'AD-1 : relire les nouveaux imports.
- **Bac à sable** : chemins et écritures par `wsfs` (`confine`, refus de `.git/`, LF, atomique). Le contrôle statique ne couvre que `scenarios`, `terminal`, `engine`, `github_sim` : relire à la main les écritures ailleurs (`ci`, `hooks`, `web`).
- **Propriétaires** : `github.json` = `github_sim`, `run.json` = `engine`, `progress.json` = `progress` (AD-5).
- **Hors ligne** : aucun import réseau hors `llmrun` (`web` et `cli` : `socket` pour l'écoute seulement), aucune URL externe dans `web/static/` (AD-13). Le code d'exercice ne sort que sur `run_exercise_code{confirmed: true}`.
- **Terminal** : pas de shell ; sous-commandes et options en liste blanche. Chercher ce qu'une option ajoutée permet d'exécuter ou d'atteindre : `-c`, `--exec`, URL, greffon pytest `-p` (AD-4).
- **git** : environnement posé par `gitio` seul. La sortie du contexte apprenant n'est jamais analysée pour en tirer un état ; le contexte interne utilise des commandes stables en `LC_ALL=C` (AD-3).
- **HTTP** : écoute sur `127.0.0.1`, contrôle de `Host`, d'`Origin` et du cookie, CSP, aucun CORS. Seul `/osv/` est public, en `POST` et avec un corps borné (`web/app.py`, AD-19).
- **Le serveur calcule, le front dessine** : ni score, ni disponibilité, ni correspondance, ni texte d'annonce côté JS (AD-2).
- **Confidentialité et erreurs** : aucun contenu de fichier de l'apprenant dans `app.log` (AD-20) ; aucune trace Python affichée, mais `AppError` ou 409 avec `reason_text` en français. Environnement lu par `config` seul ; `llmrun` ne transmet que `PASSED_VARIABLES` et le proxy.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
|---|---|
| Un scénario, une op de setup, un gabarit `content/exercise/` | Régénérer par `uv run --no-sync python scripts/update_fingerprints.py` et justifier chaque empreinte changée ; `tests/test_fingerprints.py` |
| `scenario_id` ou ordre du socle | `scenarios/order.py` (catalogue et « Scénario suivant »), `tests/test_scenarios_socle.py` |
| `scenarios/ops/` ou `scenarios/steps/` | Un module par type, découvert seul : `Args` avec `Literal["<nom>"]`, puis `apply` ou `check` ; dates et identités fixes dans les ops |
| Un `kind` ou un `payload` | `Kind` et `PAYLOADS` (`events/catalog.py`), champs en ajout avec valeur par défaut, `web/static/js/store.js` |
| Une intention | `CATALOGUE` (`engine/intents.py`), `register_intents()` idempotent appelé dans `create_app`, liste d'AD-17, `writes` et `validate` exacts |
| Un `element_id` ou un volet | Générateur et analyseur dans `contracts`, `elementTypes` dans `web/static/js/views.js` |
| `contracts/github.py` | Littéraux redéclarés pour les vues (`tests/test_remote_view.py`), champs exclus de l'empreinte (`github_sim`) |
| Le contenu d'un instantané | `SNAPSHOT_ENTRIES` (`wsfs`), `engine/fingerprint.py`, restauration et Recommencer (AD-6) |
| Un fait de progression | `FactKind`, `Fact.identity`, `derive`, rejeu au démarrage, `progress/report.py` ; `RESTART_KIND` ne se renomme pas seul |
| Un fichier JSON persistant | `schema_version`, migration en ajout, refus d'une version future (AD-20) |
| Une version d'outil ou de dépendance | Table Stack du spine, `pyproject.toml`, `uv.lock`, `tools.toml`, `pyproject.toml` et `uv.lock` des deux gabarits |
| `content/exercise/` (fichiers communs) | Copies identiques à l'octet entre `llm` et `no_ai` (`tests/test_exercise.py`) |
| `content/pipeline.yaml` | Balises `wds:job` des trois fichiers CI (AD-10), `barrier` de `content/chain.yaml` |
| `tools.toml` ou l'installation | `install.ps1` **et** `install.sh`, `content/diagnostic.yaml` |

## 3. Tests exclus de la boucle rapide

- `pyproject.toml` ne déclare aucun marqueur : `-m "not slow"` n'exclut rien. La boucle rapide se fait par chemins ; les exclusions sont des `skipif`. Lire les sauts affichés par `-ra`.
- Vrais outils, sautés sans `WDS_EXERCISE_UV=1` (`test_exercise.py` tourne alors avec l'interpréteur de l'application). Il faut un dossier de données au cache uv préchargé par l'installeur. PowerShell : `$env:WDS_EXERCISE_UV='1'; $env:WDS_EXERCISE_DATA='<données>'; uv run --no-sync pytest -q tests/test_exercise.py tests/test_terminal_tools.py tests/test_pipeline.py`
- Front (`test_*_dom.py`, `test_*_js.py`, `test_code_external.py`) : sauté sans Node. Installeurs : `test_install_ps1.py` exige Windows PowerShell, `test_install_sh.py` un `sh` POSIX (sauté sous Windows).
- Garde-fous à lancer sur tout changement : `uv run --no-sync pytest -q tests/test_architecture.py tests/test_offline_rules.py tests/test_stack_versions.py tests/test_fingerprints.py`
- Avant fusion, suite complète : `uv run --no-sync pytest -q`, et `uv run --no-sync ruff check .`. La CI attendue couvre trois OS, un clone `autocrlf=true` et `unshare -n` (AD-18, AD-13) ; un poste seul ne prouve pas ces cas.

## 4. Concurrence et état partagé

- Une opération produite hors de la file (job, surveillant) porte l'`epoch` de sa création. Un refus dépendant de l'état est revérifié **à l'exécution**, pas seulement dans `submit` (`_write_refusal`, `precheck`).
- `writes=False` contourne les gardes `quiz_altered` et `restore_failed` : exiger une justification.
- `run.json` est écrit avant les faits ; `ProgressStore.submit` reste idempotent. Passer par `ProgressStore.for_dir` : une instance directe crée un second verrou.
- Un espace en veille ne se rouvre pas tant que son ancien fil vit (`_stopping`). Ne pas attendre un arrêt en tenant le verrou du gestionnaire.
- Toute opération longue déclare `on_interrupt` et arrête l'arbre de processus. L'entrée en `setup` ou `restoring` annule les runs avant de vider `ci/`.
- Les abonnés d'`EventLog` sont appelés sous son verrou : ni blocage, ni `publish` depuis un abonné. Dans `web`, disque et git passent par `asyncio.to_thread` ; `/osv/` ne prend ni verrou ni file.
- Caches : `get_settings` et la liste blanche sont lus une fois par processus ; `StepRunner` relit un scénario selon date et taille. Registres globaux : `INTENTS`, `RUNNERS`, `AFTER_COMMAND_HOOKS`, `ProgressStore._stores`.
- Windows : un lecteur ou le surveillant peut bloquer un renommage. Garder les réessais de `wsfs` et l'arrêt du surveillant pendant `restoring`.

## 5. Hygiène des tests

- Ni réseau ni LLM réel, jamais de lecture de `.env` (`CLAUDE.md`). `tests/netguard.py` ne protège que le processus pytest : un sous-processus exige sa propre garde ou un appel remplacé.
- Données dans `tmp_path` par `Settings(data_dir=…)`, jamais le vrai dossier utilisateur ; vrai git par la fixture `git_path`.
- Restaurer tout état global modifié (`AFTER_COMMAND_HOOKS`, `INTENTS`, `os.environ` par `monkeypatch`) et fermer moteurs, gestionnaires et instances en `finally` ou en fixture.
- Synchroniser par `Event`, `Future.result(délai)` ou attente bornée ; un `time.sleep` fixe ou un seuil de durée serré devient instable sous charge.
- Un contrôle statique est aussi testé sur un exemple fautif (`test_architecture.py`, `test_offline_rules.py`). Un correctif a un test qui échoue sans lui ; un test d'étape essaie aussi un contournement.
- Un nouveau `skip` porte une raison et ne masque rien en CI (modèles : `git_path`, `test_node_present_en_ci`). Ne pas régénérer une empreinte pour faire passer un test.
