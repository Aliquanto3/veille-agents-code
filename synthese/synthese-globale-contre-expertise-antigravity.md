# Synthèse globale de la contre-expertise indépendante — Toutes les 6 vagues (137 ressources uniques)

> **Date** : 2026-12-05 | **Harnais** : Antigravity (18 sous-agents de recherche frontier en aveugle strict + vérifications croisées primaires NVD/CISA KEV/GitHub/arXiv/licences)
> **Couverture** : **100 % des liens évalués par Claude Code** across `sources/2026-10-liste-initiale.txt`, `2026-11-03`, `2026-11-04`, `2026-11-14`, `2026-11-15`, `2026-12-05` + les **10 outils hors-liste majeurs** du `synthese/bilan.json` (`Claude Security`, `OpenSpec`, `GitHub Spec Kit`, `feature-dev`, `Serena`, `Beads`, `Headroom`, `Snyk agent-scan`, `git-ai`, `agent-browser`).
> **Rapports détaillés associés** (aucun fichier existant du dépôt modifié) :
> - Vague du 2026-12-05 (29 ressources) : `synthese/contre-expertise-2026-12-05-antigravity.md`
> - Vagues de novembre 2026 (43 ressources) : `synthese/contre-expertise-2026-11-novembre-antigravity.md`
> - Vague initiale d'octobre 2026 actualisée au 05/12 (65 ressources) : `synthese/contre-expertise-2026-10-initiale-antigravity.md`

---

## 1. Bilan quantitatif de l'audit multi-harnais (validation de ton hypothèse modèles/efforts)

