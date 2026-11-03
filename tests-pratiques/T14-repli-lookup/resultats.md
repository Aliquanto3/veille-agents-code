# T14 : repli de `lookup` (sous-agent Haiku) dans la session principale (Opus)

Proposé dans `synthese/complement-2026-11-03.md` (article Anthropic sur le repli des sous-agents), validé par Anaël le 2026-11-03. Budget : 4 $.

## Protocole (fixé avant les runs du 2026-11-03)

- **Questions** : 10 questions de lookup à réponse connue sur usine-migration-jira-demo au commit `9a71a2a` (`scripts/questions.py`) : 3 « où est défini », 4 « qui appelle / qui utilise », 3 « que dit tel fichier de config ». L'orchestrateur a vérifié chaque réponse dans le code avant les runs (grep et lecture des lignes citées). Grille de motifs requis par question, puis relecture à la main de chaque échec.
- **Bras A** : la session principale délègue à l'agent `lookup` (Haiku 5.5, effort low, définition copiée de agent-cost-kit 0.16.0 dans `.claude/agents/lookup.md` du clone).
- **Bras B** : la session principale cherche elle-même (Grep, Glob, Read), sans sous-agent.
- **Run** : session `claude -p` Opus 5.5, effort medium, dans un clone jetable d'usine. Tour 1 : la question. Tours 2 à 6 : 5 messages de suivi courts, identiques dans les deux bras (`--resume`), pour compter la relecture du contexte ajouté. Mêmes outils et mêmes permissions dans les deux bras. A et B de la même question tournent en parallèle (2 sessions au plus).
- **Témoin** (ajouté après les pilotes, avant les runs) : même session de 6 tours sans question, 4 répétitions. Le **coût marginal d'un lookup** est le coût du run moins la médiane des témoins. C'est lui qui tranche, car un lookup a lieu dans une session déjà ouverte : les frais fixes d'ouverture (écriture du cache, ~0,02 à 0,16 $ selon la configuration) ne lui sont pas imputables, et ils diluent l'écart relatif.
- **Coût** : `mesurer-couts` (agent-cost-kit 0.16.0) sur les transcriptions du clone, sessions principales et sous-agents. Le `total_cost_usd` du CLI sert de contrôle croisé (attention : avec `--resume`, il est **cumulé** sur la session).
- **Critère** (fixé par Anaël avant les runs) : replier `lookup` seulement si B coûte au moins 20 % de moins que A, à exactitude égale ou meilleure. Appliqué au coût marginal moyen ; le coût total des sessions est donné aussi.

### Écarts au contexte réel et correction

Les pilotes en configuration réelle du projet (jeu d'outils par défaut, MCP, skills) coûtaient 0,16 à 0,21 $ par run, soit ~7 $ pour 40 runs, au-dessus du budget. Le coût venait surtout de l'écriture du cache d'ouverture, au tarif 1 h (×2 l'entrée). Les runs retenus utilisent donc un contexte fixe réduit : outils `Read, Grep, Glob, Bash, Agent`, `--strict-mcp-config`, `--disable-slash-commands`, et `~/.claude/CLAUDE.md` exclu. Le contexte fixe passe ainsi à ~10 k tokens, contre ~30 k pour le pilote en configuration projet et 51,7 k pour la session réelle (T1).

Le contexte fixe réduit avantage B : chaque appel d'API supplémentaire de la boucle principale relit tout ce contexte. L'analyse recalcule donc le coût marginal avec un contexte fixe de 30 k et de 51,7 k : (appels Opus du run − appels Opus du témoin) × (contexte cible − contexte mesuré) × prix de lecture du cache d'Opus 5.5 (0,20 $/Mtok).

Pilotes (répétition 0, hors analyse) : q1 et q2 en configuration projet, q3 et un témoin en configuration réduite.

## Résultats (2026-11-03)

40 runs (10 questions × 2 bras × 2 répétitions) et 4 témoins. Toutes les sessions ont respecté la consigne : un sous-agent `lookup` dans chaque run A, aucun dans les runs B. Dépense totale : **3,02 $** (pilotes 0,92 $ compris), pour un budget de 4 $.

