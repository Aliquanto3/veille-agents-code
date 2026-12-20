# T24 caveman : résultats

Protocole et adaptations : `protocole.md`. Banc : `scripts/t24.py` (copie adaptée de `T21-unhobbling/scripts/t21.py`), pare-feu : `scripts/pare_feu.ps1`, plan de la phase 1 : `scripts/plan_t24.json` (graine 20261220). Runs : `donnees/runs.jsonl` (rep 0 = phase 0), sondes : `donnees/sondes.jsonl`. Coûts : estimation client `total_cost_usd` de Claude Code sur l'abonnement, pas une facture.

## Phase 0 (2026-12-20, 1,09 $ sur 1,50 $) : faisable, aucun critère d'arrêt atteint

### Environnement (mesuré)
- Claude Code 2.1.353, Sonnet 5.5, effort medium. Connexion claude.ai, forfait `max` / `max_20x` selon `claude auth status`. Anaël parle d'un abonnement Ultra : l'écart reste à éclaircir, il ne change que les limites de quota.
- Consigne `dev-story` : corps identique à agent-cost-kit v0.31.0 (commit `13282af`) et au bras A de T21.
- Binaires `bin-v5.1.0` (release du 2026-11-30), téléchargés par `gh release download` :
  - `caveman-proxy_win32_amd64` SHA-256 `97ded37f…ce72` ;
  - `caveman-mcp_win32_amd64` SHA-256 `539b5e42…5d70`.

  Les empreintes sont identiques à celles de GitHub et de `checksums.txt`. Le `checksums.txt` est signé (bundle sigstore) : la signature est valide avec la clé publique embarquée dans le paquet npm `@caveman-ai/cli` 5.1.0 (archive `e94c1649…e70b`, extraite sans lancer de script).
- Source lue au commit `35c0b30` (tag `v5.1.0`), clone superficiel dans le scratchpad.

### Lecture du code (lu)
- **Le paquet npm ne contient pas le proxy** : la CLI (JavaScript) télécharge à la demande des binaires Go signés.
- **Sur un abonnement, le proxy fait suivre les requêtes sans compresser** tant que la session ne porte pas l'outil `caveman_retrieve`, fourni par `caveman-mcp` (message `SUBSCRIPTION_NO_RECOVERY_NOTE` de la CLI). Le bras B charge donc aussi ce serveur MCP : voir « Adaptation après la phase 0 » dans `protocole.md`.
- `caveman wrap claude` pose aussi un plugin temporaire avec 10 hooks de cycle de vie et un hook `shrink-hook`. Ces hooks relancent la CLI Node à chaque événement, et l'un d'eux appelle le module `learn-autopilot`. Ils sont exclus du banc (pas de CLI). Conséquence : la réécriture des commandes Bash bruyantes par `caveman shrink` n'est pas mesurée.
- Appels réseau du proxy (code Go, hors tests) :
  - vers le fournisseur de la requête (ici `api.anthropic.com`), y compris le maintien du cache au chaud ;
  - vers Caveman Cloud (`cloudlink`), seulement avec une session connectée (`cloud.json` et identifiants dans `CAVEMAN_HOME`) ; `CAVEMAN_OFFLINE=1` coupe aussi ces envois ;
  - import d'usage claude.ai, seulement si `CAVEMAN_CLAUDE_SESSION_KEY` et `CAVEMAN_CLAUDE_ORG_ID` sont posés (ils ne le sont pas).

  `caveman-mcp` sans argument n'expose que `caveman_retrieve`, qui lit `ccr.db` en local. Aucune vérification de mise à jour dans le proxy ni dans le MCP.
- **SkillSpector 2.12.0 `--no-llm`**, rapports dans le scratchpad :
  - paquet npm : 100/100, DO_NOT_INSTALL, 147 constats. Ils visent la CLI, qui n'est pas exécutée : écritures dans `~/.claude/settings.json` et les configurations d'autres agents, `curl | bash` d'un installateur tiers dans un registre d'agents, et une skill de mise en place qui dit à l'agent de faire une requête de vérification « sans demander la permission » ;
  - code de `caveman-mcp` : 18 constats, tous dans le mode `codemode`, qui lit les configurations MCP des autres agents dans le dossier personnel. Ce mode n'est pas lancé, et le dossier personnel des runs est un dossier vide du scratchpad.

  Rien de bloquant pour les deux binaires exécutés. Risque résiduel accepté : binaires compilés par l'éditeur, signés mais non reconstruits.

