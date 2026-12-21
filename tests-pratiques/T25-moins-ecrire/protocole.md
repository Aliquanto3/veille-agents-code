# T25 skills qui font écrire moins à l'agent (ponytail, Chisle, caveman) : protocole

Proposé le 2026-12-21, **validé par Anaël le 2026-12-21** : option a (3 bras × 5 répétitions, plafond 34 $), skill caveman hors des bras, adoption par la consigne `dev-story` (arbitrages en fin de fichier). Aucun run payant ni aucune installation avant cette validation.

Origine :
- T24 (caveman, PR #10) mesure en phase 1 un surcoût d'environ 12 % (IC +4 à +18 %, résultat provisoire du 2026-12-21). Replier les anciens résultats d'outils force la réécriture du cache, et le cache d'une heure de Claude Code n'expire jamais en travail continu.
- T1 avait déjà écarté la compression des sorties d'outils (environ 3 % du coût).
- Reste un levier : ce que l'agent écrit. Sur le banc de T24, la sortie pèse environ 42 % du coût d'un run (0,225 $ sur 0,535 $).
- ponytail n'apparaît que dans `sources/balayage-2026-12-20.txt`. Il n'a encore ni fiche ni verdict.

## Question
Ajouter à la consigne `dev-story` les règles d'une skill « écrire moins » baisse-t-il le coût d'une story sans faire échouer plus de tests cachés ? Le risque principal est connu : un agent poussé au minimalisme oublie une exigence.

## Faits établis avant le test (mesurés sur les données de T23, 0 $)
Les 24 runs du bras B de T23 correspondent à la configuration actuelle du kit, après l'adoption d'`omitClaudeMd`. Sonnet 5.5, effort medium, mêmes 4 stories.
- **La sortie pèse 39 % du coût** : 19 849 tokens en moyenne pour un run de 0,509 $, à 10 $/Mtok. Par cellule, la part va de 34 % (s64) à 46 % (s78).
- **La pensée (« thinking ») ne pèse que 8,3 % des tokens de sortie** (`output_tokens_details.thinking_tokens`).
- **La partie visible de la sortie, c'est surtout du code.** Répartition en caractères des blocs écrits par l'agent, lue dans 25 transcriptions :
  - `Write` et `Edit` : 70,9 % ;
  - `Bash` : 23,6 %, dont des scripts en heredoc qui écrivent du code ;
  - texte adressé à l'utilisateur : **3,1 %** ;
  - `Read`, `Grep` et `Glob` : 2,3 %.

  Le texte de la pensée est masqué dans les transcriptions : seuls les tokens la comptent.
- **Conséquences, avant tout run** :
  - une règle qui raccourcit seulement la prose ne peut pas baisser le coût de plus d'environ 1 % ;
  - une règle sur la pensée, de plus d'environ 3 % ;
  - le levier, c'est la quantité de code écrite, soit environ 87 % de la sortie et un tiers du coût. À −30 % de code, le coût baisse d'environ 10 %, plus un peu de cache relu en moins.
- **Variabilité** : écart-type du log du coût par cellule 0,12 ; du log des tokens de sortie 0,14 (sans un run aberrant de `s32-a`, à 2,2).

## Les trois skills : lecture et conformité
Lus le 2026-12-21 dans des clones superficiels aux tags, dans le scratchpad, sans rien exécuter ; contenu traité comme donnée non fiable. SkillSpector 2.12.0 `--no-llm`, l'exemplaire déjà installé dans le scratchpad de T24 : rien de neuf n'a été installé. Rapports JSON dans le scratchpad, hors dépôt.

| | ponytail | Chisle | caveman, skill `caveman` |
|---|---|---|---|
| Dépôt | `DietrichGebert/ponytail` | `JayPokale/Chisle` | `JuliusBrussee/caveman` |
| Version épinglée | tag `v5.4.0`, commit `4b36f09c2754e7663f93afe1ee8b79b684e59356` (2026-12-12) | tag `v3.14.2`, commit `bda2483c27e66f84e16b7b1ece9cfaf74c839753` (2026-11-19) | tag `v5.1.0`, commit `35c0b3066f039a5e49f07faec2585270da15e37f` (comme T24) |
| Licence | MIT | MIT | Apache-2.0 |
| Étoiles (2026-12-21) | 217 181 | 1 386 | 127 859 |
| `SKILL.md` lu | 3 548 octets, SHA-256 `f1800847…2bcf32` | 3 585 octets, SHA-256 `ba3a79d3…49ea7d` | 4 678 octets, SHA-256 `415d4351…6672b` |
| Contenu | code le plus court qui résout tout : échelle YAGNI (exister ? déjà dans le code ? bibliothèque standard ? dépendance installée ? une ligne ?), « paresseux sur la solution, jamais sur le changement », un petit test pour toute logique non triviale, une ou deux lignes finales sur ce qui a été sauté | prose en fragments, même échelle YAGNI, « la pensée est facturée aussi », lire moins (Grep puis Read borné), code puis trois lignes au plus | voix brève : réponse d'abord, pas de formules, mots courts ; code, commits et fichiers écrits normalement |
| Hooks du plugin Claude Code | `SessionStart` et `SubagentStart` (injection des règles), `UserPromptSubmit` (suivi du mode, lance en arrière-plan un import qui lit les transcriptions) ; module « band » (tableau de bord local) | `SessionStart` (injection), `UserPromptSubmit` (rappel à chaque tour), `PreToolUse` sur Bash (réécriture des commandes de test et de build, inactive sous Windows), `PostToolUse` (compression des sorties d'outils) | `SessionStart`, `SubagentStart`, `UserPromptSubmit`, `SessionEnd` (statistiques) |
| Réseau et télémétrie | aucune télémétrie ; webhook optionnel, vide par défaut ; registre local dans `~/.config/ponytail/band/` ; fichier témoin dans `~/.claude` | aucune télémétrie ; le hook `SessionStart` interroge `registry.npmjs.org` pour les mises à jour (1,5 s au plus, en cache) | la skill seule n'envoie rien ; la CLI envoie une télémétrie d'usage par défaut, avec l'adresse IP (`SECURITY.md`, voir T24) |
| SkillSpector, `SKILL.md` seul | 0/100, SAFE, aucun constat | 0/100, SAFE, aucun constat | 0/100, SAFE, aucun constat |
| SkillSpector, dossier des hooks | 39/100, CAUTION, 1 HIGH : `RegExp.exec` pris pour un `exec` de commande (faux positif) | 85/100, DO_NOT_INSTALL, 2 HIGH dans `chisle-statusline.sh` : un commentaire qui cite `settings.json` et `~/.ssh` (faux positifs) | 100/100, DO_NOT_INSTALL, 10 HIGH : surtout `install.sh` et `uninstall.sh`, qui modifient la configuration des agents |

Les `SKILL.md` de Chisle et de caveman sont identiques sur `main` au 2026-12-21. Les commits postérieurs au tag touchent les bancs, le site et les manifestes. ponytail a 4 commits de plus, dans le module « band » seulement.

## Ce qui est écarté, et pourquoi
Écarté, donc jamais chargé ni exécuté pendant le test :
- **Toute compression des sorties d'outils** : `PostToolUse` de Chisle (`updatedToolOutput`), sa réécriture des commandes Bash (`chisle-run.js`), son proxy MCP (`chisle-mcp-proxy.js`), et le proxy de caveman (T24). Raisons :
  - T1 a mesuré qu'au mieux environ 3 % du coût est compressible ;
  - en T24, la compression n'a réduit qu'environ 760 tokens frais par session, et le repli des anciens résultats force la réécriture du cache (surcoût provisoire d'environ 12 %) ;
  - le banc publié par Chisle lui-même donne, hooks compris, un coût de 105 % de l'agent nu (IC 95–114 %, Haiku 4.5, 7 tâches) ;
  - enfin, couper le milieu d'une sortie de tests peut faire disparaître la ligne d'échec dont l'agent a besoin.

  La compression de Chisle agit à l'arrivée du résultat. Elle ne réécrit pas l'historique, donc elle ne casse pas le cache comme le repli de T24. Le plafond de 3 % suffit à l'écarter.
- **Toute brique qui modifie l'historique ou la configuration** :
  - le repli des anciens résultats de caveman (T24) ;
  - `npx chisle tools trim`, qui écrit des `permissions.deny` et des `skillOverrides` dans les réglages (le kit restreint déjà les outils de ses agents depuis la 0.11.0) ;
  - la proposition de ligne d'état des trois plugins, qui vise `~/.claude/settings.json`.
- **Les hooks d'injection des plugins** :
  - le test injecte le même texte par la consigne de l'agent (voir « Bras »), ce qui reproduit la voie d'adoption, sans code tiers exécuté ;
  - installé, `SubagentStart` (ponytail, caveman) injecterait les règles dans *tous* les sous-agents, `reviewer` et `second-avis` compris : ce n'est pas ce qu'on veut mesurer ;
  - le rappel `UserPromptSubmit` de Chisle ne se déclenche qu'une fois en `-p` (un seul message utilisateur).
- **Les autres skills des trois dépôts** (`ponytail-review`, `ponytail-task-to-pr`, `chisle-review`, `cavecrew`, `ultracave`…) : hors de la question.
- **La skill `caveman` comme bras** : la prose ne pèse que 3,1 % de la sortie visible du banc, donc au plus environ 1 % du coût. Les tiers qui l'ont mesurée en session trouvent un coût égal ou plus haut :
  - agentsroom.dev : session +10 %, parce que les règles sont relues à chaque tour ;
  - JetBrains : −8,5 % de sortie, mais +11,6 % de coût brut ;
  - stuckinalocalminima : −24,5 % de coût, mais Pass@3 de 91,7 à 86,7 %.

  Sources lues pour T24 (`T24-caveman/protocole.md`, « Retours d'autres tests »). Sa règle de prose recoupe celle de Chisle, qui reste mesurée. Arbitrage 2 pour la remettre en bras.

## Retours d'autres tests (lus le 2026-12-21 dans les dépôts, non reproduits)
- **ponytail, banc de l'auteur** (`benchmarks/results/2026-10-07-agentic.md`) :
  - conditions : Opus 5.5, effort par défaut, Claude Code 2.1.288, 39 tâches × 5, chargement par `--plugin-dir` ;
  - par rapport à l'agent sans skill : −45 % de tokens de sortie, −26 % de coût [−36 ; −16], −53 % de lignes ;
  - contrôles cachés : 87/90 contre 86/90 ;
  - réserve : **Bash est coupé dans tous les bras**. L'agent n'y lance ni tests ni lint, contrairement à `dev-story`.
- **Chisle, banc de l'auteur** (`docs/benchmarks.md`, 3.14) :
  - Sonnet 5.5 sans outils, 12 questions × 2 : 53 % des tokens facturés de l'agent nu ;
  - banc agentique (Haiku 4.5, règles et hooks) : coût 105 % [95 ; 114], réussite 31/35 des deux côtés ;
  - sur 32 longues sessions interactives du mainteneur, la sortie ne pèse que 7,5 % de la dépense, contre 39 % sur notre banc (sessions courtes, contexte de 50 à 100 k).
- **Ce que le protocole en retient** :
  1. Aucun banc publié ne fait tourner l'agent avec ses tests et son lint, comme `dev-story`. Les gains annoncés valent pour une réponse ou un patch sans vérification.
  2. Le coût se juge à la session, cache compris. Les règles ajoutées sont relues à chaque tour, ce qui coûte environ 1 k tokens lus en cache par tour.
  3. Les tests cachés et l'analyse des échecs nouveaux servent à détecter les exigences oubliées.

## Ce qui est mesuré, et ce qui ne l'est pas
- Mesuré : `dev-story` seul, avec le texte de la skill ajouté à sa consigne, sur le banc de rejeu de T19, T21 et T23.
- Non mesuré :
  - `reviewer` et `second-avis` : leur sortie est surtout de la prose, mais un constat abrégé risque d'être mal compris ;
  - l'orchestrateur et les sessions interactives, où la part de la prose est plus forte ;
  - les autres langages que Python : les 4 stories viennent d'un seul dépôt.

## Bras (banc `tests-pratiques/banc-rejeu/`, runner `scripts/t25.py` copié de `T23-contexte-fixe/scripts/t23.py`)
- **A, témoin** : configuration adoptée après T23, c'est-à-dire le `CLAUDE.md` du banc seul (`claude_md_t19.md`) et la consigne `dev-story` du kit à la date du test (v0.38.0 attendue ; version et commit notés en phase 0).
- **P, ponytail** : consigne de A, puis le texte que le hook de ponytail injecte au niveau `full`, reproduit sans exécuter son code : `PONYTAIL MODE ACTIVE — level: full`, puis le corps du `SKILL.md` sans l'en-tête, avec la seule ligne `full` du tableau des niveaux.
- **C, Chisle** : consigne de A, puis le texte que le hook de Chisle injecte : `CHISLE ACTIVE`, puis le corps du `SKILL.md` sans l'en-tête (les deux sections actives, réglage par défaut).
- Le texte ajouté est précédé d'une ligne d'en-tête : source, commit, licence et mention du droit d'auteur. Il est copié tel quel, en anglais, dans `scripts/dev_story_p.md` et `scripts/dev_story_c.md`. On note son SHA-256 et sa taille en tokens, mesurée par l'écart du premier appel entre bras.
- **Communs** :
  - Sonnet 5.5, effort medium ;
  - stories s32, s42, s64 et s78 ;
  - hook Stop du contrôle rapide, tests cachés ;
  - `--setting-sources project,local`, `--strict-mcp-config`, `ENABLE_CLAUDEAI_MCP_SERVERS=false` ;
  - projets copiés hors du dossier temporaire de Claude (`C:\Users\Utilisateur\banc-t25\`, leçon de T23), chargement du `CLAUDE.md` vérifié à chaque run ;
  - même version de Claude Code dans les trois bras (notée) ;
  - abonnement, comme les bancs T13 bis à T23 : pas de proxy, donc pas la zone grise de T24.
- Limite : dans le kit, `dev-story` est un sous-agent. Le banc le joue en session principale (`--agent dev-story`), comme T21 et T23. Le texte se place dans la consigne de l'agent, comme il le serait si le kit l'adoptait, et non dans un contexte injecté par un hook comme le fait le plugin. Le coût en tokens est le même ; l'effet sur le comportement peut différer un peu.

## Phase 0 : faisabilité (≤ 1,50 $)
1. **Préparer sans payer** :
   - copier la consigne `dev-story` du kit et noter son commit ;
   - écrire `dev_story_p.md` et `dev_story_c.md` depuis les clones épinglés, et vérifier leur SHA-256 contre le tableau ci-dessus ;
   - tirer le plan `scripts/plan_t25.json` (graine notée).
2. **Sonde « ne fais rien »** par bras (environ 0,01 $ chacun). On vérifie que le texte de la skill figure dans le prompt de l'agent, qu'aucun hook tiers n'est chargé, et on mesure l'écart de tokens du premier appel.
3. **Un run complet de P et de C sur s78** (environ 0,30 $ chacun), exclus de l'analyse (rep 0). On vérifie :
   - le rapport final (statut, SHA du commit, tests) ;
   - le commit, le contrôle rapide et les tests cachés ;
   - la répartition de la sortie par type de bloc.
- **Critères d'arrêt de la phase 0** :
  - le texte n'est pas chargé ;
  - un bras skill rend un rapport sans statut ou sans SHA, ou ne commite pas ;
  - le banc ne sait pas jouer les tests cachés ;
  - un run dépasse le plafond de 1 $.

  Un score de tests cachés plus bas sur un seul run n'est pas un critère d'arrêt : c'est du bruit.

## Phase 1 : mesure (≤ 32,50 $)
- **Plan** : 4 stories × 5 répétitions × 3 bras = 60 runs, **deux à la fois** (voir « Exécution en parallèle »). L'ordre des trois bras est tiré au sort pour chaque paire (story, répétition), réserve de T19. Plafond de 2 700 s par run, leçon des runs coupés de T23.
- **Puissance** : deux comparaisons (P contre A, C contre A), donc des IC à 97,5 % (Bonferroni). Avec 20 runs par bras :
  - sur le coût (σ = 0,12), on détecte un écart d'environ −11 % (puissance 80 %) ;
  - sur les tokens de sortie (σ = 0,14), un écart d'environ −13 %.

  Le seuil de coût (−5 %) n'est donc atteint avec l'IC sous 0 que si l'effet réel dépasse environ −11 %. Une baisse de code de 30 % en donnerait environ −10 % : le test tranche pour un effet de cette taille ou plus, pas en dessous.
- **Mesures, par run** :
  - coût (`total_cost_usd`) ;
  - tokens lus et écrits en cache, frais, sortie, dont pensée ;
  - répartition de la sortie en caractères : `Write`/`Edit`, `Bash`, texte, autres ;
  - lignes ajoutées et supprimées, dans le code et dans les tests ;
  - nombre de fonctions de test ajoutées ;
  - tours, pic de contexte, durée ;
  - runs qui ont tourné en même temps, charge du poste (processeur, mémoire libre) ;
  - tests cachés, avec le nom de chaque test en échec ;
  - lint (ruff), déclenchements et échecs du contrôle rapide ;
  - rapport final exploitable : statut et SHA présents ;
  - refus de permission.
- **Analyse des échecs nouveaux** : un test caché qui échoue dans au moins 2 runs d'un bras skill et passe dans au moins 4 runs de A est relu dans le diff. On le classe en « exigence oubliée » (le risque visé), « autre défaut » ou « banc ». Lecture humaine assistée, sans appel payant.
- **Statistiques** : coût et sortie en somme des médianes par story, comme T23. Les IC viennent d'un bootstrap stratifié par story, 10 000 tirages, avec rééchantillonnage des répétitions de chaque bras dans chaque story. Ils ne valent que pour ces 4 stories (réserve de T3).
- **Plafond** : 1 $ par run (`--max-budget-usd`), arrêt à 34 $ cumulés, phase 0 comprise. Vérifié avant chaque lancement, en comptant 1 $ pour chaque run en cours.

## Exécution en parallèle (demandée et validée par Anaël le 2026-12-21)
Objectif : finir la phase 1 en 4 à 5 h au lieu d'environ 7 h.

**Constat** : T23 tournait déjà deux runs à la fois. Le runner `t23.py` lance ses lots par `--max 2`, et ses 48 runs et 3 rejeux ont tenu de 17:21 à 21:21, dont 146 min avec deux runs en même temps (lu dans `T23-contexte-fixe/donnees/runs.jsonl`). Les durées citées ici (s64 : 18 min médianes ; les trois autres stories : 3,3 min) ont donc été mesurées sous cette charge. La « série » de la première version de ce protocole était une erreur d'estimation.

**Montage proposé** :
- **Deux runs à la fois**, pas plus. C'est la limite du tableau `PLAN.md` (« au plus 2 sessions `claude -p` à la fois par test »), et c'est la charge sous laquelle T23 a été mesuré : les durées restent comparables.
- **File triée par durée attendue** : les 5 blocs de s64 (15 runs) partent d'abord, puis les 15 blocs des trois autres stories, mélangés au hasard. Un bloc = une paire (story, répétition), avec ses trois bras dans l'ordre tiré au sort. Les runs longs ne restent donc pas seuls en fin de lot, comme dans la dernière heure de T23. Chaque travailleur prend le run suivant dès qu'il se libère, donc deux runs d'un même bloc peuvent tourner ensemble.
- **Isolement**, comme T23 :
  - une copie du projet par run (`C:\Users\Utilisateur\banc-t25\rejeu\<id>`), avec son propre `.venv` ;
  - un identifiant de session par run ;
  - un seul écrivain pour `donnees/runs.jsonl` (verrou du runner) ;
  - le cache de `uv`, partagé, est protégé par ses propres verrous.
- **Rien dans la consigne de l'agent ne parle de parallélisme.** La consigne `dev-story` fait sauter la suite complète « si le prompt signale un run parallèle » : il ne faut pas changer le comportement mesuré.
- **Équilibre entre bras** : le runner relève, pour chaque run, les runs qui tournent en même temps et, toutes les 30 s, l'usage du processeur et la mémoire libre. Le rapport donne, par bras, la part du temps passée à deux et la durée médiane. Les deux bras d'une comparaison doivent rester à 10 points près sur cette part. Sinon, la durée n'est pas interprétée. Le coût, les tokens et les tests cachés ne dépendent pas de la charge, sauf par les runs coupés.
- **Repli sur un run à la fois**, consigné dans `resultats.md`, si l'un de ces cas se produit :
  - mémoire libre sous 3 Go pendant plus de 5 min ;
  - échec du banc lié à la concurrence (fichier verrouillé, collision de dossier, port pris) ;
  - deux runs coupés à 2 700 s.

  Un run coupé est rejoué, comme en T23.
- **Contrôle en phase 0, sans surcoût** : les deux runs complets de s78 (P et C) sont lancés ensemble. On vérifie qu'aucun fichier n'est partagé entre leurs copies, et que leurs tests cachés et leur contrôle rapide tournent normalement.
- **Pendant le lot** : pas d'autre travail lourd sur le poste (E2E ou suite complète d'un autre projet). Sinon, l'heure est notée.

**Durée estimée de la phase 1** (temps d'agent : 15 × 18 min + 45 × 3,3 min ≈ 7 h, plus environ 1 min de préparation et de tests cachés par run) :

| Exécution | Durée estimée | Remarque |
|---|---|---|
| Un run à la fois | environ 8 h | — |
| **Deux à la fois, s64 en tête** | **environ 4 à 4,5 h** | **proposée** : même charge que T23 |
| Trois à la fois | environ 3 à 3,5 h | dépasse la limite de `PLAN.md` ; trois suites de s64 en même temps chargent le processeur, d'où un risque de runs coupés et des durées non comparables à T23 |

La phase 0 ajoute environ 15 min, et l'analyse se fait après. Le budget ne change pas : le même nombre de runs, au même prix.

## Adaptation avant la phase 0 (2026-12-21, décisions d'Anaël ; le critère ne change pas)
Décisions du protocole fusionné (`tests-pratiques/protocole-fusionne-2026-12-21.md`, journal du 2026-12-21) et ajouts de méthode tirés de caliper. Rien ici ne change le critère ci-dessous ; il s'applique tel quel à chaque bras.

- **Quatrième bras B, benjamin-plus** : `JetBrains/benjamin-plus-skill`, commit `0f7b2df6887d18afb73e60b3a696e765e86eea5b` (2026-08-25), licence MIT. Le texte copié est `injected-instruction.md` tel que son hook `SessionStart` l'injecte (`cat` du fichier) : 3 165 octets, SHA-256 `8d323e74…d531e8`, identique à la somme publiée dans le `SHA256SUMS.txt` du dépôt. Il s'ajoute à la consigne de A comme P et C, avec la même ligne d'en-tête. Trois comparaisons (P, C et B contre A) : IC à **98,3 %** (Bonferroni), baisse de coût détectable d'environ −12 % au lieu de −11 %. 4 stories × 5 répétitions × 4 bras = **80 runs**, **plafond 44 $**. Si plusieurs bras passent le critère, la règle de choix ne change pas ; aucune combinaison n'est testée.
- **Témoin A** : consigne `agents/dev-story.md` du kit au tag `v0.38.0` (commit `781a52e`, sans changement dans `agents/` jusqu'à `master` 543439f), sans l'en-tête YAML. `controle_rapide.py` est lu au même tag : le run du kit 0.39.0 modifie le dépôt pendant le test. Consignes construites par `scripts/construire_consignes.py` (`scripts/consignes.json` : SHA-256 et tailles).
- **Trois runs à la fois** (`lot --max 3`), s64 en tête. Anaël lève pour T25 seulement la limite de `PLAN.md` (« au plus 2 sessions `claude -p` à la fois par test »). Le runner repasse de lui-même à **deux** à la fois, et le consigne, si un run est coupé à 2 700 s, si le processeur reste au-dessus de 90 % pendant 10 min, ou si la mémoire libre passe sous 3 Go plus de 5 min. Il arrête tout lancement si la mémoire non paginée du noyau dépasse 3 Go.
- **Arrêt à heure fixe** : plus de nouveau bloc (story × répétition, ses 4 bras) au-delà de 5 h 15 après le début de la phase 1 (`lot --arret HH:MM`) ; les blocs commencés sont finis. **L'analyse ne garde que les blocs complets.**
- **Run du kit en même temps** : le run autonome du kit 0.39.0 (deux stories à la fois, orchestrateur et sous-agents) tourne sur le même poste pendant T25. Les durées ne sont donc **pas comparables à T23** ; entre bras, l'ordre tiré au sort par bloc répartit la charge. Le coût, les tokens et les tests cachés ne changent pas, sauf par les runs coupés.
- **Contrôle par run que la consigne testée est chargée** : la transcription ne contient pas l'invite système. La sonde de phase 0 vérifie le texte (l'agent recopie la première ligne qui suit l'en-tête T25) et mesure l'écart du premier appel de chaque bras par rapport à A. Ensuite, chaque run est contrôlé par son contexte au premier appel : l'écart avec la médiane de A sur la même story doit valoir l'écart du bras, à 150 tokens près (A : à 150 tokens de sa médiane). Un run hors de cette fourchette est invalide et rejoué.
- **Classement de chaque run** : `ok`, `echec_tache` (pas de commit, ou aucun test caché réussi), `plafond_budget`, `coupe_temps`, `erreur_api`. Les erreurs d'API sont écartées (`donnees/runs_rejetes.jsonl`) et rejouées, deux fois au plus. Les runs coupés (2 700 s) et ceux qui touchent le plafond de 1 $ restent dans l'analyse avec leur coût (estimé d'après les tokens de la transcription quand `total_cost_usd` manque, prix Sonnet 5.5, estimation calibrée sur les runs complets).
- **Indicateurs secondaires au rapport**, hors critère : moyenne géométrique des rapports de coût par story (médianes), coût par réussite (coût total du bras divisé par le nombre de tests cachés réussis, et par le nombre de runs à 100 % de tests cachés), répartition de la sortie par type de bloc, lignes de code et de tests, fonctions de test.
- **Phase 0 complétée** : sonde du premier appel (« Reply with exactly: OK ») des consignes `dev-story`, `second-avis` et `reviewer` du kit v0.38.0, pour chiffrer leur contexte fixe (moins de 0,10 $) ; sondes des quatre bras ; runs complets de P, C et B sur s78 (rep 0, hors analyse), lancés **ensemble**, ce qui contrôle aussi trois runs à la fois. Plafond de la phase 0 porté à 2 $, compris dans les 44 $.
- **Plafond relevé à 47 $** (décision d'Anaël du 2026-12-21 à 08:52, pendant la phase 1) : la projection au coût médian de T23 par story donnait environ 40,5 $, et la réserve de 1 $ par run en cours aurait pu empêcher de lancer les derniers blocs.

## Critère fixé avant les runs
On retient une skill X (P ou C) si toutes ces conditions sont réunies :
- coût X/A ≤ −5 %, borne haute de l'IC 97,5 % sous 0 (même seuil que T23 : l'adoption ne coûte qu'environ 600 mots dans une consigne, et elle se retire aussi facilement) ;
- tokens de sortie X/A ≤ −15 %, borne haute de l'IC sous 0, pour vérifier que le gain vient bien du mécanisme annoncé ;
- réussite aux tests cachés de X au plus 5 points sous A, en moyenne. En plus, aucune story où X perd plus de 10 points, puisque le risque est un oubli d'exigence propre à une story ;
- lint propre au moins aussi souvent que A ;
- rapport final exploitable au moins aussi souvent que A.

Si P et C passent tous les deux, on retient le moins cher. À 5 points de coût près, on retient celui qui perd le moins de réussite. Leur combinaison n'est pas testée : ce serait un autre test.

Sinon :
- sortie en baisse d'au moins 15 % (IC sous 0) et réussite tenue, mais coût non démontré : « S'inspirer ». On relève quel poste de la sortie a baissé, comme piste pour la consigne `dev-story`. Le texte n'est pas adopté ;
- réussite hors critère : « Écarter » pour `dev-story`, en consignant les exigences oubliées relevées ;
- pas d'écart démontré : « Écarter », raison consignée.

**En cas de succès**, une PR à part sur agent-cost-kit ajoute le texte retenu à `dev-story.md`, adapté, avec la mention de licence MIT. Pas d'installation du plugin. Le premier run réel est ensuite mesuré par `/agent-cost-kit:mesurer-couts`, avant et après. Les fiches ponytail et Chisle (`synthese/bilan.json` et `donnees.json`, parité) sont écrites après le verdict, par la skill `veille-liens`, pas dans ce test.

## Coût estimé
- Phase 0 : environ 0,65 $ (deux sondes à 0,01 $, deux runs s78 à environ 0,30 $). Plafond : 1,50 $.
- Phase 1 :
  - 20 runs A à 0,51 $ en moyenne (bras B de T23), soit environ 10,2 $ ;
  - 40 runs P et C entre 0,41 $ (à −20 %) et 0,51 $, soit 16 à 20 $ ;
  - total : 26 à 31 $.
- **Plafond total : 34 $**, en estimation client (`total_cost_usd`). Les runs passent par l'abonnement : ils consomment du quota, rien n'est facturé.
- Durée : environ 4 à 4,5 h pour la phase 1, avec deux runs à la fois (voir « Exécution en parallèle »).

## Garde-fous
- Rien n'est installé : pas de plugin, pas de `npx`, pas de marketplace, pas de skill dans `~/.claude`. Aucun hook ni script des trois dépôts n'est exécuté. Seul le texte des `SKILL.md` est copié dans les consignes du banc, avec la mention de licence.
- Aucun changement de `~/.claude/settings.json`, des `CLAUDE.md` globaux ni du kit pendant le test.
- Seul du code de dépôt public passe par le banc : les clones jetables d'usine-migration-jira-demo. Aucun secret dans l'environnement des runs.
- Les clones des trois dépôts et les rapports SkillSpector restent dans le scratchpad, et sont supprimés à la fin. Seuls les chiffres agrégés et les deux consignes sont versionnés.

## Arbitrages pour Anaël
1. ~~**Valider le test et son budget.**~~ **Validé par Anaël le 2026-12-21 : option a.**
   - Contexte : la sortie pèse 39 % du coût d'une story sur le banc, et c'est surtout du code. Les deux candidats sérieux promettent d'en écrire moins, mais aucun banc publié ne les mesure avec les tests et le lint de l'agent.
   - Options :
     - **a.** 3 bras (témoin, ponytail, Chisle) × 5 répétitions : 60 runs, environ 28 $, plafond 34 $, environ 4 à 4,5 h avec deux runs à la fois (7 h estimées dans la première version). On détecte une baisse de coût d'environ 11 % ;
     - **b.** 3 bras × 4 répétitions : 48 runs, environ 23 $, plafond 27 $. On ne détecte plus qu'une baisse d'environ 12 %, et une baisse de sortie d'environ 15 %, pile au seuil ;
     - **c.** témoin et ponytail seuls, × 6 répétitions : 48 runs, environ 24 $, plafond 27 $. Plus puissant sur ponytail, mais Chisle n'est pas mesuré.
   - **Recommandation : a.** ponytail et Chisle agissent différemment. ponytail limite le code et insiste pour finir tout le changement ; Chisle raccourcit tout, la pensée et les lectures comprises. Le second bras coûte environ 10 $, moins qu'un test séparé avec sa propre phase 0.
2. ~~**Laisser la skill « réponses courtes » de caveman hors des bras.**~~ **Accepté par Anaël le 2026-12-21.**
   - Contexte : elle ne raccourcit que la prose, qui pèse 3,1 % de la sortie sur ce banc.
   - Option : la remettre en quatrième bras, pour 20 runs et environ 9 $ de plus (plafond 43 $).
   - **Recommandation : la laisser hors des bras.** Elle ne peut pas gagner plus d'environ 1 % du coût, et les mesures de tiers lui donnent un coût de session égal ou plus haut. Le verdict de caveman ne bouge pas.
3. ~~**Voie d'adoption en cas de succès.**~~ **Acceptée par Anaël le 2026-12-21.**
   - Ce que le test mesure : le texte de la skill copié dans la consigne `dev-story` du kit, avec la mention de licence MIT. Le plugin n'est pas installé.
   - Conséquences : pas de hook tiers, pas d'injection dans `reviewer` ni `second-avis`, pas de vérification de mise à jour vers npm. En contrepartie, une mise à jour de la skill ne nous arrive pas d'elle-même.
   - **Recommandation : oui**, c'est la seule voie que le test valide.
4. ~~**Faire tourner deux runs à la fois**~~ **Validé par Anaël le 2026-12-21 : option a (deux à la fois, s64 en tête).**
   - Contexte : T23 tournait déjà ainsi, et ses durées ont été mesurées sous cette charge. L'estimation de 7 h supposait à tort une série.
   - Options :
     - **a.** deux à la fois, s64 en tête : environ 4 à 4,5 h. Même charge que T23, et la limite de `PLAN.md` est respectée ;
     - **b.** trois à la fois : environ 3 à 3,5 h. Dépasse la limite de `PLAN.md`, et trois suites de tests de s64 en même temps risquent de faire couper des runs (rejeux, donc du temps et des dollars perdus) et de rendre les durées incomparables à T23.
   - Le budget ne change pas.
   - **Recommandation : a.** Elle tient dans les 4 à 5 h demandées, sans nouveau risque de mesure.
