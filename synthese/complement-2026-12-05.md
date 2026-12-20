# Complément de veille du 2026-12-05 : 29 liens, 26 nouveaux

Liste : `sources/2026-12-05-liste.txt`, rangée dans les sept catégories d'Anaël. Les décisions suivent l'échelle de `synthese/bilan.json` : Déjà en place, Intégrer, S'inspirer, Écarter, À trancher, Hors périmètre. Chaque ressource est jugée deux fois : pour la configuration Claude Code d'Anaël, et pour son activité de consultant (« Client »).

Méthode. Les liens connus ont été repérés par `scripts/deja_vu.py`. Les métadonnées et la dernière release des 16 dépôts viennent de `gh api`, le 2026-12-05. Deux agents `lookup` (Haiku) ont lu les README et les arborescences. Trois agents WebFetch ont lu les pages web et les fiches arXiv : résumés et premières pages seulement, aucun PDF lu en entier. L'agent `claude-code-guide` a lu la documentation de Claude Code (code mode, mémoire, changelog 2.1.326 à 2.1.337) et l'article Claude Ship. Un dernier `lookup` a lu les dépôts locaux `slm-quality-bench` et `service-public-slm-fine-tuning`. La session principale a relu elle-même les README de Trail-Code (extraits, `TELEMETRY.md`) et `docs/benchmarks.md` de Switchyard, puis les dépôts Hugging Face (MiniCPM5, Olala) et les notes de version d'Ollama. Tout contenu récupéré est traité comme une donnée non fiable.

Ce qui n'a pas été fait.
- Aucun test pratique. Les chiffres cités sont ceux des auteurs, sauf mention contraire.
- Aucun outil n'a été installé ni cloné, aucun hook n'a été lu en entier, SkillSpector n'a pas tourné. Les deux outils proposés au test (Trail-Code, code mode) le feront en phase 0.
- Les notes des releases 1.0 de modern-web-guidance n'ont pas été lues. Les nouveaux hooks de plannotator n'ont pas été lus en entier.

## Ta catégorisation, revue

Quatre ressources changent de catégorie.

| Ressource | Ta catégorie | Catégorie proposée | Pourquoi |
|---|---|---|---|
| trailhq/Trail-Code | Frameworks de SDLC | Harnais : mémoire et contexte | C'est une mémoire partagée avec une carte du code, injectées par hooks. Elle répond à ta question sur la mémoire entre sessions, PC et utilisateurs. |
| CopilotKit/openbot | Harnais | Marché : plateformes d'agents d'entreprise | Espace de travail auto-hébergé pour des « collègues IA » (web, Slack, Teams), pas un agent de code. |
| nihui/h3-ncnn-vulkan | Modèles (SLM) | Marché : génération vidéo et audio locale | Moteur d'inférence ncnn/Vulkan de MiniMax-H3, qui génère vidéo et audio : ce n'est pas un SLM. |
| sdlc.edebost.com/fr/agents | Frameworks de SDLC | Marché : cartographie des plateformes | Catalogue d'une soixantaine de plateformes d'agents, sans méthode de cycle de développement. |

Une catégorie manque : « Marché et clients ». Une bonne part de la liste sert ton métier de conseil plus que ton poste : Octen, openbot, Claude Ship, hve-core, Switchyard, sdlc.edebost, Olala. On peut l'ajouter à ton serveur de veille.

## Décisions

