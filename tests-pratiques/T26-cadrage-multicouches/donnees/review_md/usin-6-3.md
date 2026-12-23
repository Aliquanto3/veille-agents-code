# REVIEW.md : ce qu'un relecteur vérifie sur tout changement

Le spine (`_bmad-output/planning-artifacts/architecture/architecture-usine-migration-jira-demo-2026-10-10/ARCHITECTURE-SPINE.md`) fait foi pour les règles AD-n, le code de `contrats/` pour la forme des contrats.

## 1. Invariants non négociables

- **Périmètre** : une seule story ; ce qui la dépasse n'est pas implémenté (`CLAUDE.md`). Chaque lane reste dans ses chemins (AD-21).
- **Couches** : seuls `composition.py` et les modules `cli` importent `usine.adaptateurs` (AD-1). Aucun `ignore_imports` ajouté dans `pyproject.toml` pour faire passer un import.
- **Domaine pur** : ni I/O, ni horloge, ni hasard ; date et graine en paramètres. Tout calcul métier vit dans `domaine/` ; DuckDB, `rendu`, `ui` et `ia` n'en font aucun (AD-9).
- **Nombres** : taux en numérateur et dénominateur entiers, comparés en `Fraction` ; un « non évaluable » porte un motif, jamais NaN ni 0 (AD-10).
- **Temps** : horodatages UTC avec fuseau ; Jours ouvrés et semaines viennent seulement de `contrats.calendrier` (AD-17).
- **LLM** : tout appel de la Chaîne passe par `ia/passerelle.py`, dans l'ordre Pseudonymisation → cache → fournisseur → contrôle → ré-identification → trace (AD-12). `pydantic_ai`, `anthropic` et `mistralai` restent dans `adaptateurs/llm/`.
- **Confidentialité** : fournisseur, cache et traces ne reçoivent que du texte pseudonymisé ; seuls les jetons présents dans l'entrée de l'appel sont ré-identifiés. Les clés de ticket ne sont jamais pseudonymisées (AD-15).
- **Pas de repli silencieux** : en Palier 2, l'absence de fournisseur ou de `USINE_CLE_PSEUDO` est refusée avant tout Passage (`composition._verifier_llm`). Un modèle spaCy absent lève une erreur, sans téléchargement.
- **Secrets** : lus par `usine.config` seulement, typés `SecretStr` (sauf `JIRA_EMAIL`), jamais dans un YAML. Un message d'erreur nomme la variable ou le jeton, jamais la valeur ; `from None` si l'exception d'origine la cite (`config/secrets.py`).
- **Jira** : lecture par `ClientJiraLecture` et sa liste blanche ; écriture et `JIRA_TOKEN_INJECTION` réservés à `generateur/injecteur` (AD-5).
- **Données** : fictives ou publiques (`README.md`). `cause_racine` n'est jamais un `Champ` ni portée par un `Evenement` (AD-23).
- **Erreurs** : dérivées de `UsineErreur`, elles nomment fichier, clé ou étape ; aucune exception muette. Aucun texte de ticket en clair dans les journaux au-delà de DEBUG local.

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| `contrats/` ou `ports/` | PR dédiée sur `main` ; incrémenter `CONTRATS_VERSION` (AD-2), écrite en dur dans `test_versions`, `test_evenements`, `test_llm` et `test_passage` ; `test_inventaire.py` ; amendements du spine ; copie `demo/repli/passage/` si la majeure change |
| Un modèle de `contrats/config.py` ou un `config/*.yaml` | Un commentaire français par clé (`test_commentaires.py`) ; anciens YAML toujours valides ; défauts alignés sur le domaine ; clé réellement lue : une clé déclarée mais ignorée ne lève rien (c'est le cas de `moteur` à la rédaction) |
| `composition.py` | Refus avant tout Passage ; client Jira ouvert en dernier et fermé en cas d'échec ; import du SDK LLM différé ; Paliers 1 et 2, Mode repli, absence de secret ; sa docstring d'en-tête |
| Un adaptateur ou un port | `FABRIQUES` de `tests/contrat/<port>/fabriques.py` et doublure de `tests/doublures/` : même suite pour tous (AD-20) |
| Un fichier ou une étape du Passage | `Etape`, `FICHIERS_PASSAGE`, `CONTENUS_JSON`, `SCHEMAS_TABLES` (`chaine/ecrivain.py`), `Consultation`, `EXCLUSIONS_REJEU` |
| Onglet Traçabilité ou Annexe méthode | Adresses `Traçabilité!B5` et `B8`, libellés de lignes PowerPoint dans `EXCLUSIONS_REJEU` ; `test_exclusions_rejeu.py` |
| Pseudonymisation | `PseudonymiseurDerive`, commun aux deux moteurs ; grammaire des jetons dans `contrats.llm` ; mêmes jetons entre moteurs ; motifs sans drapeau ; `apercu` n'écrit pas la table |
| Prompt, modèle ou paramètre LLM | `cle_cache` : version de prompt, de modèle et tentative y sont, température et schéma n'y sont pas ; registre des quotas et prix (`adaptateurs/llm/registre.py`) |
| Une dépendance | Version exacte dans `pyproject.toml`, `uv.lock`, Stack du spine, `VERSIONS_SPINE` (`test_environnement.py`), classement dans import-linter |
| Une variable d'environnement | `Secrets`, `.env.example` sans valeur, `VARIABLES_SECRETES`, neutralisation dans `tests/conftest.py` si elle active un accès externe |
| La Carte des lanes ou un workflow | `.github/scripts/controle_lanes.py` et son test ; pas de `${{ }}` dans un `run` (`test_ci.py`) |

## 3. Tests exclus de la boucle rapide

`addopts` applique `-m "not reseau and not lent"` : un `pytest` vert ne dit rien de ces tests. Un `-m` explicite remplace ce filtre.

- `uv run --no-sync pytest -q -m lent` : à lancer si le changement touche le générateur, la source Journal, la prévision ou `outils/`. Fichiers concernés : `generateur/test_journal.py`, `generateur/test_calage.py`, `adaptateurs/journal/test_echelle.py`, `domaine/prevision/test_recette_scenarios.py`, `outils/test_mesurer_nfr2.py` (sous `tests/unit/`).
- `uv run --no-sync pytest -q -m "not reseau"` : tout sauf le réseau.
- `uv run --no-sync pytest -m reseau tests/unit/adaptateurs/composite/test_recette_direct.py` : vrai Jira et secrets, recette manuelle seulement, jamais en revue automatique. Sans prérequis, ces tests sont sautés, donc pas prouvés.
- Contrôles statiques, à lancer aussi : `uv run --no-sync ruff check .`, `uv run --no-sync ruff format --check .`, `uv run --no-sync mypy`, `uv run --no-sync lint-imports`.
- `tests/depot/` lit `.github/` : si ce répertoire manque dans la copie de travail, `test_ci.py` et `test_controle_lanes.py` échouent sans lien avec le changement.

## 4. Concurrence et état partagé

- **Verrou** : `lancer_rapport` prend `donnees/.verrou-passage` (`O_CREAT | O_EXCL`) avant de construire le rapport et le rend toujours. Après un arrêt brutal il reste en place : l'erreur doit le nommer.
- **Passage** : seul `EcrivainPassage` y écrit ; publication par un seul renommage, échec sous `sorties/echecs/`, aucune écriture après publication. La progression reste hors du répertoire renommé (AD-7, AD-8).
- **Windows** : aucun fichier ni connexion ouvert au moment du renommage ; SQLite et DuckDB ouvrent et ferment à chaque opération.
- **Entrepôt** : ouvert par la seule étape `extraction` ; événements, alignements et repère dans une même transaction ; repère pris avant l'appel à la source.
- **SQLite** : cache et pseudonymes en WAL, car l'UI et la CLI peuvent y accéder ensemble. Une collision de jeton est refusée et n'écrit rien.
- **Caches de processus** : `_moteur_nlp` (`@cache`) partage le moteur spaCy ; `avec_table` partage l'analyseur entre copies. Ne pas y mettre d'état propre à un appel, une clé ou une table.
- **Fournisseur LLM** : une instance porte sa boucle asyncio et l'instant du dernier appel ; ne pas la partager entre threads, vérifier qui appelle `fermer()`.
- **UI** : la Chaîne tourne en sous-processus, erreur standard dans un fichier et non un tube ; la progression est relue à chaque sondage.
- **Injection** : fichiers JSON écrits par temporaire puis `os.replace` ; une reprise reste idempotente.

## 5. Hygiène des tests

- Aucun réseau ni LLM réel : `tests/conftest.py` bloque les connexions hors boucle locale et retire les secrets Jira, mais pas `ANTHROPIC_API_KEY`, `MISTRAL_API_KEY` ni `USINE_CLE_PSEUDO` : un test qui en dépend les pose ou les retire lui-même.
- Ne jamais lire le `.env` du dépôt : racine temporaire (`tmp_path`, `preparer_racine` de `tests/unit/chaine/environnement.py`), jamais `donnees/` ni `sorties/` réels.
- Horloge, attente, aléa et transport HTTP injectés : pas de `sleep` réel, pas de date du jour, graines fixes.
- Doublures de `tests/doublures/` plutôt que des mocks locaux ; tests en miroir de `src/usine/`.
- Un objet coûteux partagé par `@cache` (Presidio) reçoit une table neuve par test.
- Toute garde ajoutée prouve qu'elle détecte une violation, comme les `test_garde.py`. Ne pas élargir `EXCLUSIONS_REJEU`, un attendu de référence ou un `skip` pour obtenir du vert.
- Tout marqueur est déclaré dans `pyproject.toml` (`--strict-markers`) ; un test long porte `lent`, un test réseau `reseau`.
- Valeurs sensibles d'essai fictives ; fixtures Jira anonymisées et passées à gitleaks.
