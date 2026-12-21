# Complément de veille du 2026-12-21 : 1 lien, 1 nouveau

Liste : `sources/2026-12-21-liste.txt` (1 lien). Grille : `docs/methode-veille-sota.md` v0.3, trois axes (Poste/Projets, Clients GC, Collègues) et contrôle de conformité en cinq niveaux.

**Méthode.**
- `scripts/deja_vu.py` : `ArtificialAnalysis/Tokedex` est nouveau (aucune trace).
- `scripts/collecter_depots.py --fusionner` a relevé ses métadonnées le 2026-12-21.
- Vérification en session principale (Opus) : `gh api` (README, `LICENSE` racine et des 15 fichiers de licence, `SECURITY.md`, `package.json`, workflows CI, issues, contributeurs, base GHSA), recherche de code GitHub (télémétrie, appels sortants, contrôle de mise à jour), docs `gateway/router.md`, `gateway/coding-agents.md`, `docs/hardening.md`, `sdk/observability.md`, recherches web (presse, retours praticiens, CVE).
- Fonction native comparée : la passerelle de Claude Code (`claude gateway`), lue dans la doc officielle `code.claude.com/docs/en/claude-apps-gateway` (et `-deploy`) le 2026-12-21.
- Aucun agent Haiku n'a donné de verdict. Le README invite à coller une consigne dans son agent de code pour l'installation : traitée comme une donnée, non suivie.

**Ce qui n'a pas été fait.**
- Rien installé ni lancé (ni `npx @tokedex/cli`, ni image Docker).
- Le code de la passerelle n'a pas été lu en entier (12 476 fichiers, dont 7 371 de tests de conformité) : seulement le contrôle de mise à jour, la télémétrie et la doc de durcissement.
- Le catalogue de prix et de benchmarks (`typescript/catalogue/production/*.json`) n'a pas été ouvert : sa fraîcheur et son mode de mise à jour sont déduits de la doc (« les scores changent avec le catalogue »), pas vérifiés.
- Aucun retour de praticien indépendant trouvé (ni HN, ni Reddit) : le projet a 19 jours.

## Alertes sécurité et licences de la vague

| Niveau | Ressource | Alerte |
|---|---|---|
| 🟢 | ArtificialAnalysis/Tokedex v0.1.12 | Aucun CVE ni GHSA (`@tokedex/cli`, `@tokedex/gateway`, `@tokedex/sdk`, `tokedex` sur PyPI : 0 avis au 2026-12-21). Code MIT sur tous les paquets, polices du tableau de bord sous OFL-1.1. |
| 🟠 | ArtificialAnalysis/Tokedex | **Appel sortant par défaut** : la passerelle interroge `api.github.com` (dernière release) et `raw.githubusercontent.com` (catalogue des versions prises en charge) tant que `TOKEDEX_UPDATE_CHECK` n'est pas à `off`. Les alertes Slack partent en direct, sans le proxy défini dans l'environnement (`docs/hardening.md`). CI par tags (`actions/checkout@v7`), pas par SHA. |

## Table des trois axes

| Ressource | Problème visé | Poste/Projets | Clients GC | Collègues | Conformité | Raison clé |
|---|---|---|---|---|---|---|
| ArtificialAnalysis/Tokedex v0.1.12 | Passerelle LLM auto-hébergée : n'importe quel modèle dans Claude Code ou Codex, routage sur les benchmarks Artificial Analysis, budgets, traces | S'inspirer | Veille | S'inspirer | vigilance | MIT, sérieux sur les secrets. Mais Claude Code n'y passe qu'avec une clé API (`ANTHROPIC_AUTH_TOKEN`), donc hors de l'abonnement Max, comme `claude-code-router`, écarté le 2026-12-05. Le projet a 19 jours et 4 contributeurs, dont 2 qui font l'essentiel. En grand compte, `agentgateway` (Linux Foundation) reste devant. |

## Fiche détaillée

### Tokedex (Artificial Analysis, v0.1.12)