| Mesure | A `lookup` Haiku | B lecture par Opus | B − A |
|---|---|---|---|
| Réponses exactes | 20/20 | 20/20 | égalité |
| Coût total d'une session de 6 tours | 0,0514 $ | 0,0510 $ | −0,9 % [−11 ; +9] |
| **Coût marginal d'un lookup** (run − témoin à 0,013 $) | **0,0384 $** | **0,0380 $** | **−1,3 % [−15 ; +12]** |
| Marginal recalculé à 30 k de contexte fixe (configuration projet) | 0,043 à 0,050 $ | 0,045 $ | +4 % à −9 % |
| Marginal recalculé à 51,7 k (session réelle, T1) | 0,048 à 0,054 $ | 0,053 $ | +12 % à −1 % |
| Appels d'API de la boucle principale (6 tours) | 7,0 | 7,85 | +0,85 |
| Pic de contexte principal | 11,9 k | 12,1 k | +0,2 k |
| Coût du sous-agent Haiku | 0,0017 $ | — | |

IC à 95 % par bootstrap apparié sur les questions (5 000 tirages). La fourchette des lignes recalculées vient du contexte fixe du sous-agent réel (38,2 k, T1) : relu depuis le cache (borne basse pour A) ou réécrit au TTL d'une heure (borne haute).

**Décision : critère non rempli, `lookup` reste un sous-agent.** B ne coûte pas 20 % de moins : l'écart est nul (−1 %), et l'intervalle de confiance exclut −20 %. Plus le contexte fixe de la session est gros, plus B perd : à 51,7 k, B coûte jusqu'à 12 % de plus que A, parce que chaque appel de recherche d'Opus relit tout ce contexte.

Lecture par type de question (coût marginal moyen des 2 répétitions) :
- **Questions de configuration ou de constante** (q3 à q6, une lecture ciblée suffit) : B coûte 11 à 36 % de moins que A (q3 −36 %, q4 −11 %, q5 −29 %, q6 −35 %). Pour une question dont on connaît déjà le fichier, Opus le lit plus vite qu'il ne rédige une délégation.
- **Questions de graphe d'appels** (q1, q7, q9, q10 : « qui appelle », « quelle route », plusieurs fichiers) : A coûte 9 à 22 % de moins que B (q1 −21 %, q7 −22 %, q9 −9 %, q10 −13 %). q2 et q8 sont à égalité. Opus enchaîne plusieurs Grep et Read, et chaque appel relit le contexte.
- La règle actuelle du kit tient donc : déléguer les recherches, lire soi-même un fichier connu et court. Le gain d'un repli ne vaudrait que pour ce second cas, et il est de l'ordre du centime.

Le contenu lu par B reste peu coûteux dans les tours suivants (+0,2 k au pic de contexte) : ces questions demandent des extraits courts. Une question qui oblige à lire un gros fichier creuserait l'écart en faveur de A ; elle n'est pas dans l'échantillon.

### Limites
- Échantillon de 10 questions sur un seul dépôt, toutes réussies par les deux bras : l'exactitude ne départage pas. Le test confirme l'égalité de qualité ; il ne mesure pas les échecs.
- Contexte fixe réduit pendant les runs, corrigé par un calcul et non par une mesure (voir plus haut).
- Effet d'ordre : la répétition 1 coûte plus que la répétition 2 dans les deux bras (cache plus chaud ensuite). A et B tournaient en parallèle, donc l'effet est équilibré.
- Les 5 tours de suivi sont minimaux (« OK »). Une vraie session continue plus longtemps, ce qui ferait relire plus souvent le contenu ajouté par B ; cela ne joue pas en faveur du repli.

## Fichiers
- `scripts/questions.py` : questions, réponses de référence, grille.
- `scripts/t14.py` : clone, runs, mesure ; `scripts/analyser.py` : exactitude, coûts, recalcul, bootstrap (réutilisé par T15).
- `donnees/runs.jsonl` (réponses), `donnees/brut/` (sortie JSON de chaque tour), `donnees/mesures-couts/` (sortie de mesurer-couts), `donnees/analyse.json`, `donnees/runs-mesures.json`. Chemins locaux anonymisés.