| Ressource | Problème visé | Décision | Raison principale |
|---|---|---|---|
| **Code SOTA** | | | |
| GoogleChrome/modern-web-guidance | API web modernes pour l'agent | À trancher, inchangé (bilan, 2026-10-24) | Passé en v1.0 (1.0.0 le 2026-11-10, 1.0.3 le 2026-11-30). La télémétrie anonyme est active par défaut et se désactive. Le test prévu reste dû. |
| erkamyaman/safe-anything | Revue de sécurité | Écarter (configuration) ; S'inspirer (devsecops-dojo) | 13 jours d'existence ; seules mesures, celles de l'auteur. `/security-review` et Claude Security, à trancher depuis le 2026-11-14, couvrent le besoin. |
| drawdb-io/drawdb | Schéma de base de données | Hors périmètre | Éditeur visuel sans intégration agent ; aucun de tes projets n'a de schéma relationnel à dessiner. |
| mvanhorn/last30days-skill | Veille sur les réseaux sociaux | Écarter pour l'instant (configuration) ; À trancher (veille marché) | Windows non pris en charge selon le README. Il faut un jeton X ou ScrapeCreators, et ses hooks n'ont pas été lus. |
| StarTrail-org/PixelRAG | Recherche sur des captures de pages | Hors périmètre (configuration) ; S'inspirer (librarian-bench) | Une architecture de recherche documentaire de plus pour le banc ; embedding de 2 B, qui tient sur la RTX 3050. |
| VoltAgent/awesome-design-md | Exemples de DESIGN.md | S'inspirer, inchangé (bilan ; T7 ter) | Déjà jugé ; ton DESIGN.md maison a été testé en T7 ter. |
| octen.ai | Recherche web pour agents | Écarter (configuration) ; S'inspirer (Client) | WebSearch natif suffit. Le classement Search API d'Artificial Analysis est une bonne référence pour un client. |
| erkamyaman/rust-anything | Réécriture en Rust | Écarter (tes projets) ; S'inspirer (méthode) | Tes projets passent leur temps dans l'inférence ou l'API ; voir la réponse plus bas. |
| **Harnais** | | | |
| unharnessed.dev | Harnais à un seul outil (REPL Python) | Écarter (quotidien) ; S'inspirer (harness-lab) | Une seule mesure, provisoire (Terminal-Bench, 47/66). Tu perdrais BMAD, les hooks et agent-cost-kit. Le code mode natif reprend l'idée. |
| Agent-Field/CodeAF | Harnais pour modèles ouverts | Écarter ; S'inspirer (frugal-ai-workbench) | Aperçu précoce ; DeepSWE 54,9 % selon l'auteur. Les modèles locaux sont trop lents au quotidien (T8). |
| CopilotKit/openbot | Plateforme de « collègues IA » | Hors périmètre ; Client | Pas un agent de code. |
| google-research/harness2 | Harnais qui s'améliore seul | S'inspirer (harness-lab, eval-dojo) | Article arXiv 2610.14224 : jusqu'à +11,8 points sur GLM-5 et Gemini 3.5 Flash. Outil de recherche, qui exige Google Cloud pour ses bancs. |
| dair.ai, MemRSI (2611.36706) | Mémoire apprise par RL | Hors périmètre ; S'inspirer (lecture) | Il faut entraîner un gestionnaire de mémoire (SFT puis GRPO), et aucun code n'est publié. |
| LangChain, « knowledge factory » | Entretien du savoir des agents | S'inspirer (configuration) | Une boucle : l'agent signale ce qui manque, puis une curation périodique. Elle complète l'étape 2 du plan mémoire. |
| **Frameworks de SDLC** | | | |
| NVIDIA-NeMo/Switchyard | Routage entre modèles | Écarter (configuration) ; S'inspirer (Client) | L'exemple Claude Code tourne sous Linux seulement. Ton routage fixe (Opus cadre, Sonnet code) est celui qu'il mesure comme le plus économe. |
| cursor/plugins, pstack | Méthode pour Cursor | Écarter | Pack de méthode (modes « poteto » et « overnight ») concurrent de BMAD. |
| dair.ai, Benchmark Factory (2611.18890) | Construire un banc interne | S'inspirer (banc-rejeu, eval-dojo, librarian-bench) | Ses contrôles « ancres » se reprennent tels quels pour valider tes bancs. |
| trailhq/Trail-Code | Mémoire d'équipe et carte du code | **À trancher, test T19 proposé** | −32 % de coût selon l'auteur, sur 162 runs. Mais une carte voisine, floorplan, a coûté +67 % en T15. |
| sdlc.edebost.com/fr/agents | Catalogue de plateformes | S'inspirer (Client) | Grille en six familles, en français, réutilisable en atelier. |
| microsoft/hve-core | Méthode RPI pour Copilot | Écarter (configuration) ; S'inspirer (Client) | Pack de méthode Copilot, sans mesure ; c'est la référence de Microsoft pour tes clients Copilot. |
| google/elephant-goldfish-model | Spec puis revue à contexte vierge | Écarter (installation) ; S'inspirer | Même principe que BMAD suivi de `second-avis` et `reviewer`. `/egm-drift-report` (écart entre spec et code) est l'idée à reprendre. |
| **Fonctions de Claude** | | | |
| Claude Ship | Suivi des PR après ouverture | Hors périmètre (configuration) ; Client | Réservé aux plans Team et Enterprise, avec dépôts GitHub. |
| Code mode | Enchaîner des appels d'outils en un tour | **À trancher, test T20 proposé** | Tes coûts suivent (pic de contexte × appels) ; il réduit les appels. Mais il est expérimental, et tes hooks de contrôle doivent rester actifs. |
| **Expérience utilisateur** | | | |
| backnotprop/plannotator | Annoter plans et diffs | Écarter, inchangé (complément 2026-11-14) | v0.29.18, nouveaux hooks (`hook-run`), mêmes raisons. |
| **Fine-tuning** | | | |
| arXiv 2611.10866, Deletion Tuning | Post-entraînement par masque de poids | Écarter (service-public-slm) ; S'inspirer (slm-weight-editing) | Inférieur au fine-tuning complet sous 1 B ; H200 ; code non publié. |
| **Modèles** | | | |
| Inkling 2 Mini (Thinking Machines) | MoE 26,4 B / 5,4 B actifs | Hors cible SLM ; en attente d'Ollama | Ollama le sert sur Apple silicon seulement (0.40.17) ; slm-quality-bench l'a déjà mis en attente le 2026-11-21. |
| OVHaiLLM/Olala-v1.0-mini-7A1B | MoE français 6,8 B / ~1 B actifs | À benchmarker dès qu'Ollama le charge ; Client | Modèle français sous Apache-2.0 ; il faut les forks d'OVH, et slm-quality-bench l'a mis en attente le 2026-11-20. |
| openbmb/MiniCPM5-15B-A2.5B | MoE 15 B / ~2,5 B actifs | **À benchmarker** (slm-quality-bench) | GGUF officiel sous Apache-2.0. MiniCPM5-2B est 2e de ton banc. Phase 0 : savoir si Ollama 0.40.14 le charge. |
| nihui/h3-ncnn-vulkan | Génération vidéo et audio | Hors périmètre | Pas un SLM ; budget de 14 Gio de RAM ; aucun projet concerné. |

