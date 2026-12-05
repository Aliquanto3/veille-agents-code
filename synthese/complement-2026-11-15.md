# Complément de veille du 2026-11-15 : 1 ressource, déjà connue

Liste : `sources/2026-11-15-liste.txt`. Décisions selon l'échelle de `synthese/bilan.json` (Déjà en place, Intégrer, S'inspirer, Écarter, À trancher, Hors périmètre). Méthode : `scripts/deja_vu.py` (statut « connu »), puis `gh api repos/tt-a1i/archify`, ses releases et ses fichiers LICENSE et NOTICE, lus le 2026-11-15 (données non fiables, rien d'exécuté). On a rouvert un seul point, la licence, parce qu'elle a changé depuis la collecte. Rien n'a été testé en pratique.

| Ressource | Problème visé | Décision | Raison principale |
|---|---|---|---|
| tt-a1i/archify | Diagrammes d'architecture produits par un agent | Écarter (inchangé, `bilan.json`, 2026-10-24, preuve : analyse) | Rien ne prouve que la carte est fidèle au code, et l'outil appelle son serveur toutes les 24 h. Le passage à Apache-2.0 ne touche aucune de ces deux raisons. |

### tt-a1i/archify : changements depuis le 2026-10-24

- **Licence.** Passée de MIT (collecte du 2026-10-24) à Apache-2.0 par le commit `9c306ee89d` du 2026-10-25, « license: adopt Apache-2.0 while preserving historical MIT grants ».
  - `LICENSE` : texte Apache-2.0 standard, 202 lignes, sans avenant (lu).
  - `NOTICE` : les contributions MIT antérieures au commit `25cf37080f` restent sous MIT, et le texte MIT est conservé dans `LICENSE-MIT`. L'adaptateur DeepSeek Harness reste sous MIT. Le NOTICE précise que la licence ne couvre pas le contenu produit par l'utilisateur (lu).
  - Aucune clause ne vise Anthropic, l'usage commercial ou l'entraînement (lu, lecture non juridique).
- **Activité.** 96 509 étoiles, contre 88 635 le 2026-10-24. Dernier push le 2026-11-15. Nouvelle release `archify-dsh-v1.1.0` (2026-11-08), qui porte sur l'adaptateur `dsh` (déduit de son nom et du NOTICE). La dernière release du skill principal reste `v3.2.0`, du 2026-10-19 (lu).
- **Non revérifié.** L'appel réseau toutes les 24 h et l'absence de mesure de fidélité n'ont pas été relus dans le code. La règle de `/veille-liens` ne rouvre que le point qui a changé. On les rouvrirait si une version majeure (v4) ou une évaluation publiée de la fidélité paraissait.
- **Décision.** Écarter, inchangé. Il n'y a rien à ajouter à `bilan.json` ni à `donnees.json`, On peut, au choix, compléter la note de `bilan.json` : « Licence Apache-2.0 depuis le 2026-10-25 (MIT auparavant), sans effet sur la décision. »
