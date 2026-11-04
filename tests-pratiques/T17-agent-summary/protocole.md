# T17 résumés d'agents en arrière-plan (`agent_summary`) : protocole

Proposé le 2026-11-04, **à valider par Anaël** (budget, et risque vis-à-vis des conditions d'utilisation). Source : gist flamerix-ai `c3905705cc4205e5de3011fa2e74efce` (« ~15-20 % of your tokens »).

## Question
Toutes les ~30 s, Claude Code renverrait au modèle le transcript complet de chaque agent en arrière-plan pour produire un résumé d'état (requête `agent_summary`). Quelle part de la dépense d'une orchestration agent-cost-kit cela représente-t-il ici, et la supprimer dégrade-t-il quelque chose ?
Chiffres de l'auteur : 16,4 % de la dépense et 19,7 % des requêtes ; un commentateur estime ~8 % par rejeu. Rien de mesuré sur ce poste : ces requêtes n'apparaissent pas dans les transcriptions `.jsonl` (aucune trace trouvée le 2026-11-04), donc `mesurer-couts` ne les voit pas.

## Outil examiné
- `hook/no-agent-summary.js` v4, copie du gist au 2026-11-04, SHA-256 `a9f0a0ffd65d6d43d95eefac0d9f3f803b72bdf0f08da8fc3f7ded9d336216b9`, licence MIT. Testé par l'auteur sur Windows 11 avec Claude Code 2.1.316 et 2.1.317 ; ce poste est en 2.1.318.
- **Lu en entier (110 lignes).** Préchargé par Bun (`BUN_OPTIONS=--preload=…`), il ne s'active que dans le binaire Claude Code (`Bun.main` et `process.execPath`). Il remplace `globalThis.setTimeout` : un minuteur dont le source contient `[AgentSummary] Timer fired` ou `agent_summary` est neutralisé (mode `off`) ou laissé passer et journalisé (mode `pass`). Il n'a ni accès réseau, ni processus enfant, ni lecture de fichier ; il écrit seulement le journal et le marqueur demandés par variable d'environnement. Il ne touche ni aux permissions ni aux hooks.
- SkillSpector `--no-llm` (NVIDIA, dernière version de `main`) : score 0/100, LOW, aucun constat. C'est un garde-fou, pas une preuve.
- Limites : il repère le minuteur par le texte de son source, donc une mise à jour de Claude Code peut le rendre inopérant sans bruit. En mode `off`, il ne journalise que les 20 premiers minuteurs. **Il modifie à l'exécution un client fermé** : l'auteur signale un conflit possible avec les conditions d'utilisation. C'est une décision qui revient à Anaël, quel que soit le gain.

## Phase 0 : faisabilité (≤ 0,50 $)
Session jetable, dans un dossier de test et non dans un vrai projet. `BUN_OPTIONS` est posé **seulement dans le processus lancé** (wrapper PowerShell), jamais en variable utilisateur.
1. `claude -p` (Opus 5.5, effort low) lance 2 sous-agents Haiku de ~2 min (lecture d'un dossier) : une fois par appel bloquant, une fois explicitement en arrière-plan. Hook en mode `pass`, avec `CC_AGENT_SUMMARY_LOG` et `CC_AGENT_SUMMARY_MARKER`.
2. Questions :
   - le hook se charge-t-il (marqueur écrit) ?
   - le minuteur se déclenche-t-il en `-p` ? Pour un agent bloquant, pour un agent en arrière-plan, ou les deux ?
   - la télémétrie OpenTelemetry (`CLAUDE_CODE_ENABLE_TELEMETRY=1`, exportateur `console` redirigé vers un fichier local, sans envoi réseau) expose-t-elle, pour chaque requête, sa source (`agent_summary`) et ses tokens ?
3. Si le minuteur ne se déclenche jamais en `-p`, refaire 1 en session interactive. Si le résumé n'existe qu'en interactif, les orchestrations headless (runs de nuit) ne sont pas concernées : T17 s'arrête là, avec une conclusion pour l'usage interactif seulement.

## Phase 1 : mesure (≤ 9 $, seulement si la phase 0 voit le minuteur se déclencher)
Même lot et même harnais que le bras A de T16 (stories 2.1 à 2.4 d'usine, base `0714669`, orchestration continue, kit chargé par `--plugin-dir`, reviewer Sonnet), adaptés dans `scripts/t17.py` depuis `T16-compaction-brief/scripts/t16.py`. Les sous-agents tournent comme dans un run réel.
- **P, contrôle** : hook en mode `pass`. Il donne le nombre de minuteurs déclenchés et, si la phase 0 l'a confirmé, les tokens et le coût des requêtes `agent_summary` d'après OTel.
- **O, supprimé** : hook en mode `off`. Il donne le nombre de minuteurs neutralisés, les effets de bord éventuels et la qualité.
- Une répétition par bras. P et O tournent l'un après l'autre, pas en parallèle, pour ne pas mêler les journaux.

## Mesures
- **Principale** : part des requêtes `agent_summary` dans la dépense de P, mesurée directement par OTel (sans recourir à la différence P − O, que la variance d'une seule répétition rendrait illisible). Si OTel ne donne pas la source des requêtes, repli : coût total de la CLI, O contre P, avec conclusion seulement si l'écart dépasse 10 %.
- Secondaires : nombre de minuteurs (P déclenchés, O neutralisés), coût total, coût de l'orchestrateur (`mesurer_couts.py`), tests cachés sur 320, stories menées au bout, erreurs ou blocages de la CLI.
- **Critère fixé avant les runs** : la suppression mérite d'être proposée si `agent_summary` pèse **5 % ou plus** de la dépense de P, si O garde 4/4 stories, et si ses tests cachés restent au moins à P moins 2 %. Sinon, on l'écarte.

## Garde-fous
- `--max-budget-usd` : 0,50 $ pour la phase 0, 4,5 $ par bras en phase 1. Le test s'arrête si le cumul dépasse 10 $.
- Aucun `BUN_OPTIONS` persistant ; rien n'est installé dans `~/.local/share` ni dans le profil PowerShell. Les journaux OTel restent locaux (exportateur `console`), sans réseau ni push ni `gh` dans les sessions de test.
- Même si le critère est rempli, l'adoption reste suspendue à la décision d'Anaël sur les conditions d'utilisation. Alternative officielle à documenter dans les résultats : `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` (perd les agents en arrière-plan), plus un signalement `/feedback` à Anthropic qui demande un réglage officiel.