## Réponses aux questions

### Code SOTA : quels liens t'aident à mieux coder ?
Aucun n'entre dans ta configuration. Deux idées sont à reprendre :
- **Les tests de caractérisation de rust-anything.** Il enregistre les sorties du code existant, puis les rejoue sur le nouveau code, pas à pas. La méthode vaut pour toute refonte, sans Rust : la prochaine story de refonte d'un de tes projets peut commencer par figer les sorties actuelles.
- **Le test de modern-web-guidance**, toujours dû : tes fronts FastAPI + Jinja2 gagneraient aux éléments `dialog` et `popover` natifs. Désactiver sa télémétrie si on l'essaie.

### Faut-il réécrire certains de tes projets en Rust ?
Non, d'après le relevé de `contexte/projets-locaux.md` et de tes dépôts.
- Les bancs (slm-quality-bench, frugal-ai-workbench, librarian-bench) passent leur temps dans l'inférence Ollama ou les appels d'API. Réécrire leur orchestration en Rust ne réduit pas ce temps.
- Les démonstrateurs pédagogiques (harness-lab, devsecops-dojo, eval-dojo) sont en Python pour être lus par des stagiaires. Rust leur ferait perdre ce public.
- Le seul candidat est un traitement CPU sur de gros fichiers : `mesurer-couts` et `bilan-tokens` lisent des Go de transcriptions JSONL. Il faut d'abord mesurer leur durée (déduit, non mesuré). S'ils sont lents, `orjson` ou `polars` coûtent moins qu'une réécriture.
- rust-anything n'isole son exécution (bac à sable) que sous macOS et Linux (README, ligne 178).

### Harnais : comment avoir la bonne information à travers sessions, PC et utilisateurs, sans surcharger le contexte ?
La doc (https://code.claude.com/docs/en/memory, lue le 2026-12-05) donne trois étages :
1. **Chargé à chaque session** : les `CLAUDE.md`, les règles `.claude/rules/` sans champ `paths`, les 200 premières lignes de `MEMORY.md`. Les `@import` sont chargés aussi : ils ne réduisent pas le contexte.
2. **Chargé à la demande** : le `CLAUDE.md` d'un sous-dossier quand l'agent y touche un fichier, les règles avec `paths` quand un fichier correspondant est touché, les fichiers thématiques de la mémoire, les skills.
3. **Partage** : la mémoire automatique reste locale à la machine. Elle est partagée entre les worktrees d'un même dépôt. La doc ne décrit aucune mémoire d'équipe, et le changelog du 2026-11-14 au 2026-12-05 n'en ajoute pas.

Ta mise en place (`autoMemoryDirectory` dans le dépôt privé de configuration multi-PC, synchronisé toutes les 15 min) couvre déjà « plusieurs PC ». Trois ajouts :
- **Déplacer le savoir des `CLAUDE.md` vers des règles à `paths`** quand il ne vaut que pour une partie du code. C'est le levier natif contre la surcharge du contexte, et il n'est pas encore utilisé dans tes dépôts (non vérifié dépôt par dépôt).
- **La boucle de la knowledge factory** : une consigne qui fait noter à l'agent un manque ou une erreur dans un fichier `a-curer.md` de la mémoire, puis une curation mensuelle (une routine `/schedule`, ou à la main). C'est l'étape 2 du plan mémoire (« élagage mensuel »), outillée.
- **Pour plusieurs utilisateurs, plus tard** : le savoir sur le code va dans le dépôt, versionné. C'est le modèle de Trail-Code (`.trail/`, des apprentissages rangés en personnels, du dépôt ou d'équipe, transmis par git). T19 mesure d'abord si cela paie sur ton poste.

