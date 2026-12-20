import json
import sys
from datetime import date, timedelta
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

import audit_fraicheur as audit  # noqa: E402
import generer_html as gh  # noqa: E402


def classee(modele: str, score: float, version: str = "4.1") -> dict:
    return {
        "harnais": "Claude Code",
        "modele": modele,
        "tests_maison": [{"test": "T6", "resultat": "r"}],
        "terminal_bench": {
            "statut": "classe",
            "version": version,
            "libelle_page": modele,
            "score": score,
            "ic95": [score - 0.03, score + 0.03],
        },
    }


def test_egalite_a_1_9_point():
    assert gh.egalites([classee("Opus 5.5", 0.658), classee("Sonnet 5.5", 0.639)]) == [("Opus 5.5", "Sonnet 5.5", 1.9)]


def test_pas_d_egalite_a_25_8_points():
    assert gh.egalites([classee("Opus 5.5", 0.658), classee("Haiku 5.5", 0.400)]) == []


def test_ecart_de_3_points_pile_n_est_pas_une_egalite():
    # 0.60/0.63 et 0.59/0.62 tombent de part et d'autre de 3,0 en flottant : aucun des deux n'est une égalité.
    assert gh.egalites([classee("A", 0.60), classee("B", 0.63)]) == []
    assert gh.egalites([classee("A", 0.59), classee("B", 0.62)]) == []


def test_ecart_de_2_96_points_est_une_egalite_affichee_sans_arrondi_a_3():
    assert gh.egalites([classee("A", 0.6), classee("B", 0.6296)]) == [("A", "B", 2.96)]
    html = gh.section_reperes({"collecte_le": "2026-12-20", "configurations": [classee("A", 0.6), classee("B", 0.6296)]}, [])
    assert "A et B sont à 2,96 points d'écart, donc à égalité." in html


def test_pas_d_egalite_entre_versions_differentes_du_benchmark():
    assert gh.egalites([classee("A", 0.60, "4.1"), classee("B", 0.61, "2.1")]) == []
    assert gh.egalites([classee("A", 0.60, "4.1"), classee("B", 0.61, "2.1"), classee("C", 0.62, "4.1")]) == [("A", "C", 2.0)]


def non_classe(harnais: str, modele: str, plus_proche: dict) -> dict:
    return {
        "harnais": harnais,
        "modele": modele,
        "tests_maison": [{"test": "T5-elargi", "resultat": "8/16"}],
        "terminal_bench": {"statut": "non_classe", "plus_proche": plus_proche},
    }


def test_non_classe_plus_proche_autre_harnais():
    pp = {"libelle_page": "GPT-6 Luna (max) + Codex", "harnais": "Codex", "modele": "GPT-6 Luna", "score": 0.152, "version": "4.1"}
    ligne = gh.ligne_repere(non_classe("API OpenRouter", "gpt-6-luna", pp), ["T5-elargi"], "4.1")
    assert "non classé" in ligne
    assert "(15,2 %, GPT-6 Luna (max) + Codex, version 4.1 : autre harnais)" in ligne
    assert '<a href="../tests-pratiques/T5-elargi/">T5-elargi</a>' in ligne


def test_non_classe_plus_proche_differences_combinees():
    pp = {"libelle_page": "Opus 4.8 (max) + Claude Code", "harnais": "Claude Code", "modele": "Opus 4.8", "score": 0.5, "version": "2.1"}
    ligne = gh.ligne_repere(non_classe("Claude Code", "Opus 5.5", pp), [], "4.1")
    assert ": autre version du modèle, autre version du benchmark)" in ligne
    pp_meme_version = dict(pp, harnais="Codex", modele="Opus 5.5", version="4.1")
    assert ": autre harnais)" in gh.ligne_repere(non_classe("Claude Code", "Opus 5.5", pp_meme_version), [], "4.1")


def test_non_classe_plus_proche_sans_harnais_ni_modele():
    pp = {"libelle_page": "Libellé illisible", "harnais": None, "modele": None, "score": 0.3, "version": "4.2"}
    ligne = gh.ligne_repere(non_classe("Claude Code", "Opus 5.5", pp), [], "4.1")
    assert ": différence non établie)" in ligne


def test_score_hors_bornes_jamais_affiche_en_milliers_de_pourcent():
    assert gh.pct(0.658) == "65,8 %"
    assert gh.pct(65.8) == "valeur invalide"


