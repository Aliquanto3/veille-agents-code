# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Sources : `ARCHITECTURE-SPINE.md` (AD-n), `epics.md` et `run-autonome.md` sous `_bmad-output/`, code et tests. Une seule story par changement (`CLAUDE.md`).

## 1. Invariants non négociables

- **Couches (AD-1)** : `domain` n'importe que `domain` ; `ports` y ajoute `ports` ; `app` y ajoute `app`. Seuls `web` et `cli` instancient des adaptateurs. Pas de `# noqa: TID251` ni d'exception ajoutée dans `pyproject.toml` pour passer.
- **Écriture des mesures (AD-6)** : seul `app.ingest` appelle les `add_*` et `delete_batch` de `MeasureWriter` ; le SQL d'écriture reste dans `adapters/db/measure_store.py`.
- **Suppression (AD-9)** : `--replace` est le seul cas. Élargir `ALLOWED_DELETIONS` (`tests/test_architecture.py`) est une décision d'architecture, pas une correction de test.
- **Un fichier = un lot = une transaction (AD-9)** : une ligne invalide est refusée avec son motif et les autres passent. Un fichier refusé pour son contenu laisse un lot `failed` sans ligne ; un fichier modifié sans `--replace` est refusé sans rien écrire.
- **Schémas fermés (AD-9)** : modèle Pydantic `strict`, `extra="forbid"`. Seul `calibration-report.json` ignore les clés en plus. Schéma inconnu = fichier refusé.
- **Rien de deviné (AD-8, AD-19)** : champ absent = `NULL`, jamais `""` ni `0` ; `item_key` brute ; hash importé jamais recalculé ; item inconnu = ligne refusée, sauf dans le lot qui crée ses items.
- **Humains (AD-6)** : `label.author` et `annotation.annotator_id` sont un seul espace de pseudonymes. Deux valeurs différentes d'un même auteur sur un item, entre les deux tables, sont refusées ; la base ne le contrôle pas, le code doit le faire.
- **Mesures (AD-7, AD-14, AD-15)** : une fonction pure par indicateur dans `domain.metrics` ; pas de mélange de clés d'instrument ; un écart s'affiche seulement par `delta.html`, avec son bruit ; moins de 3 rejeux = bruit `None`.
- **Migrations (AD-23)** : `evaldojo migrate` est la seule voie, sauvegarde d'abord ; ni `create_all` ni `alembic.command` ailleurs ; une seule tête.
- **Secrets et confidentialité** : ni clé ni prompt dans les journaux. `JsonFormatter` masque les champs `extra` selon leur nom, pas le texte du message ni la trace d'exception. `.env` n'est ni lu ni versionné ; annotateurs en pseudonymes seulement.
- **Réseau** : écoute sur `127.0.0.1` par défaut ; un `GET` n'écrit rien et n'appelle aucun LLM (AD-13, AD-16) ; un import marche sans clé ni LLM.
- **Entrées externes** : identifiants passés par `_check_identifier` avant de former un chemin ; `git` appelé par liste d'arguments, commits filtrés par expression régulière, délai fixé (`git_repo.py`).
- **Dépendances** : épinglées par `==` et verrouillées dans `uv.lock` ; outils du marché interdits (`FORBIDDEN_LOCK_PACKAGES`).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Une table ou colonne (`adapters/db/schema.py`) | Nouvelle migration (valeurs en dur), dataclass de `domain/measure.py`, `MEASURE_TABLES`, `test_measure_schema.py` ; pour `verdict`, AD-21 |
| Une migration | Tête `0002` écrite en dur dans `test_db.py` et `test_cli.py` |
| Les valeurs admises (`HUMAN_VALUES`, `BATCH_KINDS`, `ORIGINS`…) | Le `Literal` jumeau, les `CHECK` du schéma et de la migration |
| `domain/dedup.py` ou une propriété `dedup_key` | Lignes déjà en base ; `\|` admis dans `item_key` seulement ; `existing_label_keys` |
| Une table rattachée à un lot | `_BATCH_ROWS` et son ordre (clés étrangères), `delete_batch`, rattachement des items au lot successeur |
| `MeasureWriter` ou `MeasureReader` (ports) | Implémentations SQL ; le test AD-6 ne repère que les méthodes `add_*` et `delete_batch` |
| `import_batch`, `kind` ou `relative_path` | `decide()`, `complete_commits()` (tout chemin avec `bench_commit` qui n'est ni étiquettes ni rapport compte comme jugement), `batch_to_retry()` (refuse tout lot hors `bench`) |
| Un statut de compte rendu | `_STATUS_LABELS`, `_FAILING` et le code de sortie dans `cli.py` |
| Une commande ou option de `cli.py` | `ensure_database_ready`, `engine.dispose()` en `finally`, `--data` et `--bench-repo` déjà pris par le groupe `import` (`retry_*`), erreurs en français sans trace |
| Les aides de `adapters/ingest/bench.py` (`_read`, `_errors`, `_unencodable`…) | `adapters/ingest/calibration.py`, qui les importe |
| `sha256_canonical` ou `instrument_prompt_hash` | Clés d'instrument déjà stockées : une série serait coupée (AD-7, AD-21) |
| `MIN_REPLAYS`, `FLOAT_TOLERANCE`, bruit | `delta.py`, `web/templating.py`, `delta.html`, `packs/reference-values.toml` |
| Un nom ou texte figé par `run-autonome.md` (« Contrats partagés ») | Ne pas renommer ; `REPLAY_SKIPPED` est testé au caractère près |

## 3. Tests exclus de la boucle rapide

- Aucun marqueur pytest propre au projet : les exclusions sont des `skipif`. `-ra` affiche les sauts ; le compte rendu doit les citer, un test sauté n'est pas un test vert.
- Quatre tests de contrat sur le pilote réel, sautés sans `QUALITY_BENCH_DATA`. À jouer pour les stories d'import (PowerShell) :
  `$env:QUALITY_BENCH_DATA = "<dossier>"; uv run --no-sync pytest -q tests/test_ingest_bench.py tests/test_import_labels.py tests/test_noise.py -k pilot`
- Tests `needs_git`, sautés si `git` est absent : `uv run --no-sync pytest -q tests/test_import_bench.py`.
- Toujours joués, quel que soit le changement : `uv run --no-sync pytest -q tests/test_architecture.py` et `uv run --no-sync ruff check .`.
- Suite complète avant intégration : `uv run --no-sync pytest -q`. La CI trois systèmes est prévue par AD-23, mais ce dépôt n'a pas de `.github/` : ne pas la supposer passée.

## 4. Concurrence et état partagé

- Aucun verrou ni cache applicatif dans `src/` : seules les transactions SQLite et les contraintes protègent les données. Tout état global ajouté doit être justifié.
- `decide()` et `_plan_labels()` lisent avant la transaction d'écriture : deux imports simultanés peuvent décider sur un état périmé. Le filet est `UNIQUE(dedup_key)`, puis `MeasureConflictError` et un lot `failed`.
- Le dépôt n'ouvre ni ne valide de transaction : passer par `session.transaction()` ou `batch_transaction()`. Avec `--replace`, suppression et réécriture restent dans la même ; un échec garde l'ancien lot.
- Seule `IntegrityError` devient `MeasureConflictError`. Une base verrouillée remonte jusqu'à `main()`, qui affiche à tort « pas une base SQLite lisible ».
- Moteurs créés par `create_db_engine` (WAL, clés étrangères actives), jamais par `create_engine` nu. Sauvegarde par l'API SQLite, jamais par copie de fichier : le WAL serait perdu.
- `labels.jsonl` est commun à toutes les campagnes et relu à chaque import : un chemin peut avoir plusieurs lots `committed`, et `--replace` les remplace tous.
- Le journal `evaldojo` est global au processus : `close_logging()` avant de supprimer le dossier (Windows).

## 5. Hygiène des tests

- Ni réseau, ni LLM réel, ni `.env` : utiliser la fixture `data_dir` ou `settings` (`conftest.py`), qui change de dossier courant et pose `EVALDOJO_DATA_DIR`. `uvicorn.run` est remplacé par un double.
- Base neuve sous `tmp_path`, montée par `migrate` ou `upgrade_to_head` ; une base partagée par module (`migrated` de `test_measure_schema.py`) reste en lecture seule.
- Données synthétiques par `tests/bench_fixture.py` et `tests/calibration_fixture.py` ; aucune donnée réelle du banc versionnée.
- Un import se vérifie de bout en bout : code de sortie, compte rendu et lignes en base, y compris l'absence d'écriture après un refus et le second passage sans doublon.
- Une règle d'architecture ajoutée a ses cas refusés et ses cas acceptés, comme dans `test_architecture.py`.
- Valeurs attendues écrites à la main ou figées dans `packs/`, jamais recopiées de la sortie du code ; un test existant n'est pas assoupli sans motif.
- Portabilité : `encoding="utf-8"` explicite, chemins stockés en POSIX, connexions SQLite et moteurs fermés, dates avec fuseau.
