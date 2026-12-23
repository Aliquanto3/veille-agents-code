# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Référence : `ARCHITECTURE-SPINE.md` (AD-1 à AD-20), sous `_bmad-output/planning-artifacts/architecture/`. Une seule story par changement (`CLAUDE.md`).

## 1. Invariants non négociables

- **Dépendances** : `contracts`, `events`, `config` n'importent rien du projet ; personne n'importe `cli`, seul `cli` importe `web` ; seuls `gitio` et `toolrun` importent `procs`, seul créateur de processus. `tests/static_rules.py` ne contrôle que cela : relire à l'œil les autres flèches du spine.
- **Un seul écrivain** : toute mutation d'un espace est une `Operation` de sa file (`engine/operations.py`), jamais une écriture depuis une route `web`.
- **Ordre fixe** : sortie → `op_exit` → `state_projected` → verdict → explication. Une opération n'émet aucun `SEQUENCE_KINDS` ; seul `engine/operations.py` publie `step_explanation`.
- **Fichiers du bac à sable** : chemins par `wsfs.confine`, écritures par `wsfs`. Le contrôle statique couvre `scenarios`, `terminal`, `engine`, `github_sim`, pas `web` ni `projections`.
- **Propriétaires** : `github.json` → `github_sim` ; `run.json` et `snapshots/` → `engine` ; `progress.json` → `progress` (AD-5).
- **Git** : lancé par `gitio` avec `hermetic_environment`. La sortie du contexte apprenant n'est jamais analysée pour en tirer un état (AD-3).
- **Terminal** : ni shell ni PTY ; toute sous-commande ou option absente de `content/terminal-allowlist.yaml` est refusée (AD-4).
- **Hors ligne** : aucun import réseau dans `src/` hors `llmrun` (`socket` admis dans `web` et `cli`), aucune URL externe dans `static/`. Le code d'exercice ne part que sur `run_exercise_code{confirmed: true}` (AD-13).
- **HTTP local** : écoute sur `127.0.0.1` ; `Host`, `Origin` et cookie vérifiés dans `web/app.py` ; seul `/osv/` est sans cookie ; CSP `'self'`, aucun en-tête CORS (AD-19).
- **Confidentialité** : ni jeton, ni contenu de fichier de l'apprenant dans les journaux (`access_log=False` dans `cli`) ; `os.environ` lu par `config` seul ; ne jamais lire `.env`.
- **Front** : il dessine. Score, disponibilité, correspondance et textes `_text` viennent du serveur (AD-2).
- **Erreurs** : `AppError(cause_text, action_text)` ou 409 avec `reason_text`, en français ; jamais de trace Python à l'écran (NFR-7).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
|---|---|
| un `kind` ou une charge (`events/catalog.py`) | `Kind` et `PAYLOADS` ensemble ; ajout seulement, avec valeur par défaut ; `store.js` ; `tests/test_events.py` |
| `RepoState`, `Views`, `element_id` (`contracts/`) | ajout seulement ; `ELEMENT_FORMS` ; `elementTypes` du volet (`panes.js`) ; `tests/test_element_id.py` |
| une intention | `register_intents()` idempotent, appelé dans `create_app` ; `writes` exact (refus en `quiz_altered` et après `restore_failed`) ; `ATTEMPT_INTENTS` (`engine/hints.py`) si c'est un essai |
| une op de setup ou un type d'étape | un module dans `scenarios/ops/` ou `scenarios/steps/`, découvert par `pkgutil` ; dates et identités fixes (AD-3, AD-7) |
| un scénario, un gabarit, un hook, `github.json` ou l'empreinte | `uv run --no-sync python scripts/update_fingerprints.py`, puis justifier chaque empreinte changée |
| la liste blanche du terminal | `read`, `write_options`, `touches_origin` ; textes de refus du même fichier ; `tests/test_terminal_parse.py` |
| une version d'outil ou une dépendance | `pyproject.toml`, `uv.lock`, `tools.toml`, table Stack du spine, `uv.lock` des deux gabarits (`tests/test_stack_versions.py`, `tests/test_exercise.py`) |
| les dépendances d'un gabarit | l'extrait `content/osv/` doit les couvrir (`tests/test_osv.py`) ; `scripts/update_osv.py` sort sur le réseau : jamais en test |
| `Settings` | valeur par défaut, bornes `Field`, variable `WDS_<CHAMP>` ; objet figé |
| un fichier de données versionné | `schema_version`, migration numérotée, version future refusée sans écriture (AD-20) |
| ce que contient un espace | `SNAPSHOT_ENTRIES` (`wsfs`) et `canonical_records` (`engine/fingerprint.py`) : sinon la restauration est partielle |
| `install.ps1` ou `install.sh` | l'autre script ; commande du README identique à l'en-tête ; BOM du `.ps1`, LF du `.sh` |