### Frameworks de SDLC : mieux structurer ou réduire les coûts ?
Rien à adopter. Deux confirmations de tes choix :
- **Switchyard** (`docs/benchmarks.md`, lu) : sur DeepSWE, « Astra planifie, Luna exécute » garde 69,3 % de réussite contre 72,3 % pour Astra seul, pour 82 % d'économie. C'est ta chaîne, Opus cadre et Sonnet code. Ses routeurs appris ne font pas mieux que le routage fixe à coût égal, et T9 n'a trouvé aucun prédicteur utile sur tes stories.
- **elephant-goldfish** (Google) : spec écrite par un agent qui a le contexte, revue par des agents à contexte vierge. C'est le principe de BMAD suivi de `second-avis`. Son `/egm-drift-report` mesure l'écart entre la spec et le code après plusieurs fusions. agent-cost-kit n'a pas d'équivalent : c'est une piste de story pour le kit, sans mesure à ce stade.
- **Benchmark Factory** : avant de croire un banc maison, vérifier qu'il range dans le bon ordre deux modèles d'écart connu, qu'un banc trivial est réussi par tous, et que des correcteurs volontairement cassés échouent. À reprendre pour `banc-rejeu` et pour librarian-bench, qui doit publier une mesure.

### Fonctions de Claude : les exploites-tu ?
- **Code mode** (expérimental, v2.1.323+, `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1` dans l'environnement ou dans le bloc `env` de `~/.claude/settings.json`) : l'agent écrit du JavaScript qui enchaîne plusieurs outils en un tour. C'est la nouveauté qui peut le plus toucher tes coûts, puisqu'ils suivent le nombre d'appels. Avant de l'activer, trois réserves de la doc. Il fonctionne en terminal interactif seulement. Un sous-agent doit avoir `REPL` dans sa liste `tools`. Un hook `PreToolUse` doit viser `REPL` : tes hooks sur Bash ou Edit risquent de ne plus voir les appels. → T20.
- **Claude Ship** : réservé aux plans Team et Enterprise. Sans objet pour toi, mais c'est un argument client (Code Review GA, PR Steward et Approvals en bêta ; facturation à l'usage ; exclu en Zero Data Retention).
- **`REVIEW.md`** (2.1.333 et 2.1.334) : `/code-review` lit désormais un `REVIEW.md` à la racine ou par dossier. Le `reviewer` du kit pourrait y trouver ses critères propres au dépôt. Piste, sans mesure.
- **`$.session.usage().promptCache`** (2.1.333) : un mod peut lire l'état du cache et la raison de ses échecs. Cela intéresse `couts-session`, et la règle « ne pas poser le TTL d'1 h sans expiration mesurée ».
- Déjà en place chez toi : Claude Code 2.1.337 (dernière version), `cleanupPeriodDays: 365`.

### Expérience utilisateur : plannotator
Rien de neuf qui change la décision du 2026-11-14 (v0.28.64 → v0.29.18, nouveaux hooks). Ctrl+G et les commentaires de diff de l'application de bureau restent la voie native.

### Fine-tuning : arXiv 2611.10866
Deletion Tuning apprend quels poids supprimer au lieu d'en ajouter (adaptateur de 7 à 8 Mo au lieu de 30 Go). Il égale le fine-tuning complet sur 7 à 8 B, mais reste derrière sur 0,5 à 1 B (Llama 1B : 54,4 % contre 60,5 %). Il a été entraîné sur H200, et son code n'est pas publié. Pour service-public-slm-fine-tuning (QLoRA sur MiniCPM5-2B, arrêté le 2026-10-22), il n'apporte rien. Pour slm-weight-editing, c'est une référence de lecture : un masque binaire sur `gate_proj`, initialisé par un score Wanda.

