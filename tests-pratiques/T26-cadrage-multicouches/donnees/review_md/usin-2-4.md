# REVIEW.md : à vérifier sur tout changement

Référence : `ARCHITECTURE-SPINE.md` (AD-n), sous `_bmad-output/planning-artifacts/architecture/`. Une seule story par changement : le hors-périmètre n'est pas implémenté (`CLAUDE.md`).

## 1. Invariants non négociables

- **Couches (AD-1)** : seuls `composition.py` et les modules `cli` importent `usine.adaptateurs`. Ne pas élargir `ignore_imports` ni raccourcir une liste `forbidden_modules` (`pyproject.toml`) pour faire passer un import.
- **Domaine pur (AD-1, AD-9)** : ni I/O, ni horloge, ni hasard. Tout calcul métier est dans `domaine/`, en Polars ; `rendu`, `ui` et `ia` affichent sans dériver, DuckDB stocke sans agrégat.
- **Contrats (AD-2)** : toute forme qui franchit un paquet ou un fichier vit dans `usine.contrats`. `contrats/` et `ports/` ne changent que par une PR dédiée sur `main`, avec incrément de `CONTRATS_VERSION`.
- **Propriété (AD-21)** : une lane n'écrit que dans ses chemins et leurs tests miroirs ; `composition.py`, `pyproject.toml`, `config/chaine.yaml`, `tests/contrat/` et `tests/doublures/` sont à `main`.
- **Nombres (AD-10)** : taux en `numerateur`/`denominateur` entiers, comparés en `Fraction` ; un indicateur non évaluable a un statut et un motif, jamais 0, NaN ni `None`.
- **Temps (AD-17)** : horodatages UTC avec fuseau, naïfs refusés ; Jours ouvrés et semaines par `contrats.calendrier` seulement.
- **Jira en lecture (AD-5)** : passer par `ClientJiraLecture`, contrôlé avant envoi par `LISTE_BLANCHE_LECTURE`. Écriture et `JIRA_TOKEN_INJECTION` sont réservés au générateur.
- **Vocabulaire (AD-23)** : la correspondance Jira → canonique reste dans `config/jira.yaml` et les adaptateurs ; `cause_racine` n'est jamais un `Champ` ni portée par un `Evenement`.
- **LLM (AD-12)** : tout appel de la Chaîne passe par `ia/passerelle.py`, dans l'ordre pseudonymisation → cache → fournisseur → contrôle → ré-identification → trace. Une réponse en cache repasse le contrôle.
- **Confidentialité (AD-15)** : cache et traces ne contiennent que du texte pseudonymisé ; une collision nomme le jeton, jamais la valeur. Données fictives ou publiques seulement (`README.md`).
- **Secrets (AD-19)** : environnement ou `.env`, en `SecretStr`, jamais dans un YAML, un `repr` ou un message. Garder les `from None` de `transport.py` et `secrets.py`, qui évitent de chaîner une exception porteuse du secret, et `follow_redirects=False`.
- **Erreurs** : `UsineErreur` nommant le fichier, la clé, l'étape ou la requête ; aucune exception muette.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| `contrats/` | `CONTRATS_VERSION`, `test_versions.py` (version en dur), `test_inventaire.py`, relecture des anciens Passages (version majeure) |
| Un port | `tests/unit/ports/test_ports.py`, doublures, suite `tests/contrat/<port>/`, tous les adaptateurs |
| Un adaptateur de port | L'ajouter à `FABRIQUES` dans `tests/contrat/<port>/fabriques.py` (AD-20) |
| Un fichier de Passage | `FICHIERS_PASSAGE`, `CONTENUS_JSON` ou `SCHEMAS_TABLES` (`ecrivain.py`), `consultation/passage.py`, `EXCLUSIONS_REJEU` |
| Un champ variable d'un Passage à l'autre | `EXCLUSIONS_REJEU`, qualifié par fichier ; aucune exclusion pour les Parquet (AD-7) |
| L'énumération `Etape` ou le registre | `composition.py`, `ETAPES_LLM`, progression de l'UI ; une étape absente du registre fait échouer le Passage |
| Une étape réelle à la place d'un bouchon | Manifeste : `cout_llm_eur` et `nb_alignements` valent 0 en dur (`execution.py:96`) ; `version_donnees` reçoit `None` comme horodatage d'extraction (`composition.py:231`) ; mesure NFR-2 du `README.md` |
| `config/*.yaml` | Modèle de `contrats/config.py`, commentaire français par clé (`test_commentaires.py`) ; tout octet de la Grille change `version_grille` |
| Un secret ou une variable d'environnement | `config/secrets.py`, `.env.example` sans valeur, `VARIABLES_SECRETES` de `test_environnement.py` |
| Une dépendance | `pyproject.toml`, `uv.lock`, Stack du spine, `VERSIONS_SPINE`, classement dans `test_import_linter.py` |
| Un endpoint Jira | `LISTE_BLANCHE_LECTURE` par plateforme, `test_liste_blanche.py`, `test_garde.py`, fixtures |
| Prompt, clé de cache ou jetons | `version_prompt`, `cle_cache`, grammaire unique de `contrats/llm.py` |
| Un chemin de `donnees/` ou `sorties/` | Constantes de `contrats/passage.py`, `.gitignore`, `test_environnement.py` |

