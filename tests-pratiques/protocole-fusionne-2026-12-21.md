# Protocole fusionné du 2026-12-21 : T25, kit 0.39.0 et emprunts de caliper

Point d'entrée unique pour la prochaine ouverture de Claude Code. Il assemble trois travaux faits le 2026-12-21 dans des sessions séparées :

| Source | Où | État au 2026-12-21 |
|---|---|---|
| Protocole T25, skills qui font écrire moins (ponytail, Chisle) | `tests-pratiques/T25-moins-ecrire/protocole.md` | sur main (PR #12), validé par Anaël, rien de lancé |
| Spec 0.39.0 du kit : quotas en direct, rétention, cache principal, Copilot et Kilo Code, export OTLP | dépôt `agent-cost-kit`, `docs/spec-0.39.0.md` sur la branche locale `docs/spec-0.39.0` (commit d5f4ba1, worktree `_worktrees/docs/spec-0.39.0`) | validée par Anaël, **ni poussée ni en PR** |
| Complément « inspiration pour la mesure » (caliper, awesome-ai-tokenomics, papiers) | `synthese/complement-2026-12-21-inspiration-mesure.md` | PR #13 ouverte |
| Complément « moniteurs d'usage », d'où vient la spec 0.39.0 | `synthese/complement-2026-12-21-moniteurs-usage.md` | PR #14 ouverte |

Chaque étape se lance dans **sa propre session**, avec le prompt donné ci-dessous : le contexte reste court et chaque session peut être relue à part. Ce fichier sert d'état : cocher chaque étape et noter la date, le coût et le commit.

## Objectifs

1. **Baisser le coût d'une story sur le levier qui reste.** T1 et T24 l'ont montré : réduire ce que l'agent lit rapporte peu, et réécrire l'historique coûte plus cher. Le seul levier restant est ce que l'agent écrit, soit 39 % du coût d'une story, surtout du code. T25 mesure si ponytail ou Chisle, copiés dans la consigne `dev-story`, font écrire moins de code sans faire oublier d'exigences.
2. **Ne plus être surpris par le quota ni par l'oubli des données.** Le kit 0.39.0 affiche en direct les quotas de 5 h et de 7 jours, prévient avant l'épuisement et laisse l'orchestrateur différer une story. Il signale aussi la rétention de 30 jours des transcriptions et prévient l'expiration du cache de la session principale, au lieu de la compter après coup.
3. **Servir les clients.** Le kit 0.39.0 lit Copilot CLI et Kilo Code, que les clients utilisent, et exporte les mesures vers leurs outils d'observabilité (OTLP), sans rien envoyer par défaut.
4. **Fiabiliser la méthode de mesure.** Emprunts à caliper et aux papiers publiés :
   - vérifier à chaque run que la consigne testée est bien chargée ;
   - classer les runs inutilisables avec une règle écrite d'avance ;
   - calculer l'effet minimal détectable avant de fixer le nombre de runs ;
   - ajouter au rapport le coût par réussite.
5. **Tenir la veille à jour** : verdicts de caveman, des moniteurs, de caliper, puis de ponytail et Chisle dans `synthese/bilan.json`.

## Budget et durée

| Étape | Coût estimé | Plafond | Durée | Présence d'Anaël |
|---|---|---|---|---|
| 0. Prérequis | 0 $ | — | 10 min | **oui** |
| 1. T25, phases 0 et 1 | 26 à 31 $ (+ ~10 $ avec benjamin-plus) | 34 $ (44 $ avec benjamin-plus) | 4 à 5 h | non, sauf arrêt en phase 0 |
| 2. Run du kit 0.39.0 (8 stories) | 10 à 19 $ | à fixer au lancement, 22 $ conseillé | 5 à 7 h | non, sauf blocage |
| 3. Mise à jour de la veille | < 1 $ | — | 30 min | non |
| 4. Adoption éventuelle d'une skill dans le kit | 1 à 2 $ | — | 1 h | **validation de la PR** |
| **Total** | **37 à 51 $** | | | |

Tout passe par l'abonnement : ces montants sont des estimations client (`total_cost_usd`), du quota consommé, rien n'est facturé. En décembre, le quota de 7 jours a déjà arrêté des cellules de banc (`spec-0.34.0` du kit) : c'est pourquoi l'étape 0 commence par le vérifier.

## Décisions à prendre avant de lancer

1. **Ordre des étapes 1 et 2.**
   - Contexte : T25 mesure des durées et lance deux runs à la fois. Le run du kit lance aussi deux stories à la fois. Les deux ensemble, ce sont quatre agents sur ce PC. Le run HarnessLab, avec 5 places, avait déjà vu la mémoire libre descendre à 3,3 Go.
   - Options :
     - **a.** les lancer l'une après l'autre, T25 d'abord : de 9 à 12 h au total, et une mesure propre ;
     - **b.** les lancer en même temps, dans deux sessions : 5 à 7 h, mais T25 tournerait sous une charge plus forte que T23, sa référence. Le coût mesuré ne change pas ; les durées deviennent incomparables, et le repli de T25 sur un seul run (mémoire libre sous 3 Go) risque de se déclencher.
   - **Recommandation : a.** T25 se lance le soir et tourne la nuit, sans toi. Le run du kit part le lendemain matin.
2. **benjamin-plus en quatrième bras de T25.**
   - Contexte : c'est une consigne de JetBrains (MIT, environ 745 tokens) qui réduit le nombre de tours. JetBrains mesure −17,9 % de coût médian sur 80 tâches appariées. Une mesure indépendante sur Codex trouve −4,4 %, IC [−7,5 ; −1,5]. Elle ne fait gagner que si elle est injectée dans le contexte, ce que fait justement T25 en la copiant dans la consigne. Comme elle recoupe en partie `dev-story`, on attend 5 à 10 % de gain plutôt que 18 %.
   - Options :
     - **a.** l'ajouter en bras B, qui partage le témoin A : 20 runs de plus, environ 10 $, plafond porté à 44 $, environ 1 h 30 de plus. Avec trois comparaisons au lieu de deux, chaque IC passe à 98,3 % : on détecte environ −12 % au lieu de −11 % ;
     - **b.** la tester plus tard dans un test séparé (environ 20 $, avec sa propre phase 0).
   - **Recommandation : a.** C'est le candidat qui a la meilleure preuve externe, et partager le témoin coûte deux fois moins qu'un test séparé. Le critère de T25 s'applique tel quel au bras B.
3. **Taille de T25.**
   - Contexte : avec 20 runs par bras, T25 ne tranche que pour une baisse de coût d'au moins 11 à 12 %. Une skill qui réduit le code de 20 % ne baisserait le coût que d'environ 7 %. Il faudrait environ 48 paires pour descendre à ±6 points, soit à peu près deux fois et demie le budget.
   - **Recommandation : garder 5 répétitions**, comme tu l'as validé. Un résultat « S'inspirer » (sortie en baisse, coût non démontré) reste utile. Si un bras finit juste au-dessus du seuil, un complément ciblé sur ce seul bras coûtera moins cher qu'un test agrandi d'emblée.
4. **Fusionner les PR #13 et #14** (documents de veille, sans code). **Recommandation : oui**, avant l'étape 3, qui en reprend les verdicts.

L'effort `low` contre `medium` pour `dev-story`, deuxième candidat du complément caliper, n'est pas dans ce protocole. Ce serait un T26 à part, d'environ 15 à 20 $, à décider après T25 : si T25 réduit déjà la sortie, l'effet de l'effort se mesure mieux sur la nouvelle configuration.

## Étape 0 : prérequis (Anaël, environ 10 min)

- [x] Répondre aux décisions ci-dessus (« 1 a ; 2 a ; 3 ok ; 4 oui » si tout est comme recommandé).
- [x] Vérifier le quota avec `/usage` dans Claude Code. Il faut de la marge pour environ 30 à 45 $ d'équivalent API dans la semaine. Sinon, reporter l'étape 2.
- [x] Fusionner les PR #13 et #14 si la décision 4 est oui.
- [ ] Laisser le PC allumé et branché, capot ouvert, pendant les étapes 1 et 2.

## Étape 1 : T25 (session neuve dans `veille-agents-code`, Opus 5.5, effort medium)

Nom de session proposé : `/rename veille-t25-execution`. Prompt :

```text
Exécute la phase 0 puis la phase 1 du test T25 selon tests-pratiques/T25-moins-ecrire/protocole.md (validé par Anaël le 2026-12-21 : 3 bras × 5 répétitions, deux runs à la fois avec s64 en tête, plafond 34 $), en suivant aussi tests-pratiques/protocole-fusionne-2026-12-21.md (étape 1 et décisions d'Anaël qui y sont notées). Travaille sur une branche neuve partie de main (la PR #12 est déjà fusionnée) ; une PR à la fin.
Runner scripts/t25.py adapté de T23-contexte-fixe/scripts/t23.py (lot --max 2, file triée par durée attendue, relevé de concurrence et de charge), consignes dev_story_p.md et dev_story_c.md tirées des clones épinglés (ponytail 4b36f09, Chisle bda2483).
Ajouts au runner et au rapport, consignés dans une section « Adaptation avant la phase 0 » du protocole sans changer le critère :
- contrôle par run que le texte de la consigne testée figure dans le premier appel (run invalide sinon, rejoué) ;
- classement de chaque run : ok, echec_tache, plafond_budget, coupe_temps, erreur_api ; erreurs d'API rejouées, runs coupés gardés avec leur coût ;
- au rapport : moyenne géométrique des rapports par story et coût par réussite, en indicateurs secondaires ;
- en phase 0 : sonde du premier appel (« Reply with exactly: OK ») sur les consignes dev-story, second-avis et reviewer du kit, pour chiffrer leur contexte fixe (< 0,10 $).
Si la décision 2 d'Anaël est « a » : bras B benjamin-plus (JetBrains/benjamin-plus-skill, MIT, commit à épingler, texte copié dans la consigne comme P et C), IC à 98,3 %, plafond 44 $.
Arrêt aux critères de la phase 0 ; résultats dans resultats.md ; verdict selon le critère du protocole. Nettoyage du scratchpad à la fin.
```

Fini quand : `resultats.md` donne le verdict de chaque bras, la PR est ouverte et ce fichier est coché.

- [x] **Fait le 2026-12-21** : 80 runs, 41,48 $ ; ponytail, Chisle et benjamin-plus « Écarter » (`T25-moins-ecrire/resultats.md`) ; branche `t25-execution`.

## Étape 2 : run du kit 0.39.0 (session neuve dans `agent-cost-kit`, Opus 5.5, effort medium)

Nom de session proposé : `/rename kit-0-39-run`. Prompt (celui de la session qui a écrit la spec, complété) :

```text
Lis docs/spec-0.39.0.md sur la branche docs/spec-0.39.0 (worktree _worktrees/docs/spec-0.39.0) : spec validée, arbitrages consignés. Pousse la branche et ouvre sa PR, puis crée _bmad-output/implementation-artifacts/run-autonome.md à partir de la table des vagues (stories 3.1 à 3.8, Epic 3) et lance le run autonome : dev-story → second-avis → reviewer, au plus 2 stories à la fois. 3.7 : spec relue avant le code. Base des stories : master après fusion de la spec. Plafond du run : 22 $. Avant chaque vague, vérifie le quota (/usage) et diffère la vague si le quota de 7 jours dépasse 90 %. Ajoute dans la doc des coûts (story 3.3 ou 3.7) une phrase qui cite les papiers arXiv 2610.35496 et 2610.34763 à côté de T1 et T24 : supprimer de l'historique coûte plus cher quand le cache est facturé. Fin du lot : version 0.39.0, tag annoté et release GitHub.
```

Fini quand : les 8 stories sont fusionnées, la release v0.39.0 est publiée et ce fichier est coché. La story 3.9 reste reportée.

- [x] **Fait le 2026-12-21** : 8 stories fusionnées (PR #123 à #131, fusions par Anaël), release `v0.39.0` publiée à 09:00 ; 24,76 $ mesurés pour un plafond de 22 $ (sous-agents 16,54 $, orchestration 8,22 $ hors devis) ; 07:49 à 09:00. PR #132 en plus : Copilot CLI ajouté au brouillon du banc multi-harnais.

## Étape 3 : mise à jour de la veille (session dans `veille-agents-code`, skill `veille-liens`)

Prompt :

```text
Mets à jour synthese/bilan.json et synthese/donnees.json (parité) avec : caveman « Écarter » sur l'axe poste et projets (T24, tests-pratiques/T24-caveman/resultats.md) ; les verdicts proposés dans synthese/complement-2026-12-21-moniteurs-usage.md et synthese/complement-2026-12-21-inspiration-mesure.md ; ponytail, Chisle et benjamin-plus selon le verdict de T25 (tests-pratiques/T25-moins-ecrire/resultats.md). Corrige au passage la mention « validé par JetBrains » de la skill réponses courtes de caveman (ligne du 2026-12-20 dans memoire/a-curer.md). Régénère la page et l'historique des verdicts. Branche et PR.
```

Si l'étape 1 n'est pas finie, faire la partie caveman, moniteurs et caliper, et laisser T25 pour plus tard.

## Étape 4 : adoption d'une skill gagnante (seulement si T25 en retient une)

- [x] **Sans objet** (2026-12-21) : T25 ne retient aucune consigne.

Une PR sur `agent-cost-kit` ajoute le texte retenu à `dev-story.md`, adapté, avec la mention de licence MIT. Version suivante du kit (0.39.1 ou 0.40.0). Ensuite, mesurer le premier run réel avec `/agent-cost-kit:mesurer-couts`, avant et après. **La PR attend ta validation** : elle change la consigne de tous tes projets.

## Reportés, hors de ce protocole

- **T26, effort `low` contre `medium` pour `dev-story`** : à décider après T25 (voir la fin de la section « Décisions »).
- **Dossier de configuration vierge par run** (`CLAUDE_CONFIG_DIR`, emprunt B6 de caliper) : il demande un jeton `claude setup-token` à créer par toi. À faire avant un futur banc, pas pendant T25.
- **Story 3.9 du kit** (lignes encore présentes à la fusion d'une PR) : reportée, sa spec est conservée.
- **caliper chez un client ou un collègue** : seulement à la demande, sur un poste jetable, télémétrie coupée et `--no-user-customizations`.
- **splitrail pour les clients** (seul moniteur qui couvre Copilot et Kilo Code) : à lire avant toute recommandation, une fois les lecteurs du kit 0.39.0 livrés.

## Garde-fous communs

- Aucune installation de plugin, skill ou MCP tiers : seuls des textes sous licence MIT sont copiés dans les consignes du banc, avec la mention de licence.
- `uv run python`, jamais `python` nu ; au plus 2 sessions `claude -p` à la fois par test ; heure du journal prise par `date`.
- Aucun secret dans l'environnement des runs ; seul du code de dépôt public passe par le banc.
- Rien n'est fusionné sur `main` du kit sans CI verte. Un changement de consigne partagée (étape 4) attend ta validation.

## Journal

- 2026-12-21 · protocole fusionné rédigé (T25, spec 0.39.0, complément caliper) · aucun run
- 2026-12-21 07:49 · décisions d'Anaël : 1 **b** (étapes 1 et 2 en parallèle, pour tenir en moins de 6 h au total) ; 2 **a** (benjamin-plus en bras B de T25, IC à 98,3 %, plafond 44 $) ; 3 ok, 5 répétitions, avec un arrêt à heure fixe en filet de sécurité (plus de nouveau bloc au-delà de 5 h 15 après le début de la phase 1, blocs commencés finis, analyse sur les blocs complets) ; 4 fait (PR #13 et #14 fusionnées). Pour T25 seulement, Anaël lève la limite de `PLAN.md` « au plus 2 sessions `claude -p` à la fois par test » : trois runs à la fois, repli à deux si un run est coupé à 2 700 s, si le processeur reste au-dessus de 90 % pendant 10 min ou si la mémoire libre passe sous 3 Go plus de 5 min. Arrêt et notification si la phase 0 échoue, si un quota dépasse 90 % ou si la mémoire non paginée du noyau dépasse 3 Go ; report de la vague 3.7 · 3.8 du kit proposé si les 6 h risquent d'être dépassées
- 2026-12-21 07:49 · relevé de départ (PC redémarré à 07:41) : RAM libre 18,6 Go sur 31,1, mémoire non paginée du noyau 1,08 Go, processeur 13 %, quota de 7 jours à 48 % ; Claude Code 2.1.353 ; PC maintenu éveillé
- 2026-12-21 · étape 2 lancée (entre 07:49 et 07:54) dans la session `kit-0-39-run` (agent-cost-kit, Opus 5.5, effort medium, vagues à 2 stories) ; étape 3 lancée dans la session `veille-etape3` (Sonnet 5.5, effort medium, branche à part), partie caveman, moniteurs et caliper d'abord
- 2026-12-21 · étape 1 (T25) exécutée dans la session d'orchestration, branche `t25-execution` partie de main (4e6c396)
- 2026-12-21 07:53-07:59 · T25 phase 0 réussie (environ 1,20 $) : consignes des 4 bras chargées (écart du premier appel : benjamin-plus +1 149 tokens, ponytail +1 026, Chisle +1 300) ; contexte fixe au premier appel des consignes du kit v0.38.0 : dev-story 8,8 k tokens (0,035 $), second-avis 7,1 k (0,001 $), reviewer 10,2 k (0,082 $) ; runs s78 de P, C et B lancés ensemble, tous `ok` (0,27 $, 0,29 $, 0,35 $ ; tests cachés 23, 23 et 20 sur 23 ; lint propre ; rapport avec SHA)
- 2026-12-21 07:59 · T25 phase 1 lancée : 80 runs, `lot --max 3 --plafond 44 --arret 13:14`
- 2026-12-21 · décision d'Anaël : T25 reste à 3 runs à la fois (pas de redémarrage à 4), pour garder de la place sur le poste
- 2026-12-21 08:52 · décision d'Anaël : plafond de T25 relevé de 44 $ à **47 $** (projection d'environ 40,5 $ au coût médian de T23 par story ; la réserve de 1 $ par run en cours risquait de couper les derniers blocs). Le lot en cours garde 44 $ ; s'il s'arrête sur le plafond, il est relancé avec `--plafond 47` (les runs faits sont sautés)
- 2026-12-21 09:35 · T25 : mémoire non paginée du noyau à 3,00 Go (1,08 Go à 07:49, environ +1,1 Go par heure de banc) ; le runner arrête les lancements, les 3 runs en cours finissent ; 44 runs de phase 1 faits sur 80. Aucun processus n'en tient plus de 1,3 Mo (relevé `Get-Process`) : fuite du noyau ou d'un pilote, pas des agents. Anaël prévenu
- 2026-12-21 09:45 · PC redémarré à 09:43 (mémoire non paginée retombée à 0,88 Go, RAM libre 21,8 Go) ; lot de T25 relancé : `lot --max 3 --plafond 47 --arret 13:14`, 33 runs restants
- 2026-12-21 10:18 · T25 fini : 80 runs, 20 blocs complets, 0 run invalide, aucun repli ni run coupé ; total 41,48 $ ; ponytail coût −6,4 % [−14,9 ; +2,9], Chisle −1,2 %, benjamin-plus −0,1 % (rapport 16/20 contre 19/20) ; les trois « Écarter », pas d'étape 4
- 2026-12-21 10:19 · verdict de T25 transmis à la session `veille-etape3` (PR #17) pour les fiches ponytail, Chisle et benjamin-plus
- 2026-12-21 10:33 · décisions d'Anaël sur le verdict de T25 : 1 a, pas de complément ciblé sur ponytail ; 2 ok, pas de rejeu de benjamin-plus, liste d'autorisations des prochains bancs à élargir (`PLAN.md`, piège n° 6)
