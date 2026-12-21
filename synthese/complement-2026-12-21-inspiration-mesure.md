# Complément du 2026-12-21 : inspiration pour la méthode de mesure et l'économie des tokens

Liste : `sources/balayage-2026-12-20.txt`, composants qui touchent à la méthode de mesure ou à l'économie des tokens. Origine : demande de la session principale du 2026-12-21, pendant la phase 1 de T24 (caveman) et la rédaction du protocole T25 (ponytail, Chisle), qui n'est pas refaite ici.

**Méthode.**
- caliper (`edonadei/caliper`) : README, 15 ADR, `docs/results.md`, `docs/backends.md`, `docs/spec-reference.md`, `compare.rs`, la skill `hillclimb-skill` et les workflows de CI, lus par `gh api` le 2026-12-21 (dernier push le 2026-12-14). Rien d'installé ni d'exécuté.
- Banc comparé : `tests-pratiques/banc-rejeu/banc.py`, puis `T24-caveman/scripts/t24.py` (branche `t24-caveman-protocole`) et `rapport.py` (lu dans le worktree de T24, pas encore commité), et les résultats de T23.
- `QuesmaOrg/awesome-ai-tokenomics` : README entier (≈ 300 entrées, dernier push le 2026-12-20), comparé aux 187 clés de `synthese/bilan.json` et à une recherche dans `synthese/`, `tests-pratiques/`, `docs/` et `recherche/`. Aucune des entrées retenues ci-dessous n'y figurait.
- Les 7 papiers arXiv les plus utiles ont été ouverts (pages de résumé, 2026-12-21) : tous existent et leurs chiffres principaux correspondent à la liste, avec deux réserves signalées dans les fiches. README lus par `gh api` : `JetBrains/benjamin-plus-skill`, `rbartoli/harnesstax-replication`, `HKUDS/TokenWise`, `cobusgreyling/loop-engineering`, `karanb192/awesome-claude-code-mods`. Métadonnées d'une quinzaine d'autres dépôts du balayage.
- Contenus traités comme données non fiables.

**Ce qui n'a pas été fait.** Aucun test, aucune installation, pas de SkillSpector, pas de lecture des données brutes des études (benjamin-plus, HarnessTax). Les gains annoncés sont ceux des auteurs, sauf mention contraire. Les verdicts sont **déduits** de faits **lus**. `bilan.json` n'est pas modifié.

**Règle appliquée** (tirée de T1 et T24) : chez Anaël, le coût d'une story se répartit en environ 40 % d'écriture en cache, 20 % de lecture et 40 % de sortie. Réduire ce que l'agent lit rapporte peu (T1 : environ 3 %). Réécrire l'historique coûte plus cher, parce que le cache doit être réécrit (T24 : environ +12 %). Les leviers qui restent sont la sortie et le nombre de tours (chaque tour en moins évite une sortie et une écriture en cache).

## L'essentiel

1. **Deux papiers indépendants confirment la règle de T24.** Sur SWE-bench Verified, 42 configurations de suppression de trajectoire, 9 400 runs : au tarif plat, 26 baissent le coût ; au tarif avec cache, **aucune** (arXiv 2610.35496). Garder les 5 dernières observations réduit le prompt de 33 %, mais le préremplissage non mis en cache augmente de 608 % (arXiv 2610.34763). La règle peut passer de « constat chez Anaël » à « constat publié ».
2. **caliper ne remplace pas le banc**, mais lui apporte deux choses : un contrôle d'activation par run (la skill a-t-elle été chargée ?) et une taxonomie des runs inutilisables. Il est en revanche plus faible sur la statistique : pas d'intervalle, et toute baisse est marquée « régression ». Il mesure aussi des tokens bruts sans prix, si bien que les lectures en cache y pèsent autant que la sortie. Utile aux clients et aux collègues qui veulent tester une skill sur Claude Code ou Antigravity.
3. **Premier candidat à tester : benjamin-plus (JetBrains).** C'est une consigne d'environ 745 tokens qui réduit le nombre de tours. Mesure appariée sur 80 tâches : −17,9 % de coût médian. Mesure indépendante sur Codex : −4,4 %, IC [−7,5 ; −1,5]. Selon JetBrains, la consigne n'agit que si elle est **injectée** (CLAUDE.md, hook) : présentée comme une skill à découvrir, elle ne fait rien gagner (−0,5 %). Ce point concerne directement T25.
4. **Deuxième candidat : l'effort low contre medium pour `dev-story`.** C'est le levier de sortie le plus direct (la réflexion est facturée comme de la sortie), il n'exige aucune installation, et le banc ne l'a jamais mesuré.

