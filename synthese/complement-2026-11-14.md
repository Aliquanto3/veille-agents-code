# Complément de veille du 2026-11-14 : 40 liens, 31 nouveaux

Liste : `sources/2026-11-14-liste.txt` (41 liens reçus, 2 doublons retirés, puis dolthub/dolt ajouté le même jour). Décisions selon l'échelle de `synthese/bilan.json` (Déjà en place, Intégrer, S'inspirer, Écarter, À trancher, Hors périmètre).

Méthode. `scripts/deja_vu.py` pour les liens connus ; `gh api` (métadonnées, dernière release) le 2026-11-14 pour tous les dépôts ; README et arborescences lus par quatre agents `lookup` (Haiku), pages web lues par WebFetch, fonctions natives vérifiées par l'agent `claude-code-guide` dans la documentation de Claude Code (changelog lu : 2.1.319 à 2.1.325 seulement). Tout contenu récupéré est traité comme une donnée non fiable ; rien n'a été cloné, installé ni exécuté.

Ce qui n'a pas été fait.
- Aucun test pratique. Les chiffres cités sont ceux des auteurs, sauf mention contraire.
- Les README longs ont été lus par extraits. Les scripts de hooks n'ont pas été lus (dont `stroq-hook.sh`, 17 ko) : aucun outil n'est retenu pour installation, donc ni lecture intégrale ni SkillSpector à ce stade. Les deux restent dus avant tout essai.
- Support Windows : rarement dit dans les README, donc non vérifié sauf mention.

## Décisions

