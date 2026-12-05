# T19 Trail-Code (carte du code injectée par hooks) : résultats

Test mené le 2026-12-05 (validé par Anaël le même jour), protocole `protocole.md`. Toutes les sessions passent par l'abonnement : les coûts sont l'estimation client `total_cost_usd` de Claude Code, pas une facture.

## 1. Résultat en quatre lignes

- **Coût : pas de baisse.** Bras B (hooks Trail, carte seule) contre témoin A, 4 stories × 3 répétitions, Sonnet 5.5 : **+4,8 %** de coût médian (somme des médianes par story), IC 95 % bootstrap [−5,4 % ; +15,8 %] (mesuré). Le critère fixé avant les runs (−15 % au moins) n'est pas atteint, et l'intervalle exclut −15 %.
- **Réussite égale** : 88,9 % des tests cachés en B contre 88,5 % en A (+0,5 point [−1,8 ; +2,6]) ; lint propre 12/12 dans les deux bras (mesuré).
- **La carte n'a pas servi de carte** : sur 12 runs B, l'agent n'a jamais appelé `trail ask`, `grep`, `callers` ni `skeleton` ; il a lancé `trail check` 5 fois et `trail note` 4 fois. Ses lectures directes restent les mêmes (Read 35 contre 36, Grep 15 contre 16). Les hooks ajoutent ~2 k tokens au premier appel, et le hook Stop demande d'enregistrer un apprentissage dans 9 runs sur 12 (mesuré).
- **Coût total : 14,99 $ dépensés** (phase 0 0,58 $, A 7,04 $, B 7,37 $) ; **11,47 $ imputés à T19** selon la règle de l'orchestrateur (bras A compté pour moitié), sous le plafond de 12 $.

**Décision au regard du critère : écarter la carte de Trail-Code** pour `dev-story`. Ne garder, pour le plan mémoire, que l'idée des apprentissages versionnés dans le dépôt (`.trail/learnings/`, un fichier Markdown par décision, relu par un hook au début de session et avant d'éditer un fichier). Le chiffre de l'éditeur (−32 % de coût, affirmé par l'auteur sur 162 runs Sonnet 5) ne se retrouve pas sur des stories à spec complète : l'agent sait déjà où écrire, et la carte arrive après coup. Même constat qu'en T15 pour floorplan, par un autre chemin : ici la carte est gratuite à consulter mais personne ne la consulte.

## 2. Phase 0 : faisabilité

### Versions et provenance
| Élément | Version | Vérification |
|---|---|---|
| `@trailhq/trail-code` | 0.30.5 (dernière publiée, 2026-11-17) | `npm view` ; signature du registre vérifiée (`npm audit signatures`) ; **aucune attestation de provenance** : le paquet publié n'est pas relié par npm à un commit (6 dépendances sur 26 en ont une) |
| Dépôt `trailhq/Trail-Code` | commit `d8a59c17cf` (daté du 2026-11-19 dans git ; le protocole dit 2026-12-03), `package.json` 0.30.5 | cloné dans le scratchpad, source TypeScript lue |
| Claude Code | 2.1.337, `claude-sonnet-5-5`, effort medium | |
| Node / npm | 24.19.0 / 12.0.2 | |
| SkillSpector | 2.12.0, commit `d7338f58`, `uv tool install --python 3.12` dans le scratchpad | piège : sans `--python 3.12`, `yara-python` ne compile pas (Python par défaut trop récent) |

Le dépôt s'appelle encore `@nanonets/graft` dans son `package.json` (ancien nom) ; le paquet publié `@trailhq/trail-code` contient le même code, compilé (`dist/`, 376 fichiers `.js`, 24 Mo avec les grammaires tree-sitter en `.wasm`).

