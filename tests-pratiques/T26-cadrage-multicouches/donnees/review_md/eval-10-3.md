# REVIEW.md : à vérifier sur tout changement

Sources : `SOCLE` = `_bmad-output/planning-artifacts/architecture/architecture-EvalDojo-2026-12-20/ARCHITECTURE-SPINE.md` (AD-n) ; critères des stories = `_bmad-output/planning-artifacts/epics.md`. « À venir » = règle du socle dont le code n'existe pas encore : l'appliquer dès qu'un changement l'introduit.

## 1. Invariants non négociables

- **Périmètre** : une seule story. Tout ce qui la dépasse est refusé (`CLAUDE.md`). `run-autonome.md` et `sprint-status.yaml` ne vont jamais dans une PR de story.
- **Couches (AD-1)** : `domain` n'importe que `domain` ; `ports` y ajoute `ports` ; `app` y ajoute `app`. Seuls `web` et `cli` instancient des adaptateurs. Un `noqa: TID251` ou une exception ajoutée dans `pyproject.toml` est un signal d'alerte.
- **Écriture des mesures (AD-6)** : seul `app.ingest` appelle les méthodes `add_*` de `MeasureWriter`. Hors de `adapters/db`, personne n'importe `schema`.
- **Champ absent (AD-8)** : `None`/`NULL`, jamais `""`, `0` ni une valeur déduite. À l'écran : « absent », par `absent.html` (à venir).
- **Métriques (AD-14)** : fonctions pures, une seule par indicateur, dans `domain/metrics`. Chercher un calcul refait dans une route, un gabarit ou un test.
- **Invalides (AD-21)** : `invalid` est exclu des dénominateurs et son nombre est affiché à côté du chiffre.
- **Séries (AD-7)** : ne jamais mêler deux clés `(model_id, instrument_prompt_hash, rubric_version)`. Un champ `NULL` exclut le verdict de toute série. Hors bruit, ne lire que `replay_index = 0`.
- **Écart et bruit (AD-15)** : pas d'écart affiché sans son bruit. `None` signifie « non mesuré », jamais zéro. « Non interprétable » si le bruit est `None` ou si `|value| < noise` (inégalité stricte). Entre deux juges : le plus grand des deux bruits, `None` si l'un manque.
- **Identifiants et dates** : `new_id()` (uuid7) et `utc_now()` de `domain/ids.py`. Une date sans fuseau est refusée. Les identifiants et hashes importés restent tels quels (AD-19, AD-5).
- **Migrations (AD-23)** : `evaldojo migrate` est la seule voie, avec sauvegarde préalable. Ni `create_all`, ni `alembic.command` ailleurs que dans `adapters/db/migrations.py`.
- **Web** : un `GET` n'écrit aucun état et n'appelle aucun LLM (AD-13) ; écoute sur `127.0.0.1` par défaut (AD-16) ; aucun script depuis un CDN ; message en français, jamais de trace brute.
- **Secrets et confidentialité** : `.env` ni lu ni versionné ; annotateurs en pseudonymes ; ni clé ni prompt dans les journaux. `JsonFormatter` ne masque que d'après le **nom** du champ `extra` : un secret dans le message, une exception ou une valeur imbriquée passe en clair.
- **LLM (AD-2, AD-4, AD-5, à venir)** : SDK dans `adapters/llm` seul ; tout appel passe par `LLMGateway`, avec plafond et ligne `pending` écrits avant l'appel.
- **Langue et portabilité** : code en anglais, interface en français ; aucun chemin absolu ni propre à Windows ; `encoding="utf-8"` explicite.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Une table ou une colonne (`adapters/db/schema.py`) | Nouvelle migration (ne pas réécrire une ancienne), dataclass de `domain/measure.py` (un champ par colonne, lu par `_row`), `tests/test_measure_schema.py` ; pour `verdict`, AD-21 du socle |
| Une nouvelle migration | Une seule tête ; valeurs recopiées en dur ; révision `0002` écrite en dur dans `test_db.py` et `test_cli.py` |
| Une valeur admise (`ORIGINS`, `ROLES`, `*_VALUES`…) | Le `Literal` **et** le tuple de `measure.py`, le `CHECK` du schéma, une migration |
| Une table de mesure en plus ou en moins | `MEASURE_TABLES`, le port, `SqlMeasureWriter`, la règle AD-6 de `test_architecture.py` |
| Une méthode de `MeasureWriter` | Le port et `SqlMeasureWriter` ensemble ; le préfixe `add_`, sans lequel le test AD-6 ne la voit pas |
| `domain/dedup.py` | Les clés déjà en base deviennent incompatibles ; valeurs de référence de `test_dedup.py` ; `\|` interdit hors `item_key` |
| Une fonction de `domain/metrics` | Export et `__all__` de `__init__.py`, valeurs figées de `packs/reference-values.toml`, `__test__ = False` si le nom commence par `test_` |
| `Noise` ou `test_retest_noise` | Contrat AD-15 et AR-N1 à AR-N5 (`epics.md`) ; `value` est une `Fraction` sans `metric`, un `float` avec : unité et comparaisons |
| Une dépendance | Version `==` dans `pyproject.toml`, `uv.lock` cohérent, version du socle, paquets interdits d'AD-1 ; `krippendorff` en test seulement |
| Un framework ou un SDK nouveau | `banned-api` de `pyproject.toml` **et** `THIRD_PARTY_BANNED_IN_CORE` de `test_architecture.py` : deux listes distinctes |
| `cli.py` | `_add_import_commands` pour les imports, erreurs traduites et code retour 1 dans `main`, `test_cli.py` |
| `Settings` | Préfixe `EVALDOJO_`, chemins sous `data_dir` ; l'URL SQLite est construite à deux endroits (`settings.database_url`, `engine.sqlite_url`) |
| Le démarrage ou `/health` | `ensure_database_ready` sert à `serve` et au `lifespan` ; réponse 503 si la base n'est pas à la tête |
| `content/`, `packs/` | `content/` en `eol=lf` ; licence et attribution des paquets (AD-10) ; relecture scellée (AD-11, à venir) |

