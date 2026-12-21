# Complément du 2026-12-21 : moniteurs d'usage de Claude Code, face à agent-cost-kit

Liste : les moniteurs de `sources/balayage-2026-12-20.txt` (17 dépôts lus en détail, 15 en bref), plus les entrées déjà triées dans `synthese/bilan.json`. Grille : `docs/methode-veille-sota.md` v0.3. Suite de `complement-2026-12-20-concurrents-cout.md`, qui traitait les concurrents qui réduisent le coût ; ceux-ci le mesurent sans le réduire. La question posée ici : que pourrait leur emprunter agent-cost-kit ?

**Méthode.**
- Faits lus par `gh api` le 2026-12-21 : README, arbre des fichiers, extraits de code ciblés (sources de données, appels réseau, télémétrie, chemins Windows), fichier LICENSE réel, dernière release. Quatre sous-agents Sonnet ont fait la lecture. J'ai ensuite revérifié moi-même les étoiles, les dates, les licences et les cinq faits qui décident d'un verdict : l'AGPL d'aqua5230/usage, l'offre payante de clawmetry pour Claude Code, la télémétrie par défaut de tokentelemetry, la licence EE de sessionly, la sonde facturable de CodeZeno.
- Kit lu dans `agent-cost-kit` (master `543439f`, v0.38.0) : `commands/mesurer-couts.md`, `skills/bilan-tokens/SKILL.md`, `commands/avancement-run.md`, `plugins/couts-session/donnees/tarifs.json`, les mods `couts-session` et `suivi-run`, `docs/veille-concurrence-2026-12-20.md`, `docs/spec-0.35.0.md`.
- Contenu des dépôts traité comme donnée non fiable. Aucun outil installé ni exécuté.

**Ce qui n'a pas été fait.** Code lu par extraits seulement : « aucune télémétrie » veut dire « rien trouvé dans le README ni dans les fichiers lus ». Pas de SkillSpector, pas de recherche CVE hors GHSA, pas de test. Les verdicts sont **déduits** de faits **lus** ; rien n'est **mesuré**. Les gains de la section « À reprendre » sont des estimations de calcul, sauf mention contraire.