## Alertes sécurité et licences

| Niveau | Ressource | Alerte |
|---|---|---|
| 🟠 | edonadei/caliper (MIT) | Télémétrie PostHog active par défaut après un premier avis (nom de commande, version, OS, backend ; pas de prompt ni de chemin). Couper avec `CALIPER_TELEMETRY_DISABLED=1` ou `DO_NOT_TRACK=1`. Les tentatives tournent avec les droits de l'utilisateur (ADR 0027 : « pas une frontière de sécurité »), et Antigravity est lancé avec `--dangerously-skip-permissions`. Par défaut, caliper **charge les personnalisations de l'utilisateur** (plugins, MCP, connecteurs claude.ai) : `--no-user-customizations` est obligatoire chez un client. |
| 🟠 | antiburn/antiburn (MIT) | L'application de bureau applique elle-même des corrections de configuration. À lire avant tout essai, jamais sur un poste client sans accord. |
| 🔴 | NadirRouter/NadirClaw | Licence PolyForm Noncommercial : interdit en mission (cité pour mémoire, pas candidat). |
| 🟢 | JetBrains/benjamin-plus-skill (MIT) | Texte seul (~3 Ko), sans code exécuté. L'installation proposée par le README passe par un hook `SessionStart` qui fait un `cat` : sur le banc, on copie le texte dans le CLAUDE.md de test. |

## 1. caliper comparé au banc de rejeu

caliper (247 étoiles, Rust, MIT, créé en mai 2026, actif) fait tourner le vrai agent sur des tâches déclarées en YAML, avec et sans une skill ou un serveur MCP (`--ablate`), puis compare taux de réussite, activation, tokens et durée.

