# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Sources : `ARCHITECTURE-SPINE.md` (AD-n, sous `_bmad-output/planning-artifacts/architecture/`), le code et `tests/`. Le spine décrit aussi des modules à venir (`ci`, `hooks`, `content/pipeline.yaml`) : ne pas supposer qu'ils existent.

## 1. Invariants non négociables

- **Périmètre** : une seule story ; ce qui la dépasse est refusé, même utile (`CLAUDE.md`).
- **Dépendances** : `contracts`, `events` et `config` n'importent rien du projet ; personne n'importe `cli`, seul `cli` importe `web` ; seuls `gitio` et `toolrun` appellent `procs`, seul créateur de processus (`tests/static_rules.py`).
- **Un seul écrivain** : toute mutation d'un espace est une `Operation` de sa file, jamais une écriture depuis une route (AD-1, `engine/operations.py`).
- **Ordre fixe** : sortie → projection → verdict → explication. Une opération n'émet aucun `SEQUENCE_KINDS` ; seule la file publie `step_explanation`.
- **Le front dessine, le serveur calcule** : ni score, ni disponibilité, ni correspondance, ni texte d'annonce côté JS ; textes serveur en `*_text` (AD-2).
- **Propriétaires** : `github.json` → `github_sim` ; `progress.json` → `progress` ; `run.json` et `snapshots/` → `engine` ; fichiers du bac à sable → `wsfs` (ou git).
- **Confinement** : tout chemin venu de l'apprenant passe par `wsfs.confine` ou `_entry` (`..`, `.git`, liens, jonctions, noms réservés Windows). Pas de shell ; commandes et options limitées à `content/terminal-allowlist.yaml` (AD-4).
- **Hors ligne** : aucun import réseau dans `src/` hors `llmrun` (`web` et `cli` : `socket` seulement), aucune URL externe dans `static/`. Le code d'exercice ne part que sur `run_exercise_code` confirmé, jamais depuis un scénario (AD-13).
- **Surface HTTP** : toute route exige `Host` valide et cookie, `Origin` sur les méthodes d'écriture ; seule exception de cookie, `POST /osv/`. Pas de CORS, CSP conservée (AD-19, `web/app.py`).
- **Confidentialité** : ni contenu de fichier de l'apprenant ni jeton dans les journaux (AD-20) ; `llmrun` ne transmet que `PASSED_VARIABLES` et le proxy. `.env` n'est jamais lu.
- **Erreurs** : `AppError` (cause et action en français) ou 409 avec `reason_text` ; jamais de trace Python montrée. Interface en français, vouvoiement ; identifiants et clés en anglais.
- **Déterminisme** : git passe par `gitio` (environnement hermétique), setup à dates et identités fixes, LF partout ; la sortie git en français n'est jamais analysée (AD-3).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
|---|---|
| un `kind` ou un `payload` (`events/catalog.py`) | `Kind` **et** `PAYLOADS`, ajout seulement avec valeur par défaut, `applyEvent` de `store.js`, `test_events.py` |
| une vue projetée (`contracts/`, `projections/`) | `projection` et `elementTypes` dans `views.js` : un type non déclaré fait écarter la vue entière par `acceptViews` |
| une intention | modèle, `register_intent` sans doublon, appel dans `create_app`, `writes` et `state` corrects, refus en 409 ou 422 |
| `run.json` | clés conservées (`{**run, …}`), rejeu des faits (`StepRunner.replay`), remise à zéro après rétablissement (`_verify`), anciens fichiers lisibles |
| un fait de progression | `Fact.identity`, `derive`, rejeu au démarrage ; le premier passage n'est jamais remplacé |
| une op ou un type d'étape | un module par type dans `scenarios/ops/` ou `steps/` (découverte automatique), aucun cas particulier dans le moteur |
| un scénario, un gabarit, une op de setup, `github.json` ou le calcul d'empreinte | `uv run --no-sync python scripts/update_fingerprints.py`, puis justifier chaque empreinte modifiée |
| un gabarit `content/exercise/` | l'autre parcours (fichiers communs identiques à l'octet), `uv.lock`, extrait OSV (`test_exercise.py`, `test_osv.py`) |
| une version d'outil ou de dépendance | table Stack du spine, `pyproject.toml`, `uv.lock`, `tools.toml`, gabarits (`test_stack_versions.py`) |
| `tools.toml` | diagnostic, `toolrun`, `install.ps1` et `install.sh`, qui le lisent tous |
| la liste blanche du terminal | drapeau `read` (admis pendant un quiz), `touches_origin` (recalcul des PR), texte de refus tiré du même fichier |
| un réglage | champ de `Settings` avec défaut, lu par `config` seul (`WDS_*`) |
| les refs de `origin` | `github_sim.refresh` : après commande (`AFTER_COMMAND_HOOKS`) et après changement externe |

