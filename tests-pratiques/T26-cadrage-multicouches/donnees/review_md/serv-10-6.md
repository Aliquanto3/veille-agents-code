# REVIEW.md : à vérifier sur tout changement

Sources : `ARCHITECTURE-SPINE.md` (AD-n, sous `_bmad-output/planning-artifacts/architecture/`), `pyproject.toml`, `src/slmsp/`, `tests/`. Contrôle minimal : `uv run --no-sync python outils/controle_rapide.py` (ruff, format, architecture).

## 1. Invariants non négociables

- **Couches (AD-1)** : core < net, budget < inference, index, mcp, mistral < harness, judge < pipelines < cli, app. Aucun import vers le haut ni entre paquets de même couche, même local à une fonction. Les pipelines n'échangent que des artefacts.
- **Runtime léger (AD-2)** : aucune bibliothèque de `LOURDS` (`tests/test_architecture.py`) n'est atteignable depuis core, net, budget, inference, index, mcp, harness ou app, même transitivement.
- **Données d'entraînement (AD-3)** : rien de produit par Claude (texte, amorce, exemple, verdict) n'y entre. `data` et `train` n'importent jamais `judge` ; `_JETON` et `_appeler` ne sortent pas de `mistral`.
- **Lectures de `data` et `train` (AD-24)** : seulement par `core.artefacts` (`lire`, `lire_texte`, `ouvrir_sqlite_lecture`). Élargir `chemin_autorise` est une décision d'architecture, pas un correctif.
- **Réseau (AD-4)** : client HTTP créé par `slmsp.net` seulement, `anthropic` importé dans `judge/`, `mistralai` dans `mistral/`. Aucune publication : `push_to_hub=False`, `report_to="none"`.
- **Secrets (AD-22)** : lus par `core.secrets`, jamais placés dans `os.environ`, un log ou un artefact. Les sous-processus d'outils reçoivent `env_sous_processus()`.
- **Confidentialité (AD-23)** : le journal technique ne contient jamais le texte saisi par l'Agent. Les Tâches de rédaction n'ont aucun outil et n'émettent aucune requête (AD-14).
- **Immuabilité (AD-21)** : aucun artefact écrasé ni supprimé, `save_total_limit` jamais défini, version gelée sous `eval/jeu/` jamais modifiée.
- **Budget (AD-5)** : réservation au pire cas avant chaque tentative payante ; un tarif inconnu est une erreur, sans valeur par défaut.
- **llama.cpp (AD-6)** : lancé par `inference.serveur` seulement, au tag et aux SHA-256 de `config/llamacpp.toml`.
- **Configuration (AD-22)** : seuils, hôtes, modèles et tarifs dans `config/*.toml`, validés par un modèle qui refuse les clés inconnues.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| un schéma de `core/schemas/` | `schema_version`, producteurs et lecteurs, artefacts déjà écrits, `compare/chargement.py` |
| le type, les parents, le statut ou les fichiers d'un run | `compare/chargement.py` (runs `complet`, lien export → train par `parents`), `evaluation/modele_ref.py` (`ft:<export_run_id>`, `modele_ref = base:<slug>`, `modele-<quantification>.gguf`) |
| un paquet de `src/slmsp/` | `COUCHES` et `PAQUETS_RUNTIME` dans `tests/test_architecture.py` |
| une règle d'architecture | un cas dans `CAS_FAUTIFS`, `TID251` dans `pyproject.toml`, `CAS_RUFF` |
| une sous-commande | `SOUS_COMMANDES` (`cli/__init__.py`), `ATTENDUES` (`tests/test_cli.py`), `enregistrer()`, codes de sortie 0 à 5 |
| `pyproject.toml` | `uv.lock`, `tests/test_pyproject.py`, conflit `fetch`/`train`, torch dans `train` seul |
| `config/outils-mcp.toml` | `tools_list_sha256` des cassettes, Générateur Mistral, `data`, `train/rendu.py`, gel du jeu |
| `config/modeles/<slug>.toml` | serveur, `fetch`, `modele_ref.py`, rendu d'entraînement (`chat_template_kwargs`, template forcé) |
| `harness.prompts` ou `config/prompts/` | entrée identique à l'entraînement et à l'inférence (AD-7), SHA consignés, `core/gabarits.py` |
| `train/rendu.py` ou `train/masque.py` | `VERSION_MASQUE`, comparabilité de la campagne, `variante_unsloth.py` |
| l'emplacement d'une sortie | `.gitignore` et `tests/test_gitignore.py`, `racine_ecriture()`, `verifier_espace` au-delà de 1 Go |
| une base SQLite | `VERSION_SCHEMA`, `user_version`, migration des bases existantes |

