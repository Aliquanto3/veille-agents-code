# REVIEW.md : à vérifier sur tout changement

Le spine (`_bmad-output/planning-artifacts/architecture/*/ARCHITECTURE-SPINE.md`, règles AD-n) fait foi. Signaler un défaut avec `fichier:ligne`, un scénario d'échec concret et la règle enfreinte.

## 1. Invariants non négociables

- **Couches (AD-1)** : seuls `composition.py` et les modules `cli` importent `usine.adaptateurs`. Une exception ajoutée dans `[tool.importlinter]` pour faire passer un import est un défaut.
- **Domaine pur (AD-1, AD-9)** : ni I/O, ni horloge, ni hasard ; dates et graine en paramètre. Toute valeur métier se calcule dans `domaine/`, jamais en SQL, dans `rendu`, `ui` ou `ia`.
- **Contrats (AD-2)** : toute forme qui franchit un paquet ou un fichier vit dans `contrats/`, tout `Protocol` partagé dans `ports/` (seules exceptions : `TablePseudonymes`, `LectureMeteo`). Ces deux répertoires ne changent que par une PR dédiée sur `main`, avec `CONTRATS_VERSION` incrémentée.
- **Nombres (AD-10)** : `numerateur` et `denominateur` entiers, comparaison en `Fraction` ; un cas non évaluable porte un statut et un motif, jamais 0, NaN ou `None`.
- **Temps (AD-17)** : `datetime` UTC avec fuseau ; jours ouvrés, semaines et jour local viennent de `contrats.calendrier` seulement.
- **Événements (AD-3, AD-4, AD-23)** : identifiants déterministes, dédoublonnage sur `id_evenement`, clé Jira en aval, vocabulaire Jira traduit dans les adaptateurs seulement. La coupure d'injection se fait par instant (`horodatage > horodatage_fin_injection`), pas par date.
- **Jira (AD-5)** : l'extraction passe par `ClientJiraLecture` et sa liste blanche ; tout ajout à `LISTE_BLANCHE_LECTURE` doit être une lecture. Client d'écriture et `JIRA_TOKEN_INJECTION` : `generateur/**/cli.py` seulement, jamais `usine rapport`.
- **LLM (AD-12, AD-15)** : tout appel passe par `ia/passerelle.py`, dans l'ordre pseudonymisation, cache, fournisseur, contrôle, ré-identification, trace. Cache et traces ne contiennent que du texte pseudonymisé.
- **Secrets (AD-19)** : lus par `config/secrets.py`, typés `SecretStr` ; aucune valeur dans un message, un `repr`, un log ou une exception chaînée. `.env` et `donnees/*` (hors `corpus/`) restent hors git.
- **Vérité terrain (AD-23)** : `cause_racine` n'est jamais un `Champ` ni portée par un `Evenement` ; seul `evals/` lit `verite_terrain.json`.
- **Erreurs** : `UsineErreur` qui nomme le fichier, la clé ou l'étape ; aucune exception muette.
- **Périmètre (`CLAUDE.md`)** : une seule story ; signaler ce qui la dépasse, ainsi que tout fichier hors de la lane (AD-21).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| `contrats/` ou `ports/` | `CONTRATS_VERSION`, `test_inventaire.py`, `test_ports.py`, `tests/doublures/`, relecture des Passages déjà publiés (majeure différente refusée) |
| Un fichier de Passage | `FICHIERS_PASSAGE`, `CONTENUS_JSON`, `SCHEMAS_TABLES` (`chaine/ecrivain.py`), lecture dans `consultation/passage.py`, `EXCLUSIONS_REJEU` |
| Un champ variable d'un Passage à l'autre (heure, coût, id) | `EXCLUSIONS_REJEU`, qualifié par fichier ; les tables Parquet n'ont aucune exclusion |
| La source lue par `instantanes` | Dans `composition.py` : `DonneesPassage` (source, `version_donnees`), `premier_jour` ; dans `chaine/execution.py` : `nb_alignements`, `horodatage_extraction` du manifeste |
| L'énumération `Etape` ou le registre | `composition.py` (`ETAPES_LLM`, Palier 1 `sautee`), ordre du manifeste, `ui/progression.py` |
| Un adaptateur de port | Sa fabrique dans `tests/contrat/<port>/fabriques.py` (`FABRIQUES`) : sans elle, la suite commune ne l'exécute pas ; `EntrepotExtraction` n'a pas de suite |
| Une ressource ouverte par la composition | Sa fermeture si une étape antérieure échoue (`finally` de `lancer_rapport`) |
| `config/*.yaml` | Modèle de `contrats.config`, commentaire français sur chaque clé, `MODELES` de `usine.config` |
| Une variable d'environnement | `Secrets`, `.env.example` (sans valeur), `VARIABLES_SECRETES` de `test_environnement.py`, neutralisation dans les tests |
| Une dépendance | Version dans `pyproject.toml`, `uv.lock` et le spine, `VERSIONS_SPINE`, interdits import-linter, `test_import_linter.py` |
| Un prompt ou l'entrée d'une tâche LLM | `version_prompt`, clé de cache (`cle_cache`), contrôles de `ia/controles.py` |
| Le générateur | Journal identique octet pour octet à graine et date égales, attendus des tests, tests `lent` |

