import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import suivre_doc_claude_code as s  # noqa: E402

FIX = Path(__file__).parent / "fixtures" / "claude_code_docs"
LLMS = (FIX / "llms.txt").read_text(encoding="utf-8")
CHANGELOG = (FIX / "CHANGELOG.md").read_text(encoding="utf-8")
THEMES = s.charger_themes()


def bilan_test(tmp_path):
    b = {"outils": {
        "outil-bon": {"decision": "Intégrer", "note": "Compte les dépenses, complète ccusage.",
                      "axes": {"perso_projets": "Intégrer"}},
        "outil-ecarte": {"decision": "Écarter", "note": "Cite ccusage aussi.",
                         "axes": {"perso_projets": "Écarter", "collegues": "Écarter"}},
    }}
    p = tmp_path / "bilan.json"
    p.write_text(json.dumps(b), encoding="utf-8")
    return p, b


def test_pages_ajoutees_et_retirees():
    pages = s.parser_llms(LLMS)
    assert len(pages) == 3
    anciennes = [{"titre": "Overview", "url": "https://code.claude.com/docs/en/overview.md"},
                 {"titre": "Vieille", "url": "https://code.claude.com/docs/en/vieille.md"}]
    ajoutees, retirees = s.comparer_pages(anciennes, pages)
    assert [p["titre"] for p in ajoutees] == ["Hooks", "Cost tracking"]
    assert [p["titre"] for p in retirees] == ["Vieille"]


def test_versions_comparaison_numerique():
    sel = s.versions_recentes(s.parser_changelog(CHANGELOG), "2.1.251")
    assert [e["version"] for e in sel] == ["2.1.305"]
    assert s.cle_version("2.1.99") < s.cle_version("2.1.251")
    assert sel[0]["puces"][0] == "Added cost attribution by skill in /usage"


def test_recoupement_outil_positif_seulement(tmp_path):
    _, b = bilan_test(tmp_path)
    nv = [{"origine": "changelog 2.1.305", "texte": "Added cost attribution by skill in /usage"}]
    res = s.recouper(nv, b, THEMES)
    assert {(x["outil"], x["theme"]) for x in res} == {("outil-bon", "coûts")}
    assert res[0]["verdict"] == "Intégrer"


def test_changelog_en_echec_garde_ancienne_version(tmp_path, capsys):
    bilan, _ = bilan_test(tmp_path)
    etat = tmp_path / "etat.json"
    etat.write_text(json.dumps({"date": "2026-01-01", "derniere_version": "2.1.251", "pages": []}),
                    encoding="utf-8")

    def telecharge(url):
        if url == s.URL_LLMS:
            return LLMS
        raise OSError("panne simulée")

    code = s.main(["--etat", str(etat), "--bilan", str(bilan), "--enregistrer"], telecharge=telecharge)
    sortie = capsys.readouterr().out
    assert code == 0
    assert "ERREUR source changelog" in sortie and "panne simulée" in sortie
    nouvel = json.loads(etat.read_text(encoding="utf-8"))
    assert nouvel["derniere_version"] == "2.1.251"
    assert len(nouvel["pages"]) == 3


def test_deux_echecs_code_non_nul(tmp_path):
    bilan, _ = bilan_test(tmp_path)

    def telecharge(url):
        raise OSError("x")

    assert s.main(["--etat", str(tmp_path / "e.json"), "--bilan", str(bilan)], telecharge=telecharge) == 1


def test_sans_enregistrer_etat_intact(tmp_path):
    bilan, _ = bilan_test(tmp_path)
    etat = tmp_path / "etat.json"
    contenu = json.dumps({"date": "2026-01-01", "derniere_version": "2.1.251", "pages": []})
    etat.write_text(contenu, encoding="utf-8")
    code = s.main(["--etat", str(etat), "--bilan", str(bilan), "--hors-ligne",
                   str(FIX / "llms.txt"), str(FIX / "CHANGELOG.md")])
    assert code == 0
    assert etat.read_text(encoding="utf-8") == contenu
    s.main(["--etat", str(etat), "--bilan", str(bilan), "--hors-ligne",
            str(FIX / "llms.txt"), str(FIX / "CHANGELOG.md"), "--enregistrer"])
    assert json.loads(etat.read_text(encoding="utf-8"))["derniere_version"] == "2.1.305"


def test_rapport_tronque_et_echappe_pipe():
    r = {"erreurs": {}, "reference": "1.0.0", "pages_ajoutees": [], "pages_retirees": [],
         "versions": [{"version": "1.0.1", "puces": ["a|b " + "x" * 300]}], "a_reexaminer": []}
    md = s.rapport_md(r)
    ligne = [x for x in md.splitlines() if x.startswith("- a|") or x.startswith("- a\\|")][0]
    assert "a\\|b" in ligne and len(ligne) <= 205 and ligne.endswith("…")