def test_vrai_fichier_coherent():
    classements = gh.charger_classements()
    configs = classements["configurations"]
    html = gh.section_reperes(classements, ["T6", "T3-x"])
    assert html.count('<th scope="row">') == len(configs)
    assert "valeur invalide" not in html
    for c in configs:
        tb = c["terminal_bench"]
        if tb["statut"] == "classe":
            assert gh.pct(tb["score"]) in html
        if tb.get("plus_proche"):
            assert tb["plus_proche"]["harnais"] and tb["plus_proche"]["modele"]
    assert html.count("non classé</span>") == sum(c["terminal_bench"]["statut"] != "classe" for c in configs)


def racine_avec(tmp_path: Path, classements: str | None) -> Path:
    (tmp_path / "synthese").mkdir(parents=True)
    (tmp_path / "data").mkdir()
    (tmp_path / "synthese" / "donnees.json").write_text('{"outils": [], "problemes": []}', encoding="utf-8")
    (tmp_path / "synthese" / "bilan.json").write_text('{"date": "2026-12-20", "outils": {}}', encoding="utf-8")
    if classements is not None:
        (tmp_path / "data" / "classements-publics.json").write_text(classements, encoding="utf-8")
    return tmp_path


def rapport(tmp_path: Path, collecte: str, configs: list[dict]) -> dict:
    contenu = json.dumps({"collecte_le": collecte, "configurations": configs})
    return audit.auditer(45, 60, False, racine=racine_avec(tmp_path, contenu))


def test_audit_avertit_a_46_jours(tmp_path):
    collecte = (date.today() - timedelta(days=46)).isoformat()
    r = rapport(tmp_path, collecte, [classee("Opus 5.5", 0.658)])
    assert r["erreurs"] == []
    assert any("vieille de 46 jours" in a for a in r["avertissements"])


def test_audit_silencieux_a_45_jours(tmp_path):
    collecte = (date.today() - timedelta(days=45)).isoformat()
    r = rapport(tmp_path, collecte, [classee("Opus 5.5", 0.658)])
    assert r["erreurs"] == [] and r["avertissements"] == []


def test_audit_erreur_classe_sans_score(tmp_path):
    config = classee("Opus 5.5", 0.658)
    del config["terminal_bench"]["score"]
    r = rapport(tmp_path, date.today().isoformat(), [config])
    assert r["erreurs"] == ["classements-publics.json : Claude Code + Opus 5.5 est « classe » sans score ou sans version"]


def test_audit_erreur_json_invalide(tmp_path):
    r = audit.auditer(45, 60, False, racine=racine_avec(tmp_path, "{pas du json"))
    assert len(r["erreurs"]) == 1 and r["erreurs"][0].startswith("classements-publics.json invalide")


def test_audit_fichier_absent_sans_effet(tmp_path):
    r = audit.auditer(45, 60, False, racine=racine_avec(tmp_path, None))
    assert r["erreurs"] == []


def test_audit_erreur_collecte_dans_le_futur(tmp_path):
    r = rapport(tmp_path, (date.today() + timedelta(days=1)).isoformat(), [classee("Opus 5.5", 0.658)])
    assert len(r["erreurs"]) == 1 and "dans le futur" in r["erreurs"][0]


def test_audit_refuse_score_en_pourcentage(tmp_path):
    config = classee("Opus 5.5", 0.658)
    config["terminal_bench"]["score"] = 65.8
    r = rapport(tmp_path, date.today().isoformat(), [config])
    assert r["erreurs"] == ["classements-publics.json : Claude Code + Opus 5.5 est « classe » sans score ou sans version"]


def test_audit_refuse_ic95_qui_n_encadre_pas_le_score(tmp_path):
    for ic in ([0.70, 0.75], [0.6], [0.6, 1.2]):
        config = classee("Opus 5.5", 0.658)
        config["terminal_bench"]["ic95"] = ic
        r = rapport(tmp_path / str(len(ic)) / str(ic[0]), date.today().isoformat(), [config])
        assert len(r["erreurs"]) == 1 and "IC95 invalide" in r["erreurs"][0], ic


def test_audit_refuse_plus_proche_sans_version(tmp_path):
    config = non_classe("API", "m", {"libelle_page": "x", "harnais": None, "modele": None, "score": 0.2})
    r = rapport(tmp_path, date.today().isoformat(), [config])
    assert len(r["erreurs"]) == 1 and "« plus proche »" in r["erreurs"][0]
