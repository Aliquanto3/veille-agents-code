# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Références : `AD-n` = `_bmad-output/planning-artifacts/architecture/architecture-wavedevsecops-2026-10-18/ARCHITECTURE-SPINE.md` (le « spine »). Un écart au spine se justifie dans la spec de la story (`_bmad-output/implementation-artifacts/`). Ce qui dépasse la story est retiré (`CLAUDE.md`).

## 1. Invariants non négociables

- **Dépendances (AD-1)** : `contracts`, `events` et `config` n'importent rien du projet ; personne n'importe `cli`, seul `cli` importe `web` ; seul `procs` crée des processus, appelé par `gitio` et `toolrun` seulement. Contrôle : `tests/test_architecture.py`. Un changement qui assouplit `tests/static_rules.py` pour passer est un constat.
- **Un seul écrivain par espace (AD-1)** : toute mutation passe par `WorkspaceEngine.submit`. Une route ou un fil qui écrit directement dans un espace est refusé.
- **Ordre fixe** : sortie → projection → verdict → explication. Une opération n'émet jamais un `SEQUENCE_KINDS` ; seul `engine/operations.py` publie `step_explanation`.
- **Le front dessine, le serveur calcule (AD-2)** : ni score, ni disponibilité, ni état git déduit d'une sortie côté JS. Les textes métier viennent du serveur (champs `_text`) ; seuls les libellés statiques vivent dans le front.
- **Fichiers du bac à sable** : lecture et écriture par `wsfs` (`confine`, LF, hors `.git/`). `github.json` n'est écrit que par `github_sim`, `run.json` et `snapshots/` par `engine`, `progress.json` par `progress`.
- **Terminal (AD-4)** : pas de shell ; sous-commandes et options uniquement par `content/terminal-allowlist.yaml`. Toute option ajoutée est examinée : sortie de l'espace, exécution de programme, URL, saisie interactive.
- **git (AD-3)** : environnement hermétique posé par `gitio` seul. La sortie en contexte apprenant n'est jamais analysée pour en tirer un état.
- **Hors ligne (AD-13)** : aucun import réseau dans `src/` hors `llmrun` (`web` et `cli` : `socket` pour l'écoute) ; aucune URL externe dans `static/` ; aucun CDN, aucune télémétrie.
- **Surface HTTP (AD-19)** : écoute sur `127.0.0.1` ; `Host` contrôlé, cookie exigé partout sauf `/osv/`, `Origin` exigé sur les méthodes non sûres ; aucun CORS ; la CSP de `web/app.py` n'est pas relâchée (ni script ni style en ligne).
- **Confidentialité** : jamais de contenu de fichier de l'apprenant dans `app.log` (AD-20) ; `.env` n'est jamais lu ; l'environnement n'est lu que par `config.py`.
- **Erreurs** : `AppError` (cause et action) ou refus avec `reason_text`, en français ; jamais de trace Python à l'écran. Un contenu YAML invalide donne une erreur claire, pas un `KeyError` dans une route.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
|---|---|
| un `kind` ou un `payload` (`events/catalog.py`) | `PAYLOADS`, ajout seulement avec valeur par défaut, `applyEvent` dans `store.js`, `test_events.py` |
| `engine.snapshot()` ou `state_projected` | les deux chemins du front : `applySnapshot` (rechargement, resynchronisation) et `applyEvent` (flux) |
| un `element_id` ou une vue projetée | `ELEMENT_FORMS` (`contracts`), `elementTypes` du volet : `acceptViews` écarte toute la vue si un type n'est pas déclaré |
| un volet | `registerPane` dans `views.js` ; `workspace.js`, `layout.js` et `store.js` ne nomment aucune vue (`test_workspace_ui.py`) |
| `workspace.js` ou la grille CSS | F6 (`data-zone`), Échap, focus itinérant, menu Volets, mode une vue sous 1280 px, bandeau de la chaîne, `destroy()` qui retire ce que le montage a ajouté |
| une couleur, une taille, un espacement | `DESIGN.md` et `tokens.css` (clair, sombre système, sombre forcé), `CONTRAST_PAIRS` dans `test_shell_ui.py`, texte ≥ 12 px, pas d'`opacity` |
| une route ou une page | `Surface` et jalon dans `web/shell.py`, cookie et `Origin`, refus 404/409/422 en français, E/S bloquantes par `asyncio.to_thread` |
| une intention | `register_intent`, `writes` exact (refus en `quiz_altered`), état et `epoch` de l'`Operation` |
| `content/scenarios/`, une op de setup ou un gabarit | `content/fingerprints.json` par `uv run --no-sync python scripts/update_fingerprints.py` ; une empreinte qui change sans raison énoncée est un constat |
| `scenarios/model.py`, `ops/`, `steps/` | registres découverts à l'import, scénarios existants toujours valides, lint de `test_steps.py` et `test_scenarios.py` |
| une version de dépendance ou d'outil | table Stack du spine, `pyproject.toml`, `uv.lock`, `tools.toml`, les deux `content/exercise/*/pyproject.toml` et `uv.lock`, couverture de `content/osv/` |
| `content/exercise/` | fichiers communs identiques à l'octet entre `llm` et `no_ai` (`test_exercise.py`) |
| `install.ps1` ou `install.sh` | l'autre installeur, la commande du README (testée à l'identique), BOM UTF-8 du `.ps1`, sh POSIX en LF |
| un fichier de données persistant | `schema_version`, migration en ajout, version future refusée sans écriture, `SNAPSHOT_ENTRIES` et empreinte (AD-6) |

