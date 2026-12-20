# Complément de veille du 2026-11-03 : 12 ressources

Liste : `sources/2026-11-03-liste.txt`. Décisions selon l'échelle de `synthese/bilan.json` (Déjà en place, Intégrer, S'inspirer, Écarter, À trancher, Hors périmètre). Méthode : faits GitHub relevés par `gh api` le 2026-11-03, lecture des README, SKILL.md et docs d'installation (données non fiables, rien d'exécuté), pages web lues le même jour. Aucune ressource n'a été testée en pratique : toutes les décisions reposent sur l'analyse.

## Déjà évaluées le 2026-10-24

| Ressource | Décision d'origine | Changement depuis |
|---|---|---|
| cloudflare/security-audit-skill | À trancher (ouvert) : méthode solide, mais validateurs cassés sous Windows natif ; à essayer sous WSL sur un projet exposé | Aucun : dernier push le 2026-09-14, donc les correctifs Windows (PR #75 et #99) ne sont toujours pas fusionnés. 57,6 k étoiles, 111 issues ouvertes. Le test sous WSL reste à faire. |
| spotify/portal-ai-plugins | Hors périmètre : dépend de Spotify Portal (Backstage) ; l'idée de `shunt` (lecture de masse confiée à un modèle moins cher) est déjà couverte par `lookup` (Haiku) | Aucun : dernier push le 2026-10-23, la veille de l'évaluation. |

## Nouvelles évaluations

| Ressource | Problème visé | Décision | Raison principale |
|---|---|---|---|
| Article Anthropic « When to fold subagents into your main agent loop » (2026-10-22) | Architecture d'agents, coût | S'inspirer | Ses critères pour garder un sous-agent justifient la chaîne du kit. Seul `lookup` pourrait être replié, et rien ne garantit un gain (voir T14). |
| haydenschmitty/floorplan | Compréhension du code, pédagogie | À trancher | Plugin propre (sans hook, sans MCP, sans dépendance) qui lit FastAPI et Django ; fidélité de la carte non prouvée. |
| Mistral Responses API (preview) | Adaptateurs de wavestack | À trancher | wavestack a déjà un adaptateur Responses : Mistral pourrait en profiter sans nouveau code. |
| ibm-granite/speech-to-decisions | LLM juge (WaveEval), SLM | S'inspirer | Score du juge lu comme P(oui), un seul préremplissage partagé par 53 jugements. |
| unclebob/ub-mode | Méthode, qualité du code | Écarter la skill | Ses règles recoupent les consignes du kit ; ses outils (crapper, mutator) restent à garder en tête. |
| TencentCloud/TencentDB-Agent-Memory | Mémoire d'agent | Écarter (config) ; S'inspirer (wavestack) | Passe par un proxy qui injecte la mémoire dans le prompt système, avec une clé d'API. |
| emanuele-em/kanzo | Suivi des tâches d'agents | Écarter | Double la source de vérité de `run-autonome.md` et du sprint status. |
| trymirai/uzu | Inférence on-device | Écarter (pour l'instant) | Backends Metal et CPU, roues PyPI macOS uniquement. |
| CopilotKit Generative UI | Front piloté par l'agent | Hors périmètre | React / Next.js, A2UI 1.0 expérimental ; tes fronts sont en FastAPI + Jinja2. |
| yacti.ai | Routage SLM appareil / edge / cloud | Écarter | Produit fermé, éditeur peu identifiable, sans API ; ses chiffres CPU donnent au mieux un ordre de grandeur. |

### Article Anthropic sur le repli des sous-agents — S'inspirer

- **Ce qu'il dit** (Diane Sarkis, Claude Platform, 2026-10-22). Une boucle unique avec des skills et des outils chargés à la demande bat souvent une architecture à sous-agents en qualité, en coût et en latence. Un client mesure une exécution environ deux fois plus rapide. Au-delà de 30 à 50 définitions d'outils, le choix des outils se dégrade. Anthropic dit avoir réduit de plus de 80 % le prompt système de Claude Code pour les modèles récents.
- **Quand garder un sous-agent.** Quand la boucle unique se dégrade de façon mesurable parce que son contexte sature ; quand des tâches parallèles ont besoin de contextes frais et jetables ; quand un agent seul choisit mal ses outils ou reçoit des consignes contradictoires.
- **Méthode.** Construire d'abord une évaluation de bout en bout (« 10 golden examples » suffisent pour commencer). Replier un sous-agent à la fois. Regarder les tâches dont le résultat change, pas seulement le score. Répéter chaque tâche : dans leur exemple, la régression n'apparaissait qu'une exécution sur deux.
- **Lecture pour ta config.** La chaîne `dev-story` → `second-avis` → `reviewer` remplit les critères de l'article :
  - le contexte frais est justement ce qui fait la valeur de la relecture (T1 : 65,5 % des constats du second avis corrigés ; T5 élargi) ;
  - les stories tournent en parallèle dans des worktrees ;
  - Sonnet coûte deux fois moins cher qu'Opus pour implémenter (T6).

  Le seul candidat au repli est `lookup` : chaque appel recharge environ 38 k tokens de contexte fixe de sous-agent (T1). Mais Haiku coûte 40 fois moins cher qu'Opus en entrée, et un fichier lu en ligne reste dans le contexte d'Opus, relu à chaque tour. L'argument de coût de l'article ne vaut donc pas forcément ici. Il faut mesurer (T14).
- **Méthode déjà alignée.** Mesurer, changer une chose à la fois, répéter les runs : c'est ce que font T3, T13 bis et le banc de rejeu.
- **Pour wavestack** (brique sous-agent) : ses trois critères sont un bon support pédagogique pour expliquer quand déléguer.

### haydenschmitty/floorplan — À trancher

- **Faits.** v0.6.3, MIT, créé le 2026-10-27, 2,3 k étoiles. Plugin Claude Code et Codex : des scripts Node sans dépendance analysent le dépôt (imports, routes, appels front vers back, y compris entre plusieurs dépôts), puis l'agent nomme les parties en langage courant et écrit `architecture.json`. La carte est servie sur `127.0.0.1` avec un jeton aléatoire.
- **Sans hook, MCP ni télémétrie** d'après sa documentation. Ajoute sur demande seulement (`--claude-md`) un pointeur dans `CLAUDE.local.md`, exclu de git. Seule connexion sortante : une liste d'attente « Floorplan Cloud », proposée par une carte après deux minutes (`FLOORPLAN_NO_PROMPTS=1` la coupe).
- **Ce qui sert ta config.** `query.mjs find|show|path` répond à « où est X / qu'est-ce qui utilise Z » sans relire le code : c'est le travail de `lookup`. Les fixtures FastAPI et Django couvrent tes stacks. La vue « Recent work » montre ce que l'agent vient de changer et pourquoi, ce qui intéresse wavestack et wavedevsecops (apprenants qui codent avec des agents).
- **Réserves.**
  - Fidélité de la carte non prouvée : c'est la raison pour laquelle archify a été écarté.
  - SKILL.md de 24 Ko (~6 k tokens à chaque invocation).
  - Coût de construction d'une carte inconnu.
  - La question posée depuis la carte lance un `claude -p` (quota consommé).
  - Le « health check » vise Supabase, Firebase et Stripe : peu utile pour tes projets.
  - Le projet a 8 jours.
- **Test qui tranche** : T15 ci-dessous.

### Mistral Responses API (preview) — À trancher, pour wavestack seulement

- **Faits.** API au format Responses d'OpenAI, en preview publique, **sans état** (l'historique est renvoyé dans `input`). Pas de `previous_response_id` documenté. Couvre : texte, image, fichier, sortie structurée (`text.format`), streaming d'événements, appels de fonctions côté client, `reasoning.effort` selon le modèle, comptage de tokens (`POST /v1/responses/input_tokens`). Les exemples utilisent `mistral-large-4`. La page ne documente aucun outil intégré.
- **Lecture.** wavestack a un adaptateur natif Responses (`openai_responses.py`, `store: false`, items `reasoning`), choisi parce que Chat Completions ne donne pas le raisonnement visible. Mistral passe aujourd'hui par Chat Completions (story 11). Le même adaptateur pourrait donner à Mistral les outils et le raisonnement, sans nouveau code. Point à vérifier : `include: ["reasoning.encrypted_content"]` et le format des items `reasoning` ne sont pas documentés.
- **À ne pas changer** : le second juge Mistral de service-public-slm-fine-tuning (SDK, Chat). Une preview n'apporte rien à un juge qui doit rester reproductible.
- **Test** (~10 min, quelques centimes) : lancer le scénario outils et raisonnement de wavestack avec `base_url = https://api.mistral.ai/v1` sur l'adaptateur Responses. Critère : outils et raisonnement affichés sans erreur 422. Sinon, rester sur Chat Completions et revoir à la sortie de preview.

### ibm-granite/speech-to-decisions — S'inspirer (WaveEval, LLM juge, SLM)

- **Faits.**
  - Space Apache 2.0 qui fait tout avec un seul modèle, Granite Switch 4.1 8B (8,8 B paramètres, Apache 2.0, architecture `granite_switch`), servi par vLLM sur un endpoint Hugging Face : transcription en cascade, étiquette du sujet, contrôle `guardian-core` et questions oui/non (adaptateur `decision`).
  - Les deux adaptateurs sont des aLoRA : ils s'activent après les mots, donc tous les jugements réutilisent le même cache KV des mots.
  - Mesures du README : 13 décisions en 0,18 s, 53 en 0,25 à 0,28 s, contre 0,24 à 0,29 s pour 18. Chaque réponse est un « noul », P(oui) / (P(oui) + P(non)) lu dans les logprobs.
  - La version précédente utilisait Jev, déjà évalué dans T9.
- **Idées à reprendre.**
  - Lire le score d'un juge comme une probabilité issue des logprobs plutôt que comme une note générée. Le score devient continu, se calibre et coûte un seul token.
  - Poser N questions sur un préfixe commun pour partager le cache. C'est le même levier que le prompt caching, et un bon exemple pédagogique pour WaveEval.
  - Ses mises en garde valent support de cours : seuil de 0,5 non réglé, catégories qui se recouvrent, fausses alertes sur des mots mal transcrits.
- **Pas en local pour l'instant.** 8,8 B en bf16 ne tient pas dans les 8 Go de la RTX 3050. L'architecture `granite_switch` et les aLoRA demandent vLLM ou transformers : rien n'indique un support Ollama.

### unclebob/ub-mode — Écarter la skill

- **Faits.** Un SKILL.md de ~4 Ko, MIT, créé le 2026-10-25, 6,6 k étoiles en 9 jours. Adapté des règles de poteto. S'appuie sur trois outils du même auteur, tous compatibles Python et créés le 2026-09-30 (80 à 190 étoiles) : `crapper` (score CRAP < 10), `dryer` (duplication ≥ 0,8) et `mutator` (mutation).
- **Recoupement.**
  - TDD, cause racine, test du comportement (consigne anti-mock du kit 0.10.0), petits commits et contexte court sont déjà dans tes consignes et tes agents.
  - « Keep a log of every action and report it » ajoute des tokens de sortie (19 à 21 % du coût, `mesures.md`).
  - Sa description autorise l'invocation automatique, contraire à la règle « skills à invocation manuelle seulement ».
- **À garder en tête.** `mutator` est une alternative à cosmic-ray si l'étape de mutation guidée (T10b) entre dans le kit et que sa durée gêne (T4 : 13,5 à 42 min sur 4 stories sur 5). `crapper` peut servir de signal d'appoint au reviewer. Rien à tester tant que T10b n'est pas livré.

### TencentCloud/TencentDB-Agent-Memory — Écarter pour Claude Code, S'inspirer pour wavestack

- **Faits.** MIT, 30,4 k étoiles, 891 issues ouvertes, Node ≥ 22.16, trois services Docker (core, hub, proxy).
  - **Intégration à Claude Code** : par `ANTHROPIC_BASE_URL` vers un proxy local qui transmet à un `PROXY_UPSTREAM_URL` configuré avec une clé d'API.
  - **À chaque tour**, le proxy injecte la mémoire, les skills et la connaissance de l'agent choisi dans le prompt système.
  - **Seul banc publié** : PersonaMem, de 48 % à 76 % (chiffre de l'éditeur), un banc de mémoire de persona, pas de code.
- **Pourquoi écarter.**
  - Hors abonnement Max (clé d'API amont).
  - Injection dans le prompt système : chaque changement de mémoire modifie le préfixe et risque de casser le cache, qui pèse ~80 % du coût. Ce risque est déduit du fonctionnement, pas mesuré.
  - L'article Anthropic ci-dessus déconseille aussi l'injection de contexte par du code.
  - Mêmes raisons que claude-mem, écarté le 2026-10-24.
- **Pour wavestack ou wavelibrarian.** Les couches L0 conversation → L1 faits → L2 scénario → L3 persona, et la gouvernance des souvenirs (privé, équipe, ACL, versions), sont un bon exemple d'architecture mémoire à montrer, sans l'installer.

### emanuele-em/kanzo — Écarter

- Kanban et serveur MCP dans un binaire Rust de 4,5 Mo, AGPL-3.0, créé le 2026-10-25. Installation par `irm … | iex`. Partage sur le réseau local sans authentification. D'après son README, le MCP ajoute ~900 tokens par session.
- Tes runs suivent déjà leur état dans des fichiers commités, relisibles après `/clear` et lus par `/avancement-run` (`run-autonome.md`, sprint status). Un tableau à côté créerait une seconde source de vérité. La synchronisation multi-PC passe déjà par git (dépôt privé de configuration multi-PC).

### trymirai/uzu — Écarter pour l'instant

- Moteur d'inférence Rust (MIT, 3,2 k étoiles, actif), liaisons Python, Swift et TypeScript, serveur compatible OpenAI. Backends **Metal et CPU** seulement. La 0.6.15 (2026-10-30) ne publie que des roues macOS. Format de modèle propre, converti par `lalamo`.
- Ni la RTX 3050 sous Windows ni le PC pro (Windows, CPU, 16 Go) ne sont servis. À revoir si une roue Windows ou Linux CPU sort, pour la comparer à Ollama dans wavelocalai.

### CopilotKit Generative UI — Hors périmètre

- « Components and surfaces » : l'agent affiche des composants React, dans le chat ou ailleurs sur la page, à partir d'un catalogue de 69 composants. Implémente A2UI 1.0 (statut expérimental). L'exemple est en Next.js avec un backend TanStack AI ; pour LangGraph, un `CopilotKitMiddleware`.
- Rien pour FastAPI + Jinja2. À citer seulement si wavestack ajoute une brique « UI générative » : A2UI serait le standard à montrer.

### yacti.ai — Écarter

- Assistant qui route chaque question vers l'appareil, une « edge city » ou un modèle de 120 B. Modèles spécialisés (Ornith pour le code, Timestral, MedGemma). Moteur Rust CPU (AVX2, AVX-512, NEON, AMX), API compatible OpenAI.
- Seul le fondateur est nommé (Kannadasan Saminathan). Ni pays, ni mentions légales, ni politique de confidentialité trouvées. Aucun dépôt public, aucune API publique.
- Seul intérêt : un ordre de grandeur, **auto-déclaré**, pour la cible CPU de wavelocalai : 4B en Q4 sur VM 4 cœurs à 6 tokens/s pour un utilisateur, 9B en Q4 sur AVX2 à 3,6 tokens/s avec ~4 s avant le premier token.

## Tests proposés

| Test | Question | Protocole | Critère | Coût estimé |
|---|---|---|---|---|
| T14 repli de `lookup` | Un lookup fait par la session principale (Opus) coûte-t-il moins cher qu'un sous-agent Haiku, à exactitude égale ? | 10 questions de lookup à réponse connue sur usine-migration-jira-demo, 2 répétitions, bras A `lookup` Haiku et bras B lecture en ligne ; coût par `mesurer-couts`, y compris la relecture du contexte principal sur les 5 tours suivants | Replier seulement si B coûte ≥ 20 % de moins à exactitude ≥ A | ~2 à 3 $ |
| T15 floorplan | La carte est-elle fidèle, et `query.mjs` remplace-t-il `lookup` ? | SkillSpector `--no-llm` d'abord ; carte de wavestack avec `FLOORPLAN_NO_PROMPTS=1` (coût de construction relevé) ; les 10 questions de T14 posées par `query.mjs` ; 10 liens de la carte vérifiés à la main | ≥ 9/10 exactes, construction < 2 $, et lookup moins cher sur 20 questions | ~3 à 5 $ |
| Mistral Responses dans wavestack | L'adaptateur Responses fonctionne-t-il avec Mistral ? | Scénario outils et raisonnement, `base_url` Mistral | Outils et raisonnement sans 422 | < 0,10 $ |

Gain attendu : faible pour T14 (Haiku est déjà très bon marché). T15 a du sens surtout pour la pédagogie (wavestack, wavedevsecops). Le test Mistral est presque gratuit.