| Point | caliper | Banc de rejeu (T23, T24) | Verdict |
|---|---|---|---|
| **Protocole** | Tâches synthétiques courtes (`setup:` puis prompt) ; contrôle par `assert:` en Python (30 s au plus), par un juge LLM (`expect:`) ou par `activates:` | 4 stories réelles du kit (s32, s42, s64, s78), dans des projets copiés, avec tests cachés, lint et hook du contrôle rapide | Le banc est plus réaliste. Le plafond de 30 s de caliper ne laisse pas tourner nos tests cachés. |
| **Répétitions et ordre** | `k=3` par défaut, `--k 5` conseillé ; ordre circulaire (tentative 1 de chaque tâche, puis 2…). Les bras « sans » et « avec » sont **deux runs successifs** | 4 à 6 paires par story, ordre tiré au sort dans chaque paire, bras entrelacés | Le banc est meilleur : JetBrains a vu le bras témoin dériver de +10,5 % d'un jour à l'autre, ce que des bras successifs confondent avec l'effet testé. |
| **Statistique** | Taux brut par tentative (ADR 0007, qui rejette pass@k comme indicateur principal) ; pass@k et pass^k en option. Δ en points ; **toute baisse = « régression »**, sans intervalle. La doc admet que cela « se déclenche sur du bruit » à petit k | Rapport des sommes des médianes par story, IC 95 % bootstrap apparié (10 000 tirages, graine fixe), écart de réussite en points avec IC, critère fixé avant les runs | Le banc est nettement meilleur. Seule `hillclimb-skill` approche une statistique, avec un « plancher de bruit » égal à l'écart entre deux runs de référence. |
| **Coût** | Tokens par catégorie (entrée, sortie, lecture et écriture en cache) et durée ; **pas de dollars** (ADR 0006 : pas de table de prix à maintenir), même si Claude Code fournit `total_cost_usd`. Le titre agrège « +241 % de tokens », lectures en cache comprises | `total_cost_usd` par run, détail des tokens depuis la transcription, pic de contexte, tours | Le banc est meilleur. Chez caliper, un token lu en cache compte autant qu'un token de sortie, qui coûte 100 fois plus cher (Sonnet 5.5 : 0,10 $ contre 10 $ le million). Un « −40 % de tokens » peut cacher une hausse du coût, ce que T24 a mesuré. |
| **Issues des runs** | Typées : `pass`, `task_fail`, `cheat` (lecture d'un fichier interdit), `infra_error`, `timeout`, `judge_error`. Les inutilisables sortent du dénominateur, avec leurs tokens affichés à part ; `--fail-fast` | Plafond `--max-budget-usd` noté, runs coupés rejoués au cas par cas (T23) | **À emprunter** (emprunt B2). |
| **Activation** | Vérifie par tentative quelles skills ont été chargées. Exemple publié : la skill TDD de Superpowers n'a été activée **0 fois sur 20** dans Claude Code seul | T23 vérifie déjà que le `CLAUDE.md` est chargé (pièce jointe `instructions`) ; rien pour les skills | **À emprunter** pour T25 (emprunt B1). |
| **Windows** | Pris en charge : installeur PowerShell, CI sur `windows-latest`, cas Windows traités pour Hermes | Windows seulement, chemins écrits en dur (`C:\Users\Utilisateur\…`) | Égalité ; le banc n'est pas portable. |
| **Autres agents** | Claude Code, Codex, Pi, Hermes, Antigravity, OpenCode, choisis à l'exécution (`--model codex:…@high`) | Claude Code seulement | caliper couvre 2 des 4 agents des clients (Claude Code, Antigravity). **Ni Copilot ni Kilo Code.** |
| **Isolation** | Pour chaque tentative : maison et dossier de travail vierges ; configuration de la CLI copiée (`CLAUDE_CONFIG_DIR`) ; personnalisations chargées par défaut ; pas une frontière de sécurité | Projet copié hors de `Temp\claude`, `--setting-sources project,local`, `--strict-mcp-config`, `--tools` limité, pare-feu (T24). Les transcriptions restent dans le `~/.claude` réel | Le banc filtre mieux le réseau ; caliper isole mieux la configuration (emprunt B6). |

**Ce que le banc devrait emprunter à caliper** : B1 (contrôle d'activation), B2 (taxonomie des issues) et B6 (dossier de configuration vierge), détaillés au § 3.

**Peut-il servir aux clients et aux collègues ?** Oui, pour une question précise : « ma skill, ma règle ou mon serveur MCP sert-il à quelque chose, et combien de tokens coûte-t-il ? ». C'est la question que se pose un collègue qui écrit des skills, ou un client qui en standardise pour une équipe sur Claude Code ou Antigravity. Les skills `grill-skill` (qui écrit le jeu de tâches) et `hillclimb-skill` (amélioration avec tâches mises de côté et plancher de bruit) sont bien pensées. Conditions : télémétrie coupée, `--no-user-customizations`, machine ou conteneur jetable, `--k 5` au moins, Δ lu comme indicatif, et conversion des tokens en dollars par l'utilisateur. Rien pour Copilot ni Kilo Code.

## 2. Candidats tirés d'awesome-ai-tokenomics et du balayage

### benjamin-plus (JetBrains/benjamin-plus-skill)
- **Mécanisme** : cinq habitudes : reconnaissance en une passe, lectures ciblées (50 lignes), environnement sondé en une seule commande, « vert = la vérification de la tâche, puis stop », pas plus d'une interrogation toutes les 30 s. Toutes réduisent le **nombre de tours**, donc la sortie et les écritures en cache. C'est le levier que la règle laisse ouvert.
- **Mesure de l'auteur** : 80 tâches appariées de SkillsBench, Claude Code 2.1.201, Sonnet 5 en effort low, Wilcoxon sur les écarts appariés. Coût médian −17,9 %, qualité inchangée (7 mieux, 5 moins bien, 68 égalités ; le test n'a pas la puissance d'un test d'équivalence). Sur Codex avec Java (675 réplicats appariés) : −4,4 %, IC [−7,5 ; −1,5]. Une première série, contre un témoin plus sobre, donnait −10 %. **Injectée**, elle fait gagner ; **présentée comme skill à découvrir**, elle ne fait rien gagner (−0,5 %, non significatif).
- **Point de vigilance** : ~745 tokens ajoutés au contexte fixe, que T23 sait chiffrer (le retrait des CLAUDE.md globaux a fait gagner 8,9 %). Plusieurs règles recoupent déjà la consigne `dev-story` du kit (tests ciblés, sorties courtes) : le gain chez Anaël sera plus faible que chez JetBrains.
- **Verdicts proposés** : poste et projets **Tester** (priorité 1) ; clients **S'inspirer**, puis Adopter si le test réussit (texte MIT, fonctionne aussi sur Codex, sans rien installer) ; collègues **Tester**.

### Effort low contre medium pour `dev-story` (réglage, pas un outil)
- **Pourquoi** : la réflexion est facturée comme de la sortie, qui pèse environ 40 % du coût. La liste cite *When More Reasoning Hurts* (arXiv 2604.10739), *Reasoning-Token Consumption* (2602.13517) et OckBench. La mesure de caveman par stuckinalocalminima (relevée dans le protocole T24) trouvait qu'un bras en effort medium atteignait la même réussite pour 20 % de moins. benjamin-plus a été mesuré en effort low.
- **État dans le dépôt** : la grille du `CLAUDE.md` fixe medium par défaut sans mesure sur le banc. Seuls T14 (`lookup` en effort low) et T17 (compte rendu de sous-agent) en parlent.
- **Verdicts proposés** : poste et projets **Tester** (priorité 2) ; clients et collègues **S'inspirer** (même réglage disponible dans Antigravity, Codex et Copilot).

### HarnessTax et sa réplication (arXiv 2612.05657 ; rbartoli/harnesstax-replication)
- **Fait** : à modèle égal, le harnais change peu la réussite mais beaucoup le coût : Claude Code coûte 2,1 fois Pi sur Terminal-Bench 4.0 sans écart de réussite détectable, et les sous-agents de Codex triplent le coût sans gain. La liste annonce 11 887 runs et 51 écarts de coût détectables sur 72 comparaisons, contre 2 écarts de réussite ; ces chiffres ne figurent pas dans le résumé.
- **Réplication** (30 tâches × 3 runs × 6 cellules, sur abonnements, seed publiée) : la configuration personnelle de l'auteur (CLAUDE.md, skills, règles) coûte **1,35 fois** (IC 1,12 à 1,64) le Claude Code nu, sans écart de réussite. C'est le même phénomène que T23, mesuré ailleurs.
- **Verdicts proposés** : **S'inspirer** sur les trois axes. Pour les clients : à harnais différent, coût différent ; la taille du premier appel (sonde B3) donne une première estimation sans benchmark.

### Coût caché de la suppression d'historique (arXiv 2610.35496, 2610.34763)
- Voir « L'essentiel » § 1. Autre observation du premier papier : les agents vont rechercher ce qu'on leur a retiré, ce qui ajoute des tours.
- **Verdicts proposés** : poste et projets **Intégrer comme preuve** (citer dans la règle T1/T24 et dans la doc du kit) ; clients et collègues **S'inspirer** (argument à opposer aux proxys de compression d'historique).
- **Conséquence pour les autres entrées de la liste** : CliffCompaction, AgentDiet, llmtrim, SELFCOMPACT, ContextBudget et la compaction de TokenWise réécrivent l'historique : **Écarter** sur l'axe poste et projets sans mesure de la facture cache comprise. Context Mode, lean-ctx, trace-mcp, jcodemunch-mcp, snip et token-ninja réduisent ce que l'agent lit (catégorie de T1) : **Veille**.

