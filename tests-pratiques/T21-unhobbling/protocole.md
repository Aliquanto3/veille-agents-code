# T21 audit « Unhobbling » de la configuration : protocole

Proposé le 2026-12-20, **validé par Anaël le 2026-12-20** (budget ≤ 8 $). Source : https://claude.dev/blog/unhobbling-agent-harnesses/ (Lance Martin, 2026-12-08) ; `synthese/complement-2026-12-20.md`.

## Question
L'article mesure, sur un banc de 44 tickets construit par l'éditeur (auto-mesuré), que retirer huit anti-patterns de harnais (rituels de vérification, relecteur à chaque appel d'outil, délégation imposée, consignes en MAJUSCULES, budget trop court…) baisse le coût de 23 % et monte la précision de 99,1 à 99,9 %. Sur des stories réelles, ta configuration (consignes rituelles dans `CLAUDE.md`, chaîne `dev-story` → `second-avis` → `reviewer`) gagne-t-elle à être allégée ?

## Ce qui n'est pas remis en cause d'avance
La délégation à un modèle moins cher (Sonnet pour coder, Haiku pour le second avis) a été mesurée moins chère que BMAD (1,18 à 1,60 $ par story contre 6,77 à 7,31 $). L'article mesure une délégation sur un seul modèle. T21 teste donc les deux effets séparément.

## Bras (banc `tests-pratiques/banc-rejeu/`, mêmes stories que T19)
- **A, référence** : `claude_md/actuel.md`, chaîne actuelle.
- **B, consignes allégées** : copie `claude_md/allege.md` d'`actuel.md` sans consignes rituelles ni majuscules d'insistance (chaque retrait listé dans `T21-unhobbling/donnees/retraits.md`), chaîne actuelle.
- **C, agent unique** : `claude_md/allege.md`, une session Opus 5.5 effort medium qui code et vérifie elle-même contre les critères d'acceptation, sans sous-agent.

## Phase 0 : faisabilité (≤ 0,50 $)
1. `banc.py` sait-il lancer le bras C (pas de sous-agent) ? Sinon, ajouter une condition `c` au banc, sans changer A.
2. Vérifier dans la doc Claude Code à date (agent `claude-code-guide`) si `/doctor prompt-audit` ou `harness-audit` existent dans 2.1.337 ; si oui, les passer sur `actuel.md` et ajouter leurs suggestions à `retraits.md`.
3. Un run court de B sur une story pour valider le montage (`--strict-mcp-config`, piège de T19).

## Phase 1 : mesure (≤ 7,5 $)
4 stories × 3 répétitions par bras, en série. A peut réutiliser les runs de référence de T19 s'ils sont sur la même version de Claude Code ; sinon, le rejouer.
- Mesures : coût par story, tours, pic de contexte, réussite aux tests cachés, lint, constats Important trouvés par la revue.
- **Critère fixé avant les runs** : on adopte B (ou C) si son coût médian baisse d'au moins 15 % par rapport à A, sans baisse de plus de 5 points de réussite aux tests cachés ni constat Important manqué de plus que A.

## Garde-fous
`--max-budget-usd` 0,50 $ en phase 0, 0,80 $ par run en phase 1, arrêt à 8 $ cumulés. Aucune modification de `~/.claude/CLAUDE.md`, des réglages ni d'agent-cost-kit pendant le test ; une adoption passerait par une story du kit et une modification de `CLAUDE.md` validée par Anaël.
