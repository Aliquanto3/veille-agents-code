# REVIEW.md : à vérifier sur tout changement

Références : `AD-n` = `_bmad-output/planning-artifacts/architecture/…/ARCHITECTURE-SPINE.md` ; `D1` = `_bmad-output/planning-artifacts/decisions.md`, qui prime.

## 1. Invariants non négociables

- **Périmètre** : une seule story ; signaler tout ajout hors périmètre (`CLAUDE.md`). PRD, SPEC, grille, décisions et architecture ne se modifient pas dans une story (`consignes-sous-agents-nuit.md`).
- **Couches (AD-1)** : `core` < `net`, `budget` < `inference`, `index`, `mcp`, `mistral` < `harness`, `judge` < pipelines < `cli`, `app`. Aucun import entre paquets d'une même couche, même local à une fonction. Les pipelines n'échangent que des artefacts.
- **Runtime léger (AD-2)** : ni `torch`, ni `transformers`, ni SDK d'API, ni `duckdb`/`pyarrow` atteignables, même par transitivité, depuis `core`, `net`, `budget`, `inference`, `index`, `mcp`, `harness`, `app`.
- **Aucune Donnée d'entraînement issue de Claude (D1, AD-3)** : ni exemple, ni amorce, ni few-shot dans un gabarit, ni verdict servant à filtrer. `anthropic` reste dans `judge/`, `mistralai` dans `mistral/` ; `_JETON` et `_appeler` ne sortent pas du Générateur.
- **Lectures de `data` et `train` (AD-24)** : seulement par `core.artefacts` (`lire`, `lire_texte`, `ouvrir_sqlite_lecture`, `chemin_autorise`). Élargir la liste d'accès est une décision d'architecture, pas un correctif. Un chemin confié à une bibliothèque tierce (`from_pretrained`…) échappe au test AST : le relire à la main.
- **Réseau (AD-4)** : clients HTTP créés par `slmsp.net` seulement, `http_client=` obligatoire pour MCP, profil `aucun` au banc. Aucune publication : `push_to_hub=False`, `report_to="none"`.
- **Budget (AD-5)** : réservation au pire cas avant chaque tentative payante, relances comprises. Tarif inconnu = erreur, jamais de valeur par défaut.
- **Secrets (AD-22)** : jamais dans `os.environ`, un artefact, un log ou un message d'erreur ; sous-processus lancés avec `env_sous_processus()`. `charger_toml` ne cite jamais la valeur fautive.
- **Confidentialité** : le journal des requêtes garde ses 8 colonnes, sans URL complète ni corps (`net/journal.py`). Une Tâche de rédaction n'a aucun outil et n'émet aucune requête (`test_document_temoin.py`).
- **Immuabilité (AD-21, D1)** : aucun run, checkpoint, jeu gelé ou version de données supprimé ni réécrit ; `save_total_limit` jamais défini. Un résultat partiel, bloqué ou simulé porte un statut honnête, pas `complet` (AD-25).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| un paquet de `src/slmsp/` | `COUCHES` dans `tests/test_architecture.py` ; une règle nouvelle exige un cas dans `CAS_FAUTIFS` |
| un import banni ou un SDK | `banned-api` et `per-file-ignores` de `pyproject.toml`, et `CAS_RUFF` |
| une dépendance | le bon extra, `uv.lock`, `test_pyproject.py` ; `fetch` et `train` sont en conflit déclaré |
| un schéma de `core/schemas/` | `schema_version`, tous les lecteurs et écrivains, la relecture des artefacts déjà versionnés sous `runs/` et `eval/` |
| une table SQLite | `VERSION_SCHEMA`, migration sans perte des bases existantes (modèle : `mistral/journal.py`) |
| une clé de `config/*.toml` | le modèle pydantic (`extra="forbid"`), les TOML écrits par les tests ; aucun seuil en dur |
| `config/budgets.toml` | un plafond modifié exige un nouveau `campagne_id`, sinon le registre refuse de s'ouvrir |
| `config/outils-mcp.toml` | empreinte `tools_list_sha256` des cassettes, Générateur, Harnais, SHA des manifestes |
| `harness/prompts.py`, `config/prompts/taches/` | entrée commune à l'inférence, à l'évaluation et à `data build` (comparé octet par octet) ; ne pas composer de prompt ailleurs |
| `core/texte.py`, `data/extraction.py`, `train/masque.py` | incrémenter `VERSION_TEXTE` (et son empreinte de test), `VERSION_EXTRACTEUR`, `VERSION_MASQUE` |
| `core/items.py` | lecteur unique : évaluation, Juge et anti-fuite en dépendent |
| grille, prompt ou schéma du Juge | la clé `cle_verdict` change : verdicts à repayer |
| config résolue ou `invariants` d'un Run | `--reprendre` exige une config identique ; `verifier_campagne` compare aux runs existants |
| une erreur ou une commande CLI | dériver de `SlmspError` avec son `code_sortie` (0 à 5) ; `SOUS_COMMANDES`, imports lourds différés |
| un nouveau fichier produit | `.gitignore` et `test_gitignore.py` (sous `data/train/`, seul `train.jsonl` est ignoré) ; `verifier_espace` au-delà de 1 Go |

