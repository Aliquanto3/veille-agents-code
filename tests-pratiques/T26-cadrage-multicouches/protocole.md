# T26 : protocole (figé avant les runs)

Écrit le 2026-12-22, avant tout run payant. Toute modification ultérieure est notée comme écart dans `resultats.md`.

## 1. Question

Pour une évolution multi-couches d'un projet existant, une fiche d'environ 50 lignes vaut-elle le cadrage BMAD, si tout le reste est identique ?

L'essai de décembre (agent-cost-kit, `docs/spec-0.24.0.md`) donnait 2 réussites strictes sur 4 à la fiche contre 4 sur 4 à BMAD, pour 39 % de moins. Mais `dev-story` tournait sur Opus côté BMAD et sur Sonnet côté fiche : l'effet du modèle et celui du cadrage étaient mêlés.

## 2. Bras

| Étape | A : BMAD | B : fiche | Modèle, effort medium |
|---|---|---|---|
| Cadrage | `bmad-build` 6.12.4, étapes « clarifier » et « planifier » | fiche de 40 à 60 lignes (`prompts/cadrage-B.md`) | Opus 5.6, lecture seule |
| Développement | identique | identique | Sonnet 5.6, sans escalade |
| Second avis | identique | identique | Haiku 5.5 |
| Revue, une passe | identique | identique | Opus 5.6 |

- **`REVIEW.md` identique dans les deux bras.** Il est écrit une fois par story, depuis la base, par une session qui ne connaît pas la story. Il ne fait donc pas partie de ce qui est comparé.
- Consignes des agents : celles de la PR agent-cost-kit #148, copiées dans `consignes/`.
- Aucun humain ne répond : chaque cadrage tranche seul et note ses choix. Cela peut sous-estimer BMAD, dont une partie de la valeur vient du dialogue.

## 3. Stories

- **Vivier** : historique de cinq dépôts publics. Sont retenus les commits de 4 à 10 fichiers source, dans 3 dossiers au moins, de 120 à 900 lignes ajoutées, avec des tests Python, sur un projet d'au moins 25 fichiers Python, et dont le besoin figure dans `epics.md` **avant** le code.
- **Ordre** : tiré au sort (graine 26), dépôts alternés, figé dans `stories26.json`. Les stories se jouent dans cet ordre, sans choix.
- **Validité** : les tests d'origine passent deux fois de suite sur le commit d'origine, et au moins 3 d'entre eux échouent sur la base. Une story écartée l'est avant tout run, avec son motif (`references.json`).
- **Pas de fuite** : dossier sans historique git, sans le cadrage d'origine de la story ni les consignes du dépôt.
- **Entrée** : l'entrée d'`epics.md` et les noms que les tests importent, identiques pour les deux bras.

## 4. Jugement

1. Un juge **Fable 5.2** relit chaque résultat dans un dossier neuf, sans spec, sans `REVIEW.md` et sans trace de revue. Il ne connaît pas le bras. Il a été choisi parce qu'il trouvait plus de défauts qu'Opus en contre-revue (20 détections sur 24 contre 13, `agent-cost-kit/bancs/README.md`) et qu'il n'est pas le relecteur de la chaîne.
2. Une session **Opus 5.6** tente de réfuter chaque défaut medium ou high. Il n'est confirmé que s'il est reproduit par exécution.
3. **Anaël** tranche les constats discutables et contrôle 10 verdicts au hasard, sans connaître le bras (`arbitrage.md`).

**Mesure principale** : la story garde-t-elle au moins un défaut medium ou high confirmé ?
**Mesures secondaires** : coût de la chaîne, tests cachés réussis, régressions, oublis entre couches. Les tests cachés ne décident pas : ils contiennent des détails de l'implémentation d'origine que le besoin ne précise pas.

## 5. Critère de décision

« Écart » : part des stories avec un défaut Important, fiche moins BMAD. Bornes à 95 % unilatérales (Agresti-Min apparié). Trois lectures seulement : à 12, 30 et 44 stories.

| Lecture | Constat | Décision |
|---|---|---|
| 12, 30 ou 44 | la borne basse de l'écart dépasse 0 | arrêt, BMAD pour le multi-couches |
| 12 | tout autre cas | continuer jusqu'à 30, sans rien annoncer |
| 30 ou 44 | la borne haute est sous 20 points, et au plus une story a un défaut high chez B seul | voie légère confirmée à 20 points près |
| 30 | tout autre cas | étendre à 44 |
| 44 | tout autre cas | non concluant : voie légère avec suivi, sans annoncer d'équivalence |

Le gain de coût n'est annoncé « d'au moins 25 % » que si sa borne basse (bootstrap par story) atteint 25 %.

**Puissance**, si les deux bras se valent et diffèrent sur 20 % des stories : 83 % de chances de conclure à 30 stories, 41 % à 12. Si la fiche était réellement pire de 45 points, le pilote le verrait environ 8 fois sur 10.

## 6. Budget

Estimation par story, les deux bras compris : environ 9 à 10 $ d'équivalent API, dont environ 4 $ de jugement. Elle vient de mesures sur les modèles 5.5 ; le pilote la corrigera.

| Lot | Stories | Estimation | Plafond cumulé |
|---|---|---|---|
| Pilote | 12 | environ 115 $ | 150 $ |
| Principal | 30 | environ 285 $ | 350 $ |
| Extension | 44 | environ 420 $ | à décider |

Le script s'arrête avant de dépasser le plafond, et à la première session en échec, quota compris. Il reprend ensuite où il en était. Les sessions utilisent l'abonnement : les variables de clé d'API sont retirées de leur environnement.

## 7. Limites

- Dépôts d'un seul auteur, stories découpées par BMAD : les entrées sont plus riches qu'une demande ordinaire.
- Juges d'une seule famille de modèles. La réfutation par exécution limite les faux défauts, pas les oublis communs.
- Les bras partagent le `REVIEW.md` : le test ne dit rien de sa valeur propre.
- Pas de relecture de la fiche par un Opus sans historique, prévue en usage réel pour les stories à risque.
- Trois lectures successives : le risque d'erreur total dépasse un peu 5 %.