### Modèles : faut-il les benchmarker, et le peut-on ?
| Modèle | Utile pour ton banc ? | Faisable sur ton PC aujourd'hui ? |
|---|---|---|
| MiniCPM5-15B-A2.5B | Oui. MiniCPM5-2B est déjà 2e de `full-20261018` (60,9 %). Le 15B dit s'il vaut ses ~9 Go en Q4. Le français n'est pas dans ses langues déclarées (en, zh), c'est justement ce que ton banc mesure. | Probablement. GGUF officiel (`openbmb/MiniCPM5-15B-A2.5B-GGUF`) et bartowski. Il déborde des ~6 Gio de VRAM vers la RAM (règle de `LANCER-LA-CAMPAGNE.md`). À vérifier : qu'Ollama 0.40.14 charge cette architecture MoE. |
| Olala mini 7A1B (OVH) | Oui, et c'est le plus intéressant pour un client : français, européen, Apache-2.0, ~1 B actifs, donc rapide sur CPU. | Non, tant qu'Ollama ne le charge pas : il faut les forks d'OVH, et la carte prévient que les quantifications génériques produisent des NaN. GGUF officiels de 6,0 à 6,9 Go (q5_k_m, q6_k, q8_0). Déjà en attente dans ton banc. |
| Inkling 2 Mini | Hors de ta cible (5,4 B actifs, Q4 à 17,6 Go). Intéressant comme modèle de code local (79,2 % SWE-bench Verified selon l'éditeur, à vérifier). | Non sous Windows : Ollama 0.40.17 le réserve à Apple silicon, et rien de plus jusqu'à la 0.40.21 (notes de version lues). llama.cpp le charge depuis le 23 novembre, mais ton banc est épinglé sur Ollama. |
| H3 (nihui) | Non : ce n'est pas un SLM. | Oui en principe (binaire Windows, Vulkan), mais lent (51 s par itération sur une RX 9060 XT selon l'auteur). |

À noter : le banc est épinglé sur Ollama 0.40.5, et la machine tourne en 0.40.14. La dernière version est la 0.40.21.

## Détail des ressources nouvelles

### trailhq/Trail-Code : À trancher (T19)
- **Faits (README, `TELEMETRY.md`, commit `d8a59c17cf`, lus).** MIT, 11,6 k étoiles, paquet npm `@trailhq/trail-code`, Node 22.3+. Deux volets.
  - La carte « graft » : tree-sitter, sans modèle, 24 langages, cache local ignoré par git.
  - Les apprentissages : des fichiers dans `.trail/`, versionnés avec le code. Les apprentissages personnels vont dans `~/.trail`.
  - `trail init` ajoute des hooks et un `.mcp.json` à Claude Code. Il relit une fois tes sessions passées dans le dépôt, avec Sonnet sous ta connexion. Il relit aussi les revues des 50 dernières PR fusionnées, par `gh`.
  - Chaque prompt reçoit des pointeurs vers le code concerné et les apprentissages qui le touchent. `trail check` contrôle une branche avant la PR.
  - Télémétrie anonyme par défaut, désactivable. L'événement `install` part dès `npm install`. Un espace d'équipe en ligne est annoncé (« soon »).
- **Mesures de l'auteur.** Trois bancs, tous mesurés par l'éditeur sur son propre outil, avec des modèles antérieurs aux tiens :
  - 162 runs avec Sonnet 5 et un juge Opus 4.8 : coût −32 %, tokens d'entrée non cachés −42 %, temps −60 %, exactitude égale ;
  - SWE-bench Verified avec Sonnet 5 : 33/50 contre 27/50 ;
  - PocketBase avec Opus : −21 % de coût.
- **Pourquoi À trancher.** C'est la seule ressource de la liste qui répond directement à ta question sur la mémoire. Mais T15 (floorplan, carte voisine) a coûté +67 % par question, parce que la carte ne donnait ni ligne ni valeur. Trail injecte des pointeurs à chaque prompt au lieu d'être interrogé, ce qui peut changer le résultat. Seul un test le dira.
- **Réserves.** Hooks à chaque prompt (risque de contexte et de latence) ; relecture des sessions passées à couper pour le test ; télémétrie à couper ; aucun support Windows annoncé ni démenti.

### Code mode : À trancher (T20)
Voir la réponse « Fonctions de Claude ». Le risque principal n'est pas le coût, c'est la sûreté : le contrôle rapide du kit et les règles de permission sur Bash doivent continuer de voir chaque appel. La phase 0 vérifie aussi que le code mode marche avec `claude -p` : la doc dit « terminal interactif seulement ».

