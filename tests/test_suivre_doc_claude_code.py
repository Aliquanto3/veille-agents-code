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
    md = s.rapport_md(r, detail=True)
    ligne = [x for x in md.splitlines() if x.startswith("- a|") or x.startswith("- a\\|")][0]
    assert "a\\|b" in ligne and len(ligne) <= 205 and ligne.endswith("…")


def _main_hors_ligne(tmp_path, llms, changelog, etat_init, *extra):
    bilan, _ = bilan_test(tmp_path)
    fl, fc, etat = tmp_path / "llms.txt", tmp_path / "CHANGELOG.md", tmp_path / "etat.json"
    fl.write_text(llms, encoding="utf-8")
    fc.write_text(changelog, encoding="utf-8")
    etat.write_text(json.dumps(etat_init), encoding="utf-8")
    code = s.main(["--etat", str(etat), "--bilan", str(bilan), "--hors-ligne", str(fl), str(fc), *extra])
    return code, json.loads(etat.read_text(encoding="utf-8"))


ETAT_INIT = {"date": "2026-01-01", "derniere_version": "2.1.251",
             "pages": [{"titre": "Overview", "url": "https://code.claude.com/docs/en/overview.md"}]}


def test_llms_sans_page_reconnue_est_une_erreur_et_garde_les_pages(tmp_path, capsys):
    # Given un llms.txt devenu une page HTML, When on enregistre, Then erreur et pages conservées
    code, etat = _main_hors_ligne(tmp_path, "<html><body>Moved</body></html>", CHANGELOG, ETAT_INIT,
                                  "--enregistrer")
    assert code == 0
    assert "ERREUR source llms.txt : aucune page reconnue" in capsys.readouterr().out
    assert etat["pages"] == ETAT_INIT["pages"]
    assert etat["derniere_version"] == "2.1.305"


def test_changelog_sans_version_reconnue_est_une_erreur(tmp_path, capsys):
    # Given un changelog sans titre de version, When on enregistre, Then erreur et version conservée
    code, etat = _main_hors_ligne(tmp_path, LLMS, "# Changelog\n\n- Added /usage things\n", ETAT_INIT,
                                  "--enregistrer")
    assert code == 0
    assert "ERREUR source changelog : aucune version reconnue" in capsys.readouterr().out
    assert etat["derniere_version"] == "2.1.251"
    assert len(etat["pages"]) == 3


def test_deux_sources_meconnaissables_code_1_et_etat_intact(tmp_path):
    code, etat = _main_hors_ligne(tmp_path, "rien", "rien", ETAT_INIT, "--enregistrer")
    assert code == 1
    assert etat == ETAT_INIT
    assert [f.name for f in tmp_path.iterdir() if f.suffix == ".tmp"] == []


def test_llms_en_panne_avec_enregistrer_garde_les_pages(tmp_path):
    bilan, _ = bilan_test(tmp_path)
    etat = tmp_path / "etat.json"
    etat.write_text(json.dumps(ETAT_INIT), encoding="utf-8")

    def telecharge(url):
        if url == s.URL_CHANGELOG:
            return CHANGELOG
        raise OSError("panne llms")

    assert s.main(["--etat", str(etat), "--bilan", str(bilan), "--enregistrer"], telecharge=telecharge) == 0
    nouvel = json.loads(etat.read_text(encoding="utf-8"))
    assert nouvel["pages"] == ETAT_INIT["pages"]
    assert nouvel["derniere_version"] == "2.1.305"


def test_titre_non_version_ne_rattache_pas_ses_puces():
    texte = "## 2.1.2\n- a\n## 2024-06-01\n- b\n## Unreleased\n- c\n## [2.1.3] - 2026-01-01\n### Added\n- d\n"
    assert s.parser_changelog(texte) == [{"version": "2.1.2", "puces": ["a"]},
                                         {"version": "2.1.3", "puces": ["d"]}]


def test_mots_entiers_et_ajouts_seulement(tmp_path):
    _, b = bilan_test(tmp_path)
    nv = [{"origine": "changelog 9.0.0", "texte": t} for t in (
        "Added a scrollbar to `/usage-credits`",          # /usage-credits n'est pas /usage
        "Added skills from MCP servers",                  # aucun mot précis
        "Fixed `/usage` showing a wrong total",           # correction : jamais recoupée
        "[VSCode] Added per-skill cost in `/usage`",      # ajout préfixé : recoupé
    )]
    nv = [x for x in nv if s.est_ajout(x["texte"])]
    res = s.recouper(nv, b, THEMES)
    assert [(x["outil"], x["nouveaute"]) for x in res] == [("outil-bon", "[VSCode] Added per-skill cost in `/usage`")]
    assert res[0]["axes"] == {"perso_projets": "Intégrer", "clients_gc": "", "collegues": ""}


def test_rapport_compact_et_detail(tmp_path, capsys):
    bilan, _ = bilan_test(tmp_path)
    args = ["--etat", str(tmp_path / "e.json"), "--bilan", str(bilan), "--depuis", "2.1.251",
            "--hors-ligne", str(FIX / "llms.txt"), str(FIX / "CHANGELOG.md")]
    assert s.main(args) == 0
    compact = capsys.readouterr().out
    assert "Fixed a crash" not in compact
    assert "2.1.305 : 2 (1)" in compact
    assert "| changelog 2.1.305 | Added cost attribution by skill in /usage | coûts | outil-bon (Intégrer · " in compact
    assert s.main(args + ["--detail"]) == 0
    assert "- Fixed a crash \\| pipe" in capsys.readouterr().out


def test_ids_de_recoupements_absents_du_bilan_signales(tmp_path):
    _, b = bilan_test(tmp_path)
    themes = {"coûts": {"nouveautes": [s.motif_mot("/usage")], "outils": {"outil-bon", "outil-fantome"},
                        "mots_outils": []}}
    r = s.analyser(None, CHANGELOG, {}, {"pages": []}, "2.1.251", b, themes)
    assert r["ids_inconnus"] == ["outil-fantome"]
    assert {x["outil"] for x in r["a_reexaminer"]} == {"outil-bon"}
    assert "absents du bilan, ignorés : outil-fantome" in s.rapport_md(r)
