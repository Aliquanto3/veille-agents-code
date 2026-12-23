# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Sources : `ARCHITECTURE-SPINE.md` (AD-n, sous `_bmad-output/planning-artifacts/architecture/`), `CLAUDE.md`, le code et les tests. Un écart à un AD se signale, il ne se justifie pas dans le diff.

## 1. Invariants non négociables

- **Couches (AD-1)** : un paquet n'importe que des couches strictement inférieures, jamais un voisin de même couche, y compris par import local. La table est `COUCHES` dans `tests/test_architecture.py` ; ne pas l'assouplir pour faire passer un import.
- **Runtime léger (AD-2)** : `core`, `net`, `budget`, `inference`, `index`, `mcp`, `harness`, `app` n'atteignent aucune bibliothèque de `LOURDS`, même transitivement.
- **Données d'entraînement (AD-3, AD-24)** : `anthropic` seulement dans `judge/` ; `data` et `train` n'importent pas `judge` et ne lisent que par `core.artefacts`. Aucun exemple, dialogue ni réponse type dans un prompt (`core/gabarits.py`).
- **Réseau (AD-4)** : tout client HTTP vient de `slmsp.net` (`trust_env=False`, sans relance, chaque saut recontrôlé). Client MCP seulement dans `slmsp/mcp/`, avec `http_client=`. Aucune publication (`push_to_hub`, `upload_*`, `create_repo`).
- **Texte collé (FR-38, AD-14)** : `outils_autorises` reste vide hors RD ; un traitement de rédaction ne reçoit ni outil, ni Mode, ni recherche (`harness/service.py`).
- **Confidentialité** : aucun texte saisi dans un journal ou un évènement `Erreur` ; `_journaliser` masque `textes_saisis` et omet les variables locales. Tout nouveau log ou message d'exception est à contrôler.
- **Secrets (AD-22)** : jamais dans `os.environ`, un artefact ou un log ; sous-processus lancés avec `env_sous_processus()`. `.env` n'est jamais lu par un test.
- **Prompts (AD-7)** : seul `harness.prompts.construire_messages` compose un prompt ; elle reste pure (aucune lecture de fichier, entrée non modifiée).
- **Harnais sans état (AD-14)** : l'appelant garde la conversation ; erreurs de l'appelant levées dès `repondre`, erreurs d'exécution rendues en `Erreur` ; flux clos par un seul `Fin` ou `Erreur`. Le texte généré n'est pas réécrit : une URL inconnue est signalée dans `Fin.urls_inventees`.
- **Immuabilité (AD-11, AD-21)** : aucun artefact de `runs/`, `index/` ou jeu gelé n'est réécrit ni supprimé ; `eval/calibrage/` est en lecture seule.
- **Budget (AD-5)** : une réservation au pire cas avant chaque tentative payante, `max_retries=0` dans les SDK, tarif inconnu = erreur.
- **Réglages (AD-22)** : seuils, hôtes, modèles et tarifs vivent dans `config/*.toml`, validés par un `ModeleConfig` (`extra="forbid"`).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Un paquet de `src/slmsp/` | `COUCHES`, `PAQUETS_RUNTIME` ; règles `TID251` de `pyproject.toml` et cas fautifs du test d'architecture |
| Une dépendance | Extra adéquat, `LOURDS` (`test_architecture.py` et `test_pyproject.py`), `uv.lock` |
| Un module de `harness/taches/` | `MODULES_TRAITEMENT`, `REPLIS_TRAITEMENT` ; un module nouveau prend effet dès qu'il existe : revoir les tests de repli et d'indisponibilité de `test_service.py` |
| `config/taches.toml` ou un prompt | `CODES_TACHES`, `CODES_AVERTISSEMENT`, `version` du prompt, `PROMPTS_ATTENDUS` et emplacements figés de `test_taches.py` |
| Une clé d'entrée de Tâche | `EMPLACEMENTS`, `ORDRE_CLES`, `LIBELLES_CLES`, `CLES_CONTENU`, `CLES_OPTIONS`, docstring de `prompts.py`, `core.items.vers_requete` |
| Un évènement de `core/evenements.py` | Union `Evenement`, `_TYPES_EVENEMENTS` (`service.py`), `diffuser` (qui refuse tout type inattendu du modèle) |
| Plusieurs appels au modèle dans une Tâche | Un seul `Fin` émis, `raison` et `usage` finaux, contexte du modèle, fermeture des flux, URL vérifiées contre `textes_saisis` |
| Un port de `core/ports.py` | Adaptateurs, doublures de `tests/harness/factices.py`, `test_ports.py` |
| Les outils MCP | `config/outils-mcp.toml` et son `tools_list_sha256`, `OUTILS_AUTORISES`, sa copie `OUTILS_RD` (`core/items.py`), cassettes, manifeste gelé |
| Un schéma de `core/schemas/` | `schema_version`, lecture des fichiers existants |
| Une table SQLite | `VERSION_SCHEMA` / `user_version` : une base d'une autre version est refusée, aucune migration n'existe |
| Prompt, grille ou schéma du Juge | La clé de `cle_verdict` change : les verdicts déjà payés sont redemandés |
| Le nom du cache des verdicts | Écart existant : `verdicts.sqlite` (`judge/cache.py`) contre `cache-verdicts.sqlite` (`core/artefacts.py`) ; seule la liste d'accès protège le vrai fichier |