## 3. Tests exclus de la boucle rapide

- **Aucun marqueur pytest** `slow` ou équivalent : `uv run --no-sync pytest -q` prend tout `tests/`. Les exclusions sont des `skip` selon le poste ; `-ra` (`pyproject.toml`) les liste : les lire avant de conclure « vert ».
- **Vrais outils du gabarit** : `test_vrais_outils_dans_le_terminal` est sauté sans `WDS_EXERCISE_UV=1`, et `test_exercise.py` se replie sur l'interpréteur de l'application. `WDS_EXERCISE_DATA` doit viser un dossier dont le `uv-cache` est préchargé. PowerShell :
  `$env:WDS_EXERCISE_UV='1'; $env:WDS_EXERCISE_DATA='<données>'; uv run --no-sync pytest -q tests/test_exercise.py tests/test_terminal_tools.py`
- **Front** : `*_dom.py`, `test_shell_js.py`, `test_layout_js.py` et `test_diagnostic_js.py` sont sautés sans Node.
- **Selon l'OS** : `test_install_ps1.py` sous Windows seulement, `test_install_sh.py` hors Windows. Un changement d'installeur se vérifie sur les deux.
- **Sans git utilisable** : la fixture `git_path` saute le test, ou échoue si `CI` est posé.
- **CI seulement** : `unshare -n` (Linux) et clone `core.autocrlf=true` (Windows), décrits dans `tests/test_fingerprints.py`. `.github/` est absent de cette copie : ne pas les déclarer passés.

## 4. Concurrence et état partagé

- **`epoch`** : toute opération née hors de la file porte celui de sa création ; il est vérifié à la soumission et à l'exécution. `restoring` et `setup` l'incrémentent.
- **Vérifier puis agir** : une condition testée à la réception est revérifiée dans la file (`base_hash` dans `code_intents.py`). Ouverture d'un espace : sous `open_lock` (`web/catalogue.py`).
- **Veille** : un espace ne se rouvre pas tant que son ancien fil vit (`_stopping`, `engine/manager.py`). Ne pas attendre une file en tenant le verrou du gestionnaire.
- **Interruption** : un corps qui lance un processus appelle `ctx.on_interrupt(handle.terminate)` ; `index.lock` n'est supprimé que si `tree_stopped`.
- **Surveillant** : suspendu pendant `command` et `setup`, arrêté pendant `restoring` (handle Windows sur `repo/`).
- **Abonnés d'`EventLog`** : appelés sous son verrou ; ils ne bloquent pas et ne republient pas.
- **Boucle asyncio** : disque, git et outils passent par `asyncio.to_thread` ; `/osv/` ne prend ni verrou ni file (AD-11).
- **Caches de processus** : `get_settings`, `_load` (liste blanche) et `_LANGUAGES` ne se relisent pas ; `_DECLARED` est invalidé par date et taille. Tout nouveau cache dit quand il expire.
- **Écritures** : fichier temporaire puis `os.replace` ; `run.json` avant les faits ; faits en ajout seulement, passés par `ProgressStore.for_dir`.

## 5. Hygiène des tests

- Ni réseau ni LLM réel : `conftest.py` pose `netguard`, qui ne couvre pas les sous-processus. Un test qui en lance un retire les proxys et reste en loopback.
- `Settings(data_dir=tmp_path / …)` partout : jamais le vrai dossier de données de l'utilisateur.
- État global rendu propre : vider `terminal.AFTER_COMMAND_HOOKS`, appeler `unregister_intent`, passer par `monkeypatch` pour `gitio._LANGUAGES` et `code_intents.OPENER`, fermer `manager` et `instance` en `finally`.
- Attentes bornées par `time.monotonic()` et une condition ou un `Event`, pas un `sleep` fixe. Après un arrêt, vérifier qu'aucun processus de l'arbre ne survit (`wait_dead`).
- Une règle statique nouvelle est aussi testée sur un exemple fautif (`test_architecture.py`). Un comportement du front se teste sous Node avec `tests/js/minidom.mjs`, pas par recherche de texte.
- Le test échoue sans le correctif, et les cas de refus sont couverts. Un `skip` ajouté porte une raison.
- `uv run --no-sync ruff check .` passe ; ni `uv sync` ni `uv add`. Annoncer les commandes lancées et les tests sautés.
