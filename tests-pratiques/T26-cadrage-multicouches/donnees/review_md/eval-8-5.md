# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Référence : `_bmad-output/planning-artifacts/architecture/architecture-EvalDojo-2026-12-20/ARCHITECTURE-SPINE.md` (AD-n). Le socle décrit aussi du code à venir (passerelle LLM, `runner`, `config/`, `content/`) : ces règles valent dès que le changement y touche.

## 1. Invariants non négociables

- **Couches (AD-1)** : `domain` n'importe que `domain` ; `ports` ajoute `ports` ; `app` ajoute `app`. Seuls `web` et `cli` instancient des adaptateurs. Un `noqa: TID251` ou une exception ajoutée à `tests/test_architecture.py` est un constat.
- **Écriture des mesures (AD-6)** : seul `evaldojo.app.ingest` appelle les méthodes `add_*` de `MeasureWriter`. Le test ne reconnaît que ce préfixe : une méthode d'écriture nommée autrement (suppression, mise à jour) lui échappe, étendre la règle.
- **Absent = `NULL` (AD-8)** : jamais `""`, `0` ni valeur déduite d'un autre champ ou fichier ; à l'écran, `absent.html`.
- **Import à schéma fermé (AD-9)** : modèles Pydantic `strict`, `extra="forbid"` ; schéma inconnu = lot refusé ; ligne invalide = refusée avec motif, les autres passent. Seule tolérance prévue : les clés en plus du rapport de calibration. `--replace` est le seul cas de suppression de lignes.
- **Identité et hash (AD-5, AD-19, AD-21)** : `item_key` reste brute ; hashes importés opaques, jamais recalculés ; `config_hash` hors de `instrument_prompt_hash`. Une seule fonction par calcul : `sha256_canonical`, `dedup_key`.
- **Métriques (AD-7, AD-14, AD-15)** : une série ne mélange pas deux clés d'instrument ; calculs sur `replay_index = 0`, sauf le bruit ; un écart passe par `delta_with_noise` et `delta.html`, « non interprétable » sous le bruit ou sans bruit mesuré.
- **Migrations (AD-23)** : `evaldojo migrate` est la seule voie, avec sauvegarde préalable ; `serve` et `import bench` refusent une base hors tête.
- **LLM (AD-2, AD-13)** : tout appel passe par la passerelle ; aucun appel ni écriture d'état sur un `GET`.
- **Confidentialité** : ni clé ni prompt dans les journaux. `JsonFormatter` ne masque que les champs `extra` au nom évocateur, pas le message ni l'exception. Annotateurs en pseudonymes ; `.env`, `/data/` et données du banc jamais commités ; écoute sur `127.0.0.1` par défaut.
- **Dépendances** : épinglées par `==`, égales à `uv.lock`, sans outil interdit par AD-1.
- **Périmètre** : une seule story (`CLAUDE.md`) ; `run-autonome.md` et `sprint-status.yaml` jamais dans une PR de story.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Une table ou une colonne | nouvelle migration (valeurs en dur, `0001` et `0002` inchangées), `adapters/db/schema.py`, `domain/measure.py` (un champ par colonne, repris par `_row`), `tests/test_measure_schema.py` ; pour `verdict`, AD-21 |
| La tête Alembic | révision `0002` en dur dans `tests/test_db.py` et `tests/test_cli.py` ; une seule tête |
| Une valeur admise (`ORIGINS`, `BATCH_STATUSES`…) | le `Literal` et le tuple de `domain/measure.py`, le `CHECK` en base, donc une migration |
| `MeasureWriter` ou `BenchSource` (ports) | l'implémentation SQL ou `BenchDirectory`, et la règle AD-6 du test d'architecture |
| Une suppression ou un remplacement de lignes | clés étrangères actives, sans cascade : ordre des `DELETE` ; `item.import_batch_id` désigne le lot qui a créé l'item, que d'autres lots peuvent partager |
| `add_datasets`, `add_items`, `add_annotators` | les deux premiers ignorent l'existant ; `add_annotators` échoue sur un pseudonyme déjà connu |
| `dedup_key`, `canonical_json`, `instrument_prompt_hash`, `folder_sha256` | valeurs déjà en base : tout changement casse doublons, séries ou comparaison de fichiers |
| Un analyseur du banc | registres `MANIFEST_MODELS` et `JUDGMENT_LINE_MODELS`, table d'AD-21, `tests/bench_fixture.py`, tests pilote (rubrique 3) |
| Les rejeux (`replay_rank`, ordre des dossiers) | `-replay-start` et `-replay-end` ne sont pas des rejeux ; texte exact de `REPLAY_SKIPPED` ; `_passes` de `tests/test_noise.py` |
| `FolderReport` ou un statut | `_STATUS_LABELS`, l'affichage et le code de sortie dans `cli.py` |
| `cli.py` | `_add_import_commands`, test d'aide, message français sur stderr et code 1, jamais de trace brute |
| `domain/metrics` | `packs/reference-values.toml`, `web/templating.py` (`FLOAT_TOLERANCE`, `MIN_REPLAYS`), `delta.html` |
| `Settings` | préfixe `EVALDOJO_`, chemins sous `data_dir`, `tests/test_settings.py` |

