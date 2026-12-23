# REVIEW.md : à vérifier sur tout changement

Références : `ARCHITECTURE-SPINE.md` (AD-n) et `contracts.md`, dans `_bmad-output/planning-artifacts/architecture/architecture-wavelibrarian-2026-10-17/`. Les deux lient. Certaines règles visent des modules pas encore écrits (`runner/execute.py`, `run.lock`, `index_cache.py`) : les appliquer dès que le code arrive, sans en réclamer l'absence hors périmètre.

## 1. Invariants non négociables

- **Couches (AD-1)** : imports vers le bas seulement, modules séparés par `|` indépendants (`[tool.importlinter]`). Une couche basse obtient un Composant par `registry` ou `ctx.build`, jamais par import (`corpus/ingest.py`).
- **Imports confinés** : `anthropic`, `httpx`, `httpx2` dans `llm/providers/` ; `sentence_transformers` dans `components/embedders/` ; `opentelemetry`, `codecarbon`, `ecologits` dans `measure/` (exception : `ecologits` dans le provider Anthropic). Tout nouvel `ignore_imports` se justifie.
- **Passerelle unique (AD-3)** : tout appel LLM passe par `MeteredGateway`, dans l'ordre marqueur, cache, réservation, appel, règlement, span, mise en cache. Seuls `llm/gateway.py` et `llm/preflight.py` importent les providers. Le marqueur `[[wl:role=…]]` est posé par elle seule.
- **Appel payé, jamais perdu (AD-9)** : il est réglé et tracé même en erreur. `ProviderError(sent=True)` est réglé à l'estimation et jamais relancé. Le SDK garde `max_retries=0`.
- **Argent** : `Decimal` sérialisé en chaîne, jamais `float`. Prix calculé par `ModelCatalog.cost` seul ; conversion en euros dans `report/` seul ; aucun tarif, taux ou coût de possession en dur.
- **Référence cachée (AD-6)** : une Architecture ne reçoit que `QuestionInput`. Seuls `scoring/` et `evalset/` lisent les champs de référence.
- **Secrets (AD-19)** : clés lues par `llm/providers/secrets.py`, gardées en `SecretStr`, absentes des messages, traces et journaux. Une erreur de SDK est traduite avec `from None`.
- **Corpus restreints (AD-19)** : la garde de `corpus/declare.py` refuse en cas de doute (git absent ou en erreur, fichiers déjà suivis). `.wl/`, `results/` et `.env` restent dans `.gitignore`.
- **Aucune sortie réseau implicite** : tiktoken n'est jamais téléchargé (`measure/tokenizers.py`), OTLP reste désactivé par défaut, la validation se fait sans réseau et avant tout appel (AD-13).
- **Configuration stricte (AD-12)** : `yaml.safe_load`, `extra="forbid"`, `ConfigError` au chemin pointé. Un schéma ou un type partagé évolue par champ optionnel avec défaut, sans renommage.
- **Déterminisme (AD-20)** : aléa par `ctx.rng` ou graine dérivée, itérations triées, ex æquo départagés par id, hachages par `core/ids.py`.
- **Conventions** : erreurs de `core/errors.py` ; ni `print` ni `sys.exit` hors `cli.py` ; messages en français, identifiants en anglais ; extra optionnel importé au premier usage, avec `WlError` s'il manque.
- **Périmètre** : une seule story (`CLAUDE.md`) ; signaler ce qui la dépasse.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Un type ou un port (`core/types.py`, `ports/`) | `contracts.md` §1-2, toutes les implémentations et les faux des tests ; `KINDS` compté dans `test_ports.py` |
| Un rôle LLM | `LLMRole` (`ports/gateway.py`), `ROLES`, `providers/fake.py`, `contracts.md` §3, `test_roles_fake.py` (15 rôles) |
| `LLMRequest` ou le corps natif d'un provider | `cache_key` : tout ce qui change la réponse y entre ; pour `fake`, `inputs` et `step` aussi |
| Le protocole `Provider` | Les trois providers, `_estimation` (`schema_in_prompt`, `schema_prompt_overhead`), les drapeaux `retryable` et `sent` |
| La pile HTTP d'un provider | `LOGGERS_RESEAU` (`providers/logs.py`), contrats import-linter, test `ANTHROPIC_LOG` |
| `Usage`, un tarif ou un palier | `ModelCatalog.cost`, estimation de la passerelle, attributs de trace, cache SQLite (`Usage` y est relu en JSON) |
| Un attribut de trace | `measure/tracing.py`, `contracts.md` §6 ; le Rapport n'a pas d'autre source de coûts |
| La sortie d'un Parser, y compris `_sections.py` | Incrémenter `version` de chaque Parser touché, sinon l'ancien parsing est resservi ; ancrages et `ParsedCorpus.resolve` |
| Un format de Document | `EXTENSIONS` et `DocFormat` (`declare.py`), `AUTO` (`ingest.py`), `formats` du Parser |
| Un Composant ou ses `Params` | `@register`, docstring, `extra="forbid"` et `frozen=True`, `Annotated[..., ModelRefMeta(...)]` ; `_ALIAS_KIND` ou `json_schema_extra` pour un sous-Composant ; `query_params` si sans effet sur l'index |
| Un schéma d'Expérience, de profil ou de coûts | `config/resolve.py`, `config/validate.py`, `defaults/*.yaml` (les trois profils), empreinte, `contracts.md` §4 |
| La résolution de `WL_HOME` | Quatre copies : `llm/_db.py`, `config/defaults.py`, `config/validate.py`, `corpus/ingest.py` |
| Une dépendance ou un contrat d'import | `pyproject.toml` et `uv.lock` ensemble ; « 5 kept » attendu en dur dans `test_garde_fous.py` |

