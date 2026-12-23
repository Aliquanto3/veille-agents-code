# REVIEW.md : à vérifier sur tout changement

Sources : `ARCHITECTURE-SPINE.md` (les AD) et `contracts.md`, dans `_bmad-output/planning-artifacts/architecture/architecture-wavelibrarian-2026-10-17/`. Les deux lient. Un écart se corrige ou se signale, il ne passe pas en silence.

## 1. Invariants non négociables

- **Couches (AD-1)** : un module n'importe que des couches inférieures (`pyproject.toml:88`). Une couche basse obtient un Composant par `registry` ou `ctx.build`, jamais par import.
- **SDK confinés** : `anthropic`, `httpx` et `httpx2` dans `llm/providers/` ; `sentence_transformers` dans `components/embedders/` ; `opentelemetry` et `codecarbon` dans `measure/`, `ecologits` aussi dans `llm/providers/anthropic.py`. Une exception ajoutée à `ignore_imports` est un constat.
- **Passerelle unique (AD-3)** : tout appel LLM passe par `ctx.gateway`. L'ordre cache, réservation, appel, règlement, span, mise en cache ne change pas (`llm/gateway.py:197`). Un appel payé laisse toujours un span avec son coût.
- **Qui trace** : la passerelle (LLM), l'Embedder, le Reranker et le runner. Une Architecture ou un Retriever n'appelle jamais le Tracer.
- **Poste de coût (AD-8)** : fixé par `ctx.scope(post=…)`, côté runner ou commande. Un Composant ne nomme que `step`. Hors `scope`, la passerelle refuse l'appel (`runner/context.py:51`).
- **Référence invisible (AD-6)** : une Architecture ne reçoit qu'un `QuestionInput`. Réponse et Ancrages de référence ne sont lus que par `scoring/` et `evalset/`, et par le runner pour le contexte parfait.
- **Citations (AD-7)** : issues de la table `labels` ; une étiquette inconnue est retirée et comptée dans `invalid_citations`. Un texte intermédiaire produit par un modèle ne devient pas une source citée.
- **Bornes** : boucles, étapes et dépense sont vérifiées avant chaque appel, pas après (AD-18, `epic-6-context.md`).
- **Erreurs** : `BudgetExceeded` remonte toujours ; un `except Exception` ajouté sur son chemin doit le relancer (`runner/execute.py:231`). Une configuration impossible est refusée avant tout appel payé (AD-13).
- **Argent (AD-9)** : `Decimal` partout, sérialisé en chaîne. Le prix se calcule seulement par `ModelCatalog.cost`.
- **Déterminisme (AD-20)** : aléa par `ctx.rng`, `temperature` à 0, `seed=ctx.seed`, listes triées, égalités de score départagées par id.
- **Secrets (AD-19)** : clés lues par `llm/providers/secrets.py` seul, gardées en `SecretStr`, absentes des traces, journaux et messages d'erreur. `.env`, `.wl/` et `results/` restent ignorés par git.
- **Corpus restreint** : `publishable: false` ou licence non ouverte dans le dépôt exige un chemin ignoré et non suivi par git (`corpus/declare.py:156`).
- **Périmètre** : une seule story. Le code en plus est un constat, même correct (`CLAUDE.md`).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Un Composant ou une Architecture | `@register`, nom égal au module, docstring (description de `wl registre`), `Params` `extra="forbid"` et `frozen=True`, `kind` présent dans `KINDS` (`ports/components.py:24`) |
| Un champ de `Params` d'Architecture | `query_params` : y mettre ce qui est sans effet sur l'index, et rien d'autre. Une sous-classe qui le redéfinit remplace l'ensemble du parent. L'exclusion ne porte que sur le premier niveau (`ports/architecture.py:66`) |
| Un champ qui désigne un modèle | `Annotated[str \| None, ModelRefMeta(…)]`, sinon le modèle échappe à la résolution et au Catalogue ; `answer_producer=True` seulement s'il écrit la Réponse (Panel, AD-14) |
| Un rôle LLM ou ses `inputs` | `LLMRole` (`ports/gateway.py`), `llm/roles.py`, `llm/providers/fake.py`, `contracts.md` §3 ; clés d'`inputs` remplies par l'appelant, marqueur `[[wl:role=…]]` jamais posé à la main |
| Une sortie structurée | Contrôle dans le schéma : nouvel essai et pas de mise en cache. Contrôle fait après coup : la mauvaise réponse reste en cache (`llm/gateway.py:309`) |
| `LLMRequest` ou l'envoi au provider | `cache_key` (`llm/cache.py:24`) : tout ce qui change la réponse y entre ; l'estimation avant réservation reste un majorant |
| Une Architecture à embeddings | `embedder_dim()`, `embed_queries` pour la requête et `embed_passages` pour l'index, vecteurs de norme 1 |
| `index`, `load`, `update` | `passages.jsonl` par `_passages.py` ; état relu par `load` sur une instance neuve ; `update` retire les Documents supprimés ou remplacés sans toucher l'ancien dossier |
| `answer` d'une Architecture | `build_arch_answer` avec `tokenizer=ctx.tokenizer_for(generator.model_id)` ; `retrieval_method` cohérent avec `capabilities` |
| Un Parser | Incrémenter `version` si sa sortie change : elle invalide `parse_cache` et la clé d'index (`corpus/ingest.py:82`) |
| Un type, port ou schéma YAML | `contracts.md` ; ajout seulement, champ optionnel avec défaut, jamais de renommage |
| `questions.yaml` ou un Document du mini-corpus | Empreinte du Gel, Ancrages, Scénario ; `freeze` s'écrit par `wl questions geler`, jamais à la main |
| Un contrat import-linter | `tests/unit/test_garde_fous.py:68` attend exactement 5 contrats |

