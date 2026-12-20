# veille-agents-code

Veille technologique outillée **double harnais** (Claude Code + Antigravity) sur les agents de code, l'architecture agentique, l'AI4SDLC, le RAG moderne, l'évaluation et les SLM locaux : évaluée sur **3 axes indépendants** (poste/projets GitHub, clients Grands Comptes contraints, montée en compétence collègues), vérifiée sur la **conformité sécurité/licences (5 niveaux)** et confrontée à des tests empiriques.

*A dual-harness (Claude Code + Antigravity) tooled tech watch on coding agents, agentic architecture, AI4SDLC, RAG, evals, and local SLMs — scored independently across 3 axes (personal dev/projects, constrained Enterprise clients, consultant team upskilling) with a 5-level security/licensing checklist and empirical benchmarks. Reports are in French.*

## Ce que contient le dépôt

| Dossier / Fichier | Contenu |
|---|---|
| `docs/methode-veille-sota.md` | **Méthode canonique SOTA v0.3** : grille 3 axes, checklist conformité 5 niveaux, règle modèle frontier + multi-sources, radar top-down (8 thèmes), contre-expertise en aveugle et schéma `bilan.json` v0.3 |
| `AGENTS.md` | Consignes concises du dépôt pour tous les agents (Claude Code, Antigravity, agents compatibles) |
| `.claude/skills/` & `.agents/skills/` | Skills double harnais : `veille-liens` (v2, 3 axes + conformité) et `contre-expertise` (audit croisé en aveugle + fraîcheur mensuelle) |
| `sources/` | Listes brutes des ressources examinées, une par vague de veille |
| `scripts/deja_vu.py` | Vérifie hors ligne si un lien a déjà été examiné, ses verdicts 3 axes, alertes actives et fraîcheur (`>45j`) |
| `scripts/balayer_couverture.py` | Balayage mensuel : dépôts GitHub jamais examinés par la veille (topics et requêtes par dépôt public, ressources ajoutées depuis 31 jours à awesome-claude-code), recoupés avec `deja_vu.py` ; `--liste` produit un fichier d'URL pour `veille-liens` |
| `data/balayage.json` | Configuration facultative de `balayer_couverture.py`, par dépôt public : `mots_cles` (recherches par mots-clés), `paires` de topics explicites, `paires_auto` (`false` coupe les paires automatiques) |
| `data/classements-publics.json` | Scores Terminal-Bench de chaque harnais + modèle mesuré dans `tests-pratiques/` (correspondance stricte, IC95, version, avertissements), affichés dans la page ; fraîcheur contrôlée par `audit_fraicheur.py` |
| `scripts/collecter_depots.py` | Collecte via `gh api` les faits publics d'une liste GitHub (mode `--fusionner` pour préserver les vagues précédentes + marqueurs conformité/agents) |
| `scripts/audit_fraicheur.py` | Audite la parité `bilan.json` ↔ `donnees.json`, le schéma 3 axes, les alertes sécu/licences, les outils actifs `>45j` et (avec `--gh`) les gels `>60j` / dérives de licence |
| `scripts/generer_html.py` | Génère la page HTML autonome [`synthese/veille-agents-code.html`](synthese/veille-agents-code.html) (alertes sécu/licences, tableau filtrable 3 axes, radar, matrice, problème par problème et rapport complet) |
| `scripts/historique_verdicts.py` | Reconstruit `synthese/historique-verdicts.json` (tendance de chaque verdict d'axe : monté, descendu, reclassé, nouveau) depuis l'historique git de `bilan.json` ; la page l'affiche |
| `scripts/numeroter_citations.py` | Numérote les citations d'un rapport de recherche et construit l'annexe des sources |
| `scripts/suivre_doc_claude_code.py` | Compare `llms.txt` et le changelog de Claude Code à l'état précédent (`data/claude-code-docs/etat.json`) et liste les verdicts positifs à réexaminer (jamais d'écriture dans `bilan.json`) |
| `synthese/` | `bilan.json` & `donnees.json` (186 outils, 16 problèmes ; `historique-verdicts.json` reconstruit depuis git), page HTML, compléments par vague et contre-expertises multi-harnais |
| `demos/` | Fiches de démonstration reproductibles en atelier pour les collègues (`MODELE.md` et une fiche par outil, par exemple `natif-memoire` : objectif, étapes PowerShell, résultat chiffré lié à son test pratique) |
| `tests-pratiques/` | Protocoles, données et résultats des tests pratiques empiriques (T1 à T22) |
| `recherche/<run>/` | Run initial du 2026-10-24 (digests par dimension, vérifications et rapport `research.md`) |
| `contexte/` *(hors git)* | Contexte privé local (`projets-locaux.md` : état des dépôts locaux, profil clients Grands Comptes & collègues) |

