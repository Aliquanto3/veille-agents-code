# T25 skills qui font écrire moins (ponytail, Chisle, benjamin-plus) : résultats

Exécuté le 2026-12-21 selon `protocole.md` et sa section « Adaptation avant la phase 0 » : 4 bras × 4 stories × 5 répétitions, trois runs à la fois, plafond 47 $. Runner `scripts/t25.py`, tableaux `scripts/rapport.py` (sortie complète dans `donnees/rapport.txt`).

## Verdict

| Bras | Coût contre A (IC 98,3 %) | Sortie contre A (IC 98,3 %) | Tests cachés | Rapport exploitable | Verdict |
|---|---|---|---|---|---|
| P, ponytail v5.4.0 | **−6,4 %** [−14,9 ; +2,9] | −5,8 % [−17,5 ; +2,7] | −0,4 pt | 20/20 (A : 19/20) | **Écarter** : pas d'écart démontré |
| C, Chisle v3.14.2 | −1,2 % [−8,9 ; +13,5] | +2,8 % [−5,4 ; +19,0] | −0,8 pt | 20/20 | **Écarter** : pas d'écart démontré |
| B, benjamin-plus 0f7b2df | −0,1 % [−9,7 ; +11,6] | +5,7 % [−4,3 ; +17,7] | +0,4 pt | **16/20** | **Écarter** : pas d'écart démontré, et rapport sous A |

Aucun bras ne remplit le critère fixé avant les runs : coût ≤ −5 % avec borne haute sous 0, et sortie ≤ −15 % avec borne haute sous 0. Aucun n'atteint non plus « S'inspirer », qui demande une sortie en baisse démontrée. **Aucune consigne n'est adoptée dans `dev-story`, donc pas d'étape 4.** La réussite aux tests cachés tient partout : à 1 point de A en moyenne, et aucune story à plus de −3,3 points.

## Ce que les chiffres montrent

- **ponytail est le seul bras qui fait écrire moins de code**, mais pas assez pour peser sur le coût de façon démontrée. En médianes par run :
  - caractères écrits par `Write`/`Edit` : 21,4 k contre 27,3 k (−22 %) ;
  - lignes de code ajoutées : 200 contre 228 (−12 %) ;
  - lignes de tests : 240 contre 284 (−15 %) ;
  - fonctions de test : 12 contre 15.

  La sortie totale ne baisse que de 5,8 %, car le code écrit n'en fait qu'une partie et les tours restent nombreux. L'effet tient surtout sur s32 (−17 % de coût) ; s78 coûte plus cher que A (+13 %). Avec 20 runs par bras, le test ne détecte qu'un effet d'environ −12 % : un gain réel de 5 à 6 % reste possible mais n'est pas démontré.
