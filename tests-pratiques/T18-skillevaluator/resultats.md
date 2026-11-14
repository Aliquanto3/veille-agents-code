# T18 SkillEvaluator : résultats

Lancé le 2026-11-14 après accord d'Anaël. Protocole : `protocole.md`. Dépense d'API : **0 $** (étage 1 sans LLM, étage 2 avec des embeddings locaux). Reste dû : la note à l'aveugle d'Anaël sur l'étage 2 (`notation.md`).

## Conclusion
- **Étage 1 (validation sans LLM) : écarté**, critère non atteint. Sur 14 skills, un seul constat propre à l'outil est réel ; presque tous les autres mesurent la conformité au gabarit de skill de NVIDIA, pas un défaut. Sous Windows, deux de ses scanners ne tournent pas.
- **Étage 2 (chevauchement) : fonctionne en local pour 0 $, verdict en attente de ta note.** Vingt paires à juger dans `notation.md`.

## Phase 0 : faisabilité
- **Lecture.** Code épinglé (`b78d146`, archive SHA-256 `b3ed6c9d3e2fc8de…`) téléchargé dans le scratchpad. Lus : `utils/scanner_install.py`, la résolution du dossier d'exécution, les passages de la doc sur Windows, les fournisseurs et l'étage 2 ; le reste (plus de 1 Mo de Python) ne l'est pas. Pas de télémétrie trouvée hors téléchargement des scanners (recherche par motifs, faite par l'agent `lookup`).
- **Ce que l'étage 1 télécharge.** La roue de SkillSpector 2.13.3 depuis les releases de NVIDIA, avec empreinte SHA-256 vérifiée (constatée identique : `a421dffb…`), et Gitleaks 8.30.0 pour Linux et macOS seulement.
- **Windows natif.** L'outil s'installe et tourne (Python 3.13, `uv`). Trois écarts :
  - SkillSpector ne s'installe pas par le chemin prévu (`uv tool run` échoue à compiler `yara-python`). Contournement : l'installer avec Python 3.12 et le désigner par `SKILLEVALUATOR_SKILLSPECTOR_PATH`.
  - Aucun binaire Gitleaks épinglé pour Windows : contrôle « incomplet » sur toutes les skills.
  - Bandit absent du poste : « incomplet » sur les skills qui contiennent du Python.
  - Conséquence : code de sortie 1 sur les 14 skills, donc inutilisable tel quel comme porte.
- **Isolation.** `SKILLEVALUATOR_RUNTIME_DIR` et `SKILLEVALUATOR_OUTPUT_PROVENANCE_KEY_FILE` pointés dans le scratchpad (sinon l'outil écrit dans `%LOCALAPPDATA%`), skills copiées avant analyse (par défaut il écrit ses résultats dans le dossier de la skill).
- La doc réserve « Windows natif non pris en charge » au mode local de l'étage 3, hors de ce test.

## Étage 1 : 14 skills
Cibles : les 4 skills d'agent-cost-kit et 10 skills BMAD tirées au hasard (graine 18). Durée : 170 s au total, environ 12 s par skill. Détail : `rapports/etage1-resume.txt`.

Le témoin n'a pas été lancé à part : l'étage 1 appelle lui-même SkillSpector, donc les constats « Security Scan » sont ceux du témoin et tout le reste est propre à SkillEvaluator. SkillSpector est resté incomplet sur 4 skills malgré le contournement (cause non cherchée).

| Constats propres à SkillEvaluator | Skills touchées | Lecture |
|---|---|---|
| Champs `metadata.author`, `metadata.tags`, `version` absents ; « Author not specified » (noté high) | 13 ou 14 sur 14 | Gabarit NVIDIA, pas le format de Claude Code |
| Sections `## Purpose`, `## Examples`, `## Instructions`, limites, prérequis, dépannage absentes | 13 ou 14 sur 14 | Gabarit NVIDIA |
| Skill hors de `skills/`, fichier inattendu à la racine (`customize.toml`, `i18n`, `steps`…) | 13 et 10 sur 14 | Artefact de la copie et convention maison |
| Description « très longue » (plus de 150 caractères conseillés) | 8 | Seuil maison ; Claude Code admet bien plus. À apprécier, pas un défaut |
| Description qui ne dit pas quand utiliser la skill | 4 (toutes celles du kit) | Faux : elles le disent, en français (« À invoquer avec… ») |
| `run_script` non mentionné, scripts non documentés en table | 5 | Gabarit NVIDIA |
| Nombres magiques, shebang manquant dans les scripts | 5 | Style |
| Caractère invisible isolé (sélecteur de variante) | 1 (`bilan-tokens`) | Un émoji, sans danger |
| Description à la première ou deuxième personne | 1 (`bmad-forge-idea`) | Faux : elle parle de « the user » |
| **Balises de type XML dans la description** | 1 (`essai-outil`) | **Réel** : `<nom>` dans la description ; la spécification des skills interdit les balises XML dans ce champ (à vérifier pour Claude Code, où la skill fonctionne). Correction d'une ligne dans agent-cost-kit. |

**Critère** (au moins 2 constats réels absents de SkillSpector, moins de la moitié de faux positifs) : **1 constat réel**, et la grande majorité des constats relève d'un gabarit qui n'est pas le tien. Non atteint. SkillSpector `--no-llm` seul reste ton garde-fou.

## Étage 2 : chevauchement des descriptions
- **Montage.** `tier2 similarity-check` sur les 33 skills publiques (4 du kit, 29 BMAD), descriptions seulement. Embeddings par `nomic-embed-text` servi par Ollama, déjà présent sur le poste : rien n'est sorti de la machine, ce que la doc de l'outil prévoit. Il a fallu ajouter le paquet `openai` à l'environnement (pas l'extra complet). 35 s.
- **Sortie brute** (`rapports/similarite.json`). 528 paires possibles ; 53 au-dessus du seuil par défaut de 0,75, 12 au-dessus de 0,80, 2 au-dessus de 0,85 ; médiane 0,67.
- **Réserve.** Le seuil de 0,75 est réglé pour le modèle d'embeddings de NVIDIA, pas pour `nomic-embed-text`, qui donne des scores élevés partout : 10 % des paires signalées, c'est trop pour une porte. Le classement est plus fiable que le seuil.
- **Ce qui reste à faire.** `notation.md` : 20 paires dans un ordre tiré au hasard (les 10 mieux classées et 10 au hasard, graine 18), oui ou non pour chacune. La clé est dans `cle-notation.json`, à ne pas ouvrir avant. Critère fixé : étage 2 retenu si au moins 5 des 10 paires signalées sont jugées réelles et au plus 2 des 10 paires au hasard.
- Je connais la clé, donc mon avis ne compte pas pour le critère.

## Limites
- Un seul modèle d'embeddings, non celui par défaut.
- Dix skills BMAD sur 29 pour l'étage 1.
- Lecture partielle du code : suffisante pour un essai isolé dans le scratchpad, pas pour une installation durable.
- Rien n'est installé hors du scratchpad ; l'environnement d'essai disparaît avec lui.