## 3. Tests exclus de la boucle rapide

- `addopts` coupe le réseau et désélectionne `real_api` et `real_local`. `slow` est déclaré mais **pas** exclu : un test lent tourne par défaut.
- Boucle ciblée : `uv run --no-sync pytest -q <chemins>` ; suite par défaut : `uv run --no-sync pytest -q`.
- Contrôles statiques : `uv run --no-sync lint-imports`, `uv run --no-sync ruff check`, `uv run --no-sync ruff format --check`, `uv run --no-sync pyright`.
- Tests réels, **avec l'accord d'Anaël seulement** (Ollama, ou API payante). Cibler le fichier, car `test_garde_fous.py` contient des sentinelles qui échouent exprès ; `--disable-socket` reste actif sans l'option de forçage :
  - `uv run --no-sync pytest -q -m real_local --force-enable-socket tests/unit/llm/test_providers.py tests/unit/components/test_sentence_transformers.py`
  - `uv run --no-sync pytest -q -m real_api --force-enable-socket tests/unit/llm/test_providers.py`
- Un changement de provider ou d'embedder réel n'est pas couvert par la boucle rapide : le compte rendu dit que ces tests n'ont pas tourné.
- `tests/conformance/`, `tests/e2e/`, `tests/real/` et `experiments/` sont prévus par AD-16 mais absents à ce jour (report 4.14, `RUN-STATUS.md`). S'ils existent, toute Architecture doit y passer ; sinon, ne pas les dire verts.

## 4. Concurrence et état partagé

- **Un processus, un fil (AD-11)** : pas de thread, d'`async` ni de pool dans le code applicatif. `run.lock` protège les Exécutions, pas les commandes hors Exécution, qui partagent les mêmes bases SQLite.
- **SQLite** : toute écriture de `ledger.sqlite` et `llm_cache.sqlite` passe par `transaction()` (`BEGIN IMMEDIATE`, `llm/_db.py:27`). Une colonne ajoutée exige une migration des bases existantes.
- **Registre de dépense** : chaque `reserve` finit en `settle` ou `release`, exceptions comprises. Un essai `sent` est réglé à l'estimation, jamais relancé. `recover_orphans` seulement sous `run.lock`.
- **Index** : une Architecture n'écrit que dans le dossier reçu ; seul `runner/index_cache.py` renomme `.tmp-<clé>`. Un dossier final n'est jamais modifié.
- **Fichiers** : JSON réécrit par fichier temporaire puis `replace` ; `answers.jsonl` et `traces.jsonl` en ajout seul, Réponses écrites après leurs spans (`runner/execute.py:343`).
- **Sorties scénarisées** : le cache jetable ne vaut que pour une Exécution scénarisée avant la création du contexte (`runner/context.py:123`). `WL_HOME/index/` n'est pas isolé.
- **État d'instance** : une Architecture sert toutes les Questions ; rien d'une Question ne doit rester pour la suivante.

## 5. Hygiène des tests

- Aucun réseau, LLM réel, téléchargement ni extra requis : profil `test`, `FakeProvider`, embedder `fake`. État sous `tmp_path` ou la fixture `wl_home`, jamais dans `./.wl`.
- `minicorpus` est partagé par toute la session : ne pas le modifier. Un test qui change `_REGISTRE`, `_decouvert` ou `sys.modules` les restaure (`tests/unit/test_registry.py:20`).
- Un second appel identique sort du cache : pour compter des appels ou changer de scénario, varier la requête ou le `WL_HOME`.
- Le faux embedder traite `embed_queries` et `embed_passages` à l'identique : seul un espion détecte une inversion (`test_story_6_3.py:198`).
- Chaque critère d'acceptation a un test qui échouerait sans le changement. Vérifier l'effet (spans, poste, requête vue, `index_key`, nombre d'appels), pas seulement l'absence d'erreur.
- Couvrir les limites : vide, seuil exact, borne atteinte, sortie non conforme, plafond dépassé, `load` sur instance neuve, `update` avec suppression.
- Un test affaibli, sauté ou supprimé pour passer au vert est un constat.
