"""Badge « Implémenté » : fiche de démonstration ou dossier de test, exclusion, filtre, audit."""

import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

import audit_fraicheur as audit  # noqa: E402
import generer_html as gh  # noqa: E402

DOSSIERS = ["T1", "T10-hypothesis", "T13-story-legere", "T13bis-sans-cadrage", "T7", "T7ter-design-md"]


def entree(collegues="Adopter/Intégrer", preuve="T7"):
    return {"preuve": preuve, "axes": {"collegues": collegues}}


def test_badge_par_test_lie_au_dossier():
    assert gh.demo_implemente("x", entree(), DOSSIERS, set()) == ("../tests-pratiques/T7/", "test pratique tests-pratiques/T7/")


def test_la_fiche_est_prioritaire():
    lien, origine = gh.demo_implemente("x", entree(), DOSSIERS, {"x"})
    assert lien == "../demos/x/README.md"
    assert origine == "fiche de démonstration demos/x/README.md"


def test_pas_de_badge_pour_s_inspirer():
    assert gh.demo_implemente("x", entree("S'inspirer"), DOSSIERS, set()) is None
    assert gh.demo_implemente("x", entree("S'inspirer"), DOSSIERS, {"x"}) is None


def test_t13_bis_trouve_le_dossier_t13bis():
    assert gh.demo_implemente("x", entree(preuve="T13 bis"), DOSSIERS, set())[0] == "../tests-pratiques/T13bis-sans-cadrage/"


def test_t13_ne_prend_pas_t13bis_et_t1_ne_prend_pas_t10():
    assert gh.demo_implemente("x", entree(preuve="T13"), DOSSIERS, set())[0] == "../tests-pratiques/T13-story-legere/"
    assert gh.demo_implemente("x", entree(preuve="T1"), DOSSIERS, set())[0] == "../tests-pratiques/T1/"
    assert gh.demo_implemente("x", entree(preuve="T1"), ["T10-hypothesis"], set()) is None


def test_premiere_preuve_qui_a_un_dossier_et_suffixe_de_lettre():
    assert gh.demo_implemente("x", entree(preuve="T99, T10b"), DOSSIERS, set())[0] == "../tests-pratiques/T10-hypothesis/"


def test_preuve_sans_test_ou_dossier_absent():
    assert gh.demo_implemente("x", entree(preuve="analyse"), DOSSIERS, set()) is None
    assert gh.demo_implemente("x", entree(preuve="T55"), DOSSIERS, set()) is None


def test_exclusion_skill_creator_pas_de_badge_par_test_mais_fiche_possible():
    assert gh.demo_implemente("skill-creator", entree(), DOSSIERS, set()) is None
    assert gh.demo_implemente("skill-creator", entree(), DOSSIERS, {"skill-creator"})[0] == "../demos/skill-creator/README.md"
    assert set(gh.PREUVES_NON_DEMO) == {"skill-creator"}


def test_badge_html_avec_title_et_lien():
    html = gh.badge_implemente(("../demos/x/README.md", "fiche de démonstration demos/x/README.md"))
    assert 'href="../demos/x/README.md"' in html
    assert 'title="Implémenté : fiche de démonstration demos/x/README.md"' in html
    assert gh.badge_implemente(None) == ""


def test_idents_tests():
    assert gh.idents_tests("T7, T12") == ["T7", "T12"]
    assert gh.idents_tests("T4, T10b, kit 0.12.0") == ["T4", "T10"]
    assert gh.idents_tests("T13 bis") == ["T13bis"]


def test_page_filtre_et_tag(tmp_path):
    bilan = {
        "date": "2026-12-20", "setup": [], "duels": [], "tests_ouverts": [],
        "outils": {},
    }
    donnees = {"problemes": [{"id": "p1", "nom": "Probleme"}], "outils": []}
    gh.COURT.setdefault("p1", "Probleme")
    base = {
        "decision": "Écarter", "statut": "conclu", "type": "outil", "note": "n", "verifie_le": "2026-12-20",
        "projets_cibles": [], "conformite": {"licence": "MIT", "spdx": "MIT", "risque": "ok"},
    }
    bilan["outils"]["a"] = {**base, "preuve": "T7", "axes": {"perso_projets": "Écarter", "clients_gc": "Veille", "collegues": "Adopter/Intégrer"}}
    bilan["outils"]["b"] = {**base, "preuve": "T7", "axes": {"perso_projets": "Écarter", "clients_gc": "Veille", "collegues": "S'inspirer"}}
    outils = {k: {"id": k, "nom": k, "problemes": ["p1"], "bilan": v, "origine": "liste", "url": "https://x"} for k, v in bilan["outils"].items()}
    page = gh.partie_bilan(bilan, donnees, outils, date(2026, 12, 20), None, ["T7"], set())
    lignes = [ligne for ligne in page.split("<tr ") if "data-tags" in ligne]
    ligne_a = next(ligne for ligne in lignes if ">a<" in ligne or "a</a>" in ligne)
    ligne_b = next(ligne for ligne in lignes if "b</a>" in ligne)
    assert "implemente" in ligne_a.split("data-tags=")[1].split(">")[0]
    assert "implemente" not in ligne_b.split("data-tags=")[1].split(">")[0]
    assert 'href="../tests-pratiques/T7/"' in ligne_a
    assert 'data-filtre="implemente"' in page


def racine_demos(tmp_path, ids_demos, collegues):
    (tmp_path / "synthese").mkdir(parents=True)
    (tmp_path / "synthese" / "donnees.json").write_text('{"outils": [], "problemes": []}', encoding="utf-8")
    (tmp_path / "synthese" / "bilan.json").write_text('{"date": "2026-12-20", "outils": {}}', encoding="utf-8")
    for i in ids_demos:
        (tmp_path / "demos" / i).mkdir(parents=True)
    return tmp_path


def test_audit_avertit_pour_demo_sans_outil(tmp_path):
    racine = racine_demos(tmp_path, ["inconnu"], None)
    rapport = audit.auditer(45, 60, False, racine)
    assert "demos/inconnu/ : aucun outil de ce nom dans bilan.json" in rapport["avertissements"]
    assert rapport["erreurs"] == []


def test_audit_avertit_si_collegues_pas_adopter():
    avertissements: list[str] = []
    audit.auditer_demos(RACINE / "tests" / "fixtures", {}, avertissements)  # dossier sans demos/
    assert avertissements == []


def test_audit_avertit_collegues_hors_adopter(tmp_path):
    (tmp_path / "demos" / "x").mkdir(parents=True)
    avertissements: list[str] = []
    audit.auditer_demos(tmp_path, {"x": {"axes": {"collegues": "Veille"}}}, avertissements)
    assert avertissements == ["demos/x/ : axe collègues « Veille » au lieu de « Adopter/Intégrer » (pas de badge Implémenté)"]
    avertissements = []
    audit.auditer_demos(tmp_path, {"x": {"axes": {"collegues": "Adopter/Intégrer"}}}, avertissements)
    assert avertissements == []
