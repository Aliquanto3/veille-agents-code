# Contre-expertise croisée en aveugle — Vague du 2026-12-20 (Antigravity)

> **Date** : 2026-12-20  
> **Cible** : `sources/2026-12-20-liste.txt` (22 URL) face à `synthese/complement-2026-12-20.md` et `synthese/bilan.json`.  
> **Harnais / modèle auditeur** : Antigravity — 4 sous-agents `research` parallèles en modèle principal (Gemini Helium XHigh), en **isolement aveugle strict** (zéro lecture de `synthese/`, `recherche/` ou `data/` avant figeage des verdicts).  
> **Arbitrage primaire post-aveugle** : vérifications ciblées en lecture seule via `gh api`, `search_web` et lecture de `tests-pratiques/T22-ocria-nano/resultats.md`. Aucun fichier suivi modifié, rien d'installé, aucun test payant lancé.

---

## 1. Résumé exécutif

Sur les **22 ressources** auditées :
- **7 divergences / alertes majeures (🔴)** méritent correction ou arbitrage prioritaire avant diffusion client ou mise à jour du guide HTML (`harness2`, `MemRSI`, `orca`, `Strata`, `LookAtMyQuant-Qwen4`, `open-capture`, `hve-core v4.0.0`).
- **10 nuances / angles morts / incohérences documentaires (🟠)** complètent l'évaluation existante sans forcément inverser la décision finale (`AutoFA`, `h3-ncnn-vulkan`, `neudecide`, `awesome-design-md`, `Qwen-SVG`, `SGF`, `Unhobbling`, `PixelRAG`, `sdlc.edebost/linear`, `last30days`, plus 2 incohérences entre `complement-2026-12-20.md` et `bilan.json`).
- **5 convergences franches (🟢)** sur la décision et le niveau de risque (en incluant la preuve empirique **T22 phase 0** sur `OCRia-nano`).

**Auto-critique de transparence (apports réciproques des deux harnais)** :
- La contre-expertise aveugle (Antigravity) a repéré des angles morts majeurs manqués par la veille existante : **l'exclusion territoriale UE de `google-research/harness2`**, le **dépôt officiel MIT de `MemRSI`**, la **licence `MIT` réelle d'`orca`**, la **licence mixte `Qwen Community License 1.0` embarquée dans `Strata`**, le **vrai sens de `-3.5-10.6GB` sur `LookAtMyQuant-Qwen4`**, le **prérequis PowerShell 7.4+ dans `hve-core`**, l'exécution *in-process* sans isolation OS d'`AutoFA`, et les CVE `ncnn` / `onnxruntime`.
- La veille existante (Claude Code) a repéré des faits manqués par les recherches web aveugles : le **faux site malveillant `strata-ai[.]net` (`#8547`)** et les **53 références `modelscope` dans `Strata`**, l'**endpoint non documenté `uploads.github.com` dans `open-capture`**, la **licence `MIT` propre + zéro dépendance npm de `open-capture`**, la **résolution du post LinkedIn `lnkd.in/p/e7TB62y8`**, la **sortie `last30days v5.0/v5.1`**, et la **mesure empirique T22 phase 0** (`LiteParse 2.26.0` / `OCRia-nano`).

---

## 2. Matrice différentielle complète (22 ressources)

Convention d'axes : `perso_projets` / `clients_gc` / `collegues` (`risque`).

