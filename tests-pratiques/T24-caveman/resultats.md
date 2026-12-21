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

## Phase 1 (2026-12-20 20 h 21 → 2026-12-21 0 h 32, 18,40 $) : caveman coûte 13 % de plus, verdict « Écarter »

32 runs, 4 stories × 4 répétitions × 2 bras, dans l'ordre tiré de `scripts/plan_t24.json`. Le lot s'est arrêté au plafond de 19 $ avant le dernier run (s78-a4), relancé seul avec un plafond par run abaissé à 0,75 $ (`T24_BUDGET_USD`) pour que le total reste sous 20 $ ; il a coûté 0,24 $. **Total du test : 19,49 $** (phase 0 et sondes comprises) sur 20 $. Tableaux : `uv run --no-project python -I scripts/rapport.py` ; décomposition : `scripts/decomposition.py`. Les métadonnées des requêtes du proxy (compteurs, empreintes, prix, sans contenu ni jeton) sont copiées dans `donnees/proxy/`.

### Résultats (mesuré)

| Story | Bras | Coût médian | Tours (méd.) | Pic de contexte (méd.) | Écrits en cache (méd.) | Sortie (méd.) | Tests cachés (moy.) | Lint propre |
|---|---|---|---|---|---|---|---|---|
| s32 | A direct | 0,459 $ | 25 | 52,8 k | 46,8 k | 21,1 k | 87,0 % | 4/4 |
| s32 | B caveman | 0,563 $ | 24 | 51,0 k | 60,7 k | 26,8 k | 87,0 % | 4/4 |
| s42 | A | 0,500 $ | 36 | 57,5 k | 48,0 k | 22,7 k | 81,4 % | 4/4 |
| s42 | B | 0,550 $ | 30 | 48,2 k | 63,4 k | 22,1 k | 82,1 % | 4/4 |
| s64 | A | 0,854 $ | 64 | 94,8 k | 86,7 k | 30,0 k | 75,0 % | 4/4 |
| s64 | B | 0,986 $ | 64 | 67,2 k | 118,0 k | 29,5 k | 80,6 % | 4/4 |
| s78 | A | 0,348 $ | 28 | 39,4 k | 30,7 k | 16,2 k | 100,0 % | 4/4 |
| s78 | B | 0,351 $ | 24 | 40,0 k | 30,5 k | 17,9 k | 98,9 % | 4/4 |

- **Coût B/A (somme des médianes par story) : +13,4 %, IC 95 % bootstrap apparié [+6,2 ; +23,8]** (16 paires, 10 000 tirages). Moyenne par run : 0,536 $ contre 0,614 $ (+14,4 %). B est plus cher dans les 4 stories.
- Tests cachés : 85,8 % (A) contre 87,1 % (B), écart +1,3 point, IC [−0,6 ; +3,1]. Lint propre 16/16 dans les deux bras. Un run B (s64-b4) a atteint le plafond de 1 $ (15/18 tests cachés) : son coût est censuré, ce qui avantage B.
- Conformité : aucune connexion hors des plages d'Anthropic sur 2 718 relevés, aucun préfixe de jeton sur le disque, aucune rupture de cache signalée par le proxy, écart nul entre les tokens du proxy et ceux de la transcription.

### Critère fixé avant les runs

| Condition | Résultat |
|---|---|
| Coût ≤ −15 % | non (+13,4 %) |
| Borne haute de l'IC sous 0 | non (+23,8 %) |
| Réussite ≥ A − 5 points | oui |
| Lint ≥ A | oui |
| Aucune rupture de cache | oui |
| Conformité (éliminatoire) | oui |

Le coût n'est ni à −15 % ni entre −5 et −15 % : **verdict « Écarter » sur l'axe poste et projets.**

### Pourquoi caveman coûte plus cher (mesuré, sauf mention)

Décomposition par poste au tarif de Sonnet 5.5 (lecture du cache 0,10 $/Mtok, écriture 1 h 4 $/Mtok, sortie 10 $/Mtok), recalcul exact du coût de chaque run :

