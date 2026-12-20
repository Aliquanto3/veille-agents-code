import json
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

import audit_fraicheur as audit  # noqa: E402
import generer_html as gh  # noqa: E402
import licences_spdx as spdx  # noqa: E402


def entree(**modifs) -> dict:
    """Entrée de bilan valide, avec les champs surchargés (chemin pointé : conformite.spdx)."""
    base = {
        "decision": "Écarter",
        "statut": "conclu",
        "type": "outil",
        "preuve": "analyse",
        "note": "Note de test.",
        "verifie_le": "2026-12-20",
        "axes": {"perso_projets": "Écarter", "clients_gc": "Veille", "collegues": "Veille"},
        "projets_cibles": [],
        "conformite": {"licence": "MIT", "spdx": "MIT", "risque": "ok", "note": "RAS"},
    }
    for cle, valeur in modifs.items():
        if cle.startswith("conformite_"):
            if valeur is None:
                base["conformite"].pop(cle.removeprefix("conformite_"), None)
            else:
                base["conformite"][cle.removeprefix("conformite_")] = valeur
        elif valeur is None:
            base.pop(cle, None)
        else:
            base[cle] = valeur
    return base


def racine_factice(tmp_path: Path, bilan_entree: dict) -> Path:
    (tmp_path / "synthese").mkdir()
    donnees = {"problemes": [{"id": "couts"}], "outils": [{"id": "outil-test", "problemes": ["couts"], "url": "https://example.org/x"}]}
    bilan = {"date": "2026-12-20", "outils": {"outil-test": bilan_entree}}
    (tmp_path / "synthese" / "donnees.json").write_text(json.dumps(donnees), encoding="utf-8")
    (tmp_path / "synthese" / "bilan.json").write_text(json.dumps(bilan), encoding="utf-8")
    return tmp_path


def erreurs(tmp_path: Path, **modifs) -> list[str]:
    racine = racine_factice(tmp_path, entree(**modifs))
    return audit.auditer(45, 60, False, racine=racine)["erreurs"]


def test_cellule_badges_ordre_et_titres():
    html = gh.cellule_badges(entree(type="outil", conformite_spdx="MIT", conformite_risque="ok"))
    i_type, i_spdx, i_risque = html.index(">Outil<"), html.index(">MIT<"), html.index(">OK<")
    assert i_type < i_spdx < i_risque
    assert html.count("<span") == 3
    assert html.count(' title="') == 3
    assert 'title="Outil : CLI, application ou extension"' in html
    assert 'title="Licence SPDX : MIT ; partie la plus restrictive : permissive (texte relevé : MIT)"' in html
    assert 'title="Risque de conformité : ok (checklist 5 niveaux)"' in html


def test_cellule_badges_valeurs_speciales_et_absentes():
    html = gh.cellule_badges(entree(type="serveur-mcp", conformite_spdx="NOASSERTION", conformite_risque="bloquant"))
    assert ">Serveur MCP<" in html and ">NOASSERTION<" in html and ">Bloquant<" in html
    assert "Licence inconnue ou non déclarée" in html
    vide = gh.cellule_badges({"type": "logiciel"})
    assert vide.count('class="badge hors"') == 3


def test_barre_inclusion_dans_la_page():
    barre = gh.barre_inclusion()
    assert "<h2>Barre d&#x27;inclusion : pourquoi un outil figure ici</h2>" in barre
    assert "Balayage mensuel de couverture" in barre
    assert "Dépôt gelé depuis plus de 60 jours" in barre
    assert barre.count("<li ") == len(gh.BARRE_INCLUSION["entree"]) + len(gh.BARRE_INCLUSION["sortie"]) == 9
    page = (RACINE / "synthese" / "veille-agents-code.html").read_text(encoding="utf-8")
    assert barre in page


def test_filtres_type_et_risque():
    boutons = gh.boutons_type_risque()
    assert boutons.count("<button") == 11
    assert 'data-filtre="type-plugin-skill"' in boutons
    assert 'data-filtre="risque-bloquant"' in boutons
    assert gh.etiquettes_filtre(entree(type="modele", conformite_risque="vigilance")) == ["type-modele", "risque-vigilance"]


