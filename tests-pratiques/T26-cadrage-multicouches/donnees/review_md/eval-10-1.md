# REVIEW.md : à vérifier sur tout changement

Références « AD-n » : `_bmad-output/planning-artifacts/architecture/architecture-EvalDojo-2026-12-20/ARCHITECTURE-SPINE.md`. Le socle décrit aussi du code pas encore écrit (passerelle LLM, `runner`, `config/`, `content/`) : n'exiger ces règles que si le changement y touche.

## 1. Invariants non négociables

- **Couches (AD-1)** : `domain` n'importe que `domain` ; `ports` ajoute `ports` ; `app` ajoute `app`. Seuls `web` et `cli` instancient des adaptateurs. Contrôle : ruff `TID251` et `tests/test_architecture.py`.
- **Écriture des mesures (AD-6)** : seul `app.ingest` appelle les écritures de `MeasureWriter`, et le SQL reste dans `adapters/db/measure_store.py`. Le test ne repère que les méthodes `add_*` et `delete_batch` : une écriture nommée autrement lui échappe.
- **Suppression (AD-9)** : `--replace` est le seul cas, par `batch_transaction` → `delete_batch`. Tout ajout à `ALLOWED_DELETIONS` doit être justifié.
- **Import fermé (AD-9)** : schéma inconnu = fichier ou lot refusé, ligne invalide = refusée avec motif, jamais en silence. Modèles Pydantic stricts, `extra="forbid"` (sauf le rapport de calibration, `extra="ignore"`).
- **Champ absent (AD-8)** : `None`/`NULL`, jamais `""`, `0` ni une valeur devinée ; affiché par `absent.html`.
- **Identité (AD-19)** : `item_key` et pseudonymes gardés tels quels. Jointure sur `(dataset_id, item_key)`, jamais sur `rubric_version` (AD-21).
- **Instrument (AD-7, AD-21)** : une série ne mélange pas deux clés `(model_id, instrument_prompt_hash, rubric_version)`. Les calculs lisent `replay_index = 0`, sauf le bruit de test-retest. Les hashes importés sont opaques, jamais recalculés.
- **Métriques (AD-14, AD-15)** : une seule fonction par indicateur, dans `domain.metrics`. `invalid` est exclu des dénominateurs et compté à part. Un écart s'affiche par `delta.html`, avec son bruit.
- **Migrations (AD-23)** : `evaldojo migrate` est la seule voie, après sauvegarde ; une seule tête Alembic ; pas de `create_all`.
- **Identifiants et dates** : `new_id()` (uuid7) ; dates avec fuseau, stockées en UTC par `UtcDateTime`.
- **Confidentialité** : ni clé, ni prompt, ni identité réelle d'annotateur dans les journaux, les tests ou les fixtures. `JsonFormatter` masque les champs `extra` d'après leur **nom** ; le message et la trace d'exception ne sont pas masqués.
- **Sécurité** : écoute sur `127.0.0.1` par défaut, `.env` ignoré par git et jamais lu, autoescape Jinja actif, un `GET` n'écrit rien. Un identifiant qui sert à bâtir un chemin passe par un contrôle du type `_check_identifier` ; un sous-processus reçoit une liste d'arguments et un délai (`git_repo.py`).
- **Dépendances** : épinglées par `==`, cohérentes avec `uv.lock`, sans outil de `FORBIDDEN_LOCK_PACKAGES`.
- **Périmètre** : une seule story ; ce qui la dépasse n'est pas implémenté (`CLAUDE.md`).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Une colonne ou une table (`adapters/db/schema.py`) | Nouvelle migration ; dataclass de `domain/measure.py` (`_row` écrit un champ par colonne) ; AD-21 et `AD21_VERDICT_COLUMNS` pour `verdict` ; `MEASURE_TABLES` (schéma et test) |
| Une migration | Révision `"0002"` en dur dans `tests/test_db.py` et `tests/test_cli.py` ; `CHECK` et défauts identiques au schéma (`tests/test_measure_schema.py`) |
| Une table portant `import_batch_id` | `_BATCH_ROWS` et son ordre (clés étrangères), sinon `--replace` échoue ou laisse des lignes |
| Une valeur admise (`ORIGINS`, `ROLES`, `BATCH_KINDS`…) | Le `Literal` et le tuple de `domain/measure.py`, le `CHECK` en base, donc une migration |
| `dedup_key` ou un champ qui y entre | Lignes déjà en base, réimport, doublons dans un même fichier, valeurs figées de `tests/test_dedup.py` |
| `canonical_json`, `sha256_canonical`, `instrument_prompt_hash` | Clés d'instrument déjà stockées : un changement coupe les séries |
| Les ports `MeasureWriter` ou `MeasureReader` | L'implémentation SQL, les appelants d'`app/ingest`, la règle de nommage `add_*` |
| Un chemin ou un type de lot du banc | `complete_commits` : tout chemin autre qu'étiquettes ou rapport compte comme jugement, et un chemin sans lot `committed` rend le commit incomplet ; aiguillage de `cmd_import_retry` |
| `decide_among`, `batch_transaction` | Les trois imports : jugements, calibration (étiquettes relues même à sha256 égal), annotations |
| Un statut ou un message d'import | `_STATUS_LABELS`, `_FAILING` et code de sortie dans `cli.py` ; textes exacts vérifiés par les tests |
| `Noise`, `Delta`, `MIN_REPLAYS` | `web/templating.py`, `delta.html`, `packs/reference-values.toml`, `tests/test_noise.py`, `tests/test_delta.py` |
| `Settings` | Préfixe `EVALDOJO_`, tout sous `EVALDOJO_DATA_DIR`, aucun chemin absolu ni propre à Windows |

