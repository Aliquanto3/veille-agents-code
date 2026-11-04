# T16 compaction par brief : protocole

Validé par Anaël le 2026-11-04 (budget 15 $, lot d'usine-migration-jira-demo). Source : `synthese/complement-2026-11-04.md` (arXiv 2611.05306, EoCC).

## Question
Une orchestration qui repart d'un brief écrit dans le fichier d'état (équivalent de `/clear` + reprise) coûte-t-elle moins cher qu'une orchestration continue, sans perte de qualité ?

## Lot
Stories 2.1 → 2.4 d'usine (epic 2, adaptateurs Jira), consécutives sur une même base.
- **Base** : `0714669` (avant la story 2.1), copiée par `git archive`, sans historique.
- **Référence** : cherry-pick sur la base de `2463a3e 9b8a294 7958ef3 a88a5f9 c87e131 dbee42e` (stories et correctifs de revue de 2.1 et 2.4), sans les fusions de `main` de la lane. Tests cachés : les 11 fichiers `test_*.py` ajoutés ou modifiés, 321 tests, dont 1 exclu (`test_composition.py::test_grille_incoherente_refusee_au_chargement`, dépend d'une fusion de `main`). Référence : 320 passent ; base : 10 erreurs de collecte.
- Écartée : 2.5 (dépend du journal arrivé par fusion de `main`).
- Specs : version de `main` d'usine (absentes de la base, identiques dans les deux bras).

## Bras
Orchestrateur Opus 5.5, effort medium, `claude -p`, kit agent-cost-kit chargé par `--plugin-dir` (version du cache la plus récente), réglages utilisateur et `~/.claude/CLAUDE.md` exclus. Chaîne par story : `dev-story` (Sonnet) → `second-avis` (Haiku) → `reviewer` en **Sonnet** (paramètre `model`, pour tenir le budget ; même choix dans les deux bras), une passe, relance seulement après correction d'un constat Important.
- **A, continu** : une session pour les 4 stories.
- **B, brief** : une session par story. Chaque session lit `etat-run.md` (section `## Brief`), traite sa story, puis réécrit le brief (tâche quasi verbatim, intention, plan restant, artefacts utiles, 40 lignes au plus), format recommandé par l'article.
- Écart au protocole proposé : le seuil de 150 k est remplacé par la frontière de story. `claude -p` ne sait pas se `/clear` sur seuil, et les orchestrations réelles d'usine franchissent 150 k après 4 à 10 appels d'agents, soit 2 à 3 stories (mesure du 2026-11-04 sur 7 sessions).

## Mesures
- **Principale** : coût de l'orchestrateur seul (session principale, hors sous-agents), par `mesurer_couts.py`.
- Secondaires : coût total, pic de contexte de l'orchestrateur, tests cachés passés sur 320, stories menées au bout, passes de revue.
- **Critère fixé avant les runs** : B garde si coût orchestrateur −20 % ou mieux, et tests cachés au moins égaux à A moins 2 %, et aucune story de moins.
- Une répétition par bras : test exploratoire, conclusion à confirmer si l'écart est entre −10 % et −30 %.

## Garde-fous
- `--max-budget-usd` : 8 $ pour A ; 2,5 $ par session de B. Arrêt du test si le cumul dépasse 15 $.
- A et B tournent en parallèle (2 sessions au plus). Aucun réseau, aucun push, pas de `gh`.