**Faits lus.**
- Dépôt créé le 2026-12-02, annoncé le 2026-12-03, 308 étoiles, 14 forks, 12 releases en 19 jours (v0.1.12 le 2026-12-21). TypeScript, avec SDK Python, TypeScript et Rust (npm, PyPI, crates.io) et image Docker. Chart Helm fourni.
- Le dépôt public est un **miroir d'export** d'un dépôt interne (`aa-router`) : presque toutes les PR s'intitulent « Export aa-router <sha> ». Les PR externes sont refusées (`CONTRIBUTING.md`) ; deux issues ouvertes seulement (demandes de fournisseurs).
- Contributeurs : 4, dont 2 qui portent 35 des 37 contributions. Bus factor faible, adossé à une entreprise.
- Fonctions (doc lue) :
  - une interface OpenAI Chat Completions, OpenAI Responses et Anthropic Messages pour tous les modèles : GPT ou Gemini dans Claude Code, Claude dans Codex ;
  - routeurs intégrés `aa/most-intelligent`, `aa/cheapest`, `aa/fastest`, `aa/cheapest-{30,40,50}-intelligence` ; stratégies déclaratives (`strategy.json`) qui filtrent sur l'Intelligence Index, le coût par tâche, le temps par tâche ou le prix, puis classent ; l'en-tête `x-tokedex-strategy-evidence` nomme les données lues ;
  - traces par session d'agent (requêtes, appels d'outils, part du cache), budgets et alertes, clés API par espace de travail, SSO et SCIM, export OpenTelemetry ;
  - fournisseurs : OpenAI, Anthropic, Google, Bedrock, Cohere, compatibles OpenAI, modèle local.
- Secrets (`SECURITY.md`) : clé maître stockée comme vérificateur à sens unique, identifiants des fournisseurs scellés dans `~/.tokedex/config.json`. L'installation pilotée par un agent laisse à l'humain la lecture de la clé maître et l'approbation de la connexion : l'agent ne voit ni la clé maître ni la clé du fournisseur.
- Télémétrie : le paquet `@tokedex/telemetry` est **optionnel** et n'envoie qu'à un collecteur que l'on désigne (`TOKEDEX_TELEMETRY_ENDPOINT` obligatoire) ; prompts, réponses et arguments d'outils sont exclus du schéma. Aucun envoi vers Artificial Analysis trouvé.
- Claude Code (`gateway/coding-agents.md`) : `ANTHROPIC_AUTH_TOKEN` doit contenir la clé de la passerelle et `ANTHROPIC_API_KEY` doit être vide.
- `package.json` racine : un `postinstall` existe, mais pour le développement local seulement (paquet `private`) ; le paquet publié `@tokedex/gateway` n'a pas de script d'installation (`npm view`, 2026-12-21).
- Presse (dataconomy, alphasignal, 2026-12-03 et 04) : reprend l'annonce ; catalogue de plus de 500 modèles et 100 fournisseurs. Aucun benchmark indépendant du routage.