## 3. Tests exclus de la boucle rapide

- Aucun marqueur pytest n'est déclaré : l'exclusion se fait par `skipif`, et `-ra` affiche les motifs. Un test sauté n'est pas un test vert : le signaler.
- **Pilote réel**, sauté sans `QUALITY_BENCH_DATA` (campagne `pilot-20261017`, commit `213ff2b`). À jouer si l'import, les rejeux ou le bruit changent, la variable étant posée : `uv run --no-sync pytest -q tests/test_ingest_bench.py tests/test_noise.py -k pilot`
- **Git réel**, sauté si `git` est absent : `uv run --no-sync pytest -q tests/test_import_bench.py -k "ancestry or bench_repo"`
- Toujours, même hors du périmètre ciblé : `uv run --no-sync pytest -q tests/test_architecture.py` et `uv run --no-sync ruff check .`
- Suite complète avant intégration : `uv run --no-sync pytest -q`. Le plan la confie à une CI sur trois OS, mais aucun workflow n'est présent sous `.github/` : demander une preuve d'exécution.

## 4. Concurrence et état partagé

- **Transactions** : un lot = une transaction (`SqlMeasureSession.transaction`) ; le dépôt n'en ouvre ni n'en valide. Un lot `failed` s'écrit dans une seconde transaction, après annulation de la première, sans aucune ligne de mesure.
- **Lire puis écrire** : le moteur n'émet pas de `BEGIN IMMEDIATE`. Un contrôle préalable (« déjà importé ? ») ne protège pas de deux commandes simultanées : il faut une contrainte en base ou un verrou. AD-4 l'exige pour le plafond LLM.
- **Erreurs de base** : seule `IntegrityError` devient `MeasureConflictError`. Une base verrouillée remonte jusqu'à `cli.main`, qui annonce à tort un fichier SQLite illisible.
- **SQLite** : passer par `create_db_engine` (WAL et clés étrangères, réglées à chaque connexion), puis `engine.dispose()` en `finally`. Sauvegarde par l'API SQLite, jamais par copie de fichier ; elle n'écrase pas une copie existante.
- **Journal** : le logger `evaldojo` est global au processus ; `close_logging()` libère le fichier, sans quoi Windows refuse de supprimer le dossier.
- **Caches** : aucun aujourd'hui ; un cache ajouté doit dire quand il est invalidé (`/health` relit la révision à chaque appel).

## 5. Hygiène des tests

- Ni réseau, ni LLM réel, ni port ouvert : `FakeUvicorn` et `TestClient`. Tout test qui construit `Settings()` ou appelle une commande de `cli.main` passe par `data_dir`, qui change le dossier courant pour ne lire aucun `.env`.
- Base temporaire montée par `upgrade_to_head` ou `migrate`, jamais `create_all`. La base `migrated` de `test_measure_schema.py` est partagée par le module : lecture seule.
- Données du banc synthétiques, via `tests/bench_fixture.py` ; aucun extrait réel commité.
- Un refus d'import se teste sur le motif, le statut du lot, l'absence de lignes écrites et la poursuite des autres dossiers.
- Une règle d'architecture ajoutée a ses cas refusés et ses cas admis, comme les tests paramétrés existants.
- Valeurs attendues écrites à la main ou figées dans `packs/`, pas recalculées par la fonction testée ; `Fraction` exacte plutôt que flottant quand c'est possible.
- Portabilité : `encoding="utf-8"` explicite, chemins stockés en POSIX, fins de ligne CRLF et LF, `ORDER BY` ou tri avant de comparer des lignes.
- Un test existant modifié ou supprimé doit l'être parce que le contrat change, et la story doit le dire.
