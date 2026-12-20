"""Badge « Implémenté » : fiche de démonstration ou dossier de test, exclusion, filtre, audit."""

import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

import audit_fraicheur as audit  # noqa: E402
import generer_html as gh  # noqa: E402

DOSSIERS = ["T1", "T10-hypothesis", "T13-story-legere", "T13bis-sans-cadrage", "T16-compaction-brief", "T4", "T7", "T7ter-design-md", "T8", "T8-elargi"]


def entree(collegues="Adopter/Intégrer", preuve="T7", risque="ok"):
    return {"preuve": preuve, "axes": {"collegues": collegues}, "conformite": {"risque": risque}}


def test_liste_d_autorisation_versionnee():
    assert set(gh.DEMOS_PAR_TEST) == {"frontend-design", "diff-cover", "compaction-brief"}
    assert [gh.DEMOS_PAR_TEST[i][0] for i in ("frontend-design", "diff-cover", "compaction-brief")] == ["T7", "T4", "T16"]


def test_badge_par_test_seulement_pour_un_outil_autorise():
    lien, origine = gh.demo_implemente("frontend-design", entree(), DOSSIERS, set())
    assert lien == "../tests-pratiques/T7/"
    assert origine.startswith("test pratique tests-pratiques/T7/ (")
    assert gh.demo_implemente("compaction-brief", entree(preuve="T16"), DOSSIERS, set())[0] == "../tests-pratiques/T16-compaction-brief/"


def test_outil_non_liste_avec_test_cite_n_a_pas_de_badge():
    assert gh.demo_implemente("impeccable", entree(preuve="T7"), DOSSIERS, set()) is None
    assert gh.demo_implemente("skill-creator", entree(preuve="T7, banc de rejeu"), DOSSIERS, set()) is None
    assert gh.demo_implemente("sandbox-wsl", entree(preuve="T8 élargi"), DOSSIERS, set()) is None


def test_outil_autorise_dont_le_dossier_manque_n_a_pas_de_badge():
    assert gh.demo_implemente("diff-cover", entree(preuve="T4"), ["T40-autre"], set()) is None


def test_la_fiche_est_prioritaire():
    lien, origine = gh.demo_implemente("x", entree(), DOSSIERS, {"x"})
    assert lien == "../demos/x/README.md"
    assert origine == "fiche de démonstration demos/x/README.md"
    assert gh.demo_implemente("diff-cover", entree(preuve="T4"), DOSSIERS, {"diff-cover"})[0] == "../demos/diff-cover/README.md"


def test_pas_de_badge_pour_s_inspirer():
    assert gh.demo_implemente("frontend-design", entree("S'inspirer"), DOSSIERS, set()) is None
    assert gh.demo_implemente("x", entree("S'inspirer"), DOSSIERS, {"x"}) is None


def test_risque_bloquant_pas_de_badge_meme_avec_fiche():
    assert gh.demo_implemente("x", entree(risque="bloquant"), DOSSIERS, {"x"}) is None
    assert gh.demo_implemente("frontend-design", entree(risque="bloquant"), DOSSIERS, set()) is None
    assert gh.demo_implemente("x", entree(risque="vigilance"), DOSSIERS, {"x"})[0] == "../demos/x/README.md"


def test_trouver_dossier_suffixes():
    assert gh.trouver_dossier("T13bis", DOSSIERS) == "T13bis-sans-cadrage"
    assert gh.trouver_dossier("T13", DOSSIERS) == "T13-story-legere"
    assert gh.trouver_dossier("T1", DOSSIERS) == "T1"
    assert gh.trouver_dossier("T1", ["T10-hypothesis"]) is None
    assert gh.trouver_dossier("T7ter", DOSSIERS) == "T7ter-design-md"
    assert gh.trouver_dossier("T8-elargi", DOSSIERS) == "T8-elargi"
    assert gh.trouver_dossier("T8", DOSSIERS) == "T8"


def test_badge_html_avec_title_et_lien():
    html = gh.badge_implemente(("../demos/x/README.md", "fiche de démonstration demos/x/README.md"))
    assert 'href="../demos/x/README.md"' in html
    assert 'title="Implémenté : fiche de démonstration demos/x/README.md"' in html
    assert gh.badge_implemente(None) == ""


