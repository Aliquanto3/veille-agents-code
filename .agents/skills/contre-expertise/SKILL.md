---
name: contre-expertise
description: Réalise une contre-expertise indépendante en aveugle strict d'une vague de veille déjà évaluée (multi-harnais) ou un audit mensuel de fraîcheur sécurité, licences et maturité sur synthese/bilan.json.
---

# Contre-expertise croisée en aveugle & Audit de fraîcheur (Antigravity)

Référence canonique : **`docs/methode-veille-sota.md` (§4, §7)**. Contexte privé : `contexte/projets-locaux.md`.

---

## Mode A — Contre-expertise croisée en aveugle

Objectif : apporter un regard véritablement neuf (autre harnais + autre modèle frontier) sur une vague déjà évaluée, sans contamination par les conclusions existantes.

### Étape 1 — Isolement aveugle strict
- Lire uniquement la liste source (`sources/<fichier>.txt`) et `contexte/projets-locaux.md`.
- **Ne lire ni `synthese/complement-*.md`, ni `synthese/bilan.json`, ni `recherche/*/research.md`** tant que les verdicts aveugles ne sont pas figés.

### Étape 2 — Évaluation parallèle en modèle frontier
- Répartir les URL en lots thématiques de 5 à 10 ressources et lancer des sous-agents `research` en parallèle avec **`Model="inherit"`** (modèle frontier obligatoire).
- Instruire explicitement chaque sous-agent de :
  - **ne jamais lire** les rapports/bilans existants du dépôt ;
  - croiser `search_web` sur sources primaires (dépôt, `LICENSE`, `SECURITY.md`, `TELEMETRY.md`, issues, releases, papier complet) et externes (NVD/CISA KEV/GHSA, benchmarks indépendants, critiques HN/Reddit, tarifs/ZDR/Windows) ;
  - rendre la checklist Conformité 5 niveaux et 3 verdicts indépendants (`perso_projets`, `clients_gc`, `collegues`) + `projets_cibles`.

### Étape 3 — Différentiel 🔴 / 🟠 / 🟢
- Une fois tous les rapports aveugles reçus, lire le complément de veille existant et `synthese/bilan.json`.
- Produire la matrice différentielle :
  - 🔴 **Divergence / alerte majeure** (erreur factuelle, CVE/licence critique manquée, inversion de verdict) ;
  - 🟠 **Nuance / angle mort** (projet local oublié, condition Grand Compte, réserve méthodologique) ;
  - 🟢 **Convergence confirmée** (respecter les preuves empiriques des tests pratiques T1–TNN lorsqu'elles sont valides).

### Étape 4 — Livraison non destructive
- Écrire `synthese/contre-expertise-AAAA-MM-JJ-antigravity.md` sans modifier les fichiers suivis tant qu'Anaël n'a pas validé les arbitrages.

---

## Mode B — Audit mensuel de fraîcheur sécurité & licences

1. Exécuter l'audit automatisé (hors ligne d'abord, puis `--gh` si autorisé) :
   ```powershell
   uv run --no-project python -I scripts/audit_fraicheur.py --jours 45
   ```
2. Contrôler via `search_web` (en modèle frontier) tout outil actif de plus de 45 jours ou signalé gelé/archivé :
   - nouvelles **CVE / GHSA / CISA KEV** et compromissions supply-chain ;
   - dérives de **licence** (ex. MIT → BUSL/GPL/Commons Clause), tarification, télémétrie ou ZDR ;
   - nouvelles fonctions natives rendant l'outil obsolète.
3. Étape manuelle de couverture : `uv run --no-project python -I scripts/balayer_couverture.py --liste sources/balayage-AAAA-MM-JJ.txt`, puis passer la liste produite à `veille-liens`.
4. Étape manuelle de caducité : `uv run --no-project python -I scripts/suivre_doc_claude_code.py` (script livré par la story 6.1) pour repérer les verdicts devenus caducs.
5. Présenter la liste des alertes et propositions de mise à jour de `synthese/bilan.json` (`verifie_le`, `conformite`, `alerte`, `axes`) pour validation avant régénération HTML.