| # | Ressource | Clé `bilan.json` | Existant (`bilan.json` / complément) | Aveugle (Antigravity, figé avant lecture) | Statut | Écart principal (arbitré à la source primaire) |
|---|---|---|---|---|---|---|
| 1 | `google-research/harness2` | `harness2` | `S'inspirer` / `S'inspirer` / `Adopter/Intégrer` (`vigilance`) | `S'inspirer` / `Écarter` / `Veille` (**`bloquant`**) | 🔴 | **Exclusion UE explicite** dans `third_party/wb_runner/LICENSE` + `SECURITY.md` **404** + réécriture autonome des garde-fous. |
| 2 | `MemRSI` (`2611.36706`) | `memrsi` | `S'inspirer` / `S'inspirer` / `S'inspirer` (`ok`) | `S'inspirer` / `S'inspirer` / `Veille` (`vigilance`) | 🔴 | **Erreur factuelle** : « aucun code officiel » est faux — `Litong-Liu/MemRSI` (**MIT**, 20★, 1er auteur Litong Liu) est publié depuis le 2026-12-03. + risque poisoning si auto-évolution active. |
| 3 | `stablyai/orca` | `orca` | `Hors périmètre` / `Écarter` / `S'inspirer` (`bloquant`) | `S'inspirer` / `Écarter` / `Veille` (`vigilance`) | 🔴 | **Erreur de licence** dans `bilan.json` (`Commercial` au lieu de **`MIT`, Lovecast Inc.**). Note fuite mémoire `v1.4.310` non retrouvée dans le body actuel de la release. Ratio **197 417★ / 222 watchers (0,11 %)**. |
| 4 | `Niko1221/Strata` | `strata` | `À trancher` / `Écarter` / `Veille` (`bloquant`) | `S'inspirer` / `Veille` / `Veille` (`vigilance`) | 🔴 | **Complémentaire** : `Strata` embarque un fichier `.gguf` sous **`Qwen Community License 1.0`** (non-OSI) + 31 Go RAM / 8 Go VRAM insuffisants pour `Qwen3.8-Flash-Next`. **Existant confirmé** sur `#8547` (Armorsteal), `#6270` et `modelscope`. |
| 5 | `Qwen4-35B-A3B-LookAtMyQuant-3.5-10.6GB` | `lookatmyquant-qwen4` | `Écarter` / `Écarter` / `Veille` (`vigilance`) | `Écarter` / `Écarter` / `Veille` (`vigilance`) | 🔴 | **Erreur technique de descriptif** : ce n'est **pas** un « quant 2 bits », mais **3,5 Go RAM pic + 10,6 Go split froid** sur flash/NVMe (18,56 Go disque total). `3,06 tok/s` sur H100 confirmé. |
| 6 | `awesome-llm-apps/plugins/open-capture` | `open-capture` | `À trancher` / `Tester` / `Veille` (`vigilance`) | `S'inspirer` / `Écarter` / `S'inspirer` (`vigilance`) | 🔴 | **Divergence `clients_gc`** (`Tester` vs `Écarter`). Existant **confirmé** sur `LICENSE` = `MIT`, zéro dép. npm et mention `uploads.github.com`. Risque DLP (écran + frappes) + FFmpeg/Node 22 sans admin + pas d'ADO. |
| 7 | `microsoft/hve-core` (`v4.0.0`) | `hve-core` | `S'inspirer` / `Adopter/Intégrer` / `Adopter/Intégrer` (`vigilance`) | `S'inspirer` / `Tester` / `Adopter/Intégrer` (`ok`) | 🔴 | `v4.0.0` confirmé (`2026-12-17`, OpenVEX + SPDX + sigstore, 5 plugins). Mais **126 occurrences de `7.4`** : prérequis **PowerShell 7.4+** (bloquant sur Windows 11 managé limité à PS 5.1). |
| 8 | `NVIDIA/AutoFA` | `autofa` | `S'inspirer` / `Veille` / `Veille` (`ok`) | `S'inspirer` / `S'inspirer` / `Tester` (`vigilance`) | 🟠 | `SECURITY.md` précise que les détecteurs Python générés tournent **in-process sans isolation OS** + serveur mono-tenant → passer `risque` à `vigilance`. |
| 9 | `mvanhorn/last30days-skill` | `last30days` | `Écarter` / `Écarter` / `S'inspirer` (`bloquant`) | `S'inspirer` / `Écarter` / `Veille` (`bloquant`) | 🟠 | Existant à jour sur `v5.0/v5.1` (Windows natif). L'aveugle ajoute les **risques ToS** (cookies `auth_token`/`ct0`), les coûts ScrapeCreators/X API et la possibilité de réutiliser l'idée **RRF + clustering** isolée des secrets. |
| 10 | `claude.dev/blog/unhobbling-agent-harnesses/` | `unhobbling` | `À trancher` / `S'inspirer` / `Adopter/Intégrer` (`ok`) | `Intégrer` / `S'inspirer` / `Adopter/Intégrer` (`vigilance`) | 🟠 | `À trancher` (avec **T21**) est plus rigoureux qu'`Intégrer` aveugle. Ajouter en nuance la tension avec SOC 2 / DORA / HIPAA, les dépôts legacy et les SLM (risque de sur-élagage). |
| 11 | `MiniCPM5-15B-A2.5B` (AA) | `minicpm5-15b` | `Intégrer` / `Tester` / `Adopter/Intégrer` (`vigilance`) | `Intégrer` / `Tester` / `S'inspirer` (`vigilance`) | 🟠 | Écart à clarifier face à `Qwen4-35B-A3B` (score AA **24** pour ~3–3,8B actifs backbone + 20B n-gram/2B MTP vs MiniCPM5 score AA **11**). Existant ajoute `AA-Omniscience = -2` (très pertinent). |
| 12 | `StarTrail-org/PixelRAG` | `pixelrag` | `À trancher` / `Veille` / `Adopter/Intégrer` (`vigilance`) | `À trancher` / `Tester` / `S'inspirer` (`vigilance`) | 🟠 | Ajouter **injection de prompt visuelle** (invisible aux filtres texte) + `headless_shell` Linux-only (Windows exige `CHROME_PATH`). `11 476★ / 38 watchers`, issue `#116` fermée le 2026-12-08 (réponse à lire). |
| 13 | `VoltAgent/awesome-design-md` | `awesome-design-md` | `S'inspirer` / `Écarter` / `S'inspirer` (`vigilance`) | `S'inspirer` / `S'inspirer` / `S'inspirer` (`vigilance`) | 🟠 | `Écarter` GC est juste pour copier les marques/styles tiers, mais le **format `DESIGN.md`** (pour DS/DSFR maison) reste `S'inspirer`. Ajouter le risque **supply-chain de prompts** (injection dans `.md`) et `npx getdesign` non audité. `142 991★ / 514 watchers`. |
| 14 | `arXiv:2612.17084` (SGF) | `sgf-2612-17084` | `S'inspirer` / `Veille` / `Veille` (`vigilance`) | `S'inspirer` / `Veille` / `Veille` (`vigilance`) | 🟠 | Convergence de verdicts. Nuances méthodologiques à ajouter : **pas de baseline RAG/BM25** de taille disque équivalente (~7–52 Mo), 1 seul modèle 2B, et exigences CMEK / anti-poisoning sur l'*orbital memory* disque. |
| 15 | `sdlc.edebost.com/fr/agents/linear/` | `sdlc-edebost` | `S'inspirer` / `S'inspirer` / `Adopter/Intégrer` (`ok`) | `S'inspirer` / `Écarter` / `S'inspirer` (`vigilance`) | 🟠 | Fiche Atlas `CC BY 4.0` = `ok`, mais **Linear Agent** lui-même n'est pas auto-hébergeable, garde son **plan de contrôle global aux US** même en région UE et n'a pas de connecteur ADO natif. Distinguer fiche vs outil. |
| 16 | `warpdotdev/open-factory-spec` | `open-factory-spec` | `S'inspirer` / `Veille` / `S'inspirer` (`vigilance`) | `S'inspirer` / `Veille` / `S'inspirer` (`ok`) | 🟠 | **Convergence exacte sur les 3 axes.** `vigilance` justifié par l'absence de runtime neutre (Warp Factories ZDR/VPC = Enterprise only) ; noter aussi `CVE-2026-48731` sur le client terminal Warp (Linux). |
| 17 | `nihui/h3-ncnn-vulkan` | `h3-ncnn-vulkan` | `Hors périmètre` / `Écarter` / `S'inspirer` (`bloquant`) | `Écarter` / `Écarter` / `S'inspirer` (`bloquant`) | 🟠 | **Bloquant UE confirmé.** L'aveugle ajoute **3 CVE 2026 sur `Tencent/ncnn`** (dont `CVE-2026-50144`, CVSS **7,1**, `.param` hors limites). Version `ncnn` embarquée non vérifiée. |
| 18 | `llamaindex/OCRia-nano` | `ocria-nano` | `À trancher` / `Écarter` / `S'inspirer` (`bloquant`) | `À trancher` / `Écarter` / `S'inspirer` (`bloquant`) | 🟢 | **Convergence totale** sur les 3 axes et le bloquant licence (`< 2 M$` CA et levée + anti-concurrence LlamaParse). Preuve empirique **T22 phase 0** respectée (`LiteParse 2.26.0` Windows natif, `ORT_DISABLE_TELEMETRY=1`, `pypdfium2` 300× plus rapide sur PDF numériques). *Incohérence interne dans le complément l. 36 vs l. 106.* |
| 19 | `google/elephant-goldfish-model` | `elephant-goldfish` | `À trancher` / `Tester` / `Adopter/Intégrer` (`vigilance`) | `À trancher` / `Tester` / `Adopter/Intégrer` (`ok`) | 🟢 | **Convergence exacte sur les 3 axes.** Conserver `vigilance` (coût tokens des revues complètes, scripts Windows 11 natif sans WSL à vérifier ; `egm-lite` v0.2.0 à tester). |
| 20 | `neuphonic/neudecide` | `neudecide` | `Hors périmètre` / `Veille` / `Veille` (`ok`) | `Hors périmètre` / `Veille` / `Veille` (`vigilance`) | 🟢 | Convergence exacte sur les 3 axes (anglais seul, 43 Mo ONNX, poids HF gated). Vigilance mineure : épingler `onnx`/`onnxruntime` face aux CVE 2026 (`CVE-2026-14647`, `CVE-2026-28500`, `CVE-2026-115919`). |
| 21 | `QwenLM/Qwen-SVG` | `qwen-svg` | `Hors périmètre` / `Veille` / `Veille` (`vigilance`) | `Écarter` / `Écarter` / `Veille` (`bloquant`) | 🟢 | Aucune licence, aucun code, aucun poids (`arXiv:2612.15631`). Relever le risque **XSS structurel** (décodeur JS embarqué dans le SVG généré) si jamais rendu hors sandbox. |
| 22 | `lnkd.in/p/e7TB62y8` | *(absent de `bilan.json`)* | `S'inspirer` / `Veille` / `Veille` (`ok`) *(dans complément)* | `À trancher` / `Hors périmètre` / `Hors périmètre` (`non résolu`) | 🟢* | Non vérifiable en aveugle via `search_web` (lien court LinkedIn opaque / mur d'auth). Bonne pratique : **canoniser les `lnkd.in`** dans `sources/*.txt`. |

---

## 3. Détail des 7 divergences / alertes majeures (🔴)

### 🔴 1. `google-research/harness2` — Exclusion territoriale UE + `SECURITY.md` absent
- **Preuve primaire vérifiée (`gh api`, 2026-12-20)** :
  - `third_party/wb_runner/LICENSE` contient mot pour mot :
    > `Copyright (C) 2026 Tencent. All rights reserved. WorkBuddy Bench IS NOT INTENDED FOR USE WITHIN THE EUROPEAN UNION.`  
    > `0. Additional Territorial Limitation — *WorkBuddy Bench IS NOT INTENDED FOR USE WITHIN THE EUROPEAN UNION.* IN THE EVENT OF ANY CONFLICT, THIS CLAUSE SHALL PREVAIL.`
  - `SECURITY.md` renvoie **HTTP 404** (et l'absence d'éligibilité au Google OSS VRP est signalée).
  - `pushed_at` confirmé au `2026-11-02` (`30 528★ / 134 watchers`).
- **Pourquoi c'est critique** : `bilan.json` classait `harness2` en `risque: "vigilance"` / `collegues: "Adopter/Intégrer"` / `clients_gc: "S'inspirer"` sans aucune mention de l'exclusion UE ni de la surface d'auto-modification des garde-fous.
- **Correction proposée** : passer `conformite.risque` à `"bloquant"`, ajouter un champ `alerte` (« Piège `third_party/` : `wb_runner` / WorkBuddy Bench exclut l'UE + absence de `SECURITY.md` + garde-fous mutables »), passer `clients_gc` à `"Écarter"` et `collegues` à `"Veille"` (cas d'école flash sécu dépendances `third_party/`).

### 🔴 2. `MemRSI` (`arXiv:2611.36706`) — Dépôt officiel MIT bien publié
- **Preuve primaire vérifiée (`gh api`, 2026-12-20)** :
  - `github.com/Litong-Liu/MemRSI` existe (`created_at: 2026-12-03`, `pushed_at: 2026-12-06`, **`license: MIT`**, 20★).
  - Son `README.md` cite `arXiv:2611.36706` avec `author = {Liu, Litong, ...}` (premier auteur du papier) et pointe vers `litong-liu.github.io/MemRSI/`.
- **Correction proposée** : corriger `"Toujours aucun code officiel"` / `"Papier arXiv (code non publié)"` dans `bilan.json` et `complement-2026-12-20.md`. Ajouter une réserve **`vigilance`** : l'auto-évolution récursive sans validation humaine ni banc anti-poisoning expose à l'**empoisonnement mémoire** et au ***reward hacking***.

### 🔴 3. `stablyai/orca` — Licence `MIT` réelle + ratio étoiles/watchers + note `v1.4.310` non confirmée
- **Preuves primaires vérifiées (`gh api`, 2026-12-20)** :
  - `LICENSE` = **`MIT License`, `Copyright (c) 2026 Lovecast Inc.`** (`bilan.json` indique à tort `"Commercial / Produit d'appel Stably QA"`).
  - Ratio **`197 417★ / 222 watchers` (0,11 %)** — **3,8 fois plus disproportionné** que `Strata` (`0,43 %`).
  - La « consigne interne évitant de qualifier les correctifs de sécurité » citée dans `complement-2026-12-20.md` pour `v1.4.310` **n'apparaît pas dans le corps actuel de la release GitHub `v1.4.310`** (vérifié via `gh api repos/stablyai/orca/releases/tags/v1.4.310`). Soit la note a été éditée après coup, soit elle provient d'un autre emplacement (`CHANGELOG.md`, commit) : **archiver la preuve exacte avant de la citer devant un client ou en atelier**.
  - > **Erratum (2026-12-20, contre-expertise intégrale puis revérification Claude Code)** : ce constat est **infirmé**. Le corps de la release `v1.4.310` contient bien, ligne 693, la consigne « Release notes/posts must never use wording implying a security/privacy issue or past unsafety » (relu via `gh api repos/stablyai/orca/releases/tags/v1.4.310`). `complement-2026-12-20.md` avait raison ; l'alerte de `bilan.json` est maintenue.
- **Éléments de sécurité confirmés (aveugle)** : télémétrie PostHog US opt-out par défaut (`us.i.posthog.com`, `disableTelemetry` v1.4.295 / `DO_NOT_TRACK=1`), mode YOLO/`--dangerously-skip-permissions` par défaut sans sandbox OS (`git worktree` ≠ sandbox), politique `SECURITY.md` publiant les GHSA uniquement pour `Critical`.
- **Correction proposée** : corriger `conformite.licence` en `"MIT (Lovecast Inc.)"` tout en maintenant `clients_gc: "Écarter"` et `risque: "bloquant"`, ajouter le ratio `197k★ / 222 watchers` et vérifier/sourcer précisément l'allégation `v1.4.310`.

### 🔴 4. `Niko1221/Strata` — Licence mixte (`Qwen Community License 1.0`) + adéquation matérielle
- **Preuves primaires vérifiées (`gh api`, 2026-12-20)** :
  - **Confirmés de l'existant** : `#8547` ouverte (`Unofficial impersonation site (strata-ai[.]net) distributing Armorsteal malware`), `#6270` ouverte (binaires non signés bloqués par Windows), **53 occurrences de `modelscope`** (`docs/SAFETY.md`, `terminal/tools/download_source.py`, `DownloadSourceSetting.tsx`), `66 516★ / 288 watchers` (`created_at: 2026-09-24`, `pushed_at: 2026-12-19`).
  - **Manqué par l'existant** : `docs/HOW_IT_WORKS.md` confirme que le dépôt **lui-même** embarque `terminal/data/experimental-speed-projection/Qwen3.8-Flash-Next-experimental-speed-projection.gguf` sous **`Qwen Community License 1.0`** (non-OSI : licence commerciale requise pour SaaS/MaaS ou *AI Work Assistant* dès le premier utilisateur, sans seuil de CA).
  - **Nuance matérielle** : `Qwen3.8-Flash-Next` (`IQ2_XS` ~54 Go) dépasse **31 Go RAM / 8 Go VRAM** ; en revanche, le README liste aussi **`Qwen4-35B-A3B`** et **`Ornith-1.5-35B-A3B` (MIT)**, plus réalistes si un bac à sable était réellement envisagé face à `llama-server`.
- **Correction proposée** : corriger `conformite.licence` en `"MIT (moteur) + Qwen Community License 1.0 (vecteur expérimental embarqué) ; poids selon modèle"` et préciser le choix du modèle (`Qwen4-35B-A3B` / `Ornith`, pas `Qwen3.8-Flash-Next`).

### 🔴 5. `shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-3.5-10.6GB` — Pas un « quant 2 bits »
- **Preuve vérifiée (`search_web` model card HF)** :
  - Le suffixe `-3.5-10.6GB` signifie **3,5 Go de RAM pic** (couches denses + tête + experts chauds) **+ 10,6 Go de split froid sur stockage flash/NVMe** (total réel sur disque : **18,56 Go**, 15,62 Go froids, lus via `os.pread` — appel POSIX absent de Python standard sous Windows natif).
  - Débit confirmé : **3,06 tok/s sur H100** (mode `stock`, 85,17 % ; mode `fast`, 74,90 %).
  - Licences : outil `LookAtMyQuant` (`lamq`) = MIT ; modèle de base `Qwen/Qwen4-35B-A3B` = Apache-2.0 (sans exclusion UE).
- **Correction proposée** : garder `Écarter` / `Écarter` / `Veille`, mais corriger la description technique (« Quant 2 bits » → « split streaming NVMe 3,5 Go RAM + 10,6 Go flash, 18,56 Go disque »).

### 🔴 6. `awesome-llm-apps/plugins/open-capture` — Arbitrage `clients_gc` (`Tester` vs `Écarter`)
- **Preuves primaires vérifiées (`gh api`, 2026-12-20)** :
  - `LICENSE` propre au plugin = **`MIT License`**, `package.json` = **`zero-dependency`** (Node `>=22.0.0`, aucun `postinstall`, pas de clé `dependencies`). Sur ce point, **la veille existante avait raison** (le Lot 4 aveugle n'avait vu que l'Apache-2.0 du dépôt parent).
  - `skills/capture-share/SKILL.md` confirme bien la mention **`uploads.github.com` user-attachment upload**.
- **Point de friction réel (`clients_gc`)** : classer `Tester` en Grand Compte suppose un environnement non managé/sans données sensibles. En mission standard : **capture d'écran + timeline clavier/souris** (risque DLP malgré floutage 2 passes), **Node ≥ 22 + FFmpeg** (licence GPL potentielle si build avec `libx264`) sans droits admin sur Windows 11 managé, absence d'Azure DevOps, sous-dossier de monorepo sans SBOM/cycle de release dédié.
- **Arbitrage proposé** : passer `clients_gc` à **`Écarter`** en poste managé/prod, ou préciser explicitement `Tester` *uniquement* en bac à sable démo synthétique (sans `capture-share` ni données réelles).

### 🔴 7. `microsoft/hve-core` `v4.0.0` — Prérequis PowerShell 7.4+ sur Windows managé
- **Preuves primaires vérifiées (`gh api`, 2026-12-20)** :
  - Release **`v4.0.0`** confirmée (`2026-12-17`), hygiène supply-chain exemplaire (**OpenVEX + SPDX + sigstore + `gh attestation verify`**), 5 plugins (`base`, `delivery`, `experimentation`, `planning`, `trust-and-safety`).
  - **126 occurrences de `7.4`** dans le dépôt : le prérequis **PowerShell 7.4+ (`pwsh`)** peut bloquer les scripts sur les postes Windows 11 managés limités à PowerShell 5.1.
- **Correction proposée** : maintenir `clients_gc: "Adopter/Intégrer"` (sur fork interne `stable` v4), mais ajouter explicitement dans `conformite.note` le prérequis **PowerShell 7.4+** et la désactivation d'Azure Speech en air-gap.

---

## 4. Nuances, angles morts et hygiène documentaire (🟠)

1. **Incohérences internes entre `synthese/complement-2026-12-20.md` et `synthese/bilan.json`** :
   - **`ocria-nano`** : la ligne 36 du tableau du complément écrit `Intégrer (librarian-bench), T22 proposé`, alors que la ligne 106, `bilan.json` et `tests-pratiques/T22-ocria-nano/resultats.md` indiquent `À trancher`, `phase 0` exécutée le `2026-12-20` et `phase 1 suspendue`.
   - **État d'application** : la section « Mises à jour proposées (non appliquées) » (l. 149) est obsolète — `bilan.json` contient déjà les 10 nouvelles entrées (`verifie_le: "2026-12-20"`) et les contrôles de fraîcheur des 11 ressources connues. Seul `post-cpp-visuels` reste absent de `bilan.json` (à documenter explicitement).
2. **`NVIDIA/AutoFA`** : relever `conformite.risque` de `"ok"` à `"vigilance"` — le `SECURITY.md` avertit que les détecteurs Python générés s'exécutent *in-process* sans isolation OS et que `autofa serve --host` est mono-tenant (avec risque d'envoi de traces/secrets vers API LLM cloud).
3. **`nihui/h3-ncnn-vulkan`** : ajouter la trace des **3 CVE 2026 sur `Tencent/ncnn`** (`CVE-2026-50144` CVSS 7,1, `CVE-2026-112073`, `CVE-2026-112074`) et vérifier la version `ncnn` embarquée si jamais l'outil est mentionné comme cas d'école.
4. **`VoltAgent/awesome-design-md`** : ajouter la menace **supply-chain de prompts** (injection indirecte via `DESIGN.md` tiers lu par un agent avec shell) et préciser `npx getdesign` non audité ; dissocier la collection de marques (`Écarter` GC) du format `DESIGN.md` généré depuis le DS/DSFR interne (`S'inspirer` GC).
5. **`claude.dev` (*Unhobbling*)** : ne pas confondre béquilles cognitives obsolètes (à tester dans **T21**) et barrières déterministes de sécurité/conformité (DORA, SOC 2, HIPAA, hooks bloquants). Noter également le biais vendeur et l'absence de mesure sur SLM.
6. **`MiniCPM5-15B-A2.5B`** : vérifier pourquoi Artificial Analysis titre « n°1 < 4B actifs » avec un Intelligence Index de **11** alors que sa propre fiche attribue **24** à `Qwen4-35B-A3B` (backbone ~3–3,8B actifs + 20B n-gram + 2B MTP) — probablement lié à la date de publication ou au périmètre de comptage.
7. **`StarTrail-org/PixelRAG`** : ajouter le risque d'**injection de prompt visuelle** (non détectée par les filtres texte) et la contrainte Windows (`CHROME_PATH` requis). Lire la réponse de clôture de l'issue `#116` (`2026-12-08`) avant tout test dans `librarian-bench`.
8. **`arXiv:2612.17084` (SGF)** : noter l'absence de **baseline RAG/BM25** de taille disque comparable (~7–52 Mo) et les exigences CMEK / isolation inter-sessions / anti-poisoning liées à l'*orbital memory* sur disque.
9. **`sdlc.edebost.com/fr/agents/linear/`** : conserver `ok` pour le site Atlas (`CC BY 4.0`), mais signaler explicitement les limites de **Linear Agent** (pas de self-hosted, plan de contrôle US même en résidence UE, sous-traitants IA US, pas d'ADO natif).
10. **Mémo §4.1** : la vague fournit **deux** nouveaux cas d'école parfaits pour `docs/methode-veille-sota.md` §4.1 : **`OCRia-nano`** (piège poids OpenRAIL-M `< 2 M$` ≠ code Apache-2.0) **et `harness2`** (piège `third_party/wb_runner` excluant l'UE dans un dépôt Apache-2.0).

