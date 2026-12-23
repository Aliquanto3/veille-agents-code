# REVIEW.md : à vérifier sur tout changement

Sources : `ARCHITECTURE-SPINE.md` (AD-n) et `contracts.md` (§n), dans `_bmad-output/planning-artifacts/architecture/architecture-wavelibrarian-2026-10-17/`. Ces documents décrivent parfois un comportement v0.3.0 pas encore codé (ex. énergie `mixed`) : vérifier dans `src/` avant de s'y fier.

## 1. Invariants non négociables

- **Couches (AD-1)** : `cli > runner|report > architectures > components > evalset > scoring > corpus > llm|measure|stats > config > registry > ports > core`. `runner` et `report` ne s'importent pas. Ni `ignore_imports` ajouté ni contrat affaibli dans `pyproject.toml` sans justification.
- **Passerelle unique (AD-3)** : tout appel LLM passe par `ctx.gateway`, sous `ctx.scope(post=…)`. Ordre fixe : cache, réservation, appel, règlement, span, mise en cache. Seuls `llm/gateway.py` et `llm/preflight.py` importent `llm/providers/`.
- **Argent (AD-9)** : `Decimal` sérialisé en chaîne, jamais `float`. Le plafond vient de `ledger.sqlite`, les coûts du Rapport de `traces.jsonl`. Un appel payé laisse un span avec son coût, même en erreur ; un essai `sent` n'est jamais relancé.
- **Refus avant paiement (AD-13)** : configuration, options et fichiers de sortie sont contrôlés avant le premier appel.
- **Pas de fuite de la référence (AD-6)** : une Architecture ne reçoit que `QuestionInput`. Une Citation vise un ancrage du contexte fourni (AD-7).
- **Juges (AD-14)** : Famille différente de celle des `answer_producers` ; Juges exclus par `calibration.json` écartés.
- **Jeu gelé (AD-15)** : `freeze` jamais modifié à la main ; partie `test` seulement si `split: test` est explicite.
- **Secrets (AD-19)** : clés lues par `llm/providers/secrets.py`, gardées en `SecretStr`, absentes des traces, journaux et messages. Toute nouvelle pile HTTP s'ajoute à `LOGGERS_RESEAU` (`llm/providers/logs.py`).
- **Données hors dépôt** : `.wl/`, `results/` et `.env` restent ignorés par git. Un `run_id` reçu de l'utilisateur est validé avant de former un chemin (`dossier_de`, `runner/resume.py`).
- **Déterminisme (AD-20)** : aléa par `ctx.rng` ou graine dérivée, itérations triées, ex æquo départagés par id.
- **Schémas (AD-12)** : `extra="forbid"` ; évolution par champs optionnels avec défaut, sans renommage. Une ancienne Exécution doit rester lisible.
- **Erreurs et langue** : exceptions de `core/errors.py`, pas de `print` ni `sys.exit` hors `cli.py` ; codes de sortie 0 à 4 (§8) ; messages en français, identifiants en anglais.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Un rôle LLM ou son schéma (`llm/roles.py`) | `LLMRole` (`ports/gateway.py`), `llm/providers/fake.py`, §3 ; le schéma entre dans la clé du cache : anciennes réponses repayées |
| Un champ de `LLMRequest` ou une option de provider | `cache_key` (`llm/cache.py`) : y entrer s'il change la réponse, sans modifier les clés des autres modèles |
| La forme d'un verdict | `components/judges/llm.py`, `scoring/panel.py`, `scoring/calibration.py` (`VERDICTS`), `runner/calibrer.py` (écriture et relecture), `report/scores.py`, `report/fraicheur.py`, `core/types.py` |
| Le prompt ou le budget d'un Juge | `_empreinte_requete` (`runner/calibrer.py`) : une calibration partielle n'est plus reprenable |
| Un champ d'Expérience | `Experiment` et `ResolvedExperiment`, `config/resolve.py` (`resolved_dict` : omettre le défaut pour garder l'empreinte), `config/validate.py`, `verifier_reprise`, §4.4 |
| `defaults/models.yaml` ou `ModelEntry` | `catalog_fingerprint` change : les Exécutions antérieures ne se reprennent plus |
| Un statut d'Exécution ou un champ du manifeste | `runner/rundir.py` (`Status`, `reopen_run_dir`), `runner/execute.py`, `deja_terminee`, `report/generer.py`, `report/paquet.py` (`TERMINEES`), codes de `cli.py`, §5 |
| Un attribut de span ou une méthode d'énergie | `measure/tracing.py`, `measure/energy.py`, `llm/gateway.py`, `report/couts.py` (une méthode inconnue y est ignorée), §6 |
| Une Architecture ou ses `Params` | Configuration dans `experiments/mini-test.yaml`, `query_params` exact (sinon index périmé servi), suite de conformité |
| La sortie d'un Parser | son attribut `version` : il invalide `parse_cache` et la clé d'index |
| Une colonne CSV ou une grandeur du Rapport | §7, `report/` ; `measured` et `estimated` jamais additionnés, coûts factices dans `cost_eur_fake` |
| Une commande ou une option `wl` | aide en français, codes de sortie, §8, `docs/guide-testeur.md` |