| Période | Méthode Claude Code utilisée | Ressources uniques | 🔴 Divergences / alertes majeures | 🟠 Nuances / angles morts | 🟢 Convergences | Principale cause des écarts |
|---|---|---:|---:|---:|---:|---|
| **Octobre 2026** *(24/10 + hors-liste)* | Chercheurs **Opus** en parallèle (`bmad-deep-recon`) + vérif. contexte vierge + **T1–T13 bis** | **65** | **18** *(27,7 %)* | **28** *(43,1 %)* | **19** *(29,2 %)* | Obsolescence J+42 (CVE/licences nov.–déc.) & **inversions Solo ↔ Grand Compte** *(très peu d'erreurs factuelles brutes en Axe 1)* |
| **Novembre 2026** *(03, 04, 14, 15/11)* | Sous-agents **`lookup` Haiku** + WebFetch rapide + T14–T18 | **43** | **13** *(30,2 %)* | **21** *(48,8 %)* | **9** *(20,9 %)* | **Erreurs factuelles Haiku**, faux négatifs Grands Comptes, issues AppSec/benchmarks non vérifiés |
| **Décembre 2026** *(05/12)* | Sous-agents **`lookup` Haiku** + WebFetch abstracts + T19/T20 | **29** | **10** *(34,5 %)* | **14** *(48,3 %)* | **5** *(17,2 %)* | **Erreurs factuelles directes**, verrou Ollama, faux négatifs projets/licences |
| **TOTAL CONSOLIDÉ** | **6 vagues complètes** | **137** | **41** *(29,9 %)* | **63** *(46,0 %)* | **33** *(24,1 %)* | **Le couple modèle + harnais + grille 3 axes change la décision sur ~30 % du corpus** |

### Ce que cette comparaison prouve factuellement
1. **Oui, le modèle et le niveau d'effort ont directement dégradé les vagues de novembre–décembre** : la bascule d'Opus multi-chercheurs (octobre) vers des sous-agents `lookup` Haiku lisant les seuls README/abstracts (novembre–décembre) explique la quasi-totalité des **erreurs factuelles directes** (`Deletion Tuning` prétendu sans code, `NVIDIA/auto-ontology` prétendu verrouillé sur NIM, `Switchyard` prétendu Linux-only, `octen.ai` amputé de ses embeddings #1 RTEB, `MemRSI` amputé de son ablation +5,6 pts sans RL, `aidlc-workflows` jugé sur sa v1 Markdown, `h3-ncnn-vulkan` sans son exclusion territoriale UE, `Olala`/`MiniCPM5`/`Granite Switch`/`Inkling 2 Mini` bloqués sur Ollama alors qu'ils tournent sur `llama.cpp` mainline).
2. **En revanche, les tests empiriques T1–T20 restent un actif exceptionnel** : sur ton poste perso Windows/Claude Max, les conclusions mesurées de T1 à T18 et T20 tiennent remarquablement bien (et sont même corroborées par des études indépendantes de fin 2026 comme **ETH Zurich**, **SkillsBench**, **Quesma/Wavect/JetBrains** sur `rtk`, et **`GitTested`** sur `floorplan`). Seules deux nuances méthodologiques s'appliquent : T7 sur `playwright-cli` (pénalisé sur 6 parcours courts, mais **4× plus économe que MCP sur workflows multi-étapes**) et T11 sur `clarity` (testé uniquement en réécriture, pas en mode `/clarity review` + `ask-author`).
3. **Le vrai biais transversal est la grille « Solo Claude Max + BMAD + Ollama »** : juger 137 outils au filtre unique d'un poste perso a masqué **les plus gros leviers Grands Comptes et Collègues** et laissé passer des risques critiques de licences/sécurité.

---

## 2. Alertes rouges Sécurité, Supply-Chain & Licences (Action immédiate)

À diffuser en **flash sécurité interne collègues** et à appliquer immédiatement dans tes audits clients et dans `bilan.json` :

| Niveau | Outil | Fait critique vérifié au 2026-12-05 | Action requise |
|---|---|---|---|
| 🚨 **CRITIQUE** | **`BerriAI/litellm`** | **2e compromission supply-chain le 21 oct. 2026** (`v1.107.0` PyPI + tags Docker `latest`/`main-latest` → `cook.pth`/`sitecustomize.py` `PRIVCOLLECT` + RAT) après celle de mars (`v1.82.7`/`8` via Trivy) + **3 CVE CISA KEV 2026** (`CVE-2026-40217` RCE root, `CVE-2026-42208` pre-auth SQLi, `CVE-2026-42271` OS cmd MCP) + `enterprise/` propriétaire. | **No-go absolu** ; audit compromission si présent chez client ; migrer vers **`agentgateway` (v1.8.1, Apache-2.0, Linux Foundation)**. |
| 🚨 **CRITIQUE** | **`cloudflare/security-audit-skill`** | **Gelé depuis 14 sept. 2026** (~91 PRs ouvertes, PR Win `#145` non mergée) + **Issue `#128` : effacement du vrai profil `HOME` utilisateur (`~/.claude/`, Python)** sous Windows faute de garde-fou fail-closed. | Retirer de « À trancher » ; **ne jamais lancer brut sous Win11** ; `S'inspirer` uniquement (6 phases + `coverage-ledger.json`). |
| 🚨 **CRITIQUE** | **`aquasecurity/trivy`** | **`CVE-2026-33634` (TeamPCP, 19 mars 2026)** : `v0.69.4` + 76/77 tags `trivy-action` + 7/7 `setup-trivy` compromis (cause directe du hack LiteLLM de mars). | **SHA-pinning intégral obligatoire** (`≥v0.76.2`, `trivy-action ≥v0.35.0`), miroir DB interne, arbitrer face à **Anchore `Syft + Grype`**. |
| 🚨 **CRITIQUE** | **`paperclipai/paperclip`** | **`CVE-2026-41679` (CVSS 10,0 RCE)**, `CVE-2026-41208` (CVSS 8,8–9,6), `GHSA-x8hx-rhr2-9rf7` (CVSS 9,6) + `/mcp/paperclip` rendu always-on le 2 déc. (`v2026.1202.0`). | Maintenir en **Écarter** absolu en entreprise. |
| 🚨 **HAUTE** | **`Graphify-Labs/graphify`** | **2 GHSAs critiques fin 2026** : `GHSA-pcc4-rvhr-2pr8` (exfil `#include` Fortran) + **`GHSA-g6c9-j4vm-mwq4` (fixé `v0.9.115`) : forced-SMB Win11 exposant NetNTLMv2**. | Si testé sur `librarian-bench` : version `≥v0.9.115`, mode `--no-llm`, dépôt de confiance / sandbox. |
| 🚨 **HAUTE** | **`firecrawl` & `apify-mcp-server`** | **`CVE-2026-116066`** (Firecrawl SSRF DNS rebinding + AGPL-3.0) ; **`CVE-2026-81093` (CVSS 8,7 SSRF)** sur Apify MCP + exécution **AWS US-only** même en `npx` + paiements `x402`/`Skyfire`. | Retirer `firecrawl` d'« Intégrer » en entreprise ; standardiser sur **`Crawl4AI` (Apache-2.0)** + **`Docling` (MIT)**. |
| 🚨 **HAUTE** | **`TencentDB-Agent-Memory`** & **`last30days`** & **`connectonion`** | **Stored Prompt Injection / Memory Poisoning** via XML non échappé (`TencentDB` `#2005` + SSRF `#672`) ; *lethal trifecta* indirecte sur `last30days` et `connectonion` (relais cloud + mail + shell). | **Écarter** en Grand Compte ; transformer en labos pédagogiques dans `devsecops-dojo`. |
| 🚨 **HAUTE** | **`Code Mode`** & **`Claude Ship`** & **`Claude Security`** | `Code Mode` : hooks `PreToolUse` sur `Bash` contournables sans matcher **`REPL`**, incompatible ZDR/HIPAA/gateways ; `Claude Ship` : **15–25 USD/PR**, exclu ZDR/HIPAA/CMEK/VPC/GitLab + prompt injection sur `PR Steward`/`Approvals` ; `Claude Security` : **>750k tokens**, 0 sandbox, piège ZDR Mythos/Fable sans **EFS**. | Bloquer `Code Mode` en prod entreprise ; n'autoriser `Claude Security` qu'avec EFS/ZDR validé et ciblage fin. |
| ⚖️ **JURIDIQUE** | **Pièges licences 2026** | **`MiniMax-H3` (`h3-ncnn-vulkan`)** : **exclusion légale UE** sur les poids ; **`CopilotKit/openbot`** : **`CopilotKit Intelligence` propriétaire + taxe 5 % spend LLM > 5 k USD/mois** ; **`oraios/serena` v2** : passé **`GPL-3.0-or-later`** (+ `CVE-2026-49471`) ; **`rtk` v1+** : **`BUSL-1.1`** ; **`eidetic_engine_cli`** : **MIT + Rider anti-Anthropic/OpenAI** (non-OSI) ; **`react-bits`/`canvas-ui`** : **MIT + Commons Clause** (non-OSI) ; **`gsap`** : **propriétaire non-OSI** Webflow ; **`Octen-WebGR`** : **CC BY-NC 4.0** ; **`Inkling 2 Mini`** : **Apache-2.0 + AUP** ; **`archify`** : surveiller **AGPL v4**. | Intégrer la **checklist licences 5 niveaux** (code / poids / backend open-core / AUP / clauses territoriales) dans `/veille-liens`. |
| ⚖️ **JURIDIQUE** | **Mythe `EU AI Act Art. 50`** | Les lignes directrices de la Commission européenne **exemptent explicitement le code source** des obligations de marquage/watermarking Art. 50. | Ne jamais vendre `git-ai` sur l'argument Art. 50 ; recentrer sur **IP, DORA, rework FinOps** (+ cadrage **CSE/RH**). |

---

## 3. Feuille de route consolidée par projet GitHub d'Anaël (Axe 1)

| Projet GitHub | Actions prioritaires issues de la contre-expertise (6 vagues) |
|---|---|
| **`slm-quality-bench` & `frugal-ai-workbench`** | 1. **Ajouter un backend `llama-server` (OpenAI-compatible)** à côté d'Ollama → **débloque immédiatement 4 modèles aujourd'hui sous Win11** : **`MiniCPM5-15B-A2.5B`** (PR `#32644`, Q4 9,2 Go), **`Olala-v1.0-mini-7A1B`** (via le fork OVH ou un build de la PR `#33432`, encore ouverte au 2026-12-20 ; seule `#33514`, le parseur de chat, est fusionnée ; 1er eval indépendant FR, ~50 tok/s CPU annoncés), **`IBM Granite Switch 4.1`** (`8b-GGUF` sur RTX 3050 + `3b-preview` sur CPU, juge `P(oui)` logprobs), et **`Inkling 2 Mini`** (`UD-IQ4_XS` + `--n-cpu-moe`).<br>2. Installer **`AlexsJones/llmfit`** (`winget`) en pré-filtre VRAM/MoE.<br>3. Tester un **SLM 4B–9B en rôle de *Memory Manager*** (`MemRSI`), **`agentgateway`** (`agctl-windows-amd64.exe`), et comparer **`Switchyard`** (proxy per-turn) vs `agent-cost-kit` (cache inclus). |
| **`librarian-bench`** | 1. **Priorité #1** : intégrer **`Octen-Embedding-0.6B/4B/8B`** (Apache-2.0, #1 RTEB, GGUF Q4 ~4,7 Go sur RTX 3050) vs `Qwen3-Embedding`, `BGE-M3`, `multilingual-e5-large-instruct` sur corpus FR (préfixes + MRL).<br>2. Implémenter la **Memory Bank 3 couches (`State`/`History`/`Records` + preuves) + CRUD déterministe** (`MemRSI`, +5,6 pts sans RL) + **PageIndex local en mode hybride** + **PixelRAG** (WSL2, confronté à **Docling/MarkItDown** pour tester `#116`) + **`leviathan`** (SQLite FTS5 offline pour logs/JSONL) + **`Keenable` (`query_time`)** (requêtes publiques synthétiques seulement : journalisation par défaut, ZDR réservé à l'Enterprise).<br>3. Benchmarker **`Graft Map` seul** (`Trail-Code --no-hooks`) et **`graphify` (`--no-llm`, ≥`v0.9.115`)** face à `lookup` Haiku et LSP. |
| **`devsecops-dojo`** | 1. **Remplacer/challenger `gitleaks`** (quasi gelé) par son successeur MIT **`Betterleaks`** (Token Efficiency + CEL).<br>2. Intégrer **`Semgrep` (`--metrics=off`) / `Opengrep` (LGPL-2.1)** + **`Trivy` SHA-pinné (≥v0.76, v0.77.0 au 2026-12-20)** + module phare **`CVE-2026-33634` (TeamPCP : Trivy → LiteLLM)**.<br>3. Extraire les skills de **`microsoft/hve-core`** (`owasp-mcp`, `owasp-cicd`, `owasp-docker`, `secure-by-design`) : code MIT, mais contenus OWASP sous **CC BY-SA 4.0** (partage à l'identique, `THIRD-PARTY-NOTICES`) à attribuer et isoler.<br>4. Construire un parcours **Sécurité des Agents** : Memory Poisoning (`TencentDB` `#2005`, `claude-mem`), *lethal trifecta* (`last30days`, `connectonion`, `apify-mcp`), piège hooks `REPL` (`Code Mode`), prompt injection écriture/approbation (`Claude Ship`), `REA → BLA → LASIK`, `stroq replay`, `safe-anything --offline`, `crapper`+`dryer` (0BSD) en ratchet diff. |
| **`eval-dojo`** | 1. Adopter **`dolthub/dolt` / `DoltLite`** (télémétrie coupée !) pour versionner golden datasets et runs.<br>2. Intégrer **`Microsoft PyRIT` (MIT)** avec attaquant SLM Ollama + **`IBM Granite Switch 4.1`** (juge probabiliste 1-token) + **`Keenable` (`query_time`)** (requêtes publiques synthétiques seulement : journalisation par défaut, ZDR réservé à l'Enterprise).<br>3. Importer les 5 patterns d'éval SOTA du corpus : **calibration bidirectionnelle 0 %/100 %** (`modern-web-guidance` `expectations.md`), **label-free quality anchors** avec leurs limites (`Benchmark Factory`), **RSI Arena** learning vs OOD (`AgentPilot`), taxonomie **`Binnacle`** (`pass^k`, CPST, Pareto 3D), et **boucle `skill-creator`** (`anthropics/skills`) + **`Harness²` offline vs `dspy.GEPA`**. |
| **`harness-lab` & `agent-cost-kit` & `claude-code-mods`** | 1. **Challenger BMAD & `second-avis`** par mesure réelle (CPST + cache) : comparer (A) boucle unique + *progressive disclosure* (Anthropic), (B) **`OpenSpec v2.3` + 3–4 skills `mattpocock`** (`/grill-me`, `/domain-modeling`, `/handoff`), (C) **`elephant-goldfish-model`** (en stratifiant les 10+ Goldfish par `agent-cost-kit` + `/egm-bootstrap`/`/egm-drift-report`), (D) **`aidlc-workflows` v2.11.5 (`express`)**.<br>2. Adopter **`emilkowalski/skills`** (sous-ensemble), **`diagram-design`** (`font source: system`), **`archify` v3.3.x** (`ARCHIFY_UPDATE_CHECK_DISABLED=1`), et **`@playwright/cli`** sur workflows multi-étapes ; tester **`modern-web-guidance`** (`DISABLE_TELEMETRY=1`) sur tes fronts FastAPI+Jinja2 et **`clarity` en mode `/review` (`ask-author`)**.<br>3. Enrichir `harness-lab` / `agent-cost-kit` avec : taxonomie **8 composants fichiers (`Harness²`)**, boucle **Knowledge Factory** (*Flag → Curator → PR fail-closed*), **daily backstops FinOps** (`CodeAF` + test `furrow` NTFS), pattern **`shunt`** (`spotify`), **Encode Lessons in Structure** (`pstack`), REPL persistant survivant à la compaction (`Unharnessed`), **Mistral Responses** (stateless), **AG-UI sur FastAPI** (`CopilotKit`), et `liza` en WSL2. |
| **`slm-weight-editing`** | Prototyper **Deletion Tuning** (`agentic-learning-ai-lab/deleting-weights`, SFT 0,5B–1,5B AdamW 8-bit sur RTX 3050) contre LoRA pour mesurer l'oubli catastrophique vs capacité d'injection de faits neufs. |

---

## 4. Catalogue consolidé « Clients Grands Comptes contraints » (Axe 2)

### Tier 1 — Standards `Adopter/Intégrer` immédiatement vendables et défendables devant RSSI / DSI
1. **AI Gateway & FinOps gouverné** : **`agentgateway` (`v1.8.1`, Apache-2.0, Rust, Linux Foundation/AAIF)** devant Bedrock/Vertex/Foundry + MCP + A2A (remplace LiteLLM ; Foundry vérifié dans le code le 2026-12-20 ; épingler ≥ v0.12.0 pour CVE-2026-29791).
2. **Observabilité & Évals multi-équipes** : **OTel natif → OTel Collector (redaction PII) → Fan-out Datadog + `MLflow 3.18`** (Unity Catalog, *Automatic Issue Detection*, *Agent Skill Registry*) ; **plancher MLflow ≥ 3.17.0** (CVE-2026-64849 au catalogue CISA KEV, CVE-2026-116692 RCE critique, CVE-2026-116691), viser 3.18.2.
3. **Frameworks SDLC & Skills gouvernés** :
   - Socle normatif skills : **`anthropics/skills`** (`SKILL.md` / `agentskills.io`, **Apache-2.0 complet** incluant `document-skills`, `skill-creator`).
   - **Clients Microsoft / GitHub Copilot** : **`microsoft/hve-core`** (en **fork interne épinglé `stable`**, + skills OWASP sous CC BY-SA 4.0, PowerShell 7.4) + **`github/spec-kit` (`v1.5.1` au 2026-12-20, MIT)** sur greenfield/régulé.
   - **Brownfield / legacy / multi-harnais** : **`Fission-AI/OpenSpec` (`v2.4.1` au 2026-12-20, MIT)** *(avec `OPENSPEC_TELEMETRY=0` + mode offline `v2.1`)*.
   - **Architecture agentique** : **Doctrine Anthropic (1 boucle + *progressive disclosure* + 3 exceptions)** + **Knowledge Factory agnostique** (*Data Access Guidance* + *Flag → Curator → PR `CODEOWNERS` fail-closed*) + **Harness² offline → gel Git**.
4. **Generative UI & Front-end conforme** :
   - Pile ouverte **`AG-UI` + `A2UI` (JSON déclaratif anti-XSS) + `MCP Apps` (Linux Foundation / Copilot Studio)** + cœur **MIT `CopilotKit`** (React **et Angular**, backends FastAPI/.NET).
   - **`emilkowalski/skills`** (sous-ensemble MIT pur Markdown, compatible DS/DSFR + `prefers-reduced-motion`).
   - Pattern **Design System interne / DSFR Agent-Ready** (`AGENTS.md` + MCP docs + `DESIGN.md` généré automatiquement depuis DTCG/Figma, inspiré d'`Astryx` et `google-labs-code/design.md`).
   - Écoconception France : **`INR/green-claude`** (Apache-2.0 / CC BY 4.0 — **RGESN / GR491 / CSRD**).
5. **Pyramide DevSecOps & AppSec déterministe + IA** :
   - Secrets : **`Betterleaks` (MIT, ≥ v1.10.0 : GHSA-93cv-92xc-php5, exécution via helpers Git `textconv` d'un dépôt scanné)** / GitHub Secret Scanning / GitGuardian.
   - SAST : **`Semgrep Pro`** (taint cross-file) ou **`Opengrep` (LGPL-2.1, ≥ 1.30.2 : GHSA-p779-wpvx-j33f, GHSA-gr98-vh6p-jh9v, GHSA-jmcx-c6vx-24f5)** + CodeQL.
   - SCA/SBOM : **`Syft + Grype`** (EPSS/KEV) ou **`Trivy` SHA-pinné ≥v0.76 + miroir DB**.
   - Sécurité Skills/MCP : **`NVIDIA/SkillSpector` (`v2.14.0` au 2026-12-20, Stage 2 LLM interne + SARIF)** en air-gapped/souverain OU **`Snyk agent-scan` + Evo (MDM)** si déjà client Snyk Enterprise + Cloud OK.
   - Red Teaming IA : **`Microsoft PyRIT` (MIT / Azure AI Foundry)**.
   - Tests E2E & Accessibilité : **`@playwright/cli`** + Playwright Test + **`@axe-core/playwright`** en CI.
6. **Data, RAG & Conformité souveraine** :
   - Ingestion RAG permissive : **`Docling` (MIT, ≥ v2.132.0 : CVE-2026-47214, 105745, 105746, 105742)** + **`Crawl4AI` (Apache-2.0 + clause d'attribution ajoutée au LICENSE ; ≥ v0.9.5 : RCE et LFI de l'API Docker CVE-2026-26216, 26217, 53753, 56260, 115508 ; API Docker en conteneur isolé)** (jamais Firecrawl AGPL ni Apify Cloud US).
   - Knowledge Graph / Conformité réglementaire (EIOPA/DORA) : **`fabio-rovai/open-ontologies` (`v2.1.0`, MIT, OWL2-DL + SHACL + `oo-cert`)**.
   - IDP Backstage souverain : **`@backstage/plugin-mcp-actions-backend`** (plutôt que Spotify Portal SaaS).

### Tier 2 — Candidats `Tester (avec critère)` en PoC client encadré
- **`google/elephant-goldfish-model`** (Claude Enterprise / Antigravity / Codex, brownfield `/egm-bootstrap` + `/egm-drift-report`, budget encadré).
- **`awslabs/aidlc-workflows` v2.11** (uniquement sur AWS/Kiro/Bedrock air-gapped avec plafonds tokens ; pas Copilot).
- **`dolthub/dolt`** (*Branch-per-Agent* sur référentiels/evals, télémétrie coupée au pare-feu).
- **`NVIDIA/auto-ontology` v1.3** (Snowflake/Databricks/BigQuery/Postgres, Apache Ossie + certification HITL).
- **`oraios/serena` v2.1+** (monorepos legacy Java/C# sous Copilot/Cursor, `stdio` seul, dashboard OFF, validation GPL).
- **`Octen-Embedding` (Apache-2.0)** auto-hébergé + **`Olala-v1.0-mini-7A1B`** (après benchmark FR) + **`MiniCPM5-15B-A2.5B`** (hors secteurs bloquant origine Chine, avec contrôle hallucinations) + **`IBM Granite Switch 4.1.1`** (vLLM souverain).
- **`Claude Security`** (uniquement EFS/ZDR validé, ciblage chemins critiques), **`vercel-labs/agent-browser` v0.45** (Linux/CI pour Auth Vault + `axe-core` CSP-safe ; binaire Windows non signé, quarantaine Defender #382), **`modern-web-guidance`** (`DISABLE_TELEMETRY=1`), **`diagram-design`** (`font source: system`).

---

## 5. Programme de montée en compétence Collègues (Axe 3 — 5 ateliers prêts à monter)

1. **Atelier 1 (60 min) — Flash Sécurité & Hygiène Veille AI4SDLC 2026** :
   - *Cas réels* : `CVE-2026-33634` (TeamPCP Trivy → LiteLLM) + 2e hack LiteLLM oct. 2026 + 3 CISA KEV ; double licences piégeuses (`MiniMax-H3` UE, `OpenBot` 5 %, `Octen-WebGR`, `eidetic` Rider, `rtk` BUSL, `Serena` GPL, `react-bits` Commons Clause, `gsap` Webflow) ; *lethal trifecta* (`last30days`, `connectonion`, `apify`, `TencentDB` `#2005`, `cloudflare` `#128`) ; inflation des étoiles (`Paperclip` 120k★ CVSS 10,0 ; `rust-anything` v5.1.1 en 16j ; `Karpathy` non endossé).
2. **Atelier 2 (60 min) — Architecture Agentique & Gouvernance Grands Comptes** :
   - Doctrine Anthropic (1 boucle + *progressive disclosure* + 3 exceptions) + ETH Zurich / SkillsBench (*moins = mieux*) ; 8 composants `Harness²` (*Offline → Freeze → Git PR*) ; *Knowledge Factory* agnostique ; `agentgateway` (`aaif-labs`) + OTel Collector Fan-out (`MLflow 3.18` + Datadog) ; `Dolt` *Branch-per-Agent* ; `AG-UI / A2UI / MCP Apps`.
3. **Atelier 3 (60 min) — AI4SDLC en Mission : Arbitrer les Frameworks & la Qualité** :
   - Grille `sdlc.edebost.com` (6 familles + *Agent Readiness*, CC BY 4.0) + matrice Jordanovski actualisée ; quand choisir `hve-core` (Copilot) vs `Spec Kit` (greenfield/MSFT) vs `OpenSpec` (brownfield) vs `EGM` (*Elephant vs Goldfish* + *drift-report*) vs `aidlc` (AWS) ; `anthropics/skills` (`SKILL.md` + `skill-creator`) + `mattpocock/skills` ; **5 patterns de revue Anthropic** + fact-check **Art. 50 EU AI Act** (`git-ai`) ; `emilkowalski/skills` + Design System Agent-Ready + `diagram-design` / `archify` + `@playwright/cli`.
4. **Atelier 4 (60 min) — DevSecOps & Évaluation Agentique SOTA** :
   - Pyramide AppSec 4 couches (`Betterleaks`, `Semgrep`/`Opengrep`, `Syft+Grype`/`Trivy` SHA-pinné, `SkillSpector` vs `Snyk agent-scan`, `PyRIT`, `Code Mode` piège hooks `REPL`) ; cadre 3 tiers `SkillEvaluator` ; `pass@k` vs `pass^k` / CPST (`Decoding AI`, `Binnacle`, `Benchmark Factory`, `RSI Arena`).
5. **Atelier 5 (45 min) — IA Frugale, RAG Moderne & SLM Souverains** :
   - MoE <4B actifs (`MiniCPM5` vs `Olala` Mamba-3 vs `Inkling 2 Mini` Looped Transformer + KV cache ×3) ; `llmfit` + `llama-server` vs Ollama ; `IBM Granite Switch` (aLoRA + `P(oui)` logprobs) ; `Octen-Embedding` (RTEB + MRL), `Docling + Crawl4AI`, `PageIndex` hybride, `PixelRAG` (`#116`), `NVIDIA/auto-ontology` (Apache Ossie), `open-ontologies` (SHACL/`oo-cert`), `INR/green-claude` (RGESN), et *élicitation vs injection* (`Deletion Tuning`).

---

## 6. Refonte recommandée du dispositif `veille-agents-code`

Les 7 évolutions structurelles détaillées dans `contre-expertise-2026-12-05-antigravity.md` sont confirmées à l'échelle des 137 ressources, avec **un 8e point majeur** révélé par la passe d'octobre :
1. **Schéma 3 axes indépendants** dans `/veille-liens` et `bilan.json` (`perso_projets`, `clients_gc`, `collegues`).
2. **Supprimer le filtrage éliminatoire par Haiku** : Haiku/script = collecte structurée uniquement ; **modèle frontier + recherche web multi-sources** (issues GitHub, NVD/GHSA, benchmarks tiers, discussions critiques) pour le tri et la décision.
3. **Checklist obligatoire « Conformité & Sécurité Grands Comptes »** (5 niveaux de licences, télémétrie/`postinstall`, ZDR/CMEK/VPC/Bedrock-Vertex-Foundry, CVE/SSRF/*lethal trifecta*, Windows natif).
4. **Remplacer le rejet réflexe « concurrent de BMAD »** par un test de mécanisme différenciant + revue de paradigme trimestrielle.
5. **Double moteur *bottom-up* (liens entrants) + *top-down* (6–8 axes Grands Comptes permanents)**.
6. **Mettre à jour `contexte/projets-locaux.md`** (état réel des dépôts + section dédiée Clients Grands Comptes & Collègues).
7. **Contre-expertise croisée en aveugle** (autre modèle + autre harnais) sur les vagues majeures et décisions « sur analyse ».
8. ***(Nouveau, révélé par l'audit d'octobre)*** **Revue mensuelle de fraîcheur sécurité & licences sur les outils déjà classés `Adopter`, `Intégrer` ou `À trancher`** dans `bilan.json` (détection automatisée des CVE/GHSA, changements de `LICENSE`, gels de dépôts >60 jours — ce qui aurait immédiatement attrapé `LiteLLM`, `Firecrawl`, `cloudflare/security-audit-skill`, `Serena`, `rtk` et `Graphify`).