### google/elephant-goldfish-model : Écarter l'installation, S'inspirer
- **Faits.** Apache-2.0, 25 k étoiles, v0.2.0 du 2026-12-04, plugin `egm@egm`.
  - Commandes : `/egm-brainstorm`, `/egm-draft`, `/egm-review`, `/egm-resolve`, `/egm-drift-report`, `/egm-bootstrap`, `/egm-review-loop`.
  - Agents servis : Claude Code, Codex CLI, Antigravity et Cowork.
  - Aucune mesure publiée.
- **Pourquoi.** C'est un pack de méthode qui revendique les étapes de BMAD : la règle de `~/.claude/CLAUDE.md` l'écarte.
- **À reprendre.** Le rapport de dérive entre spec et code, comme idée de story pour agent-cost-kit.

### NVIDIA-NeMo/Switchyard : Écarter, S'inspirer (Client)
- **Faits.** Apache-2.0, v0.4.0, Rust avec un paquet PyPI.
  - Routeurs : Stage, qui escalade après des erreurs ; Task, un classifieur LLM ; Composite, qui s'appuie sur Luna Decisions, le même service que Jev en T9.
  - Le proxy compatible Anthropic n'est qu'une démo, et l'exemple Claude Code tourne sous Linux x86_64 seulement.
- **Mesures de l'auteur** (DeepSWE v1.1, 113 tâches × 3) : voir plus haut. Sur des modèles ouverts, Composite obtient 74,3 % pour ~75 $, Kimi seul 76,4 % pour ~110 $.
- **Client.** Ce sont des chiffres solides pour expliquer le routage planificateur et exécutant à un client.

### erkamyaman/safe-anything : Écarter, S'inspirer (devsecops-dojo)
- **Faits.** MIT, v1.2.1, créé le 2026-11-22.
  - Binaire Rust de 112 règles, qui couvre aussi 15 formats de fichiers de verrouillage.
  - Il s'expose en serveur MCP (outils `scan` et `list_rules`) et en GitHub Action, sans hooks.
  - Seul le contrôle des dépendances sort sur le réseau.
- **Mesures de l'auteur.** Juice Shop : 67 résultats, dont 2 à 3 faux positifs. DVWA : 63 résultats, dont ~4 faux positifs.
- **Pourquoi.** Il est trop jeune, et la piste Claude Security est déjà ouverte. Pour devsecops-dojo, un binaire unique sous Windows et un catalogue de règles lisible font un bon support d'exercice, à comparer à Semgrep en atelier.

### mvanhorn/last30days-skill : Écarter pour l'instant, À trancher (veille marché)
- **Faits.** MIT, 80,8 k étoiles, v4.9.0. Skill avec `hooks.json`, contenu non lu.
  - Sources : Reddit et HN sans clé ; X, YouTube et TikTok avec un `X_BEARER_TOKEN`, ScrapeCreators (10 000 appels gratuits) ou un navigateur connecté.
  - Le README reporte le support Windows (ligne 257).
- **Pourquoi.** Il sert ton second but (veille de marché) mieux que ta configuration de code. Deux voies : attendre le support Windows, ou le faire tourner dans une routine cloud (`/schedule`, environnement Linux). Dans les deux cas, il faudrait d'abord lire les hooks, le passer à SkillSpector et choisir une source sans compte personnel.
- **Lien avec l'étape 7 du plan mémoire** (veille hors Discord) : il ne règle pas le dépôt d'un lien depuis le téléphone.

### StarTrail-org/PixelRAG : S'inspirer (librarian-bench)
Apache-2.0, article arXiv 2606.28344 (Berkeley, non lu). Il cherche sur des captures d'écran de pages, avec Qwen3-VL-Embedding-2B ajusté par LoRA. Le GPU est optionnel. Le plugin Claude `pixelbrowse` appelle un serveur local, et un service hébergé existe (`api.pixelrag.ai`). C'est une architecture « sans analyse du HTML » à ajouter au banc d'architectures de recherche documentaire.

### google-research/harness2 et MemRSI : S'inspirer
- harness2 (arXiv 2610.14224) fait évoluer le harnais tâche par tâche (boucle Propose–Probe–Compose). Gains de l'auteur sur GLM-5 et Gemini 3.5 Flash : jusqu'à +11,5 points sur WorkBuddy-Bench, +4,5 sur JobBench et +11,8 sur LAB.
- MemRSI (2611.36706) fait évoluer le harnais de la mémoire par RL : +8,6 points selon le résumé, sans code publié.
- Les deux partagent une règle : garder une modification seulement si une mesure tenue à part s'améliore. Ta veille l'applique déjà, avec un critère fixé avant les runs. Pour harness-lab, c'est une brique à montrer (« le harnais qui se règle »).