## 3. Tests exclus de la boucle rapide

- `addopts` exclut `real_api` et `real_local` et bloque les sockets. `slow` est déclaré mais ni exclu ni utilisé : le poser n'écarte rien.
- `real_api` (payant, clé requise) : `uv run --no-sync pytest -q -m real_api tests/real/test_sm4.py` et `uv run --no-sync pytest -q -m real_api tests/unit/llm/test_providers.py`.
- `real_local` (Ollama, embedder installé) : `uv run --no-sync pytest -q -m real_local tests/unit/llm/test_providers.py tests/unit/components/test_sentence_transformers.py`.
- Ne pas les lancer en revue sans accord : dire quel test réel le changement rend nécessaire. Sur toute la suite, `-m real_*` fait échouer les sentinelles de `test_garde_fous.py`, par construction.
- Inclus par défaut mais facile à oublier en test ciblé : `uv run --no-sync pytest -q tests/conformance tests/e2e tests/unit/test_garde_fous.py`.
- Statique : `uv run --no-sync ruff check .` et `uv run --no-sync pyright` ; import-linter passe par `test_garde_fous.py`, qui attend exactement 5 contrats.

## 4. Concurrence et état partagé

- **`run.lock`** : une seule Exécution par `WL_HOME`, verrou pris avant toute écriture dans `runs/<run_id>/` et libéré dans tous les cas. Un contexte `execution=False` (`wl calibrer`, `wl questions …`) ne le prend pas : il n'écrit ni index ni fichier d'Exécution partagé (`calibration*` excepté).
- **`recover_orphans=True`** seulement sous `run.lock` ; les réservations `hors_execution` ne sont jamais récupérées.
- **SQLite** : toute écriture de données passe par `transaction()` (`BEGIN IMMEDIATE`), lecture du solde comprise ; pas d'appel réseau dans une transaction.
- **JSONL en ajout seulement** : jamais réécrits, la dernière ligne d'une clé fait foi, ligne tronquée tolérée (`core/jsonl.py`). Exception : `calibration_verdicts.jsonl` (`fsync` par ligne, ligne complète illisible refusée).
- **Fichiers remplacés** (manifeste, calibration, questions) : fichier temporaire puis `replace`. Un index se construit dans `.tmp-<clé>` puis `os.replace` ; `update` ne modifie pas l'ancien dossier.
- **Reprise** : seules les clés absentes ou à refaire sont rejouées, sans double paiement ni doublon effectif ; vérifier l'arrêt à chaque étape (plafond, Ctrl+C, crash).
- **`Context` est mutable** (`config_id`, `condition`, `tier`, `phase`, Poste) : le fixer avant l'appel et le restaurer ensuite, car les spans et la clé de cache isolée en dépendent. Code applicatif à un seul fil (AD-11).

## 5. Hygiène des tests

- Ni réseau, ni LLM réel, ni lecture de `.env` : profil `test`, `FakeProvider`, transports factices. Un test qui dépend d'une clé la pose ou la retire par `monkeypatch`.
- État isolé : fixture `wl_home` ou `tmp_path`, jamais `./.wl`. `minicorpus` est partagé par toute la session : ne pas le modifier.
- Scénariser le Faux LLM avant de créer le `Context`, qui choisit alors un cache jetable. Horloge, `sleep` et `timer` s'injectent.
- Chaque critère d'acceptation a un test qui échoue sans le changement, chemins d'erreur compris : code de sortie, fichiers laissés sur disque, nombre d'appels, coût.
- Un test existant assoupli, sauté ou supprimé doit être justifié ; un `skip` ne doit pas masquer une régression.
- Le changement reste dans sa story ; les sections touchées de `contracts.md` et la spec de la story sont à jour, et les vérifications non exécutées sont signalées.
