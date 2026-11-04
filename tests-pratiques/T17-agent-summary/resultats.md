# T17 résumés d'agents en arrière-plan (`agent_summary`) : résultats

Run du 2026-11-04, Claude Code 2.1.318, Windows 11. Validé par Anaël : budget 10 $, phase 0 d'abord, arrêt si le minuteur ne se déclenche pas en `-p`.
**Conclusion : arrêt après la phase 0.** En `claude -p`, le résumé `agent_summary` ne tourne pas. Les orchestrations headless (runs de nuit, harnais T16) ne paient donc pas ce poste. Coût total : **0,17 $**.

## Phase 0 : ce qui a tourné
- Dossier jetable `%TEMP%\claude\t17p0` (242 fichiers .md copiés), wrapper `donnees/p0-lancer.ps1`. `BUN_OPTIONS`, le mode du hook et OTel sont posés dans ce processus seulement ; les variables de session parente `CLAUDE_CODE_*` sont retirées.
- `claude -p` Opus 5.5 en effort low, kit 0.16.1 par `--plugin-dir`, `--max-budget-usd 0.50`. Deux sous-agents `agent-cost-kit:lookup` (Haiku), l'un bloquant (~64 s, 28 appels d'outils), l'autre en arrière-plan (~55 s, 28 appels). `subagent_stats` confirme : 1 au premier plan, 1 en arrière-plan, 2 terminés. Coût CLI 0,169 $ (`donnees/p0-resultat.json`).

## Réponses aux questions de la phase 0
| Question | Réponse |
|---|---|
| Le hook se charge-t-il ? | Oui : marqueur `preload active mode=pass bun=1.4.4 hooked=global.setTimeout` (`donnees/p0-marker.txt`). |
| Le minuteur se déclenche-t-il en `-p` ? | **Non**, ni pour l'agent bloquant ni pour l'agent en arrière-plan : `exit: 0 summary timer(s) suppressed, 0 matched` (`donnees/p0-hook.log`). Les deux agents ont pourtant dépassé les ~30 s de l'intervalle. |
| Le hook est-il aveugle sur 2.1.318 ? | Non, d'après le binaire : les ancres `[AgentSummary] Timer fired` et `agent_summary` y sont présentes, et le source des fonctions est lisible en clair (donc `Function.prototype.toString` les voit). |
| OTel donne-t-il la source des requêtes ? | Non vérifié : avec l'exportateur `console`, rien n'est sorti sur stdout ni sur stderr en `-p`. Sans objet après l'arrêt. |

## Pourquoi : la condition dans le code (lecture du binaire 2.1.318)
- Le lanceur des tâches d'agent reçoit `enableSummarization`. Pour les sous-agents de l'outil Agent, la valeur est `vAe() || (…) && !ye()`, où `ye()` vaut `!host.launchOptions.isInteractive()`. Hors session interactive, seul `vAe()` (non identifié, probablement un indicateur de fonctionnalité ou une option SDK) peut l'activer. Observé ici : désactivé.
- Deux autres chemins (agents forkés, avec `forkContextMessages`) passent `enableSummarization: !0`, donc **toujours actif, même en `-p`**. Le kit n'utilise pas ces chemins (dev-story, second-avis et reviewer sont des sous-agents typés). Non mesuré.
- **Variable officielle trouvée dans le binaire** : `CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES`. Quand elle est posée, le code journalise `[AgentSummary] No progress summaries for …: CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES is set` et ne lance pas le résumé. Elle coupe le résumé sans hook, sans modifier le client et sans perdre les agents en arrière-plan, contrairement à `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS`. Sa documentation publique reste à vérifier.

## Conséquences
- Runs autonomes headless : rien à faire, le poste n'existe pas. Le chiffre de 15 à 20 % du gist vaut pour l'usage interactif, que nous n'avons pas mesuré.
- Usage interactif (orchestration dans la session principale, comme cette session) : le résumé est actif selon le code. Si on veut le couper, `CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES=1` dans le bloc `env` des réglages remplace le hook. Le hook flamerix n'a plus de raison d'être adopté, et la question des conditions d'utilisation tombe.
- Phase 1 (≤ 9 $) non lancée : budget économisé.

## Pistes (non lancées)
- **T17b, interactif, ≤ 0,50 $** : même consigne en session interactive avec `--debug-file`, une fois sans la variable (compter les `Timer fired` et les `Summary result`), une fois avec. Sans OTel exploitable, le coût se lit dans `/usage` avant et après. Gain attendu : jusqu'à ~8 à 16 % de la dépense des sous-agents d'arrière-plan en interactif, d'après le gist. À faire seulement si les sessions interactives lancent souvent des agents en arrière-plan.
- Vérifier la documentation de `CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES` avant de la recommander dans le kit (`cost-kit-install`).