---

## 5. Plan d'arbitrage proposé à Anaël (aucun changement appliqué)

1. **Corriger les 4 erreurs factuelles vérifiées dans `synthese/bilan.json`** :
   - `harness2` → `risque: "bloquant"`, `clients_gc: "Écarter"`, `collegues: "Veille"` + `alerte` UE (`third_party/wb_runner/LICENSE`) et `SECURITY.md` 404.
   - `memrsi` → licence `MIT` (`Litong-Liu/MemRSI`), retirer « aucun code officiel », ajouter réserve poisoning (`risque: "vigilance"`).
   - `orca` → licence `MIT (Lovecast Inc.)` (au lieu de `Commercial`), ratio `197k★ / 222 watchers`, et vérifier/archiver la preuve exacte de la note `v1.4.310` avant toute réutilisation.
   - `lookatmyquant-qwen4` → remplacer « quant 2 bits » par « split streaming NVMe 3,5 Go RAM + 10,6 Go flash (18,56 Go disque) ».
2. **Compléter `strata`, `autofa`, `hve-core`, `open-capture`, `qwen-svg`, `h3-ncnn-vulkan`** :
   - `strata` : mentionner `Qwen Community License 1.0` embarquée et cibler `Qwen4-35B-A3B` / `Ornith-1.5-35B-A3B` (pas `Qwen3.8-Flash-Next`) pour un éventuel bac à sable.
   - `autofa` : passer `risque` à `"vigilance"` (exécution *in-process* sans isolation OS).
   - `hve-core` : noter le prérequis PowerShell 7.4+ et couper Azure Speech en air-gap.
   - `open-capture` : trancher `clients_gc` (`Écarter` vs `Tester` sous condition stricte démo synthétique hors poste managé).
   - `qwen-svg` : ajouter le risque XSS (JS embarqué dans SVG).
   - `h3-ncnn-vulkan` : mentionner les 3 CVE 2026 `Tencent/ncnn`.