## 3. Tests exclus de la boucle rapide

`pyproject.toml` impose `-m "not reseau and not gpu and not lent"` ; un `-m` en ligne de commande **remplace** ce filtre. `integration` et `payant`, déclarés dans des `conftest.py`, n'y figurent pas : toujours les doubler de `lent` ou de `reseau`.

- Boucle rapide : `uv run --no-sync pytest -q <chemins>` ; style : `uv run --no-sync ruff check` et `uv run --no-sync ruff format --check`.
- Vrais modèles : `uv run --no-sync pytest tests/harness tests/inference -m integration -s -rs`, avec `SLMSP_VENDOR_DIR`, `SLMSP_MODELS_DIR` et, pour le Harnais, `SLMSP_INDEX_RACINE`.
- Index réel : `uv run --no-sync pytest tests/indexation -m lent -s -rs`, avec `SLMSP_RACINE_REELLE`.
- Réseau : `uv run --no-sync pytest -m "reseau and not payant" -rs`. Un simple `-m reseau` inclut le Juge payant.
- Payant : `tests/judge/test_claude_reel.py -m "reseau and payant"` débite le registre réel ; jamais lancé en revue.
- Si le diff touche un chemin couvert seulement par ces tests, le compte rendu dit s'ils ont été lancés ou **sautés** : ils se sautent quand un binaire, un modèle ou l'Index manque.

## 4. Concurrence et état partagé

- `SLMSP_VAR_DIR` est commun à tous les processus et worktrees de la machine : budget, verdicts, journal des requêtes, `gpu.lock`, `pids/`.
- **SQLite** : ouvrir par `core.var.ouvrir_sqlite` (WAL, 30 s), une connexion par opération. Un contrôle suivi d'une écriture tient dans une même transaction `BEGIN IMMEDIATE` ; aucun appel réseau ou modèle pendant la transaction.
- **GPU** : toute charge CUDA prend `verrou_gpu()`, non réentrant dans un processus ; l'appelant qui le détient passe `prendre_verrou_gpu=False`.
- **Fichiers** : création exclusive (`"xb"`) ou ajout ; `ajouter_jsonl` ne pose aucun verrou, donc un seul écrivain par fichier. `pids/<pid>.json` passe par `os.replace`.
- **Sous-processus llama.cpp** : par `inference.processus` (Job Object, `pids/`) ; identité = PID **et** date de création.
- **Lots payants** : persistés avant soumission, relus avant toute relance (`lots_ouverts`).
- **Caches de processus** : `traitement` est sous `functools.cache` ; tout nouveau cache global doit pouvoir être vidé en test.
- **Générateurs** : un flux abandonné ferme le flux du modèle (`close` dans un `finally`). Pas d'état de requête sur `AssistantService` ; `IndexLocal.classer` garde un tampon par appel.

## 5. Hygiène des tests

- Garde réseau et `SLMSP_VAR_DIR` temporaire sont automatiques (`tests/conftest.py`) : ne pas les contourner, ni capturer la variable à l'import. Écritures sous `tmp_path` seulement.
- Aucun LLM ni API réels : `FakeLlm`, `FakeEmbedder`, `FakeVectorStore`, `transport_interne` ; les espions `Spy*` prouvent l'absence d'appel.
- Textes factices manifestement artificiels (`mots(n, graine)`, `<texte-factice-1>`), jamais de réponse réaliste rédigée (D1.1).
- Chaque règle ajoutée a son cas fautif ; le test échoue sans le changement. Un test existant modifié ou retiré est justifié par la story, pas par le confort.
- `importorskip` masque les extras absents (`anthropic`, `duckdb`, `pyarrow`, `huggingface_hub`) : lire les sauts avec `-rs` avant de conclure « tout passe ».
- Temps, hasard et ordre maîtrisés : graine fixe, horloge remplacée, pas d'attente arbitraire ; processus lancés arrêtés en fin de test.
- Fichiers en UTF-8 et LF (`.gitattributes`), encodage explicite : les empreintes SHA-256 en dépendent.
- Périmètre : une seule story par changement ; ce qui dépasse est signalé, pas implémenté (`CLAUDE.md`).