## Synthèse & Lecture rapide

- **Guide pédagogique interactif de tous tes liens (Oct.–Déc. 2026, 10 thématiques, 5 harnais, écarts Claude Code)** : [`synthese/guide-pedagogique-liens.html`](synthese/guide-pedagogique-liens.html) (régénérable via `uv run --no-project python -I scripts/generer_guide_liens.py`).
- **Page visuelle autonome (v0.4 — 186 outils, 3 axes, barre d'inclusion, badges type · licence SPDX · risque, historique des verdicts, repères Terminal-Bench, badge « Implémenté », bandeau alertes sécu/licences)** : [`synthese/veille-agents-code.html`](synthese/veille-agents-code.html) (à ouvrir dans un navigateur).
- **Synthèse globale de contre-expertise (6 vagues / 137 ressources uniques)** : [`synthese/synthese-globale-contre-expertise-antigravity.md`](synthese/synthese-globale-contre-expertise-antigravity.md).
- **Méthode canonique** : [`docs/methode-veille-sota.md`](docs/methode-veille-sota.md).
- **Rapport initial (2026-10-24)** : [`recherche/technical-outils-et-pratiques-des-agents-de-code-2026-10-24/research.md`](recherche/technical-outils-et-pratiques-des-agents-de-code-2026-10-24/research.md).

## Commandes courantes

```sh
# Vérifier les liens déjà vus et leur fraîcheur (hors ligne)
uv run --no-project python -I scripts/deja_vu.py sources/<liste>.txt

# Collecter des dépôts GitHub en fusionnant dans data/depots.json
uv run --no-project python -I scripts/collecter_depots.py --fusionner sources/<liste>.txt

# Auditer la parité JSON, le schéma 3 axes, les alertes et la fraîcheur (>45j)
uv run --no-project python -I scripts/audit_fraicheur.py
uv run --no-project python -I scripts/audit_fraicheur.py --gh

# Balayer la couverture (mensuel) et produire une liste pour veille-liens
uv run --no-project python -I scripts/balayer_couverture.py --liste sources/balayage-AAAA-MM-JJ.txt

# Suivre la doc et le changelog de Claude Code
uv run --no-project python -I scripts/suivre_doc_claude_code.py --enregistrer

# Reconstruire l'historique des déplacements de verdict (avant de régénérer la page)
uv run --no-project python -I scripts/historique_verdicts.py

# Régénérer la page HTML autonome
uv run --no-project --with markdown python -I scripts/generer_html.py recherche/technical-outils-et-pratiques-des-agents-de-code-2026-10-24 synthese/veille-agents-code.html
```

Prérequis pour `--gh` et `collecter_depots.py` : `gh` authentifié. Tout contenu externe collecté est traité comme donnée non fiable et n'est jamais exécuté.

## Statut

**Version 0.4.0 (2026-12-20)** : pistes de la veille concurrentielle du 2026-12-20 (`docs/veille-concurrence-2026-12-20.md`) : balayage mensuel de couverture (`balayer_couverture.py`, `data/balayage.json`) et six concurrents d'agent-cost-kit au bilan ; suivi de la doc et du changelog Claude Code (`suivre_doc_claude_code.py`) ; barre d'inclusion et badges type, licence SPDX (expressions, jamais plus permissive que la réalité) et risque ; repères publics Terminal-Bench à côté des tests maison ; historique des déplacements de verdict (`historique_verdicts.py`) ; fiches d'atelier `demos/` et badge « Implémenté » ; kit de coût (contrôle rapide, `REVIEW.md`) et 217 tests.

**Version 0.3.0 (2026-12-05)** : refonte complète du dispositif en double harnais (Claude Code + Antigravity) suite à la contre-expertise croisée en aveugle des 6 vagues ; 163 outils évalués sur 3 axes indépendants et 16 problèmes ; 20 séries de tests pratiques (T1–T20) préservées ; checklist sécurité/licences 5 niveaux et audit automatisé de fraîcheur (`audit_fraicheur.py`).

## Licence

[Apache 2.0](LICENSE).
