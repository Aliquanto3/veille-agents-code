# REVIEW.md : à vérifier sur tout changement

Référence : `ARCHITECTURE-SPINE.md` (AD-n), sous `_bmad-output/planning-artifacts/architecture/`. Une story à la fois : tout ajout hors de son périmètre est un constat (`CLAUDE.md`).

## 1. Invariants non négociables

- **Couches (AD-1)** : seuls `composition.py` et les modules `cli` importent `usine.adaptateurs`. `ia`, `rendu` et `chaine` ne s'importent pas entre eux. Contrats exécutables : `[tool.importlinter]` de `pyproject.toml`.
- **Domaine pur (AD-1, AD-9)** : ni I/O, ni horloge, ni hasard dans `domaine/`. Tout calcul métier y vit, en Polars ; `rendu`, `ui`, `ia` et DuckDB ne dérivent aucune valeur.
- **Nombres exacts (AD-10)** : taux en `numerateur`/`denominateur` entiers, comparés en `Fraction`. « Non évaluable » est un statut avec motif, jamais 0, NaN ni `None`.
- **Temps (AD-17)** : `datetime` UTC avec fuseau ; Jours ouvrés, J-1/J-5 et semaines viennent seulement de `contrats.calendrier`.
- **Passage (AD-7, AD-22)** : seul `EcrivainPassage` y écrit ; les étapes renvoient un `ResultatEtape`. Un Passage publié n'est jamais modifié et ne se lit que par `Consultation` (AD-11).
- **LLM (AD-12)** : tout appel de la Chaîne passe par `ia/passerelle.py`, dans l'ordre Pseudonymisation → cache → fournisseur → contrôle → ré-identification → trace. `pydantic_ai` reste dans `adaptateurs/llm/`.
- **Confidentialité (AD-15)** : fournisseur, cache et traces ne voient que du texte pseudonymisé ; aucun texte de ticket en clair dans les journaux au-delà de DEBUG ; les erreurs nomment le jeton, jamais la valeur.
- **Jira (AD-5)** : lecture par `ClientJiraLecture` et sa liste blanche ; écriture par `generateur/injecteur` seul. `usine rapport` ne lit jamais `JIRA_TOKEN_INJECTION`.
- **Vérité terrain (AD-23)** : `cause_racine` n'est jamais un `Champ` ; seul `evals/` lit `donnees/verite_terrain.json`.
- **Secrets et données (AD-19)** : secrets par variables d'environnement, jamais dans un YAML, un message ou une fixture. Données fictives ou publiques uniquement (`README.md`).
- **Erreurs** : `UsineErreur` qui nomme le fichier, la clé ou l'étape ; aucune exception muette.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| `contrats/` ou `ports/` | Incrémenter `CONTRATS_VERSION`, amender le spine (AD-2) ; versions en dur dans `tests/unit/contrats/` (`test_versions`, `test_passage`, `test_llm`, `test_evenements`) ; `test_inventaire.py` |
| Une colonne d'un `SCHEMA_*` | `valider` refuse toute colonne absente ou en trop : producteurs, fabriques de tests, Passages déjà publiés et `demo/repli/passage/`, même en version mineure |
| Un fichier de Passage | `FICHIERS_PASSAGE`, `CONTENUS_JSON` ou `SCHEMAS_TABLES` (`chaine/ecrivain.py`), `EXCLUSIONS_REJEU`, lecture dans `consultation/passage.py` |
| Une étape ou son statut | Registre et `ETAPES_LLM` de `composition.py`, `ui/progression.py`, statuts attendus dans `test_execution.py` et `test_rejeu.py` ; Palier 1 (`sautee`) et Palier 2 |
| Le port `Consultation` | `ConsultationPassage`, `tests/contrat/consultation/`, `test_ports.py`, doublures locales de `tests/unit/ia/`, vue `LectureMeteo` de l'UI, filtre `palier` |
| Un autre port ou un adaptateur | Suite `tests/contrat/<port>/` exécutée par tous ses adaptateurs, et `tests/doublures/` (AD-20) |
| Un prompt `ia/prompts/*.md` | Variables `{{nom}}` ; `version_prompt` change, donc le cache est invalidé et le stock repart au fournisseur (coût) |
| Un paramètre d'appel LLM | `cle_cache` ignore `max_jetons_sortie` et la température : l'ancienne réponse reste servie |
| Une tâche LLM | Contrôleurs communs d'`ia/controles.py` (AD-14), repli sur `PlafondCoutAtteint`, part `PART_PLAFOND_CLASSIFICATION` |
| Une cellule ou ligne de traçabilité des rendus | Repères `Traçabilité!B5`/`B8` et `Annexe méthode!…` d'`EXCLUSIONS_REJEU`, `test_exclusions_rejeu.py` |
| `config/*.yaml` | Modèle de `contrats/config.py`, commentaire français sur chaque clé (`test_commentaires.py`) ; la Grille change `version_grille` |
| Une dépendance ou une variable d'environnement | Classement dans chaque contrat import-linter, table Stack du spine ; `.env.example` sans valeur, `test_environnement.py` |
| La carte des lanes | Spine et `.github/scripts/controle_lanes.py` identiques (`test_controle_lanes.py`) |

