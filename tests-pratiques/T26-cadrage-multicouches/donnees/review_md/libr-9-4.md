# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Références : `ARCHITECTURE-SPINE.md` (AD-n) et `contracts.md` (§n), dans `_bmad-output/planning-artifacts/architecture/architecture-wavelibrarian-2026-10-17/`. Les deux lient. Une seule story par changement (`CLAUDE.md`).

## 1. Invariants non négociables

- **Couches (AD-1)** : un module n'importe que des couches inférieures, et un Composant s'obtient par `registry` ou `ctx.build`. Un `ignore_imports` ajouté dans `pyproject.toml` pour faire passer un import est un constat.
- **SDK confinés** : `anthropic`, `httpx` et `httpx2` dans `llm/providers/`, `sentence_transformers` dans `components/embedders/`, `opentelemetry` et `codecarbon` dans `measure/` (`ecologits` aussi dans le provider `anthropic`).
- **Passerelle unique (AD-3, AD-4)** : tout appel LLM passe par `ctx.gateway`, dans l'ordre cache, réservation, appel, règlement, span, mise en cache. Elle seule pose `[[wl:role=…]]`. Un essai `sent` n'est jamais relancé, car il a pu être facturé.
- **Argent (AD-9)** : `Decimal` sérialisé en chaîne, jamais `float`. Le prix vient de `ModelCatalog.cost`, la conversion en euros se fait dans `report/`. `ledger.sqlite` fait foi pour le plafond, `traces.jsonl` pour les coûts du Rapport.
- **Poste de coût (AD-8)** : appel dans `ctx.scope(post=…)`. `judging` et `evalset` restent hors du coût d'une Configuration.
- **Pas de fuite de la référence (AD-6)** : `Architecture.answer` ne reçoit qu'un `QuestionInput`, sans réponse ni ancrages de référence.
- **Validation (AD-12, AD-13)** : schémas en `extra="forbid"`, `ConfigError` au chemin pointé. Tout refus évitable (entrée, dossier de sortie, fichier existant) tombe avant le premier appel payé.
- **Jeu gelé (AD-15)** : `questions.yaml` ne change pas sans nouveau Gel, et `split: test` reste explicite.
- **Déterminisme (AD-20)** : aléa issu de `ctx.rng` ou d'une graine dérivée par `sha16`, itérations triées, ex æquo départagés par id.
- **Secrets (AD-19)** : clés lues par `llm/providers/secrets.py` seul, en `SecretStr`, jamais dans une trace, un log ou une erreur. `.env`, `.wl/` et `results/` restent ignorés par git.
- **Corpus restreint** : `publishable: false` ou licence hors liste blanche exacte est refusé si git suit le dossier (`corpus/declare.py`). Un export contient des Passages du Corpus : vérifier où il est écrit.
- **CLI** : pas de `print` ni de `sys.exit` hors `cli.py`, messages en français, codes 0, 1, 2 (configuration), 3 (plafond), 4 (préflight).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Un type de `core/types.py` ou un schéma | `contracts.md` ; champ optionnel avec défaut, jamais de renommage ; relecture des anciens JSONL |
| Un champ d'Expérience | `config/resolve.py` : l'empreinte change et bloque `--reprendre`, sauf défaut omis comme `llm_cache` (`resolved_dict`) ; `rejuger.differences` |
| Un rôle LLM ou son schéma de sortie | `LLMRole`, `llm/roles.py`, `llm/providers/fake.py` et `contracts.md` §3, dans la même story |
| `LLMRequest` ou une option de provider | `cache_key` (`llm/cache.py`) : ce qui change la réponse entre dans la clé ; les clés existantes ne changent pas sans raison |
| Les verdicts ou les Critères | `VerdictValue`, `JUDGED_CRITERIA`, `llm/roles.py`, `scoring/panel.py`, `VERDICTS` et `CRITERES` (`scoring/calibration.py`), `stats/`, `report/`, `scripts/page_annotation.py`, `scripts/importer_verdicts.py` |
| Le format des annotations (§4.6) | `report/paquet.py` écrit, `scoring/calibration.py` lit (`yes` et `no` restent des chaînes, doublons refusés), les deux scripts ci-dessus, `corpora/minicorpus/annotations/` |
| Le prompt ou le schéma d'un Juge | Empreinte des requêtes de `runner/calibrer.py` (reprise refusée) ; `corpora/minicorpus/calibration/opus.json` mesure l'ancien prompt |
| Une Architecture ou ses `Params` | Une Configuration dans `experiments/mini-test.yaml` ; `query_params` ne contient que ce qui n'affecte pas l'index (AD-10) |
| La sortie d'un Parser | Incrémenter sa `version`, qui invalide le cache de parsing et la clé d'index |
| Un attribut de span ou une colonne CSV | `contracts.md` §6 et §7, `measure/tracing.py`, lecteurs de `report/`, copie des spans par `wl rejuger` |
| `models.yaml`, `costs.yaml` ou un profil | Date et source du relevé, `contracts.md` §4.2 et §4.3, validité de toutes les `experiments/*.yaml` |
| Une commande `wl` | `contracts.md` §8, codes de sortie, `docs/guide-testeur.md` si l'usage décrit change |
| Un fichier de `runs/<run_id>/` | Tableau §5 (écrivain unique), `runner/rundir.py`, `resume.py`, `rejuger.py`, `report/lecture.py` |