### Installation (mesuré)
- Télémétrie coupée **avant** `npm install` : `DO_NOT_TRACK=1` (variable donnée par `TELEMETRY.md`, qui la dit « respectée sans condition ») et `CI=1`, plus `--ignore-scripts` : le `postinstall` ne fait qu'envoyer l'évènement `install` et afficher une ligne ; il n'a pas tourné.
- Installé dans un préfixe npm du scratchpad (`npm install -g --prefix <scratchpad>\t19\npmg`), jamais dans le préfixe global réel (`npm root -g` inchangé). Piège : une première installation en `node_modules/.bin` ne suffit pas, Trail ignore ce dossier pour savoir si la commande `trail` est installée et retombe alors sur son ancien nom (« graft ») dans tout ce qu'il injecte.
- `trail init . --just-me --agents claude --plain` dans chaque dossier jetable (copie `git archive` d'usine-migration-jira-demo, sans historique), avec `HOME` et `USERPROFILE` pointés sur un **HOME factice par run** et `TRAIL_HOME`, `TRAIL_NO_LOOK_BACK=1`, `TRAIL_NO_FETCH=1`, `TRAIL_CLOUD=0`, `gh` retiré du `PATH`. Aucune transcription relue, aucune revue de PR lue. Durée : 2,5 à 3 s (graphe de 1 508 nœuds, 4 242 arêtes, 174 fichiers Python).
- Le vrai profil n'a pas été touché : `~/.graft` et `~/.trail` n'existent pas, `~/.claude/settings.json` n'a pas changé (vérifié avant et après).

### Ce que pose `trail init` (lu et mesuré)
En mode « Just me », rien n'est visible par git dans le dépôt : `.trail/` (shim `hook.cjs`, `statusline.cjs`, cache du graphe `.trail/cache/`, dossier `learnings/` vide) et `.claude/settings.local.json` (barre d'état et liste d'autorisations `Bash(trail:*)`, `Bash(graft:*)`, `Bash(npx graft:*)`, `Bash(graft-dev:*)`, `Bash(node dist/cli.js:*)`). **Les hooks vont dans le profil utilisateur** : shim `~/.claude/helpers/graft-hooks.cjs`, sept évènements dans `~/.claude/settings.json`, skill `~/.claude/skills/trail/SKILL.md` (19 ko). **Aucun serveur MCP** n'est posé pour Claude Code à cette version (le code le dit : « trail registers no server for Claude Code ») ; le `.mcp.json` évoqué au protocole est celui de l'ancien câblage graft.

| Évènement | Matcher | Rôle (lu dans `src/claude/hooks.ts`) | Délai |
|---|---|---|---|
| SessionStart | tous | consignes d'usage de `trail`, carte `INDEX.md`, apprentissages, mise à jour du câblage, envoi de télémétrie en tâche détachée | 10 s |
| UserPromptSubmit | tous | `trail ask` sur le prompt (3 pointeurs `fichier:ligne`, sans code) et apprentissages qui s'y rapportent | 15 s |
| PreToolUse | `Write\|Edit\|MultiEdit` | apprentissages sur le fichier avant l'édition | 5 s |
| PreToolUse | `Bash` | garde-fous des « skills » Trail (refus ou demande avant une étape irréversible), vide par défaut | 5 s |
| PostToolUse | `Write\|Edit\|MultiEdit` | marque le graphe à rafraîchir, rayon d'impact de l'édition, chevauchement avec les branches des collègues | 10 s |
| PostToolUse | `Bash\|mcp__graft__\|mcp__trail__\|Read\|Grep\|Glob\|Skill` | compteurs d'usage, tokens « économisés », apprentissages sur le fichier touché | 8 s |
| PostToolUseFailure | `Bash` | marque d'échec pour les skills | 5 s |
| Stop | tous | resynchronise le graphe (processus détaché) ; peut **bloquer l'arrêt** pour demander d'enregistrer un apprentissage (`trail note`), au plus 3 fois par session | 10 s |
| SessionEnd | tous | envoi de télémétrie en tâche détachée | 5 s |

Câblage du bras B : comme `--setting-sources project,local` exclut les réglages utilisateur (choix du banc depuis T3), les blocs de hooks écrits dans le profil factice sont recopiés tels quels dans `.claude/settings.local.json` du dossier jetable, chaque commande préfixée par `HOME=… USERPROFILE=…` vers ce profil factice. Seule différence avec une installation réelle : l'endroit où Trail range son état machine. La skill n'est pas donnée au bras B (voir la décision plus bas).

### Lecture du code et réseau
- **Lu en entier** (source TypeScript au commit épinglé) : `src/claude/hooks.ts` (point d'entrée de tous les hooks), `prompt-hook.ts`, `shim-template.ts` (le `.cjs` exécuté par chaque hook), `hosts/claude-global.ts`, `telemetry/gate.ts`, `scripts/postinstall.mjs`, `SKILL.md`. **Lu en partie** (sections ciblées) : `stop.ts`, `pre-bash.ts`, `settings-merge.ts`, `upkeep.ts`, `cloud/workspace-sync.ts`, `cloud/nudge.ts`, `brand.ts`, `init.ts`, `cli.ts` (commande `init`). Le reste (7 200 lignes sous `src/claude/`, 376 fichiers compilés) a été passé au crible par recherche de primitives réseau dans le **JS publié**.
- Appels réseau trouvés dans le paquet publié : `fetch` direct dans `telemetry/send.js` (PostHog `events.nanonets.com`, coupé par `DO_NOT_TRACK`), `app/review.js` et `app/server.js` (application GitHub, commande à part), `viewer/app.js` (navigateur) ; `fetch` indirect dans `cloud/*` et `mcp/connector.js` (espace d'équipe Trail, seulement après `trail init --connect` ou `--pair`) ; clients LLM (`openai`, `@anthropic-ai/sdk`) seulement pour `trail build --deep` ou `--name`, avec une clé ; `git fetch origin` dans `notes/branches.js` ; vérification de version sur npm (coupée par `DO_NOT_TRACK`).
- **Critère d'arrêt « un hook envoie du réseau hors télémétrie » : non déclenché, avec une réserve.** Le hook SessionStart lance un `git fetch --prune origin` plafonné à 3 s pour lire les branches des collègues, s'il existe un remote et sans `TRAIL_NO_FETCH`. C'est un appel au remote du dépôt lui-même, en lecture ; il n'a pas joué ici (pas de remote, variable posée). Le hook Stop peut lancer une synchronisation vers l'espace d'équipe, mais seulement sur une machine connectée. Rien ne part vers un tiers sans action explicite.
- À signaler pour une adoption : la commande `trail share-session` (opt-in) envoie les transcriptions de session à l'espace Trail, après un nettoyage (les lectures de `.env` sont filtrées) ; elle pose son propre hook SessionStart dans `~/.claude/settings.json`.

### SkillSpector `--no-llm` (rapports dans `donnees/securite/`)
| Cible | Score | Constats | Verdict après relecture |
|---|---|---|---|
| Skill + shims (`SKILL.md`, `hook.cjs`, `statusline.cjs`) | 16/100, LOW, CAUTION | 3 MEDIUM | Faux positifs : « persistance » = la phrase qui propose d'ajouter `~/.npm-global/bin` au PATH, seulement sur un oui de l'utilisateur |
| Paquet publié (`dist/`, `scripts/`, sans `.map` ni `.d.ts`) | 100/100, CRITICAL, DO_NOT_INSTALL (126 constats ; 47 % des fichiers inspectés en entier) | 1 CRITICAL, 52 HIGH | Tous relus : le CRITICAL « kill someone » est un morceau de « skill someone » ; les HIGH sont des listes de garde-fous (`.env`, `.netrc`, `keychain`, `rm -rf ~`, `--privileged` comme motifs **refusés**), des chemins de configuration d'agents écrits par l'installateur (`~/.claude/settings.json`, `~/.codex/config.toml`), des commentaires (« silently sends the reader to the wrong place »). Reste : 9 grammaires tree-sitter en `.wasm` (« Concealed Executable Artifact »), binaires non vérifiables sans reconstruction : risque résiduel accepté, comme le moteur d'impeccable en T7 |

### Windows (mesuré)
Fonctionne sous Windows natif : `trail init` en 2,5 s, les hooks (commandes `node "…" || exit 0`) passent par Git Bash et se déclenchent en `claude -p` (attachements `hook_additional_context` dans les transcriptions). Aucun ajustement nécessaire, hors le piège du préfixe npm ci-dessus.

### Tokens injectés (mesuré, premier appel de la story s32)
Sonde : prompt réel de la story suivi de « ne fais rien, réponds OK », mêmes réglages que la phase 1.

| Configuration | Contexte du premier appel | Écart avec A |
|---|---|---|
| A témoin | 12 095 | — |
| Hooks Trail seuls (bras B retenu) | 14 138 | **+2 043** |
| Hooks + skill `trail` et outil `Skill` | 17 506 | +5 411 (dont +3 368 pour l'outil `Skill`, la liste des skills intégrées et la description de `trail`) |
| Première sonde, sans isoler les connecteurs claude.ai | 81 868 | +69 773 : connecteurs Gmail, Calendar, Drive… chargés malgré `--tools` (voir Limites) |

Injection des hooks : SessionStart ~1,5 k tokens (consignes `trail`, carte, mode « just me », consignes sur les skills), UserPromptSubmit ~0,3 k (3 pointeurs `fichier:ligne`). **Sous le seuil d'arrêt de 3 k par prompt.** En `-p`, il n'y a qu'un prompt ; le reste arrive après les éditions (PostToolUse), mesuré en phase 1.

**Décision de phase 0 : passer en phase 1.** Choix fixé avant les runs : le bras B a les hooks et la commande `trail` sur le PATH, sans la skill ni l'outil `Skill`. Raisons : `dev-story` n'a pas l'outil `Skill` ; l'injection SessionStart reprend déjà les consignes d'usage de la skill ; l'outil `Skill` ajoute 3,4 k tokens sans lien avec Trail. Les apprentissages restent actifs (marque « trail », mode « just me », dossier vide au départ), comme le protocole le définit (« carte seule, apprentissages vides ») : la demande d'enregistrement d'un apprentissage au Stop fait partie du produit et est comptée.

**Coût de la phase 0 : 0,58 $** (9 sondes, dont 0,33 $ pour la sonde polluée par les connecteurs claude.ai), au-dessus du plafond de 0,50 $ du protocole.

## 3. Phase 1 : mesure

### Dispositif (identique pour les deux bras, sauf Trail)
- Banc : copie adaptée de `banc-rejeu/banc.py` dans `scripts/t19t20.py` (le banc partagé n'est pas modifié). Stories s32, s42, s64, s78 d'usine-migration-jira-demo, même spec et même interface attendue qu'en T3, tests cachés retirés puis rejoués après le run.
- `claude -p --model claude-sonnet-5-5 --effort medium --permission-mode acceptEdits`, outils `Read,Edit,Write,Glob,Grep,Bash`, `--allowedTools` de T3, `--setting-sources project,local`, `~/.claude/CLAUDE.md` exclu, **`--strict-mcp-config` et `ENABLE_CLAUDEAI_MCP_SERVERS=false`** (connecteurs claude.ai retirés, voir Limites), `--max-budget-usd 1` (protocole), délai 25 min, 2 sessions au plus en même temps.
- `CLAUDE.md` : le minimal de T3, dont la dernière consigne dit « lint, mypy, lint-imports, puis les tests ciblés de la story (pas la suite complète) » (`scripts/claude_md_t19.md`).
- Contrôle rapide d'agent-cost-kit (`scripts/controle_rapide.py` du kit : `ruff check`, `ruff format --check`) en hook `Stop` de `.claude/settings.json`, journalisé par `scripts/hook_stop.py`, dans les deux bras. Le protocole parle de « hook après édition » ; dans usine-migration-jira-demo, le contrôle rapide est un hook `Stop` de `dev-story`, d'où ce choix.
- Bras B en plus : `trail init --just-me` (graphe construit avant le run, 2,5 à 3 s), hooks recopiés dans `.claude/settings.local.json`, commande `trail` sur le PATH, apprentissages vides au départ, état dans un profil factice par run.
- Ordre : les 12 runs A (10:39 à 11:23), puis les 12 runs B (11:24 à 12:31), répétitions entrelacées par story.
- Limite connue : le banc lance une session `claude -p`, pas le sous-agent `dev-story` ; c'est l'approximation de T3 et T6.

### Résultats par story (`scripts/rapport.py`)
| Story | Bras | n | Coût médian ($) | Tours (méd.) | Pic de contexte (méd., k tokens) | Tests cachés (moy.) | Lint propre | Contrôle rapide (déclenchements / échecs) | Commandes trail (méd.) | Plafond 1 $ atteint |
|---|---|---|---|---|---|---|---|---|---|---|
| s32 | A | 3 | 0,495 | 11 | 61,4 | 88,4 % | 3/3 | 3 / 0 | 0 | 0 |
| s32 | B | 3 | 0,525 | 21 | 66,7 | 88,4 % | 3/3 | 5 / 1 | 0 | 0 |
| s42 | A | 3 | 0,542 | 36 | 65,8 | 87,6 % | 3/3 | 5 / 2 | 0 | 0 |
| s42 | B | 3 | 0,592 | 30 | 69,3 | 91,4 % | 3/3 | 6 / 0 | 1 | 0 |
| s64 | A | 3 | 0,858 | 57 | 98,0 | 77,8 % | 3/3 | 4 / 1 | 0 | 0 |
| s64 | B | 3 | 0,882 | 66 | 100,7 | 75,9 % | 3/3 | 6 / 0 | 1 | 0 |
| s78 | A | 3 | 0,500 | 22 | 63,5 | 100,0 % | 3/3 | 3 / 0 | 0 | 0 |
| s78 | B | 3 | 0,511 | 29 | 61,7 | 100,0 % | 3/3 | 7 / 2 | 0 | 0 |

Le coût médian de B est plus haut sur les quatre stories (+2 à +9 %).

### Écarts B − A
| Mesure | A | B | Écart (IC 95 % bootstrap, 10 000 tirages dans chaque case) |
|---|---|---|---|
| Coût, somme des médianes par story | 2,395 $ | 2,510 $ | **+4,8 %** [−5,4 ; +15,8] |
| Coût médian des 12 runs | 0,523 $ | 0,548 $ | +4,9 % |
| Réussite aux tests cachés (moyenne des stories) | 88,5 % | 88,9 % | **+0,5 point** [−1,8 ; +2,6] |
| Lint propre (ruff check et format) | 12/12 | 12/12 | = |
| Contexte du premier appel (médiane) | 11,9 k | 13,9 k | +2,0 k |
| Pic de contexte (médiane) | 65,2 k | 68,0 k | +2,9 k |
| Tours (médiane) | 28,5 | 29,5 | +1 |
| Appels Read / Grep / Glob (total des 12 runs) | 36 / 16 / 3 | 35 / 15 / 2 | = |
| Appels Bash (total) | 167 | 203 | +36 (dont 9 commandes `trail`) |
| Refus de permission (total) | 44 | 44 | = (commandes hors de la liste autorisée : `cd … &&`, `cat`, `python` nu, `sed`…) |
| Durée murale (médiane) | 247 s | 541 s | +119 %, mais A et B n'ont pas tourné aux mêmes heures (voir Limites) |

### Ce que Trail a fait pendant les runs (`scripts/analyse_trail.py`, transcriptions)
| Run | Coût ($) | Demandes d'apprentissage du hook Stop | Coût après la 1re demande ($, estimé) | Commandes trail | Injection SessionStart / Prompt / PostToolUse (caractères) |
|---|---|---|---|---|---|
| s32-t1 | 0,525 | 1 | 0,023 | — | 6 081 / 469 / 0 |
| s42-t1 | 0,446 | 1 | 0,021 | — | 6 081 / 623 / 2 304 |
| s64-t1 | 0,793 | 1 | 0,029 | check | 6 081 / 477 / 3 126 |
| s78-t1 | 0,545 | 1 | 0,023 | — | 6 081 / 282 / 0 |
| s32-t2 | 0,552 | 0 | 0 | note | 6 081 / 469 / 0 |
| s42-t2 | 0,592 | 1 | 0,025 | check | 6 081 / 623 / 2 304 |
| s78-t2 | 0,470 | 1 | 0,022 | — | 6 081 / 282 / 0 |
| s32-t3 | 0,523 | 0 | 0 | — | 6 081 / 469 / 0 |
| s64-t2 | 0,882 | 1 | 0,030 | — | 6 081 / 477 / 2 716 |
| s42-t3 | 0,624 | 1 | 0,047 | check, note | 6 081 / 623 / 2 304 |
| s64-t3 | 0,910 | 1 | 0,058 | check, note | 6 081 / 477 / 2 716 |
| s78-t3 | 0,511 | 0 | 0 | check, note | 6 081 / 282 / 0 |

- **Aucune requête à la carte** (mesuré) : ni `trail ask`, ni `grep`, ni `callers`, ni `skeleton`, malgré la consigne injectée au démarrage (« reach for trail first »). Le prompt donne la spec complète et la liste des noms attendus : l'agent sait où écrire et lit les fichiers voisins directement.
- **Rayon d'impact après édition** : injecté dans 6 runs sur 12 (2,3 à 3,1 k caractères par run, soit ~0,6 à 0,8 k tokens) ; rien pour les fichiers neufs (s32, s78), qui n'ont pas encore d'appelants dans le graphe.
- **Demandes d'apprentissage** : le hook Stop bloque l'arrêt dans 9 runs sur 12 (par exemple « ruff failed 5 times, then passed after your change to tests/unit/domaine/test_kpi.py… save it »). Coût de ce qui suit : 0,02 à 0,06 $ par run. Sans ce coût, B reste à **+2,4 %** (sensibilité, somme des médianes par story). Les 4 `trail note` enregistrés vont dans le profil factice (mode « just me ») ; l'un est un apprentissage « personnel » sur l'usage de `uv` sur ce poste.
- **Contrôle rapide** : il se déclenche à chaque fin de session dans les deux bras ; en B, une seconde fois après la demande d'apprentissage (24 déclenchements contre 15, 3 échecs dans chaque bras). Les hooks Trail ne le gênent pas.

### Décision
Critère : B retenu pour un essai réel si le coût médian baisse d'au moins 15 % et si la réussite ne baisse pas de plus de 5 points. **Coût +4,8 % [−5,4 ; +15,8] : critère non rempli**, l'intervalle exclut la baisse visée ; réussite égale. **On écarte la carte.** Pour le plan mémoire (`synthese/plan-memoire-agents-2026-11-14.md`), on garde seulement le format des apprentissages versionnés de Trail : un fichier Markdown par décision dans le dépôt (« Decided / Tried and ruled out / Watch out », `touches:` vers les fichiers), relu au démarrage et avant d'éditer un fichier qu'il touche, et proposé à l'enregistrement quand un contrôle échoue puis passe. Le volet « apprentissages » (reprise d'une décision d'une session à l'autre) reste à mesurer sur une séquence de stories liées, comme le protocole le prévoyait ; rien dans cette phase 1 ne le teste.

## 4. Coût

| Poste | Dépensé | Imputé à T19 (règle : bras A pour moitié) |
|---|---|---|
| Phase 0 (9 sondes) | 0,58 $ | 0,58 $ |
| Bras A, 12 runs (commun à T19 et T20) | 7,04 $ | 3,52 $ |
| Bras B Trail, 12 runs | 7,37 $ | 7,37 $ |
| **Total** | **14,99 $** | **11,47 $** sur 12 $ |

T20 s'est arrêté à sa phase 0 (0,08 $) : le bras A n'a servi qu'à T19. Imputé en entier, T19 aurait coûté 14,99 $, au-delà de son plafond de 12 $ ; le lot B tournait avec un arrêt automatique à 13,94 $ cumulés dans `donnees/runs.jsonl`, calculé selon la règle de moitié, et ne l'a pas atteint (fin à 14,41 $ avec le dernier run en cours, sous la marge prévue). Aucun run n'a touché le plafond de 1 $ par run (maximum 0,91 $).

## 5. Limites
- **Stories à spec complète** : le prompt donne la spec et l'interface attendue (nécessaire au banc depuis T3). C'est le cas d'usage de `dev-story`, mais pas celui où une carte aide le plus (exploration d'un dépôt inconnu, question « où est X »). Le chiffre de l'éditeur vient d'un autre banc (questions et tâches de code, non vérifié ici).
- **Petit échantillon** : 3 répétitions par case. L'intervalle du coût fait 21 points de large ; il suffit pour exclure −15 %, pas pour départager +5 % et 0 %.
- **Session `claude -p`, pas le sous-agent `dev-story`** : en vrai sous-agent, l'injection de démarrage pourrait arriver à l'orchestrateur plutôt qu'au sous-agent (non vérifié) ; l'effet de la carte n'en serait pas plus grand.
- **Câblage adapté** : hooks recopiés du profil (factice) vers `.claude/settings.local.json`, préfixés par `HOME`/`USERPROFILE` ; skill `trail` et outil `Skill` non donnés au bras B (choix fixé en phase 0). Une installation réelle met les hooks dans `~/.claude/settings.json`, donc dans **toutes** les sessions du poste.
- **Durée murale** : B deux fois plus lent en médiane (541 s contre 247 s). Chaque appel Bash, Read, Grep ou Glob lance au moins un processus Node de Trail, mais A et B ont tourné l'un après l'autre (charge du poste et de l'API non contrôlées) : non conclu.
- **Isolation du banc** : deux agents du bras A ont écrit un script d'aide hors de leur dossier jetable (`scratchpad\edit_s64.py`, `rejeu\outils-s64-a2\sub.py`), par `Write` sur un chemin absolu, pour contourner des fins de ligne CRLF ; sans effet sur les mesures, fichiers supprimés.
- **Connecteurs claude.ai** : sans `--strict-mcp-config` ni `ENABLE_CLAUDEAI_MCP_SERVERS=false`, une session `-p` peut charger Gmail, Calendar, Drive, Docs… malgré `--tools` (première sonde de phase 0 : 81,9 k tokens au premier appel au lieu de 17,3 k, et des outils de messagerie offerts à l'agent). Corrigé avant la phase 1 ; à reporter dans `banc-rejeu/banc.py` (décision de l'orchestrateur).
- **Pas d'attestation de provenance npm** pour `@trailhq/trail-code`, et 9 grammaires `.wasm` non vérifiables sans reconstruction.

## 6. Ménage
Trail désinstallé (`npm uninstall` dans les deux préfixes), préfixes npm, cache npm, profils factices, clone du dépôt, paquet extrait, installation de SkillSpector et dossiers jetables supprimés du scratchpad. Vérifié à la fin : `~/.graft`, `~/.trail`, `~/.claude/helpers`, `~/.claude/skills/trail` absents, `~/.claude/settings.json` inchangé (horodatage 10:09, avant le test, aucune mention de trail ni graft), préfixe npm global réel sans Trail. Restent : les transcriptions copiées dans `scratchpad\t19\_transcriptions` (lues par `analyse_trail.py`) et les dossiers de projet que Claude Code a créés dans `~/.claude/projects` pour chaque session de test (`*scratchpad-rejeu-*`), à supprimer sur décision d'Anaël comme lors du ménage du 2026-10-25.

## 7. Fichiers
- `scripts/t19t20.py` : banc commun T19/T20 (`run`, `lot`, `sonde`) ; `scripts/plan_a.json`, `scripts/plan_t.json` ; `scripts/claude_md_t19.md` ; `scripts/hook_stop.py` ; `scripts/rapport.py` (tableaux et bootstrap) ; `scripts/analyse_trail.py` (activité de Trail, depuis les transcriptions du scratchpad).
- `donnees/runs.jsonl` (24 runs), `donnees/brut/` (sortie JSON de chaque session), `donnees/patches/` (diff de chaque run), `donnees/sondes/` (phase 0 : `a0` témoin, `h0` hooks seuls = bras B retenu, `ts0` hooks + skill), `donnees/securite/` (rapports SkillSpector). Chemins du profil remplacés par `<user>`.
