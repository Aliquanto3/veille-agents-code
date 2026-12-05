# T20 code mode de Claude Code : protocole

Proposé le 2026-12-05, **à valider par Anaël** (budget ≤ 10 $). Source : https://code.claude.com/docs/en/code-mode (lu par `claude-code-guide` le 2026-12-05) ; `synthese/complement-2026-12-05.md`.

## Question
Le code mode (expérimental, v2.1.323+, `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1`) laisse l'agent enchaîner plusieurs appels d'outils dans un bloc JavaScript, en un tour. Le coût d'une story suit (pic de contexte × appels) à 0,86–0,97 (`agent-cost-kit/docs/mesures.md`). Moins de tours réduit-il le coût d'une story, sans perte de réussite ni de contrôle ?

## Ce que dit la doc (non vérifié par un test)
Pas de chiffre d'économie publié. Le mode marche en terminal interactif seulement (ni VS Code, ni Desktop, ni cloud), avec le build natif ; sous Windows, Git for Windows est requis. Un sous-agent doit avoir `REPL` dans `tools`. Un hook `PreToolUse` sur `REPL` lit `tool_input.code`. Le code s'arrête à 10 min (2 h en arrière-plan).

## Phase 0 : faisabilité (≤ 0,50 $)
Dossier jetable, variable posée dans le seul processus lancé (jamais dans `~/.claude/settings.json`).
1. `claude -p` honore-t-il la variable, ou le mode est-il interactif seulement ?
2. Le contrôle rapide d'agent-cost-kit (hook après édition) et les règles `deny` sur Bash voient-ils les appels faits dans un bloc `REPL` ? Essai : une édition et une commande interdite lancées depuis du code.
3. Un sous-agent du kit, avec `REPL` ajouté à `tools` par une copie locale, l'utilise-t-il ?
Arrêt si le contrôle rapide ou les `deny` ne voient plus les appels : le gain de coût ne compenserait pas la perte de contrôle. Si `-p` n'est pas pris en charge, la phase 1 devient 2 stories en session interactive, mesurées par `mesurer-couts`, sans conclusion statistique.

## Phase 1 : mesure (≤ 9,5 $)
`tests-pratiques/banc-rejeu/` (T3) : 4 stories d'usine, dev-story Sonnet 5.5 avec `REPL` dans `tools`, A sans code mode contre B avec, 3 répétitions par bras, en série.
- Mesures : coût par story, nombre de tours, pic de contexte, tests cachés, lint, déclenchements du contrôle rapide.
- **Critère fixé avant les runs** : proposer le code mode pour dev-story si le coût médian baisse d'au moins 15 %, si la réussite aux tests cachés ne baisse pas de plus de 5 points et si le contrôle rapide se déclenche autant que dans A.

## Garde-fous
`--max-budget-usd` 0,50 $ en phase 0, 0,80 $ par run en phase 1, arrêt à 10 $ cumulés. Rien n'est changé dans `~/.claude/settings.json` ni dans agent-cost-kit pendant le test ; une adoption passerait par une story du kit.