## 3. Tests exclus de la boucle rapide

`pyproject.toml` impose `-m "not reseau and not lent"` : une suite verte ne dit rien des tests ci-dessous.

- `lent` : `uv run --no-sync pytest -q -m lent`. À exiger si le changement touche le générateur, `SourceJournal`, `domaine/instantanes.py`, `config/programme.yaml` ou `outils/mesurer_nfr2.py`. Fichiers : `tests/unit/generateur/test_journal.py`, `tests/unit/adaptateurs/journal/test_echelle.py`, `tests/unit/outils/test_mesurer_nfr2.py`.
- `reseau` : `uv run --no-sync pytest -q -m reseau`. Aucun test ne porte ce marqueur aujourd'hui ; ne pas le lancer en revue (`CLAUDE.md` interdit le réseau).
- Hors pytest : `uv run --no-sync ruff check .`, `uv run --no-sync ruff format --check .`, `uv run --no-sync mypy`, `uv run --no-sync lint-imports`.
- `tests/depot/test_ci.py` et `test_controle_lanes.py` lisent `.github/` : si ce répertoire manque dans la copie de travail, leur échec ne vient pas du changement.

## 4. Concurrence et état partagé

- **Verrou de Passage** : `donnees/.verrou-passage` (`O_CREAT | O_EXCL`) couvre construction du rapport et exécution. Toute écriture de `usine rapport` se fait dessous. Il survit à un arrêt brutal ; le message dit de le supprimer.
- **Hors verrou** : `ecrire_journal` écrit trois fichiers à la suite, sans verrou ni renommage. Se demander ce que lit un Passage concurrent ou ce que laisse une interruption.
- **Entrepôt DuckDB (AD-6)** : ouvert par `EtapeExtraction` seulement ; événements et repère dans une même transaction ; repère pris avant l'appel à la source ; premier `id_evenement` stocké gagne.
- **Publication (AD-7)** : seul `EcrivainPassage` écrit dans `.en-cours-<id>/`, manifeste en dernier, puis un seul renommage. Aucune écriture après publication ; en échec, déplacement sous `sorties/echecs/`.
- **Windows** : ouvrir, lire ou écrire, fermer. Un fichier ou une connexion laissés ouverts bloquent le renommage. La progression reste hors du Passage, et l'UI tolère une dernière ligne partielle.
- **SQLite** : mode WAL, une connexion par opération. Une collision de jeton est refusée sans rien écrire, et le message ne cite pas la valeur.
- **Cache de `ConsultationPassage`** : chaque fichier est mémorisé après sa première lecture, ce qui suppose qu'il n'est écrit qu'une fois. Une absence n'est pas mémorisée.

## 5. Hygiène des tests

- Aucun réseau ni LLM réel : `httpx.MockTransport` ou doublures de `tests/doublures/`. Le garde de `tests/conftest.py` ne remplace que `socket.connect`.
- `tests/conftest.py` ne neutralise que les secrets Jira : un test sensible à `USINE_MODE_REPLI`, `USINE_CLE_PSEUDO` ou `USINE_RACINE` les pose ou les retire par `monkeypatch`, et travaille sous `tmp_path` pour ne jamais lire le `.env` du poste.
- Horloge, aléa et attente injectés (`horloge`, `alea`, `attendre`) ou `time_machine` ; ni heure réelle, ni `sleep`.
- Une fixture de portée module ou session n'est pas modifiée par un test. Un Journal à pleine volumétrie va dans un test `lent`.
- Un test doit échouer sans le changement : attendus écrits en dur, pas recalculés par le code testé ; cas d'échec couverts (transaction annulée, ressource fermée, message qui nomme la cause).
- Les gardes structurelles (`test_garde.py`, `test_ecriture.py`, `test_import_linter.py`) ne s'assouplissent pas pour faire passer un changement. Données et identifiants des fixtures : fictifs seulement.
