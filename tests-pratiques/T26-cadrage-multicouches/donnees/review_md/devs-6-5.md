# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Référence : `ARCHITECTURE-SPINE.md` (AD-n), sous `_bmad-output/planning-artifacts/architecture/`. Périmètre : une seule story (`CLAUDE.md`).

## 1. Invariants non négociables

- **Dépendances (AD-1)** : personne n'importe `cli` ; seul `cli` importe `web` ; `contracts`, `events` et `config` n'importent rien du projet ; `procs` est réservé à `gitio` et `toolrun`. `tests/static_rules.py` ne contrôle que cela : relire les autres flèches du spine à la main.
- **Un seul écrivain (AD-1)** : toute mutation d'un espace est une `Operation` de sa file (`engine/operations.py`). L'ordre sortie → projection → verdict → explication appartient à la file ; un corps n'émet aucun `SEQUENCE_KINDS`.
- **Propriétaires de fichiers (AD-5)** : `github.json` → `github_sim` ; `run.json` et `snapshots/` → `engine` ; `progress.json` → `progress`.
- **Bac à sable** : écritures et chemins par `wsfs` (confinement, hors `.git/`, LF). Le contrôle statique ne couvre que `scenarios`, `terminal`, `engine`, `github_sim`, et ne voit pas `os.replace`.
- **Le front ne calcule rien (AD-2)** : score, disponibilité, correspondance et texte d'annonce viennent du serveur (champs `_text`).
- **git (AD-3)** : environnement hermétique posé par `gitio` seul ; la sortie du contexte apprenant n'est jamais analysée pour en tirer un état.
- **Terminal (AD-4)** : ni shell ni PTY ; toute option absente de `content/terminal-allowlist.yaml` est refusée, y compris par abréviation ou après `--`.
- **Hors ligne (AD-13)** : aucun import réseau hors `llmrun` (`socket` toléré pour l'écoute de `web` et `cli`) ; aucune URL externe dans `static/`. `llmrun` ne transmet que `PASSED_VARIABLES` et le proxy : ni jeton ni clé.
- **HTTP (AD-19)** : `Host`, `Origin` sur les méthodes non sûres, cookie de session, CSP, aucun CORS. Seul `/osv/` est public : POST, corps borné (`web/app.py`).
- **Confidentialité** : pas de contenu de fichier de l'apprenant dans les journaux (AD-20) ; aucune trace Python affichée, mais `AppError(cause_text, action_text)` ou un 409 en français.
- **Réglages** : seul `config.py` lit `os.environ`.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
|---|---|
| un `kind` ou une charge (`events/catalog.py`) | `Kind` + `PAYLOADS`, ajout seulement avec valeur par défaut ; consommateur `static/js/store.js` ; `test_events.py` |
| une intention (`engine/intents.py`) | `register_intents()` appelé dans `create_app` ; `writes` exact : `writes=False` contourne les refus `quiz_altered` et `restore_failed` |
| un `element_id` ou une vue projetée | `ELEMENT_FORMS` (`contracts`) ; `elementTypes` et `projection` du volet (`views.js`), sinon `store.js` écarte la vue |
| un scénario, une op de setup, un gabarit, le format de `github.json` ou l'empreinte | `uv run --no-sync python scripts/update_fingerprints.py`, puis justifier chaque empreinte changée ; `scenarios/order.py` pour le socle |
| un type d'étape (`scenarios/steps/`) | le registre, sans toucher au moteur ni aux scénarios existants ; `test_steps.py`, `test_step_lint.py` |
| un fait de progression (`progress/facts.py`) | `FactKind`, `identity`, `derive`, et le rejeu au démarrage (`StepRunner.replay`) |
| un fichier de données versionné | `schema_version`, migration en ajout, version future refusée sans modification (AD-20) |
| une version d'outil ou de dépendance | table Stack du spine, `pyproject.toml`, `uv.lock`, `tools.toml`, `pyproject.toml` et `uv.lock` des deux gabarits (`test_stack_versions.py`, `test_exercise.py`) |
| un fichier commun aux gabarits `llm` et `no_ai` | l'autre gabarit : contenu identique à l'octet près |
| une commande qui agit sur `origin` | `terminal.AFTER_COMMAND_HOOKS` → recalcul des PR |

## 3. Tests exclus de la boucle rapide

Aucun marqueur pytest n'est déclaré : `-m` ne filtre rien. L'exclusion vient de `skipif`, donc **lire les lignes SKIPPED** (`addopts = "-ra"`). Aucun workflow CI n'est présent dans ce dépôt.

- Boucle rapide : `uv run --no-sync pytest -q tests/test_architecture.py tests/test_offline_rules.py <chemins ciblés>` et `uv run --no-sync ruff check .`
- Avant fusion, suite complète : `uv run --no-sync pytest -q`
- Vrais ruff et pytest dans l'environnement verrouillé, avec un dossier dont `uv-cache/` est déjà préchargé (PowerShell) :
  `$env:WDS_EXERCISE_UV='1'; $env:WDS_EXERCISE_DATA='<dossier>'; uv run --no-sync pytest -q tests/test_exercise.py tests/test_terminal_tools.py`
  Sans ces variables, `test_vrais_outils_dans_le_terminal` est sauté et `test_exercise.py` se replie sur l'interpréteur de l'application, sans `httpx`.
- Front (`test_*_dom.py`, `test_*_js.py`) : sauté sans Node. Installeurs : `test_install_ps1.py` exige PowerShell, `test_install_sh.py` un `sh` POSIX.
- Selon le système : jonctions et verrous de fichier (Windows), droits POSIX, liens symboliques. Un vert sur un seul OS ne prouve pas les autres.

## 4. Concurrence et état partagé

- **File** : epoch et refus d'écriture sont vérifiés à la soumission **et** à l'exécution. Une opération née hors file porte son `epoch` ; un contrôle fait avant `submit` se refait dans `precheck` ou dans le corps.
- **Veille** : un espace ne se rouvre pas tant que l'ancien fil vit (`_stopping`, `engine/manager.py`). Un corps long déclare `on_interrupt`.
- **Verrous** : ne pas attendre une file sous `WorkspaceManager._lock`. `EventLog` appelle ses abonnés sous un verrou non réentrant : un abonné ne publie pas et ne bloque pas.
- **`progress.json`** : passer par `ProgressStore.for_dir` (un verrou par dossier). Écrire `run.json` d'abord, soumettre les faits ensuite ; le premier fait d'une identité n'est jamais remplacé.
- **Écritures** : temporaire puis renommage, avec réessais sous Windows (`wsfs`). `save_run` réécrit tout le fichier : repartir de `load_run`.
- **Surveillant** : suspendu en `command` et `setup`, arrêté en `restoring` (son handle bloque le renommage sous Windows).
- **Caches** : `get_settings` et la liste blanche sont lus une fois par processus ; `StepRunner._cache` et `terminal._DECLARED` sont invalidés par date et taille ; `gitio._LANGUAGES` ne l'est jamais. Ne pas muter un objet rendu par un cache.
- **Routes `async`** : disque, git et sondes par `asyncio.to_thread`. `/osv/` ne prend ni verrou ni file (AD-11).

## 5. Hygiène des tests

- Ni réseau ni LLM réel, jamais de lecture de `.env` (`CLAUDE.md`). `netguard.py` ne protège que le processus pytest : un sous-processus doit être hors ligne par lui-même.
- `Settings(data_dir=tmp_path…)` pour tout test qui écrit : `Settings()` seul vise les vraies données de l'utilisateur.
- git réel par la fixture `git_path` ; elle échoue au lieu de sauter quand `CI` est défini.
- Fermer ce qu'on ouvre (`manager.close()` en `finally`) et remettre à zéro les registres globaux (`AFTER_COMMAND_HOOKS`, `INTENTS`). Préférer `monkeypatch` à une écriture directe dans `os.environ`.
- Synchroniser par `Event` ou par attente bornée d'une condition, pas par un `sleep` fixe. Les tests de performance (`test_projections.py`, `test_graph_layout.py`) dépendent de la charge : les relancer seuls avant de conclure.
- Une règle statique nouvelle a aussi un exemple synthétique qui la viole (`test_architecture.py`).
- Un correctif vient avec un test qui échoue sans lui ; un comportement du front s'exécute sur `tests/js/minidom.mjs`, une recherche de texte dans le source ne suffit pas.
