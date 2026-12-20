# Plan d'action : mémoire des agents (audit du 2026-11-14)

Plan validé par Anaël le 2026-11-14. Ordre retenu : étapes 1, 2, 3, puis 5, puis 4, 6 et 7.
Cadrage fait sur Fable ; l'exécution se fait sur des modèles moins chers (Opus 5.5 pour orchestrer, chaîne agent-cost-kit pour les stories).

## Cadre

- 2 PC personnels ou plus, tous avec accès aux dépôts privés (configuration multi-PC, données de pilotage).
- Ouverture de `pilotage-projets` à d'autres développeurs : hypothèse lointaine. Ne rien construire pour, ne rien fermer.
- Livrables visés : une mesure publiée (LibrarianBench), une note de synthèse client, un démonstrateur de second brain d'équipe.
- Veille personnelle : aujourd'hui un serveur Discord privé à canaux thématiques ; alternative plus privée souhaitée, avec dépôt d'un lien depuis le téléphone en un geste.

## Constats (relevés sur DESKTOP-KLVANIL le 2026-11-14)

| # | Constat | Preuve |
|---|---|---|
| 1 | La mémoire ne se synchronise plus entre PC | Dernière sauvegarde `memoire/` du dépôt privé de configuration le 2026-10-25 ; 23 fichiers de mémoire sur 92 modifiés depuis ; `sync.ps1 sauver` est manuel |
| 2 | Mémoire en double pour les projets renommés | `~/.claude/projects/…-wavelibrarian/memory` (5 fichiers) et `…-librarian-bench/memory` (6) ; même chose pour wavestack, wavelocalai, wavedevsecops, WaveEval ; `memoire/` du dépôt privé de configuration porte les anciens noms |
| 3 | Mémoires périmées, pas d'élagage | Racine : « Sync skills claude.ai à remettre à false » alors que `syncClaudeAiSkills` est `false` ; librarian-bench : « v0.3.0 attend la recette » alors que v0.3.1 est fusionnée |
| 4 | Modèle par défaut `fable` dans `settings.json` | Voulu pour le cadrage seulement ; à remettre sur Opus 5.5 |
| 5 | La note de reprise ne revient pas à l'agent | `pilotage/hooks/cycle.py` : `SessionStart` injecte `regle-marqueur.md` et les messages de la boîte, pas la dernière note ; note bornée à 300 caractères |
| 6 | Hors run BMAD : ni fichier d'état de reprise, ni journal de décisions, ni hook `PreCompact` | `settings.json` : hooks SessionStart, UserPromptSubmit, Stop, Notification, SessionEnd seulement |
| 7 | Marketplaces `agent-cost-kit` et `claude-code-mods` en `autoUpdate: true` | Pas un écart : voulu par Anaël tant qu'il travaille seul, pour avoir partout sa dernière version. À revoir seulement si d'autres développeurs arrivent (kits à version figée du démonstrateur, étape 6) |
| 8 | Pas de page de reporting dans `pilotage-projets` | Les données existent (inventaire, statuts, notes de reprise) |

À part : `pilotage-projets` a des modifications non commitées (`.gitignore`, sprint status, spec 6-4, `.claude/`).

## Étapes

### 1. Mémoire entre PC (environ 1 h)
- Vérifier d'abord dans la doc (https://code.claude.com/docs/en/memory) et par un test que `autoMemoryDirectory` existe, à quel niveau de réglages il s'accepte, et s'il vaut pour tous les projets ou par projet. L'information vient d'un sous-agent de recherche, pas d'une lecture directe.
- S'il convient : le pointer vers un dépôt git privé (ou `memoire/` du dépôt privé de configuration), poussé par la tâche planifiée de pilotage ou par `SessionEnd`. Sinon : rendre `sync.ps1 sauver` automatique.
- Fusionner les doublons de renommage, renommer les dossiers de `memoire/` du dépôt privé de configuration.
- Fait quand : une mémoire écrite sur un PC est lisible sur l'autre sans geste manuel.

### 2. Élagage (30 min, puis mensuel)
- Passer les 92 fichiers en revue : supprimer les périmés, dater les faits, garder les `MEMORY.md` courts.
- Remettre le modèle par défaut sur Opus 5.5.

### 3. Boucle de reprise (2 à 3 stories dans `pilotage-projets`)
- Réinjecter la dernière note de reprise du projet au `SessionStart` (sortie de hook plafonnée à 10 000 caractères).
- Hook `PreCompact` : consigne de garder décisions, fichiers touchés et prochaine action.
- Fichier d'état court par dépôt pour le travail hors run (prochaine action, branche, blocages, sources explorées ou non), et convention de journal de décisions en ajout seul.
- Garder le cadrage par nonce et le filtre de secrets pour tout texte réinjecté.

### 5. Mesure publiée (LibrarianBench)
- `pageindex` et `llm_wiki` existent déjà dans `src/librarian_bench/architectures/`.
- Ajouter un scénario de mise à jour incrémentale sur un corpus de documentation de projet : appels de modèle et coût par document modifié, puis qualité des réponses après mise à jour. Comparer à `bm25_only` et à `agentic`.
- Hypothèse à tester, venue du collègue : la navigation d'index coûte bien moins à maintenir qu'un LLM Wiki, à qualité égale.

### 4. Reporting hebdomadaire (1 story dans `pilotage-projets`)
- Page générée depuis les données de pilotage, sans appel de modèle.

### 6. Note client et démonstrateur
- Note : tirée de cet audit et de la mesure de l'étape 5.
- Démonstrateur : `pilotage-projets` avec le reporting et des kits à version figée.

### 7. Veille hors Discord
- Pas encore de recherche faite. La chaîne aval existe (`sources/`, `/veille-liens`, `scripts/deja_vu.py`) ; il manque le dépôt d'un lien depuis le téléphone.

## Sources de l'audit

Lues par un sous-agent le 2026-11-14 : claude-obsidian, SoMem (arXiv 2611.11929, résumé seul), PageIndex, gabarit Daurios (CC BY-NC), Memorilla (arXiv 2610.21375), trekker, eidetic_engine_cli, TencentDB-Agent-Memory, gist LLM Wiki de Karpathy et ses critiques, doc Claude Code (mémoire, sessions, hooks, Remote Control).
Non lues : la méthode d'Eliott Meunier (sa page d'accueil n'en dit rien), le PDF de SoMem, la fin de la page hooks.
Écartés : Memorilla (poids ouverts, GPU 80 Go), proxy Tencent (voit tout le trafic modèle), `ee` (un mainteneur, CI coupée), gabarit Daurios (usage commercial interdit), claude-obsidian (n'écrit pas sous Windows natif).