## 3. Tests exclus de la boucle rapide

- Aucun marqueur `slow` ou `integration` : l'exclusion vient de `skipif`, et `-ra` affiche les motifs. Un test sauté n'est pas un test passé : le dire dans la revue.
- **Pilote réel** (4 tests), sauté sans `QUALITY_BENCH_DATA`, racine qui contient `campaigns/pilot-20261017`. À jouer si l'import, les rejeux ou le bruit changent (PowerShell) :
  `$env:QUALITY_BENCH_DATA = "<racine>"; uv run --no-sync pytest -q tests/test_ingest_bench.py tests/test_import_labels.py tests/test_noise.py -k pilot`
- **Git** (`needs_git`), sauté si `git` est absent : `uv run --no-sync pytest -q tests/test_import_bench.py -k "git_ancestry or bench_repo"`
- **Avant intégration** : `uv run --no-sync ruff check .` puis `uv run --no-sync pytest -q`. Le socle prévoit une CI sur trois OS, mais aucun workflow n'est versionné ici : ne pas la supposer verte.

## 4. Concurrence et état partagé

- Ni verrou applicatif ni cache dans `src/`. La protection repose sur SQLite (WAL, `foreign_keys=ON` posés par `create_db_engine`) : pas de moteur créé autrement.
- Un lot = une transaction (`SqlMeasureSession.transaction`). Lot, suppressions et lignes passent ensemble par `batch_transaction` ; le dépôt ne valide rien lui-même. Un échec annule tout, puis un lot `failed` est écrit à part.
- `decide` et les plans (`_plan`, `_plan_labels`) lisent **avant** la transaction d'écriture. Deux imports simultanés ne sont arrêtés que par `dedup_key UNIQUE` et par le `rowcount` de `delete_batch` ; `import_batch` et `calibration_report` n'ont pas d'unicité métier.
- `IntegrityError` devient `MeasureConflictError`. Une base verrouillée (`OperationalError`) remonte à `cli.main`, qui l'annonce à tort comme « pas une base SQLite lisible ».
- `add_datasets`, `add_items` et `add_annotators` gardent la ligne existante : ne pas compter sur eux pour mettre à jour.
- Sauvegarde par l'API SQLite, jamais par copie de fichier (le WAL serait perdu). Le journal `evaldojo` est global au processus : `configure_logging` et `close_logging` vont par paire.

## 5. Hygiène des tests

- Aucun réseau ni LLM réel. Données synthétiques par `tests/bench_fixture.py` et `tests/calibration_fixture.py`, sans extrait des données réelles du banc.
- Base et fichiers sous `tmp_path`. Tout test qui construit `Settings` passe par `data_dir` ou `settings` (`conftest.py`), qui changent de dossier pour ne lire aucun `.env`.
- Fermer ce qu'on ouvre (`engine.dispose()`, `closing(...)`, `close_logging()`) : Windows bloque la suppression d'un fichier ouvert. Préciser `encoding="utf-8"`.
- Schéma testé sur une base montée par `upgrade_to_head`. Une règle d'architecture modifiée garde ses cas refusés **et** ses cas acceptés.
- Pour un import, vérifier le contenu de la base, le compte rendu et le code de sortie, y compris au second passage, avec `--replace` et sur un lot refusé.
- Une valeur de `packs/` ou un texte de contrat ne change pas pour faire passer un test : exiger la source. `Fraction` comparée exactement, `float` avec tolérance.
- Une fonction de production nommée `test_*` porte `__test__ = False` (voir `noise.py`).