### Montage et conformité (mesuré)
- **Pare-feu** : deux règles sortantes posées le 2026-12-20 avec l'accord d'Anaël (UAC) :
  - `caveman-proxy.exe` est bloqué hors des plages d'entrée d'Anthropic (160.79.104.0/23, 153.61.224.0/22, 2607:6bc0::/48) et du bouclage ;
  - `caveman-mcp.exe` est bloqué hors du bouclage.

  `api.anthropic.com`, `platform.claude.com` et `claude.ai` résolvent dans ces plages.
- Sondes (« ne fais rien ») : la consigne d'agent est chargée, l'outil `mcp__caveman__caveman_retrieve` est présent dans les deux modes du proxy, et l'unique requête passe par le proxy. Le mode `compress` démarre en profil `max` (`trim_level: smart_max`, `toolschema_strip: shrink`). Le premier appel pèse 11 718 tokens en `compress` contre 13 134 en `record`, soit −10,8 %, effet du catalogue d'outils raccourci.
- Échantillonneur réseau : 127 à 135 relevés par run complet. **Une seule adresse distante vue, `2607:6bc0::10` (Anthropic).** Le premier essai ne relevait rien : la sortie française de `netstat` ne se décodait pas en cp1252 et le thread mourait sans bruit. Corrigé (page de code OEM, erreurs comptées dans le bilan) avant les runs complets.
- **Aucun préfixe de jeton Anthropic** dans les fichiers laissés par caveman (`caveman.db`, `ccr.db`, `run/8787.json`, `runtime/session.key`, journal).
- **Comptage** : le journal du proxy et la transcription donnent exactement les mêmes tokens, requête par requête et en somme, dans les deux modes. En `compress` : 34 + 51 701 + 650 005 = 701 740 en entrée, 29 272 en sortie. Écart de 0 %, sous le seuil de 1 %.

### Runs complets sur s32 (une exécution par mode, à ne pas comparer)

| Run | Coût | Tours | Contexte max | Tokens lus / écrits en cache | Sortie | Tests cachés | Lint | Ruptures de cache | Rappels |
|---|---|---|---|---|---|---|---|---|---|
| s32-r0 (`record`) | 0,420 $ | 28 | 52 960 | 749 885 / 45 578 | 16 261 | 20/23 | propre | 0 | 0 |
| s32-b0 (`compress`) | 0,565 $ | 20 | 57 669 | 650 005 / 51 701 | 29 272 | 20/23 | propre | 0 | 0 |

- En `compress`, le proxy a appliqué sur 17 requêtes l'ordre canonique des outils et le catalogue raccourci, et sur 16 requêtes la compression des résultats d'outils (`caveman-compression`). Seuls 3 résultats ont réellement été réduits : 2 934 → 2 776, 1 517 → 1 011 et 551 → 455 tokens, soit environ 760 tokens de contenu frais en moins sur la session.
- **Aucun repli des anciens résultats** (`cache_epoch` vide) : la session reste sous 58 k tokens, sans pause, et le cache écrit à 1 h n'expire jamais.
- Le TTL scindé et `clear_thinking` ne jouent pas, comme prévu sur un abonnement. La baisse d'effort sur les tours mécaniques ne s'est pas déclenchée.
- L'écart de coût vient surtout de la sortie de l'agent, presque doublée (29 k contre 16 k tokens). Sur un seul run, il ne dit rien de caveman.
- **Maintien du cache au chaud** : dans les deux modes, le proxy planifie une requête de fin de session (`cache warm plan`, `main/end/1h`). Le banc arrête le proxy 3 s après le run, donc elle ne part jamais. En usage réel, elle partirait et coûterait du quota sans apparaître dans les transcriptions. Ce coût n'est pas mesuré ici.

### Ce que la phase 0 laisse prévoir
Sur ces stories courtes (contexte de 50 à 100 k, pas de pause), caveman ne peut agir que sur deux leviers : le catalogue d'outils raccourci, qui porte sur des tokens lus depuis le cache à 0,1×, et quelques résultats d'outils raccourcis. Le levier différenciant (repli des anciens résultats) a peu de chances de se déclencher. Une baisse de −15 % paraît peu probable. La phase 1 reste le seul moyen de le vérifier, au plafond prévu.
