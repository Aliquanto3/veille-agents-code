# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Source des règles : `ARCHITECTURE-SPINE.md` (AD-n, sous `_bmad-output/planning-artifacts/architecture/`). `decisions.md` prime sur lui. Un constat cite un fichier, une ligne et un scénario d'échec.

## 1. Invariants non négociables

- **Couches (AD-1)** : `core` < `net`, `budget` < `inference`, `index`, `mcp`, `mistral` < `harness`, `judge` < pipelines < `cli`, `app`. Aucun import entre paquets d'une même couche, même local à une fonction : `app` n'importe pas `cli`. L'assemblage partagé vit dans `harness/assemblage.py`.
- **Runtime léger (AD-2)** : rien de ce qu'atteignent `core`, `net`, `budget`, `inference`, `index`, `mcp`, `harness` et `app` n'importe torch, transformers, duckdb, pyarrow, anthropic, mistralai, etc., même transitivement.
- **Réseau (AD-4)** : tout client HTTP vient de `slmsp.net` ; le transport MCP reçoit `http_client=`. L'hôte doit figurer exactement dans la Liste blanche. En hors ligne forcé, aucune requête ne part, sonde comprise. Aucune publication (`push_to_hub`, `upload_*`).
- **Données d'entraînement (AD-3, AD-24)** : aucun contenu de Claude n'y entre, verdicts compris. `data` et `train` n'importent pas `judge` et ne lisent que par `core.artefacts` (`lire`, `lire_texte`, `ouvrir_sqlite_lecture`).
- **Confidentialité (AD-23)** : le texte saisi n'apparaît ni dans un log, ni dans un message d'erreur. Le pont journalise la classe d'exception, pas `str(exc)`, et masque les refus par `harness.service.masquer`.
- **Rédaction sans réseau (AD-14, FR-38)** : une Tâche sans `outils_autorises` n'émet aucune requête.
- **Secrets (AD-22)** : lus par `core.secrets`, jamais mis dans `os.environ` ; tout sous-processus reçoit `env_sous_processus()`.
- **Immuabilité (AD-11, AD-21)** : aucun run, checkpoint ou jeu gelé (`eval/jeu/<v>/`) n'est réécrit ni supprimé.
- **Budget (AD-5)** : réservation au pire cas avant chaque tentative payante ; un tarif inconnu est une erreur.
- **Interface** : CSP `default-src 'self'`, rien d'inline, aucune ressource externe, aucun `innerHTML` ; la WebView ne navigue jamais (`Pont.ouvrir_lien`).
- **Périmètre** : une seule story. Signaler tout ajout qui la dépasse.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| un paquet de `src/slmsp/` | `COUCHES` et `PAQUETS_RUNTIME` dans `tests/test_architecture.py` ; un nouveau paquet sans couche échoue |
| une interdiction d'import | `TID251` et `per-file-ignores` de `pyproject.toml`, règles et cas fautifs de `test_architecture.py` |
| `core/evenements.py` | `cli/ask.py`, `evaluation/generation.py`, `app/pont/conversation.py`, vues JS, `core/schemas/generation.py`, `tests/core/test_evenements.py` |
| un port de `core/ports.py` | adaptateurs réels, `BacASable`, `ModeFixe`, doublures de `tests/harness/factices.py` |
| `harness/assemblage.py` | ses deux clients (`cli` et `app`), ports injectés, fermeture par `ExitStack`, cas hors ligne |
| une méthode du pont | docstring de contrat de `app/pont/__init__.py`, `METHODES_DIRECTES` ou domaine, `pont-client.js`, `pont-factice.js`, `tests/app/test_pont.py` |
| une vue de l'interface | `css/<vue>.css`, `js/vues/<vue>.js`, lien dans `index.html`, liste `VUES` et exception « non disponible » de `test_socle_statique.py`, contrastes |
| une clé de `config/*.toml` | son modèle pydantic (`extra="forbid"`) et les tests qui chargent le vrai fichier |
| `config/taches.toml` ou un prompt | `tests/harness/test_taches.py`, tests du document témoin (Harnais et `app`), prompts sans exemple |
| `config/outils-mcp.toml` | empreinte `tools_list_sha256` des cassettes, SHA des manifestes (AD-8, AD-10) |
| `EntreeJournalRequetes` | `net/journal.py` **et** `app/stockage.py` : colonnes, `VERSION_SCHEMA`, base existante |
| un chemin de données ou d'écriture | `racine_projet()` (lecture seule si gelé) contre `racine_ecriture()` ; `dossier_donnees` de `application.toml` **et** `stockage.dossier_donnees()`, codé en dur |
| une erreur ou un code de sortie | `core/erreurs.py` (codes 0 à 5), `tests/test_cli.py`, `tests/core/test_erreurs.py` |
| une dépendance | extra adéquat, `uv.lock`, conflit `fetch`/`train`, `tests/test_pyproject.py` |

