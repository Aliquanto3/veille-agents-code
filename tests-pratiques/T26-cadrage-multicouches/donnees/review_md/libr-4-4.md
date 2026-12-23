# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Sources qui lient : `ARCHITECTURE-SPINE.md` (AD-n) et `contracts.md` (§n), dans `_bmad-output/planning-artifacts/architecture/architecture-wavelibrarian-2026-10-17/`.

## 1. Invariants non négociables

- **Couches (AD-1)** : imports vers le bas seulement ; `runner` et `report` s'ignorent, `cli.py` les enchaîne. `core` et `ports` restent sans entrée-sortie. Un contrat import-linter assoupli dans `pyproject.toml` est un défaut.
- **Construction (AD-2)** : un sous-Composant s'obtient par `ctx.build(kind, spec)`, jamais par import direct ; `Params` en `extra="forbid"`, `frozen=True`.
- **Passerelle unique (AD-3)** : tout appel LLM passe par `ctx.gateway`. Ordre fixe : marqueur, cache, réservation, appel, règlement, span, mise en cache. Un appel `sent` n'est jamais relancé et se règle à l'estimation (`llm/gateway.py`).
- **Coûts (AD-8, AD-9)** : montants en `Decimal`, sérialisés en chaînes ; appel dans `ctx.scope(post=…)`, sinon refus. `ledger.sqlite` est la source du plafond, `traces.jsonl` celle des coûts du Rapport. Conversion en euros dans `report/` seulement.
- **Pas de fuite de référence (AD-6)** : une Architecture ne reçoit que `QuestionInput`, jamais la Réponse, les Ancrages ni un `Question` complet. Elle ne trace pas ; le runner complète `ArchAnswer` en `Answer`.
- **Refus avant paiement (AD-11 à AD-13, AD-15)** : validation, Gel (`verify_frozen`), préflight, puis Expérience résolue et empreinte écrites avant tout appel. Partie `test` seulement si elle est demandée. Une Configuration inapplicable donne une raison, pas une exception.
- **Secrets (AD-19)** : clés lues dans `llm/providers/` seulement, en `SecretStr` ; aucune clé ni en-tête dans une trace, un log ou une erreur. Tout handler de journal d'Exécution passe par `limiter_journaux`.
- **Confidentialité (AD-19)** : rien de `.wl/`, `results/` ou `.env` n'est commité ; un Corpus `publishable: false` présent dans le dépôt doit être ignoré par git. L'export OTLP reste désactivé par défaut.
- **Déterminisme (AD-20)** : aléa par `ctx.rng(*clés)` ou une graine explicite, itérations triées, ex æquo départagés par id.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Un type de `core/types.py` ou un schéma YAML | `contracts.md` ; ajout de champ optionnel avec défaut, jamais de renommage (AD-12) |
| Un rôle LLM | `LLMRole` (`ports/gateway.py`), `ROLES` (`llm/roles.py`), `llm/providers/fake.py`, tests « quinze rôles » |
| Un champ de `LLMRequest` ou d'un appel natif | `cache_key` (`llm/cache.py`) s'il change la réponse ; l'estimation de la passerelle s'il change les tokens |
| La sortie d'un Parser | Incrémenter sa `version` : elle invalide `parse_cache/` et entre dans `index_key` |
| Les `Params` d'une Architecture | `query_params` : seuls les paramètres sans effet sur l'index y figurent, sinon un index périmé est servi (AD-10) |
| `index_key` ou le format d'un index | Les index déjà présents dans `WL_HOME` ; `runner/index_cache.py` ajoute `parser_versions` à la formule d'AD-10 |
| `parser: auto` | `resolve_parsers` avant `create_run_dir`, `write_resolved` et `index_key` ; noms composites `a+b` |
| Un champ `ModelRef` ou `ComponentSpec` | `config/resolve.py` : `role_default`, `answer_producer` (exclusion de Famille des Juges), kind déductible du champ |
| `defaults/*.yaml` (modèles, coûts, profils) | Les trois profils, `tests/unit/config/test_catalog.py`, l'empreinte de l'Expérience résolue |
| Une erreur ou une commande `wl` | `core/errors.py`, codes 0 à 4 (`contracts.md` §8), `BudgetExceeded` (3) et `ProviderError` (4) attrapés avant `WlError` (1) ; messages en français |
| Un attribut de span ou un fichier d'Exécution | `contracts.md` §5 et §6, écrivain unique, `JsonlName` (`runner/rundir.py`) |
| La résolution de `WL_HOME` | Logique répétée dans `llm/_db.py`, `corpus/ingest.py` et `cli.py` |
| `corpora/minicorpus/` | Gel de `questions.yaml`, PDF régénérés à l'identique par `scripts/make_minicorpus_pdfs.py`, question de conformité `q-001` |
| Les contrats import-linter | `test_garde_fous.py` attend exactement `5 kept, 0 broken` |

