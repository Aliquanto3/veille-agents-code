# T18 SkillEvaluator (chevauchement et validation des skills) : protocole

Proposé le 2026-11-14, **à valider par Anaël** (budget ≤ 1,50 $). Source : `synthese/complement-2026-11-14.md`.

## Question
SkillEvaluator trouve-t-il, sur tes skills, des défauts réels que tes contrôles actuels ne voient pas ?
1. Étage 1 (validation, sans LLM) : apporte-t-il quelque chose de plus que SkillSpector `--no-llm`, que tu passes déjà ?
2. Étage 2 (déduplication) : signale-t-il des chevauchements réels entre les descriptions des 29 skills BMAD et de celles d'agent-cost-kit ? Ni `claude plugin eval` (comportement avec et sans plugin) ni `/skill-doctor` (usage et coût de contexte) ne mesurent ce point.

L'étage 3 (évaluation réelle sous Docker) est hors du test : T7 et le banc de rejeu font déjà la mesure avec et sans skill.

## Outil examiné
- NVIDIA/SkillEvaluator v0.9.0 du 2026-11-13, commit `b78d14618a694dec84bc9601468f8f711df5cab3`, Apache-2.0.
- **Lu : des extraits du README seulement** (table des trois étages, commandes, mention des frais) et l'arborescence filtrée. Le code source, `docs/configuration.mdx` et `docs/tier3-live-evaluation.mdx` ne sont pas lus. Support Windows non mentionné.
- Usage en CLI seulement : sa skill (`skills/skillevaluator/SKILL.md`) n'est pas installée dans Claude Code, donc pas de SkillSpector sur elle à ce stade.
- L'étage 1 télécharge des versions épinglées de SkillSpector et de Gitleaks : à lire avant de le laisser faire (source, vérification d'empreinte).

## Phase 0 : faisabilité (0 $ de LLM)
1. Lire `docs/configuration.mdx`, le code de l'étage 1 (téléchargement des scanners) et celui de l'étage 2 (ce qui part chez le fournisseur, fournisseurs acceptés : un point d'accès compatible OpenAI comme OpenRouter convient-il, ou des embeddings locaux par Ollama ?).
2. Installer dans le scratchpad, au commit épinglé (`uv`, environnement isolé), sous Windows natif. En cas d'échec, noter l'erreur et s'arrêter : pas de WSL pour ce test.
3. `skillevaluator tier1 --no-llm` sur 2 skills : une du kit, une de BMAD. Relever la durée et la forme du rapport.

Arrêt si l'outil ne tourne pas sous Windows natif, ou si l'étage 2 exige une clé que tu n'as pas (NVIDIA Build) sans alternative.

## Phase 1 : mesure (≤ 1,50 $)
- **Étage 1** sur toutes les skills d'agent-cost-kit et 10 skills BMAD tirées au hasard (graine fixée). Témoin : SkillSpector `--no-llm` sur les mêmes. Chaque constat propre à SkillEvaluator est relu et classé réel ou faux positif.
- **Étage 2** avec `--catalog` sur l'ensemble des skills publiques (kit + BMAD), si la phase 0 a trouvé un fournisseur acceptable. Les 10 paires les mieux classées sont notées par Anaël à l'aveugle, mêlées à 10 paires tirées au hasard : « ces deux skills se marchent-elles dessus ? » oui ou non.

## Mesures
- Étage 1 : nombre de constats réels absents du témoin ; taux de faux positifs ; durée.
- Étage 2 : part de « oui » parmi les 10 paires signalées contre les 10 paires au hasard ; coût.
- **Critère fixé avant les runs.**
  - Étage 1 retenu comme contrôle de CI du kit s'il donne **au moins 2 constats réels** absents du témoin, avec **moins de la moitié** de faux positifs, en moins de 60 s. Sinon écarté : SkillSpector suffit.
  - Étage 2 retenu comme contrôle ponctuel (avant d'ajouter une skill) si **au moins 5 des 10** paires signalées sont jugées réelles et **au plus 2 des 10** paires au hasard. Sinon écarté.

## Garde-fous
- Seulement des skills publiques (kit, BMAD) : aucune skill privée ni chemin local envoyé à un fournisseur.
- Rien d'installé hors du scratchpad ; pas de Docker, pas d'étage 3 ; pas de clé nouvelle créée sans accord.
- Arrêt si le cumul dépasse 1,50 $.
