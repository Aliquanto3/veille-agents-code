import json
import sys
from datetime import date, timedelta
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

import audit_fraicheur as audit  # noqa: E402
import generer_html as gh  # noqa: E402


def classee(modele: str, score: float) -> dict:
    return {
        "harnais": "Claude Code",
        "modele": modele,
        "tests_maison": [{"test": "T6", "resultat": "r"}],
        "terminal_bench": {
            "statut": "classe",
            "version": "4.1",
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
    assert gh.egalites([classee("A", 0.60), classee("B", 0.63)]) == []


def test_non_classe_avec_plus_proche():
    config = {
        "harnais": "API OpenRouter",
        "modele": "gpt-6-luna",
        "tests_maison": [{"test": "T5-elargi", "resultat": "8/16"}],
        "terminal_bench": {
            "statut": "non_classe",
            "plus_proche": {"libelle_page": "GPT-6 Luna (max) + Codex", "score": 0.152, "version": "4.1"},
        },
    }
    ligne = gh.ligne_repere(config, ["T5-elargi"], "4.1")
    assert "non classé" in ligne
    assert "(15,2 %, GPT-6 Luna (max) + Codex, version 4.1 : autre harnais)" in ligne
    assert '<a href="../tests-pratiques/T5-elargi/">T5-elargi</a>' in ligne
    assert "autre version" in gh.ligne_repere(config, [], "4.2")


def test_vrai_fichier_trois_scores():
    classements = gh.charger_classements()
    html = gh.section_reperes(classements, ["T6", "T3-x"])
    for score in ("65,8 %", "63,9 %", "40,0 %"):
        assert score in html
    assert "Sonnet 5.5 et Opus 5.5 sont à 1,9 point d'écart, donc à égalité." in html
    assert html.count("non classé</span>") == 9


def racine_avec(tmp_path: Path, classements: str | None) -> Path:
    (tmp_path / "synthese").mkdir()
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
