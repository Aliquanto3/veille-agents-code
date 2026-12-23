# REVIEW.md : à vérifier sur tout changement

Sources : `ARCHITECTURE-SPINE.md` (AD-n, sous `_bmad-output/planning-artifacts/architecture/`), `CLAUDE.md`, code et tests. Contrôle rapide (ruff, format, architecture) : `uv run --no-sync python outils/controle_rapide.py`.

## 1. Invariants non négociables

- **Couches (AD-1)** : un paquet n'importe que des couches strictement inférieures, jamais un paquet de même couche (`app` et `cli` s'ignorent). La table `COUCHES` et les règles sont dans `tests/test_architecture.py` : corriger le code, ne pas assouplir le test.
- **Runtime léger (AD-2)** : `core`, `net`, `budget`, `inference`, `index`, `mcp`, `harness` et `app` n'atteignent aucune bibliothèque de `LOURDS` (torch, duckdb, anthropic…), même par import local ou transitif.
- **Réseau (AD-4)** : tout client HTTP vient de `slmsp.net` ; hôte exact de `config/liste-blanche.toml`. Hors ligne forcé : aucune requête, sonde comprise. Aucune publication (`push_to_hub`, `upload_*`).
- **Données d'entraînement (AD-3, AD-24)** : aucun contenu rédigé par Claude. `data` et `train` n'importent pas `judge` et ne lisent que par `slmsp.core.artefacts`. Les prompts de `config/prompts/` sont des consignes sans exemple.
- **Confidentialité (AD-23)** : le texte saisi ne va ni dans les logs, ni dans un message d'erreur, ni dans le journal des requêtes. Le pont journalise `type(exc).__name__`, pas `str(exc)` ; un message renvoyé passe par `harness.service.masquer`.
- **Tâches de rédaction (AD-14)** : `outils_autorises = []`, donc aucune Requête sortante (`test_document_temoin*.py`).
- **Prompts (AD-7)** : seul `harness.prompts.construire_messages` compose l'entrée du modèle ; ni l'interface ni le pont n'ajoutent de consigne.
- **Interface** : CSP `default-src 'self'`, aucun script ou style en ligne, aucune URL externe, aucun `innerHTML` ni `eval` (contenu par `textContent`). Un lien s'ouvre par `Pont.ouvrir_lien`, jamais dans la WebView.
- **Secrets (AD-22)** : jamais dans `os.environ`, un artefact ou un log. Toute valeur réglable vit dans `config/*.toml`, validée par pydantic.
- **Artefacts (AD-11, AD-21)** : rien n'est réécrit ni supprimé sous `runs/`, `data/train/` ou un jeu gelé `eval/jeu/<v>/`.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| Une Tâche (`config/taches.toml`) | Son prompt, `EMPLACEMENTS` (`harness/taches`), `TACHES` de `app.js`, `test_taches.py`, `TACHES_REDACTION` de `test_document_temoin_app.py` |
| Une vue (`ui/js/vues`) | Son CSS lié dans `index.html`, l'import dans `app.js`, `VUES` et `VUES_REALISEES` de `test_socle_statique.py` |
| Un composant ou le socle JS (`composants/`, `socle/`, `socle.css`) | Toutes les vues qui l'importent : lancer tous les tests `ui`, pas ceux d'une seule vue |
| Une méthode du pont | Liste `METHODES` du domaine, docstring de contrat, appelants JS, doublures des tests `ui` (même forme de réponse que le vrai pont) |
| Un appel JS au pont | Seul `envoyer` transforme `{ok: false}` en rejet (`pont-client.js`) ; ailleurs, la vue teste `ok` elle-même |
| Un évènement (`core/evenements.py`) | Union `Evenement`, abonnés `evenement:<type>` du bus, lots de `conversation.py`, CLI, traces d'évaluation |
| Les langues | `core/langues.py`, `langues_traduction` (`config/application.toml`), `traduction.js`, moteur `benchmarks/moteurs/traduction.py` |
| `harness/assemblage.py` | Ses deux appelants, CLI et application (`Demarrage`), et le cas `hors_ligne` |
| `EntreeJournalRequetes` | Les deux tables SQLite : `net/journal.py` et `app/stockage.py` |
| Une table ou un réglage de `app/stockage.py` | `VERSION_SCHEMA` (toute autre version est refusée, sans migration), `REGLAGES_DEFAUT`, `effacer_historique` |
| Un chemin ou une ressource | Mode gelé : lire sous `racine_projet()`, écrire sous `racine_ecriture()` ; plan de `outils/construire_application.py` |
| Une dépendance | Socle ou extra de `pyproject.toml`, `uv.lock`, `LOURDS`, `EXCLUSIONS` du build |

