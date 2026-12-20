import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

import generer_html as gh  # noqa: E402
import historique_verdicts as hv  # noqa: E402

ENV_GIT = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def git(depot: Path, *args: str, jour: str | None = None) -> None:
    env = {**os.environ, **ENV_GIT}
    if jour:
        env["GIT_COMMITTER_DATE"] = f"{jour}T12:00:00+00:00"
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"]
    subprocess.run(["git", "-C", str(depot), *args], check=True, capture_output=True, env=env)


@pytest.fixture
def depot(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    return tmp_path


def commiter(depot: Path, contenu, jour: str) -> None:
    """Écrit synthese/bilan.json (dict en JSON, ou texte brut) et le commite à la date donnée."""
    chemin = depot / "synthese" / "bilan.json"
    chemin.parent.mkdir(exist_ok=True)
    chemin.write_text(contenu if isinstance(contenu, str) else json.dumps(contenu), encoding="utf-8")
    git(depot, "add", "-A")
    git(depot, "commit", "-q", "-m", f"v {jour}", jour=jour)


def ancien(**decisions: str) -> dict:
    """Version d'avant la v0.3 : seulement `decision`."""
    return {"outils": {k: {"decision": v} for k, v in decisions.items()}}


def v03(**axes_par_outil: dict) -> dict:
    """Version v0.3 : `decision` copie de perso_projets, plus `axes`."""
    return {
        "outils": {
            k: {"decision": a.get("perso_projets", "Écarter"), "axes": a} for k, a in axes_par_outil.items()
        }
    }


def test_trois_versions_x_monte_de_s_inspirer_a_integrer(depot):
    commiter(depot, ancien(x="S'inspirer"), "2026-10-24")
    commiter(depot, ancien(x="Intégrer"), "2026-11-14")
    commiter(depot, {**ancien(x="Intégrer"), "date": "2026-11-20"}, "2026-11-20")
    historique, ignorees = hv.generer(depot, aujourd_hui=date(2026, 12, 20))
    suite = historique["outils"]["x"]["axes"]["perso_projets"]
    assert suite == [
        {"date": "2026-10-24", "valeur": "S'inspirer"},
        {"date": "2026-11-14", "valeur": "Intégrer"},
    ]
    assert hv.marque("perso_projets", suite) == ("haut", "▲ depuis S'inspirer · 2026-11-14")
    assert historique["versions"] == 3
    assert historique["genere_le"] == "2026-12-20"
    assert ignorees == {"illisibles": 0, "doublons": 0}


def test_outil_absent_des_deux_premieres_versions(depot):
    commiter(depot, ancien(a="Intégrer"), "2026-10-24")
    commiter(depot, json.dumps(ancien(a="Intégrer"), indent=2), "2026-10-30")
    commiter(depot, ancien(a="Intégrer", y="À trancher"), "2026-11-05")
    historique, _ = hv.generer(depot)
    assert historique["outils"]["y"]["apparu_le"] == "2026-11-05"
    assert historique["outils"]["a"]["apparu_le"] == "2026-10-24"


def test_version_illisible_ignoree_et_comptee(depot):
    commiter(depot, ancien(x="Intégrer"), "2026-10-24")
    commiter(depot, "{ceci n'est pas du json", "2026-11-01")
    commiter(depot, ancien(x="Écarter"), "2026-11-10")
    historique, ignorees = hv.generer(depot)
    assert ignorees["illisibles"] == 1
    assert historique["versions"] == 2
    assert [m["valeur"] for m in historique["outils"]["x"]["axes"]["perso_projets"]] == ["Intégrer", "Écarter"]


def test_version_sans_axes_alimente_seulement_l_axe_perso_puis_les_autres_axes_apparaissent(depot):
    commiter(depot, ancien(x="S'inspirer"), "2026-10-24")
    historique, _ = hv.generer(depot)
    assert list(historique["outils"]["x"]["axes"]) == ["perso_projets"]
    commiter(
        depot,
        v03(x={"perso_projets": "S'inspirer", "clients_gc": "Veille", "collegues": "Tester"}),
        "2026-11-20",
    )
    axes = hv.generer(depot)[0]["outils"]["x"]["axes"]
    assert axes["perso_projets"] == [{"date": "2026-10-24", "valeur": "S'inspirer"}]
    assert axes["clients_gc"] == [{"date": "2026-11-20", "valeur": "Veille"}]
    assert axes["collegues"] == [{"date": "2026-11-20", "valeur": "Tester"}]


def test_doublon_de_contenu_ignore_mais_le_changement_de_valeur_est_garde(depot):
    commiter(depot, ancien(x="Intégrer"), "2026-10-24")
    commiter(depot, json.dumps(ancien(x="Intégrer"), indent=2), "2026-10-25")
    commiter(depot, ancien(x="Écarter"), "2026-10-26")
    historique, ignorees = hv.generer(depot)
    assert ignorees["doublons"] == 1
    assert historique["versions"] == 2


def test_valeur_d_axe_absente_n_est_pas_un_mouvement(depot):
    commiter(depot, v03(x={"perso_projets": "Intégrer", "clients_gc": "Tester"}), "2026-11-01")
    commiter(depot, v03(x={"perso_projets": "Intégrer"}), "2026-11-10")
    commiter(depot, v03(x={"perso_projets": "Intégrer", "clients_gc": "Tester"}), "2026-11-20")
    axes = hv.generer(depot)[0]["outils"]["x"]["axes"]
    assert axes["clients_gc"] == [{"date": "2026-11-01", "valeur": "Tester"}]


def test_outil_retire_puis_reintroduit(depot):
    commiter(depot, ancien(x="Intégrer", z="Écarter"), "2026-10-24")
    commiter(depot, ancien(z="Écarter"), "2026-11-02")
    fiche = hv.generer(depot)[0]["outils"]["x"]
    assert fiche["retire_le"] == "2026-11-02"
    assert "reapparu_le" not in fiche
    commiter(depot, ancien(x="Intégrer", z="Écarter"), "2026-11-12")
    fiche = hv.generer(depot)[0]["outils"]["x"]
    assert fiche["retire_le"] == "2026-11-02"
    assert fiche["reapparu_le"] == "2026-11-12"
    assert fiche["apparu_le"] == "2026-10-24"
    assert fiche["axes"]["perso_projets"] == [{"date": "2026-10-24", "valeur": "Intégrer"}]


def test_ref_inconnue_donne_une_erreur_git(depot):
    commiter(depot, ancien(x="Intégrer"), "2026-10-24")
    with pytest.raises(subprocess.CalledProcessError):
        hv.generer(depot, ref="branche-inexistante")


def test_sortie_stable_cles_triees_et_regeneration_identique(depot):
    commiter(depot, ancien(b="Intégrer", a="Écarter"), "2026-10-24")
    commiter(depot, ancien(b="Écarter", a="Écarter"), "2026-11-10")
    h1, _ = hv.generer(depot, aujourd_hui=date(2026, 12, 20))
    h2, _ = hv.generer(depot, aujourd_hui=date(2026, 12, 21))
    f1, f2 = depot / "h1.json", depot / "h2.json"
    hv.ecrire(h1, f1)
    hv.ecrire(h2, f2)
    t1, t2 = f1.read_text(encoding="utf-8"), f2.read_text(encoding="utf-8")
    assert t1.replace("2026-12-20", "X") == t2.replace("2026-12-21", "X")
    assert t1.index('"a"') < t1.index('"b"')
    assert '\n  "genere_le": "2026-12-20",' in t1
    assert t1.endswith("}\n")


# --- Sens et marques ---


@pytest.mark.parametrize(
    ("axe", "avant", "apres", "attendu"),
    [
        ("perso_projets", "Écarter", "Hors périmètre", "reclasse"),
        ("perso_projets", "S'inspirer", "À trancher", "reclasse"),
        ("perso_projets", "Intégrer", "Déjà en place", "haut"),
        ("perso_projets", "Déjà en place", "S'inspirer", "bas"),
        ("clients_gc", "Veille", "Tester", "haut"),
        ("collegues", "Adopter/Intégrer", "Veille", "bas"),
        ("collegues", "Veille", "S'inspirer", "reclasse"),
    ],
)
def test_sens_des_deplacements(axe, avant, apres, attendu):
    assert hv.sens(axe, avant, apres) == attendu


def test_marque_ecarter_vers_hors_perimetre_est_reclasse():
    suite = [{"date": "2026-10-24", "valeur": "Écarter"}, {"date": "2026-11-14", "valeur": "Hors périmètre"}]
    assert hv.marque("perso_projets", suite) == ("reclasse", "↔ reclassé depuis Écarter · 2026-11-14")
    fiche = {"apparu_le": "2026-10-24", "axes": {"perso_projets": suite}}
    html = gh.marque_tendance("perso_projets", fiche, date(2026, 12, 20))
    assert "↔ reclassé depuis Écarter · 2026-11-14" in html
    assert 'class="tendance reclasse"' in html
    assert "Écarter (2026-10-24) → Hors périmètre (2026-11-14)" in html


def test_marque_descente_et_html_echappe():
    suite = [{"date": "2026-10-24", "valeur": "Intégrer"}, {"date": "2026-11-14", "valeur": "S'inspirer"}]
    assert hv.marque("perso_projets", suite) == ("bas", "▼ depuis Intégrer · 2026-11-14")
    fiche = {"apparu_le": "2026-10-24", "axes": {"perso_projets": suite}}
    assert "▼ depuis Intégrer · 2026-11-14" in gh.marque_tendance("perso_projets", fiche, date(2026, 12, 20))


def test_aucune_marque_sans_deplacement_ni_nouveaute():
    fiche = {"apparu_le": "2026-10-24", "axes": {"perso_projets": [{"date": "2026-10-24", "valeur": "Intégrer"}]}}
    assert hv.marque("perso_projets", fiche["axes"]["perso_projets"]) is None
    assert gh.marque_tendance("perso_projets", fiche, date(2026, 12, 20)) == ""
    assert gh.marque_tendance("perso_projets", None, date(2026, 12, 20)) == ""


def test_nouveau_a_31_jours_mais_pas_a_32():
    fiche = {"apparu_le": "2026-11-19", "axes": {"perso_projets": [{"date": "2026-11-19", "valeur": "Intégrer"}]}}
    assert hv.est_nouveau(fiche, date(2026, 12, 20)) is True  # 31 jours
    assert hv.est_nouveau(fiche, date(2026, 12, 21)) is False  # 32 jours
    assert "nouveau · 2026-11-19" in gh.marque_tendance("perso_projets", fiche, date(2026, 12, 20))
    assert gh.marque_tendance("perso_projets", fiche, date(2026, 12, 21)) == ""
    assert hv.est_nouveau({"apparu_le": "date-bizarre"}, date(2026, 12, 20)) is False
    assert hv.est_nouveau({"apparu_le": "2027-01-01"}, date(2026, 12, 20)) is False


def test_mouvements_recents_45_jours_inclus_et_tri():
    hist = {
        "genere_le": "2026-12-20",
        "versions": 3,
        "outils": {
            "a": {"apparu_le": "2026-10-01", "axes": {"perso_projets": [
                {"date": "2026-10-01", "valeur": "Écarter"}, {"date": "2026-11-05", "valeur": "S'inspirer"}]}},
            "b": {"apparu_le": "2026-10-01", "axes": {"collegues": [
                {"date": "2026-10-01", "valeur": "Tester"}, {"date": "2026-12-01", "valeur": "Veille"}]}},
            "c": {"apparu_le": "2026-10-01", "axes": {"perso_projets": [
                {"date": "2026-10-01", "valeur": "Écarter"}, {"date": "2026-11-04", "valeur": "Intégrer"}]}},
        },
    }
    lignes = hv.mouvements_recents(hist, date(2026, 12, 20))
    assert [(m["outil"], m["date"]) for m in lignes] == [("b", "2026-12-01"), ("a", "2026-11-05")]  # 11-05 = 45 j, 11-04 = 46 j
    assert lignes[0]["sens"] == "bas" and lignes[1]["sens"] == "haut"


# --- Page ---


def donnees_minimales() -> tuple[dict, dict]:
    outils = {
        "x": {
            "id": "x", "nom": "Outil X", "url": "", "problemes": ["methode"], "origine": "liste",
            "bilan": {
                "decision": "Intégrer", "statut": "conclu", "preuve": "p", "note": "n",
                "verifie_le": "2026-09-01", "axes": {"perso_projets": "Intégrer", "clients_gc": "Tester", "collegues": "Veille"},
            },
        }
    }
    bilan = {"date": "2026-12-20", "setup": [], "duels": [], "tests_ouverts": []}
    donnees = {"problemes": [{"id": "methode"}]}
    return donnees, bilan, outils


def test_partie_bilan_avec_historique_marques_filtre_et_section():
    donnees, bilan, outils = donnees_minimales()
    hist = {
        "genere_le": "2026-12-20", "versions": 2,
        "outils": {"x": {"apparu_le": "2026-10-01", "axes": {"perso_projets": [
            {"date": "2026-10-01", "valeur": "S'inspirer"}, {"date": "2026-12-10", "valeur": "Intégrer"}]}}},
    }
    page = gh.partie_bilan(bilan, donnees, outils, date(2026, 12, 20), hist)
    assert "▲ depuis S&#x27;inspirer · 2026-12-10" in page
    assert 'data-filtre="nouveau-bouge"' in page
    assert "nouveau-bouge" in page.split('<tr data-tags="')[1].split('"')[0]
    assert "non réévalué depuis la vague du 2026-09-01" in page
    assert 'id="mouvements-recents"' in page
    assert "S&#x27;inspirer → Intégrer" in page
    assert 'id="tableau-outils"' in page


def test_partie_bilan_sans_historique_aucun_element_propre_a_l_historique():
    """Sans fichier d'historique, la page est celle d'avant la story : aucune marque, section, filtre ni « non réévalué »."""
    donnees, bilan, outils = donnees_minimales()
    page = gh.partie_bilan(bilan, donnees, outils, date(2026, 12, 20))
    for absent in ('class="tendance', "mouvements-recents", "nouveau-bouge", "non réévalué", "Historique à régénérer", "▲", "▼", "↔"):
        assert absent not in page, absent
    tags = page.split('<tr data-tags="')[1].split('"')[0].split()
    assert "a-rafraichir" in tags and "nouveau-bouge" not in tags  # filtre d'avant la story intact, pas de tag d'historique


def test_non_reevalue_sans_verifie_le_ou_avec_date_invalide():
    donnees, bilan, outils = donnees_minimales()
    hist = {"genere_le": "2026-12-20", "versions": 1, "debut": "2026-10-01", "hors_echelle": [], "outils": {}}
    del outils["x"]["bilan"]["verifie_le"]
    assert "non réévalué" not in gh.partie_bilan(bilan, donnees, outils, date(2026, 12, 20), hist)
    outils["x"]["bilan"]["verifie_le"] = "pas-une-date"
    assert "non réévalué depuis la vague du pas-une-date" in gh.partie_bilan(bilan, donnees, outils, date(2026, 12, 20), hist)
    outils["x"]["bilan"]["verifie_le"] = "2026-12-01"
    assert "non réévalué" not in gh.partie_bilan(bilan, donnees, outils, date(2026, 12, 20), hist)


def test_section_sans_mouvement_et_historique_a_jour():
    donnees, bilan, outils = donnees_minimales()
    hist = {
        "genere_le": "2026-12-20", "versions": 1, "debut": "2026-10-01", "hors_echelle": [],
        "outils": {"x": {"apparu_le": "2026-10-01", "axes": {
            "perso_projets": [{"date": "2026-10-01", "valeur": "Intégrer"}],
            "clients_gc": [{"date": "2026-10-01", "valeur": "Tester"}],
            "collegues": [{"date": "2026-10-01", "valeur": "Veille"}]}}},
    }
    page = gh.partie_bilan(bilan, donnees, outils, date(2026, 12, 20), hist)
    assert "Aucun déplacement de verdict sur la période." in page
    assert "Historique à régénérer" not in page
    assert 'class="tendance' not in page.replace('class="tendance fige"', "")


def test_historique_en_retard_sur_le_bilan_signale_sans_planter():
    donnees, bilan, outils = donnees_minimales()
    hist = {
        "genere_le": "2026-12-20", "versions": 1, "debut": "2026-10-01", "hors_echelle": [],
        "outils": {"x": {"apparu_le": "2026-10-01", "axes": {"perso_projets": [{"date": "2026-10-01", "valeur": "S'inspirer"}]}}},
    }
    page = gh.partie_bilan(bilan, donnees, outils, date(2026, 12, 20), hist)
    assert "Historique à régénérer : 3 verdict(s)" in page
    assert "x · clients_gc ; x · collegues ; x · perso_projets" in page


def test_title_echappe_dans_l_attribut():
    suite = [{"date": "2026-10-01", "valeur": 'A"><script>x</script>'}, {"date": "2026-11-01", "valeur": "Écarter"}]
    html = gh.marque_tendance("perso_projets", {"apparu_le": "2026-10-01", "axes": {"perso_projets": suite}}, date(2026, 12, 20))
    titre = html.split('title="')[1].split('"')[0]
    assert titre == "A&quot;&gt;&lt;script&gt;x&lt;/script&gt; (2026-10-01) → Écarter (2026-11-01)"
    assert "<script>" not in html


@pytest.mark.parametrize(
    ("avant", "apres", "attendu"),
    [
        ("S'inspirer", "intégrer", "haut"),
        ("s’inspirer", "Intégrer", "haut"),
        ("Écarter", "S'inspirer", "haut"),  # « Écarter » décomposé (NFD)
        ("Intégrer", " DÉJÀ EN PLACE ", "haut"),
        ("Integrer", "Écarter", "hors_echelle"),
        ("Écarter", "Hors périmètre", "reclasse"),
    ],
)
def test_sens_normalise_ou_hors_echelle(avant, apres, attendu):
    assert hv.sens("perso_projets", avant, apres) == attendu


def test_valeur_hors_echelle_marque_neutre_et_avertissement(depot):
    commiter(depot, ancien(x="S'inspirer", y="Écarter"), "2026-10-24")
    commiter(depot, ancien(x="Integrer", y="intégrer"), "2026-11-14")
    historique, _ = hv.generer(depot, aujourd_hui=date(2026, 12, 20))
    assert historique["hors_echelle"] == ["x · perso_projets · Integrer"]
    suite = historique["outils"]["x"]["axes"]["perso_projets"]
    assert hv.marque("perso_projets", suite) == ("hors_echelle", "valeur hors échelle depuis S'inspirer · 2026-11-14")
    html = gh.marque_tendance("perso_projets", historique["outils"]["x"], date(2026, 12, 20))
    assert 'class="tendance hors-echelle"' in html and "▲" not in html and "↔" not in html
    assert hv.marque("perso_projets", historique["outils"]["y"]["axes"]["perso_projets"])[0] == "haut"


def test_jamais_nouveau_pour_un_outil_de_la_premiere_version(depot):
    commiter(depot, ancien(x="Écarter"), "2026-12-01")
    commiter(depot, ancien(x="Écarter", y="Intégrer"), "2026-12-10")
    historique, _ = hv.generer(depot, aujourd_hui=date(2026, 12, 20))
    assert historique["debut"] == "2026-12-01"
    assert hv.est_nouveau(historique["outils"]["x"], date(2026, 12, 20), historique["debut"]) is False
    assert hv.est_nouveau(historique["outils"]["y"], date(2026, 12, 20), historique["debut"]) is True
    assert gh.marque_tendance("perso_projets", historique["outils"]["x"], date(2026, 12, 20), historique["debut"]) == ""


def test_first_parent_ignore_les_commits_intermediaires_d_une_branche_fusionnee(depot):
    commiter(depot, ancien(x="Écarter"), "2026-10-01")
    git(depot, "branch", "-M", "main")
    git(depot, "checkout", "-q", "-b", "br")
    commiter(depot, ancien(x="Intégrer"), "2026-10-05")  # état transitoire de branche
    commiter(depot, ancien(x="S'inspirer"), "2026-10-06")
    git(depot, "checkout", "-q", "main")
    git(depot, "merge", "-q", "--no-ff", "br", "-m", "fusion", jour="2026-10-10")
    historique, _ = hv.generer(depot, aujourd_hui=date(2026, 12, 20))
    assert historique["versions"] == 2
    assert historique["outils"]["x"]["axes"]["perso_projets"] == [
        {"date": "2026-10-01", "valeur": "Écarter"}, {"date": "2026-10-10", "valeur": "S'inspirer"}]


def test_charger_historique_illisible_donne_none(tmp_path, capsys):
    (tmp_path / "synthese").mkdir()
    (tmp_path / "synthese" / "historique-verdicts.json").write_text("{pas du json", encoding="utf-8")
    assert hv.charger(tmp_path) is None
    assert "illisible" in capsys.readouterr().err


def test_charger_historique_absent_ou_present(tmp_path):
    assert hv.charger(tmp_path) is None
    (tmp_path / "synthese").mkdir()
    (tmp_path / "synthese" / "historique-verdicts.json").write_text('{"genere_le": "d", "versions": 0, "outils": {}}', encoding="utf-8")
    assert hv.charger(tmp_path)["versions"] == 0


def test_cli_ecrit_le_fichier_sur_un_petit_depot(depot):
    commiter(depot, ancien(x="S'inspirer"), "2026-10-24")
    commiter(depot, ancien(x="Intégrer"), "2026-11-14")
    sortie = depot / "out.json"
    res = subprocess.run(
        [sys.executable, "-I", str(RACINE / "scripts" / "historique_verdicts.py"), "--depot", str(depot),
         "--depuis-git", "HEAD", "--sortie", str(sortie)],
        capture_output=True, encoding="utf-8",
    )
    assert res.returncode == 0, res.stderr
    assert json.loads(sortie.read_text(encoding="utf-8"))["outils"]["x"]["axes"]["perso_projets"][1]["valeur"] == "Intégrer"
    assert "2 versions lues, 0 illisibles, 0 doublons, 1 outils" in res.stderr