### LangChain, « How to build a knowledge factory » (Harrison Chase, 2026-11-21) : S'inspirer
Trois savoirs : procédures (skills), domaine, accès aux données. Une boucle : l'agent signale un manque par un outil, un agent curateur planifié relit les signalements, les traces et les sources, puis met à jour. Aucun chiffre. Voir la proposition dans « Harnais ».

### Unharnessed et CodeAF : Écarter, S'inspirer
- Unharnessed (MIT, Rust, terminal et VS Code) : un seul outil, une session Python persistante. Résultat de l'auteur, « provisoire » : Terminal-Bench 4.0, 47/66 avec Opus 5.5. Il accepte un abonnement Claude Pro ou Max : avant tout essai, vérifier que les conditions d'utilisation de l'abonnement autorisent un harnais tiers (non vérifié ici).
- CodeAF (Apache-2.0, binaire Go, Ollama sans clé) vise les modèles ouverts. T8 a montré que le modèle local le plus capable met 52 à 78 s avant son premier jeton sur ton poste.
- Pour harness-lab : le REPL persistant et le code mode sont la même idée, à montrer côte à côte.

### cursor/plugins (pstack) et microsoft/hve-core : Écarter, Client
- pstack : plugin Cursor (agents, automatisations, guides « poteto », « overnight » et `docs/harness/claude-code.md`), avec une licence propre au dossier.
- hve-core : agents `.agent.md` au format Copilot (`rpi-researcher`, `rpi-planner-critic`, `rpi-reviewer`), sans mesure.
- Les deux sont des packs de méthode. Pour tes clients sous GitHub Copilot, hve-core est la référence de Microsoft : RPI ressemble à ta chaîne, et les rôles se comparent un à un.

### Octen, openbot, sdlc.edebost, Claude Ship, drawdb, h3 : Client ou hors périmètre
- **Octen** : API de recherche pour agents. Plan illimité dès 20 $ par mois, chiffres de l'éditeur (indice 86, 0,037 $ par tâche) tirés du classement Artificial Analysis.
- **openbot** : plateforme auto-hébergée (Kubernetes, PostgreSQL) ; le module de mémoire est sous licence séparée.
- **sdlc.edebost** : la grille en six familles (software factories, agents cloud, forges, orchestration, ADE, plateformes ouvertes) sert à présenter le marché à un client.
- **drawdb** : sous AGPL-3.0. Libre en usage interne ; une version modifiée mise à disposition d'autres doit publier son code.

## Pour tes clients (GitHub Copilot, Claude Code, Antigravity, Kilo Code)

Réponse d'Anaël du 2026-12-05. Pour chaque outil client, ce que la vague apporte (déduit des faits relevés plus haut, rien n'a été essayé chez un client) :