| Poste, par run | A | B | Écart |
|---|---|---|---|
| Écriture en cache | 0,210 $ | 0,278 $ | **+0,068 $** |
| Sortie | 0,223 $ | 0,243 $ | +0,020 $ |
| Lecture du cache | 0,103 $ | 0,092 $ | −0,011 $ |
| Total | 0,536 $ | 0,614 $ | +0,077 $ |

1. **Raccourcir le passé force la réécriture du cache (≈ 90 % du surcoût).** Sur 438 requêtes B, 37 ont replié d'anciens résultats (`epoch-aged-compaction`, 13) ou remplacé un passage répété par un renvoi (`cross-turn-shingle-delta`, 24). Ces requêtes écrivent en moyenne 9 607 tokens en cache, contre 1 890 pour les autres, et portent 32 % de toutes les écritures de B. L'excédent, environ 18 k tokens par run à 4 $/Mtok, fait à lui seul l'écart d'écriture. Ce que caveman retire du passé était relu depuis le cache à 0,10 $/Mtok : il échange des lectures presque gratuites contre des écritures 40 fois plus chères. Sa règle (`ttl_aware`) vise un cache expiré ; sous Claude Code, le cache est écrit à 1 h et n'expire pas pendant un travail continu. Pourquoi la règle s'est déclenchée quand même n'est pas établi (hypothèse : un calcul fondé sur le cache de 5 min).
2. **Plus d'appels au modèle (≈ 25 % du surcoût).** 27 appels par run contre 24, à tours égaux et à sortie par appel égale. B lit les fichiers par Bash plutôt que par l'outil Read : `sed -n` 4,0 par run contre 2,4, `grep` 1,1 contre 0,1, Read 0,6 contre 2,2 (transcriptions, non versionnées). Les commandes relancées à l'identique restent rares (0,1 par run). La cause du changement d'outil n'est pas établie ; le catalogue d'outils raccourci (`toolschema-shrink`, appliqué à presque toutes les requêtes) est une piste.
3. **La compression elle-même rapporte peu.** caveman réduit de 54 % le contenu qu'il compresse (342 k → 157 k tokens estimés sur 122 requêtes) et de 21 % le volume relu par appel (32 k contre 41 k tokens), mais sur le poste le moins cher : −0,011 $ par run.

L'agent n'a jamais appelé `caveman_retrieve` : aucun original replié n'a manqué.

### Limites
- Une seule configuration : Sonnet 5.5 en effort medium, `claude -p`, abonnement Max, 4 stories courtes (pic de contexte de 32 à 100 k), sans pause. Sur un abonnement, le TTL scindé et `clear_thinking` ne jouent pas.
- Non mesuré : les hooks de la CLI (`shrink-hook`), et la requête de maintien du cache au chaud de fin de session, qui ajouterait du coût en usage réel.
- Le résultat ne vaut pas pour des sessions où le cache expire (pauses de plus d'une heure) ni pour des contextes beaucoup plus longs : c'est le cas que caveman vise, et il n'est pas testé ici.

### Ce que le test apprend au-delà de caveman
Sous Claude Code, un outil qui réécrit l'historique de la conversation (repli, compaction, changement de modèle d'un tour à l'autre) se paie en écritures de cache. Il ne peut être rentable que si le cache aurait expiré de toute façon. Réduire ce que l'agent écrit reste le levier : c'est l'objet du protocole T25 (PR #12).

### Nettoyage (2026-12-21)
Supprimés du scratchpad : les binaires `caveman-proxy` et `caveman-mcp`, l'archive npm, le clone des sources et les dossiers maison des runs (dont `ccr.db`, qui gardait les originaux en clair). Plus rien n'écoute sur le port 8787, aucun processus caveman. Vérifié aussi : rien dans les variables d'environnement, les tâches planifiées, les services, le démarrage automatique, `~/.claude` ni le profil. Les deux règles du pare-feu ont été retirées le 2026-12-21 à 7 h 19 (`scripts/pare_feu.ps1 retirer`, élévation acceptée par Anaël) ; plus aucune règle du groupe `T24-caveman`.