### Coordination Tax (arXiv 2610.37700)
- **Fait** : sur HumanEval et ClassEval (2 430 runs, Opus 5.5 et Haiku 5.5), une chaîne planificateur → codeur → relecteur coûte 3,22 fois un appel unique au modèle fort et ne résout pas plus de tâches. Avec planificateur et relecteur sur le petit modèle : 0,39 fois le coût, mais −6,7 points de pass@1.
- **Lecture** : cela remet en cause le principe de la chaîne `dev-story` → `second-avis` → `reviewer`, mais sur des fonctions isolées où le relecteur n'a presque rien à trouver. Sur les stories du kit, la revue trouve des défauts que les tests ratent. Le papier ne mesure pas ce cas.
- **Verdicts proposés** : **Veille** sur les trois axes. À relire si une mesure de la valeur de la revue (défauts trouvés par dollar) est un jour prévue.

### When Instruction Files Go Stale (arXiv 2611.09802)
- **Fait** : 22 tâches, 732 trajectoires sur deux modèles. Une commande de test périmée dans le fichier d'instructions coûte environ 2 appels d'outils de plus par run avec Sonnet 5.5 ; aucun écart détecté dans les autres cas. Les agents suivent la consigne périmée et ne corrigent jamais le fichier. Le résumé ne dit pas que les runs sont tous sous Claude Code.
- **Verdicts proposés** : **Déjà en place** pour Anaël (curation de `memoire/a-curer.md`). Pour les clients et les collègues, **S'inspirer** : argument simple pour tenir à jour `AGENTS.md`, `CLAUDE.md` et les instructions Copilot.

