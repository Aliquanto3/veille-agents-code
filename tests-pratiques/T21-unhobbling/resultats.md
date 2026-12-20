# T21 audit « Unhobbling » de la consigne dev-story : résultats

Test mené le 2026-12-20 (validé par Anaël le même jour, budget relevé à 14 $ puis à environ 16 $). Protocole et adaptations : `protocole.md`. Banc : `scripts/t21.py` (copie adaptée du banc de T19), tableaux : `scripts/rapport.py`, runs : `donnees/runs.jsonl`. Coûts = estimation client `total_cost_usd` de Claude Code (abonnement), pas une facture.

## 1. Résultat en quatre lignes
- **Coût : pas de baisse démontrée.** Consigne allégée (B) contre consigne actuelle (A), 4 stories × 3 répétitions, Sonnet 5.5, Claude Code 2.1.353 : **−3,9 %** de coût (somme des médianes par story), IC 95 % bootstrap [−13,6 % ; +5,6 %] (mesuré). Le critère fixé avant les runs (−15 %) **n'est pas rempli**.
- **Réussite égale** : 85,3 % des tests cachés en B contre 84,8 % en A (+0,6 point [−3,4 ; +4,4]) ; lint propre 12/12 dans les deux bras ; aucune erreur ni plafond de 1 $ atteint (mesuré).
- **Durée : presque deux fois plus courte en B** : 170 s médianes par story contre 320 s (55 min contre 86 min au total), pour un nombre de tours voisin (29,5 contre 31). Ce n'était pas un critère fixé d'avance.
- **Coût total : 13,45 $** (phase 0 0,64 $, A 6,56 $, B 6,25 $).

## 2. Par story

| Story | Bras | n | Coût médian ($) | Tours (méd.) | Pic de contexte (méd., k) | Tests cachés (moy.) | Lint propre |
|---|---|---|---|---|---|---|---|
| s32 | A | 3 | 0,449 | 19 | 52,8 | 87,0 % | 3/3 |
| s32 | B | 3 | 0,447 | 29 | 57,2 | 88,4 % | 3/3 |
| s42 | A | 3 | 0,520 | 42 | 60,5 | 83,8 % | 3/3 |
| s42 | B | 3 | 0,496 | 30 | 55,7 | 82,9 % | 3/3 |
| s64 | A | 3 | 0,923 | 54 | 98,2 | 74,1 % | 3/3 |
| s64 | B | 3 | 0,815 | 60 | 93,6 | 75,9 % | 3/3 |
| s78 | A | 3 | 0,291 | 18 | 36,1 | 94,2 % | 3/3 |
| s78 | B | 3 | 0,340 | 20 | 40,7 | 94,2 % | 3/3 |

## 3. Pourquoi A est plus lent (lu dans les 24 transcriptions)
| Commande lancée par l'agent | A | B |
|---|---|---|
| Suite complète de tests (`pytest` sans chemin) | **18** | 4 |
| Tests ciblés | 118 | 114 |
| Contrôle rapide lancé à la main | **22** | 0 |
| mypy / lint-imports | 80 | 66 |

- La consigne actuelle dit « lance la suite complète une seule fois, à la fin ». Elle contredit le `CLAUDE.md` du banc, qui dit « pas la suite complète : la CI la joue ». L'agent obéit à sa consigne d'agent : 18 suites complètes, la cause principale des minutes perdues.
- Elle dit aussi « juste avant ton rapport, lance le contrôle rapide » alors que le hook Stop le joue déjà : 22 lancements manuels, un rituel au sens de l'article.
- Ces deux consignes coûtent du temps, pas des tokens : les sorties sont courtes et l'essentiel du coût reste la relecture du contexte (pic de 36 k à 98 k tokens), que la consigne d'agent (~1,2 k tokens) déplace peu.

## 4. Ce que T21 ne mesure pas
- Les constats de revue manqués : ni second-avis ni reviewer rejoués. La thèse de l'article sur la délégation imposée et le relecteur systématique **n'est pas testée** ici.
- Les cas où les consignes retirées servent : CI sur plusieurs OS (checklist POSIX/WSL), runs parallèles (`gh run watch`), dépendances natives. Les 4 stories du banc n'en ont pas besoin.
- `~/.claude/CLAUDE.md` de l'orchestrateur.

## 5. Décision
- **Au regard du critère : ne pas remplacer la consigne de dev-story par la version allégée.**
- **Proposition à valider par Anaël (story agent-cost-kit, sans mesure de coût à attendre, gain de durée mesuré)** :
  1. Suite complète : « suis la consigne du projet (`CLAUDE.md`, `AGENTS.md`) ; à défaut, une seule fois à la fin », au lieu d'imposer la suite complète.
  2. Contrôle rapide : ne le lancer à la main que si aucun hook ne le joue déjà.
  3. Déplacer la checklist POSIX/WSL dans un fichier lu seulement quand la story touche des chemins, un venv ou des sous-processus (piste aussi relevée par la relecture du prompt faite en phase 0, quand `/doctor prompt-audit` n'avait pas été atteint).
- **Pour l'article** : verdict perso inchangé sur le fond (S'inspirer), mesure faite. Le message à transmettre aux collègues tient : une consigne d'agent qui contredit le `CLAUDE.md` du projet fait perdre du temps, et l'agent suit la plus proche de lui.

## 6. Correction du 2026-12-20 (constat de T23)
Le banc ne chargeait pas le `CLAUDE.md` du projet : Claude Code 2.1.353 ignore le `CLAUDE.md` d'un projet placé sous son dossier temporaire (`AppData\Local\Temp\claude\…`), où le banc copiait chaque run. Les 24 transcriptions n'ont aucun bloc d'instructions (pièce jointe `instructions` absente), et une sonde le montre : même `CLAUDE.md` chargé hors de ce dossier, ignoré dedans (`T23-contexte-fixe/donnees/sonde_omit.json`, `scripts/sonde_omit.py`).
- **Ce qui tombe** : la lecture « la consigne contredit le `CLAUDE.md` du banc et l'agent suit la plus proche de lui » (§ 3 et § 5). L'agent ne voyait pas ce `CLAUDE.md`. Les 18 suites complètes du bras A viennent de sa seule consigne (« lance la suite complète une seule fois, à la fin »), faute de règle de projet visible ; le message aux collègues est à reformuler ainsi.
- **Ce qui tient** : les chiffres (coût, réussite, durée) et les trois retouches de la v0.31.1 d'agent-cost-kit, qui restent justes en usage réel, où le `CLAUDE.md` du projet est chargé.
- **Aussi touché** : T19 (même dossier de banc). T3 tournait aussi sous ce dossier, mais avec une version plus ancienne de Claude Code, et ses transcriptions ne sont plus disponibles : l'écart de lint qu'il mesure (20/20 contre 12/20) laisse penser que le fichier était chargé à l'époque, sans preuve.