**Conformité, cinq niveaux.**
1. Licences : MIT pour le code (racine et 14 paquets), OFL-1.1 pour deux polices embarquées. Les données de benchmark sont dans le dépôt MIT (déduit : aucune licence séparée trouvée pour `typescript/catalogue/`). Pas de module entreprise, pas d'exclusion territoriale.
2. Réseau : télémétrie optionnelle, vers son propre collecteur. Contrôle de mise à jour **actif par défaut** vers GitHub, à couper par `TOKEDEX_UPDATE_CHECK=off` en air-gap (le code prévoit ce cas : un message, puis au plus un par jour). Slack contourne le proxy.
3. Déploiement contraint : Docker, Node.js ou Kubernetes (Helm). Fournisseurs Bedrock et Google présents ; Azure Foundry non vu. Windows 11 : seule la doc client mentionne Windows (variables d'environnement) ; le serveur sous Windows n'est pas documenté (non vérifié). ZDR : dépend du fournisseur, la passerelle garde les traces chez soi.
4. Sécurité agentique : la passerelle voit tous les prompts et réponses (c'est sa fonction) et stocke les traces ; à traiter comme un composant sensible. Le README pousse une installation « collez cette consigne dans votre agent » : le partage des secrets est bien pensé, mais l'agent lance un serveur réseau sur le poste.
5. Supply-chain et maturité : 19 jours, v0.1.x, miroir sans PR externes, CI par tags. Aucun avis de sécurité. Releases protégées par un tag d'export (issue #33).

**Mécanisme différenciant.**
- Face à LiteLLM (écarté : compromissions supply-chain et CVE KEV en 2026) et à `agentgateway` (Linux Foundation, Rust, Apache-2.0) : le **routage par contrainte sur des benchmarks publics** (« le moins cher au-dessus de 40 à l'Intelligence Index »), avec le coût **par tâche** plutôt que le prix par million de jetons. C'est ce qui le distingue.
- Face à la passerelle native de Claude Code (`claude gateway`, incluse dans le binaire, OIDC, PostgreSQL, serveur Linux) : celle-ci ne sert que les modèles Claude, via Bedrock, Vertex, Foundry ou l'API. Tokedex sert tous les fournisseurs et tous les agents (Codex, OpenCode, Cursor).
- Limite du routage : l'Intelligence Index mesure des tâches générales, pas le code d'un client ; la doc le reconnaît et renvoie vers Optima, l'outil payant d'Artificial Analysis pour comparer sur ses propres tâches. Un éditeur de benchmarks qui route sur ses propres scores pousse aussi son offre : à garder en tête.

**Décisions.**
- *Perso : S'inspirer.* Brancher Claude Code dessus fait sortir de l'abonnement Max (même motif que `claude-code-router` et les routeurs appris). Deux idées à reprendre :
  - le **coût par tâche** d'Artificial Analysis comme repère de la grille modèle/effort (`CLAUDE.md`), à côté des prix par Mtok ;
  - le catalogue JSON de prix sous MIT comme source possible pour les tarifs d'`agent-cost-kit` (piste, catalogue non ouvert).
  Côté Codex, OpenCode ou Mistral Vibe, l'usage est possible avec la clé OpenRouter, mais n'apporte rien tant qu'aucun besoin de routage n'est mesuré.
- *Clients GC : Veille.* Bonne conception (MIT, secrets scellés, SSO/SCIM, budgets, OTel, pas de télémétrie cachée), mais trop jeune pour un RSSI : à revoir à la v1 ou dans trois mois. En attendant, `agentgateway` en multi-fournisseurs, la passerelle native en Claude seul.
- *Collègues : S'inspirer.* Deux points d'atelier :
  - « l'agent installe, l'humain garde les secrets » : la clé maître n'est lue que par l'humain ;
  - le routage par contrainte (« plancher de qualité, puis moins cher »), et ses limites : un benchmark général n'est pas le banc du client.

**Projets cibles.** `agent-cost-kit` (coût par tâche, source de prix), `harness-lab` (brique « passerelle » de démonstration, piste).

**Réserves.** Contrôle de mise à jour et catalogue lus partiellement. Serveur Windows non vérifié. Fréquence de mise à jour des benchmarks dans le catalogue non vérifiée.

## Clients grands comptes

- Pas de recommandation de déploiement avant v1 : projet de 19 jours, sans contributions externes.
- Si un client le teste : `TOKEDEX_UPDATE_CHECK=off`, image Docker épinglée par digest, Slack désactivé derrière un proxy, traces stockées traitées comme des données sensibles.
- Pour un parc Claude seul, la passerelle native `claude gateway` couvre l'accès par groupe d'IdP, les plafonds de dépense et l'OTLP sans composant tiers.

## Collègues

- Exemple concret de passerelle propre à montrer après le cas LiteLLM : licence MIT simple, télémétrie optionnelle vers son propre collecteur, secrets jamais exposés à l'agent.
- Exercice : lire `x-tokedex-strategy-evidence` et discuter du choix d'un modèle « au-dessus de 40 » sur un benchmark général.

## Tests proposés

Aucun. Le verdict perso ne dépend pas d'une mesure (sortie de l'abonnement Max), et le verdict client dépend de la maturité, pas d'un essai.

## Mises à jour proposées (non appliquées)

Entrée `tokedex` à ajouter, en parité, dans `synthese/bilan.json` et `synthese/donnees.json` :

```json
"tokedex": {
  "decision": "S'inspirer",
  "statut": "conclu",
  "type": "outil",
  "preuve": "analyse",
  "note": "Passerelle LLM d'Artificial Analysis (v0.1.12, 2026-12-21) : tout modèle dans Claude Code ou Codex, routage par contrainte sur l'Intelligence Index et le coût par tâche, budgets, traces. Claude Code n'y passe qu'avec une clé API, donc hors Max. 19 jours, miroir sans PR externes.",
  "verifie_le": "2026-12-21",
  "axes": {"perso_projets": "S'inspirer", "clients_gc": "Veille", "collegues": "S'inspirer"},
  "projets_cibles": ["agent-cost-kit", "harness-lab"],
  "conformite": {
    "licence": "MIT (code), OFL-1.1 (polices du tableau de bord)",
    "spdx": "MIT AND OFL-1.1",
    "risque": "vigilance",
    "note": "Télémétrie optionnelle vers son propre collecteur. Contrôle de mise à jour vers GitHub actif par défaut (TOKEDEX_UPDATE_CHECK=off). Slack hors proxy. CI par tags. Aucun GHSA au 2026-12-21."
  }
}
```

`OFL-1.1` ne figure pas dans la liste fermée de `scripts/licences_spdx.py` : l'y ajouter au rang copyleft faible (elle permet d'embarquer les polices, mais pas de les redistribuer seules sous une autre licence).

Puis : `scripts/generer_html.py`, `scripts/audit_fraicheur.py` et, si le problème « passerelle multi-fournisseurs » n'existe pas encore dans `COURT`, l'y ajouter.
