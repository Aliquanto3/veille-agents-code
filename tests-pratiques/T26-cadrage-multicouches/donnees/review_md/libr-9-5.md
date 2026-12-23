# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Sources : `ARCHITECTURE-SPINE.md` (AD-n) et `contracts.md` (§n), dans `_bmad-output/planning-artifacts/architecture/architecture-wavelibrarian-2026-10-17/`. Les deux lient le code.

## 1. Invariants non négociables

- **Périmètre** : une seule story ; ce qui la dépasse n'est pas implémenté (`CLAUDE.md`).
- **Couches (AD-1)** : imports vers le bas seulement ; `runner` et `report` s'ignorent. Un Composant s'obtient par `registry` ou `ctx.build`, pas par import depuis une couche basse. Un contrat import-linter assoupli dans `pyproject.toml` est un constat.
- **Passerelle unique (AD-3)** : tout appel LLM passe par `ctx.gateway`, dans un `ctx.scope(post=…)`. Seuls `llm/gateway.py` et `llm/preflight.py` importent `llm/providers/`. Ordre fixe : cache, réservation, appel, règlement, trace, mise en cache.
- **Argent (AD-9)** : `Decimal`, jamais `float` ; coût d'appel calculé par la passerelle seule ; conversion en euros dans `report/` seul. Un appel payé laisse un span même en erreur ; un essai `sent` n'est jamais relancé.
- **Refus avant paiement (AD-13)** : une erreur évitable sort en `ConfigError` ou `ValidationFailed`, chemin pointé, avant tout appel. L'inapplicabilité liée au Corpus passe par `check()`, sans exception.
- **Pas de fuite de la référence (AD-6)** : une Architecture ne reçoit qu'un `QuestionInput`. Les Citations viennent des étiquettes du contexte (AD-7).
- **Juges (AD-14)** : jamais de la Famille d'un `answer_producer`, jamais un Juge exclu par la calibration. `na` n'est ni `yes` ni `no` : hors des taux, des paires et des kappas (§4.6, §7).
- **Jeu gelé (AD-15)** : `freeze` ne s'écrit que par `wl questions geler` ; une empreinte différente est refusée.
- **Déterminisme (AD-20)** : aléa par `ctx.rng` ou graine dérivée de `sha16` ; itérations triées, ex æquo départagés par id.
- **Secrets (AD-19)** : clés lues dans `llm/providers/` seulement, en `SecretStr` ; jamais dans une trace, un log ou une erreur. `.env`, `.wl/` et `results/` restent ignorés par git. Un Corpus restreint n'est pas suivi par git (`corpus/declare.py`).
- **Compatibilité (AD-12, §5)** : schémas stricts (`extra="forbid"`), ajout de champs optionnels seulement ; les anciens fichiers d'Exécution restent lisibles (verdicts booléens).
- **Erreurs et sorties** : exceptions de `core/errors.py` ; ni `print` ni `sys.exit` hors `cli.py` ; codes 0 à 4 respectés (§8) ; messages en français.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Un champ de `Experiment` ou `JudgeSettings` | `config/resolve.py` (chemin absolu, défaut du profil, empreinte), `validate.py`, `differences()` de `runner/rejuger.py`, §4.4. Un nouveau défaut sérialisé change l'empreinte et bloque `--reprendre` (précédent : `llm_cache`, omis à sa valeur par défaut) |
| La formation du Panel (`config/panel.py`) | Tous les appelants : `validate.py`, `panels_de` (`runner/execute.py`, aussi pour `rejuger`) ; `report/generer.py` lit les exclusions ; `closed_book_judge` sert à `evalset/closed_book.py`, `llm_wiki.py` et `calibrer.py` |
| Le format de `calibration.json` | Écrivain `runner/calibrer.py`, lecteurs `config/panel.py` et `report/generer.py`, §4.6 |
| Un rôle LLM ou son schéma | `ports/gateway.py` (`LLMRole`), `llm/roles.py`, `llm/providers/fake.py`, §3 (AD-4) |
| `LLMRequest` ou une option de provider | `cache_key` (`llm/cache.py`) : tout ce qui change la réponse entre dans la clé ; les clés existantes ne changent pas sans raison |
| Une entrée de `models.yaml` | Prix daté, Famille, `catalog_fingerprint` (la reprise d'une ancienne Exécution est refusée), §4.2 |
| Les `Params` d'une Architecture | `query_params` contre `index_key` (AD-10) : un paramètre qui change l'index doit changer la clé |
| Une nouvelle Architecture | Une Configuration dans `experiments/mini-test.yaml`, sinon la conformité échoue ; liste de §2.1 |
| La sortie d'un Parser | Son attribut `version` : il invalide `parse_cache/` et entre dans la clé d'index |
| Un verdict, un statut ou un champ d'Exécution | `core/types.py`, `runner/rundir.py`, `resume.py`, `rejuger.py`, `scoring/`, `stats/`, `report/`, §1 et §5 |
| Un attribut de trace ou l'énergie | `measure/tracing.py`, `report/couts.py`, §6 ; ne jamais additionner `measured`, `mixed` et `estimated` |
| `experiments/*.yaml` | `tests/e2e/test_experiences_livrees.py` valide chaque fichier : tout fichier référencé doit exister dans le dépôt |
| Une commande `wl` | `--help` en français, codes de sortie, tableau de §8 |

## 3. Tests exclus de la boucle rapide

- `addopts` exclut `real_api` et `real_local`. `slow` est déclaré mais aucun test ne le porte ; `tests/conformance` et `tests/e2e` tournent par défaut.
- Un `-m` en ligne de commande **remplace** ce filtre : `-m "not slow"` réactiverait les tests réels.
- API payante, clé dans l'environnement : `uv run --no-sync pytest -q -m real_api tests/real/test_sm4.py tests/unit/llm/test_providers.py`
- Ollama et embedder local : `uv run --no-sync pytest -q -m real_local tests/unit/llm/test_providers.py tests/unit/components/test_sentence_transformers.py`
- Toujours donner les chemins : `tests/unit/test_garde_fous.py` contient deux leurres marqués qui échouent exprès. Ne lancer ces tests qu'avec un accord explicite (coût, GPU).
- Provider, schéma structuré ou prompt modifié : le Faux LLM ne prouve que le câblage (rétrospective des epics 1 à 7, constat A). La story doit dire si le test réel a été exécuté ou non.
- Couches : `uv run --no-sync pytest -q tests/unit/test_garde_fous.py`. Statique : `uv run --no-sync ruff check .` et `uv run --no-sync pyright`.

## 4. Concurrence et état partagé

- **Un seul fil applicatif (AD-11)** : tout parallélisme ajouté est un constat. `run.lock` n'est pris qu'avec `execution=True` ; `wl calibrer` et les commandes `questions` tournent sans lui, donc parfois en même temps qu'une Exécution.
- **SQLite** (`ledger.sqlite`, `llm_cache.sqlite`) : écritures par `transaction()` (`BEGIN IMMEDIATE`), lecture du solde et réservation dans la même transaction. `recover_orphans` seulement sous `run.lock`.
- **JSONL en ajout seul** : `terminer_ligne` avant d'ajouter, `flush` à chaque ligne (plus `os.fsync` pour les verdicts de calibration), dernière ligne d'une clé faisant foi. `traces.jsonl` n'est jamais réécrit.
- **Fichiers remplacés** (manifeste, calibration, cache de parsing) : fichier temporaire puis `replace`. Index : `.tmp-<clé>` puis `os.replace` ; `update` ne modifie pas l'ancien dossier.
- **Reprise** : seules les clés absentes sont refaites, plafond `per_run` conservé, entrées comparées par empreinte. Vérifier l'arrêt à mi-parcours (plafond, `ProviderError`, Ctrl+C).
- **État du contexte** : `ctx.scope` restaure Poste et Question ; `config_id`, `condition`, `tier` et `phase` se posent à la main et ne doivent pas déborder sur l'appel suivant.
- **Globaux de processus** : registre (`_REGISTRE`, `_decouvert`), `_ecologits_initialise`, `@cache` de `components/deciders/llm.py`, niveau et handlers de `logging` (à restaurer).

## 5. Hygiène des tests

- Ni réseau ni LLM réel : profil `test`, `FakeProvider`, `fake-embedder`. Aucun extra requis, aucun `enable_socket` posé à la main, aucune lecture de `.env`.
- `WL_HOME` toujours sous `tmp_path` (fixture `wl_home`) : sans lui, le code écrit dans `./.wl`. Aucun test n'écrit dans `corpora/` ou `experiments/`.
- `minicorpus` (session) et les fixtures `module` sont partagées : ne pas les modifier. Un test qui touche au registre ou à un global le restaure.
- Scénariser le Faux LLM **avant** de créer le `Context`, qui choisit alors un cache jetable. Injecter `sleep`, `timer` et `clock` plutôt qu'attendre.
- Un refus se teste par le code de sortie, le chemin pointé **et** l'absence d'appel au provider ; une limite se teste des deux côtés (seuil, plafond, taille du Panel).
- Un correctif arrive avec un test qui échoue sans lui. Affaiblir une assertion, le nombre de contrats import-linter ou la conformité pour passer au vert est un constat.
- Fichiers lus et écrits avec `encoding="utf-8"` : le dépôt tourne sous Windows et Linux.