## 3. Tests exclus de la boucle rapide

- `addopts` applique `--disable-socket --allow-unix-socket -m 'not real_api and not real_local'`. Boucle rapide : `uv run --no-sync pytest -q <chemins>`.
- `real_api` (payant, clé requise) : `uv run --no-sync pytest -q -m real_api --force-enable-socket tests/unit/llm/test_providers.py`.
- `real_local` (Ollama ou embedder installé) : `uv run --no-sync pytest -q -m real_local --force-enable-socket tests/unit/llm/test_providers.py tests/unit/components/test_sentence_transformers.py`.
- Sans `--force-enable-socket`, `addopts` bloque encore le réseau. Ces deux commandes ne se lancent qu'avec l'accord du mainteneur (`RUN-STATUS.md` interdit `real_local` au run autonome) : le relecteur signale qu'un changement de provider ou d'embedder n'a pas été vérifié en réel.
- `slow` est déclaré mais **pas exclu**, et aucun test ne le porte. `tests/conformance`, `tests/e2e` et `tests/real` sont prévus par AD-16 : s'ils manquent encore, ne pas les supposer verts.
- Contrôles statiques : `uv run --no-sync ruff check .`, `uv run --no-sync ruff format --check .`, `uv run --no-sync pyright`, `uv run --no-sync lint-imports`.

## 4. Concurrence et état partagé

- **`run.lock`** : pris par `Context(execution=True)`, avant le `Ledger`, et tenu toute l'Exécution (`with`). `recover_orphans` seulement sous ce verrou. Un second contexte d'Exécution échoue ; les commandes hors Exécution tournent sans verrou, en parallèle.
- **SQLite** : écritures par `transaction()` (`BEGIN IMMEDIATE`), lecture du solde et réservation dans la même transaction. Toute réservation finit réglée ou libérée, y compris sur exception.
- **Un seul fil (AD-11)** : `ctx.scope` modifie un état mutable ; `check_same_thread=False` ne rend pas le code sûr entre fils.
- **Écritures atomiques** : fichier ou dossier temporaire, puis `replace`. `index/.tmp-<clé>` n'a pas de pid : deux constructions simultanées de la même clé se détruiraient. Une mise à jour ne touche jamais l'ancien index.
- **JSONL d'Exécution** : ajout seulement, vidé à chaque ligne. `create_run_dir` refuse un dossier non vide : l'appeler avant `run.log` et le premier span.
- **Cache LLM** : seules les sorties conformes y entrent ; `replace=True` est réservé à la passerelle.
- **Globales de processus** : `_REGISTRE` et `_decouvert` (`registry.py`), `_ecologits_initialise` (`measure/energy.py`), handlers du logger racine (`detach_run_log` en `finally`).

## 5. Hygiène des tests

- Aucun réseau, LLM réel, téléchargement ni lecture du `.env` : profil `test`, Faux LLM, transports simulés. Un test qui cherche une clé se place dans `tmp_path` (`monkeypatch.chdir`).
- État dans `tmp_path` ou la fixture `wl_home`, jamais `./.wl`. Une sortie posée par `FakeProvider.script` n'entre pas dans la clé de cache : `WL_HOME` neuf par scénario.
- `minicorpus` est partagée par la session : ne pas la modifier. Un test qui touche au registre restaure `_REGISTRE` et `_decouvert`.
- Contextes, `Ledger`, handlers et sous-processus sont fermés même en échec (`with` ou `finally`), sinon verrous et fichiers restent ouverts sous Windows.
- Horloge, attente et minuterie s'injectent (`clock`, `sleep`, `timer`) : pas d'attente réelle.
- Un test doit échouer si la règle est retirée : vérifier l'effet (span, ligne du registre, fichier, code de sortie), pas la seule absence d'exception. Couvrir aussi l'échec : exception en cours d'écriture, plafond atteint, reprise.
- Textes en UTF-8 explicite et fins de ligne LF (`newline="\n"` ou `write_bytes`), chemins comparés en POSIX : le dépôt tourne sous Windows et Linux.
- Le changement reste dans sa story (`CLAUDE.md`) ; `uv.lock` et les dépendances ne bougent pas sans raison écrite.
