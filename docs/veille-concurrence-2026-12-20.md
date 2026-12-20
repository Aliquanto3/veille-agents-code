<!-- Veille concurrentielle du 2026-12-20, faite depuis la recherche par topic GitHub et le web. Synthèse des dix projets : https://claude.ai/artifact/V3WtjaFGqRpjUdtVXCkREA -->

# veille-agents-code

**Objectif initial** : une veille outillée sur les agents de code (et l'architecture agentique, l'AI4SDLC, le RAG, l'évaluation, les petits modèles locaux). Chaque outil y est jugé sur trois axes indépendants (poste et projets d'Anaël, clients Grands Comptes contraints, montée en compétence des collègues consultants), passe une vérification sécurité et licences en 5 niveaux et peut être confronté à des tests pratiques. Public : Anaël d'abord, puis ses collègues et, indirectement, ses clients.
**Topics étudiés** : claude-code, coding-agents.

Note de tri : ces deux topics regroupent surtout des outils, pas des veilles. Les vrais concurrents sont les **sources de recommandation** que lirait le même public : radars d'entreprise, listes curées, guides de bonnes pratiques et classements de benchmarks. Aucun n'est abandonné : best-sdd-tools a son dernier commit le 2026-11-14, tous les autres en décembre 2026.

## Concurrents principaux

