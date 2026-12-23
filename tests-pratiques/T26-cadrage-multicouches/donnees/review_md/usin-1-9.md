# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Référence : `ARCHITECTURE-SPINE.md` (`_bmad-output/planning-artifacts/architecture/…/`), règles AD-1 à AD-24. Une seule story par changement : tout ce qui dépasse son périmètre est à retirer.

## 1. Invariants non négociables

- **Couches (AD-1).** Seuls `composition.py` et les modules `cli` importent `usine.adaptateurs`. Un `ignore_imports` ajouté dans `pyproject.toml` pour faire passer `lint-imports` est un constat.
- **Domaine pur (AD-1, AD-9).** Ni I/O, ni horloge, ni hasard dans `domaine/`. Import-linter ne voit pas `datetime.now()` : le chercher à l'œil.
- **Un seul lieu de calcul (AD-9, AD-11).** `rendu`, `ui` et `ia` affichent des valeurs lues par `Consultation`, sans les dériver. DuckDB stocke, sans calculer.
- **Nombres exacts (AD-10).** Taux en `numerateur` et `denominateur` entiers, comparés en `Fraction`. « Non évaluable » est un statut avec motif, jamais 0, NaN ni `None`.
- **Temps (AD-17).** `datetime` UTC avec fuseau. Jours ouvrés, fenêtres et semaines viennent de `contrats.calendrier` seulement.
- **Passage immuable (AD-7, AD-22).** Seul `EcrivainPassage` y écrit, manifeste en dernier, puis un seul renommage. Un échec va sous `sorties/echecs/`.
- **Jira en lecture seule (AD-5).** Toute nouvelle requête de lecture passe par `LISTE_BLANCHE_LECTURE` (`jira_http/clients.py`). Seul `generateur/injecteur` écrit, et `usine rapport` ne lit jamais `JIRA_TOKEN_INJECTION`.
- **LLM par la passerelle (AD-12).** Dans une étape, ordre fixe : Pseudonymisation, cache, fournisseur, contrôle, ré-identification, trace. `pydantic_ai`, `anthropic` et `mistralai` restent dans `adaptateurs/llm/`. Exception prévue : la production du Corpus appelle le port `FournisseurLLM` directement (AD-24).
- **Confidentialité (AD-15).** Aucune valeur d'origine dans une trace, le cache, un log ou une erreur : la collision de jeton nomme le jeton, jamais la valeur. `donnees/pseudonymes.sqlite` reste hors git.
- **Vérité terrain (AD-23).** `cause_racine` n'est jamais un `Champ` ni portée par un `Evenement`. Seul `evals/` lit `donnees/verite_terrain.json`.
- **Secrets (AD-19).** Variables d'environnement seulement, lues par `charger_secrets`. `.env.example` reste sans valeur. Données fictives ou publiques uniquement (`README.md`).
- **Erreurs.** `UsineErreur` qui nomme le fichier, la clé ou l'étape. Aucune exception muette.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| `contrats/` ou `ports/` | PR dédiée sur `main`, `CONTRATS_VERSION`, versions en dur dans `tests/unit/contrats/`, `test_inventaire.py`, spine ; une majeure rend illisibles les anciens Passages et `demo/repli/` |
| Un fichier du Passage | `FICHIERS_PASSAGE`, `CONTENUS_JSON` ou `SCHEMAS_TABLES` (`ecrivain.py`), `Consultation`, `EXCLUSIONS_REJEU` |
| Un champ variable, ou les lignes de Traçabilité et d'Annexe méthode | `EXCLUSIONS_REJEU` (`Traçabilité!B5` et `B8` sont des adresses fixes), `test_rejeu.py`, `test_exclusions_rejeu.py` |
| `Etape` ou le registre | `composition.py`, `ETAPES_LLM`, progression de l'UI, ordre vérifié par le manifeste |
| Un port ou un adaptateur | Suite `tests/contrat/<port>/` et ses fabriques, doublure de `tests/doublures/` |
| `config/*.yaml` | Modèle de `contrats/config.py`, commentaire français sur chaque clé (testé) ; la Grille change `version_grille` |
| `ia/prompts/*.md`, un modèle ou `cle_cache` | Le cache est invalidé : coût, et `classification_initiale` peut redevenir vrai ; registre des prix, `modeles_par_tache` |
| Pseudonymisation (motifs, moteur, jetons) | Les deux moteurs et la doublure, grammaire de `contrats.llm`, balayage de `test_presidio.py` |
| Générateur, scénarios, `programme.yaml` | Reproductibilité octet pour octet, `test_calage.py`, recette de prévision (tests `lent`), copie du Mode repli |
| `donnees/corpus/textes.json` ou `generateur/textes.py` | L'un est comparé à l'autre octet pour octet (`test_corpus.py`) ; `composition.generer_journal` utilise le Corpus en mémoire, pas le fichier ; aucun code ne compare `modele_corpus` au modèle de classification, malgré AD-19 |
| `demo/repli/passage/` | Procédure de `ui/cli.py`, `PASSAGE_ID` de `test_repli.py` |
| Une dépendance | Spine (Stack), `uv.lock`, interdits d'import-linter, `test_environnement.py` |

