# T15 : floorplan (carte du code) contre `lookup`

Proposé dans `synthese/complement-2026-11-03.md`, validé par Anaël le 2026-11-03. Budget : 6 $. Dépense : **4,73 $** (construction 1,74 $, runs et témoins 3,00 $).

**État : en attente de la note de fidélité d'Anaël** (`notation.md`). Les volets coût et exactitude sont conclus ci-dessous ; la fidélité de la carte ne l'est pas.

## Sécurité et installation

| Élément | Version épinglée | Ce qui a été lu | SkillSpector 2.12.0 `--no-llm` | Verdict après lecture |
|---|---|---|---|---|
| floorplan | v0.6.3, commit `70be3f40f9c2e061290b76027f180d9ff892edd6` (tag `floorplan--v0.6.3`) | `plugin.json`, `package.json` (aucune dépendance), `SKILL.md` en entier ; dans les 423 Ko de scripts, tous les passages qui lancent un processus, ouvrent le réseau, écrivent un fichier ou lisent l'environnement | score 100, CRITICAL, `DO_NOT_INSTALL` ; 54 constats, dont 26 HIGH (`securite/floorplan-0.6.3.json`) | **faux positifs** : les HIGH relus sont les regex de détection de secrets de `health.mjs`, un texte du glossaire, le retrait des commentaires JSON et des fichiers de test. Même comportement qu'en T7. |

