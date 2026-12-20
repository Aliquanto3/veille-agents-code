# T21 audit « Unhobbling » de la configuration : protocole

Proposé le 2026-12-20, **validé par Anaël le 2026-12-20** (budget ≤ 8 $). Source : https://claude.dev/blog/unhobbling-agent-harnesses/ (Lance Martin, 2026-12-08) ; `synthese/complement-2026-12-20.md`.

## Question
L'article mesure, sur un banc de 44 tickets construit par l'éditeur (auto-mesuré), que retirer huit anti-patterns de harnais (rituels de vérification, relecteur à chaque appel d'outil, délégation imposée, consignes en MAJUSCULES, budget trop court…) baisse le coût de 23 % et monte la précision de 99,1 à 99,9 %. Sur des stories réelles, ta configuration (consignes rituelles dans `CLAUDE.md`, chaîne `dev-story` → `second-avis` → `reviewer`) gagne-t-elle à être allégée ?

## Ce qui n'est pas remis en cause d'avance
La délégation à un modèle moins cher (Sonnet pour coder, Haiku pour le second avis) a été mesurée moins chère que BMAD (1,18 à 1,60 $ par story contre 6,77 à 7,31 $). L'article mesure une délégation sur un seul modèle. T21 teste donc les deux effets séparément.

## Bras (banc `tests-pratiques/banc-rejeu/`, mêmes stories que T19)
*Prévus avant la phase 0 ; les bras joués sont A = consigne dev-story actuelle et B = consigne allégée, C abandonné : voir « Adaptation après la phase 0 ».*
- ~~**A, référence** : `claude_md/actuel.md`, chaîne actuelle.~~
- ~~**B, consignes allégées** : copie `claude_md/allege.md` d'`actuel.md` sans consignes rituelles ni majuscules d'insistance (chaque retrait listé dans `T21-unhobbling/donnees/retraits.md`), chaîne actuelle.~~
- ~~**C, agent unique** : `claude_md/allege.md`, une session Opus 5.5 effort medium qui code et vérifie elle-même contre les critères d'acceptation, sans sous-agent.~~

## Phase 0 : faisabilité (≤ 0,50 $)
1. `banc.py` sait-il lancer le bras C (pas de sous-agent) ? Sinon, ajouter une condition `c` au banc, sans changer A.
2. Vérifier dans la doc Claude Code à date (agent `claude-code-guide`) si `/doctor prompt-audit` ou `harness-audit` existent dans 2.1.337 ; si oui, les passer sur `actuel.md` et ajouter leurs suggestions à `retraits.md`.
3. Un run court de B sur une story pour valider le montage (`--strict-mcp-config`, piège de T19).

## Phase 1 : mesure (≤ 7,5 $)
4 stories × 3 répétitions par bras, en série. ~~A peut réutiliser les runs de référence de T19 s'ils sont sur la même version de Claude Code ; sinon, le rejouer.~~ A est rejoué (Claude Code 2.1.337 → 2.1.353, et T19 jouait une session sans consigne d'agent). *(Remplacé : voir « Adaptation après la phase 0 ».)*
- Mesures : coût par story, tours, pic de contexte, réussite aux tests cachés, lint, constats Important trouvés par la revue.
- **Critère fixé avant les runs** : on adopte B (ou C) si son coût médian baisse d'au moins 15 % par rapport à A, sans baisse de plus de 5 points de réussite aux tests cachés ni constat Important manqué de plus que A.

## Garde-fous
`--max-budget-usd` 0,50 $ en phase 0, ~~0,80 $ par run en phase 1, arrêt à 8 $ cumulés~~ 1 $ par run en phase 1 (`BUDGET_USD` de `t21.py`, maximum observé en T19 : 0,91 $), arrêt à 14 $ cumulés (budget relevé par Anaël). *(Remplacé : voir « Adaptation après la phase 0 ».)* Aucune modification de `~/.claude/CLAUDE.md`, des réglages ni d'agent-cost-kit pendant le test ; une adoption passerait par une story du kit et une modification de `CLAUDE.md` validée par Anaël.

## Adaptation après la phase 0 (2026-12-20, avant les runs)
- **Le banc ne rejoue pas la chaîne** dev-story → second-avis → reviewer : il lance une seule session qui code la story. Le bras C (« agent Opus unique sans sous-agent ») n'y a donc pas de sens et il est **abandonné** ; mesurer la délégation demanderait de rejouer aussi la revue et de compter les constats manqués, hors budget.
- **Ce qui est mesuré à la place** : la session joue l'agent `dev-story` (`--agents` + `--agent dev-story`). Bras A = consigne actuelle d'agent-cost-kit (4 627 caractères, `scripts/dev_story_actuel.md`) ; bras B = consigne allégée selon l'article (objectif, contraintes, critères de fin ; ni checklist POSIX/WSL, ni consigne de CI, ni rituel de contrôle rapide déjà joué par le hook Stop ; `scripts/dev_story_allege.md`). `CLAUDE.md` du banc identique dans les deux bras (`claude_md_t19.md`, déjà sans rituels ni majuscules).
- **A est rejoué** : Claude Code est passé de 2.1.337 (T19) à 2.1.353.
- **`/doctor prompt-audit`** existe (doc : depuis 2.1.283) mais n'est pas documenté en `claude -p`. Lancé quand même en `-p` sur `dev-story.md` : premier essai perdu (Git Bash a converti `/doctor` en chemin, 0,13 $), second arrêté au plafond de 0,30 $ sans résultat (0,43 $). `harness-audit` n'existe pas dans la doc.
- **Sondes** : les deux bras chargent bien leur consigne (première phrase recopiée) ; sonde A 0,051 $, sonde B 0,026 $. **Phase 0 : 0,64 $** (au-dessus des 0,50 $ prévus, à cause de prompt-audit).
- **Budget** : 8 $ validés ne couvrent pas 4 stories × 3 répétitions × 2 bras (≈ 14 $ au coût de T19). Plan entrelacé (répétition 1 des 4 stories dans les deux bras, puis 2, puis 3), arrêt du lot à 6,8 $ de runs : environ 11 runs, soit 1 à 2 répétitions par story. Le critère (−15 % de coût médian sans perte de réussite) reste fixé ; avec si peu de runs, une conclusion « pas d'écart démontré » est la plus probable, et l'extension à 4 × 3 demanderait environ 7 $ de plus, à valider par Anaël.
- **Ce que l'on ne mesure pas** : les constats de revue manqués (pas de reviewer rejoué) ; la consigne globale `~/.claude/CLAUDE.md` de l'orchestrateur.
- **Budget relevé à 14 $ par Anaël le 2026-12-20** : le lot est repris jusqu'à 12,8 $ de runs (14 $ moins la phase 0 et une marge d'un run en vol), pour viser les 4 stories × 3 répétitions × 2 bras.
- **Budget relevé à environ 16 $ par Anaël le 2026-12-20** (après le dépassement du premier plafond, 8,12 $ de runs au lieu de 6,8 $ : le plafond n'est vérifié qu'au lancement d'un run) : dernier lot avec un plafond de 15,4 $ de runs, pour finir les 4 stories × 3 répétitions × 2 bras.