## 3. Tests exclus de la boucle rapide

`addopts` applique `-m "not reseau and not lent"` : un `pytest -q` vert ne dit rien de ces tests. Le relecteur demande la sortie du test exclu qui couvre la zone modifiée.

- **Tous les `lent` :** `uv run --no-sync pytest -q -m lent`
- **Générateur (calage, graines, dates) :** `uv run --no-sync pytest -q -m lent tests/unit/generateur`
- **Prévision :** `uv run --no-sync pytest -q -m lent tests/unit/domaine/prevision/test_recette_scenarios.py`
- **Rapport complet :** `uv run --no-sync pytest -q -m lent tests/unit/chaine/test_recette_complete.py`
- **Journal à l'échelle, NFR-2 :** `uv run --no-sync pytest -q -m lent tests/unit/adaptateurs/journal tests/unit/outils`
- **`reseau` (vrai Jira, accord humain requis) :** `uv run --no-sync pytest -m reseau tests/unit/adaptateurs/composite/test_recette_direct.py`. Sans racine de recette ni secrets, il est sauté : ce n'est pas un succès.
- **Contrôles statiques :** `uv run --no-sync ruff check .`, `ruff format --check .`, `mypy`, `lint-imports` (même préfixe).
- `test_ci.py` et `test_controle_lanes.py` lisent `.github/` : si ce répertoire manque dans la copie relue, leur échec n'est pas une régression.

## 4. Concurrence et état partagé

- **Verrou.** `donnees/.verrou-passage` (`O_EXCL`) couvre la construction et l'exécution dans `lancer_rapport`. Il survit à un arrêt brutal (suppression manuelle). L'injecteur ne le prend pas : tout nouvel écrivain de `donnees/` doit justifier son absence.
- **Entrepôt.** Événements, alignements et repère dans une seule transaction. Le repère est pris avant l'appel à la source. Seule l'étape `extraction` ouvre la base, jamais l'UI.
- **SQLite et DuckDB.** Une connexion par opération, puis fermeture : un descripteur resté ouvert bloque les renommages sous Windows. SQLite reste en WAL.
- **Cache LLM.** Il stocke la réponse brute avant contrôle : un succès en cache repasse le contrôle. Tout ce qui change la réponse doit entrer dans la clé, sauf `version_donnees`, exclue exprès.
- **État en mémoire.** Cumul de coût par `Passerelle`, espacement par fournisseur, moteur spaCy en `@cache` par processus : rien n'est partagé entre processus.
- **Ressources.** Client Jira et fournisseurs LLM fermés en succès comme en échec, y compris si la construction échoue à mi-chemin.
- **UI.** Chaîne en sous-processus ; progression hors du Passage, relue en ouvrir-lire-fermer, dernière ligne partielle ignorée.
- **Fichiers de l'injecteur.** Écriture par fichier temporaire puis `os.replace` ; l'état partiel n'est supprimé qu'après le manifeste.

## 5. Hygiène des tests

- **Réseau.** La garde `_sans_reseau` est de portée fonction et ne remplace que `socket.connect` : une fixture de module ou de session s'exécute hors de sa protection. LLM par `FournisseurFactice` ou faux transport.
- **Secrets.** `tests/conftest.py` ne neutralise que les variables Jira. Un test sensible à `ANTHROPIC_API_KEY`, `MISTRAL_API_KEY`, `USINE_CLE_PSEUDO` ou `USINE_MODE_REPLI` les fixe lui-même.
- **Isolation.** Passages et bases sous `tmp_path`, jamais dans `donnees/` ni `sorties/` du dépôt. Horloge, aléa et attente injectés, sans vrai `sleep`.
- **Emplacement.** `tests/unit/` est le miroir de `src/usine/`. Tout marqueur est déclaré (`--strict-markers`).
- **Preuve.** Le test échoue sans le changement et couvre le chemin d'erreur. Une valeur attendue, une fixture ou un seuil modifié se justifie par la spécification, pas par la sortie du code.
- **Affaiblissement.** Refuser sans motif écrit un `skip`, un passage en `lent`, une exclusion de Rejeu ou un `type: ignore` ajouté pour obtenir du vert.
