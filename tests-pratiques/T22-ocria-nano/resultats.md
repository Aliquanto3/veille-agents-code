# T22 OCRia-nano dans librarian-bench : résultats de la phase 0

Lancé le 2026-12-20 sur accord d'Anaël. Coût API : 0 $. Protocole : `protocole.md`. Script : `phase0.py`. Scores : `donnees/resultats.json` (les sorties du modèle et les images restent locales, licence OpenRAIL-M modifiée).

## Lecture du code (LiteParse python-v2.26.0, SHA `6269ef2cd43ce25e0fa48509509febf7a85f731e`)
- Licence Apache-2.0. Aucun appel à LlamaCloud dans `crates/` ni `packages/python`.
- Domaines contactés au `lit models pull` : huggingface.co (poids, révision `v1.5.2` épinglée), api.nuget.org puis, en repli, github.com/microsoft/onnxruntime (ONNX Runtime 1.31.1). Fichiers vérifiés par SHA-256.
- La télémétrie d'ONNX Runtime est coupée par LiteParse lui-même (`ORT_DISABLE_TELEMETRY=1`, `with_telemetry(false)`, ETW compris sous Windows).
- Un mode `--ocr-server-url` envoie les pages à un serveur OCR HTTP : à ne pas utiliser en air-gap sauf vers un serveur interne.
- Critère d'arrêt de la phase 0 (appel LlamaCloud ou télémétrie non coupable) : **non atteint**.

## Installation
`uv venv` isolé (Python 3.12) avec `liteparse==2.26.0` (roue précompilée Windows) ; modèle `ocria-nano@1.5.2` (98,8 Mo) installé dans `%LOCALAPPDATA%\liteparse\models`. Windows 11 natif, sans WSL ni droits administrateur.

## Mesure sur les 4 PDF du minicorpus
Référence : texte source `pdf-src/*.txt`. Score : ratio difflib sur les mots normalisés. Temps : temps écoulé, lancement du processus `lit` compris (environ 0,8 s par appel). CPU Ryzen 5 7600, sans GPU.

| Document | Mots | pypdfium2 (actuel) | LiteParse, couche texte | OCRia-nano sur pages rendues à 200 dpi |
|---|---|---|---|---|
| affiche-regate | 138 | 1,000 · 0,004 s | 0,993 · 0,93 s | 0,993 · 1,6 s (1 page) |
| convention-douane | 376 | 0,997 · 0,003 s | 0,995 · 1,36 s | 0,995 · 4,5 s (3 pages) |
| lettre-torvane | 219 | 1,000 · 0,002 s | 0,995 · 0,86 s | 0,991 · 1,7 s (1 page) |
| tarifs-passeurs | 127 | 1,000 · 0,002 s | 0,992 · 0,93 s | 0,984 · 1,7 s (1 page) |

Erreurs relevées sur `tarifs-passeurs` en OCR : un marqueur « page 1 » ajouté et « cinq » lu « cing ». Les accents français passent.

## Ce qu'on en tire
- **Sur des PDF numériques, OCRia-nano n'apporte rien** : pypdfium2, déjà dans le banc, est exact et 300 fois plus rapide.
- **Sur des pages rendues en image, l'OCR est quasi exact** (0,984 à 0,995), à environ 1,5 s par page tout compris sur CPU. C'est un bon signe pour des scans propres, mais ces pages sont trop faciles pour juger les points faibles annoncés (anciens scans, graphiques, tableaux).
- **La phase 1 n'est pas faisable telle quelle** : librarian-bench n'a encore ni Docling (prévu dans `docs/cadrage.md`, extra `docling` déclaré mais pas de parser) ni MarkItDown, et son corpus n'a ni scan réel ni tableau complexe. Le protocole supposait à tort que ces bras existaient.

## Décision
Phase 0 concluante sur la sécurité et l'installation ; **phase 1 suspendue**. Elle demande une story de librarian-bench (parsers Docling et LiteParse, plus quelques scans réels et tableaux ajoutés au corpus), à arbitrer par Anaël avec la feuille de route du banc (expérience « Formats » de `docs/cadrage.md`).

**Arbitrage d'Anaël (2026-12-20)** : phase 1 retenue, sous forme d'un epic de librarian-bench.
1. Trois stories : lecteur OCRia-nano/LiteParse (extra optionnel), lecteur Docling (extra déjà déclaré), corpus de scans et mesure réelle avec le critère ci-dessus.
2. Scans fabriqués à partir du mini-corpus (rendu en image puis dégradation : bruit, inclinaison, compression, variante avec tableaux) ; vrais scans du domaine public plus tard, si OCRia-nano passe le critère.
3. Stories écrites tout de suite ; code après la recette et la publication de la v0.4.0 de librarian-bench (en attente depuis le 2026-11-15).
