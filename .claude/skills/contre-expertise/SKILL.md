---
name: contre-expertise
description: Réalise une contre-expertise indépendante en aveugle d'une vague de veille déjà évaluée (multi-harnais) ou un audit mensuel de fraîcheur sécurité/licences sur synthese/bilan.json. À invoquer avec /contre-expertise suivi d'une liste source ou de --fraicheur.
disable-model-invocation: true
argument-hint: <sources/fichier.txt | outil-id | --fraicheur>
---

# Contre-expertise croisée en aveugle & Audit de fraîcheur (Claude Code)

Référence canonique : **`docs/methode-veille-sota.md` (§4, §7)**. Contexte privé : `contexte/projets-locaux.md`.

Deux modes selon `$ARGUMENTS` :

---

## Mode A — Contre-expertise croisée en aveugle (vague ou outils ciblés)

Objectif : casser les biais de confirmation, de harnais et de modèle en réévaluant les mêmes URL **sans lire au préalable** le complément ni les verdicts existants.

### Étape 1 — Extraction aveugle des entrées
- Lire **uniquement** la liste brute d'URL (`sources/<fichier>.txt`) ou les URL des outils ciblés, plus `contexte/projets-locaux.md`.
- **Interdiction absolue** de lire `synthese/complement-*.md`, `synthese/bilan.json` ou `recherche/*/research.md` avant d'avoir terminé l'étape 2.

### Étape 2 — Évaluation indépendante en modèle frontier
- Pour chaque URL, lancer une vérification multi-sources complète en **modèle frontier** (jamais Haiku) :
  - source primaire (`gh api`, `LICENSE`, `SECURITY.md`, `TELEMETRY.md`, issues critiques, release, code/papier complet) ;
  - sources externes (NVD/CISA KEV/GHSA, benchmarks indépendants, critiques HN/Reddit, tarifs/ToS/ZDR).
- Produire et figer pour chaque ressource :
  - la **checklist Conformité 5 niveaux** (`licence`, `risque`, alertes) ;
  - les **3 verdicts indépendants** (`perso_projets`, `clients_gc`, `collegues`) et les `projets_cibles`.

### Étape 3 — Comparaison différentielle (après figement)
- Seulement maintenant, lire le complément de veille existant et `synthese/bilan.json`.
- Classer chaque ressource :
  - 🔴 **Divergence / alerte majeure** : erreur factuelle prouvée, CVE/GHSA/piège licence manqué, ou inversion de verdict sur l'un des 3 axes.
  - 🟠 **Nuance / angle mort** : projet local oublié, condition de déploiement entreprise manquante, réserve méthodologique ou mécanisme différenciant omis.
  - 🟢 **Convergence confirmée** : faits et verdicts alignés (y compris les tests empiriques T1–TNN déjà concluants).

### Étape 4 — Livraison non destructive
- Écrire `synthese/contre-expertise-AAAA-MM-JJ-claude.md` (statistiques 🔴/🟠/🟢, alertes rouges sécurité/licences, tableau comparatif complet, fiches de divergences 🔴, propositions concrètes de mise à jour).
- **Ne jamais modifier `bilan.json`, `donnees.json` ni commiter sans accord d'Anaël.**

---

## Mode B — Audit mensuel de fraîcheur (`--fraicheur`)

1. Exécuter l'audit automatisé :
   ```sh
   uv run --no-project python -I scripts/audit_fraicheur.py --jours 45
   uv run --no-project python -I scripts/audit_fraicheur.py --jours 45 --gh
   ```
2. Pour chaque outil actif signalé (`Déjà en place`, `Intégrer`, `À trancher`, ou `clients_gc` en `Adopter/Intégrer`/`Tester`) âgé de > 45 jours, ou tout dépôt gelé > 60 jours / archivé / licence modifiée :
   - vérifier en modèle frontier les **CVE / GHSA / CISA KEV** parues depuis `verifie_le` ;
   - vérifier tout changement de **licence, tarification, télémétrie ou compatibilité ZDR/Windows** ;
   - vérifier si une fonction native ou un concurrent supérieur a changé la donne.
3. Étape manuelle de couverture : `uv run --no-project python -I scripts/balayer_couverture.py --liste sources/balayage-AAAA-MM-JJ.txt`, puis passer la liste produite à `veille-liens`.
4. Étape manuelle de caducité : `uv run --no-project python -I scripts/suivre_doc_claude_code.py` (script livré par la story 6.1) pour repérer les verdicts devenus caducs.
5. Remettre à Anaël un court rapport des changements détectés et les mises à jour proposées pour `synthese/bilan.json` (`verifie_le`, `conformite`, `alerte`, `axes`) avant régénération HTML.
