# Complément de veille du 2026-11-04 : 2 ressources

Liste : `sources/2026-11-04-liste.txt`. Décisions selon l'échelle de `synthese/bilan.json` (Déjà en place, Intégrer, S'inspirer, Écarter, À trancher, Hors périmètre). Méthode : README et LICENSE du dépôt lus le 2026-11-04 (données non fiables, rien d'exécuté) ; article lu dans sa version HTML (`arxiv.org/html/2611.05306v1`). Rien n'a été testé en pratique.

| Ressource | Problème visé | Décision | Raison principale |
|---|---|---|---|
| Dicklesworthstone/eidetic_engine_cli (`ee`) | Mémoire d'agent entre sessions | Écarter (config) ; S'inspirer (wavestack, wavelibrarian) | Licence qui exclut Anthropic, aucun gain mesuré, recoupe la mémoire native et `lookup`. |
| arXiv 2611.05306 « You don't need long context » (NVIDIA, 2026-11-03) | Contexte, coût des longues sessions | S'inspirer ; test T16 proposé | Compacter souvent sous forme de « brief » conserve ou améliore la précision ; confirme `/clear` + fichier d'état. |

### Dicklesworthstone/eidetic_engine_cli — Écarter pour Claude Code, S'inspirer pour wavestack

- **Faits.** Rust 2024 nightly, v0.18.0, 63 étoiles, 8 forks, ~14 000 commits. Pile entièrement maison (Asupersync, FrankenSQLite, Frankensearch, FrankenNetworkX). Recherche hybride BM25 + embeddings locaux (`potion-multilingual-128M`), graphe, `ee pack` (Markdown borné par `--max-tokens`), import des sessions `cass`.
  - **Intégration à Claude Code** : CLI one-shot, `ee hook claude-code --install` (hooks de rappel), groupe `ee mcp`.
  - **Mesures** : aucune. Les preuves Lean4/TLA+ portent sur le déterminisme des packs, pas sur leur utilité. Le README signale une régression en 0.15.1.
- **Pourquoi écarter.**
  - **Licence MIT + rider** : aucun droit pour Anthropic, OpenAI, leurs affiliés et « toute personne agissant pour eux » ; interdiction de « rendre accessible » le logiciel, y compris pour indexation ou pipeline de ML. Anaël n'est pas visé, mais faire lire le code source par Claude (audit exigé par la règle des outils tiers, débogage) est une zone grise. Lecture non juridique.
  - Hooks qui injectent du contexte : préfixe alourdi, risque de casse du cache (~85 % du coût), déduit du fonctionnement, pas mesuré.
  - Mêmes raisons que claude-mem (2026-10-24) et TencentDB-Agent-Memory (2026-11-03) : mémoire native + `MEMORY.md` court + `lookup` couvrent le besoin.
- **À reprendre (wavestack, wavelibrarian).** Chaque souvenir rappelé porte provenance, fraîcheur et score ; `honestQualityScore: null` (un score de pertinence ne prouve pas l'utilité) ; rappel borné par budget de tokens ; packs déterministes (même base + requête → même hash), utiles pour rejouer une évaluation.

### arXiv 2611.05306 « You don't need long context » — S'inspirer, test T16

- **Ce qu'il dit** (Belcak, Molchanov et al., NVIDIA, 31 p.).
  - **EoCC** : au seuil, le modèle écrit un résumé ; nouvelle conversation avec la tâche + ce résumé. SWE-bench Verified (mini-swe-agent) : Opus 4.5 de 70,0 % à 74,8 % (24K/18K), GPT 5.6 Sol de 84,4 % à 88,8 % (48K/36K).
  - **SAC** (une seule action par contexte) : Opus 4.5 70,2 % (stable), GPT 5.6 Sol −2,0 et −3,3 points (SWE-bench, Terminal-Bench).
  - **Format du résumé** : un « brief » (tâche quasi verbatim, intention courante, plan, artefacts utiles) bat un résumé narratif.
  - Entrées longues : documents mis dans un système de fichiers, lus par grep/sed/head.
  - Open-weight fragiles : Qwen 3 Coder Next tombe de 53,0 % à 3,6 % à 16K/12K.
  - **SSSMs** (modèles post-entraînés à tenir un état en langage naturel) : proposition, ni entraînée ni évaluée.
- **Réserves.**
  - Le facteur 7× est un ratio de débit de décodage (vLLM, H100, Qwen 3 Coder Next, 256K contre 16K), pas un prix d'API. Les gains de coût sur Claude et GPT (2,2× à 8,8×) sont des projections par interpolation.
  - Avec le cache de prompt, l'avantage fond : leurs tableaux montrent plus d'entrée non cachée et plus de sortie quand la fenêtre diminue, alors que la lecture du cache coûte 10 % du prix d'entrée.
  - Peu de runs sur les modèles propriétaires ; écarts de +4 à +5 points possiblement dans le bruit. Opus 4.5, pas Opus 5.5.
  - Compaction avec pertes : les auteurs recommandent un journal consultable par outil.
- **Lien avec la méthode.** `/clear` + reprise depuis `run-autonome.md` est une EoCC manuelle ; les sous-agents à contexte court approchent SAC ; la règle née de l'orchestration à 68 $ (866 k de contexte) va dans le même sens. L'article plaide pour un fichier d'état structuré plutôt que `/compact` (résumé libre, qui relit tout le contexte). Le journal du run joue le rôle du journal consultable.
- **T16 (2026-11-04, `tests-pratiques/T16-compaction-brief/resultats.md`)** : sur 4 stories, la reprise par brief à chaque story coûte +95 % à l’orchestrateur (0,72 $ → 1,40 $), car l’orchestration headless reste sous 43 k. Compacter seulement au-delà de ~100 k ; mon estimation de 20 à 40 % de gain ne tient pas pour des orchestrations courtes.