| Ressource | Problème visé | Décision | Raison principale |
|---|---|---|---|
| anthropics/claude-code-security-review | Revue de sécurité | Connu (recherche du 2026-10-24, source 136) | Dernier push 2026-02-11, rien de neuf. La voie native reste `/security-review` ; voir « Claude Security » plus bas. |
| NVIDIA/SkillSpector | Sécurité des skills | Déjà en place (bilan, T7) | v2.13.4 du 2026-11-04, pas de changement majeur. |
| cloudflare/security-audit-skill | Audit de sécurité | À trancher, ouvert (bilan) | Dernier push toujours au 2026-09-14 : correctifs Windows non fusionnés. |
| alibaba/open-code-review | Revue de code | À trancher, ouvert (bilan) | v1.13.9, pas de nouvelle mesure indépendante relevée. |
| haydenschmitty/floorplan | Carte du code | À trancher (complément 2026-11-03, T15) | Toujours v0.6.3 ; la note de fidélité d'Anaël reste attendue (`T15-floorplan/notation.md`). |
| emanuele-em/kanzo | Suivi des tâches | Écarter (complément 2026-11-03) | Inchangé. |
| unclebob/ub-mode | Méthode | Écarter la skill (complément 2026-11-03) | Inchangé. |
| CopilotKit Generative UI | Front piloté par l'agent | Hors périmètre (complément 2026-11-03) | Inchangé. |
| trymirai/uzu | Inférence locale | Écarter pour l'instant (complément 2026-11-03) | 0.6.17 ; roues Windows non revérifiées. |
| dair.ai, fiche de 2611.05306 | Contexte long | Connu (complément 2026-11-04, T16 fait) | Simple résumé de l'article déjà traité, sans expérience propre. |
| NVIDIA/SkillEvaluator | Qualité des skills | **À trancher ; test T18 proposé** | Seul outil vu qui mesure le chevauchement entre skills, que ni `claude plugin eval` ni `/skill-doctor` ne mesurent. |
| backnotprop/plannotator | Relecture de plan et de diff | Écarter (pour l'instant) | Ctrl+G, les commentaires de plan dans VS Code et ceux de diff dans l'application de bureau couvrent l'essentiel ; trois hooks en plus. |
| alexeyw/lot-map | Observabilité en direct | Écarter l'installation ; S'inspirer (claude-code-mods) | Mod propre, mais 5 jours d'existence et 144 colonnes ; bon exemple de mod pour tes propres panneaux. |
| erensrtky/cogit | Traçabilité de l'intention | Écarter | Même besoin que git-ai (client seulement) ; hook `Stop` jusqu'à 600 s et hook à chaque prompt. |
| AGGIB/Stroq | Secrets dans les sessions | Écarter les hooks ; S'inspirer (scan ponctuel) | Un hook sur chaque appel d'outil ; l'idée utile (chercher des secrets dans les transcriptions) se fait avec gitleaks, déjà chez toi. |
| awslabs/aidlc-workflows | Méthode | Écarter | Pack de méthode qui revendique tout le cycle, concurrent de BMAD ; ~7 k tokens de règles, 18 hooks. |
| richardedens/crissp | Méthode | Écarter | Même raison ; 48 étoiles, 9 jours. |
| qybaihe/bla | Anti-rétro-ingénierie | Écarter | Besoin que tu n'as pas ; serveur MCP de 31 outils ; 5,6 k étoiles en trois semaines. |
| openai/codex-security | Audit de sécurité | Écarter | Exige un compte OpenAI et envoie le code à OpenAI. |
| usestrix/strix | Test d'intrusion par agents | Écarter (config) ; piste client | Docker et clé d'API hors Max ; aucune mesure publiée lue. |
| microsoft/PyRIT | Red teaming de modèles | S'inspirer (eval-dojo) | Rien à installer dans Claude Code ; référence pour un module « red teaming » de eval-dojo. |
| semgrep/semgrep | Analyse statique | S'inspirer (devsecops-dojo) | Complète bandit ; l'entrée `semgrep-llm` du bilan reste ouverte. |
| aquasecurity/trivy | Dépendances, conteneurs, IaC | S'inspirer (devsecops-dojo) | Cas d'école : action compromise en mars 2026, d'où l'épinglage par SHA. |
| trufflesecurity/trufflehog | Secrets | Écarter | AGPL-3.0 ; gitleaks est déjà dans devsecops-dojo. |
| projectdiscovery/nuclei | Scan de vulnérabilités web | Hors périmètre | Vise des services exposés ; tes projets tournent en local. |
| Cisco-Talos/clamav | Antivirus | Hors périmètre | Aucun lien avec les agents de code. |
| Keenable (docs) | Recherche web pour agents | Écarter | WebSearch et WebFetch natifs suffisent ; ni prix ni licence publiés. |
| Plurai simulation | Évaluation d'agents par simulation | Écarter (config) ; S'inspirer (eval-dojo) | Service hébergé, connexion par navigateur, « book a demo », aucune mesure. |
| HKUDS/AgentPilot | Pilotage d'agent par petit modèle | Écarter | Modèle de 9 B à servir en local : T8 a montré que ce poste est trop lent ; gains mesurés par les auteurs seulement. |
| openonion/connectonion | Harnais d'agents | Hors périmètre | Autre harnais, pas un complément à Claude Code. |
| TechTideOhio/binnacle | Orchestration d'outils d'évaluation | Écarter | 85 étoiles, v0.0.1 ; les 15 outils sont des dépôts séparés. |
| meta/astryx | Design system | Hors périmètre | React 19 + StyleX ; tes fronts sont en FastAPI + Jinja2. |
| VectifyAI/PageIndex | RAG sans vecteurs | S'inspirer (librarian-bench) | Architecture candidate pour ton banc ; le 98,7 % sur FinanceBench est un chiffre de l'auteur. |
| XERJ Query-1 (article) | Réponse sur faits stockés | S'inspirer (librarian-bench) | Abstention explicite (UNKNOWN, CONFLICT) ; évaluation non rejouable. |
| NVIDIA/auto-ontology | Couche sémantique sur données | Hors périmètre | Outil de données, clé NVIDIA NIM ; même verdict qu'open-ontologies. |
| ParusDB/parusdb | Plateforme données + agents | Hors périmètre | Plateforme complète (Trino, Supabase), 52 étoiles. |
| metal3d/ecluse | Arbitrage du GPU entre modèles | Hors périmètre | Linux, 0 étoile, 3 jours ; Ollama décharge déjà les modèles seul. |
| Decoding AI, « Agent Evals 101 » | Évaluation d'agents | S'inspirer (eval-dojo, banc de rejeu) | pass@k, pass^k, erreurs d'infrastructure séparées des échecs. |
| charliehills.ai, « 23 repos » | Veille | Écarter | Liste derrière une inscription ; classement par étoiles, sans méthode. |
| dolthub/dolt | Base SQL versionnée comme git | Hors périmètre (config) ; S'inspirer (eval-dojo) | Une base de données, pas un outil pour Claude Code ; son usage côté agents passe par Beads, déjà écarté. |

Vu en passant (hors liste, relevé par `claude-code-guide`, puis vérifié le 2026-11-14 dans [la documentation](https://code.claude.com/docs/en/claude-security), sans installation) : un plugin officiel **Claude Security** (`/claude-security`, marketplace `claude-plugins-official`). Scan par plusieurs agents du dépôt ou d'un diff, constats vérifiés par des agents indépendants, rapport dans un dossier `CLAUDE-SECURITY-<date>/` du dépôt, correctifs en fichiers `.patch` jamais appliqués d'office. Il s'appuie sur les workflows multi-agents, tourne sur le modèle de la session et peut consommer beaucoup de tokens (la doc ne donne pas de chiffre) ; il demande `python3` 3.9 ou plus dans le `PATH`, à vérifier sous Windows. C'est lui qu'il faut regarder avant tout outil tiers d'audit de sécurité. `/ultraplan` a été retiré.

## Outils pour Claude Code

### NVIDIA/SkillEvaluator — À trancher, test T18 proposé
- **Faits.** Apache-2.0, 1,2 k étoiles, v0.9.0 du 2026-11-13 (commit `b78d146`). CLI Python en trois étages (lu dans le README) : T1 validation (`--no-llm` possible ; télécharge des versions épinglées de SkillSpector et de Gitleaks), T2 déduplication (embeddings et chat, comparaison entre skills avec `--catalog`), T3 évaluation réelle (agent sous Docker, « peut générer des frais »). Un exemple fourni obtient 84,5/100 sans clé. Fournisseur par défaut : NVIDIA Build. Mesures : un article arXiv 2608.20614 est cité, non lu.
- **Natif.** `claude plugin eval` mesure le comportement avec et sans plugin, pas le chevauchement des descriptions ; `/skill-doctor` mesure l'usage et le coût de contexte (référence embarquée, pas de page publique).
- **Pourquoi à trancher.** Tu as 29 skills BMAD et celles du kit ; T1 a montré que le contexte fixe compte. Un chevauchement entre descriptions coûte des tokens à chaque appel et brouille le déclenchement. T2 est la seule mesure vue de ce défaut. T1 n'apporte peut-être rien de plus que SkillSpector, que tu as déjà.
- **Réserves.** Windows non mentionné. T2 envoie le texte des skills à un fournisseur : à limiter aux skills publiques. Voir `tests-pratiques/T18-skillevaluator/protocole.md`.
- **T18 (2026-11-14, `tests-pratiques/T18-skillevaluator/resultats.md`, 0 $).** Étage 1 écarté : sur 14 skills, un seul constat réel propre à l'outil, le reste mesure la conformité au gabarit NVIDIA ; sous Windows, Gitleaks n'a pas de binaire et SkillSpector doit être installé à la main. Étage 2 : tourne en local avec des embeddings Ollama ; verdict en attente de la note d'Anaël sur 20 paires.

### backnotprop/plannotator — Écarter pour l'instant
- **Faits.** Apache-2.0, 10,6 k étoiles, v0.28.64. Interface locale pour annoter plans et diffs et renvoyer les remarques à l'agent. Plugin avec trois hooks (lus dans `hooks.json`) : `PermissionRequest` sur `ExitPlanMode` (délai de 4 jours), `PreToolUse` sur `EnterPlanMode` (`improve-context`, contenu non lu), `SessionStart` après compaction (rappel). Plus un mod. Vérifie la dernière release GitHub à chaque ouverture ; partage par URL ou par un service de dépôt chiffré, désactivable.
- **Natif (doc).** Ctrl+G ouvre le plan dans l'éditeur ; dans VS Code le plan s'ouvre avec commentaires en ligne ; l'application de bureau et les sessions cloud ont les commentaires de diff renvoyés à l'agent. Pas d'annotation de plan dans le navigateur.
- **Pourquoi écarter.** Le manque réel est étroit (annoter un plan depuis le terminal). Ta règle « plan d'abord » passe par les specs BMAD relues en fichier, pas par le plan mode. Trois hooks pour ce gain, dont un qui agit à l'entrée du plan mode, sans mesure.
- **À rouvrir si** Ctrl+G et les commentaires de l'application de bureau ne te suffisent pas sur une vraie revue de plan.

### alexeyw/lot-map — Écarter l'installation, S'inspirer pour claude-code-mods
- **Faits.** MIT, 772 étoiles, créé le 2026-11-09, v0.7.0. Mod : un panneau à côté du chat où chaque appel d'outil allume une « station » (fichiers, shell, réseau, agents, hooks). `hooks.json` ne déclare qu'un module `register.tsx`. Selon le README : rien d'écrit sur disque, pas de réseau, rien d'ajouté au contexte. Demande 144 colonnes.
- **Natif.** `claude agents` (aperçu, sans appels d'outils ni sous-agents), `/workflows` (workflows seulement). Pas de vue native des hooks.
- **Décision.** Trop jeune pour être installé, et ton besoin de suivi est couvert par `couts-session` et `avancement-run`. Voisin : AOS Dashboard, toujours à trancher.
- **À reprendre.** La classification des appels d'outils (`hooks/classify.ts`) comme modèle pour un panneau de `claude-code-mods`.

### erensrtky/cogit — Écarter
- **Faits.** MIT, 172 étoiles, v1.5.1. Enregistre chaque échange comme « thought commit » (question, décisions, options rejetées) dans `.cogit/`, et relie les commits par un trailer `Thought:`. Hooks : `Stop` (600 s), `SessionStart`, `SessionEnd`, `UserPromptSubmit`.
- **Natif.** `Co-Authored-By`, lien entre PR et session (`claude --from-pr`). Pas de lien commit-session documenté.
- **Pourquoi écarter.** Même verdict que git-ai : utile à un client qui exige la traçabilité, pas en solo. Tes specs de story et le journal de run portent déjà l'intention. Un hook `Stop` qui peut durer 10 minutes ralentit chaque tour.

### AGGIB/Stroq — Écarter les hooks, S'inspirer pour un scan ponctuel
- **Faits.** Apache-2.0, 250 étoiles, v0.32.0. Cherche des secrets connus dans les sessions passées (Claude Code, Codex, Cursor), puis pose des hooks : `PreToolUse` sur Bash, PowerShell, Write, Edit, Read, Grep, WebFetch et tous les outils MCP, `PostToolUse` sur la plupart, tous via `stroq-hook.sh` (17 ko, **non lu**), délai 15 s. « N'envoie rien, pas de télémétrie » et « 36 attaques rejouées » : affirmations de l'auteur.
- **Natif (doc).** Les transcriptions `~/.claude/projects/*.jsonl` sont en clair et un secret lu s'y retrouve. Aucun scan natif. Rétention : `cleanupPeriodDays`, 30 jours par défaut. Une règle `Read(./.env)` en `deny` bloque la lecture. Le bac à sable n'existe pas sous Windows natif.
- **Pourquoi écarter les hooks.** Un script shell à chaque appel d'outil, sous Windows, sans mesure de latence ; T8 élargi a conclu qu'aucun juge de commandes n'est fiable.
- **À reprendre.** Le constat : tes transcriptions peuvent contenir des secrets. Un passage de gitleaks (déjà dans devsecops-dojo) sur `~/.claude/projects` répond sans nouvel outil. Proposition en fin de document.

### awslabs/aidlc-workflows — Écarter
- **Faits.** MIT-0, 6,1 k étoiles, v2.11.4. Méthode AI-DLC : 5 phases, 33 étapes, de l'idéation à l'exploitation. `AGENTS.md` de 27 ko (environ 7 k tokens, estimation) importé par `CLAUDE.md`, 14 agents, 18 hooks, 5 skills. Installeur PowerShell prévu.
- **Pourquoi écarter.** Ta règle : pas de pack de méthode qui revendique les étapes de BMAD. 7 k tokens de règles relus à chaque appel, alors que T3 n'a mesuré aucun gain d'un CLAUDE.md long. À citer à un client AWS sans méthode.

### richardedens/crissp — Écarter
- **Faits.** Apache-2.0, 48 étoiles, créé le 2026-11-05. Méthode de cycle de vie pour Claude Code (lead, sous-agents, panel UX), installée par `uvx crissp init` : `CLAUDE.md`, `.mcp.json`, serveur MCP. Aucune mesure.
- **Pourquoi écarter.** Doublon de BMAD, trop jeune.

### qybaihe/bla — Écarter
- **Faits.** MIT, 5,6 k étoiles, créé le 2026-10-25. Protection contre la rétro-ingénierie assistée par agents (JS, Electron, WASM, Python, binaires). Serveur MCP de 31 outils, CLI npm, skill.
- **Pourquoi écarter.** Tes projets sont open source : rien à protéger. 31 outils MCP pèsent sur le contexte fixe (T1 : 8 outils valaient 17,8 k tokens par appel). Croissance d'étoiles inhabituelle pour un dépôt de trois semaines : prudence.

### Keenable — Écarter
- **Faits.** Recherche web, lecture de page et requêtes de type SQL sur des pages. SDK, API REST, CLI, serveur MCP distant à 2 outils. Sans clé : 1 000 requêtes par heure partagées par adresse IP. Ni prix, ni licence, ni politique de données sur la page.
- **Pourquoi écarter.** WebSearch et WebFetch natifs ont suffi à cette veille. Voisins : firecrawl (à la demande, pour le JavaScript), apify-mcp (écarté). Les requêtes partiraient chez un tiers sans conditions lisibles.

### HKUDS/AgentPilot — Écarter
- **Faits.** MIT, 8 k étoiles, v1.0.0. Un modèle « stratège » de 9 B choisit quoi essayer et répartit le budget d'essais d'un grand modèle. Les auteurs annoncent +24,5 points sur Terminal-Bench 2.1, dans leur propre cadre d'apprentissage sur essais répétés (RSI Arena).
- **Pourquoi écarter.** Cadre d'auto-amélioration par essais multiples, loin de ton usage (une story, une passe). Un 9 B local sur ce poste : T8 a mesuré 52 à 78 s avant le premier jeton pour un modèle voisin. Mesure d'auteur seulement.

## Sécurité

### openai/codex-security — Écarter
- Apache-2.0, 13,4 k étoiles. CLI `cs scan` et plugin Codex ; compte OpenAI ou clé d'API ; le code part chez OpenAI. Pas de CLI Codex ni de clé OpenAI sur ce poste. Aucune mesure lue. Le pendant natif est `/security-review`, et Claude Security à évaluer.

### usestrix/strix — Écarter pour la configuration, piste client
- Apache-2.0, 75,5 k étoiles, v1.7.1. Agents de test d'intrusion dans un conteneur Docker ; clé LLM (OpenAI, Anthropic, Ollama, OpenRouter). 8 skills dans le dépôt. Aucune mesure lue.
- Hors facturation Max, et il attaque une application qui tourne : sans objet tant que tes applications restent locales. À garder pour une mission sur une application exposée, à côté de security-audit-skill.

### microsoft/PyRIT — S'inspirer (eval-dojo)
- MIT, 4,8 k étoiles, v1.2.0. Boîte à outils de red teaming de systèmes génératifs : scans automatiques, attaques multi-tours, interface web. Cible OpenAI, Anthropic, Ollama.
- **À reprendre.** Un module de eval-dojo sur l'évaluation adversariale peut s'appuyer sur ses catégories d'attaque, avec un SLM servi par Ollama comme cible pour rester gratuit.

### semgrep, trivy, trufflehog, nuclei, clamav
- **Faits.** Outils classiques et actifs : semgrep (LGPL-2.1, v1.185.0), trivy (Apache-2.0, v0.76.2), trufflehog (AGPL-3.0, v3.99.9), nuclei (MIT, v3.11.1), clamav (GPL-2.0, 1.5.4). Aucun ne s'installe dans Claude Code. devsecops-dojo utilise déjà gitleaks, bandit et pip-audit (lu dans ses workflows).
- **semgrep — S'inspirer (devsecops-dojo).** Règles par motifs, plus fines que bandit. L'entrée `semgrep-llm` du bilan reste ouverte.
- **trivy — S'inspirer (devsecops-dojo).** Le 2026-03-19, des identifiants volés ont servi à réécrire presque toutes les étiquettes de `trivy-action` et de `setup-trivy` vers un code voleur de secrets, et à publier une version v0.69.4 piégée ([Aqua](https://www.aquasec.com/blog/trivy-supply-chain-attack/), [Snyk](https://snyk.io/articles/trivy-github-actions-supply-chain-compromise/), [Wiz](https://www.wiz.io/blog/trivy-compromised-teampcp-supply-chain-attack)). Leçon pour ton cours : épingler les actions par SHA de commit, y compris celles d'un scanner de sécurité.
- **trufflehog — Écarter.** AGPL, et gitleaks couvre déjà le besoin. Son atout (vérifier qu'un secret est encore valide) appelle les API des fournisseurs.
- **nuclei, clamav — Hors périmètre.**

## Évaluation et recherche documentaire

### Decoding AI, « Agent Evals 101 » (P. Iusztin, 2026-09-22) — S'inspirer
- **Ce qu'il dit.** Trois questions : le banc (« ça marche ? », on note le résultat), la non-régression (« ça marche encore ? », on note la trajectoire), l'évaluation en ligne. Agent lancé en sous-processus par sa CLI, dépôt de départ épinglé, vérificateur caché jusqu'à la fin. Erreur d'infrastructure jamais comptée comme un échec. Notes binaires, juges LLM seulement pour ce que le code ne peut pas vérifier. k essais par tâche : pass@k, pass^k, instabilité = pass@k − pass^k. Cas de régression tirés d'échecs réels.
- **Réserves.** Article de cours adossé à Opik (sponsor). Ses chiffres (19 tâches, Qwen3.6-35B à 95 %) illustrent, ils ne prouvent rien.
- **À reprendre.** eval-dojo : la distinction résultat contre trajectoire et les trois métriques sont un bon plan de leçon. Banc de rejeu : compter à part les erreurs d'infrastructure, et rapporter pass^k quand un test a plusieurs répétitions. Tes tests cachés de T16 suivent déjà le principe du vérificateur caché.

### Plurai simulation — Écarter pour la configuration, S'inspirer pour eval-dojo
- Plugin Claude Code (`/plurai-simulation:simulate`) qui se connecte par navigateur à un service hébergé : graphe des situations, utilisateurs simulés, plan de correction rejoué. Ni prix, ni licence, ni politique de données, ni mesure sur la page.
- L'idée d'utilisateurs simulés qui parcourent un graphe de situations vaut une mention dans eval-dojo. Rien à installer.

### TechTideOhio/binnacle — Écarter
- MIT, 85 étoiles, v0.0.1. Lanceur Rust qui cherche 15 binaires d'évaluation sur le PATH ; ces outils sont 15 autres dépôts du même auteur. Scripts PowerShell présents. Trop jeune, aucune mesure examinée.

### VectifyAI/PageIndex — S'inspirer (librarian-bench)
- **Faits.** MIT, 40,4 k étoiles, v0.6.0. Construit un arbre de sommaire par document, qu'un LLM parcourt pour trouver les passages : pas d'embeddings ni de base vectorielle. Indexation annoncée à environ 0,001 $ par page ; 98,7 % sur FinanceBench (chiffres de l'auteur). Le dépôt traite les PDF textuels ; OCR et images sont dans l'offre hébergée.
- **À reprendre.** Une architecture de plus pour ton banc : « arbre + raisonnement » contre BM25 et vecteurs, avec le coût en appels LLM par question comme mesure, puisque c'est là que cette approche paie son absence d'index.

### XERJ Query-1 (article du 2026-11-05, corrigé le 06) — S'inspirer (librarian-bench)
- **Ce qu'il dit.** Un petit modèle (408 Mo, CPU) écrit un programme que le moteur exécute sur des faits stockés ; il répond UNKNOWN ou CONFLICT plutôt que d'inventer. Sur 160 questions : 1 erreur et 35 refus, contre 5 erreurs pour Opus 5.5 avec les bons enregistrements et 9 pour un RAG BM25.
- **Réserves (dites par les auteurs).** Questions tirées du jeu de développement ; données et correcteur non publiés ; refuse trop (383 sur 1 600) ; 20 refus sur 20 sur un grand espace de faits ; modèle non ouvert. Installation par `curl | sh`.
- **À reprendre.** Compter l'abstention à part des erreurs dans le banc de librarian-bench.

### NVIDIA/auto-ontology, ParusDB/parusdb, metal3d/ecluse — Hors périmètre
- **auto-ontology** (Apache-2.0, 12,7 k étoiles) : ontologie construite depuis les métadonnées d'une base, exposée par MCP ; Next.js, FastAPI, Postgres ; clé NVIDIA NIM. Piste client sur des données d'entreprise, comme open-ontologies.
- **parusdb** (Apache-2.0, 52 étoiles) : plateforme de données auto-hébergée (dlt, Trino, Supabase) avec agents ; Ollama possible.
- **ecluse** (GitLab, MIT, créé le 2026-11-06) : proxy Go qui met en file les requêtes vers TabbyAPI, ComfyUI ou Ollama et alterne les modèles sur un GPU. Linux. Sans objet tant que tu ne fais tourner qu'Ollama.

### meta/astryx, openonion/connectonion — Hors périmètre
- **astryx** (MIT, 27,7 k étoiles, bêta) : design system React 19 + StyleX, avec `AGENTS.md`, `llms.txt`, plugin Claude et point d'accès MCP sur son site. React seulement.
- **connectonion** (Apache-2.0, 1,6 k étoiles) : harnais et bibliothèque Python d'agents autour d'une commande `co`, avec crédit géré. Un autre harnais, pas un complément.

### dolthub/dolt — Hors périmètre pour la configuration, S'inspirer pour eval-dojo
- **Faits.** Apache-2.0, 24,9 k étoiles, créé en 2019, v2.7.3 du 2026-11-11, Go. Base SQL compatible MySQL dont les tables se versionnent comme un dépôt git : commits, branches, diff et fusion à la ligne et à la cellule, exposés en SQL et par une CLI calquée sur git. Installeur Windows (`.msi`, Chocolatey). Offres hébergées autour : DoltHub, DoltLab, Hosted Dolt. Le README dit que Dolt sert de socle à Beads et le présente comme mémoire d'agents. L'arborescence contient un serveur MCP intégré au serveur SQL (`go/cmd/dolt/commands/sqlserver/mcp.go`), non lu. Ni skill, ni plugin, ni hook pour Claude Code. README lu par extraits (849 lignes) ; aucune mesure relevée.
- **Pourquoi hors périmètre.** Ton état de run tient dans des fichiers Markdown versionnés par git (`run-autonome.md`, sprint status), relisibles après `/clear`. Y mettre une base ajoute un serveur à faire tourner sans rien résoudre. Son usage pour les agents passe par Beads, écarté le 2026-10-24 pour la même raison (il recoupe `run-autonome.md` et `avancement-run`).
- **À reprendre.** eval-dojo : un exemple concret pour la leçon sur le versionnage des jeux de données d'évaluation (qui a changé quelle étiquette, et quand), en écho à la règle « versionner ses jeux » d'« Agent Evals 101 ». Piste client : des agents qui écrivent dans une base, chacun sur sa branche, avec relecture du diff avant fusion.
- **Réserves.** Non vérifié : la télémétrie (de mémoire, Dolt envoie des métriques d'usage par défaut, désactivables), et les performances face à MySQL.

### charliehills.ai, « 23 fastest trending AI repos » — Écarter
- Page d'appel à inscription ; la liste n'est pas lisible sans s'abonner. Classement par étoiles gagnées en quatre semaines. Le seul dépôt nommé qui te concerne, Graphify, est déjà au bilan (écarté, ouvert).

## Propositions (rien n'est appliqué)

1. **Test T18 SkillEvaluator**, budget ≤ 1,50 $ : `tests-pratiques/T18-skillevaluator/protocole.md`.
2. **Scan ponctuel des transcriptions** avec gitleaks sur `~/.claude/projects`, en local, puis choix d'un `cleanupPeriodDays` (30 jours par défaut). Coût nul en tokens. Attention : `mesurer-couts` et `bilan-tokens` lisent ces transcriptions, donc réduire la rétention raccourcit ton historique de mesure ; à ne pas baisser sans archivage.
3. **Règle `deny` sur `Read(./.env)`** dans `~/.claude/settings.json`, si elle n'y est pas déjà (non vérifié).
4. **Claude Security** (natif) : l'ajouter au bilan en « À trancher », à essayer à la main sur un projet avant d'y passer un budget.
5. **Ajouts à `bilan.json` et `donnees.json`** (faits le 2026-11-14 avec l'accord d'Anaël, Claude Security compris, plus dolt en « Hors périmètre » ; page régénérée) pour les outils qui touchent à la configuration : skillevaluator (À trancher, ouvert), plannotator, lot-map, cogit, stroq, aidlc-workflows, crissp, bla, codex-security, strix, keenable, plurai-simulation, agentpilot (Écarter, conclu, preuve « analyse »), claude-security (À trancher, ouvert).
