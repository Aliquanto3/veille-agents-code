# REVIEW.md : à vérifier sur tout changement

Autorité : `decisions.md`, puis `ARCHITECTURE-SPINE.md` (AD-n), tous deux sous `_bmad-output/planning-artifacts/`. Une seule story par changement (`CLAUDE.md`).
Un constat cite `fichier:ligne`, un scénario d'échec concret et la règle violée.

## 1. Invariants non négociables

- **Couches (AD-1)** : core < net, budget < inference, index, mcp, mistral < harness, judge < pipelines < cli, app. Aucun import vers le haut ni entre paquets d'une même couche, import local compris. Deux pipelines échangent des artefacts, jamais des appels.
- **Runtime léger (AD-2)** : aucune bibliothèque lourde (`LOURDS` dans `tests/test_architecture.py`) atteignable depuis core, net, budget, inference, index, mcp, harness ou app, même transitivement.
- **Claude hors des Données d'entraînement (AD-3)** : `anthropic` seulement dans `judge/`, `mistralai` seulement dans `mistral/` ; `data` et `train` n'importent jamais `judge` et n'utilisent aucun verdict. Aucun exemple de réponse dans `config/prompts/`.
- **Lectures contrôlées (AD-24)** : `data` et `train` lisent par `core.artefacts` (`lire`, `lire_texte`, `ouvrir_sqlite_lecture`). Élargir `chemin_autorise` est une décision d'architecture. `eval/` ne leur est visible que par l'API anti-fuite de `core.items`.
- **Réseau (AD-4)** : tout client HTTP vient de `slmsp.net` ; profil `aucun` pendant l'évaluation ; aucune publication (`push_to_hub`, `upload_*`, `create_repo`…).
- **Budget (AD-5)** : chaque tentative payante réserve d'abord son pire cas, relances comprises (`max_retries=0` dans les SDK). Tarif inconnu = erreur, jamais de valeur par défaut.
- **Secrets (AD-22)** : lus par `core.secrets`, jamais mis dans `os.environ`, un message, un journal ou un artefact. Un sous-processus reçoit `env_sous_processus()` (ou `env_outil()` pour un outil de benchmark).
- **Confidentialité (AD-14, AD-23)** : une Tâche de rédaction n'a aucun outil et n'émet aucune requête (`tests/harness/test_document_temoin.py`) ; le journal technique ne contient jamais le texte saisi.
- **Immuabilité (AD-21)** : ni suppression ni réécriture d'un artefact ; `run.json` est écrit une fois, le statut s'ajoute dans `etat.jsonl`. Une version gelée sous `eval/jeu/` ne change pas.
- **Statut honnête (AD-25)** : un résultat partiel, sauté ou obtenu avec une doublure ne sort jamais `complet` ou `ok` sans motif visible.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Un paquet de `src/slmsp/` | `COUCHES` et `PAQUETS_RUNTIME` de `tests/test_architecture.py` ; une règle ajoutée exige un cas dans `CAS_FAUTIFS` |
| Un import banni ou une dépendance | `TID251` et extras de `pyproject.toml`, `CAS_RUFF`, `tests/test_pyproject.py`, `uv.lock` ; conflit `fetch` / `train` |
| Une sous-commande | `SOUS_COMMANDES` (`cli/__init__.py`) et `tests/test_cli.py` ; `slmsp --help` n'importe aucun module de commande |
| Une erreur métier | Sous-classe de `SlmspError` avec `code_sortie` ; codes 0 à 5 et `tests/core/test_erreurs.py` |
| Un TOML de `config/` | Modèle `ModeleConfig` (clé inconnue refusée), son chargeur et les tests qui lisent le fichier réel ; aucun seuil, hôte ou modèle codé en dur |
| Un schéma de `core/schemas/` | `schema_version`, producteurs, lecteurs, relecture des fichiers déjà versionnés sous `runs/` et `eval/` |
| `config/outils-mcp.toml` | Empreinte `tools_list_sha256` des cassettes, `OUTILS_RD` (`core/items.py`), Harnais, Générateur, `train/rendu.py` |
| `config/taches.toml` ou `prompts/taches/` | `harness/taches/`, `core/gabarits.py`, `harness.prompts.construire_messages` (seul constructeur de prompts), évaluation, benchmark de traduction |
| Un évènement de `core/evenements.py` ou un port | CLI `ask`, `harness`, `inference/client.py`, `mcp`, `evaluation/generation.py`, moteurs de benchmark, `tests/harness/factices.py` |
| `core/texte.py` | Incrémenter `VERSION_TEXTE` ; bibliothèque standard seulement ; effets sur les scores, l'anti-fuite et `eval/outils/` |
| Item, grille ou prompt du Juge | Clé `cle_verdict` (`judge/cache.py`) : un changement fait repayer des verdicts ; SHA du manifeste gelé |
| Un benchmark ou un moteur | `config/benchmarks/<nom>.toml` (nom = fichier), `MOTEURS`, `fetch benchmarks` ; import lourd paresseux ; l'orchestrateur ne connaît que les moteurs |
| Un chemin produit | `.gitignore` et `tests/test_gitignore.py` ; `verifier_espace` au-delà de 1 Go ; `SLMSP_MODELS_DIR` et `SLMSP_VENDOR_DIR` |

