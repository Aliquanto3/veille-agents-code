# Run autonome — pistes de la veille concurrentielle du 2026-12-20

Source : `docs/veille-concurrence-2026-12-20.md` (section « Pistes d'inspiration »). Plan validé par Anaël le 2026-12-20.

## Périmètre

| Périmètre | Epics | Note |
|---|---|---|
| Dans le run | Epics 1 à 6 | Une story par piste ; piste 1 en deux stories (script, premier passage) |

Au plus 2 stories en développement à la fois

## Sprint 1 — Pistes d'inspiration

| Vague | Stories en parallèle | Après |
|---|---|---|
| V0 | C1 | |
| V1 | 1.1 · 6.1 | C1 |
| V2 | 1.2 | 1.1 |
| V3 | 2.1 | 1.2 |
| V4 | 5.1 | 2.1 |
| V5 | 3.1 | 5.1 |
| V6 | 4.1 | 3.1 |

Dépendances : 1.2 ← 1.1 ; 2.1 ← 1.2 ; 5.1 ← 2.1 ; 3.1 ← 5.1 ; 4.1 ← 3.1

## Décisions

- C1 : tag `v0.3.0` annoté sur 29a0ab9 et release GitHub (la version était annoncée sans tag).
- Kit de coût installé dans la PR 1.1.
- Piste 4 : option A (badge « Implémenté » automatique là où un test pratique sert de démo, 5 fiches pilotes, modèle de fiche).
- Piste 1 : balayage lancé à la main, étape de la contre-expertise mensuelle ; seuil 500 étoiles réglable.
- Piste 1 premier passage : ccusage, CodeBurn, cost-xray, Token Optimizer, claude-devtools, caveman.
- Piste 5 : configuration exacte seulement, sinon « non classé » ; pas d'écriture dans `tests-pratiques/PLAN.md` (modifié par une autre session).
- Tests : dossier `tests/` lancé par `uv run --no-project --with pytest python -I -m pytest -q` ; pas de CI dans le dépôt, suite complète locale après chaque fusion.
- Ne jamais toucher `tests-pratiques/PLAN.md`, `tests-pratiques/T22-ocria-nano/resultats.md`, `tests-pratiques/T23-contexte-fixe/` (autre session).

## Journal

- 2026-12-20 17:18 · C1 · décision · main poussé (15 commits), tag v0.3.0 et release publiés · 29a0ab9
- 2026-12-20 17:20 · C1 · décision · kit de coût (contrôle rapide, REVIEW.md) commité sur piste-1-1-balayage · 22489b4
- 2026-12-20 17:20 · 1.1 · dev · lancé · 
- 2026-12-20 17:20 · 6.1 · dev · lancé · 
- 2026-12-20 17:22 · 6.1 · dev · fini (7 tests ; rapport de 7921 lignes et 51 recoupements, trop bruyant, à resserrer en revue) · 8484c18
- 2026-12-20 17:23 · 6.1 · second-avis · 1 high (llms vide écrase l'état), 3 medium (changelog vide silencieux, tests, recoupement bruyant) · 8484c18
- 2026-12-20 17:23 · 6.1 · review · lancée (avec rapport compact et recoupement resserré) · 
- 2026-12-20 17:24 · 1.1 · dev · fini puis renvoyé (477 URL, topics trop génériques ; « Recently Added » est une image) : recherche par paires de topics par projet, seuil 200, source awesome par données datées · f5a93b2
- 2026-12-20 17:29 · 6.1 · review · passe 1 : 4 Important corrigés (état écrasé, sources illisibles, tests, recoupement) ; rapport 7921 → 44 lignes, 21 nouveautés recoupées · 9e30d41
- 2026-12-20 17:30 · 6.1 · review · passe 2 : 1 Important corrigé (ids de recoupement inconnus signalés) · d8ba769
- 2026-12-20 17:30 · 6.1 · fusion · PR #1 MERGED · 6c81667
- 2026-12-20 17:39 · 1.1 · décision · paires par rareté ratent CodeBurn/ccusage : fichier data/balayage.json (mots-clés + paires explicites par projet public), paires auto en complément · 72410b2
- 2026-12-20 17:54 · 1.1 · dev · fini (110 URL ; 5 concurrents sur 6 trouvés, caveman absent par instabilité de la recherche GitHub) · c3f6040
- 2026-12-20 17:54 · 1.1 · décision · fusion de origin/main dans la branche (conflits AGENTS/README résolus, points 6 et 7) · 2076053
- 2026-12-20 17:56 · 1.1 · second-avis · 1 high (balayage-*.txt compté comme trace par la CLI deja_vu), 1 medium (test), 5 low · 2076053
- 2026-12-20 17:56 · 1.1 · review · lancée · 
- 2026-12-20 17:57 · 1.2 · dev · lancé (Opus : verdicts qui fondent des décisions) · 
- 2026-12-20 18:02 · 1.1 · review · passe 1 : 2 Important corrigés (exclusion balayage-*.txt dans deja_vu, tests), 4 low corrigés ; passe 2 lancée · fe4f771
- 2026-12-20 18:06 · 1.1 · review · passe 2 : 0 Important · fe4f771
- 2026-12-20 18:06 · 1.1 · fusion · PR #2 MERGED ; suite complète sur main : 52 passed · 248edf6
- 2026-12-20 18:08 · 1.2 · dev · fini (token-optimizer bloquant PolyForm NC, caveman à trancher) · 446e8c2
- 2026-12-20 18:12 · 1.2 · second-avis · 2 medium (verdicts token-optimizer incohérents, alerte caveman absente), licences confirmées par gh api · 0471523
- 2026-12-20 18:12 · 1.2 · review · lancée · 
- 2026-12-20 18:15 · 1.2 · review · passe 1 : 3 Important corrigés (axe collègues token-optimizer, alerte caveman, étiquette balayage), 2 écartés (convention radar) ; passe 2 (Sonnet, mécanique) lancée · 94dca2a
- 2026-12-20 18:17 · 1.2 · review · passe 2 : 0 constat · 94dca2a
- 2026-12-20 18:17 · 1.2 · fusion · PR #3 MERGED · 1356a75
- 2026-12-20 18:18 · 2.1 · dev · lancé · 
- 2026-12-20 18:27 · 2.1 · dev · fini (186 typés, SPDX normalisés, 5 contradictions de licence signalées, 11 filtres) · ed0150b
- 2026-12-20 18:27 · 5.1 · décision · données Terminal-Bench collectées (TB 4.1 : 3 configurations classées sur 12, effort max contre medium maison : comparaison indicative) · 
- 2026-12-20 18:33 · 2.1 · second-avis · 3 medium (SPDX permissif masquant une partie restrictive, deepakkamboj, validation au format seul), 4 low · ed0150b
- 2026-12-20 18:33 · 2.1 · review · lancée · 
- 2026-12-20 18:34 · 3.1 · décision · fiche courte rédigée (historique reconstruit depuis git log de bilan.json, échelles ordonnées) · 
- 2026-12-20 18:34 · 4.1 · décision · fiche courte rédigée ; 5 fiches pilotes : skill-creator, contexte-fixe, otel, mutation, playwright-mcp (risque ok, démontrables sous Windows) · 
- 2026-12-20 18:42 · 2.1 · review · passe 1 : 3 Important corrigés (expressions SPDX + rang de restriction, liste fermée, deepakkamboj), 15 spdx changés, 3 types ; passe 2 lancée · c3f5849
- 2026-12-20 18:45 · 2.1 · review · passe 2 : 0 Important, 2 Nit corrigés (termes restrictifs en toutes lettres, tests du parseur) · aeccc8c
- 2026-12-20 18:45 · 2.1 · fusion · PR #4 MERGED ; suite complète à mi-parcours sur main · 32ace5c
- 2026-12-20 18:45 · 5.1 · dev · lancé · 
- 2026-12-20 18:49 · 5.1 · dev · fini (141 tests) · 56cbd0e
- 2026-12-20 18:50 · 5.1 · second-avis · 3 medium (libellé plus proche faux, égalités entre versions, arrondi avant comparaison), 4 low · 56cbd0e
- 2026-12-20 18:50 · 5.1 · review · lancée · 
- 2026-12-20 18:53 · 5.1 · review · passe 1 : 3 Important + 4 Nit corrigés (150 tests) ; passe 2 (Sonnet) lancée · 60b646c
- 2026-12-20 18:55 · 5.1 · review · passe 2 : 0 constat · 60b646c
- 2026-12-20 18:55 · 5.1 · fusion · PR #5 MERGED · 924ea4e
- 2026-12-20 18:56 · 3.1 · dev · lancé (fiche commitée sur la branche) · a3f1b90
- 2026-12-20 18:56 · 4.1 · dev · lancé, partie A (modèle et 5 fiches demos/, sans generer_html.py) en parallèle de 3.1 ; partie B après fusion de 3.1 · e1fb789
- 2026-12-20 19:00 · 4.1 · décision · partie A finie (5 fiches, 157 tests) ; skill-creator sans test qui le mesure (T7 compare des skills de design) : remplacé par natif-memoire (T3) · 2eb9591
- 2026-12-20 19:02 · 3.1 · dev · fini (27 versions, 24 mouvements perso, 4 clients, 0 collègues ; 175 tests) · 4f97820
- 2026-12-20 19:02 · 4.1 · dev · partie A retouchée (natif-memoire, T3) · 9686f09
- 2026-12-20 19:05 · 3.1 · second-avis · 1 medium (valeur mal orthographiée = fausse marque), 6 low (first-parent, nouveau à tort, fraîcheur de l'historique, tests) · 4f97820
- 2026-12-20 19:05 · 3.1 · review · lancée · 
- 2026-12-20 19:09 · 3.1 · review · passe 1 : 1 Important low (first-parent) + 6 Nit corrigés ; pas de passe 2 (aucun Important medium/high) · 3551a41
- 2026-12-20 19:09 · 3.1 · fusion · PR #6 MERGED · e7dd315
- 2026-12-20 19:10 · 4.1 · dev · partie B lancée (badge Implémenté) après fusion de main dans la branche · 3b33b01
- 2026-12-20 19:12 · 4.1 · dev · partie B finie (21 badgés : 5 par fiche, 16 par test ; 210 tests) · 8b62a72
- 2026-12-20 19:15 · 4.1 · second-avis · 1 high (badge sur risque bloquant), 4 medium (13 badges par test sur 16 non justifiés, lien T8 élargi, durée mutation fausse) · 8b62a72
- 2026-12-20 19:15 · 4.1 · décision · badge par test sur liste d'autorisation justifiée (3 outils), jamais sur risque bloquant · 
- 2026-12-20 19:15 · 4.1 · review · lancée · 
- 2026-12-20 19:21 · 4.1 · review · passe 1 : 3 Important corrigés (liste d'autorisation, suffixes, durée mutation), 6 Nit ; 8 badges ; passe 2 (Sonnet) lancée · d524369
- 2026-12-20 19:22 · 4.1 · review · passe 2 : 0 constat · d524369
- 2026-12-20 19:22 · 4.1 · fusion · PR #7 MERGED ; suite complète finale sur main · 9dce958
- 2026-12-20 19:23 · C1 · décision · version 0.4.0 (pyproject, uv.lock, README) et état du run dans la PR de release · 
- 2026-12-20 · C1 · décision · tag v0.4.0 et release publiés · 25c53e9
- 2026-12-20 · C1 · fusion · PR #9 MERGED (quatre notes du bilan corrigées, verdicts inchangés) · 5522624
- 2026-12-20 20:24 · C1 · décision · branches de story fusionnées supprimées sur GitHub · 