- **Chisle ne réduit rien de mesurable.** Sa règle de prose ne touche que 3 % de la sortie, et sa règle sur la pensée ne se voit pas : 2,0 k tokens de pensée médiane sur s32, comme A.
- **benjamin-plus fait plus de Bash** (13,8 k caractères médians contre 8,7 k) et à peine moins de tours, sans gain de coût. Surtout, sa règle « une reconnaissance en une seule commande » l'a poussé à enchaîner `cd … && git add … && git commit …` ou `git -C … add -A && git -C … commit`. Ces formes ne correspondent pas aux autorisations du banc (`Bash(git add*)`, `Bash(git commit*)`) : 4 runs sur 20 n'ont pas pu commiter (s32 ×2, s42, s64), contre 1 sur 20 pour A. Le code et les tests étaient faits : tests cachés à 16-29, selon la story. Dans un projet en mode d'autorisation permissif, ce défaut disparaîtrait ; avec une liste d'autorisations, c'est un vrai risque.
- **Les mesures publiées ne se reproduisent pas sur ce banc**, où l'agent lance ses tests et son lint : JetBrains −17,9 % ; ponytail −26 % chez son auteur, avec Bash coupé. C'est la réserve n° 1 du protocole (« Retours d'autres tests »).

## Contrôles de la mesure

- **Consignes chargées** : sonde de phase 0 (l'agent recopie l'en-tête T25), puis écart du premier appel run par run, à 150 tokens près (+1 149 tokens pour B, +1 026 pour P, +1 300 pour C). 0 run invalide sur 80.
- **Classement** : 75 `ok` ; 5 `echec_tache`, tous « pas de commit » (B ×4, A ×1) ; aucun run coupé, aucun plafond de 1 $ atteint, aucune erreur d'API. Lint propre 80/80, contrôle rapide déclenché sans échec.
- **20 blocs complets sur 20.** L'arrêt à heure fixe (13:14) n'a pas servi.
- **Charge** : les 4 bras ont tourné à plusieurs 98 à 100 % du temps, une charge équilibrée. Processeur médian à 71 % (au-dessus de 90 % pendant 11 % des relevés, sans jamais 10 min d'affilée), mémoire libre au plus bas à 9,2 Go : aucun repli à deux runs à la fois. Le run du kit 0.39.0 tournait en même temps de 07:59 à 09:00. Les durées ne sont pas comparables à T23 et ne sont pas interprétées.
- **Incident** : à 09:35, la mémoire non paginée du noyau a atteint 3,0 Go (1,08 Go à 07:49), soit environ +40 Mo par run, à cause de la copie du projet et du `uv sync` de chaque run. Le runner a arrêté les lancements, 47 runs étaient faits. Anaël a redémarré le PC à 09:43 et le lot a repris à 09:45, en sautant les runs déjà faits.

## Coût et durée

- **41,48 $** en estimation client (`total_cost_usd`), sur l'abonnement : runs de phase 0 et de phase 1 41,19 $, sondes des bras 0,17 $, sonde des consignes du kit 0,12 $. Plafond de 47 $ (44 $ au départ, relevé par Anaël).
- Phase 0 : 07:53 à 07:59. Phase 1 : 07:59 à 10:18, dont 6 min de pause pour le redémarrage. Environ 2 h 15 pour 80 runs, au lieu des 3 h 30 estimées : les runs de s64 ont pris 10 à 11 min médianes contre 18 dans T23.
- **Contexte fixe des consignes du kit v0.38.0** au premier appel, dans un dossier vide : dev-story 8,8 k tokens (0,035 $), second-avis 7,1 k (0,001 $), reviewer 10,2 k (0,082 $).

## Ce qui en découle

- ponytail, Chisle et benjamin-plus : **Écarter pour `dev-story`**. Fiches et verdicts à écrire dans `synthese/bilan.json` et `donnees.json` (étape 3 du protocole fusionné).
- Piste pour le kit, sans adopter de texte : ponytail réduit les tests écrits (−15 % de lignes) sans perte de réussite aux tests cachés. Une règle du kit sur « un petit test par logique non triviale » mériterait un test dédié, plutôt que la skill entière.
- Piste pour le kit, en dehors de T25 : une commande composée (`cd … && git …`, `git -C …`) échappe aux autorisations par préfixe. La consigne `dev-story` pourrait demander des commandes git simples, lancées depuis la racine du worktree. A est touché aussi (1 run sur 20).
- T26, effort `low` contre `medium` pour `dev-story` : à décider par Anaël. Il se mesure sur la configuration actuelle, puisque rien n'est adopté ici.

## Décisions d'Anaël après le verdict (2026-12-21 10:33)

1. **Pas de complément ciblé sur ponytail** (option a). Son −6,4 % de coût reste dans le bruit (IC [−14,9 ; +2,9]), et sa sortie ne baisse que de 5,8 % : il échouerait au critère de sortie même avec plus de runs. Une partie de son économie vient de tests écrits en moins (−15 % de lignes, 12 fonctions contre 15), ce qui va contre la règle de tests précis du kit (T10). Trancher un gain de 6 % aurait demandé environ 80 runs de plus (36 $). La piste « moins de tests sans perte de réussite » reste notée, sans test prévu.
2. **benjamin-plus : pas de rejeu.** Ses 4 commits refusés viennent en bonne partie de la liste d'autorisations du banc, qui n'accepte pas `git -C …` ni `cd … && git …`. En mode d'autorisation auto, ils seraient passés. Le verdict ne change pas : les tests cachés ont tourné sur la copie de travail, commitée ou non, et le coût (−0,1 %) comme la sortie (+5,7 %) échouent de toute façon. La liste d'autorisations des prochains runners est à élargir (`PLAN.md`, piège n° 6).
