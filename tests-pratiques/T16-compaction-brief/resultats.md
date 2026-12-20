# T16 compaction par brief : résultats (2026-11-04)

Protocole : `protocole.md`. Lot : stories 2.1 à 2.4 d'usine, base `0714669`, kit agent-cost-kit 0.16.1, orchestrateur Opus 5.5 medium, une répétition par bras. Dépense : 9,59 $ (A 4,52 $, B 5,07 $, essai 0,002 $) sur 15 $.

## Chiffres (`mesurer_couts.py`, `donnees/mesures-*`)
| | A continu | B brief par story | B − A |
|---|---|---|---|
| **Coût orchestrateur** | **0,72 $** (1 session, 24 appels) | **1,40 $** (4 sessions, 40 appels) | **+95 %** |
| Pic de contexte orchestrateur | 42,9 k | 27 à 29,5 k | −33 % |
| Sous-agents | 15 agents, 3,84 $ (dev 2,86 $) | 14 agents, 3,70 $ (dev 2,91 $) | −4 % |
| Coût total (CLI) | 4,52 $ | 5,07 $ | +12 % |
| Stories menées au bout | 4/4 | 4/4 | = |
| Suite du bras (ses propres tests) | 1163 passés, ruff propre | 1194 passés, ruff propre | |
| Tests cachés | 155 passés, 32 échecs, 3 fichiers non chargés | 122 passés, 32 échecs, 4 fichiers non chargés | −33 tests |

- **Critère (−20 % sur l'orchestrateur) non rempli : B coûte deux fois plus.** Chaque session de B repaie l'écriture du cache de son préfixe (18 à 22 k à 1 h) et relit l'état ; A n'a jamais dépassé 43 k, donc il n'avait rien à compacter.
- **Tests cachés peu informatifs** : ils sont liés aux noms internes de l'implémentation d'origine (`Plateforme`, `TAILLE_PAGE_RECHERCHE`, `trier_evenements`…). Les deux bras échouent pareil sur pagination et transport. L'écart de 33 tests vient d'un seul fichier (`jira_cloud/test_source.py`) qui ne se charge pas dans B (noms `champs_demandes`, `lire_horodatage`) : écart de nommage, pas de défaut constaté. Qualité jugée équivalente.

## Ce que le test montre
- Une orchestration headless par sous-agents reste petite : 43 k pour 4 stories et 15 agents. Les contextes de 180 à 800 k des sessions réelles d'usine ne viennent pas de la chaîne d'agents mais du reste (échanges avec Anaël, lectures et CI suivies par la session principale, runs parallèles). T16 n'a donc pas testé la zone où l'article et la règle des 68 $ s'appliquent.
- Seuil de rentabilité estimé (Opus 5.5 : lecture du cache 0,20 $/Mtok, écriture 1 h 8 $/Mtok) : une reprise coûte ~0,16 $ d'écriture + la rédaction du brief ; elle économise 0,20 $/Mtok × contexte retiré × appels restants. Avec ~10 appels par story, il faut retirer au moins ~80 à 100 k pour rentrer dans ses frais ; comme ~50 k de socle (contexte fixe, brief) restent après la reprise : **compacter au-delà de ~130 à 150 k, jamais par principe à chaque story.**
- *Correction du 2026-12-20* : la première version de ce calcul prenait une lecture du cache à 0,40 $/Mtok et concluait à ~100 k. Le tarif est 0,20 $/Mtok (`tarifs.json` d'agent-cost-kit ; 0,1998 $/Mtok recalculé sur la session Opus de `donnees/mesures-A/agents.csv`) ; erreur relevée par la contre-expertise intégrale Antigravity du 2026-12-20.

## Décision
- Garder la règle actuelle (`/clear` + fichier d'état entre cadrage et exécution, avant la recette, et quand le contexte devient grand) ; **ne pas** ajouter de `/clear` systématique entre stories.
- Précision proposée pour `~/.claude/CLAUDE.md` et agent-cost-kit : « Au-delà de ~130 k de contexte dans la session principale (seuil corrigé le 2026-12-20, ~100 k auparavant), réécrire le brief du fichier d'état puis `/clear` ; en dessous, continuer » (à valider par Anaël).
- Le format « brief » (tâche, intention, plan, artefacts, 40 lignes) a bien fonctionné : 4 sessions B reprises sans perte de story. Utilisable tel quel pour les reprises après `/clear`.
- Non testé : la compaction au-delà de 150 k. Le tester demanderait de rejouer une session réelle longue, coûteux ; pas proposé.