## 3. Tests exclus de la boucle rapide

Par défaut : `-m "not reseau and not gpu and not lent"` (`pyproject.toml`). Un `-m` en ligne de commande remplace ce filtre. Si le changement touche un chemin couvert seulement par ces tests, demander leur résultat ou la mention « non lancé ».

- Contrôle rapide (ruff, format, architecture ; pas la suite) : `uv run --no-sync python outils/controle_rapide.py`
- Suite par défaut : `uv run --no-sync pytest -q --tb=line -p no:warnings`
- `lent` (vrais binaires, modèles, Index) : `uv run --no-sync pytest -q -rs -m "lent and not gpu" <chemins>` ; `integration` est un sous-ensemble de `lent`.
- `gpu` : `uv run --no-sync pytest -q -rs -m gpu tests/train`
- `reseau` : `uv run --no-sync pytest -q -m "reseau and not payant" <chemins>`. **`-m reseau` seul sélectionne aussi les tests `payant`.**
- `payant` (`test_claude_reel.py`, `test_second_reel.py`, `test_notation_reel.py`) : jamais lancé par un relecteur ; réservé à l'orchestrateur.
- **Sauts silencieux** : sans l'extra `data` ou `judge`, `importorskip` saute des fichiers entiers, dont `tests/data/test_verrous_ad3_pipeline.py`. Lire les sauts avec `-rs` : une suite verte ne prouve pas ces verrous.

## 4. Concurrence et état partagé

- `SLMSP_VAR_DIR` est commun à tous les worktrees de la machine : budget, verdicts, journaux, `gpu.lock`, `pids/`. Y changer un format touche les autres copies de travail.
- **`gpu.lock`** : pris par toute commande CUDA et par `measure`. Non réentrant : un `ServeurLlama` CUDA lancé sous verrou reçoit `prendre_verrou_gpu=False`. Une vérification faite avant le verrou se refait dessous (`train/run.py`).
- **SQLite** : `ouvrir_sqlite` (WAL, 30 s), une connexion par opération, fermée ; lecture puis écriture dans une même transaction `BEGIN IMMEDIATE`. Aucun appel réseau dans la transaction.
- **JSONL** : un seul écrivain par fichier, aucun verrou entre processus. `run.json` est écrit une fois ; le statut s'ajoute dans `etat.jsonl`.
- **Reprise (AD-26)** : interrompre à chaque étape ne doit ni repayer, ni dupliquer, ni écraser. `batch_id` persisté avant l'attente ; checkpoint ou adaptateur incomplet non pris pour complet.
- **Processus** : llama.cpp lancé par `inference` seulement (Job Object, `pids/`). Libération du verrou, du serveur et des fils d'exécution aussi en cas d'exception.
- **Caches en mémoire** (`_CACHE` de `mcp/outils.py`, `_empreintes_verifiees` de `inference/serveur.py`) : vérifier la clé d'invalidation et l'isolement entre tests.

## 5. Hygiène des tests

- Ni réseau, ni LLM réel, ni lecture de `.env`. Ne pas contourner les fixtures automatiques de `tests/conftest.py` (garde réseau, `SLMSP_VAR_DIR` temporaire).
- Écrire sous `tmp_path` en passant `racine=` : rien dans `runs/`, `data/`, `eval/` ou `models/` du dépôt.
- Données d'entraînement factices et visiblement artificielles (`<réponse-factice-1>`), jamais de contenu réaliste (D1).
- Un correctif arrive avec un test qui échoue sans lui ; un refus se teste avec son type d'erreur et l'absence d'effet (rien d'écrit, rien de réservé).
- Une doublure (`PileFactice`, faux SDK) ne prouve pas l'API réelle : vérifier noms et arguments contre la version épinglée.
- Marqueurs déclarés (`--strict-markers`) ; `integration` et `payant` le sont dans les `conftest.py` de dossier. Un test réel porte `lent`, `gpu` ou `reseau`, sinon il entre dans la boucle rapide.
- Import en mode `importlib` : pas d'import de `conftest`, partager par fixtures. Horloge et délais injectés plutôt que `sleep`.
- Aucun test affaibli, sauté ou supprimé pour passer au vert, ni empreinte figée mise à jour sans incrément de version.
