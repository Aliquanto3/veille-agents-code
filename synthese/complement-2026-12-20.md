# Complément de veille du 2026-12-20 : 22 liens, 11 nouveaux

Liste : `sources/2026-12-20-liste.txt` (21 liens, plus OCRia-nano ajouté en cours de vague). Grille : `docs/methode-veille-sota.md` v0.3, trois axes (Poste/Projets, Clients GC, Collègues) et contrôle de conformité en cinq niveaux.

**Méthode.**
- `scripts/deja_vu.py` a classé les liens : 10 connus et frais (vus le 2026-12-05), 1 sous-page d'une ressource connue (sdlc.edebost) et 11 nouveaux.
- `scripts/collecter_depots.py --fusionner` a relevé les métadonnées des 14 dépôts GitHub le 2026-12-20.
- Trois sous-agents frontier (Opus) ont fait la vérification multi-sources : `gh api` (LICENSE réel, issues, releases, GHSA), Hugging Face, pages web, texte complet du PDF arXiv 2612.17084, recherches de CVE et de retours externes.
- Aucun agent Haiku n'a donné de verdict. Tout contenu collecté est traité comme une donnée non fiable.

**Ce qui n'a pas été fait.**
- Aucun outil installé, aucun poids téléchargé, aucun test pratique.
- SkillSpector n'a pas tourné sur open-capture.
- Les commandes `/doctor prompt-audit` et `harness-audit`, annoncées par l'article *Unhobbling*, n'ont pas été vérifiées dans la doc Claude Code.
- La recherche de code GitHub a atteint son quota pendant l'audit de Strata : aucune recherche exhaustive de signature des binaires.
- Le contenu de la réponse qui a fermé l'issue #116 de PixelRAG n'a pas été lu.
- Tous les chiffres sont ceux des auteurs (*auto-mesurés*), sauf mention contraire.

## Alertes sécurité et licences de la vague

