# T20 code mode de Claude Code : résultats

Test mené le 2026-12-05 (validé par Anaël le même jour), protocole `protocole.md`. Toutes les sessions passent par l'abonnement : les coûts sont l'estimation client `total_cost_usd`, pas une facture.

## 1. Résultat en quatre lignes

- **`claude -p` n'honore pas le code mode** (Claude Code 2.1.337, mesuré) : avec `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1` dans l'environnement du processus, l'outil `REPL` n'apparaît jamais, même nommé dans `--tools`. Aucun message ne le signale.
- C'est conforme à la doc, qui ne promet le mode qu'en « session `claude` interactive dans un terminal » (lu). Elle ajoute une confirmation au premier lancement (« Yes, turn on Code Mode »), qu'un `-p` ne peut pas donner.
- **Arrêt à la phase 0**, comme le prévoit la consigne : pas de phase 1, pas de bras B-code. Les questions 2 et 3 (hook après édition et `deny` vus dans un bloc `REPL`, sous-agent avec `REPL`) restent sans réponse, faute de mode actif.
- **Coût : 0,08 $** (3 sondes) ; 3,60 $ avec la moitié du bras A commun, que T20 n'utilise finalement pas.

**Décision.** Pas de code mode pour `dev-story` à ce stade : rien n'est mesurable en headless, et la chaîne du kit tourne en sous-agents lancés sans terminal. À reprendre seulement si une version de Claude Code l'ouvre à `-p` ou au SDK (à surveiller dans le changelog), ou par une mesure interactive faite par Anaël (protocole prévu : 2 stories, `mesurer-couts`, sans conclusion statistique).

## 2. Phase 0

**Versions.** Claude Code 2.1.337 (build natif, ≥ 2.1.323 exigé), Git for Windows présent, Windows 11. Modèles `claude-haiku-5-5` et `claude-sonnet-5-5` (tous deux admis par la doc).

**Lu.** https://code.claude.com/docs/en/code-mode, le 2026-12-05 (lecture complète). Points utiles : surface « interactive `claude` session in a terminal » ; confirmation au premier lancement, réponse enregistrée dans `~/.claude.json` ; la variable est ignorée dans les réglages de projet ; un sous-agent doit avoir `REPL` dans `tools` ; règles `deny`/`ask` et hooks `PreToolUse` s'écrivent sous le nom habituel de l'outil (`Bash`), y compris pour les appels faits depuis le code ; un hook `PreToolUse` sur `REPL` lit `tool_input.code`, un `PostToolUse` sur `REPL` lit `tool_response` ; un `PreToolUse` qui n'aboutit pas fait refuser l'appel, un hook qui échoue autrement le laisse passer sauf `"onFailure": "block"`. La doc donne la règle (affirmé par l'éditeur) ; le test devait la vérifier.

**Dispositif.** Dossier jetable `scratchpad\t20\p0` (dépôt git d'un fichier), `.claude/settings.json` avec deux règles `deny` (`Bash(curl *)`, `Bash(rm *)`) et un hook de journal sur `PreToolUse`, `PostToolUse` (matcher `*`) et `Stop`. Variable posée seulement dans l'environnement du processus lancé, par un lanceur Python ; `~/.claude/settings.json` non modifié ; `--setting-sources project,local`.

| Sonde | Modèle | `--tools` | Outils annoncés à l'init | Réponse | Coût |
|---|---|---|---|---|---|
| 1 | Haiku 5.5 | `Read,Edit,Write,Glob,Grep,Bash,REPL` | Bash, Edit, Glob, Grep, Read, Write | liste sans REPL | 0,002 $ |
| 2 | Sonnet 5.5 | par défaut | 27 outils, sans REPL | liste sans REPL | 0,047 $ |
| 3 | Sonnet 5.5 | `…,Bash,REPL` et `--allowedTools REPL` | Bash, Edit, Glob, Grep, Read, Write | « PAS DE REPL. » | 0,028 $ |

Le journal de débogage (`--debug-file`) ne contient aucune ligne sur le code mode : `-p` l'écarte sans le dire (mesuré). Les hooks de projet fonctionnent en `-p` sous Windows : le hook `Stop` s'est déclenché aux trois sondes (mesuré).

**Critère d'arrêt.** La consigne d'orchestration prévaut sur le repli du protocole (« 2 stories en session interactive ») : une session interactive n'est pas à la portée d'un agent headless. Arrêt.

## 3. Phase 1

Non jouée. Le bras témoin A (12 runs) a été joué pour T19 avec les réglages prévus pour les deux tests (`tests-pratiques/T19-trail-code/resultats.md`, section 3) ; il resterait réutilisable si un bras B-code devenait possible en headless, à version de Claude Code égale.

## 4. Coût

| Poste | Coût |
|---|---|
| Phase 0 (3 sondes) | 0,08 $ |
| Moitié du bras A commun (règle de l'orchestrateur) | 3,52 $ ; T20 s'est arrêté avant les runs du bras A (7,04 $), qui n'a servi qu'à T19 |
| **Total T20** | **0,08 $** dépensés en propre (3,60 $ avec la moitié de A) sur 10 $ |

## 5. Limites et pièges

- La conclusion porte sur Claude Code 2.1.337. Le mode est expérimental et peut changer à chaque version.
- On ne sait pas si l'absence de la confirmation de premier lancement (jamais donnée sur ce poste, `~/.claude.json` n'a pas été touché) suffit à l'expliquer, ou si `-p` est exclu par construction. Une session interactive d'Anaël trancherait (`/status` montre la raison).
- Piège relevé en passant, utile à tous les bancs : en `-p` avec `--setting-sources project,local`, les connecteurs claude.ai (Gmail, Calendar, Drive, Docs, Hugging Face…) se chargent quand même, et `--tools` ne les retire pas. Selon le moment où ils se connectent, ils ajoutent jusqu'à ~65 k tokens de définitions d'outils au premier appel (mesuré en phase 0 de T19 : 81,9 k au lieu de 17,3 k). `--strict-mcp-config` ou `ENABLE_CLAUDEAI_MCP_SERVERS=false` les retirent (mesuré : `mcp_servers` vide à l'init). Le banc `banc-rejeu` (T3, T4 bis, T6) n'avait ni l'un ni l'autre, mais ses 76 runs n'en portent pas trace : premier appel entre 10,8 k et 16,1 k tokens, aucun outil MCP appelé (vérifié dans `banc-rejeu/donnees/runs.jsonl`). Le risque vaut pour tout banc relancé désormais sans ces options.

## 6. Fichiers

- `donnees/sondes-phase0.json` : les trois sondes (outils annoncés, réponse, coût).
- Le script commun aux deux tests est `tests-pratiques/T19-trail-code/scripts/t19t20.py` (bras `c` prévu, non joué).
