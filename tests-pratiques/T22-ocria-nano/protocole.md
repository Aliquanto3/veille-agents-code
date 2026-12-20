# T22 OCRia-nano dans librarian-bench : protocole

Proposé le 2026-12-20, **validé par Anaël le 2026-12-20** (coût API nul, calcul local). Source : https://huggingface.co/llamaindex/OCRia-nano (v1.5) ; `synthese/complement-2026-12-20.md`.

## Question
OCRia-nano (32 M de paramètres en ONNX, 55 Mo, exécuté par LiteParse sous Apache-2.0) donne-t-il, sur CPU seul, une extraction de documents assez bonne pour servir de bras « CPU léger » de librarian-bench, à côté de Docling et MarkItDown ?

## Ce que disent les auteurs (auto-mesuré)
olmOCR-Bench 64,0 (Granite-Docling 71,5, PaddleOCR-VL-1.8 81,7, ces deux-là sur GPU) ; ParseBench-2 63,1 (banc de LlamaIndex) ; 26 pages/s sur 16 vCPU ; faible sur les graphiques (3,5) et les anciens scans (28).

## Licence (à respecter pendant le test)
Poids sous OpenRAIL-M modifiée, non OSI : usage de recherche et personnel autorisé. Aucun poids ni sortie du modèle n'est redistribué dans un dépôt public ; seuls les scores et les temps sont publiés.

## Phase 0 : installation et lecture (≤ 30 min)
1. Lire le code de LiteParse à la version épinglée (tag et SHA notés), en particulier `lit models pull` (domaines contactés, vérification SHA-256, téléchargement d'ONNX Runtime) et toute télémétrie.
2. Installer LiteParse dans un environnement isolé (`uv`, pas d'installation globale), télécharger OCRia-nano, vérifier les empreintes.
3. Extraire 3 documents du corpus de librarian-bench et comparer à l'œil avec Docling.
Arrêt si LiteParse appelle un service LlamaCloud ou envoie de la télémétrie sans moyen de la couper.

## Phase 1 : mesure
Sur le corpus documentaire de librarian-bench, extraction par OCRia-nano/LiteParse, Docling et MarkItDown, CPU seul (GPU désactivé), puis même chaîne de RAG et mêmes questions pour les trois.
- Mesures : qualité de réponse du banc, temps CPU et mémoire de l'extraction, énergie si le banc la mesure.
- **Critère fixé avant les runs** : le bras est gardé si sa qualité de réponse est à 5 points ou moins de Docling, pour au moins 3 fois moins de temps CPU.

## Garde-fous
Aucune clé LlamaCloud. Pas de modification de la branche principale de librarian-bench : branche dédiée `test/t22-ocria-nano`, fusion seulement après accord d'Anaël.
