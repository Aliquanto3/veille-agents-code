# REVIEW.md : à vérifier sur tout changement

Références : `ARCHITECTURE-SPINE.md` (AD-n) et `contracts.md`, dans `_bmad-output/planning-artifacts/architecture/architecture-wavelibrarian-2026-10-17/`. Les deux lient (signatures et noms de champs compris).

## 1. Invariants non négociables

- **Couches (AD-1)** : imports vers le bas seulement, dans l'ordre de `[tool.importlinter]`. Une couche basse obtient un Composant par `registry` ou `ctx.build`, jamais par import. Un contrat assoupli ou un `ignore_imports` ajouté doit être justifié.
- **SDK confinés** : `anthropic`/`httpx`/`httpx2` dans `llm/providers/`, `sentence_transformers` dans `components/embedders/`, `opentelemetry`/`codecarbon`/`ecologits` dans `measure/` (exception : `ecologits` dans `llm/providers/anthropic.py`). Un extra s'importe au premier usage, avec `WlError` s'il manque.
- **Passerelle unique (AD-3)** : tout appel LLM passe par `ctx.gateway`, dans l'ordre cache, réservation, appel, règlement, span, mise en cache. Un appel payé garde son coût tracé même en erreur ; un essai `sent` n'est jamais relancé (`llm/gateway.py`).
- **Traces** : seuls la passerelle, l'Embedder, le Reranker et le runner émettent des spans ; jamais une Architecture ni un Retriever. Le Poste est fixé par `ctx.scope(post=…)`, un Composant ne nomme que `step` (AD-8).
- **Référence invisible (AD-6)** : une Architecture ne reçoit qu'un `QuestionInput`. Réponse et Ancrages de référence ne doivent fuiter ni dans un prompt, ni dans `inputs`, ni dans un log.
- **Citations (AD-7)** : étiquettes `[Sn]` converties par `labels`, invalides retirées et comptées. Un nœud dérivé (`level` > 0) porte l'union des `anchor_ids` de ses feuilles, tous existants.
- **Bornes et fenêtre** : limites d'étapes, de lectures ou de dépense vérifiées avant chaque appel (AD-18) ; option non supportée refusée avant tout appel payant ; pas de troncature silencieuse du prompt (modèles : `raptor.py`, `pageindex.py`).
- **Argent (AD-9)** : `Decimal` sérialisé en chaîne, dans la devise du fournisseur ; prix calculé par le seul `ModelCatalog.cost`.
- **Déterminisme (AD-20)** : aléa par `ctx.rng(...)`, itérations triées, ex æquo départagés par id, hachages par `core/ids.py`, `temperature` 0.
- **Secrets (AD-19)** : clés lues par `llm/providers/secrets.py` seulement, gardées en `SecretStr`, absentes des messages, traces et `run.log`. `.env`, `.wl/` et `results/` restent ignorés par git ; un Corpus non publiable reste hors dépôt ou ignoré (`corpus/declare.py`).
- **Périmètre** : une seule story ; ce qui la dépasse n'est pas implémenté (`CLAUDE.md`).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Un Composant ou une Architecture | `@register`, nom = nom du module, docstring propre, `Params` en `extra="forbid"` et `frozen=True`, modèle déclaré par `ModelRefMeta` ; un nouveau `kind` touche `KINDS`, `contracts.md` §2 et `test_ports.py` |
| Les `Params` d'une Architecture | `query_params` : seulement ce qui n'influe pas sur l'index ; sinon un index périmé est servi. Vérifier aussi `embedder_dim()` et `ArchCapabilities` |
| Un prompt ou un algorithme d'indexation | `index_key` ne couvre ni le code ni les prompts : les index déjà présents dans `WL_HOME/index/` restent servis |
| `index`, `load`, `update` | Instance neuve + `load` après écriture ; `update` retire les Documents supprimés **et** les anciennes versions des modifiés, sans toucher `old_directory` |
| La sortie d'un Parser | Incrémenter sa `version` (cache de parsing et clé d'index) ; Ancrages du Jeu gelé |
| Un rôle LLM ou son schéma | `LLMRole`, `llm/roles.py`, `llm/providers/fake.py`, `contracts.md` §3 ; clés d'`inputs` remplies par l'appelant |
| `LLMRequest` ou la requête native | `cache_key` (`llm/cache.py`) : tout ce qui change la réponse doit y entrer |
| La construction d'un `ArchAnswer` | `build_arch_answer(..., tokenizer=…)` et `answer_with_context` (contexte parfait) |
| Un type, un schéma YAML, un fichier d'Exécution | Ajout de champ optionnel seulement (AD-12), `contracts.md`, reprise (`runner/resume.py`) et anciens fichiers ou bases SQLite (migration) |
| Un nouveau fichier dans `runs/<run_id>/` | Écrit par le runner seul (`traces.jsonl` : Tracer), listé dans `contracts.md` §5, correct après reprise |
| `corpora/minicorpus/` | Gel de `questions.yaml` (jamais retouché à la main), Scénario, `q-001` (`CONFORMANCE_QUESTION_ID`) |
| Les contrats import-linter | `test_garde_fous.py` attend exactement « 5 kept, 0 broken » |
| La CLI | Textes en français, codes de sortie 0 à 4 ; `print` et `sys.exit` seulement dans `cli.py` |