## 3. Tests exclus de la boucle rapide

- Aucun marqueur pytest n'est déclaré : la seule exclusion est un `skipif` sans `QUALITY_BENCH_DATA`, sur les deux tests `test_pilot_*` de `tests/test_noise.py`. Un résultat vert avec 2 « skipped » ne prouve rien sur le pilote réel.
- Boucle ciblée : `uv run --no-sync pytest -q <chemins>`. Style et frontières : `uv run --no-sync ruff check .`
- Pilote réel (PowerShell) : `$env:QUALITY_BENCH_DATA = "<dossier>"; uv run --no-sync pytest -q tests/test_noise.py -k pilot`. À jouer si le bruit, la clé d'instrument ou l'import change ; sinon, écrire qu'il n'a pas été joué.
- `tests/test_architecture.py` ne dépend pas du fichier modifié : le jouer pour tout changement sous `src/`, `migrations/`, `pyproject.toml` ou `uv.lock`.
- Suite complète avant intégration : `uv run --no-sync pytest -q`. Le socle prévoit une CI Windows, Linux et macOS ; aucun workflow n'a été trouvé dans cet arbre, donc ne pas la supposer verte.

## 4. Concurrence et état partagé

- Le code actuel n'a ni verrou, ni cache, ni fil d'arrière-plan. Tout ajout doit dire qui le possède, qui l'invalide et ce qu'il devient au redémarrage.
- **Transactions** : `SqlMeasureWriter` n'en ouvre ni n'en valide. L'appelant en tient une par fichier importé (AD-9) ; vérifier qu'un échec ne laisse aucune ligne partielle.
- **Connexions** : passer par `create_db_engine`, qui pose WAL et `foreign_keys=ON` ; un `sqlite3.connect` direct n'active pas les clés étrangères. Fermer par `engine.dispose()` ou `closing(...)`, sinon le fichier reste verrouillé sous Windows.
- **Migration avec clés étrangères actives** : `render_as_batch` peut recréer une table déjà référencée. Tester la montée depuis une base **remplie** à la révision précédente, pas seulement vide.
- **Sauvegarde** : par l'API SQLite, jamais par copie de fichier (le WAL serait perdu), et sans écraser une copie existante.
- **Journal** : `configure_logging` modifie un logger global du processus ; l'associer à `close_logging`.
- **À venir** : plafond et ligne `pending` dans un même `BEGIN IMMEDIATE` (AD-4) ; `app.runner`, fil unique, et `run` interrompu passé à `failed` au démarrage (AD-22).

## 5. Hygiène des tests

- Ni réseau ni LLM réel : doubles à la frontière (`FakeUvicorn`, `TestClient`, `FakeLLMClient` à venir), pas sur le code testé.
- Tout test qui construit `Settings` ou appelle une commande de `cli.main` passe par la fixture `data_dir` ou `settings` : elle change de dossier courant pour ne lire aucun `.env` et ferme le journal. Base neuve sous `tmp_path` ; la base partagée `migrated` reste en lecture seule.
- Schéma vérifié sur une base montée par `upgrade_to_head`, jamais créée depuis les métadonnées.
- Une règle d'architecture nouvelle ou modifiée a ses cas refusés **et** acceptés, comme dans `test_architecture.py`. Ne pas assouplir une règle pour faire passer un changement.
- Valeurs attendues indépendantes du code testé. Une valeur de `packs/` ou un hash de référence ne change qu'avec une justification écrite.
- Couvrir les bords du contrat : `None`, `invalid`, moins de 3 rejeux, rang manquant, égalité au seuil, clés d'instrument différentes, ensemble vide.
- Données du banc : fixtures synthétiques dans `tests/`, jamais de données réelles versionnées.
