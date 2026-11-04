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

## T17b : session interactive (2026-11-04, 2.1.318)
Budget initial 0,50 $, relevé de quelques dollars par Anaël en cours de test. **Coût réel : ~1,0 $** en équivalent API, dont ~0,93 $ pour l'orchestrateur Opus. Chaque session écrivait ~40 k tokens en cache, parce que le dossier jetable placé sous `GitHub\` (déjà approuvé, ce qui évite le dialogue de confiance) charge les skills et le `CLAUDE.md` parents. Pour la prochaine fois : orchestrateur Haiku ou dossier sans parent chargé.

### Documentation
- La variable **n'est pas documentée** : absente de la page des variables d'environnement (code.claude.com/docs/en/env-vars, entre `CLAUDE_CODE_DISABLE_ADVISOR_TOOL` et `CLAUDE_CODE_DISABLE_AGENT_VIEW`), et absente du fil anthropics/claude-code#86879 (demande de réglage officiel, ouverte, 12 commentaires au 2026-11-04). Ce fil ne cite que `CLAUDE_CODE_AGENT_PROGRESS_SUMMARIES`, qui ne peut qu'**activer** le résumé (`0` compte comme activé).
- D'après le binaire : `ct = enableSummarization && !env.CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES`, avec l'événement `subagent_progress_summaries_off`. La variable figure dans la liste des variables acceptées dans le bloc `env` des réglages, aux côtés de `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` et `DISABLE_TELEMETRY`. Elle est probablement récente (le fil la cite jusqu'à 2.1.314 sans la connaître) ; non documentée, elle peut changer sans préavis.

### Protocole réel
`donnees/t17b-lancer.ps1` : `claude` **interactif** dans une nouvelle fenêtre de console (`Start-Process`), Opus 5.5 en effort low, kit 0.16.1, `--debug-file`, sans hook. Un sous-agent `lookup` (Haiku) répète 8 fois `sleep 15` puis lit un fichier, pour durer ~3 min avec un transcript qui change à chaque tick. Extraits de journaux : `donnees/t17b-*-extrait.log`.
- En interactif, l'outil Agent n'a pas de paramètre `run_in_background` : tous les sous-agents, y compris ceux du kit, partent en arrière-plan et sont donc **tous** concernés par le résumé.
- Premier essai (`essai0`) : agents de 7 à 23 s, le résumé démarre puis s'arrête sans aucun tick (intervalle ~30 s). Les agents courts ne paient rien.

| Bras | Requêtes `agent_summary` | Requêtes de l'agent | Durée de l'agent |
|---|---|---|---|
| sans variable | **5** (une toutes les ~32 s) | 21 | 3 min 14 |
| variable posée dans le processus | **0**, journal `No progress summaries … is set` | 18 | 2 min 39 |
| variable dans le bloc `env` d'un `settings.json` de projet | **0**, même ligne | 18 | ~3 min |

### Coût du résumé (bras sans variable, prix Haiku 5.5)
- 5 résumés : 38 k tokens d'entrée **non mis en cache** (7 à 8 k par appel), 199 k lus en cache (le contexte de l'agent, qui grossit : 13 k puis 68 k), 1,3 k en sortie, soit **~0,0065 $**.
- Agent lui-même : ~0,021 $. Le résumé ajoute donc **~31 %** à la dépense visible de l'agent (24 % du total agent + résumé). C'est plus que les 15 à 20 % du gist, parce que l'agent est court et peu chargé et que les ~7,5 k tokens frais par appel pèsent proportionnellement plus. Sur la session entière (orchestrateur Opus compris), c'est 2,4 %.
- Le résumé tourne sur le modèle de l'agent : pour un dev-story Sonnet ou un reviewer Opus de 20 min, à contexte de 100 à 200 k, on attend ~40 ticks qui relisent chacun tout le contexte. L'ordre de grandeur (+15 à +30 % sur l'agent) reste à confirmer, et il ne concerne que l'interactif.
- Aucun effet de bord observé avec la variable : l'agent finit, la notification arrive et l'orchestrateur répond. Seule perte : la ligne d'état de 3 à 5 mots sous l'agent.

### Conclusion T17b
- En interactif, le résumé coûte cher par rapport à l'agent qu'il décrit, et la variable le coupe proprement, que ce soit dans le processus ou dans le bloc `env` des réglages. **Recommandation** : la proposer dans `cost-kit-install` comme **réglage optionnel** (`"env": { "CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES": "1" }` dans `~/.claude/settings.json`), en précisant qu'elle n'est pas documentée, qu'elle est à revérifier à chaque version (chercher `No progress summaries` dans un `--debug-file`) et qu'elle fait perdre la ligne d'état. Les runs headless (`-p`) n'en ont pas besoin. La décision d'adopter revient à Anaël.
- Le hook flamerix est définitivement écarté.
- Piste : signaler la variable dans #86879, pour que l'équipe la confirme ou la documente (action publique, à valider par Anaël).

### Incident pendant le test
À 16:26:17, `/auto-mode-setup` a été tapé dans la fenêtre du premier essai (pas par l'orchestrateur, dont les outils étaient limités à Read, Glob, Grep et Agent). La commande a écrit dans `~/.claude/settings.json` (« environment; kept 24 existing environment entries »). Je n'y ai pas touché ; à vérifier par Anaël.