def test_listes_fermees_alignees_entre_page_et_audit():
    assert set(gh.TYPES) == audit.TYPES
    assert set(gh.SPDX_SPECIAUX) == {"LicenseRef-proprietaire", "NOASSERTION", "NONE"}


def test_audit_entree_valide(tmp_path):
    assert erreurs(tmp_path) == []


def test_audit_type_absent_nomme_l_id(tmp_path):
    assert erreurs(tmp_path, type=None) == ["outil-test : champ requis « type » manquant"]


def test_audit_type_hors_liste(tmp_path):
    err = erreurs(tmp_path, type="logiciel")
    assert len(err) == 1 and err[0].startswith("outil-test : type hors liste « logiciel »")


def test_audit_spdx_absent(tmp_path):
    assert erreurs(tmp_path, conformite_spdx=None) == ["outil-test : champ requis « conformite.spdx » manquant"]


def test_audit_spdx_chaine_vide_est_absente(tmp_path):
    assert erreurs(tmp_path, conformite_spdx="") == ["outil-test : champ requis « conformite.spdx » manquant"]


@pytest.mark.parametrize(
    "valeur",
    ["mit licence", "mit", "MIT licence", "MIT;", "Apache-2", "AGPL-3", "BSD", "GNU", "PROPRIETAIRE", "MIT and Apache-2.0",
     "MIT AND", "(MIT", "NOASSERTION AND MIT", "GPL-2.0-only WITH Foo"],
)
def test_audit_spdx_format_invalide(tmp_path, valeur):
    err = erreurs(tmp_path, conformite_spdx=valeur)
    assert len(err) == 1 and "conformite.spdx" in err[0] and "outil-test" in err[0]


@pytest.mark.parametrize("valeur", ["NOASSERTION", "NONE", "LicenseRef-proprietaire", "PolyForm-Noncommercial-1.0.0", "AGPL-3.0-only", "Apache-2.0", "MIT-0",
                                    "MIT AND Elastic-2.0", "Apache-2.0 AND LicenseRef-proprietaire", "MIT OR Apache-2.0",
                                    "GPL-2.0-only WITH Classpath-exception-2.0", "(MIT OR GPL-3.0-only) AND CC-BY-4.0"])
def test_audit_spdx_valide(tmp_path, valeur):
    assert erreurs(tmp_path, conformite_spdx=valeur) == []


def test_audit_reel_sans_erreur_structurelle():
    rapport = audit.auditer(45, 60, False)
    assert rapport["erreurs"] == []
    bilan = json.loads((RACINE / "synthese" / "bilan.json").read_text(encoding="utf-8"))["outils"]
    donnees = json.loads((RACINE / "synthese" / "donnees.json").read_text(encoding="utf-8"))["outils"]
    assert len(bilan) == len(donnees) > 0
    assert {b["type"] for b in bilan.values()} <= audit.TYPES


@pytest.mark.parametrize(
    ("expr", "libelle", "classe"),
    [
        ("MIT", ">MIT<", "permissive"),
        ("MIT AND Elastic-2.0", ">Elastic-2.0 +<", "restrictive"),
        ("Apache-2.0 AND LicenseRef-proprietaire", ">LicenseRef-proprietaire +<", "restrictive"),
        ("MIT AND CC-BY-SA-4.0", ">CC-BY-SA-4.0 +<", "copyleft-faible"),
        ("GPL-2.0-only AND MIT", ">GPL-2.0-only +<", "copyleft-fort"),
        ("MIT OR Apache-2.0", ">MIT +<", "permissive"),
        ("NOASSERTION", ">NOASSERTION<", "inconnue"),
        ("NONE", ">NONE<", "restrictive"),
    ],
)
def test_badge_spdx_montre_la_partie_la_plus_restrictive(expr, libelle, classe):
    html = gh.badge_spdx(entree(conformite_spdx=expr, conformite_licence="texte"))
    assert libelle in html
    assert f'class="badge spdx {classe}"' in html


def test_badge_spdx_invalide_jamais_permissif():
    html = gh.badge_spdx(entree(conformite_spdx="Apache-2"))
    assert 'class="badge spdx inconnue"' in html and ">?<" in html