### Cost-of-Pass (arXiv 2504.13359)
- Coût espéré d'une réponse correcte, soit le coût par run divisé par le taux de réussite. Il condense en un seul indicateur le compromis que le banc juge aujourd'hui sur deux critères séparés.
- **Verdicts proposés** : **Intégrer** au rapport du banc (emprunt B5) ; **S'inspirer** pour les clients (indicateur facile à expliquer).

### Mesure locale multi-agents pour les clients
- **splitrail** (Piebald-AI) : suivi des tokens et des coûts en temps réel pour Claude Code, Codex, Antigravity, Kilo Code, **GitHub Copilot**, OpenCode, Cline et d'autres. C'est le seul de la liste qui couvre les **quatre** agents des clients. **Tester** pour les clients (licence et télémétrie à lire), **Veille** ailleurs : ccusage et CodeBurn sont déjà en S'inspirer.
- **antiburn** (application de bureau Windows) : diagnostique les causes de consommation et applique des corrections. **Veille**, vigilance (§ Alertes).
- **sessionly**, **agentacct**, **openwolf**, **tokentelemetry**, **tokscale** : déjà couverts par ccusage, CodeBurn et claude-devtools. **Veille**. L'indicateur « ce qui a survécu » de sessionly (part du code gardée) est une idée à retenir pour plus tard.
- **gh-aw** (GitHub Agentic Workflows) : mesure des tokens par run et plafond de budget qui arrête le workflow. Pertinent pour les clients sur Copilot qui automatisent. **Veille**.

### Autres entrées sans suite proposée
- **TestDino** : le premier appel fait 31 480 tokens d'entrée sous Claude Code, contre 1 894 sous Pi, pour un prompt d'un mot. Cela confirme le poids du contexte fixe ; à citer.
- **FreeInference Agentic Trace** (12 002 sessions, sans texte, avec les empreintes de préfixe) : permettrait de simuler des politiques de cache sans dépenser. Le kit le fait déjà sur les transcriptions d'Anaël (contrefactuel du TTL dans `mesurer-couts`). **Veille**.
- **cache-tax** (mod Claude Code) : garde le cache au chaud pendant les pauses. C'est le cas interactif que le banc ne voit pas (voir la limite de T24). Le compte d'expirations de `mesurer-couts` dira d'abord si c'est un problème chez Anaël. **À trancher**, priorité basse.
- **How Do AI Agents Waste Your Money?** (arXiv 2611.07238) : un juge LLM marque les passages retirables d'une trajectoire, et chaque marque est validée en les retirant puis en relançant l'agent ; l'élagage en ligne retire 41 à 46 % du raisonnement sans grande perte. Vise la sortie, mais demande de modifier le harnais. **Veille**.
- **livenerf** : benchmark pré-enregistré qui annonce sa limite de détection (~7,5 points sur 10 jours). Inspire l'emprunt B4.
- **genai-prices** (pydantic) : jeu de prix daté, avec tarifs de cache. Nécessaire si le banc sort un jour de Claude Code (Codex, Copilot ne donnent pas de dollars). **S'inspirer**.

## 3. Autres sources d'inspiration

