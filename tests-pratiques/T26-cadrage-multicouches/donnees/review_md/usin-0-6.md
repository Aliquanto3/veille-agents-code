# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Sources : `CLAUDE.md`, `ARCHITECTURE-SPINE.md` (AD-n), `pyproject.toml`, `src/`, `tests/`. « (spine) » marque une règle dont le code n'existe pas encore : elle s'applique dès qu'un changement l'introduit.

## 1. Invariants non négociables

- **Périmètre** : une seule story par changement ; ce qui dépasse n'est pas implémenté (`CLAUDE.md`). Pas de `uv sync` ni de `uv add`.
- **Couches (AD-1)** : le tableau du spine fait foi, recopié dans `[tool.importlinter]`. Seuls `composition.py` et les `cli.py` importent `usine.adaptateurs`. Un nouvel `ignore_imports` ou un interdit retiré est un défaut, sauf si le spine change aussi.
- **Domaine pur (AD-1, AD-9)** : ni I/O, ni horloge, ni hasard ; date et graine en paramètre. `import-linter` ne voit pas `datetime.now` ni `date.today` : à relire à l'œil.
- **Calcul métier dans `domaine/` seulement (AD-9)** : `rendu`, `ui`, `ia` et `consultation` lisent, filtrent et formatent, sans rien dériver.
- **Nombres exacts (AD-10)** : comptes entiers, taux en `numerateur`/`denominateur`, comparaison en `Fraction`. Un non évaluable porte `statut` et `motif`, jamais 0, NaN ni `None`.
- **Temps (AD-17)** : `datetime` UTC avec fuseau ; jours ouvrés, J-1, J-5 et semaines viennent de `contrats.calendrier`, jamais d'un `timedelta` local.
- **Formes partagées (AD-2)** : définies dans `usine.contrats`, gelées avec `extra="forbid"` ; toute table passe par `valider(df, SCHEMA_X)` à chaque frontière.
- **Passage (AD-7, AD-22)** : seul `EcrivainPassage` y écrit ; une étape renvoie un `ResultatEtape`, le rendu des octets. Un Passage publié n'est jamais modifié.
- **Lecture (AD-11)** : `Consultation` est le seul lecteur d'un Passage ; `dernier_passage()` = max `(date_arrete, horodatage_fin)`, sans pointeur mutable ; URL de ticket par `url_ticket` seulement (`None` en Mode repli).
- **Rejeu (AD-7)** : mêmes entrées, mêmes sorties hors `EXCLUSIONS_REJEU`. Traquer ordre instable, date du jour, métadonnées de fichier (`docProps`). Allonger cette liste pour faire passer un test est un défaut.
- **Erreurs** : tout échec prévisible devient une `UsineErreur` en français qui nomme fichier, clé, valeur ou étape ; aucune exception muette. `cli.main()` ne traduit que `UsineErreur` en code 1.
- **Secrets (AD-19)** : variables d'environnement ou `.env` via `usine.config.Secrets`, typés `SecretStr` ; jamais dans un YAML, un log, un message d'erreur ou un test. `usine rapport` ne lit jamais `JIRA_TOKEN_INJECTION`.
- **Dépôt public** : données fictives seulement (`README.md`) ; `donnees/` (sauf `corpus/`), `sorties/` et `.env` restent ignorés par git.
- **Vérité terrain (AD-23)** : `cause_racine` n'est ni un `Champ` ni dans un `Evenement` ; `verite_terrain.json` n'est lu que par `evals/`.
- **LLM (spine, AD-12 à AD-15)** : tout appel passe par `ia.passerelle`, Pseudonymisation d'abord. Traces, et journaux au-dessus de DEBUG, sans texte de ticket en clair. Aucune clé de ticket pseudonymisée.
- **Jira (spine, AD-5)** : lecture par liste blanche `(méthode, chemin)` ; écriture par l'injecteur seul.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| `contrats/` ou `ports/` | `CONTRATS_VERSION` (AD-2), `test_inventaire.py`, `test_ports.py`, doublures ; une majeure différente rend les Passages et Journaux existants illisibles |
| `FICHIERS_PASSAGE` | `CONTENUS_JSON` (JSON) ou `SCHEMAS_TABLES` (`chaine/ecrivain.py`, tables), lecture dans `Consultation`, `test_passage.py` ; sans entrée, l'écrivain n'accepte que des `bytes` |
| `Etape` ou le registre | ordre d'AD-8, `ETAPES_LLM` et `construire_rapport` (`composition.py`), listes attendues de `test_execution.py` |
| une étape qui produit un nouveau fichier | liste exacte de `test_passage_publie` ; comparaison de Rejeu de `chaine/test_cli.py`, qui nomme ses fichiers : l'y ajouter |
| le port `Consultation` ou `ConsultationPassage` | `date_arrete=None` = Date d'arrêté du Passage, pas la dernière date d'une table ; LLM vide si `palier=1` ; `total` compté avant `limite` ; `None` ≠ filtre vide |
| un adaptateur de port | son entrée dans `tests/contrat/<port>/fabriques.py` (AD-20) ; `FABRIQUES` vide = suite ignorée, pas verte |
| `Champ`, statuts, `Gravite`, `Phase` | `DOMAINES_CANONIQUES`, `CHAMPS_PAR_TYPE`, `STATUTS_FERMES`, `LIBELLES`, schémas `pl.Enum`, `ConfigJira`, générateur |
| `config/*.yaml` | modèle de `contrats.config`, commentaire français par clé (testé) ; tout octet changé dans la Grille change `version_grille` |
| un indicateur de la Grille | `_indicateurs_actifs` (`domaine/meteo.py`) refuse tout indicateur actif autre qu'IND-1 |
| un appel à `domaine.meteo` | états calculés pour chaque Jour ouvré : un trou serait lu comme vert (docstring) |
| une dépendance | `uv.lock`, spine « Stack », `VERSIONS_SPINE`, `MODULES_DES_DEPENDANCES`, `forbidden_modules` de chaque couche |
| une variable d'environnement | `.env.example` (sans valeur), `Secrets`, `VARIABLES_SECRETES` de `test_environnement.py` |
| une sous-commande | `<paquet>/cli.py`, enregistrement unique dans `cli.py`, `tests/unit/test_cli.py` |
| la Chaîne ou un bouchon remplacé | mesure NFR-2 du `README.md` à refaire |

