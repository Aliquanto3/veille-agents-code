# T23 CLAUDE.md globaux retirés des sous-agents : protocole

Proposé le 2026-12-20, **à valider par Anaël** (budget ≤ 32 $). Origine : inventaire du 2026-12-20 des méthodes d'économie non intégrées. Combinées, elles donnent environ −7 % en estimation, sans aucune mesure significative. Seul gisement jamais mesuré : le contexte fixe que les `CLAUDE.md` globaux ajoutent à chaque sous-agent. Les bancs T3, T19 et T21 les excluaient (`--setting-sources project,local`, copie du projet hors de la racine GitHub).

## Question
Retirer les `CLAUDE.md` globaux du contexte des agents du kit (champ de frontmatter `omitClaudeMd: true`, Claude Code 2.1.271 ou plus) baisse-t-il le coût de `dev-story` sans perte de qualité ?

## Faits établis avant le test
- Un sous-agent non fork reçoit toute la hiérarchie `CLAUDE.md` de la session principale, donc `~/.claude/CLAUDE.md` et les `CLAUDE.md` des dossiers parents. Seuls Explore, Plan et web-fetch les ignorent (https://code.claude.com/docs/en/sub-agents.md, « What loads at startup »).
- `omitClaudeMd: true` retire les `CLAUDE.md` utilisateur, projet et local. Le champ est ignoré quand l'agent tourne comme session principale via `--agent` (même page).
- Taille au 2026-12-20 : `~/.claude/CLAUDE.md` 13 359 octets et `<racine GitHub>/CLAUDE.md` 5 157 octets, soit environ 8,7 k tokens à 2,13 caractères par token (`agent-cost-kit/bancs/README.md`).
- Prix (page de prix Anthropic, vérifiée le 2026-12-20) : lecture du cache 0,10 $/Mtok sur Sonnet 5.5 et 0,20 $ sur Opus 5.5 ; écriture 5 min 2,50 $ et 5 $.
- Estimation mécanique, non mesurée : 8,7 k tokens × ~30 tours × 0,10 $/Mtok, plus une écriture, soit environ 0,05 $ par session dev-story de 0,53 $ (T21), donc −9 % environ. Plus fort sur `reviewer`, qui tourne sur Opus.

## Ce qui est mesuré, et ce qui ne l'est pas
- Mesuré : `dev-story` seul, sur le banc de rejeu de T19 et T21.
- Non mesuré : `reviewer`, `second-avis`, `lookup`. Leur gain sera relevé au premier run réel après adoption (`/agent-cost-kit:mesurer-couts`, avant et après).
- Risque à observer : la consigne globale porte aussi des règles utiles à un sous-agent (`uv run python`, sorties de tests courtes). B doit montrer s'il les perd.

## Bras (banc `tests-pratiques/banc-rejeu/`, runner adapté de `T21-unhobbling/scripts/t21.py`)
`--agent dev-story` ignorant `omitClaudeMd`, le retrait est simulé par le contenu du `CLAUDE.md` du projet joué. Le coût en tokens est le même : `CLAUDE.md` entre dans le même premier message dans les deux cas.
- **A, situation actuelle** : `CLAUDE.md` du projet = `<racine GitHub>/CLAUDE.md` + `~/.claude/CLAUDE.md` + `claude_md_t19.md`, dans l'ordre de chargement de Claude Code. Consigne `dev-story` de la v0.31.1. Les deux fichiers globaux sont copiés depuis `claude-config` en phase 0 (commit noté) et ne sont pas versionnés ici (`donnees/.gitignore`).
- **B, globaux retirés** : `CLAUDE.md` du projet = `claude_md_t19.md` seul. Consigne v0.31.1 avec une ligne de plus, celle qu'aurait le kit : « Lis le `CLAUDE.md` (ou `AGENTS.md`) à la racine du worktree pour les commandes du projet ».
- Communs : Sonnet 5.5, effort medium, mêmes 4 stories que T19 et T21 (s32, s42, s64, s78), hook Stop du contrôle rapide, tests cachés, `--strict-mcp-config`, plafond de 1 $ par run.

## Phase 0 : faisabilité (≤ 1 $)
1. **Sonde `omitClaudeMd`** : un projet jetable avec un `CLAUDE.md` portant un marqueur, et deux agents `.claude/agents/` identiques, l'un avec `omitClaudeMd: true`. Une session `claude -p` les lance tous les deux, et chacun dit s'il voit le marqueur. Arrêt si le champ n'a pas d'effet en 2.1.353.
2. Copier les deux `CLAUDE.md` globaux, noter le commit de `claude-config` et leur taille en tokens (écart de `usage` entre A et B sur un même premier tour).
3. Un run de chaque bras sur une story, pour valider le montage.

## Phase 1 : mesure
- 4 stories × 6 répétitions × 2 bras = 48 runs, ordre des bras tiré au sort par paire (réserve de T19).
- Puissance : écart-type du log du coût dans une cellule 0,11 (T21). 21 runs par bras détectent −9 % (α = 5 %, puissance 80 %) ; 24 laissent une marge.
- Budget : environ 0,55 $ par run en moyenne, soit environ 27 $ ; **plafond 32 $**, vérifié avant chaque run.

## Critère fixé avant les runs
On adopte `omitClaudeMd: true` sur les agents `dev-story`, `dev-story-fort`, `second-avis`, `reviewer` et `lookup` du kit, avec la ligne de lecture du `CLAUDE.md` du projet, si toutes ces conditions sont réunies :
- coût B/A (somme des médianes par story) ≤ −5 % ;
- borne haute de l'IC 95 % bootstrap apparié sous 0 ;
- réussite aux tests cachés de B au plus 3 points sous A ;
- lint propre au moins aussi souvent que A.

Sinon, rien n'est adopté et l'on consigne pourquoi.

## Précautions
- `-p` écrit le cache à 1 h (constaté en T21) alors qu'un sous-agent réel écrit à 5 min : le banc surestime un peu le coût de l'écriture du contexte fixe. On donne aussi l'écart en tokens, qui ne dépend pas du tarif.
- Les deux `CLAUDE.md` globaux sont privés : seuls les chiffres sont publiés, jamais leur contenu.

## Garde-fous
Aucun changement des `CLAUDE.md` globaux ni de `~/.claude/settings.json` pendant le test. Le kit n'est modifié qu'après le verdict, par une PR à part.