## 3. Tests exclus de la boucle rapide

`addopts` exclut `reseau`, `gpu`, `lent` et `ui` : une suite verte ne dit rien d'eux. Si le changement touche leur zone, exiger leur résultat ou la mention « non lancé ».

- Contrôle rapide (ruff, format, architecture) : `uv run --no-sync python outils/controle_rapide.py`
- Interface (Edge et Playwright), dès que `app/ui/` ou le contrat du pont change : `uv run --no-sync pytest -q -m ui tests/app/ui`
- Lents locaux (llama-server, Index) : `uv run --no-sync pytest -q -m "lent and not gpu and not reseau" <chemins>`
- GPU : `uv run --no-sync pytest -q -m gpu <chemins>`
- `-m reseau` : jamais en revue ; `tests/judge/*_reel.py` et `tests/evaluation/test_notation_reel.py` visent les Juges réels, donc payants.
- Lire les `skipped` (`-rs`) : extra absent (`importorskip`), Edge, modèle ou Index manquants (`SLMSP_MODELS_DIR`, `SLMSP_VENDOR_DIR`, `SLMSP_INDEX_RACINE`). Un test sauté n'est pas un test passé.

## 4. Concurrence et état partagé

- **SQLite (AD-27)** : ouverture par `core.var.ouvrir_sqlite` (WAL, 30 s), une connexion par opération, fermée. Lire puis écrire exige `BEGIN IMMEDIATE`. `app/stockage.py` est seul propriétaire de `assistant.sqlite`.
- **`gpu.lock`** : tout usage CUDA et `slmsp measure` passent par `verrou_gpu`, non réentrant dans un processus : une prise imbriquée lève `RessourceOccupee`.
- **`SLMSP_VAR_DIR`** est commun à tous les worktrees : ne rien y supprimer, ne pas supposer un seul processus.
- **Pont** (`conversation.py`) : ordre des verrous `_envoi` puis `_verrou`, jamais l'inverse. État libéré avant de pousser `Fin` ou `Erreur`, aucune poussée après l'arrêt, générateur fermé par son seul fil. Un `evaluate_js` bloquant retient `_envoi`.
- **`ModeSonde`** garde son verrou pendant la sonde réseau : pas de lecture du Mode depuis un fil qui ne doit pas attendre.
- **Caches de processus** : `mcp/outils.py` (clé chemin, mtime, taille), `harness.taches.traitement`, prénoms de l'anonymisation. Vérifier l'invalidation et l'absence de mutation des objets rendus.
- **Écritures** : `run.json` en création exclusive ; JSONL en ajout, un seul écrivain par fichier, sans verrou entre processus.
- **Ressources** : processus llama.cpp lancés par `slmsp.inference` (Job Object) ; fils et minuteurs démons, arrêtés ou fermés aussi en cas d'exception.

## 5. Hygiène des tests

- Aucun réseau, LLM réel ni API payante. La garde de `tests/conftest.py` ne couvre que le processus pytest, pas les sous-processus.
- `SLMSP_VAR_DIR` est isolé d'office, **pas `LOCALAPPDATA`** : `Stockage()` sans chemin écrirait dans le vrai profil. Passer `tmp_path` ou `monkeypatch.setenv`.
- Fixtures d'entraînement manifestement artificielles (D1.1) ; `eval/` en lecture seule.
- Le test échoue sans le correctif et vérifie un comportement (évènements, requêtes émises, contenu écrit), y compris l'erreur et l'arrêt.
- Temps et fils : horloges injectées (`horloge`, `monotone`), attentes bornées, pas de `sleep` comme synchronisation.
- `--strict-markers` : un nouveau marqueur se déclare dans `pyproject.toml` ; s'il est coûteux, il s'ajoute à l'exclusion. Ne pas affaiblir une garde ou une liste attendue pour faire passer un test.