## 3. Tests exclus de la boucle rapide

- **Aucun marqueur pytest n'est défini** : `pyproject.toml` ne pose que `testpaths` et `-ra`. L'exclusion vient de sauts conditionnels : lire les lignes `SKIPPED` et dire dans la revue ce qui n'a pas tourné.
- Suite complète : `uv run --no-sync pytest -q`. Style : `uv run --no-sync ruff check .`
- **Front, sauté sans Node** : `uv run --no-sync pytest -q tests/test_shell_js.py tests/test_layout_js.py tests/test_diagnostic_js.py tests/test_workspace_dom.py tests/test_terminal_dom.py tests/test_scenario_panel_dom.py tests/test_chain_band_dom.py`
- **Installeurs, sautés selon le poste** (PowerShell, sh POSIX) : `uv run --no-sync pytest -q tests/test_install_ps1.py tests/test_install_sh.py`
- **Vrai git, sauté s'il est absent** (fixture `git_path`), dont : `uv run --no-sync pytest -q tests/test_fingerprints.py tests/test_setup.py tests/test_snapshots.py tests/test_terminal.py`
- **Gabarits dans leur environnement verrouillé** : seulement avec `WDS_EXERCISE_UV=1` et `WDS_EXERCISE_DATA=<dossier au cache uv préchargé>`, puis `uv run --no-sync pytest -q tests/test_exercise.py`. Sans ces variables, le chemin `httpx` n'est pas exercé.
- Avec `CI` posée, l'absence de git ou de Node devient un échec. Le workflow de CI n'est pas dans cette copie : `unshare -n`, `autocrlf=true` et les trois systèmes ne sont pas vérifiables ici.

## 4. Concurrence et état partagé

- **File** : `epoch` vérifié à l'entrée et à l'exécution ; toute opération née hors de la file porte celui de sa création. Une opération longue déclare `on_interrupt`, sinon ni Ctrl+C ni la veille ne l'arrêtent.
- **Réouverture** : un espace ne se rouvre pas tant que l'ancien fil vit (`_stopping`). Ne pas attendre une file en tenant le verrou de `WorkspaceManager` : `_sleep_all` s'appelle après l'avoir relâché.
- **Ouverture** : vérifier puis créer reste sous `open_lock` (`web/catalogue.py`) ; un double clic ne lance qu'un `setup`.
- **Journal** : les abonnés d'`EventLog` sont appelés sous son verrou ; ils ne bloquent pas et ne rappellent pas le journal. Depuis un fil, on rejoint la boucle par `call_soon_threadsafe`.
- **Surveillant** : suspendu pendant `command` et `setup`, arrêté pendant `restoring` (son handle bloque le renommage sous Windows).
- **`/osv/`** : ni verrou ni file, corps borné pendant la lecture ; pip-audit l'appelle pendant qu'une opération tourne.
- **Caches de processus** : `get_settings`, `_load` (liste blanche), `_LANGUAGES` (gitio), extrait OSV chargé par `create_app`. Un nouveau cache précise sa clé et ce qui l'invalide ; un état qui change en cours de lancement (outil installé, fichier modifié) ne se fige pas.
- **Écritures** : temporaire puis renommage, par `wsfs.write_json` dans un espace. `run.json` se relit avant fusion (`{**data, …}`) pour ne perdre aucune clé. `progress.write_json_atomic` utilise un `.tmp` de nom fixe, sans verrou : un nouvel écrivain ajoute le verrou unique exigé par AD-14.

## 5. Hygiène des tests

- Aucun réseau ni LLM réel : la garde de `conftest.py` ne couvre que le processus pytest ; un sous-processus de test doit être hors ligne par construction.
- Données sous `tmp_path` par `Settings(data_dir=…)`. `Settings()` nu ne sert qu'à lire le contenu du dépôt : il désigne le vrai dossier de l'utilisateur.
- Tout ce qui est ouvert est fermé (`Instance.stop()`, `manager.close()`) et toute intention de test est retirée (`unregister_intent`), même en cas d'échec.
- Synchronisation par `Event` ou attente bornée, pas par `sleep` seul ; les seuils de durée restent larges (la charge du poste a déjà fait échouer un test de performance).
- Un contrôle statique a son exemple fautif, qui prouve qu'il sait détecter. Un test doit échouer sans le changement : se méfier d'une valeur comparée à elle-même ou d'un ensemble vide.
- Un comportement JS se teste exécuté sous Node (`tests/js/minidom.mjs`), pas par recherche de texte. Cette doublure ne calcule pas de rendu : hauteurs, débordement et lecteur d'écran sont à signaler comme non vérifiés.
- Chaque critère d'acceptation a son test, chemins d'erreur compris : contenu malformé, outil absent, espace fermé, rechargement en cours d'opération.