| Niveau | Ressource | Alerte |
|---|---|---|
| 🔴 | Niko1221/Strata | Un faux site, `strata-ai[.]net`, diffuse un malware (issue #8547). L'installation se fait par `irm … \| iex`, certains binaires ne sont pas signés Authenticode (issue #6270), et le moteur télécharge par défaut depuis ModelScope (.cn) quand c'est « le plus rapide ». Un seul mainteneur réel. Vérifié après contre-expertise : le fichier « experimental-speed-projection » est un **vecteur qui supprime les refus de sécurité** du modèle (1 refus sur 50 contre 50 sur 50 selon sa doc), désactivé par défaut, sous licence Qwen Community 1.0 (non OSI). |
| 🔴 Clients | llamaindex/OCRia-nano | Poids sous **OpenRAIL-M modifiée, non OSI** : gratuits seulement sous 2 M$ de chiffre d'affaires **et** sous 2 M$ de levée de fonds, et interdits pour tout service concurrent de LlamaParse. Licence commerciale obligatoire en grand compte. Nouveau cas pour le mémo §4.1 (piège 1 « poids ≠ code » ou piège 6 « open-core »). |
| 🟠 | stablyai/orca | Les notes de version v1.4.310 (2026-12-14) ont publié par erreur la mémoire interne de l'agent rédacteur. On y lit une consigne qui évite de qualifier les correctifs de « sécurité » : son changelog ne permet donc pas de suivre ses failles. La télémétrie reste active par défaut, mais une politique gérée `disableTelemetry` existe désormais (v1.4.295). |
| 🟠 | mvanhorn/last30days-skill | Nouvelle majeure v5.0.0 (2026-12-18) : correctifs de sécurité et paquets Windows natifs. Mais v5.1.0 ajoute une invite à mettre une étoile GitHub après 5 lancements, l'issue #1907 (audit Snyk/Socket) reste ouverte et le risque d'injection de prompt (*lethal trifecta*) est inchangé. |
| 🟠 | Plugin open-capture | L'option B de `capture-share` envoie des fichiers vers un endpoint GitHub non documenté (`uploads.github.com/user-attachments/assets`), avec le jeton `gh auth token`. À interdire. |
| 🟢 | nihui/h3-ncnn-vulkan | La licence des poids MiniMax-H3 n'a pas bougé depuis le 2026-11-24 : l'exclusion de l'UE tient toujours. |

## Table des trois axes

| Ressource | Problème visé | Poste/Projets | Clients GC | Collègues | Conformité | Raison clé |
|---|---|---|---|---|---|---|
| **Nouveaux** | | | | | | |
| claude.dev, *Unhobbling agent harnesses* (2026-12-08) | Structure de harnais devenue contre-productive | **À trancher, T21 proposé** | S'inspirer | **Adopter/Intégrer** | ok | Retirer 8 anti-patterns (rituels de vérification, relecteur à chaque appel d'outil, délégation imposée, MAJUSCULES) : −23 % de coût et précision 99,1 → 99,9 %, sur un banc jouet de l'éditeur. Touche directement ta chaîne d'agents. |
| llamaindex/OCRia-nano v1.5 | OCR et mise en page sur CPU | **À trancher** (T22 : phase 0 faite, phase 1 suspendue) | Écarter en production ; Tester en évaluation interne | S'inspirer | **bloquant** (licence des poids) | 32 M de paramètres en ONNX (55 Mo), 26 pages/s sur 16 vCPU. olmOCR-Bench 64,0 contre 71,5 pour Granite-Docling (GPU). Phase 0 de T22 : OCR quasi exact sur des pages rendues (0,984 à 0,995), inutile sur PDF numériques ; phase 1 suspendue. |
| warpdotdev/open-factory-spec v0.2.0 | Pipeline multi-agents déclaratif et versionné | S'inspirer | Veille | S'inspirer | vigilance | Spec MIT (workers, blueprints, gates humains, scorers, benchmarks rejoués sur SHA figés, imports GitLab et Azure DevOps). Mais le seul runtime est Warp Factories, un cloud propriétaire avec son propre schéma. |
| NVIDIA/AutoFA v0.1.0 | Causes d'échec sur des lots de traces d'agents | S'inspirer (eval-dojo) | Veille | Veille | vigilance | Code Apache-2.0, docs et skills CC BY 4.0. Écrit des détecteurs Python réutilisables et sépare faute du modèle et faute du harnais. Lit NeMo Gym, Harbor et EvalRDL, pas les transcriptions Claude Code. CI Linux seulement. CE : détecteurs exécutés dans le processus, sans isolation. |
| Plugin open-capture (awesome-llm-apps, SHA `5f98ca1`) | Démos vidéo et captures pour les PR d'interface | À trancher | Écarter (poste client managé ; démo synthétique hors poste seulement) | Veille | vigilance | MIT, MCP Node 22 sans dépendance npm, sans hook, ffmpeg (Windows natif via `gdigrab`). Interdire l'upload non documenté et le mode `always`. CE : risque DLP (écran et frappes). |
| arXiv 2612.17084, Semantic Gravity Fields | Contexte long à mémoire fixe | S'inspirer (lecture) | Veille | Veille | vigilance | RULER 87,1 contre 72,5 (cache KV complet) à 128K, et 82,4 à 4M sur Gemma 4 E2B. Un seul auteur (SemGrav Inc.), brevet en instance, aucun code, prefill 25 à 35 fois plus lent. |
| Niko1221/Strata v0.2.35 | Gros modèles MoE sur matériel grand public | À trancher (bac à sable seulement) | Écarter | Veille (cas d'école) | **bloquant** | Cache d'experts sur le GPU, calcul des experts manquants sur le CPU, noyaux ggml. Usage réel (17k à 37k installeurs par release), mais 66k étoiles en 3 mois pour 288 watchers : inflation d'étoiles probable. Voir l'alerte. |
| shinmegamiboson/Qwen4-35B-A3B LookAtMyQuant 3.5 | 3,5 Go de RAM + 10,6 Go sur flash, depuis des poids distillés 2 bits | Écarter | Écarter | Veille | vigilance | Format propriétaire (pas de GGUF), runtime pip installé depuis git, 3,06 tok/s sur un H100, aucun champ licence sur la carte. Version remplacée par l'auteur lui-même. |
| neuphonic/neudecide v0.1.0 | Commande vocale vers appel d'outil | Hors périmètre | Veille | Veille | ok | Apache-2.0 (poids derrière un formulaire), 43 Mo en ONNX sur CPU. Anglais seulement. |
| QwenLM/Qwen-SVG | Génération multimodale sous forme de code SVG | Hors périmètre | Veille | Veille | vigilance | Rien d'utilisable : ni code, ni poids, ni licence ; papier arXiv 2612.15631 seulement. |
| Post LinkedIn « visuels de site en C++ » | Visuels 3D paramétriques rendus hors ligne | S'inspirer (charte-generique, à la marge) | Veille | Veille | ok | Pratique ancienne (rendu procédural hors ligne, type Blender/Cycles), vitrine du modèle GPT-6.3-Astra. Le billet OpenAI correspondant décrit une dizaine d'itérations, pas un one-shot. La démo a des `alt` vides et ne publie aucun code. |
| **Connus (2026-12-05), contrôle de fraîcheur** | | | | | | |
| microsoft/hve-core **v4.0.0** (2026-12-17) | Méthode RPI pour Copilot | S'inspirer, inchangé | Adopter/Intégrer, inchangé (refaire le fork sur `stable` v4) | Adopter/Intégrer, inchangé | vigilance | Majeure : télémétrie remplacée par une capture OTel opt-in, prompts devenus skills et agents, **sous-agents de revue supprimés** au profit d'une orchestration parallèle générique, 5 ou 6 plugins. Toujours aucun support Claude Code. CE : 95 scripts du dépôt exigent PowerShell 7.4. |
| google/elephant-goldfish-model | Spec puis revue à contexte vierge | À trancher, inchangé | Tester, inchangé | Adopter/Intégrer, inchangé | vigilance | Pas de release depuis v0.2.0. Dépendances épinglées par hash, garde du relecteur sous OpenCode V2, worktrees Claude Code exclus. |
| stablyai/orca | IDE multi-agents | Hors périmètre, inchangé | Écarter, inchangé | S'inspirer, inchangé | bloquant | Voir l'alerte. CE : licence corrigée, MIT (Lovecast Inc.), pas commerciale. |
| mvanhorn/last30days-skill v5.1.0 | Veille sur les réseaux sociaux | Écarter, inchangé | Écarter, inchangé | S'inspirer, inchangé | bloquant | Voir l'alerte. |
| StarTrail-org/PixelRAG | RAG visuel sur captures | À trancher, inchangé | Veille, inchangé | Adopter/Intégrer, inchangé | vigilance | Issue #116 fermée le 2026-12-08, réponse à lire avant le test dans librarian-bench. |
| google-research/harness2 | Harnais qui s'améliore seul | S'inspirer, inchangé | **Veille** (était S'inspirer) | Adopter/Intégrer, inchangé | **bloquant** | Aucun commit depuis le 2026-11-02 alors que des PR externes arrivent : gel côté mainteneurs. CE vérifiée : le composant `third_party/wb_runner` (WorkBuddy Bench, Tencent) exclut l'UE ; `SECURITY.md` absent. |
| MiniCPM5-15B-A2.5B (Artificial Analysis) | SLM MoE local | Intégrer, inchangé | Tester, inchangé | Adopter/Intégrer, inchangé | vigilance | Pas de nouvelle version. AA donne un Intelligence Index de 11, égal à la médiane de sa catégorie, ce qui relativise le titre de l'article. |
| MemRSI (dair.ai) | Mémoire auto-améliorée | S'inspirer, inchangé | S'inspirer, inchangé | S'inspirer, inchangé | vigilance | **Code officiel publié le 2026-12-03** (`Litong-Liu/MemRSI`, MIT), manqué par la vérification du jour ; risque d'empoisonnement mémoire si l'auto-évolution tourne sans contrôle humain. |
| VoltAgent/awesome-design-md | Exemples de DESIGN.md | S'inspirer, inchangé | Écarter, inchangé | S'inspirer, inchangé | vigilance | Rien de neuf. |
| nihui/h3-ncnn-vulkan | Vidéo et audio locaux | Hors périmètre, inchangé | Écarter, inchangé | S'inspirer, inchangé | bloquant | Optimisations seulement ; l'exclusion de l'UE tient. |
| sdlc.edebost.com/fr/agents/linear/ | Fiche « Linear Agent » de l'observatoire | S'inspirer, inchangé | S'inspirer, inchangé | Adopter/Intégrer, inchangé | ok | Une fiche de plus dans le cadre connu : prix, BYOK depuis le 2026-11-12, résidence UE partielle, calcul facturé en crédits Linear même avec sa propre clé. |

## Fiches détaillées

### *Unhobbling agent harnesses* (Lance Martin, claude.dev, 2026-12-08)

**Faits lus.**
- Thèse : la structure ajoutée pour compenser les anciens modèles bride les modèles récents et coûte sans rien rapporter.
- Effets mesurés sur un banc de support de 44 tickets, où les anti-patterns ont été plantés par les auteurs (auto-mesuré) :

| Anti-pattern | Effet |
|---|---|
| Rituel de vérification | +23 % de coût |
| Relecteur à chaque appel d'outil | +89 % de coût, sans gain de précision |
| Délégation imposée | +55 % de coût |
| Consignes en MAJUSCULES (« IMPORTANT ») | +11 % de coût |
| Budget de 6 000 jetons | 41 % de tickets résolus, contre 100 % à 40 000 |

- Retirer les huit ensemble : −23 % de coût et précision de 99,1 à 99,9 %.
- Affirmé sans données publiées :
  - le prompt système de Claude Code a perdu plus de 80 % de son texte sans perte mesurable ;
  - un agent avec des skills bat souvent des sous-agents spécialisés.

**Mécanisme différenciant.** L'article ne propose pas d'outil : il remet en cause des choix de ta configuration.
- **Ce qu'il vise chez toi (déduit)** :
  - des consignes rituelles dans `CLAUDE.md` (« Ne jamais sauter le second avis ») ;
  - des rôles fixes de sous-agents (dev-story, second-avis, reviewer) ;
  - des majuscules d'insistance.
- **Ce qu'il ne vise pas** : la revue d'une story *finie* contre des critères clairs, qu'il recommande au contraire.
- **Pourquoi la délégation imposée ne s'applique pas telle quelle** : son surcoût est mesuré avec un seul modèle. Ta chaîne délègue à un modèle moins cher, et tes mesures (1,18 à 1,60 $ par story, contre 6,77 à 7,31 $ avec `bmad-code-review`) viennent de là.

**Décision.**
- *Perso : À trancher, avec le test T21.* Le banc de l'article est un jouet et le tien est réel ; on mesure avant de changer quoi que ce soit.
- *Collègues : Adopter/Intégrer.* C'est le message le plus utile de la vague pour un atelier « harnais sobre » : moins de structure, des critères de fin plutôt que des rituels.

### OCRia-nano (LlamaIndex, v1.5)

**Faits lus.**
- **Architecture** : pipeline ONNX de 32 M de paramètres (détecteur de lignes, routeur vers 4 reconnaisseurs, LayoutNet avec tête de tableaux).
- **Exécution** : uniquement via LiteParse (Apache-2.0, CLI, Python, Node, WASM, Windows). Ni llama.cpp, ni Ollama, ni vLLM, ni transformers.
- **Scores** (auto-mesurés ; ParseBench appartient à LlamaIndex) :

| Banc | OCRia-nano | PaddleOCR-VL-1.8 (GPU) |
|---|---|---|
| ParseBench-2 | 63,1 | 74,5 |
| olmOCR-Bench | 64,0 | 81,7 |

- **Points faibles** : graphiques (3,5) et anciens scans (28).

**Décision.** OCRia-nano ajouterait à librarian-bench un point « CPU seul, 55 Mo », qui colle au PC pro 16 Go. *Correction après la phase 0 de T22 (même jour)* : le banc ne lit encore ses PDF qu'avec pypdfium2 (Docling prévu mais pas branché, MarkItDown absent), et sur ses PDF numériques OCRia-nano n'apporte rien ; voir `tests-pratiques/T22-ocria-nano/resultats.md`. La licence des poids le réserve à l'évaluation chez un grand compte.

### Strata

**Mécanisme différenciant.** Strata garde les experts chauds du MoE sur le GPU, calcule les autres sur le CPU et ajoute du décodage spéculatif (n-gram, MTP). C'est l'approche du `--n-cpu-moe` de llama.cpp, empaquetée en un clic. Ses benchmarks contre llama.cpp b12973 sont communautaires, pas indépendants.

**Décision.**
- *Perso : À trancher*, seulement dans un bac à sable, depuis le dépôt officiel, contre `llama-server` déjà prévu dans slm-quality-bench.
- *Clients : Écarter* (installation par `iex`, binaires non signés, téléchargements depuis ModelScope, un seul mainteneur).
- *Collègues : cas d'école* d'hygiène de la chaîne d'approvisionnement (faux site malveillant, inflation d'étoiles).

### open-factory-spec (Warp)

C'est un vocabulaire proche de BMAD suivi de ta chaîne de revue, mais déclaratif et portable : `factory.yaml`, blueprints à transitions en langage naturel, gates humains, *scorers*, benchmarks rejoués sur des SHA figés.

L'idée à reprendre, pour agent-cost-kit et banc-rejeu : versionner la configuration de la chaîne avec un banc de rejeu attaché.

Rien d'exécutable sans le cloud Warp, qui en plus n'exécute pas ce schéma tel quel.

## Clients grands comptes
- **hve-core v4.0.0** : refaire le fork interne sur la branche `stable` v4. Point de discussion : la télémétrie passe en OTel opt-in, ce qui est un argument RSSI favorable. La narration passe par Azure Speech, à couper en air-gap.
- **OCRia-nano** : bon exemple d'un poids « open » qui ne l'est pas commercialement. À ajouter au mémo des 6 pièges (§4.1).
- **open-factory-spec** : bonne grille de lecture pour une « usine logicielle » client, mais aucun runtime auto-hébergeable vérifié.
- **Strata et orca** : à écarter, et à citer comme contre-exemples devant un RSSI.

## Collègues
- **Flash de 15 min, « harnais sobre »** : l'article *Unhobbling*, plus hve-core v4 qui supprime ses sous-agents de revue. Deux éditeurs vont dans le même sens le même mois.
- **Flash de 15 min, hygiène supply-chain** : faux site de Strata, inflation d'étoiles, changelog d'orca qui évite le mot « sécurité », licence OCRia-nano.
- **Rien d'urgent à diffuser** sur le post LinkedIn, Qwen-SVG, neudecide ni la quant LookAtMyQuant.

## Tests proposés (à valider par Anaël, rien lancé)
- **T21, audit *Unhobbling* de la configuration.**
  - Rejouer 3 stories déjà mesurées dans banc-rejeu avec deux variantes :
    - (a) `CLAUDE.md` débarrassé des consignes rituelles et des majuscules ;
    - (b) une session Opus seule avec skills, sans la chaîne de sous-agents.
  - Les comparer à la chaîne actuelle.
  - **Critère fixé avant les runs** : on adopte une variante si elle coûte au moins 15 % de moins, sans constat Important manqué de plus que la référence.
  - Budget : phase 0 sous 0,50 $, plafond 8 $.
- **T22, OCRia-nano dans librarian-bench.**
  - Faire passer LiteParse sur le corpus du banc à côté de Docling et MarkItDown, sur CPU seul.
  - **Critère fixé avant les runs** : on garde le bras si sa qualité de réponse est à 5 points ou moins de Docling, pour au moins 3 fois moins de temps CPU.
  - Coût nul en API (calcul local).

## Mises à jour appliquées le 2026-12-20
- 11 nouvelles entrées dans `bilan.json` et `donnees.json`, alertes `strata` et `ocria-nano`, `verifie_le` à 2026-12-20 pour les 11 ressources connues, notes enrichies (hve-core, orca, last30days, harness2, PixelRAG).
- Pages régénérées, audit sans erreur de structure ni de parité. Le guide pédagogique (`guide-liens.json`) n'a pas été complété.

## Contre-expertise Antigravity (2026-12-20)
Rapport : `synthese/contre-expertise-2026-12-20-antigravity.md`. Chaque écart rouge a été revérifié à la source (`gh api`, carte Hugging Face) avant correction.

| Écart | Revérification | Suite donnée |
|---|---|---|
| harness2 : exclusion UE manquée | **Confirmé** : `third_party/wb_runner/LICENSE` (WorkBuddy Bench, Tencent) « not intended for use within the European Union », clause prévalente ; `SECURITY.md` en 404. Le cœur reste Apache-2.0. | `bloquant` + alerte ; Clients GC passe à Veille ; Collègues inchangé (le contenu reste un bon support, et devient un cas d'école de licence). Exemple ajouté au piège 1 du mémo §4.1. |
| MemRSI : code publié | **Confirmé** : `Litong-Liu/MemRSI`, MIT, créé le 2026-12-03, citation de l'arXiv 2611.36706. | Licence et note corrigées, risque `vigilance`. |
| orca : licence fausse | **Confirmé** : MIT (Lovecast Inc.). | Licence corrigée ; verdicts inchangés. |
| orca : consigne v1.4.310 introuvable | **Infirmé** : toujours en ligne (ligne 693 du corps de la release, le 2026-12-20). | Alerte maintenue. |
| LookAtMyQuant : pas un « quant 2 bits » | **Confirmé en partie** : le nom désigne 3,5 Go de RAM + 10,6 Go sur flash, construit depuis des poids distillés 2 bits. | Description corrigée ; verdicts inchangés. |
| Strata : licence mixte | **Confirmé, et plus grave** : le vecteur « experimental-speed-projection » est une projection de la direction de refus, qui retire les refus de sécurité ; licence Qwen Community 1.0. | Alerte et note complétées. |
| open-capture : Clients GC | Arbitrage : risque DLP (enregistrement d'écran et de frappes), ffmpeg et Node 22 sans droits admin, pas d'Azure DevOps. | Clients GC passe de Tester à Écarter (démo synthétique hors poste seulement). |
| hve-core v4 : PowerShell 7.4 | **Confirmé** : 95 fichiers `#Requires -Version 7.4`. | Note de conformité complétée. |
| AutoFA : détecteurs sans isolation | Accepté sur la description du README. | Risque `vigilance`. |
| Qwen-SVG : XSS par SVG | Accepté (un SVG peut contenir du JavaScript). | Note complétée. |
| CVE ncnn et onnxruntime | **Confirmé le 2026-12-20 (contre-expertise intégrale, puis NVD/GHSA)** : ncnn CVE-2026-50144, 112073, 112074 ; les CVE-2026-14647, 28500 et 115919 visent le paquet Python `onnx` (corrigées en 1.22.0), pas onnxruntime. | Notes de conformité de h3-ncnn-vulkan et neudecide complétées. |
| Incohérences internes du complément | Confirmé (ligne OCRia-nano, section « non appliquées »). | Corrigé. |