## 3. Tests exclus de la boucle rapide

- Boucle rapide : `uv run --no-sync pytest -q <chemins>` ; `addopts` impose `--disable-socket` et `-m 'not real_api and not real_local'`. Contrôles statiques : `uv run --no-sync ruff check .` et `uv run --no-sync pyright`.
- `real_api` (payant) : `uv run --no-sync pytest -q -m real_api tests/unit/llm/test_providers.py`.
- `real_local` (Ollama, embedder réel) : `uv run --no-sync pytest -q -m real_local tests/unit/llm/test_providers.py tests/unit/components/test_sentence_transformers.py`.
- Ces commandes demandent un accord explicite (`RUN-STATUS.md`). `--disable-socket` y reste actif : un échec de socket n'est pas un bug du provider. Toujours cibler les fichiers : les témoins `real_*` de `test_garde_fous.py` échouent exprès.
- `slow` est déclaré, mais ni exclu par défaut ni porté par un test. Un changement qui touche un provider ou un embedder doit dire que les tests réels n'ont pas été lancés.
- `tests/conformance/`, `tests/e2e/`, `tests/real/` et `experiments/` sont prévus par AD-16 mais absents (stories 4.14 et 4.15) : ne pas accepter « conformité passée » ; exiger des tests unitaires équivalents.

## 4. Concurrence et état partagé

- Une Exécution = un processus et un fil applicatif (AD-11) : refuser threads, async ou export de spans asynchrone. `WL_HOME/run.lock` est pris avant toute écriture dans `runs/` et tenu tant que le `Context` est ouvert.
- `Ledger(recover_orphans=True)` seulement sous `run.lock` ; les commandes hors Exécution gardent `hors_execution=True`. Toute écriture SQLite passe par `transaction()` (`BEGIN IMMEDIATE`), sans appel réseau à l'intérieur.
- Index : écrire seulement dans le dossier reçu (`.tmp-<clé>`), publié par `os.replace`. Autres JSON réécrits : fichier temporaire puis `replace`. `answers.jsonl` et `traces.jsonl` : ajout seul, la dernière ligne d'un `answer_id` fait foi.
- Réponses écrites après les spans de leur phase ; `BudgetExceeded` est toujours relancé, jamais avalé par un `except Exception` ; une reprise ne repaie ni ne duplique une clé.
- Faux LLM scénarisé : le runner isole le Cache de réponses, **pas** `WL_HOME/index/`. État global à surveiller : `registry._REGISTRE`, `_decouvert`, `energy._ecologits_initialise`, logger racine.

## 5. Hygiène des tests

- Aucun réseau ni LLM réel, `.env` jamais lu : profil `test`, `FakeProvider`, transports factices. `WL_HOME` toujours sous `tmp_path` (fixture `wl_home` ou argument `wl_home=`), distinct pour chaque scénario scripté.
- La fixture `minicorpus` est partagée par la session : dériver par `model_copy`, ne rien modifier sur place. Un test qui touche au registre restaure `_REGISTRE`, `_decouvert` et `sys.modules` (modèle : `test_registry.py`).
- Scénariser le Faux LLM avant de créer un contexte d'Exécution (`scripted` est lu à la construction) ; fermer les contextes (`with`), sinon verrou et bases restent ouverts.
- Vérifier l'effet observable : spans (`wl.step`, `wl.post`, nombre d'appels), Ancrages existants, fichiers relus par une instance neuve. Un `pytest.skip` ne doit pas masquer une fixture vide.
- Attendus pour une Architecture : citation valide, abstention, bornes, fenêtre, `load` sans appel LLM, `index_key` sensible aux Params, `update` sur le vrai Scénario (suppression et modification).
- Le test doit échouer sans le correctif ; ne pas affaiblir une assertion, un marqueur ou `addopts` pour passer au vert.