## 3. Tests exclus de la boucle rapide

- **Aucun marqueur pytest de sélection** (`slow`, `e2e`…) n'est défini et `addopts` vaut `-ra` : rien n'est désélectionné. `-m "not slow"` n'écarterait rien. Le risque est le test **sauté** : lire les raisons en fin de sortie.
- Boucle ciblée : `uv run --no-sync pytest -q <chemins>` ; suite complète avant fusion : `uv run --no-sync pytest -q` ; style : `uv run --no-sync ruff check .`.
- **Node absent** : `test_*_dom.py`, `test_*_js.py` sautés. Un changement de `static/js` n'est alors pas prouvé : `uv run --no-sync pytest -q tests/test_shell_js.py tests/test_layout_js.py tests/test_diagnostic_js.py tests/test_workspace_dom.py tests/test_repo_dom.py tests/test_terminal_dom.py tests/test_quiz_dom.py tests/test_scenario_panel_dom.py tests/test_chain_band_dom.py tests/test_network_run_dom.py`.
- **Selon le système** : `test_install_ps1.py` (Windows PowerShell), `test_install_sh.py` (`sh` POSIX), jonctions et verrous de fichier (Windows), liens symboliques (selon les droits). Dire ce qui n'a pas tourné.
- **Gabarits en environnement verrouillé** : seulement avec `WDS_EXERCISE_UV=1` et `WDS_EXERCISE_DATA=<données au cache uv préchargé>`, puis `uv run --no-sync pytest -q tests/test_exercise.py`. Sinon le chemin `httpx` n'est pas couvert.
- `CI=1` transforme en échec l'absence de git ou de Node. Aucun workflow `.github/` n'est présent dans ce dépôt : ne pas invoquer une CI verte sans preuve.

## 4. Concurrence et état partagé

- **Contrôle puis action** : une garde vérifiée à `submit` doit l'être aussi à l'exécution (`_write_refusal`, `_check_epoch`, `precheck`) ; deux requêtes peuvent être acceptées avant la première exécution.
- **`epoch`** : toute opération née hors de la file (surveillant, job) porte l'`epoch` de sa création ; `setup` et `restoring` l'incrémentent.
- **`writes=False`** contourne les refus `quiz_altered` et `restore_failed` : à justifier pour chaque opération qui l'emploie.
- **Mise en veille** : pas de réouverture tant que l'ancien fil vit (`_stopping`) ; une opération longue déclare `ctx.on_interrupt`.
- **Verrous** : pas d'attente d'une file sous le verrou de `WorkspaceManager` ; un abonné d'`EventLog` est appelé sous verrou, donc ne bloque pas et ne republie pas.
- **Boucle asyncio** : disque, sondes et processus dans une route passent par `asyncio.to_thread`. `/osv/` ne prend ni verrou ni file (AD-11).
- **Écritures** : temporaire puis renommage (`wsfs.write_json`, `write_json_atomic`) ; `progress.json` par `ProgressStore.for_dir` et son verrou unique ; `run.json` **avant** les faits.
- **Caches** : `get_settings` et la liste blanche vivent tout le processus ; `StepRunner._cache` est invalidé par date et taille, partagé entre les files sans verrou. Tout nouveau cache dit quand il expire.
- **Windows** : un fichier ouvert bloque le renommage ; surveillant arrêté pendant `restoring`, essais espacés conservés.

## 5. Hygiène des tests

- Ni réseau ni LLM réel : la garde de `conftest.py` ne couvre que le processus pytest, **pas les sous-processus** ; vérifier leur environnement et leurs cibles.
- Données sous `tmp_path` avec `Settings(data_dir=tmp_path)`, jamais le vrai dossier utilisateur ; vrai git par la fixture `git_path`.
- État global rétabli : `INTENTS` (`unregister_intent`), `AFTER_COMMAND_HOOKS`, variables d'environnement (`monkeypatch`), instances et moteurs fermés.
- Attendre un événement ou une condition bornée, pas un `sleep` fixe ; les seuils de durée (`test_graph_layout.py`, `test_projections.py`) sont sensibles à la charge.
- Un correctif vient avec un test qui échoue sans lui ; un contrôle statique prouve aussi qu'il détecte une violation synthétique (modèle : `test_architecture.py`).
- Tester le comportement (DOM sous Node, état git réel), pas la présence d'un texte dans la source ; couvrir refus, reprise après arrêt et soumissions concurrentes.
- Ne pas affaiblir une règle de `static_rules.py`, une empreinte ou une assertion pour faire passer un changement.