| Dépôt | Ce qu'il fait | Pour la méthode | Verdict proposé (poste / clients / collègues) |
|---|---|---|---|
| HKUDS/TokenWise (MIT, 2,3 k étoiles) | Raccourcit les sorties d'outils sur 9 agents (dont Copilot CLI), compaction avec rappel, filtres qui apprennent ; module « Lean » : règles pour écrire le moins de code possible | Gains annoncés en tokens (jusqu'à 50 %), sans prix ni cache. Raccourcir les sorties d'outils relève de T1 ; la compaction relève de T24. Seul « Lean » vise la sortie, mais une carte d'économies ajoutée **en fin de chaque réponse** coûte elle-même de la sortie | Écarter / Veille / S'inspirer (règles « Lean » à comparer à ponytail et Chisle dans T25) |
| cobusgreyling/loop-engineering (MIT, 11,9 k étoiles) | Modèles de boucles autonomes (triage, sweeper CI), fichier `loop-budget.md`, coupe-circuit par étiquette, estimateur `loop cost` | Pas de mesure. Le retour d'expérience publié (6 à 8 M de tokens brûlés en 48 h sur un test instable) plaide pour un plafond **hors du modèle**, ce que le kit fait déjà (`--max-budget-usd`, alerte de dérapage) | S'inspirer / S'inspirer / S'inspirer |
| karanb192/awesome-claude-code-mods (CC0) | Catalogue de 9 800 mods Claude Code, avec les accès que le validateur détecte | Utile pour vérifier ce qu'un mod peut lire, écrire ou envoyer. Seul `cache-tax` touche au coût | Veille / Veille / S'inspirer (catalogue d'accès) |
| awslabs/uaef | Évaluation d'agents indépendante du framework | Recouvre caliper pour les agents applicatifs, pas les agents de code | Veille |
| BayramAnnakov/claude-reflect | Recopie corrections et préférences dans CLAUDE.md et AGENTS.md | Fait grossir le contexte fixe, ce que T23 a mesuré comme coûteux. Le papier sur les fichiers périmés plaide pour une curation, pas un ajout automatique | Écarter / Veille / Veille |

## 4. Emprunts pour le banc et le kit

| # | Emprunt | Source | Effort | Gain estimé |
|---|---|---|---|---|
| **B1** | **Contrôle d'activation par run** : dans la transcription, compter les appels `Skill` (ou la présence du texte injecté) ; bras B sans activation = run invalide, bras A avec activation = contamination | caliper (`activates:`), benjamin-plus (« 80/80 traités, 0/80 témoins ») | ~30 lignes dans le runner de T25 | Évite un test nul pour une skill jamais chargée : caliper a vu 0 activation sur 20, et JetBrains un gain nul en mode « skill à découvrir ». Enjeu : un test entier (15 à 25 $). **À transmettre à T25.** |
| **B2** | **Taxonomie des issues** : `ok`, `echec_tache`, `plafond_budget`, `coupe_temps`, `erreur_api`, avec règle écrite avant les runs : rejouer les erreurs API, ne garder les runs coupés qu'avec leur coût | caliper (ADR 0001), réplication HarnessTax (« redone: API-side errors ») | Petit (runner et `rapport.py`) | Évite les décisions au cas par cas comme le rejeu des 3 runs de s64 dans T23 (une décision d'Anaël, ~3 $) |
| **B3** | **Sonde du premier appel** : `claude -p "Reply with exactly: OK"` avec et sans la configuration testée ; différence (entrée + écriture + lecture du cache) × nombre d'appels d'une story typique = coût ajouté par story | réplication HarnessTax | Quelques minutes, ~0,05 $ | Trie les candidats « contexte fixe » (consigne injectée, CLAUDE.md, MCP) avant un test complet. Utilisable chez un client sur Claude Code sans banc. |
| **B4** | **Effet minimal détectable avant chaque test**, calculé sur les bras A existants. Avec T23 (24 paires), l'IC du coût mesure environ ±8 points. Une skill qui réduit la sortie de 20 % ne baisse le coût que d'environ 8 % (sortie ≈ 40 %), soit juste à la limite. Il faut **environ 48 paires** pour ±5,7 points | livenerf (limite annoncée), `hillclimb-skill` (plancher de bruit) | Script sans dépense | Évite un test non concluant. Le chiffre est à donner à T25 **avant** de fixer le nombre de runs. |
| **B5** | Ajouter au rapport la **moyenne géométrique des rapports par story** (en plus de la somme des médianes) et le **coût par réussite** (coût ÷ taux de tests cachés) | réplication HarnessTax, Cost-of-Pass | ~20 lignes dans `rapport.py` | La moyenne géométrique empêche la story la plus chère de dominer. Le coût par réussite donne un critère unique lisible par un client. |
| **B6** | **Dossier de configuration vierge par run** (`CLAUDE_CONFIG_DIR` temporaire, où l'on copie seulement ce que le test déclare), à la place du seul `--setting-sources` | caliper (ADR 0046), réplication HarnessTax | Moyen. Demande un jeton `claude setup-token`, **à créer par Anaël** | Supprime une classe de biais déjà rencontrée (CLAUDE.md global en T23, CLAUDE.md absent sous `Temp\claude` en T19/T21) et sépare les transcriptions du banc de celles d'Anaël |
| **B7** | Pour le kit : citer les papiers 2610.35496 et 2610.34763 dans la doc des coûts, à côté de T1 et T24 | papiers | Une phrase | Rend la règle opposable à un client ou un collègue |
| B8 | Si le banc sort un jour de Claude Code : réutiliser les adaptateurs de caliper (Codex, Antigravity, OpenCode) et genai-prices pour les dollars, plutôt qu'écrire un banc par agent | caliper, genai-prices | Gros | Seulement si un client le demande |

Ce que le banc fait **mieux** que caliper et doit garder : bras entrelacés dans un ordre tiré au sort, IC bootstrap apparié, coût en dollars avec le cache, tests cachés, critère fixé avant les runs.

## 5. Candidats à tester, par priorité

| Priorité | Candidat | Levier | Pourquoi maintenant | Coût estimé du test |
|---|---|---|---|---|
| 1 | **benjamin-plus injecté** dans le CLAUDE.md du banc | Tours et sortie | Mesure externe solide (Wilcoxon, 80 paires ; IC sur Codex). Recoupe en partie la consigne `dev-story`, d'où un gain attendu de 5 à 10 % plutôt que 18 %. **Peut être un troisième bras de T25** (même bras A, même banc), ce qui économise environ un tiers d'un test séparé | ~10 $ en bras supplémentaire de T25, ~20 $ seul |
| 2 | **Effort low contre medium** pour `dev-story` (Sonnet 5.5) | Sortie (réflexion) | Aucune installation, jamais mesuré, et la grille du `CLAUDE.md` en dépend. Risque : baisse de réussite, mesurée par les tests cachés | ~15 à 20 $ (48 paires conseillées, B4) |
| 3 | Sonde B3 sur les consignes `dev-story`, `second-avis` et `reviewer` du kit | Contexte fixe | Moins de 0,10 $ ; dit s'il reste du contexte fixe à gagner après T23 | < 0,10 $ |
| 4 | caliper chez un collègue ou un client, sur un poste jetable, pour une de leurs skills | Méthode | Seulement à la demande ; ne sert pas le banc d'Anaël | Abonnement du client |
| — | cache-tax | Cache en interactif | Attendre que `mesurer-couts` montre des expirations chez Anaël | — |

Écartés par la règle, sans test : compaction de TokenWise, CliffCompaction, llmtrim, AgentDiet, Context Mode, lean-ctx, snip, token-ninja, jcodemunch-mcp (chez Anaël ; chez un client sans cache, la question resterait ouverte).

## 6. Verdicts proposés (pour une prochaine mise à jour de `bilan.json`, non appliquée)

| Ressource | Poste/Projets | Clients GC | Collègues | Conformité | Raison clé |
|---|---|---|---|---|---|
| edonadei/caliper | S'inspirer | Tester | Tester | vigilance (MIT, télémétrie par défaut) | Contrôle d'activation et taxonomie à reprendre ; statistique plus faible que le banc ; ni Copilot ni Kilo Code |
| JetBrains/benjamin-plus-skill | **Tester** | S'inspirer | Tester | ok (MIT, texte seul) | Seule consigne de réduction des tours mesurée par paires avec test statistique ; à injecter, pas à installer comme skill |
| Effort low pour `dev-story` (réglage) | **Tester** | S'inspirer | S'inspirer | — | Levier de sortie direct, jamais mesuré sur le banc |
| HarnessTax et sa réplication | S'inspirer | S'inspirer | S'inspirer | ok (MIT) | Le harnais et la configuration changent le coût, pas la réussite ; sonde du premier appel |
| Papiers sur la suppression d'historique (2610.35496, 2610.34763) | Intégrer comme preuve | S'inspirer | S'inspirer | — | Confirment T24 : réduire le prompt coûte plus cher quand le cache est facturé |
| Coordination Tax (2610.37700) | Veille | Veille | Veille | — | Remet en cause les chaînes multi-agents, mais sur des tâches trop simples pour juger la revue du kit |
| When Instruction Files Go Stale (2611.09802) | Déjà en place | S'inspirer | S'inspirer | — | Une consigne périmée coûte des appels ; la curation suffit |
| Cost-of-Pass (2504.13359) | Intégrer (rapport du banc) | S'inspirer | S'inspirer | — | Un seul indicateur coût et réussite |
| Piebald-AI/splitrail | Veille | Tester | Veille | à lire | Seul suivi qui couvre Copilot et Kilo Code |
| HKUDS/TokenWise | Écarter | Veille | S'inspirer (« Lean ») | ok (MIT) | Gains en tokens bruts ; lecture et compaction déjà jugées par T1 et T24 |
| cobusgreyling/loop-engineering | S'inspirer | S'inspirer | S'inspirer | ok (MIT) | Plafond de budget hors du modèle ; pas de mesure |
| karanb192/awesome-claude-code-mods | Veille | Veille | S'inspirer | ok (CC0) | Catalogue des accès des mods |
| QuesmaOrg/awesome-ai-tokenomics | S'inspirer (source de veille) | S'inspirer | S'inspirer | — | Liste tenue à jour, avec badges de licence ; à reprendre au prochain balayage |

## Note pour la session T25

Trois points de ce complément concernent le protocole T25, à transmettre à la session qui le rédige :
1. **Mode de livraison** : JetBrains a mesuré qu'une même consigne fait gagner 17,9 % injectée et rien (−0,5 %) en skill à découvrir. Si ponytail ou Chisle sont livrés comme skills, mesurer l'activation par run (B1), et envisager un bras « injecté ».
2. **Taille de l'échantillon** : avec la variance de T23, 24 paires détectent environ 8 % ; une skill qui réduit la sortie de 20 % est à la limite. Viser environ 48 paires, ou accepter un résultat non concluant (B4).
3. **benjamin-plus** peut partager le bras A de T25 en troisième bras.

## Sources

- caliper : https://github.com/edonadei/caliper (README, `docs/adr/0001`, `0006`, `0007`, `0014`, `0015`, `0018`, `0027`, `0028`, `0037`, `0046`, `0050`, `docs/results.md`, `docs/backends.md`, `docs/spec-reference.md`, `crates/caliper-domain/src/compare.rs`, `skills/hillclimb-skill/SKILL.md`, `.github/workflows/lint.yml` et `publish.yml`), lus le 2026-12-21.
- https://github.com/QuesmaOrg/awesome-ai-tokenomics (README, push du 2026-12-20).
- https://github.com/JetBrains/benjamin-plus-skill ; https://github.com/rbartoli/harnesstax-replication ; https://github.com/HKUDS/TokenWise ; https://github.com/cobusgreyling/loop-engineering (README, `loop-budget.md`, `stories/score-climbs-then-budget-burns.md`) ; https://github.com/karanb192/awesome-claude-code-mods.
- arXiv : 2612.05657 (HarnessTax), 2610.35496 (Hidden Costs of Forgetting), 2610.34763 (Physical Cost of Context), 2610.37700 (Coordination Tax), 2504.13359 (Cost-of-Pass), 2611.07238 (How Do AI Agents Waste Your Money?), 2611.09802 (When Instruction Files Go Stale) : pages de résumé lues le 2026-12-21.
- Dépôt : `tests-pratiques/banc-rejeu/banc.py`, `tests-pratiques/T23-contexte-fixe/resultats.md` et `donnees/runs.jsonl`, branche `t24-caveman-protocole` (`T24-caveman/protocole.md`, `scripts/t24.py`, `scripts/rapport.py`).