## 3. Tests exclus de la boucle rapide

`addopts` applique `--disable-socket` et `-m 'not real_api and not real_local'`. Une suite verte ne dit donc rien des fournisseurs réels.

- **`real_local`** (Ollama, embedder installé), avec l'accord du mainteneur : `uv run --no-sync pytest -q -m real_local tests/unit/llm/test_providers.py tests/unit/components/test_sentence_transformers.py`
- **`real_api`** (payant, clé requise, 5 $ au plus par Expérience SM-4), avec son accord : `uv run --no-sync pytest -q -m real_api tests/real/test_sm4.py tests/unit/llm/test_providers.py`
- **Toujours donner les chemins** : sans eux, `-m real_*` lance aussi les sentinelles de `test_garde_fous.py`, qui échouent exprès.
- **Tout `-m` en ligne de commande remplace celui d'`addopts`** : `-m "not slow"` réactive les tests réels. `slow` est déclaré mais aucun test ne le porte.
- **Un test sauté n'est pas un test passé** : si un provider, un schéma de sortie ou un prompt change, la revue dit si le test réel a tourné. Le Faux LLM a déjà masqué des Juges Ollama à 100 % en échec (rétrospective des epics 1 à 7).
- **Non exclus, mais à lancer hors tests ciblés** si une Architecture, le runner ou une Expérience change : `uv run --no-sync pytest -q tests/conformance tests/e2e`
- **Contrôles statiques** : `uv run --no-sync ruff check .`, `uv run --no-sync pyright`, `uv run --no-sync pytest -q tests/unit/test_garde_fous.py` (contrats d'import, « 5 kept »).

## 4. Concurrence et état partagé

- **`run.lock`** : pris par `wl run` et `wl rejuger` (`execution=True`), pas par `calibrer`, `questions generer` ni `closed-book`, qui peuvent tourner en parallèle d'une Exécution. `recover_orphans` n'est permis que sous ce verrou.
- **Un seul fil applicatif (AD-11)** : tout thread, `async` ou parallélisme ajouté est un constat.
- **SQLite** (`ledger.sqlite`, `llm_cache.sqlite`) : écritures dans `transaction()` (`BEGIN IMMEDIATE`). Une colonne ajoutée exige une migration des bases existantes.
- **JSONL d'une Exécution** : ajout seul, `terminer_ligne` avant de rouvrir, la dernière ligne d'une clé fait foi. `traces.jsonl` n'est jamais réécrit.
- **Fichiers remplacés** (manifeste, `questions.yaml`, `calibration.json`, cache de parsing) : fichier temporaire puis `replace`. Une réécriture directe d'un fichier existant, surtout d'une saisie humaine, est un constat.
- **Travail payé ou humain** : jamais écrasé sans option explicite (`--ecraser`), conservé après un plafond, une erreur ou une interruption, repris sans repayer.
- **Index** : l'Architecture n'écrit que dans le dossier reçu. `update` lit l'ancien index sans le modifier.
- **État du contexte** : `config_id`, `condition`, `tier` et `phase` sont mutables et alimentent les spans et la clé de cache isolée ; les rétablir en `finally`.

## 5. Hygiène des tests

- Ni réseau ni LLM réel : profil `test`, `FakeProvider`, `fake-embedder`. Jamais d'`enable_socket` posé à la main : `conftest.py` le réserve aux marqueurs `real_*`.
- État dans `tmp_path` et la fixture `wl_home`, jamais dans `./.wl` ni `corpora/`. `minicorpus` est partagé par la session : le copier, ne pas le modifier.
- Un test qui touche à la lecture des clés fait `monkeypatch.chdir(tmp_path)`, pour ne pas lire le `.env` du dépôt.
- `script(...)` sur le Faux LLM avant de créer le `Context` : c'est ce qui rend le Cache de réponses jetable.
- Horloge, `sleep` et `timer` injectés (`Ledger`, `MeteredGateway`) plutôt qu'une attente réelle.
- Un correctif vient avec un test qui échoue sans lui. Pour une commande, tester le code de sortie, le message et l'absence d'écriture en cas de refus.
- Un `pytest.skip` conditionnel ou une assertion assouplie ne doit pas vider un test de son objet ; un seuil ou un compte attendu modifié se justifie dans le changement.
- Chemins et encodage portables : `encoding="utf-8"`, `newline="\n"` pour les fichiers versionnés, noms valides sous Windows.