def test_idents_tests():
    assert gh.idents_tests("T7, T12") == ["T7", "T12"]
    assert gh.idents_tests("T4, T10b, kit 0.12.0") == ["T4", "T10"]
    assert gh.idents_tests("T13 bis") == ["T13bis"]
    assert gh.idents_tests("T7 ter") == ["T7ter"]
    assert gh.idents_tests("T8 élargi") == ["T8-elargi"]
    assert gh.idents_tests("T5, T5 élargi") == ["T5", "T5-elargi"]
    assert gh.idents_tests("T7 bistro") == ["T7"]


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
    bilan["outils"]["frontend-design"] = {**base, "preuve": "T7", "axes": {"perso_projets": "Écarter", "clients_gc": "Veille", "collegues": "Adopter/Intégrer"}}
    bilan["outils"]["b"] = {**base, "preuve": "T7", "axes": {"perso_projets": "Écarter", "clients_gc": "Veille", "collegues": "S'inspirer"}}
    bilan["outils"]["c"] = {**base, "preuve": "T7", "axes": {"perso_projets": "Écarter", "clients_gc": "Veille", "collegues": "Adopter/Intégrer"}}
    outils = {k: {"id": k, "nom": k, "problemes": ["p1"], "bilan": v, "origine": "liste", "url": "https://x"} for k, v in bilan["outils"].items()}
    page = gh.partie_bilan(bilan, donnees, outils, date(2026, 12, 20), None, ["T7"], set())
    lignes = [ligne for ligne in page.split("<tr ") if "data-tags" in ligne]
    ligne_a = next(ligne for ligne in lignes if "frontend-design</a>" in ligne)
    ligne_b = next(ligne for ligne in lignes if "b</a>" in ligne)
    ligne_c = next(ligne for ligne in lignes if "c</a>" in ligne)
    assert "implemente" in ligne_a.split("data-tags=")[1].split(">")[0]
    assert "implemente" not in ligne_b.split("data-tags=")[1].split(">")[0]
    assert "implemente" not in ligne_c.split("data-tags=")[1].split(">")[0]  # test cité, mais hors liste d'autorisation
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


def test_audit_avertit_collegues_hors_adopter(tmp_path):
    (tmp_path / "demos" / "x").mkdir(parents=True)
    avertissements: list[str] = []
    audit.auditer_demos(tmp_path, {"x": {"axes": {"collegues": "Veille"}}}, avertissements, {})
    assert avertissements == ["demos/x/ : axe collègues « Veille » au lieu de « Adopter/Intégrer » (pas de badge Implémenté)"]
    avertissements = []
    audit.auditer_demos(tmp_path, {"x": {"axes": {"collegues": "Adopter/Intégrer"}}}, avertissements, {})
    assert avertissements == []


def test_audit_avertit_fiche_a_risque_bloquant(tmp_path):
    (tmp_path / "demos" / "x").mkdir(parents=True)
    avertissements: list[str] = []
    outil = {"axes": {"collegues": "Adopter/Intégrer"}, "conformite": {"risque": "bloquant"}}
    audit.auditer_demos(tmp_path, {"x": outil}, avertissements, {})
    assert avertissements == ["demos/x/ : risque de conformité bloquant (pas de badge Implémenté)"]


def test_audit_avertit_sur_la_liste_d_autorisation(tmp_path):
    (tmp_path / "tests-pratiques" / "T7").mkdir(parents=True)
    liste = {"absent": ("T7", "j"), "sans-dossier": ("T99", "j"), "veille": ("T7", "j"), "bon": ("T7", "j")}
    outils = {
        "sans-dossier": {"axes": {"collegues": "Adopter/Intégrer"}},
        "veille": {"axes": {"collegues": "Veille"}},
        "bon": {"axes": {"collegues": "Adopter/Intégrer"}, "conformite": {"risque": "ok"}},
    }
    avertissements: list[str] = []
    audit.auditer_demos(tmp_path, outils, avertissements, liste)
    assert avertissements == [
        "DEMOS_PAR_TEST[absent] : aucun outil de ce nom dans bilan.json",
        "DEMOS_PAR_TEST[sans-dossier] : aucun dossier tests-pratiques/ pour T99",
        "DEMOS_PAR_TEST[veille] : axe collègues « Veille » au lieu de « Adopter/Intégrer » (pas de badge Implémenté)",
    ]


def test_audit_du_depot_sans_avertissement_de_demo():
    rapport = audit.auditer(45, 60, False)
    assert [a for a in rapport["avertissements"] if a.startswith(("demos/", "DEMOS_PAR_TEST"))] == []