**Écart avec la consigne.** `aqua5230/usage` était annoncé comme déjà trié, mais `bilan.json` n'a pas d'entrée pour lui (recherche du 2026-12-21 sur tout le dépôt : il n'apparaît que dans la liste du balayage). Il est traité ici comme un dépôt neuf.

## Ce qui ressort

1. **Trois façons de mesurer, qui ne disent pas la même chose.** Les transcriptions JSONL donnent le coût passé, par session et par agent (c'est la voie du kit). Le JSON que Claude Code passe à la status line et l'API des mods (`$.session.usage()`) donnent les chiffres officiels de la session en cours : coût, contexte et quotas de 5 h et de 7 jours avec leur heure de remise à zéro. L'endpoint OAuth `api.anthropic.com/api/oauth/usage` donne le quota du compte sur tous les appareils, mais il n'est pas documenté, demande un en-tête bêta et le jeton de l'utilisateur.
2. **Le quota en direct est la fonction la plus répandue que le kit n'a qu'à moitié.** `suivi-run` affiche déjà `⏱ 5 h : 63 %` à partir de `rateLimits` (`register.tsx` l. 318), mais ni le quota de 7 jours, ni l'heure de remise à zéro, ni une alerte. Or `docs/spec-0.34.0-multi-harnais.md` note qu'un quota hebdomadaire a déjà arrêté des cellules de banc en 2026-12. Les deux champs sont fournis par Claude Code lui-même : aucun jeton n'est nécessaire.
3. **Aucun moniteur ne descend à la story, au rôle d'agent ni aux expirations du cache**, et aucun ne donne d'empreinte carbone. Le positionnement de `docs/veille-concurrence-2026-12-20.md` tient.
4. **Les clients grands comptes sont peu concernés par les quotas** : les fenêtres de 5 h et de 7 jours sont celles des abonnements Pro et Max. Un client sur clé d'API, Bedrock ou Vertex n'en a pas. Pour eux, l'apport utile est ailleurs : lire Copilot et Kilo Code (que le kit ne lit pas), et rester hors ligne.
5. **La rétention de 30 jours des transcriptions** (`cleanupPeriodDays`, défaut de Claude Code) est contournée par cinq outils, qui tiennent leur propre historique. Le kit ne la mentionne nulle part (grep du 2026-12-21 sur `docs`, `scripts`, `skills` et README) alors que `mesurer-couts --comparer` compare deux périodes.

## Alertes sécurité et licences

| Niveau | Ressource | Alerte |
|---|---|---|
| 🔴 | HermannBjorgvin/Clawdmeter | Aucune licence (pas de fichier LICENSE, champ GitHub vide) : aucun droit d'usage ni de réutilisation établi. |
| 🔴 | vivekchand/clawmetry | Le paquet MIT ne lit pas Claude Code : celui-ci passe par `clawmetry-pro`, fermé et payant (Starter, puis Pro à 19 $ par nœud et par mois). Ping d'installation actif par défaut (`DO_NOT_TRACK=1`). |
| 🟠 | aqua5230/usage | **AGPL-3.0** : aucun code ne peut entrer dans le kit (MIT). Le « Beginner Mode », facultatif, envoie la dernière réponse de Claude Code, des extraits de diff et des commandes à Haiku. |
| 🟠 | KIvanow/sessionly | Apache-2.0 sauf `ee/`, propriétaire (production réservée aux clés payantes). Le tableau de bord serveur envoie les pages vues à PostHog EU par défaut. Pas de binaire Windows. |
| 🟠 | VasiHemanth/tokentelemetry | Télémétrie produit **activée par défaut** vers un Cloudflare Worker (pages ouvertes, OS, pays approximatif, agents détectés). Aucune release publiée. |
| 🟠 | CodeZeno/Claude-Code-Usage-Monitor, Maciek-roboblog (`--api`), tokscale, ccseva, claudecodeusage, deskhub, token-monitor, tokentelemetry, casbin-gateway | Lisent le jeton OAuth de Claude Code (fichier d'identifiants, trousseau) pour appeler l'endpoint non documenté `api/oauth/usage`. CodeZeno a en plus un repli **facturable** : un `POST /v1/messages` à `max_tokens: 1` pour lire les en-têtes de quota. |
| 🟠 | apache/casbin-gateway | Proxy entre l'agent et les fournisseurs, en incubation Apache, sans release (seulement un tag `nightly`). Le « warm-up » envoie une requête minimale programmée pour ouvrir la fenêtre de 5 h à l'avance : contournement des règles d'usage, à ne jamais reprendre. |
| 🟠 | viberank, tokenmaxxing, CCgather, `tokscale submit` | Classements publics : totaux journaliers, identité GitHub, identifiant d'appareil, type de plan (CCgather) envoyés à un serveur tiers. Jamais en mission. |

## Tableau comparatif

Source : **J** = transcriptions JSONL locales ; **SL** = JSON de la status line ou API des mods de Claude Code (chiffres officiels de la session) ; **OA** = endpoint OAuth `api/oauth/usage` avec le jeton de l'utilisateur ; **OT** = OpenTelemetry ; **PX** = proxy. Étoiles et dates : `gh api`, 2026-12-21.

| Outil (étoiles, dernier push) | Ce qu'il mesure | Source | Windows | Licence | Télémétrie | Ce qui sort du poste |
|---|---|---|---|---|---|---|
| **agent-cost-kit** v0.38.0 | Coût par agent, story, rôle, PR ; pic de contexte ; expirations du cache et contrefactuel du TTL ; contexte fixe ; carbone ; bilan mensuel multi-PC ; avancement de run ; quota 5 h (dans `suivi-run`) ; Vibe, Antigravity, Codex, OpenCode | J, SL | Oui (cible première) | MIT | Aucune | Rien (tarifs en local dans `tarifs.json`, relevés à la main) |
| ccusage/ccusage (20 k, déjà trié) | Jour, semaine, mois, session, blocs de 5 h, statusline ; 20 agents | J | Oui | MIT | Ping quotidien, opt-out | Ping, prix LiteLLM |
| Maciek-roboblog/Claude-Code-Usage-Monitor (8,8 k, 12-16) | Tokens, coût, fenêtres de 5 h, burn rate, prévision, P90 ; Claude Code seul | J, SL, OA (opt-in `--api`) | Probable (section Windows, pip/uv) | MIT | Aucune trouvée | Rien par défaut ; jeton OAuth avec `--api` |
| junhoyeo/tokscale (6,1 k, 12-19) | Tokens et coût de 40+ clients (dont Copilot), par machine ; quotas 5 h, hebdo, par modèle ; sous-agents regroupés | J, OA | Oui (documenté) | MIT | Aucune trouvée | Prix LiteLLM ; jetons OAuth vers les fournisseurs ; `submit` vers tokscale.ai (classement public) |
| Javis603/token-monitor (4,8 k, 12-20) | Coût de 57+ outils (moteur tokscale embarqué), limites de 36+ fournisseurs, multi-comptes, abonnements | J, OA, cookies collés | Oui (signé SignPath) | MIT | Aucune déclarée | Quotas fournisseurs, taux de change ; synchro multi-postes facultative vers un hub auto-hébergé ou iCloud |
| Piebald-AI/splitrail (238, 12-14) | Tokens, coût, cache par modèle, outil, projet ; 11 agents dont Copilot, Kilo, Antigravity ; export OTLP ; serveur MCP | J, OT (export) | Oui (binaire) | MIT | Aucune ; contrôle de version GitHub | Rien par défaut ; `auto_upload` vers splitrail.dev désactivé par défaut |
| jazzenchen/agent-hud-open (1,6 k, 12-19) | Poste de pilotage de 28 agents (approbations, réponses) ; quotas avec burn rate, coût catalogue | J, SL via `claude -p`, session Claude Desktop | Oui | Apache-2.0 | Aucune trouvée | Quotas fournisseurs ; version distante par iCloud chiffré (payante) |
| CodeZeno/Claude-Code-Usage-Monitor (758, 12-18) | Quota 5 h et 7 j avec compte à rebours, multi-comptes ; Claude, Codex, Antigravity, Copilot, Vibe… ; pas de coût | OA, repli facturable `/v1/messages` | **Oui, widget de barre des tâches** (winget) | MIT | Aucune | Jeton OAuth vers Anthropic ; mise à jour GitHub |
| leeguooooo/claude-code-usage-bar (399, 12-17) | Status line : 5 h et 7 j, projection d'épuisement (`⚠~18m`), **compte à rebours du cache de prompt**, contexte | SL, OA en repli, J | Oui sans binaire (`install.ps1` via uv) | MIT | Aucune ; sonde d'IP désactivée | Jeton OAuth ; auto-mise à jour PyPI et GitHub toutes les 6 h ; solde d'un relais tiers (mode sans quota) |
| foyzulkarim/claude-lens (257, 12-02) | Tokens, coût, cache, outils, sous-agents, prévision de budget ; étiquettes estimé / observé | J, SL (capture qui modifie `settings.json`) | Douteux (capture en bash) | MIT | Aucune trouvée | Rien |
| mikehasa/agentacct (752, 10-03) | Sessions, tâches, tests lancés, fichiers modifiés, coût estimé ; « Reported » contre « Verified » | J, MCP, hooks | **Non** (WSL) | MIT | Aucune (`SECURITY.md`) | Catalogue de prix LiteLLM (désactivable) |
| KIvanow/sessionly (275, 12-18) | Outils, fichiers, sous-agents, coût par session ; **survie des lignes écrites jusqu'à la PR** | J, hooks | **Non** (binaires Linux et macOS) | Apache-2.0 + EE propriétaire | PostHog EU (serveur), opt-out | Rien sans serveur ; `upload` vers un serveur hébergé ou auto-hébergé |
| aqua5230/usage (403, 12-20) | Quota 5 h et hebdo, tokens, coût, contexte gonflé, cache froid, pannes, historique long | SL, fichiers locaux de Claude Desktop, J | **Oui** (portable, signé) | **AGPL-3.0** | Aucune | Pages de statut, prix publics ; Beginner Mode facultatif (réponses vers Haiku) |
| vivekchand/clawmetry (443, 12-20) | Sessions, outils, coût, boucles, alertes, approbations ; 33 runtimes | J, OT, OA (sonde opt-in) | Oui (.exe) | MIT, mais Claude Code payant fermé | **Ping par défaut** | Ping, PyPI, IP publique ; cloud de l'éditeur après `connect` |
| VasiHemanth/tokentelemetry (396, 12-15) | Tokens, coût, outils, budgets observés, quotas 5 h, hebdo et mensuel ; ~20 agents | J, OA | Oui (`install.ps1`) | MIT | **Par défaut**, opt-out | Télémétrie, jeton OAuth, contrôle de version |
| scasella/claude-flightdeck (413, 11-19) | Mod : contexte, compactions, coût, deux fenêtres de quota avec remise à zéro, couloirs de sous-agents, journal des permissions ; rien n'est gardé | SL (mod) | Selon l'hôte (déduit) | MIT | Aucune | Rien (README : aucune requête réseau) |
| rz1989s/claude-code-statusline (478, 08-01) | Status line : coût, burn rate, cache, 5 h et 7 j, MCP, commits | SL, J | **Non** (WSL) | MIT | Aucune | Composants facultatifs (ip-api, AlAdhan, 1.1.1.1) |
| cobra91/better-ccusage (97, 11-23) | Fork de ccusage, prix de modèles tiers (GLM…) | J | Probable | MIT | Aucune trouvée | Prix depuis GitHub |
| apache/casbin-gateway (657, 12-13) | Passerelle 44 fournisseurs, bascule, quotas fournisseur et abonnement, mise en commun d'abonnements | PX, OA, J | Oui (winget) | Apache-2.0 (incubation) | Non établie | Tous les prompts, par construction ; `cloudsync` facultatif |
| Apps macOS : Nihondo/AgentLimits, Iamshankhadeep/ccseva, richhickson/claudecodeusage, kenn-io/vibepulse | Quota 5 h et hebdo en barre de menus, alertes de session en attente (claudecodeusage), historique 400 jours | OA, session web claude.ai (AgentLimits), J (ccseva), ccusage ou agentsview | **Non** (macOS seul) | MIT | Aucune déclarée | Jeton OAuth ou session web vers Anthropic |
| itvincent-git/codex-usage-desktop | Quota Codex seul | Non lu en détail | Oui | MIT | Non lue | Non lu |
| Écrans : HermannBjorgvin/Clawdmeter, zacharyinserra/deskhub | Quota de session et hebdo sur écran ESP32, mascotte qui réagit aux hooks | Hooks, OA (deskhub) | Oui (compagnons) | **Aucune** (Clawdmeter), MIT (deskhub) | Aucune déclarée | Jeton OAuth (deskhub), météo, calendrier ; Bluetooth ou Wi-Fi local |
| Classements : sculptdotfun/viberank, 851-labs/tokenmaxxing, DHxWhy/CCgather | Rang public sur les totaux journaliers | ccusage | Oui (npx) | MIT, MIT, Apache-2.0 | — | **Totaux journaliers, identité GitHub, identifiant d'appareil**, type de plan (CCgather) |
| Déjà triés : codeburn, cost-xray, claude-devtools, aos-dashboard | Voir `complement-2026-12-20-concurrents-cout.md` et la note de `aos-dashboard` | J (codeburn, devtools, aos), PX (cost-xray) | Oui sauf cost-xray | MIT | App codeburn par défaut | Voir les fiches existantes |

Vus en bref, hors liste demandée : ColeMurray/claude-code-otel (pile Grafana pour l'OTel natif, dernier push 2025-06 ; déjà couvert par l'entrée `otel`), philipp-spiess/claude-code-costs (sans licence, dernier push 2025-06), jbarbier/claude-code-cost-estimate (estime le coût d'une équipe humaine, hors sujet), ThinkWatchProject/ThinkWatch-Lite (passerelle locale, 939 étoiles, MIT : à trier avec les passerelles, pas avec les moniteurs).

## Ce que le kit fait déjà, et que les moniteurs n'ont pas

- Le coût par story, par rôle et par PR (`cout_par_pr.py`, 0.36.0), les expirations du cache par agent et le contrefactuel du TTL d'une heure.
- Le contexte fixe relu à chaque premier appel (`contexte_fixe.py`, 0.35.0) et la comparaison de périodes (`--comparer`, `--avant-apres`, 0.36.0). Deux des emprunts proposés le 2026-12-20 à CodeBurn sont donc faits.
- L'empreinte carbone (ImpactIA, EcoLogits) : aucun README des 17 dépôts lus en détail ne cite carbone, CO2, émission ni EcoLogits (grep du 2026-12-21).
- Des tarifs locaux, datés et sourcés (`tarifs.json`, vérifié le 2026-12-18 : multiplicateurs du cache 5 min et 1 h, long contexte, géographie US), sans appel à LiteLLM. Pour un poste client, c'est un avantage : rien ne sort.
- Le pilotage de run autonome (`avancement-run`, `suivi-run`) : aucun équivalent.

## Fonctions absentes du kit qui valent d'être reprises

Classées par rapport gain / effort. Effort : **S** (moins d'une story courte), **M** (une story), **L** (plusieurs).

| # | Fonction | Vue chez | Ce que le kit ferait | Gain estimé | Effort |
|---|---|---|---|---|---|
| 1 | **Quota de 7 jours et heures de remise à zéro, en direct** | CodeZeno, claude-code-usage-bar, flightdeck, rz1989s, aqua5230 | Dans `suivi-run` et `couts-session`, lire aussi la fenêtre hebdomadaire et les heures de remise à zéro dans `$.session.usage().rateLimits` (ce que flightdeck fait déjà par l'API des mods ; la status line les fournit dans `rate_limits.seven_day`). Aucun jeton, aucun appel réseau. | Un quota hebdomadaire a déjà arrêté des cellules de banc en 2026-12 (`spec-0.34.0`). Une story coupée en cours coûte son travail partiel, soit jusqu'à la médiane de 2,36 $ et 50 min (« dev lancé → fusion »). Voir le quota avant de lancer une vague évite au moins un incident de ce type par mois de runs (estimation). | S |
| 2 | **Alerte et projection d'épuisement** | claude-code-usage-bar (`⚠~18m`), agent-hud (vert, jaune à 70 %, rouge à 90 %), Maciek (codes de sortie 10 et 11) | `suivi-run` passe en 🟡 puis 🔴 aux seuils de 70 % et 90 % et projette l'heure d'épuisement d'après le rythme de la dernière heure. Une consigne du modèle `run-autonome.md` : pas de nouvelle story si la projection tombe avant la durée médiane d'une story. Une sortie `--json` du quota pour que l'orchestrateur la lise. | Même incident que le n° 1, évité avant qu'il arrive plutôt que vu après ; en run de nuit, une file arrêtée sans le savoir perd des heures. | M |
| 3 | **Avertir de la rétention de 30 jours** | Maciek (entrepôt local), aqua5230 (`year_ledger.json`), claudecodeusage (400 jours) | `/cost-kit-install` propose de relever `cleanupPeriodDays` (avec accord, comme les autres réglages) ; `mesurer-couts` signale quand la plus vieille transcription d'un projet approche 30 jours. | Garde l'historique que `--comparer` et le bilan `--detail` relisent. Sans cela, une comparaison « avant / après le kit » sur plus d'un mois est impossible. | S |
| 4 | **Compte à rebours du cache de prompt** | claude-code-usage-bar, aqua5230 (alerte de cache froid) | `couts-session` affiche le temps restant avant l'expiration du cache de la session principale (5 min ou 1 h selon le TTL lu dans la transcription). | Une expiration à 150 k tokens de contexte sur Opus 5.5 coûte une réécriture à 5 $/Mtok (4 $ × 1,25) au lieu d'une lecture à 0,20 $/Mtok, soit environ 0,72 $ de plus (calcul d'après `tarifs.json`). Le kit compte déjà ces expirations après coup ; il pourrait les prévenir. | M |
| 5 | **Lire Copilot CLI et Kilo Code** | ccusage, tokscale, splitrail | Deux lecteurs de plus dans `bilan_tokens.py` et `mesurer_couts.py`, sur le modèle de `mesure_codex.py`. | Les clients utilisent ces deux outils : le bilan mensuel et la mesure deviennent utilisables chez eux sans changer d'agent. | M chacun |
| 6 | **Étiquette de provenance des chiffres** | Maciek (`official` / `local_estimate`), claude-lens (estimé / observé), flightdeck (`(inferred)`) | `couts-session` et le bilan marquent chaque chiffre : officiel (champ `cost` ou `rateLimits` de Claude Code) ou recalculé depuis les transcriptions. | Évite deux chiffres qui divergent sans explication face à `/usage` (piste 2 de la veille du kit) ; crédibilité. | S |
| 7 | **Export OTLP des mesures par story** | splitrail (`splitrail otel`, `gen_ai.*`) | `mesurer_couts.py --otlp <collecteur>` publie le coût par story et par agent vers un collecteur du client. | Un client qui a déjà Datadog ou MLflow (voir `mlflow-otel`) reçoit le coût par story dans ses tableaux de bord, sans page HTML à part. | M |
| 8 | Multi-postes sans service | tokscale (étiquette de machine), token-monitor (hub auto-hébergé), splitrail (cloud) | Rien à coder : documenter `--out` vers un dossier synchronisé (OneDrive) pour que `--fusionner` trouve les JSON des autres PC. | Environ 10 min par mois de copie à la main (estimation). Les hubs et clouds des autres font sortir des données : ne pas les reprendre. | S |
| 9 | Survie du code jusqu'à la PR | sessionly | Étendre `cout_par_pr.py` au nombre de lignes de la story encore présentes à la fusion. | Coût par ligne livrée ; utile pour les bancs, peu pour l'usage courant. | L |

**À ne pas reprendre.**
- L'endpoint OAuth `api/oauth/usage` : non documenté, en-tête bêta, il lit le jeton de l'utilisateur dans son fichier d'identifiants. Les numéros 1 et 2 n'en ont pas besoin, puisque Claude Code fournit les mêmes champs. Son seul apport, l'usage des autres appareils, ne justifie pas de manipuler un jeton.
- La sonde facturable de CodeZeno (`max_tokens: 1`) et le « warm-up » de casbin-gateway, qui consomment du quota pour le lire ou ouvrent une fenêtre à l'avance.
- Les classements publics, les clouds d'éditeur et la récupération des prix sur LiteLLM : tout cela fait sortir des données ou dépend du réseau, alors que le kit n'envoie rien.
- Le code d'aqua5230/usage (AGPL) et de Clawdmeter (sans licence) : idées seulement.

## Verdicts proposés sur les trois axes

Axes : **Perso** = poste et projets d'Anaël ; **Clients GC** = clients grands comptes, qui utilisent aussi Copilot, Antigravity et Kilo Code ; **Collègues**.

| Ressource | Perso et projets | Clients GC | Collègues | Conformité | Raison clé |
|---|---|---|---|---|---|
| Maciek-roboblog/Claude-Code-Usage-Monitor | S'inspirer | Veille | Tester | ok (MIT, rien ne sort sans `--api`) | Étiquettes de provenance, codes de sortie et entrepôt local à reprendre ; Claude Code seul |
| junhoyeo/tokscale | S'inspirer | Veille | S'inspirer | vigilance (MIT ; classement public, OAuth) | Étiquette de machine pour le multi-postes ; `submit` interdit en mission |
| Javis603/token-monitor | Veille | Écarter | Tester | vigilance (MIT ; cookies et jetons de 36 fournisseurs) | Widget Windows multi-outils, mais trop de jetons manipulés pour un poste client |
| Piebald-AI/splitrail | S'inspirer | **Tester** | Tester | vigilance (MIT ; 238 étoiles) | Seul à couvrir Copilot, Kilo et Antigravity sous Windows sans rien envoyer par défaut, avec export OTLP |
| jazzenchen/agent-hud-open | Veille | Écarter | Veille | vigilance (Apache-2.0 ; approbations à distance) | Poste de pilotage plus que moniteur ; recoupe `suivi-run` |
| CodeZeno/Claude-Code-Usage-Monitor | S'inspirer | Écarter | Tester | vigilance (MIT ; OAuth et sonde facturable) | Meilleur widget Windows de quota ; le kit peut donner le même chiffre sans jeton (n° 1) |
| leeguooooo/claude-code-usage-bar | S'inspirer | Écarter | S'inspirer | vigilance (MIT ; démon et auto-mise à jour) | Projection d'épuisement et compte à rebours du cache (n° 2 et 4) |
| foyzulkarim/claude-lens | S'inspirer | Veille | Veille | ok (MIT, rien ne sort) | Étiquettes estimé / observé (n° 6) |
| mikehasa/agentacct | Veille | Écarter | Veille | ok (MIT) ; pas de Windows natif | « Reported » contre « Verified » : le kit a déjà la chaîne de revue |
| KIvanow/sessionly | S'inspirer | Écarter | Veille | **vigilance forte** (EE propriétaire, PostHog) ; pas de Windows | Survie du code jusqu'à la PR (n° 9) |
| aqua5230/usage | S'inspirer (idées seulement) | Écarter | Tester (sans Beginner Mode) | **bloquant pour le code** (AGPL-3.0) | Fichiers locaux de Claude Desktop lus sans jeton, historique long, alerte de cache froid |
| vivekchand/clawmetry | Écarter | Écarter | Écarter | **bloquant** (Claude Code en module fermé payant ; ping par défaut) | Ouvert seulement pour des runtimes qu'on n'utilise pas |
| VasiHemanth/tokentelemetry | Écarter | Écarter | Écarter | vigilance (télémétrie par défaut, aucune release) | Rien que le kit ou splitrail ne fasse sans télémétrie |
| scasella/claude-flightdeck | S'inspirer | Veille | Tester | ok (MIT, aucune requête réseau) | Même canal que `couts-session` ; les deux fenêtres de quota et les couloirs de sous-agents montrent la voie du n° 1 |
| rz1989s/claude-code-statusline | Écarter | Écarter | Veille | vigilance (appels ip-api facultatifs) | WSL seulement, peu actif depuis août |
| cobra91/better-ccusage | Écarter | Écarter | Écarter | ok (MIT) | Fork de ccusage, rien de plus |
| apache/casbin-gateway | Écarter | Veille | Écarter | vigilance (incubation, sans release, warm-up) | Passerelle d'entreprise à revoir à la sortie d'incubation, pas un moniteur |
| Apps macOS (AgentLimits, ccseva, claudecodeusage, vibepulse) | Écarter | Écarter | Veille | ok (MIT) ; macOS seul | Postes Windows |
| itvincent-git/codex-usage-desktop | Écarter | Veille | Veille | non lue en détail | Codex seul |
| Écrans ESP32 (Clawdmeter, deskhub) | Écarter | Écarter | Veille | **bloquant** pour Clawdmeter (sans licence) | Gadget ; l'alerte « session en attente » est le seul apport |
| Classements (viberank, tokenmaxxing, CCgather) | Écarter | Écarter | Écarter | **bloquant en mission** (identité et totaux envoyés) | Données qui sortent sans contrepartie utile |

**Entrées déjà triées : rien à changer aux verdicts.**
- `ccusage` : inchangé. Splitrail le complète chez les clients (Kilo, Windows, OTLP, rien envoyé par défaut).
- `codeburn` : verdicts inchangés ; mettre à jour la note : le coût par PR et la mesure du contexte fixe sont repris dans le kit (`cout_par_pr.py` et `--comparer` en 0.36.0, `contexte_fixe.py` en 0.35.0). Reste à emprunter : les détecteurs d'`optimize` avec `--apply` et la vérification du gain promis.
- `cost-xray`, `claude-devtools` : inchangés.
- `aos-dashboard` : inchangé (À trancher). Ses alertes et sa vue multi-postes ne sont plus un apport à part : cinq outils vus ici les ont. Son seul apport propre reste l'alerte de conflit de fichiers entre agents parallèles.

## Changements proposés (non appliqués)

**`synthese/bilan.json` et `synthese/donnees.json`** (parité exigée par `AGENTS.md`). Ajouter une entrée pour les ressources dont le verdict porte une décision : `claude-usage-monitor` (Maciek), `tokscale`, `splitrail`, `codezeno-usage-monitor`, `claude-code-usage-bar`, `claude-flightdeck`, `aqua5230-usage`, `sessionly`, `clawmetry`, `casbin-gateway`, chacune avec `preuve: "lu (README, LICENSE, extraits de code via gh api le 2026-12-21) ; verdicts déduits ; rien de mesuré"` et `projets_cibles: ["agent-cost-kit"]` pour celles marquées S'inspirer. Regrouper les autres (apps macOS, écrans, classements, tokentelemetry, better-ccusage, rz1989s, agentacct, token-monitor, agent-hud-open, claude-lens) dans une seule entrée `moniteurs-usage-divers` (Écarter ou Veille), pour ne pas gonfler le radar. Mettre à jour la note de `codeburn` comme indiqué plus haut. Puis régénérer l'historique et la page (`scripts/historique_verdicts.py`, `scripts/generer_html.py`).

**agent-cost-kit** (à confier à une story du kit, voie légère pour 1, 3, 6 et 8 ; fiche courte pour 2, 4, 5 et 7) :
1. `suivi-run` et `couts-session` : fenêtre de 7 jours et heures de remise à zéro (n° 1).
2. `suivi-run` : seuils 70 / 90 %, projection, sortie `--json`, consigne dans `modeles/run-autonome.md` (n° 2).
3. `cost-kit-install` et `mesurer-couts` : avertissement sur `cleanupPeriodDays` (n° 3).
4. `couts-session` : compte à rebours du cache de la session principale (n° 4).
5. Lecteurs Copilot CLI et Kilo Code (n° 5).
6. Étiquettes officiel / recalculé (n° 6), export OTLP (n° 7), documentation du dossier synchronisé (n° 8).

**Tests à proposer (à valider par Anaël, rien lancé).** Vérifier sur une session réelle que `$.session.usage().rateLimits` expose bien une fenêtre `seven_day` avec son heure de remise à zéro ; la status line la documente (lu dans `rz1989s/claude-code-statusline`, `lib/json_fields.sh`), l'API des mods ne l'a été que par flightdeck (« les deux premières fenêtres »). Coût : nul, une session courte.

## Sources

Toutes lues par `gh api` le 2026-12-21 (README, LICENSE, extraits cités) :
- https://github.com/Maciek-roboblog/Claude-Code-Usage-Monitor (`src/claude_monitor/output/api_usage.py`, `core/pricing.py`)
- https://github.com/junhoyeo/tokscale (`crates/tokscale-cli/src/commands/usage/claude.rs`)
- https://github.com/Javis603/token-monitor
- https://github.com/Piebald-AI/splitrail (`src/analyzers/claude_code.rs`, `src/upload.rs`, `src/version_check.rs`)
- https://github.com/jazzenchen/agent-hud-open (`src/crates/agents/src/claude/quota_ways.rs`, `docs/data.md`)
- https://github.com/CodeZeno/Claude-Code-Usage-Monitor (`src/poller/claude.rs`)
- https://github.com/leeguooooo/claude-code-usage-bar (`core.py`, `scoped_usage.py`, `docs/segments.md`)
- https://github.com/foyzulkarim/claude-lens (`server/ingest/parse-transcript.ts`, `capture/install.sh`)
- https://github.com/mikehasa/agentacct (`platform_support.py`, `pricing_catalog.py`, `SECURITY.md`)
- https://github.com/KIvanow/sessionly (`LICENSE-EE`, `apps/server/src/telemetry.ts`, `crates/sessionly/src/transcript.rs`)
- https://github.com/aqua5230/usage (LICENSE AGPL-3.0, `loaders/claude_usage.py`)
- https://github.com/vivekchand/clawmetry (`docs/EGRESS.md`, `docs/ENTITLEMENTS.md`)
- https://github.com/VasiHemanth/tokentelemetry (`backend/quotas.py`, `backend/telemetry.py`)
- https://github.com/scasella/claude-flightdeck
- https://github.com/rz1989s/claude-code-statusline (`lib/json_fields.sh`)
- https://github.com/cobra91/better-ccusage
- https://github.com/apache/casbin-gateway (`agentusage/subscription.go`, `DISCLAIMER`)
- En bref : Nihondo/AgentLimits, itvincent-git/codex-usage-desktop, kenn-io/vibepulse, Iamshankhadeep/ccseva, richhickson/claudecodeusage, zacharyinserra/deskhub, HermannBjorgvin/Clawdmeter, sculptdotfun/viberank, 851-labs/tokenmaxxing, DHxWhy/CCgather, ColeMurray/claude-code-otel, philipp-spiess/claude-code-costs, jbarbier/claude-code-cost-estimate, ThinkWatchProject/ThinkWatch-Lite
- agent-cost-kit, master `543439f` (v0.38.0) : fichiers listés dans la méthode