## 3. Tests exclus de la boucle rapide

Par défaut, `addopts` applique `-m "not reseau and not gpu and not lent"`. Un `-m` en ligne de commande **remplace** ce filtre : une suite verte ne prouve rien sur ces tests, le relecteur dit lesquels n'ont pas tourné.

- Contrôle rapide (ruff, format, architecture) : `uv run --no-sync python outils/controle_rapide.py`
- `lent` (vrais modèles, llama.cpp, Index) : `uv run --no-sync pytest -q -rs -m "lent and not gpu and not reseau" <chemins>`. Concerne `inference`, `harness`, `indexation`, `evaluation`, `train`, `cli/test_ask.py`. Selon le test : `SLMSP_VENDOR_DIR`, `SLMSP_MODELS_DIR`, `SLMSP_INDEX_RACINE`, `SLMSP_RACINE_REELLE`.
- `gpu` : `uv run --no-sync pytest -q -rs -m gpu tests/train`. Le test `gpu` de `tests/benchmarks/test_lm_eval.py` se saute toujours : exécution réelle à la main.
- `reseau` : `uv run --no-sync pytest -q -rs -m "reseau and not payant" tests/fetch tests/mcp`, seulement si l'accès réseau est autorisé.
- `payant` (déclaré dans les `conftest.py` de `judge` et `evaluation`) : API réelles et budget réel de la machine. **Jamais en revue** ; `-m reseau` seul les sélectionne aussi.
- Sauts silencieux : `importorskip` (`mistralai`, `anthropic`, `duckdb`, `pyarrow`, `sacrebleu`…) et sources absentes (`SLMSP_EVAL_SOURCES`). Lire les motifs avec `-rs`.

## 4. Concurrence et état partagé

- `SLMSP_VAR_DIR` est commun à toutes les copies de travail : `budget.sqlite`, `verdicts.sqlite`, journaux, `gpu.lock`, `pids/`. Un changement de schéma y migre les bases existantes sans perdre de ligne.
- **Verrou GPU** : tout usage CUDA passe par `verrou_gpu()`. Il n'est pas réentrant : si l'appelant le détient, `ServeurLlama` reçoit `prendre_verrou_gpu=False`. Vérifier sa libération sur exception et sur Ctrl+C.
- **SQLite** : `ouvrir_sqlite` (WAL, attente de 30 s), une connexion par opération, `BEGIN IMMEDIATE` dès qu'une écriture dépend d'une lecture. Aucune transaction ouverte pendant un appel réseau.
- **JSONL** : un seul écrivain par fichier, aucun verrou entre processus ; passer par `ajouter_jsonl`, qui isole une ligne tronquée.
- **Écritures** : création exclusive (`Run.ecrire`), ou `.part` puis renommage pour un gros fichier. Un `.part` ou un fichier existant n'est pas écrasé.
- **Reprise (AD-26)** : ni doublon, ni nouveau paiement d'une réponse au journal ou au cache ; `batch_id` persisté avant toute attente.
- **Processus** : llama.cpp se lance par `inference.processus` (Job Object, `pids/`) ; on ne tue jamais sur le seul PID, qui peut être recyclé.
- **Threads** : l'état de `ModeSonde`, `OutilsParesseux` et des journaux en mémoire reste sous leur `_verrou`.

## 5. Hygiène des tests

- Aucun réseau ni LLM réel : ne pas contourner `_garde_reseau` ni `_var_dir_temporaire` (`tests/conftest.py`). La garde ne couvre pas les sous-processus : leur donner un outil factice.
- Chaque correctif a un test qui échoue sans lui. Tester aussi le refus, l'interruption et la reprise, pas seulement le cas nominal.
- Écrire sous `tmp_path`, jamais dans `runs/`, `eval/` ou `data/` du dépôt ; `eval/calibrage/` est en lecture seule.
- État global (`os.environ`, `_ENREGISTRES`, attributs de module) modifié par `monkeypatch` seulement.
- Fixtures d'entraînement manifestement factices (`"<réponse-factice-1>"`) : jamais de contenu réaliste, jamais de vraie clé.
- Marqueur obligatoire pour tout test lent, GPU ou réseau (`--strict-markers`) ; un `skip` porte un motif qui dit quoi définir.
- Horloge injectée plutôt que `sleep` ; encodage UTF-8 explicite ; pas de dépendance à l'ordre des tests ni à la date du jour.
- Une assertion affaiblie, un test supprimé ou un nouveau `skip` se justifie dans le changement.
