import json
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

import audit_fraicheur as audit  # noqa: E402
import generer_html as gh  # noqa: E402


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
    assert 'title="Licence SPDX : MIT (texte relevé : MIT)"' in html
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
    assert barre.count("<li") == 9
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
    assert set(gh.SPDX_SPECIAUX) == audit.SPDX_SPECIAUX


def test_audit_entree_valide(tmp_path):
    assert erreurs(tmp_path) == []


def test_audit_type_absent_nomme_l_id(tmp_path):
    assert erreurs(tmp_path, type=None) == ["outil-test : champ requis « type » manquant"]


def test_audit_type_hors_liste(tmp_path):
    err = erreurs(tmp_path, type="logiciel")
    assert len(err) == 1 and err[0].startswith("outil-test : type hors liste « logiciel »")


def test_audit_spdx_absent(tmp_path):
    assert erreurs(tmp_path, conformite_spdx=None) == ["outil-test : champ requis « conformite.spdx » manquant"]


@pytest.mark.parametrize("valeur", ["mit licence", "mit", "MIT licence", "MIT;", ""])
def test_audit_spdx_format_invalide(tmp_path, valeur):
    err = erreurs(tmp_path, conformite_spdx=valeur)
    assert len(err) == 1 and "conformite.spdx" in err[0] and "outil-test" in err[0]


@pytest.mark.parametrize("valeur", ["NOASSERTION", "NONE", "LicenseRef-proprietaire", "PolyForm-Noncommercial-1.0.0", "AGPL-3.0-only", "Apache-2.0", "MIT-0"])
def test_audit_spdx_valide(tmp_path, valeur):
    assert erreurs(tmp_path, conformite_spdx=valeur) == []


def test_audit_reel_sans_erreur_structurelle():
    rapport = audit.auditer(45, 60, False)
    assert rapport["erreurs"] == []
    bilan = json.loads((RACINE / "synthese" / "bilan.json").read_text(encoding="utf-8"))["outils"]
    assert len(bilan) == 186
    assert {b["type"] for b in bilan.values()} <= audit.TYPES