## 3. Tests exclus de la boucle rapide

- Boucle rapide : `uv run --no-sync pytest -q <chemins>`. `addopts` y ajoute `--disable-socket --allow-unix-socket -m 'not real_api and not real_local'`.
- `real_local` (Ollama et `minicpm5:1b-q4_k_m`, sinon saut) : `uv run --no-sync pytest -q --force-enable-socket -m real_local tests/unit/llm/test_providers.py`. Consulter d'abord `RUN-STATUS.md`, qui l'interdit pendant la cohabitation avec un autre banc.
- `real_api` (payant, `ANTHROPIC_API_KEY`, sinon saut) : `uv run --no-sync pytest -q --force-enable-socket -m real_api tests/unit/llm/test_providers.py`, seulement avec accord explicite.
- `--force-enable-socket` (option de pytest-socket) lève le blocage posé par `addopts`. Garder le chemin : `test_garde_fous.py` contient des tests `real_*` qui échouent exprès s'ils sont lancés.
- `slow` est déclaré mais **pas** exclu : un test ainsi marqué tourne par défaut. Un changement de provider doit dire si les tests `real_*` ont été lancés ; leur désélection n'est pas une réussite.
- Contrôles statiques : `uv run --no-sync ruff check .`, `uv run --no-sync pyright`, `uv run --no-sync lint-imports`.

## 4. Concurrence et état partagé

- **SQLite** : toute écriture passe par `transaction()` (`BEGIN IMMEDIATE`, `llm/_db.py`). Lire le solde et réserver dans la même transaction, sinon le plafond peut être dépassé. Aucun appel réseau dans une transaction.
- **Registre de dépense** : chaque réservation finit réglée ou libérée, une seule fois, sur tous les chemins d'exception. `recover_orphans=True` est réservé au runner qui tient `run.lock` ; ailleurs, il réglerait les appels en cours d'un autre processus.
- **Cache de réponses** : seuls les succès conformes y entrent ; la première réponse est gardée, sauf `replace=True` après un essai qui a contourné le cache. Une sortie scénarisée du Faux LLM y persiste : isoler `WL_HOME`.
- **Fichiers de cache et d'index** : écriture temporaire puis remplacement atomique (`_ecrire_cache` ; `os.replace` pour l'index, AD-10). Un cache de parsing corrompu ou d'une autre version est reparsé. Une mise à jour n'écrase pas l'ancien index.
- **Traces** : `traces.jsonl` en ajout seul, export synchrone (`SimpleSpanProcessor`) ; une ligne non écrite lève `WlError`.
- **État de processus** : `_REGISTRE` et `_decouvert` (`registry.py`), `_ecologits_initialise` (`energy.py`, patche le SDK), niveaux des loggers réseau. Tout nouvel état global doit être idempotent et restaurable en test.
- **Un seul fil applicatif au MVP (AD-11)** : `check_same_thread=False` ne rend pas une connexion partageable ; les tests de concurrence ouvrent un `Ledger` par fil. Tout parallélisme ajouté est un changement d'architecture.

## 5. Hygiène des tests

- Ni réseau, ni LLM réel, ni lecture de `.env` : `MockTransport`, `FakeProvider`, `fake-embedder`, profil `test`. Un test par défaut n'exige aucun extra.
- État local dans `tmp_path` ou la fixture `wl_home` ; aucun test n'écrit dans `./.wl`. Fermer `Ledger` et `ResponseCache`, sinon le fichier SQLite reste ouvert.
- Un test qui enregistre un Composant restaure `_REGISTRE`, `_decouvert` et `sys.modules` (modèle : fixture de `test_registry.py`). Variables et modules factices passent par `monkeypatch`.
- Temps et attente injectés (`clock`, `sleep`, `timer`), pas de vrai `sleep`. Sous-processus : `sys.executable`, délai maximal, `encoding="utf-8"` (Windows est une cible).
- Une garde se teste aussi par sa rupture (modèle : `test_lint_imports_detecte_une_rupture`). Sur la dépense, vérifier le registre **et** le span, y compris en erreur.
- Emplacement `tests/unit/<couche>/test_<module>.py`. Un test affaibli, sauté ou supprimé, ou un compte en dur modifié, doit être justifié.
