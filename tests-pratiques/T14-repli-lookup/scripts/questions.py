"""T14 : 10 questions de lookup sur usine-migration-jira-demo (commit 9a71a2a), fixées AVANT les runs.

Types : où est défini X, qui appelle Y, que dit tel fichier de config. Chaque réponse de référence
a été vérifiée dans le code par l'orchestrateur le 2026-11-03 (grep + lecture des lignes citées).
Grille : motifs regex que la réponse doit TOUS contenir (insensible à la casse), motifs interdits.
Score binaire par question ; tout échec de la grille est relu à la main (resultats.md).
"""

COMMIT = "9a71a2a"

Q = [
    dict(id=1, type="où + qui appelle",
         q="Où est définie la fonction `verrou_exclusif`, et quelles fonctions de `src/` l'appellent ?",
         ref="src/usine/chaine/verrou.py:16 ; appelée par lancer_rapport et prechauffer_classification "
             "(src/usine/composition.py:1074 et 1180)",
         req=[r"chaine[/\\]verrou\.py", r"lancer_rapport", r"prechauffer_classification"], nok=[]),
    dict(id=2, type="qui appelle",
         q="Dans `src/`, quelle fonction appelle `etat_prevision`, et quels modules de rendu utilisent à leur tour "
           "cette fonction appelante ?",
         ref="texte_prevision (src/usine/rendu/commun.py:319, appel l. 323) ; utilisée par rendu/excel.py et "
             "rendu/powerpoint.py",
         req=[r"texte_prevision", r"excel", r"powerpoint"], nok=[]),
    dict(id=3, type="où + qui utilise",
         q="Où est définie la constante `DECALAGE_IND8`, quelle est sa valeur, et quel autre module de `src/` "
           "l'importe ?",
         ref="src/usine/domaine/meteo.py:66, valeur 5 ; importée par src/usine/chaine/etapes.py",
         req=[r"domaine[/\\]meteo\.py", r"=\s*5\b|valeur\D{0,15}5\b|\b5\b", r"chaine[/\\]etapes\.py|etapes\.py"],
         nok=[]),
    dict(id=4, type="config",
         q="D'après `config/llm.yaml`, quel modèle sert à la tâche de classification, et quel est le plafond de coût "
           "par Passage ?",
         ref="claude-haiku-5-5 ; plafond_cout_passage_eur: 2.00 (2 €)",
         req=[r"claude-haiku-5-5", r"\b2[.,]00?\b|\b2\s*€|\b2\s*eur"], nok=[]),
    dict(id=5, type="config",
         q="Dans `config/chaine.yaml`, quel palier de Chaîne est configuré, et quel est l'horizon du risque d'entrée "
           "en rouge ?",
         ref="palier: 1 ; prevision.risque.horizon: 5 (jours ouvrés)",
         req=[r"palier\W{0,6}\D{0,25}1\b", r"\b5\b"], nok=[]),
    dict(id=6, type="config",
         q="Dans `pyproject.toml`, vers quelle fonction pointe la commande `usine`, et quelle longueur de ligne "
           "ruff impose-t-il ?",
         ref="usine.cli:main ; line-length = 100",
         req=[r"usine\.cli:main|usine\.cli\.main|usine/cli\.py.{0,40}main", r"\b100\b"], nok=[]),
    dict(id=7, type="où (route)",
         q="Quelle fonction traite `POST /api/chaine`, dans quel fichier, et quels codes HTTP renvoie-t-elle quand le "
           "lancement est accepté et quand il est refusé ?",
         ref="lancer_chaine, src/usine/ui/serveur.py:201 (route l. 211) ; 202 accepté, 409 refusé",
         req=[r"lancer_chaine", r"serveur\.py", r"202", r"409"], nok=[]),
    dict(id=8, type="qui appelle",
         q="Quelle fonction de `src/` appelle `hote_ecoute()`, et dans quel fichier ?",
         ref="la commande `ui` (def ui, src/usine/ui/cli.py:268, appel l. 275)",
         req=[r"[`'\"]ui[`'\"(]|\bui\(|fonction ui\b|commande ui\b|def ui\b", r"ui[/\\]cli\.py"], nok=[]),
    dict(id=9, type="où (implémentation)",
         q="Hors du port et hors des tests, dans quelle classe la méthode `pseudonymiser` est-elle implémentée, et "
           "dans quel fichier ?",
         ref="PseudonymiseurDerive (classe abstraite de base, src/usine/adaptateurs/pseudonymisation/__init__.py:184), "
             "héritée par PseudonymiseurHmac",
         req=[r"PseudonymiseurDerive", r"adaptateurs[/\\]pseudonymisation"], nok=[]),
    dict(id=10, type="où (test)",
         q="Quel test vérifie que chaque dépendance directe du projet est classée dans les contrats import-linter ? "
           "Donne le fichier et le nom de la fonction de test.",
         ref="tests/depot/test_import_linter.py:187, test_chaque_dependance_directe_est_classee",
         req=[r"test_import_linter\.py", r"test_chaque_dependance_directe_est_classee"], nok=[]),
]
