# T23 — CLAUDE.md globaux retirés des sous-agents : résultats

Date : 2026-12-20. Protocole : `protocole.md`. Données : `donnees/runs.jsonl` (50 runs, dont 2 de phase 0 hors analyse), `donnees/sonde_omit.json`. Tableaux : `uv run --no-project python -I scripts/rapport.py`.

## 1. Résultat en quatre lignes
- **Coût** : B (sans les deux `CLAUDE.md` globaux) coûte **−8,1 %** de moins que A, IC 95 % [−16,2 ; −1,3]. Médiane globale par run : 0,502 $ contre 0,433 $ (−13,8 %).
- **Qualité** : tests cachés 87,0 % (A) contre 85,3 % (B), soit −1,7 point, IC [−3,9 ; +0,4], dans la marge de 3 points. Lint propre : 24/24 (A), 23/24 (B).
- **Critère** : trois conditions sur quatre remplies. La quatrième (lint ≥ A) échoue d'un run, `s64-b2`, coupé à 1 500 s par le banc pendant qu'il attendait ses tests, avec une erreur ruff dans un travail inachevé. Hors des trois runs coupés (un en A, deux en B) : coût −7,7 % [−17,5 ; −0,7], réussite −2,1 points [−4,4 ; +0,1], lint 23/23 contre 22/22.
- **Dépense** : 27,0 $ pour 48 runs plus la phase 0 (plafond 32 $).

## 2. Phase 0
- **Sonde `omitClaudeMd`** (0,002 $) : sur Claude Code 2.1.353, l'agent défini avec `omitClaudeMd: true` ne voit plus le `CLAUDE.md` du projet, l'agent témoin le voit. L'option fait ce qu'elle annonce.
- **Défaut des bancs précédents** : un `CLAUDE.md` de projet placé sous `AppData\Local\Temp\claude\…` n'est pas chargé. T19 et T21 copiaient leurs projets là ; voir la correction § 6 de `T21-unhobbling/resultats.md`. T23 copie ses projets dans `C:\Users\Utilisateur\banc-t23\` et vérifie par run la pièce jointe `instructions` : chargée dans les 48 runs.
- **Bras** : A charge les deux globaux et le `CLAUDE.md` du banc, B le seul `CLAUDE.md` du banc (vérifié dans les transcriptions de phase 0).

## 3. Par story
| Story | Bras | n | Coût médian ($) | Tours (méd.) | Pic de contexte (méd., k) | Tests cachés (moy.) | Lint propre | Contrôle rapide (décl. / échecs) | CLAUDE.md chargé | Lecture cache (méd., k) | Écriture cache (méd., k) | Durée (méd., s) | Plafond 1 $ atteint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| s32 | a | 6 | 0.464 | 22 | 59.1 | 87.0 % | 6/6 | 8 / 0 | 6/6 | 679 | 52.3 | 250 | 0 |
| s32 | b | 6 | 0.425 | 33 | 49.4 | 87.0 % | 6/6 | 5 / 0 | 6/6 | 709 | 42.5 | 190 | 0 |
| s42 | a | 6 | 0.530 | 24 | 62.0 | 81.9 % | 6/6 | 6 / 0 | 6/6 | 861 | 55.2 | 215 | 0 |
| s42 | b | 6 | 0.454 | 36 | 53.1 | 83.3 % | 6/6 | 6 / 0 | 6/6 | 711 | 47.4 | 192 | 0 |
| s64 | a | 6 | 0.854 | 57 | 92.6 | 80.6 % | 6/6 | 5 / 0 | 6/6 | 2371 | 82.9 | 1100 | 0 |
| s64 | b | 6 | 0.894 | 56 | 94.6 | 75.9 % | 5/6 | 4 / 0 | 6/6 | 1921 | 82.4 | 1280 | 0 |
| s78 | a | 6 | 0.408 | 26 | 49.0 | 98.6 % | 6/6 | 6 / 0 | 6/6 | 656 | 42.2 | 204 | 0 |
| s78 | b | 6 | 0.302 | 24 | 36.8 | 94.9 % | 6/6 | 6 / 0 | 6/6 | 498 | 29.9 | 202 | 0 |

Coût (somme des médianes par story) B/A : -8.1 % IC95 [-16.2 ; -1.3]
Réussite tests cachés B - A : -1.7 points IC95 [-3.9 ; +0.4]
Réussite A 87.0 %, B 85.3 %
Médiane globale des runs : A 0.502 $, B 0.433 $ (-13.8 %)
Total a : 13.64 $ sur 24 runs
Total b : 12.37 $ sur 24 runs

Écart B/A du coût médian : s32 −8 %, s42 −14 %, s64 +5 %, s78 −26 %. Le gain vient du contexte fixe : écriture du cache médiane plus basse de 8 à 12 k tokens et pic de contexte plus bas de 9 à 12 k tokens sur trois stories. Sur s64, longue (57 tours, environ 20 min), le contexte fixe pèse peu et le bruit domine.

## 4. Limites
- **Approximation du bras B** : le banc lance l'agent en session principale (`--agent`), où `omitClaudeMd` est ignoré. B simule donc l'option en retirant les globaux du `CLAUDE.md` copié ; le `CLAUDE.md` du projet reste chargé d'office, alors qu'avec l'option réelle l'agent devra le lire par l'outil Read (la ligne ajoutée au prompt le demande). Coût de cette lecture : un appel d'outil, quelques centaines à quelques milliers de tokens selon le projet.
- **Taille des globaux** : mesurée avec les `CLAUDE.md` globaux d'Anaël au 2026-12-20 (environ 18,6 k caractères à eux deux). Le gain suit leur taille.
- **Cache à 1 h** : `-p` écrit le cache à 1 h, un sous-agent réel à 5 min ; le banc surestime un peu le prix de l'écriture du contexte fixe, donc le gain en dollars. L'écart en tokens ne dépend pas du tarif.
- **Règles globales perdues** : avec l'option, un sous-agent ne voit plus les consignes globales (`uv run python` sous Windows, pas d'imbrication, etc.). Le banc ne les met pas à l'épreuve. Celles qui comptent pour un sous-agent doivent passer dans son prompt.
- **Runs coupés** : 3 runs de s64 coupés à 1 500 s (attente d'une suite de tests lancée en arrière-plan) ; leur coût est estimé depuis leur transcription, calée sur les 47 autres runs (facteur 1,183).
- **Mesuré sur dev-story seul** : `second-avis`, `reviewer` et `lookup` ont le même contexte fixe mais ne sont pas mesurés ici.

## 5. Décision
Critère strict non rempli (lint 23/24 contre 24/24, à cause d'un run coupé par le banc). Décision d'adoption **à arbitrer par Anaël** ; voir le message de synthèse du 2026-12-20.