Ce que fait le code, d'après la lecture :
- **scan, describe, build, status, refresh** : `fs` et `git` seulement (`execFileSync` avec une liste d'arguments, sans shell). Ni réseau, ni hook, ni serveur MCP. `health.mjs` lit les fichiers de configuration, `.env` compris, pour signaler des secrets ; il ne garde qu'un indice masqué.
- **open.mjs et serve.mjs** (non lancés pendant le test) : serveur HTTP sur `127.0.0.1`, protégé par un jeton aléatoire et une vérification d'origine. Une question posée depuis la carte lance `claude -p --tools Read,Grep,Glob,Bash`, Bash étant limité à `node floorplan/query.mjs`. La seule sortie réseau est le POST vers la liste d'attente « Floorplan Cloud », quand l'utilisateur saisit son email ; `FLOORPLAN_NO_PROMPTS=1` coupe la proposition. **À savoir** : `serve.mjs` écrit `~/.floorplan/settings.json`, hors du projet.
- **Installation** : rien n'a été installé, ni en scope utilisateur ni en scope projet. Le plugin était chargé pour la seule session de construction, par `--plugin-dir` sur le clone épinglé. Le travail a été fait dans un clone jetable du main local de wavestack (`e9baeeb0`), sans toucher au dépôt de travail d'Anaël.

## Construction de la carte

Une session `claude -p` Opus 5.5, effort medium, avec `/floorplan:floorplan .` et la consigne de ne pas ouvrir de serveur ni d'écrire `CLAUDE.local.md`.

| Mesure | Valeur |
|---|---|
| Coût (`mesurer-couts`) | **1,74 $** (1,69 $ selon le CLI), sous le seuil de 2 $ |
| Répartition | session Opus 1,04 $ (25 appels, pic de contexte 75 k) ; 3 sous-agents Sonnet de description 0,67 $ ; 1 sous-agent Haiku (tests) 0,03 $ |
| Durée | 24 min |
| Carte | 337 fichiers, 113 routes et 29 modules, tous décrits ; 1 812 liens (1 692 imports, 119 HTTP, 1 lien de données) ; 2 parcours, visite de 6 étapes |

Constat mécanique, sans jugement de fidélité : 11 routes sur 113 gardent un préfixe non résolu (`/{PREFIX}/draft` pour `f"{PREFIX}/draft"`, avec `PREFIX = "/api/agent_eval"`). `query.mjs find "/api/agent_eval/runs"` ne trouve donc pas ces routes par leur chemin réel.

## Questions : `query.mjs` contre `lookup`

Protocole de T14, réutilisé tel quel (`../T14-repli-lookup/scripts/t14.py`) :
- 10 nouvelles questions sur wavestack, à réponse vérifiée avant les runs (`scripts/questions.py`). Les questions de T14 portent sur usine et ne se transposent pas. Il y a 3 questions de config, 3 sur des liens front → back (le point fort annoncé de floorplan) et 4 « où est défini » ou « qui appelle ».
- 2 répétitions, session Opus 5.5 medium, contexte fixe réduit, 5 tours de suivi.
- **L** : délégation à `lookup` (Haiku). **F** : la session interroge la carte (`node floorplan/query.mjs find|show|path`), puis ne lit le code que si la carte ne suffit pas, sans sous-agent.
- Témoins : les 2 premiers ont tourné cache froid (0,11 et 0,06 $, contre 0,013 $ en T14) et sont écartés. 2 témoins relancés cache chaud (0,0137 $) servent au coût marginal. Le coût total des sessions, qui ne dépend pas des témoins, donne la même conclusion.

| Mesure | L `lookup` Haiku | F `query.mjs` par Opus | F − L |
|---|---|---|---|
| Réponses exactes | 20/20 | 20/20 | égalité |
| Coût total d'une session de 6 tours | 0,0559 $ | 0,0841 $ | **+50 % [+34 ; +68]** |
| **Coût marginal d'une question** | **0,0422 $** | **0,0704 $** | **+67 % [+44 ; +91]** |
| Marginal recalculé à 51,7 k de contexte fixe (session réelle) | 0,051 à 0,058 $ | 0,099 $ | +72 à +92 % |
| Appels d'API de la boucle principale | 7,0 | 9,45 | +2,45 |
| Pic de contexte principal | 12,5 k | 14,8 k | +2,4 k |

F coûte plus cher sur **chacune** des 10 questions. Dans les 20 runs F, la session a bien interrogé la carte (36 appels à `query.mjs`), puis elle l'a toujours complétée par le code (27 Grep, 10 Read). La carte donne le fichier et le nom, pas la ligne ni la valeur d'une configuration. Or une réponse de lookup doit citer `chemin:ligne`. La carte devient alors une étape de plus avant la recherche habituelle, et chaque étape relit le contexte d'Opus.

## Critères (fixés avant les runs)

| Critère | Résultat | Verdict |
|---|---|---|
| ≥ 9/10 réponses exactes | 20/20 (10/10 à chaque répétition) | rempli |
| Construction < 2 $ | 1,74 $ | rempli, de peu |
| Coût par question inférieur à `lookup` | +67 % [+44 ; +91] | **non rempli** |
| Fidélité : 10 liens vérifiés à la main | `notation.md` | **en attente d'Anaël** |

**Décision partielle** : `query.mjs` ne remplace pas `lookup` pour les recherches de la session principale. Il coûte plus cher pour la même exactitude, même avant le recalcul au contexte réel, qui aggrave l'écart. La note de fidélité d'Anaël reste nécessaire pour l'autre usage envisagé : la carte comme support pédagogique (wavestack, wavedevsecops, vue « Recent work »).

### Limites
- La consigne demandait des références `chemin:ligne`, comme le fait `lookup`. Une question qui n'exige que le fichier et le rôle d'une pièce (« qu'est-ce qui parle à quoi ») profiterait plus à la carte. Elle n'est pas dans l'échantillon.
- Un seul dépôt et 10 questions, avec une exactitude parfaite partout : l'exactitude ne départage pas les bras.
- Ni les questions posées depuis l'interface de la carte (Ask bar, `claude -p` lancé par `serve.mjs`), ni les mises à jour par `refresh.mjs` n'ont été mesurées.

## Fichiers
- `securite/floorplan-0.6.3.json` : rapport SkillSpector.
- `scripts/questions.py`, `scripts/t15.py` (préparation, construction, runs), `scripts/tirer_liens.py` (tirage des liens à noter, graine 15) ; l'analyse réutilise `../T14-repli-lookup/scripts/analyser.py --ref L --test F --temoin-reps 2`.
- `donnees/construction.json`, `donnees/mesures-construction/` (coût de la construction) ; `donnees/runs.jsonl`, `donnees/brut/`, `donnees/mesures-couts/`, `donnees/analyse.json`, `donnees/runs-mesures.json` ; `donnees/liens-tires.json`.
- `notation.md` : les 10 liens à noter. La carte elle-même (`graph.json`, `index.html`, 3,5 Mo) n'est pas versionnée ; elle reste dans le clone local jusqu'au ménage.