## 3. Tests exclus de la boucle rapide

- Seul marqueur déclaré : `reseau`, exclu par `addopts`. Commande : `uv run --no-sync pytest -q -m reseau` (accès réels : à la demande, hors CI). Aucun test ne le porte dans l'état initial.
- Un lancement ciblé saute les gardes transverses : `uv run --no-sync pytest -q tests/contrat tests/depot tests/unit/adaptateurs tests/unit/contrats tests/unit/ports tests/unit/config`.
- Contrôles hors pytest : `uv run --no-sync ruff check .`, `uv run --no-sync ruff format --check .`, `uv run --no-sync mypy`, `uv run --no-sync lint-imports`.
- `.github/` est absent de cette copie : `test_controle_lanes.py` et `test_ci.py` ne peuvent pas y passer. Le signaler, ne pas les affaiblir.

## 4. Concurrence et état partagé

- **Verrou de Passage** : `donnees/.verrou-passage`, créé par `O_CREAT | O_EXCL`, couvre construction et exécution dans `lancer_rapport`. Aucune écriture de Passage ou d'entrepôt hors du verrou ; après un arrêt brutal, le fichier reste et se supprime à la main.
- **Passage** : seul `EcrivainPassage` écrit dans `.en-cours-<id>/`, manifeste en dernier, publication par un seul renommage, échec sous `sorties/echecs/`. Un Passage publié est immuable ; aucun fichier ouvert au renommage (Windows).
- **Progression** : hors du Passage, ajout ligne à ligne ; le lecteur ouvre, lit, ferme et ignore une dernière ligne incomplète.
- **Entrepôt DuckDB** : ouvert par la seule `EtapeExtraction`. Événements et repère dans la même transaction, source consommée dedans ; repère pris **avant** l'appel à la source, relecture depuis `repère − marge`, premier `id_evenement` stocké gagnant.
- **SQLite (cache LLM, pseudonymes)** : WAL, une connexion par opération. Le cache remplace la valeur ; la table des pseudonymes refuse une collision et annule tout le lot.
- **UI** : lance la Chaîne en sous-processus, stderr vers un fichier et non un tube ; elle n'ouvre jamais l'entrepôt.

## 5. Hygiène des tests

- Ni réseau, ni LLM réel, ni lecture du `.env` du poste : `tmp_path` comme racine, `monkeypatch.chdir`, `setenv`/`delenv` pour chaque variable `USINE_*` lue.
- La garde `_sans_reseau` ne remplace que `socket.connect` dans le processus pytest : elle ne couvre pas un sous-processus. Injecter `transport_http`, `popen` ou une doublure.
- Horloge, aléa et attente sont injectés (`horloge`, `alea`, `attendre`), sinon `time_machine` ; jamais de vrai `sleep` ni de date du jour implicite.
- Tests en miroir de `src/usine/` ; doublures dans `tests/doublures/`, fixtures Jira fictives et sans secret dans `tests/fixtures/`.
- Tester l'échec autant que le succès : `UsineErreur` et son message, état inchangé après erreur, secret absent du message.
- Ne pas assouplir une garde structurelle (`test_garde.py`, `test_ecriture.py`, `test_import_linter.py`) ni ajouter un `skip` pour faire passer un changement.