## 3. Tests exclus de la boucle rapide

`pyproject.toml` impose `-m "not reseau and not gpu and not lent and not ui"` : un `pytest` vert n'a exécuté aucun de ces tests. Un `-m` en ligne de commande remplace ce filtre.

- **`ui`** (Edge via Playwright), pour tout changement sous `src/slmsp/app/ui/` : `uv run --no-sync pytest -q -m ui tests/app/ui`. Sans Playwright ou sans Edge, ils sont sautés, pas réussis : lire le décompte avec `-rs`.
- **`lent`** (serveurs, modèles, Index ou outils réels) : `uv run --no-sync pytest -q -rs -m "lent and not gpu and not reseau" <chemins>`. Beaucoup exigent `SLMSP_VENDOR_DIR`, `SLMSP_MODELS_DIR` ou `SLMSP_INDEX_RACINE`, sinon ils sont sautés.
- **`gpu`** : `uv run --no-sync pytest -q -rs -m gpu tests/train tests/benchmarks`, GPU libre.
- **`reseau`** : `-m reseau` contacte de vrais services, dont les API des Juges. Ne pas le lancer en revue.
- Les `importorskip` (`mistralai`, `anthropic`, `pyarrow`…) sautent aussi des modules entiers dans la boucle rapide si l'extra manque.

## 4. Concurrence et état partagé

- **Pont** (`conversation.py`) : ordre des verrous `_envoi` puis `_verrou`, jamais l'inverse ; ne pas pousser vers l'interface en tenant `_verrou`. Une seule génération à la fois, toutes Tâches confondues ; aucun évènement après `arreter()` ; l'itérateur n'est fermé que par son propre fil.
- **Vues** : elles partagent le bus et une seule génération. Une vue ne traite que les évènements de sa propre demande et consulte `generationEnCours()`. Après `fin`, `erreur` ou un refus, elle redevient utilisable et garde le texte saisi.
- **Mode** : `ModeSonde` et `PontMode` lisent et changent l'état sous leur verrou ; une lecture du Mode peut déclencher une sonde réseau.
- **SQLite (AD-27)** : ouvrir par `core.var.ouvrir_sqlite` (WAL, 30 s d'attente), une connexion par opération, fermée ; `BEGIN IMMEDIATE` pour lire puis écrire. `assistant.sqlite` n'est ouvert que par `app/stockage.py`.
- **Suppression (FR-4)** : le contenu supprimé ne reste qu'en mémoire, 5 s ; tout nouveau cache de contenu doit être vidé par « effacer l'historique ».
- **GPU** : toute commande CUDA prend `verrou_gpu` ; il n'est pas réentrant dans un même processus (`RessourceOccupee`).
- **Runs** : création exclusive ou ajout seul ; un fichier JSONL n'a qu'un écrivain, sans verrou entre processus.
- **Caches de processus** : la clé doit suivre la source (`mcp/outils.py` : chemin, date, taille) et la valeur partagée ne doit pas être modifiée par l'appelant.

## 5. Hygiène des tests

- Aucun réseau ni LLM réel. La garde de `tests/conftest.py` ne couvre que le processus pytest, pas les sous-processus ; ne pas poser `reseau` pour la contourner.
- `SLMSP_VAR_DIR` est isolé d'office, **pas `LOCALAPPDATA`** : passer un chemin `tmp_path` à `Stockage` ou redéfinir la variable, sinon le test écrit dans le vrai profil.
- Contenus factices manifestes (`<réponse-factice-1>`), jamais d'exemple réaliste ; ne jamais lire `.env`.
- Un test de comportement échoue si l'on retire le changement. Vérifier aussi refus du pont, erreur, arrêt et configuration vide, pas seulement le cas nominal.
- Attendre un évènement ou une condition, avec délai borné, plutôt qu'une pause fixe ; injecter `horloge` ou `monotone` quand le code le permet.
- Fermer fils, serveurs et contextes de navigateur ouverts par une fixture ; restaurer l'état global par `monkeypatch`.
- Nouveau marqueur : le déclarer (`--strict-markers`). Un test long, d'interface ou réel porte le sien. Un test sauté est signalé comme non exécuté.
- Le changement reste dans sa story ; un test existant modifié ou assoupli est justifié.
