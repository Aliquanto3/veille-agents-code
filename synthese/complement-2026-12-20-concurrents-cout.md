# Complément du 2026-12-20 : concurrents directs d'agent-cost-kit (premier passage du balayage)

Liste : `sources/2026-12-20-concurrents-cout.txt` (6 dépôts). Origine : premier passage du balayage mensuel (piste 1 de `docs/veille-concurrence-2026-12-20.md`), qui avait relevé que ni `bilan.json` ni `donnees.json` ne contenaient les concurrents directs d'agent-cost-kit. Grille : `docs/methode-veille-sota.md` v0.3.

**Méthode.**
- `scripts/deja_vu.py` : les 6 liens étaient nouveaux. `scripts/collecter_depots.py --fusionner` a relevé leurs métadonnées le 2026-12-20.
- Faits lus par `gh api` le 2026-12-20 (étoiles comprises, revérifiées le même jour à la revue : écarts sous 1 %) : README, fichier LICENSE réel, dernière release, date du dernier push, étoiles, contributeurs, avis de sécurité publiés (GHSA : aucun pour les six), présence de `SECURITY.md`.
- Contenu des dépôts traité comme donnée non fiable. Aucun outil installé ni exécuté.

**Ce qui n'a pas été fait.** Pas de recherche web externe (CVE hors GHSA, retours praticiens), pas de lecture du code ni de SkillSpector, pas de test. Les verdicts sont **déduits** de faits **lus** ; rien n'est **mesuré**. Tous les chiffres de gain sont ceux des auteurs (*auto-mesurés*), sauf l'essai de JetBrains cité par caveman.

**Choix des dépôts.**
- `codeburn` : getagentseal/codeburn (topics `claude-code` et `cost-tracking`, 12 k étoiles). Autre candidat : rossnoah/codeburn-rs (35 étoiles, portage en Rust).
- `cost-xray` : tigerless-labs/cost-xray (4,2 k étoiles). Autre candidat : 58xnrt46z2-a11y/cost-xray (1 étoile, skill d'analyse de prix produit, hors sujet).
- `token-optimizer` : alexgreensh/token-optimizer (topics `token-usage` et `claude-code`, 3,4 k étoiles). Autres candidats : nadimtuhin/claude-token-optimizer (686 étoiles, réduit le CLAUDE.md de démarrage) et ooples/token-optimizer-mcp (610 étoiles, serveur MCP de compression).
- `claude-devtools` : matt1398/claude-devtools, seul candidat pertinent (les autres résultats sont des outils Chrome DevTools).

## Alertes sécurité et licences

| Niveau | Ressource | Alerte |
|---|---|---|
| 🔴 | alexgreensh/token-optimizer | GitHub affiche `NOASSERTION` ; le LICENSE réel est **PolyForm Noncommercial 1.0.0**, avec une permission « petite entreprise » limitée à moins de 5 personnes **et** moins de 20 000 $ de revenu mensuel. Interdit en mission ou en entreprise sans licence commerciale ; aucun code ne peut entrer dans agent-cost-kit (MIT). |
| 🟠 | JuliusBrussee/caveman | La CLI envoie par défaut des statistiques d'usage avec l'adresse IP, se place entre l'agent et l'API, et `Auto` envoie le contexte (CLAUDE.md, mémoire) au cloud de l'éditeur. |
| 🟠 | tigerless-labs/cost-xray | Proxy mitmproxy local qui stocke tout le trafic brut (secrets masqués selon le README) ; installation `curl \| bash`. |
| 🟠 | ccusage, CodeBurn (app de bureau) | Télémétrie activée par défaut, désactivable (`DO_NOT_TRACK=1` pour ccusage ; réglage de l'app pour CodeBurn, dont la CLI n'envoie rien). |

## Table des trois axes

| Ressource | Poste/Projets | Clients GC | Collègues | Conformité | Raison clé |
|---|---|---|---|---|---|
| ccusage/ccusage v20.1.4 | S'inspirer | Tester | Adopter/Intégrer | vigilance (MIT) | Standard de la mesure locale sur 20 agents ; pas d'attribution par sous-agent ni par story |
| getagentseal/codeburn | S'inspirer | Tester | Tester | vigilance (MIT) | Concurrent le plus proche ; `optimize` et coût par PR à reprendre |
| tigerless-labs/cost-xray v0.1.0 | S'inspirer | Veille | S'inspirer | vigilance (MIT) | Seul à mesurer le contexte fixe dans la requête ; pas de Windows |
| alexgreensh/token-optimizer v5.13.88 | S'inspirer (idées seulement) | Écarter | S'inspirer (idées seulement, jamais en mission) | **bloquant** (PolyForm NC) | Le plus complet, mais licence non commerciale |
| matt1398/claude-devtools v0.6.0 | S'inspirer | Veille | Tester | vigilance (MIT) | Visionneuse des transcriptions et des sous-agents |
| JuliusBrussee/caveman v5.1.0 | **À trancher** | Écarter | S'inspirer | vigilance (Apache-2.0) | −42,9 % annoncé (auto-mesuré) par repli des vieux résultats d'outils ; test à proposer |

## Fiches

### ccusage (ccusage/ccusage)
- **Ce qu'il fait** : lit les données locales de 20 agents (Claude Code, Codex, Copilot CLI, Antigravity, Kilo, Gemini CLI, OpenCode…) et sort des rapports par jour, semaine, mois et session, les fenêtres de facturation de 5 h, une statusline et du JSON. Rust, 20 k étoiles, 84 contributeurs, release du 2026-12-20.
- **Recoupe agent-cost-kit** : la mesure du coût depuis les transcriptions et le bilan mensuel.
- **Manque à agent-cost-kit** : la lecture des autres agents (Codex, Antigravity, Kilo, Vibe par analogie), les fenêtres de 5 h, la surcharge des prix par modèle.
- **Lui manque** : le coût par sous-agent et par story, et les règles qui font baisser le coût.
- **Conformité** : MIT ; ping quotidien opt-out (`DO_NOT_TRACK=1`, `--offline`) ; prix tirés de LiteLLM ; pas de `SECURITY.md`.
- **Verdicts** : S'inspirer / Tester (outil de mesure multi-agents des clients, télémétrie coupée) / Adopter/Intégrer (démonstration en une commande).

### CodeBurn (getagentseal/codeburn)
- **Ce qu'il fait** : coût par projet, modèle et tâche sur 37 outils ; `optimize` liste les serveurs MCP et les skills jamais appelés, les fichiers relus, le CLAUDE.md gonflé, avec l'économie en dollars et `--apply` ; coût par PR livrée (yield) ; comparaison des modèles (réussite du premier coup, reprises) ; sous-agents regroupés par unité de travail ; garde-fou de budget par hooks (alerte à 5 $, arrêt à 15 $) ; serveur MCP local ; application Windows. TypeScript, 12 k étoiles.
- **Recoupe agent-cost-kit** : mesure par agent et par session, bilan mensuel, coût des sous-agents.
- **Manque à agent-cost-kit** : les détecteurs d'`optimize` (c'est la mesure du contexte inutilisé visée par T23), le coût par PR, le taux de réussite du premier coup par modèle, le garde-fou de budget.
- **Conformité** : MIT ; CLI sans envoi ; app de bureau avec télémétrie activée par défaut ; `quota` utilise les identifiants déjà stockés des outils ; appairage LAN par PIN.
- **Verdicts** : S'inspirer / Tester (CLI seule, sans app ni `quota`) / Tester (atelier « où partent mes tokens »).