## 3. Tests exclus de la boucle rapide

- Seul marqueur : `reseau`, exclu par `addopts` ; aucun test ne le porte aujourd'hui. À la demande, jamais en CI : `uv run --no-sync pytest -q -m reseau`.
- Une boucle ciblée sur `tests/unit` omet les contrats de ports et les contrôles du dépôt : `uv run --no-sync pytest -q -rs tests/contrat` (lire les ignorés) et `uv run --no-sync pytest -q tests/depot/test_import_linter.py tests/depot/test_environnement.py`.
- `tests/depot/test_ci.py`, `test_controle_lanes.py` et `mypy` sans argument attendent `.github/`, absent de cette copie : échec d'environnement, à ne pas imputer au changement. Suite complète ici : `uv run --no-sync pytest -q --ignore=tests/depot/test_ci.py --ignore=tests/depot/test_controle_lanes.py`.
- Statique : `uv run --no-sync ruff check .`, `uv run --no-sync ruff format --check .`, `uv run --no-sync mypy src tests outils evaluation evals`, `uv run --no-sync lint-imports`.
- Hors pytest : `uv run --no-sync python outils/mesurer_nfr2.py` (cible : 5 min). `evaluation/` et `evals/` se lancent à la demande (AD-20).

## 4. Concurrence et état partagé

- **Verrou** : `donnees/.verrou-passage` (`O_CREAT | O_EXCL`) couvre configuration, lecture du Journal et Passage ; rendu en succès, échec et Ctrl+C. Un verrou déjà pris n'est jamais supprimé par le code ; un processus tué le laisse en place.
- **Journal** : le générateur l'écrit sans verrou ni renommage, et `construire_rapport` le lit deux fois (événements, empreinte). Limite acceptée en E0 (spec 0.5) ; refuser tout nouvel usage concurrent.
- **Publication** : manifeste en dernier, puis un seul `rename` de `.en-cours-<id>` ; échec sous `sorties/echecs/`, sans rapport publié. Un chercheur de Passages ignore `.en-cours-*`.
- **Windows** : aucun fichier du Passage ne reste ouvert au moment du renommage (ouvrir-lire-fermer, pas de `scan_parquet` conservé). La progression reste hors du Passage.
- **Cache de `ConsultationPassage`** : `tickets_etats` est gardé par instance, valable car un fichier n'est écrit qu'une fois. Ne jamais mémoriser une absence ni un « dernier Passage » : les étapes écrivent pendant que l'instance vit.
- **Bases (spine)** : `entrepot.duckdb` ouvert par la seule étape `extraction`, événements et repère dans une même transaction ; caches SQLite en WAL, derrière la passerelle ou `Pseudonymiseur`.

## 5. Hygiène des tests

- Ni réseau ni LLM réel : `_sans_reseau` ne bloque que `socket.connect` dans le processus, pas un sous-processus. Utiliser `tests/doublures/`.
- Ne jamais lire `.env` : `Secrets(_env_file=None)` et `monkeypatch.setenv`/`delenv`.
- Écrire dans `tmp_path` seulement ; `monkeypatch.chdir` pour la CLI, qui travaille dans le répertoire courant. Ni `donnees/` ni `sorties/` du dépôt.
- Horloge et aléa injectés (`tests/unit/chaine/environnement.py`) ou `time_machine` ; graine explicite ; aucune attente fondée sur la date du jour.
- `tests/unit/` suit `src/usine/` ; un correctif vient avec un test qui échoue sans lui ; un refus vérifie le message (`match=`) et l'absence d'effet (`sorties/`, verrou).
- Une attente modifiée se justifie par la spec, pas par la sortie obtenue. Suspects : test supprimé, `skip`, `type: ignore` ajouté, égalité affaiblie en « non vide ».