## 3. Tests exclus de la boucle rapide

`addopts` exclut `reseau`, `gpu`, `lent` et `ui`. Un `-m` en ligne de commande **remplace** ce filtre : exiger la commande lancée et le nombre de tests passés et sautés.

- `lent` : `uv run --no-sync pytest -q -m "lent and not gpu" <chemins>`. Selon le test : `SLMSP_MODELS_DIR`, `SLMSP_VENDOR_DIR`, `SLMSP_INDEX_RACINE` ou `SLMSP_RACINE_REELLE`.
- `gpu` : `uv run --no-sync pytest -q -m gpu tests/train` (extra `train`, GPU libre).
- `ui` : `uv run --no-sync pytest -q -m ui tests/app/ui` (Playwright et Edge).
- `integration` (vrais binaires et modèles, toujours avec `lent`) : `uv run --no-sync pytest -q -m "lent and integration" <chemins>`.
- `reseau` : `uv run --no-sync pytest -q -m "reseau and not payant" <chemins>`. **Jamais `-m reseau` seul** : il lance aussi les tests `payant` (vraies API) de `tests/judge` et `tests/evaluation`.
- Un extra absent donne un saut (`importorskip`), pas un échec : une suite verte ne prouve rien sur le code sauté.

## 4. Concurrence et état partagé

- **`SLMSP_VAR_DIR`** est commun à toutes les copies de travail : budget, verdicts, journaux Mistral, `gpu.lock`, `pids/`. Rien n'y est remis à zéro.
- **Verrou GPU** : toute charge CUDA tient `verrou_gpu()`. Il n'est pas réentrant : un `ServeurLlama` CUDA lancé sous le verrou exige `prendre_verrou_gpu=False`. `slmsp measure` prend le même verrou, même sur CPU.
- **SQLite** : ouverture par `ouvrir_sqlite` (WAL, 30 s) ; lecture puis écriture dans un même `BEGIN IMMEDIATE`.
- **Runs** : création exclusive (`"xb"`) ou ajout seul. `run.json` n'est jamais réécrit, le statut va dans `etat.jsonl`. Un JSONL n'a qu'un écrivain, sans verrou entre processus. Une reprise saute les éléments déjà faits.
- **GGUF** : écrit en `.part` puis renommé. Un `.part` laissé par un échec bloque la relance sur le même chemin.
- **Processus llama.cpp** : passer par `inference.processus` (Job Object, `pids/`) et arrêter aussi sur exception.
- **Fils** : état commun sous verrou (`app/stockage.py`, `harness/modes.py`, `train/couts.py`). Un appel d'outil hors délai continue dans son fil démon.
- **Caches** : la clé couvre tout ce qui change le résultat (`cle_verdict` : item, sortie, grille, gabarit, schéma, modèle, effort). Les SHA de llama.cpp ne sont vérifiés qu'une fois par processus.

## 5. Hygiène des tests

- Les fixtures autouse de `tests/conftest.py` bloquent le réseau hors boucle locale et isolent `SLMSP_VAR_DIR` : ne pas les contourner. Écrire dans `tmp_path`, jamais dans `runs/`, `eval/` ou `data/`.
- Aucune API ni LLM réels : transports et doublures des `conftest.py`. Aucune lecture de `.env`.
- Données d'entraînement de test : chaînes manifestement factices (`<réponse-factice-1>`) ou aléatoires, jamais un exemple réaliste.
- Import `importlib` : pas d'import direct d'un `conftest.py` ; passer par une fixture ou un module enregistré (`harness_factices`).
- `--strict-markers` : déclarer tout nouveau marqueur et vérifier qu'il est exclu par défaut s'il coûte cher.
- Tester le refus autant que le succès : exception, code de sortie, absence d'écriture, reprise après interruption.
- Pas de délai serré ni d'attente fixe : `test_demarrage_rate_sante` a déjà échoué par intermittence sur machine chargée.