@pytest.mark.parametrize(
    ("licence", "terme"),
    [
        ("MIT (skill) / Propriétaire non-OSI (lib GSAP)", "Propriétaire"),
        ("MIT (Langfuse Core) / Elastic License 2.0 (Phoenix)", "Elastic License"),
        ("Apache-2.0 (code) / CC BY-NC 4.0 (poids)", "BY-NC"),
        ("MIT + Qwen Community License 1.0", "Community License"),
        ("MIT (code) / poids sous licence non commerciale", "non commerci"),
        ("MIT / Non-Commercial (modèle)", "Non-Commerci"),
        ("MIT / Business Source License 1.1", "Business Source"),
        ("MIT / Server Side Public License", "Server Side Public"),
        ("MIT / module propriétaire", "propriétaire"),
    ],
)
def test_audit_avertit_si_texte_restrictif_et_spdx_permissif(tmp_path, licence, terme):
    racine = racine_factice(tmp_path, entree(conformite_licence=licence, conformite_spdx="MIT"))
    rapport = audit.auditer(45, 60, False, racine=racine)
    assert rapport["erreurs"] == []
    spdx_av = [a for a in rapport["avertissements"] if "le texte de licence cite" in a]
    assert spdx_av == [
        f"outil-test : le texte de licence cite « {terme} » mais conformite.spdx « MIT » est permissif "
        "(ajouter la partie restrictive avec AND, méthode §9.3)"
    ]


def test_audit_sans_avertissement_si_partie_restrictive_declaree(tmp_path):
    racine = racine_factice(
        tmp_path, entree(conformite_licence="MIT (skill) / Propriétaire (lib)", conformite_spdx="MIT AND LicenseRef-proprietaire")
    )
    assert audit.auditer(45, 60, False, racine=racine)["avertissements"] == []


def test_liste_fermee_couvre_les_identifiants_courants():
    assert spdx.analyser("Apache-2.0 AND LicenseRef-proprietaire")[:2] == (spdx.RESTRICTIVE, "LicenseRef-proprietaire")
    assert spdx.analyser("MIT OR AGPL-3.0-only")[:2] == (spdx.PERMISSIVE, "MIT")
    assert spdx.analyser("(MIT OR GPL-2.0-only) AND LGPL-2.1-only")[:2] == (spdx.COPYLEFT_FAIBLE, "LGPL-2.1-only")


@pytest.mark.parametrize(
    ("expr", "rang", "decisif"),
    [
        ("MIT OR Apache-2.0 AND AGPL-3.0-only", 0, "MIT"),  # AND lie plus fort que OR
        ("(MIT OR Apache-2.0) AND AGPL-3.0-only", 4, "AGPL-3.0-only"),
        ("((MIT) AND (GPL-3.0-only OR (LGPL-3.0-only)))", 1, "LGPL-3.0-only"),
        ("GPL-2.0-only WITH Classpath-exception-2.0 AND MIT", 2, "GPL-2.0-only"),
        ("MIT  AND\tApache-2.0", 0, "MIT"),
        ("MIT AND LicenseRef-Rider-anti-IA", 4, "LicenseRef-Rider-anti-IA"),
    ],
)
def test_precedence_parentheses_with(expr, rang, decisif):
    assert spdx.analyser(expr)[:2] == (rang, decisif)


@pytest.mark.parametrize(
    "ident",
    ["LicenseRef-proprietaire", "LicenseRef-Commons-Clause", "NONE", "CC-BY-NC-4.0", "Elastic-2.0", "BUSL-1.1",
     "SSPL-1.0", "PolyForm-Noncommercial-1.0.0", "AGPL-3.0-only"],
)
def test_licences_restrictives_au_rang_le_plus_haut(ident):
    assert spdx.analyser(ident)[0] == 4


def test_rangs_gpl_et_noassertion():
    assert spdx.analyser("GPL-3.0-only")[0] == 2
    assert spdx.analyser("LGPL-2.1-only")[0] == 1
    assert spdx.analyser("NOASSERTION")[0] == 3  # inconnue : au-dessus de permissive, sous restrictive


@pytest.mark.parametrize("expr", ["MIT AND", "MIT and Apache-2.0", "LicenseRef-a_b", "LicenseRef-proprié", "()", "MIT OR NONE"])
def test_badge_spdx_expression_invalide_affiche_point_d_interrogation(expr):
    html = gh.badge_spdx(entree(conformite_spdx=expr))
    assert 'class="badge spdx inconnue"' in html and ">?<" in html and "permissive" not in html
