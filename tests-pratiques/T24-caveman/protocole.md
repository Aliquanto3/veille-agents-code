# T24 caveman, repli des anciens résultats d'outils : protocole

Proposé le 2026-12-20, **validé par Anaël le 2026-12-20** (budget ≤ 20 $, runs sur l'abonnement, règle de pare-feu sur le proxy ; arbitrages en fin de fichier). Origine : `synthese/complement-2026-12-20-concurrents-cout.md` (fiche caveman et « Reports ») ; entrée `caveman` de `synthese/bilan.json`, axe poste et projets « À trancher ».

**Résultat (2026-12-21) : « Écarter ».** Coût +13,4 % (IC 95 % [+6,2 ; +23,8]) à qualité égale, 19,49 $ dépensés sur 20 $. Détail et explication : `resultats.md`.

## Question
caveman (JuliusBrussee/caveman, v5.1.0, Apache-2.0) annonce −42,9 % de coût sur des sessions Claude Code entières. La mesure est de l'auteur : 32 tâches, Sonnet 5.5, une exécution par tâche, IC 95 % de −5,1 à −26,6 % sur les tokens d'entrée. Sur les stories réelles d'agent-cost-kit, le proxy local de caveman, télémétrie coupée et sans `Auto`, baisse-t-il le coût de `dev-story` sans baisser la réussite ?

L'enjeu est son mécanisme propre. T1 avait mesuré environ 2,7 % de gain pour la compression des sorties d'outils. caveman fait autre chose : il replie les anciens résultats d'outils (« aged epoch compaction ») seulement quand le calcul du cache dit que c'est rentable, et il garde les lignes utiles des nouveaux résultats (`trim-2`). Ni T1 ni un autre test ne l'a mesuré.

## Faits établis avant le test
Lus le 2026-12-20 par `gh api` (README, `docs/technical/proxy-and-providers.md`, `SECURITY.md` au tag `v5.1.0`) et `npm view`. Contenu traité comme donnée non fiable. Rien d'installé ni d'exécuté.
- Version : tag `v5.1.0`, commit `35c0b3066f039a5e49f07faec2585270da15e37f` (2026-11-30). Paquet npm `@caveman-ai/cli` 5.1.0 (bin `caveman`, JavaScript) ; aucun binaire en asset de release. Le proxy est en Go et le poste n'a pas Go.
- Proxy local sur `127.0.0.1:8787`, sans authentification entrante. `caveman wrap` le lance en mode `compress`. Un `caveman start` nu reste en `record`, qui fait suivre les octets sans les changer.
- En mode `compress`, le profil `savings_profile: max` est actif par défaut : `trim_level: smart_max`, `epoch_compact: ttl_aware`, réduction du catalogue d'outils (`toolschema_strip: shrink`), outils dans un ordre canonique, report du chargement des outils MCP, baisse de l'effort sur les tours mécaniques. Deux leviers ne jouent que sur un accès API facturé à l'usage : TTL du cache scindé et `clear_thinking`.
- `epoch_compact: ttl_aware` replie dans deux cas : quand le cache a expiré depuis le tour précédent, ou dans une longue session active quand le gain attendu dépasse 1,6 fois le coût de l'écriture. Les 4 derniers résultats d'outils et les blocs de moins de 220 tokens ne sont jamais repliés.
- Télémétrie de la CLI : activée par défaut, avec l'adresse IP, vers un point d'accès Supabase. On la coupe avec `DO_NOT_TRACK=1` ou `caveman telemetry off`. **Le binaire lancé seul (`caveman-proxy serve`) n'envoie aucune télémétrie** (`SECURITY.md`).
- `Auto` (routage) ne marche qu'après `caveman login`. Il envoie alors au cloud de l'éditeur la demande, le contexte joint (`CLAUDE.md`, mémoire, fichiers cités) et la fin de la réponse. Sans connexion, rien n'est envoyé.
- Module `waste-fixes`, actif par défaut : pendant une pause de l'agent, le proxy renvoie la dernière requête à `api.anthropic.com` (`max_tokens: 0`) pour garder le cache au chaud. **Ces requêtes ne passent pas par Claude Code et n'apparaissent pas dans ses transcriptions.** On l'arrête avec `CAVEMAN_CACHE_WARM=off`.
- Les originaux des blocs repliés sont gardés en clair dans `~/.caveman/ccr.db` et ne sont jamais supprimés d'eux-mêmes. Les pauses de l'agent sont notées dans `~/.caveman/cache-warm-gaps.json`.

## Retours d'autres tests (recherche web du 2026-12-20)
Huit pages lues (sept chargées ; la page de JetBrains a répondu 403, ses chiffres viennent donc des comptes rendus de tiers). Rien n'a été reproduit.
- **Proxy et compression des entrées : aucune mesure indépendante trouvée.** Tous les chiffres viennent de l'auteur : −33,2 % de tokens d'entrée en 3.0 (18 paires, artefacts bruts non publiés, une charge HTML à +9,9 %), puis −16,3 % d'entrée et −42,9 % de coût en 5.1 (32 tâches, une exécution chacune). Les autres pages qui en parlent ([wavect.io](https://wavect.io/blog/caveman-3-claude-code-input-compression/), [dev.to/noratang](https://dev.to/noratang/your-coding-agent-isnt-burning-tokens-on-replies-its-burning-them-on-tool-output-a-practical-11aj), [goremy.ai](https://goremy.ai/blog/articles/caveman-5-trim-2-rocks-explained)) reprennent ces chiffres ou relisent la méthode, sans faire tourner caveman. [andrew.ooo](https://andrew.ooo/posts/caveman-claude-code-skill-token-savings-review/) a installé la v5.1.0 dans un conteneur : `caveman shrink` y a laissé passer l'entrée sans la réduire (moteur absent), et il n'a mesuré aucun gain.
- **Skill « réponses courtes », mesurée par des tiers** :
  - JetBrains (86 tâches, activation forcée) : −8,5 % de tokens de sortie, qualité égale ; selon [badgerworks](https://www.badgerworks.co.uk/posts/saving-token-spend/), le coût brut du bras skill a pourtant été plus haut de 11,6 %, à cause d'une tâche facturée 8,29 $ ;
  - [stuckinalocalminima](https://stuckinalocalminima.com/blog/2026/caveman/) (60 tâches × 3, Harbor, coût modélisé) : Claude Code −18,4 % de tokens et −24,5 % de coût ; Codex −3,9 % ; Pass@3 de 91,7 à 86,7 %. Un bras Claude en effort medium atteint la même réussite pour environ 20 % de moins ;
  - [agentsroom.dev](https://agentsroom.dev/blog/caveman-skill-claude-code-tested) (une exécution par bras, `claude -p`, v5.1.0) : réponse 39 % plus courte, mais session 10 % plus chère, parce que les règles de la skill sont relues à chaque tour.
- **Ce que le protocole en retient** :
  1. Le test reste le seul moyen de trancher l'axe poste et projets : personne n'a mesuré le proxy.
  2. Le coût se juge à la session, cache compris, et non sur un compteur de tokens : agentsroom.dev et le coût brut de JetBrains montrent qu'un gain de tokens peut coûter plus cher.
  3. Les tests cachés servent à détecter les lignes d'échec de test supprimées par `trim-2`, un risque soulevé dans les commentaires de dev.to.
  4. La page de stuckinalocalminima affirme que caveman « ne collecte pas de télémétrie », ce que contredit `SECURITY.md` : on s'en tient à `SECURITY.md`.

## Ce qui est mesuré, et ce qui ne l'est pas
- Mesuré : le proxy de caveman dans sa configuration livrée (`compress`, profil `max`), sous `dev-story`, sur le banc de rejeu de T19, T21 et T23.
- Non mesuré :
  - `Auto` : il demande une connexion et envoie le contexte au cloud ;
  - la voix « réponses courtes » : c'est la skill, déjà mesurée indépendamment par JetBrains (−8,5 % de sortie), et la sortie pèse peu dans le coût d'une story (T21) ;
  - `browse`, Blocks et `/caveman-compress` : hors du banc ;
  - l'orchestrateur, `second-avis` et `reviewer`.
- Limite connue du banc : en `-p`, Claude Code écrit le cache à 1 h (constaté en T21) et ne fait pas de pause entre deux tours. La branche « cache expiré » de `ttl_aware` et le maintien au chaud ne se déclenchent donc presque jamais. Le banc mesure le repli dans une longue session active, pas l'usage interactif où Anaël lit entre deux tours. Seul l'essai réel prévu en cas de succès couvre ce cas.

## Variantes (banc `tests-pratiques/banc-rejeu/`, runner `scripts/t24.py` copié de `T21-unhobbling/scripts/t21.py`)
- **A, sans caveman** : appel direct à l'API, comme en T21.
- **B, caveman en local seul** : le binaire `caveman-proxy serve` en mode `compress`, profil `max`, lancé seul, sans la CLI `caveman`, donc sans télémétrie. `DO_NOT_TRACK=1` est posé quand même. Aucun `caveman login`, donc pas d'`Auto`. `caveman providers cloud off`, ou son équivalent dans le fichier de configuration, si le binaire seul l'accepte. Maintien au chaud laissé actif, comme à la livraison, mais compté (voir « Mesures »). Le maison du proxy (`HOME`, `USERPROFILE`) pointe vers `donnees/maison-proxy/` dans le scratchpad. Seul le processus `claude -p` du bras B reçoit `ANTHROPIC_BASE_URL=http://127.0.0.1:8787` : rien n'est posé dans `~/.claude/settings.json`, dans le profil PowerShell, ni dans les variables utilisateur.
- **Communs** :
  - Sonnet 5.5, effort medium ;
  - les 4 stories de T19, T21 et T23 (s32, s42, s64, s78) ;
  - consigne `dev-story` du kit à la date du test (version notée en phase 0) ;
  - `CLAUDE.md` du banc `claude_md_t19.md` ;
  - hook Stop du contrôle rapide, tests cachés ;
  - `--strict-mcp-config`, `ENABLE_CLAUDEAI_MCP_SERVERS=false` ;
  - même version de Claude Code dans les deux bras (notée).

## Phase 0 : faisabilité et conformité (≤ 1,50 $)
1. **Obtenir le binaire sans installateur.** Interdits : `npx @caveman-ai/cli@latest`, qui détecte les agents et réécrit leur configuration ; `irm … | iex` ; `install.ps1`. Voie retenue : `npm pack @caveman-ai/cli@5.1.0` dans un dossier vide du scratchpad, extraction sans lancer de script, puis recherche de l'endroit d'où vient `caveman-proxy`. Si le paquet le télécharge à l'exécution, on lit l'URL et la somme de contrôle dans le code. Sinon, on compile au commit épinglé avec une chaîne Go portable décompressée dans le scratchpad. On note le SHA-256 du binaire retenu.
2. **Lire avant d'exécuter** : les fichiers qui fixent les envois réseau du binaire (télémétrie, routage, cloud, maintien au chaud, vérification de mise à jour s'il y en a), puis SkillSpector `--no-llm` sur le paquet. Arrêt si le binaire seul envoie quelque chose hors de l'API Anthropic, ou s'il écrit hors de son maison.
3. **Sonde en mode `record`** sur une story : le proxy fait suivre sans transformer. On vérifie que Claude Code, connecté par l'abonnement (arbitrage 2), passe bien par `ANTHROPIC_BASE_URL`. On compare aussi les tokens du journal local du proxy à ceux de la transcription, requête par requête. L'écart doit rester sous 1 %, sinon la mesure n'est pas fiable.
4. **Sonde en mode `compress`** sur la même story. On relève la configuration effective (dump de `caveman.yaml` ou du statut), les couches qui ont agi, les replis, les rappels d'originaux (`caveman_retrieve`), les ruptures de cache et les requêtes du maintien au chaud.
5. **Contrôles de conformité après chaque sonde** :
   - connexions sortantes du proxy ;
   - recherche du jeton d'authentification dans `donnees/maison-proxy/` (motif du préfixe, jamais le jeton en clair dans un journal) ;
   - aucun fichier modifié hors du scratchpad : `~/.claude`, profil PowerShell, variables utilisateur, tâches planifiées, services.
- **Critères d'arrêt de la phase 0** :
  - le proxy ne marche pas sous Windows natif ;
  - une connexion part ailleurs que vers l'API Anthropic ;
  - le jeton est écrit sur le disque ;
  - un fichier hors du scratchpad est modifié ;
  - l'écart de comptage dépasse 1 % ;
  - le proxy provoque une rupture du cache dans la sonde.

## Phase 1 : mesure (≤ 18,50 $)
- Plan : 4 stories × 4 répétitions × 2 bras = 32 runs, en série, ordre des bras tiré au sort pour chaque paire (story, répétition) (réserve de T19). Le proxy est relancé à vide (`ccr.db` et caches effacés) avant chaque run B, pour que les runs restent indépendants.
- Puissance : en T21, l'écart-type du log du coût dans une cellule valait 0,11. Avec 16 runs par bras, on détecte un écart d'environ −10 % (α = 5 %, puissance 80 %), sous le seuil de décision de −15 %. Si caveman rend le coût plus variable, la puissance baisse : on donnera l'écart-type observé.
- **Mesures** :
  - coût par run : `total_cost_usd` de Claude Code, plus, en B, le coût des requêtes émises par le proxy lui-même (maintien au chaud, rappels), pris dans son journal et valorisé au prix public. Si le journal ne permet pas de les isoler, on rejoue les runs B restants avec `CAVEMAN_CACHE_WARM=off`, et on le consigne ;
  - tokens : lus en cache, écrits en cache, frais, sortie ;
  - tours, pic de contexte, durée ;
  - réussite aux tests cachés, lint ;
  - côté caveman : replis par couche, rappels d'originaux, ruptures de cache, et son propre « économisé » comparé à l'écart mesuré, pour juger sa mesure à lui.
- Plafond : 1 $ par run (`--max-budget-usd`), arrêt à 20 $ cumulés phase 0 comprise, vérifié avant chaque run.

## Critère fixé avant les runs
Le seuil de −15 % est celui de T19 et T21. Un proxy permanent entre l'agent et l'API impose une charge de conformité et un point de panne : un gain plus petit ne les paie pas.

On passe l'axe poste et projets de « À trancher » à **« Tester »** (essai réel sur un projet personnel, voir plus bas) si toutes ces conditions sont réunies :
- coût B/A (somme des médianes par story, requêtes du proxy comprises) ≤ −15 % ;
- borne haute de l'IC 95 % bootstrap apparié sous 0 ;
- réussite aux tests cachés de B au plus 5 points sous A ;
- lint propre au moins aussi souvent que A ;
- aucune rupture de cache imputée à caveman ;
- **condition éliminatoire, quel que soit le coût** : aucune connexion sortante hors de l'API Anthropic, aucun jeton sur le disque, aucun fichier modifié hors du scratchpad, sur toute la phase 1.

Sinon :
- coût entre −5 % et −15 % avec l'IC sous 0, et réussite tenue : « S'inspirer ». On retient le mécanisme du repli tenant compte du cache comme idée (pour agent-cost-kit ou une demande à Claude Code), pas l'outil ;
- pas d'écart démontré, réussite en baisse, ou condition éliminatoire violée : « Écarter » sur l'axe poste et projets, en consignant la raison.

Les verdicts « Écarter » (clients GC) et « S'inspirer » (collègues) ne bougent pas : le test ne lève ni la télémétrie par défaut de la CLI ni le cloud d'`Auto`.

**Essai réel en cas de succès** (protocole à part, à valider) : une semaine de travail réel d'Anaël sur un projet personnel public, via le proxy seul, configuré comme en B. On mesure avant et après avec `/agent-cost-kit:mesurer-couts`. Cet essai couvre les pauses interactives que le banc ne voit pas.

## Coût estimé
- Phase 0 : environ 1 $ (deux sondes à environ 0,55 $, lecture gratuite).
- Phase 1 : 16 runs A à environ 0,56 $ (coût moyen par run de T21), soit environ 9 $. 16 runs B entre 0,32 $ (si −43 %) et 0,56 $, soit 5 à 9 $. Total : 14 à 18 $.
- **Plafond : 20 $** d'estimation client (`total_cost_usd`) : les runs passent par l'abonnement (arbitrage 2), ils consomment du quota mais rien n'est facturé.

## Garde-fous de conformité
- Rien n'est installé avant la validation d'Anaël. Ensuite, tout reste dans le scratchpad : pas de `npm -g`, pas d'installateur, pas de plugin Claude Code, pas de skill, pas de modification de `~/.claude/settings.json`, du profil PowerShell, des variables utilisateur ni du registre.
- La CLI `caveman` n'est jamais lancée hors de l'extraction du paquet. Seul le binaire du proxy tourne, sans `caveman login`, sans `Auto`, sans fournisseur ajouté.
- Le proxy n'écoute que sur `127.0.0.1` et ne reçoit pas `CAVEMAN_AUTH_TOKEN`. Il est lancé au début d'un run B et arrêté à la fin, par son identifiant de processus.
- Contrôle du réseau pendant chaque run B : un échantillonneur relève toutes les 2 s les connexions du processus du proxy (`Get-NetTCPConnection -OwningProcess`) dans `donnees/connexions.jsonl`. Il compare les adresses à celles d'`api.anthropic.com`, résolues au début du run. S'y ajoute une règle de pare-feu sortante sur le binaire du proxy. Elle ne l'autorise à joindre que ces adresses (plages publiées par Anthropic, vérifiées en phase 0) et journalise les blocages (arbitrage 3).
- Seul du code de dépôts publics passe par le proxy : les clones jetables d'usine-migration-jira-demo du banc. Aucun dépôt client, aucun secret dans l'environnement du run, aucun `CLAUDE.md` global (`--setting-sources project,local`).
- Données : `ccr.db`, `cache-warm-gaps.json` et les journaux du proxy restent dans `donnees/maison-proxy/` (scratchpad, hors dépôt). Seuls des compteurs agrégés sont versionnés. Tout est supprimé à la fin, avec le binaire et le paquet.
- Fin de test : on vérifie que plus rien n'écoute sur le port 8787 et qu'aucune trace ne reste dans `~/.claude`, le profil, les variables, les tâches planifiées et les services.

## Adaptation après la phase 0 (2026-12-20, avant la phase 1)
Détail et mesures : `resultats.md`.
- **Binaires** : le paquet npm ne contient que la CLI. Le proxy et le MCP viennent de la release `bin-v5.1.0`, avec empreintes et signature vérifiées. Aucun Go compilé.
- **Le bras B charge le serveur `caveman-mcp`**, passé au run par `--mcp-config` (avec `--strict-mcp-config`) : sans l'outil `caveman_retrieve`, le proxy laisse passer l'abonnement sans compresser. L'outil est ajouté aux outils de l'agent et à `--allowedTools`. Variables de `caveman wrap` reproduites :
  - côté Claude Code : `ENABLE_TOOL_SEARCH=true`, `_CLAUDE_CODE_ASSUME_FIRST_PARTY_BASE_URL=1` ;
  - côté proxy : `CAVEMAN_RECOVERY=mcp`, `CAVE_ENGINE_TOON=best-of`.
- **Hooks de la CLI exclus** : 10 hooks de cycle de vie et `shrink-hook`, qui relancent la CLI Node. La réécriture des commandes Bash bruyantes n'est donc pas mesurée.
- **Maintien du cache au chaud non compté** : la seule requête planifiée est celle de fin de session, et le proxy est arrêté avant qu'elle parte. Son coût en usage réel est une limite du banc.
- **Journal des blocages** : le pare-feu bloque, mais on ne l'a pas fait journaliser, pour ne pas changer un réglage global de Windows. Une tentative bloquée apparaîtrait dans l'échantillonneur (état `SYN_SENT`) ou dans les erreurs du proxy.
- Phase 1 inchangée : 4 stories × 4 répétitions × 2 bras (`scripts/plan_t24.json`), critère et plafond identiques. Les runs de la phase 0 (rep 0, bras `r`) sont exclus de l'analyse.

## Arbitrages pour Anaël
1. ~~**Valider le test et son budget (≤ 20 $).**~~ **Validé par Anaël le 2026-12-20.** C'est la seule ressource du bilan qui annonce un gain de cette taille sur un mécanisme qu'aucun test n'a mesuré, et le seuil de −15 % tranche dans les deux sens.
2. ~~**Abonnement ou clé API.**~~ **Tranché par Anaël le 2026-12-20 : abonnement (Ultra selon Anaël), plus proche de son usage ; zone grise des conditions acceptée.** Pas de clé API. Les deux leviers réservés à l'usage facturé ne jouent pas, comme dans l'usage réel. À vérifier en phase 0 : `claude auth status` affichait `max_20x` le 2026-12-20 ; on relève le forfait effectif avant le premier run. Éléments de la décision : le poste est connecté par l'abonnement Max 20x, sans clé API (`claude auth status`, 2026-12-20) ; les bancs T13 bis à T21 tournaient dessus. Faits lus le 2026-12-20 :
   - Technique : avec `ANTHROPIC_BASE_URL` seul, la connexion claude.ai reste le justificatif utilisé, avec ses limites d'usage (https://code.claude.com/docs/en/llm-gateway-other.md). Le banc marche donc sur l'abonnement, si le proxy fait suivre l'en-tête `Authorization` et l'option OAuth d'`anthropic-beta`.
   - Conditions : https://code.claude.com/docs/en/legal-and-compliance, section « Authentication and credential use ». La connexion OAuth sert à l'« ordinary use of Claude Code and other native Anthropic applications ». Les développeurs tiers ne doivent pas faire passer des requêtes par les justificatifs Free, Pro, Max ou Ultra. Le cas d'une personne qui met un proxy local devant sa propre connexion n'est pas tranché : zone grise, sur le compte qu'Anaël utilise tous les jours.
   - Sur un abonnement à prix fixe, une baisse de coût n'économise pas d'argent : elle laisse plus de marge avant les limites d'usage. Si le test réussit, l'usage réel sur Max posera de toute façon la question des conditions.
   - Avec une clé API, la question disparaît pour le test, mais 15 à 20 $ sont réellement facturés. Les deux leviers réservés à l'usage facturé (TTL scindé, `clear_thinking`) jouent alors en B. On les isole dans le journal du proxy pour estimer le gain sur Max.

   Recommandation : clé API pour les deux bras. La clé est créée par Anaël dans la Console Anthropic, avec une limite de dépense de 25 $. Elle est rangée dans une variable utilisateur `T24_ANTHROPIC_API_KEY`, que le runner ne passe en `ANTHROPIC_API_KEY` qu'au processus du run, pour ne pas basculer les sessions quotidiennes sur la facturation API.
3. ~~**Règle de pare-feu sortante sur le binaire du proxy.**~~ **Acceptée par Anaël le 2026-12-20**, en plus de l'échantillonneur, qui peut manquer une connexion brève. Elle demande les droits administrateur : Anaël approuve l'invite quand on la pose. Elle est posée dès la sonde en mode `compress` de la phase 0 et reste en place pendant toute la phase 1. On la retire à la fin et on vérifie qu'elle a bien disparu.