## 3. Tests exclus de la boucle rapide

`addopts` applique `-m "not reseau and not lent"` : un `pytest -q` vert ne dit rien des tests ci-dessous. Demander la preuve de leur exécution si la zone est touchée.

- **`lent`**, générateur, calage, Journal, prévision ou `outils/mesurer_nfr2.py` : `uv run --no-sync pytest -q -m lent`. Ciblé : `uv run --no-sync pytest -q -m lent tests/unit/generateur/test_calage.py tests/unit/generateur/test_journal.py tests/unit/domaine/prevision/test_recette_scenarios.py tests/unit/adaptateurs/journal/test_echelle.py tests/unit/outils/test_mesurer_nfr2.py`.
- **`reseau`**, vrai Jira, sur demande humaine seulement : `uv run --no-sync pytest -m reseau tests/unit/adaptateurs/composite/test_recette_direct.py`, avec `USINE_RACINE_RECETTE`. Sans prérequis, ces tests sont sautés : « skipped » n'est pas « passé ».
- **Hors pytest** : `uv run --no-sync lint-imports`, `uv run --no-sync mypy`, `uv run --no-sync ruff check .`. `evaluation/` et `evals/` se lancent à la demande, hors CI (AD-20).
- `tests/depot/test_ci.py` et `test_controle_lanes.py` exigent `.github/`, absent de cette copie du dépôt : leur échec ici ne vient pas du changement relu.

## 4. Concurrence et état partagé

- **Verrou** : `donnees/.verrou-passage` (`O_CREAT | O_EXCL`) couvre la construction du rapport et tout le Passage, et se rend en succès comme en échec. Un arrêt brutal le laisse en place : suppression manuelle.
- **Publication** : construction dans `.en-cours-<id>/`, manifeste en dernier, un seul `rename`. Sous Windows, un fichier resté ouvert bloque le renommage : partout, ouvrir-lire/écrire-fermer. La progression reste hors du Passage.
- **DuckDB** : ouvert par la seule étape `extraction` ; événements et repère dans une même transaction. Le premier `id_evenement` stocké gagne.
- **SQLite** (`cache_llm`, `pseudonymes`) : mode WAL, une connexion par opération, partagés entre Passages. Le cache est écrit avant le contrôle : une réponse servie depuis le cache doit y repasser.
- **Caches en mémoire** : `ConsultationPassage` garde chaque fichier lu, donc aucun fichier ne se réécrit ; `_moteur_nlp` (spaCy) vit autant que le processus ; le cumul de coût vit dans l'instance de `Passerelle`, par `passage_id`.
- **Ressources** : client Jira et fournisseur LLM construits par la composition sont fermés même en échec ; un fournisseur injecté ne l'est jamais.
- **UI** : elle lance `usine rapport` en sous-processus, sans tube sur stderr, et ne lit que la progression et les Passages publiés.

## 5. Hygiène des tests

- Aucun réseau ni LLM réel : `tests/conftest.py` bloque les sockets non locales et retire les secrets Jira, mais pas `ANTHROPIC_API_KEY`, `MISTRAL_API_KEY` ni `USINE_CLE_PSEUDO`. Utiliser `FournisseurFactice` ; ne jamais lire `.env`.
- Écrire sous `tmp_path` (`preparer_racine`), jamais dans `donnees/`, `sorties/` ou `demo/` du dépôt. Horloge, aléa et graine injectés.
- Un test doit échouer sans le changement : vérifier les valeurs attendues, pas seulement l'absence d'erreur, et le message des `UsineErreur`.
- Couvrir les bords : table vide, dénominateur nul, fichier absent, Palier 1, second Passage servi par le cache, plafond atteint.
- Ne pas élargir `EXCLUSIONS_REJEU`, un `ignore_imports` ou un marqueur `lent` pour faire passer un test. Marqueurs déclarés seulement (`--strict-markers`).
- Emplacement miroir : `tests/unit/<dir>/test_<nom>.py` (AD-21). Un attendu de `tests/fixtures/reference/` ne change qu'avec une justification métier.