| Outil client | Ressources utiles | Usage en mission |
|---|---|---|
| GitHub Copilot | microsoft/hve-core (agents `.agent.md` RPI) ; modern-web-guidance (manifestes multi-agents) | Méthode de référence de Microsoft à comparer à la chaîne cadrage, code, revue à contexte vierge. |
| Claude Code | Claude Ship (Team et Enterprise : Code Review GA, PR Steward et Approvals en bêta) ; code mode (après T20) ; `REVIEW.md` lu par `/code-review` | Offre « après la PR » à présenter aux clients Enterprise, avec ses exclusions (ZDR, HIPAA, clés gérées par le client). |
| Antigravity | google/elephant-goldfish-model (plugin pour Antigravity, Claude Code, Codex) | Spec par un agent avec contexte, revue par des agents à contexte vierge : un format de méthode portable entre les outils d'un client. |
| Kilo Code | Rien de propre dans la vague. Il accepte plusieurs fournisseurs, d'où l'intérêt de Switchyard (routage) et d'Olala (modèle français) pour un client souverain | À rouvrir à la prochaine vague, avec des liens sur Kilo Code. |
| Tous | Switchyard (chiffres de routage), sdlc.edebost (grille du marché en six familles), Benchmark Factory (valider un banc interne avant d'y croire), Octen (recherche web pour agents) | Notes et ateliers. |

## Suite donnée (Anaël, 2026-12-05)

Tout est validé.
- T19 et T20 ont tourné le 2026-12-05 avec un bras témoin commun, pour 15,07 $ en tout.
  - **T19, Trail-Code : écarté.** Coût +4,8 % [−5,4 ; +15,8] contre −15 % visés, réussite égale. L'agent n'a jamais interrogé la carte. Seule l'idée des apprentissages versionnés est gardée.
  - **T20, code mode : arrêté en phase 0.** `claude -p` ignore le mode, il n'y a donc rien de mesurable pour la chaîne du kit.
  - Détail dans `tests-pratiques/T19-trail-code/resultats.md` et `T20-code-mode/resultats.md`.
- Phase 0 de MiniCPM5-15B, mesurée le 2026-12-05 : **échec**. Le pull de `hf.co/openbmb/MiniCPM5-15B-A2.5B-GGUF:Q4_K_M` passe (9,1 Go, 11 min), mais Ollama 0.40.14 refuse le chargement : `unknown model architecture: 'minicpm5_moe'`. Aucune note de version d'Ollama jusqu'à la 0.40.21 ne cite MiniCPM5 (relevé du jour, non essayé). Le modèle rejoint donc Olala et Inkling dans la liste « en attente du support d'Ollama » de slm-quality-bench. Le modèle téléchargé reste dans Ollama.
- **Ollama mis à jour en 0.40.21 le 2026-12-05** (winget, demande d'Anaël), puis les trois modèles ont été essayés avec une requête de contrôle en français, mesurée sur ce PC :
  - **MiniCPM5-15B-A2.5B (Q4_K_M) : il tourne.** La montée de version de llama.cpp (b12973) apporte `minicpm5_moe`. Il occupe 9,5 Go, à 32 % sur le CPU et 68 % sur le GPU, et génère environ 60 jetons/s (une mesure). Son français est correct, avec de petites maladresses. Candidat pour slm-quality-bench.
  - **Inkling 2 Mini (bibliothèque Ollama, iq4_NL, 19 Go avec le projecteur et le drafter) : il tourne sous Windows**, avec le runner `llamacpp`. Mais il ne génère que **4 jetons/s** : les couches en boucle et le débordement de la VRAM de 8 Go le rendent impropre à un usage interactif sur ce PC. Le français est bon.
  - **Olala mini 7A1B (GGUF officiel d'OVH, Q5_K_M) : il ne tourne pas.** Erreur `unknown model architecture: 'olala'`. Il faut toujours les forks d'OVH.
  - Ollama 0.40.21 ajoute aussi Qwen4-35B-A3B, candidat pour le banc. Le banc reste épinglé sur 0.40.5 dans `campaigns/*.yaml`.
  - Les téléchargements ont été lents sur le réseau d'origine (100 à 250 Ko/s, coupures du stockage Cloudflare d'Ollama et de Hugging Face). Ils ont été finis sur données mobiles (3 à 10 Mo/s).
- Les six entrées et la note de modern-web-guidance sont dans `bilan.json` et `donnees.json`, et la page est régénérée.
- La consigne de curation est dans `~/.claude/CLAUDE.md` (section « Mémoire : signaler, puis curer »), avec ``memoire/a-curer.md` du dépôt privé de configuration` et `CURATION.md`, poussés (commit `e126500`).
- Les deux pistes de story sont dans agent-cost-kit, `docs/amelioration-continue.md` (points 41 et 42, PR #53).

## Propositions faites le 2026-12-05

1. **Tests.** T19 Trail-Code (≤ 12 $) et T20 code mode (≤ 10 $). Protocoles dans `tests-pratiques/T19-trail-code/` et `tests-pratiques/T20-code-mode/`, lignes ajoutées à `PLAN.md`.
2. **slm-quality-bench**, dans une session de ce dépôt.
   - Phase 0 gratuite : `ollama pull hf.co/openbmb/MiniCPM5-15B-A2.5B-GGUF:Q4_K_M`, puis une requête de contrôle. Si le modèle se charge, l'ajouter à `models.yaml` pour une campagne courte.
   - Passer Ollama de 0.40.14 à 0.40.21 entre deux campagnes, puis réépingler le banc.
3. **`bilan.json` et `donnees.json`** : ajouter `trail-code` (À trancher, ouvert, preuve `analyse`, T19 proposé), `code-mode` (À trancher, ouvert, T20 proposé), `elephant-goldfish` (Écarter, conclu, analyse), `switchyard` (Écarter, conclu, analyse), `safe-anything` (Écarter, conclu, analyse) et `last30days` (Écarter, conclu, analyse). Compléter la note de `modern-web-guidance` : « v1.0 depuis le 2026-11-10, télémétrie anonyme par défaut, désactivable ».
4. **Mémoire** (étape 2 du plan du 2026-11-14) : la consigne « signaler un manque dans `a-curer.md` » et une curation mensuelle. Gain non chiffré ; elle coûte une ligne de `CLAUDE.md` lue à chaque appel.
5. **agent-cost-kit** : deux pistes de story sans mesure, le rapport de dérive spec/code (elephant-goldfish) et la lecture d'un `REVIEW.md` par le `reviewer`.