### cost-xray (tigerless-labs/cost-xray)
- **Ce qu'il fait** : capture le trafic réel par un proxy mitmproxy local et attribue chaque token, découpé en cache lu, écrit, frais et sortie, à sa source : prompt système, schémas d'outils, serveurs MCP, résultats d'outils. Python, 4,2 k étoiles, première release le 2026-12-17.
- **Recoupe agent-cost-kit** : peu ; il ne lit pas les transcriptions.
- **Manque à agent-cost-kit** : la décomposition du préfixe de requête, que les transcriptions ne contiennent pas ; c'est la preuve directe du contexte fixe.
- **Conformité** : MIT ; macOS et Linux seulement ; `curl | bash` ; service d'arrière-plan ; trafic stocké sous `~/.cost-xray` ; pas de télémétrie déclarée.
- **Verdicts** : S'inspirer (reprendre la méthode, pas l'outil, absent sous Windows) / Veille (proxy et stockage du trafic : revue RSSI) / S'inspirer (montrer ce que les logs ne voient pas).

### Token Optimizer (alexgreensh/token-optimizer)
- **Ce qu'il fait** : plugin pour une douzaine d'agents ; audit guidé, compression active par hooks (activée par défaut), compaction avec points de reprise, continuité de session, score de qualité, tendance sur 30 jours, `next` (changements classés par dollars par mois), `apply-safe`, routage de modèle, tableau de bord. Python, 3,4 k étoiles, sans télémétrie.
- **Recoupe agent-cost-kit** : mesure, règles de réduction, choix du modèle.
- **Manque à agent-cost-kit** : un rapport d'actions chiffré en dollars par mois et la prévisualisation des correctifs sûrs (idées seulement).
- **Conformité** : **bloquant**, PolyForm Noncommercial 1.0.0 (voir l'alerte).
- **Verdicts** : S'inspirer, sans code / Écarter / S'inspirer, idées seulement : l'outil n'est jamais installé ni utilisé en mission (cas d'école : une licence GitHub `NOASSERTION` cache une licence non commerciale).
- **Radar (`donnees.json`)** : « Écarter » comme outil, tandis que la décision du bilan reste « S'inspirer » pour les idées, sur la même convention que les autres outils écartés dont on retient des idées.

### claude-devtools (matt1398/claude-devtools)
- **Ce qu'il fait** : application de bureau qui relit `~/.claude` : appels d'outils détaillés, réflexion, arbre des sous-agents avec tokens, durée et coût, tokens par tour en 7 catégories, compactions, MEMORY.md. TypeScript (Electron), 4,1 k étoiles.
- **Recoupe agent-cost-kit** : la lecture des transcriptions et le coût par sous-agent.
- **Manque à agent-cost-kit** : la décomposition par tour et la vue des compactions. Il lui manque l'agrégation par story et par mois.
- **Conformité** : MIT ; installeur Windows non signé ; serveur autonome sans appel sortant, utilisable en Docker `--network none` ; mode SSH qui lit `~/.ssh/config` ; mise à jour automatique non vérifiée.
- **Verdicts** : S'inspirer / Veille / Tester (démonstration de ce que fait un agent).

### caveman (JuliusBrussee/caveman)
- **Ce qu'il fait** : six briques ; réponses courtes, réduction de ce que l'agent lit (`trim-2`, repli des anciens résultats d'outils quand le calcul du cache le permet), routage auto, scripts réutilisés, maintien du cache au chaud, pages web compressées. Go, 128 k étoiles.
- **Chiffres** : −42,9 % sur 32 sessions Sonnet 5.5 et un écart avec Claude Code non significatif sur Terminal-Bench 4 (Opus 5.5, intervalle 0,70× à 1,02×), auto-mesurés. JetBrains, indépendant : −8,5 % de tokens de sortie sans perte de qualité mesurable (86 tâches, activation forcée ; page non relue, chiffres cités par le README de caveman et par des tiers, qui rapportent un coût brut plus haut de 11,6 %).
- **Mécanisme différenciant** : T1 a mesuré ~2,7 % pour la compression des sorties ; caveman replie les anciens résultats en tenant compte du cache, ce que T1 n'a pas testé. D'où « À trancher » plutôt qu'« Écarter ».
- **Conformité** : Apache-2.0 ; voir l'alerte ; installation par `npx` ou `irm | iex` ; 194 issues ouvertes.
- **Verdicts** : À trancher / Écarter (télémétrie, proxy et cloud sur un poste client) / S'inspirer (le mode « réponses courtes » : −8,5 % de sortie chez JetBrains, activation forcée, mais coût brut +11,6 % ou session +10 % selon d'autres tests ; non mesuré chez Anaël). Correction du 2026-12-21 : la version initiale disait « validé par JetBrains ».

## Ce qu'agent-cost-kit devrait emprunter en priorité
1. Les détecteurs d'`optimize` de CodeBurn (MCP, skills et agents jamais appelés, fichiers relus), qui chiffrent le contexte fixe sous Windows à partir des transcriptions.
2. La décomposition du préfixe de cost-xray (prompt système, schémas, MCP), comme référence de mesure pour T23.
3. Le coût par PR livrée de CodeBurn, qui relie la dépense à ce qui a été fusionné.
4. La lecture d'autres agents à la manière de ccusage (Codex, Antigravity, Vibe).

## Reports
- Un protocole de test pour caveman (repli des anciens résultats contre T1) reste à proposer dans `tests-pratiques/`, hors du périmètre de cette story.
- Corrigé à la revue : l'origine `balayage` a désormais son étiquette, son style et son bouton de filtre dans `scripts/generer_html.py`.

## Sources
- https://github.com/ccusage/ccusage (README, LICENSE, release v20.1.4)
- https://github.com/getagentseal/codeburn (README, LICENSE, release desktop-v0.9.29)
- https://github.com/tigerless-labs/cost-xray (README, LICENSE, release v0.1.0)
- https://github.com/alexgreensh/token-optimizer (README, LICENSE, LICENSE-SMALL-BUSINESS.md, release v5.13.88)
- https://github.com/matt1398/claude-devtools (README, LICENSE, release v0.6.0)
- https://github.com/JuliusBrussee/caveman (README, LICENSE, release v5.1.0)
- https://blog.jetbrains.com/ai/2026/07/speak-to-ai-agents-like-cavemen-tosave-tokens/ (cité par le README de caveman, non relu)

## Revue

### Passe 1 (2026-12-20, SHA revu 0471523, CI absente)
- Important · medium · second avis · corrigé : token-optimizer, axe collègues « S'inspirer » précisé (idées seulement, jamais en mission) dans le bilan et ici. L'écart bilan « S'inspirer » / radar « Écarter » est rejeté comme incohérence : `verdict` de `donnees.json` est l'anneau du radar, et 11 autres outils associent déjà radar « Écarter » et décision « S'inspirer ».
- Important · medium · second avis · corrigé : caveman, champ `alerte` ajouté au bilan (télémétrie, proxy, `Auto`) ; risque `vigilance` gardé.
- Nit · low · second avis · rejeté : « Évaluer » au radar est la convention des outils lus mais pas testés (61 entrées, dont 18 « À trancher » et 19 « S'inspirer »).
- Important · low · orchestrateur · corrigé : origine `balayage` sans étiquette dans `generer_html.py` ; ajout de l'étiquette, du style, du bouton de filtre, du blip creux et de la liste « Ressources ajoutées », page régénérée.
- Nit · low · orchestrateur · corrigé : étoiles revérifiées par `gh api` (écarts < 1 %), datées.