3. **Réaligner `synthese/complement-2026-12-20.md`** (ligne 36 `ocria-nano`, section « Mises à jour proposées » l. 149) et canoniser `lnkd.in/p/e7TB62y8` dans `sources/2026-12-20-liste.txt`.
4. **Ajouter les lignes `OCRia-nano` et `harness2`** au mémo §4.1 de `docs/methode-veille-sota.md`, puis régénérer les pages HTML et relancer `scripts/audit_fraicheur.py`.

---

## 6. Limites de la contre-expertise

- Les 4 lots aveugles se sont appuyés sur `search_web` (synthèses indexées, sans lecture intégrale de tous les fichiers bruts). Les 7 divergences majeures ont ensuite été arbitrées par `gh api` en lecture seule ou `search_web` ciblé, mais n'ont **pas** été auditées ligne à ligne : code complet de `scripts/last30days.py` et `lib/vendor/bird-search/`, texte intégral HF de `ocria-nano-1-license` (clause territoriale UE à relire si dérogation payante un jour envisagée), workflows CI SHA-pinning des dépôts hors `hve-core`/`last30days`, et PDF complet de `arXiv:2612.17084`.
- Le lien `lnkd.in/p/e7TB62y8` est resté non résolvable via `search_web` sans session LinkedIn.
- Aucun test pratique exécuté dans cette contre-expertise (respect strict du périmètre non destructif).
