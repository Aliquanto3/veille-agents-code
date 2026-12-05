# T19 Trail-Code (carte du code et apprentissages injectés par hooks) : protocole

Proposé le 2026-12-05, **à valider par Anaël** (budget ≤ 12 $). Source : `synthese/complement-2026-12-05.md`.

## Question
Trail-Code dit réduire le coût de 32 % et les tokens d'entrée non cachés de 42 %, à exactitude égale (162 runs, Sonnet 5, mesure de l'éditeur). Sur une story réelle d'agent-cost-kit (dev-story Sonnet 5.5), la carte injectée à chaque prompt réduit-elle le coût sans baisser la réussite ? Point de comparaison : T15, où floorplan, interrogé à la demande, coûtait +67 % par question.

## Outil examiné
- `trailhq/Trail-Code`, commit `d8a59c17cf` (2026-12-03), MIT, npm `@trailhq/trail-code` (version à épingler en phase 0, `npm view @trailhq/trail-code version`).
- Lu : README (extraits : installation, hooks, confidentialité, bancs), `TELEMETRY.md` (début). **Non lu** : le code des hooks, `src/telemetry/contract.ts`, le `.mcp.json` posé par `trail init`. SkillSpector `--no-llm` pas encore lancé.

## Phase 0 : faisabilité (≤ 0,50 $)
1. Lire en entier les hooks et le serveur MCP que pose `trail init`, puis SkillSpector `--no-llm` (`tests-pratiques/T7/resultats.md` pour l'installation).
2. Installer dans un préfixe npm du scratchpad, jamais en global. Télémétrie coupée (variable de `TELEMETRY.md`) **avant** `npm install`, puisque l'événement `install` part au postinstall.
3. `trail init` en mode « Just me » dans un clone jetable d'usine-migration-jira-demo (base de T3), sans transcriptions passées pour ce chemin, sans `gh` connecté dans la session (pas de lecture des revues de PR).
4. Questions : marche-t-il sous Windows natif ? Quels hooks sont posés, sur quels événements ? Combien de tokens ajoute-t-il à un prompt type (`/context` avant et après) ?
Arrêt si Windows ne marche pas, si un hook envoie du réseau hors télémétrie, ou si l'injection dépasse 3 k tokens par prompt.

## Phase 1 : mesure (≤ 11 $)
`tests-pratiques/banc-rejeu/` (T3) : 4 stories d'usine, dev-story Sonnet 5.5, A sans Trail contre B avec la carte seule (apprentissages vides, pour isoler l'effet de la carte), 3 répétitions par bras, en série.
- Mesures : coût par story (`mesurer_couts.py`), appels d'outils, pic de contexte, tests cachés, lint.
- **Critère fixé avant les runs** : B retenu pour un essai réel si le coût médian baisse d'au moins 15 % et si la réussite aux tests cachés ne baisse pas de plus de 5 points. Sinon : écarter la carte et ne garder que l'idée des apprentissages versionnés (`.trail/`) pour le plan mémoire.
- Le volet « apprentissages » (reprise d'une décision d'une session à l'autre) n'est pas mesuré ici : il demande une séquence de stories liées, à concevoir après la phase 1 si elle passe.

## Garde-fous
`--max-budget-usd` 0,50 $ en phase 0, 1 $ par run en phase 1, arrêt à 12 $ cumulés. Aucun `trail init` dans un vrai dépôt, aucun commit de `.trail/`, `.mcp.json` ni `.claude/` posés par l'outil. Désinstallation et suppression du préfixe npm à la fin.