| Concurrent (lien) | Type / maturité (étoiles, dernière activité) | Features | Fond technique | Interface |
|---|---|---|---|---|
| [Thoughtworks Technology Radar](https://www.thoughtworks.com/radar) | Radar d'entreprise, publié par éditions numérotées depuis des années ; Claude Code en « Trial » en nov. 2025, puis en « Adopt » en avril 2026 | Verdict en 4 anneaux (Adopt, Trial, Assess, Hold) par « blip » : outils, techniques (sous-agents pour gérer le contexte, exécution en bac à sable), plateformes, langages | Avis collégial de praticiens en mission chez des clients, donc proche de l'axe Grands Comptes ; pas de mesure chiffrée ; les anciens blips ne sont pas revus en continu | Site interactif et archive par volume ; chaque blip montre son **historique de déplacements** et signale quand il n'est plus dans l'édition courante |
| [awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | Liste curée, ~60 k étoiles, actif (2026-12-20) | Catégories fines (Usage & Cost, Status Lines, Mods, Security, Agent Orchestration, SDLC…), section « Recently Added », échantillon de projets GitHub | Sélection manuelle, sans note ni test | Un seul README, table des matières générée, très consulté : c'est là que le public découvre les outils |
| [claude-code-best-practice](https://github.com/shanraisshan/claude-code-best-practice) | Guide communautaire, ~74 k étoiles, actif (2026-12-20) | Table des fonctions natives de Claude Code avec badges « Best Practice » et « Implemented », rubrique « Hot » pour les bêtas, 84 astuces, rapports comparatifs, workflows d'orchestration | Chaque pratique est **implémentée dans le dépôt** (commandes, hooks, agents d'exemple) ; s'appuie sur la doc officielle et sur les messages de l'équipe Claude Code | Badges cliquables, démos prêtes à copier : un format de transmission proche de l'axe « collègues » |
| [awesome-ai-tokenomics](https://github.com/QuesmaOrg/awesome-ai-tokenomics) | Liste curée, 229 étoiles, active (2026-12-20) | Taxonomie Monitor / Optimize / Govern / Understand (budgets, refacturation, FinOps, gouvernance) | Classement par problème plutôt que par outil | **Badge par entrée** : type (outil, papier) et licence quand elle est connue |
| [best-sdd-tools](https://github.com/EfimSafonov/best-sdd-tools) | Liste opinionée, 515 étoiles, dernier commit 2026-11-14 | Outils de développement piloté par spécification : plateformes, boîtes à outils, méthodes d'agents, IDE, standards | **Barre d'inclusion publiée** : produit établi d'un éditeur connu, ou projet open source à 10 k étoiles ou plus et maintenu ; le reste va dans « Related » | Court (95 lignes), lisible en 2 minutes |
| [Terminal-Bench](https://www.tbench.ai/leaderboard/terminal-bench/2.1) et ses agrégateurs ([morphllm](https://www.morphllm.com/ai-coding-agent), [vals.ai](https://www.vals.ai/content/best-ai-for-coding)) | Benchmark public (Stanford, Laude Institute), versions 2.1 puis 4.1 | Classe des couples **harnais + modèle** sur des tâches en terminal ; les agrégateurs y ajoutent le prix | Taux de réussite avec intervalle de confiance à 95 % ; versions successives contre la triche ; les chiffres d'une même configuration diffèrent selon la source et la date | Classement web ; un écart de moins de 3 points y compte comme une égalité |

## Ce qui distingue déjà le projet

- **Trois axes indépendants**, dont « clients contraints » (air-gap, RGPD, DORA, EU AI Act, ZDR) : aucun concurrent ne juge un outil selon le contexte où il sera déployé. Thoughtworks s'en approche, mais rend un seul verdict.
- **Une vérification sécurité et licences en 5 niveaux** et des alertes actives : seules les listes donnent parfois la licence, sans alerte.
- **Des tests pratiques avec critères fixés d'avance** (T1 à T21, banc de rejeu avec intervalles de confiance) : les listes ne testent rien, Thoughtworks ne chiffre rien, et Terminal-Bench ne mesure pas ce qu'un outil apporte dans un vrai dépôt sous Windows.
- **Une contre-expertise en aveugle par un second harnais** (Antigravity) et un audit de fraîcheur (`audit_fraicheur.py`, alerte au-delà de 45 jours) : propre au projet.
- **Des verdicts sourcés** (lu, déduit, mesuré) et une trace des rejets argumentés : par exemple rtk écarté pour environ 2,7 % de gain.

**Recoupements avec Claude Code natif** : aucune fonction native ne fait de veille. En revanche, la doc officielle évolue vite : la page « Manage costs » a ajouté en v2.1.251 à 2.1.305 l'attribution par skill et sous-agent dans `/usage`, des recommandations, la touche `f` et la ligne « Prompt cache ». La section « écarts Claude Code » du guide pédagogique risque donc de vieillir plus vite que les fiches d'outils.

**Écart de version repéré** : le README et `pyproject.toml` annoncent la 0.3.0, mais le dernier tag est `v0.2.0`. La release v0.3.0 manque, alors que le dépôt porte le topic `ai-portfolio`.

**Trou de couverture repéré** : `synthese/bilan.json` ne contient ni ccusage, ni CodeBurn, ni cost-xray, ni Token Optimizer, ni claude-devtools, ni caveman. Ce sont les concurrents directs d'agent-cost-kit (voir l'autre fiche), cités dans les topics et listes ci-dessus.

## Pistes d'inspiration

Classées par rapport gain / effort, du meilleur au moins bon.

1. **Balayage de couverture par topics et listes curées** : un script qui interroge chaque mois `gh search repos --topic <topic> --sort stars` pour les topics des projets d'Anaël, ainsi que la section « Recently Added » d'awesome-claude-code. Il passe le résultat à `deja_vu.py` et sort les outils jamais examinés au-dessus d'un seuil d'étoiles. Sources : awesome-claude-code, topics GitHub. Gain : on n'oublie plus un concurrent direct d'un projet d'Anaël (cas actuel des outils de coût), ce qui sert l'axe « poste et projets ». Effort **S** (`collecter_depots.py` existe déjà).
2. **Barre d'inclusion et badges visibles dans la page HTML** : publier en tête de page les critères d'entrée et de sortie d'un outil, et ajouter à chaque ligne un badge type + licence SPDX + niveau de conformité. Sources : best-sdd-tools (barre d'inclusion), awesome-ai-tokenomics (badges). Gain : un collègue ou un client comprend en 10 secondes pourquoi un outil est là et s'il est utilisable en contexte contraint. Effort **S**.
3. **Historique des déplacements de verdict** : pour chaque outil et chaque axe, afficher « nouveau », « monté de S'inspirer à Intégrer le … », ou « plus réévalué depuis la vague X », sur le modèle des blips. Source : Thoughtworks Radar. Gain : on voit la tendance, pas seulement l'état, ce qui est utile pour conseiller un client sur la maturité d'un outil. Effort **M** (les vagues et les contre-expertises datées fournissent les données).
4. **Fiches « Implémenté » pour l'axe collègues** : pour chaque verdict « Adopter/Intégrer » sur l'axe collègues, une mini-démo reproductible dans le dépôt (commande, hook ou réglage, avec le résultat attendu) liée depuis la page. Source : claude-code-best-practice (badge Implemented). Gain : la veille devient un support d'atelier prêt à l'emploi, ce qui sert directement le 3ᵉ axe. Effort **M**.
5. **Recaler les tests sur les classements publics** : pour chaque harnais ou modèle testé, citer son score Terminal-Bench (version, date, intervalle) à côté du résultat maison. Garder la règle « moins de 3 points d'écart = égalité ». Source : Terminal-Bench. Gain : situe les mesures locales dans l'état de l'art et désamorce les chiffres marketing des éditeurs. Effort **S**.
6. **Veille ciblée sur les changements de la doc Claude Code** : suivre `code.claude.com/docs/llms.txt` ou le changelog à chaque vague et lister les fonctions natives qui rendent un outil tiers ou une règle redondants (par exemple `/usage` face aux compteurs de coût). Source : Claude Code natif. Gain : l'axe « poste » reste juste, car une partie des verdicts « Intégrer » peut devenir caduque à chaque version. Effort **S**.

## Sources

- https://www.thoughtworks.com/radar/tools/claude-code et https://www.thoughtworks.com/radar
- https://github.com/hesreallyhim/awesome-claude-code
- https://github.com/shanraisshan/claude-code-best-practice
- https://github.com/QuesmaOrg/awesome-ai-tokenomics
- https://github.com/EfimSafonov/best-sdd-tools
- https://www.tbench.ai/leaderboard/terminal-bench/2.1, https://www.morphllm.com/ai-coding-agent, https://www.vals.ai/content/best-ai-for-coding
- https://code.claude.com/docs/en/costs
- `gh search repos --topic claude-code|coding-agents --sort stars` (2026-12-20)
- Dépôt local `veille-agents-code` (README, `docs/methode-veille-sota.md`, `synthese/bilan.json`, tags git)
