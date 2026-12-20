import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

import balayer_couverture as bc  # noqa: E402

URL_CONNUE = "https://github.com/paperclipai/paperclip"
URL_INVENTEE = "https://github.com/zzqx-inconnu/zzqx-depot-fictif"
JOUR = date(2026, 12, 20)


def test_topics_de_gestion_ignores():
    assert bc.topics_a_balayer(["claude-code", "ai-portfolio", "status-dev"]) == ["claude-code"]


def test_topics_option_ignorer_et_doublons():
    assert bc.topics_a_balayer(["mcp", "Python", "mcp", "agents"], ["python"]) == ["mcp", "agents"]


def test_extraction_recently_added():
    readme = """# Awesome
[a](https://github.com/x/old)
## Recently Added
- [un](https://github.com/o1/r1) et [deux](https://github.com/o2/r2.git)
### Sous-section
- [doublon](https://github.com/o1/r1/blob/main/f.md)
## Autre section
- [t1](https://github.com/o3/r3) [t2](https://github.com/o4/r4) [t3](https://github.com/o5/r5)
"""
    assert bc.extraire_recently_added(readme) == ["https://github.com/o1/r1", "https://github.com/o2/r2"]


def test_extraction_sans_section():
    assert bc.extraire_recently_added("# Rien\nhttps://github.com/a/b") == []


def test_filtre_etoiles_et_archives():
    res = [
        {"url": "u499", "stargazersCount": 499, "isArchived": False},
        {"url": "u500", "stargazersCount": 500, "isArchived": False},
        {"url": "u12000", "stargazersCount": 12000, "isArchived": False},
        {"url": "uarch", "stargazersCount": 12000, "isArchived": True},
    ]
    assert [r["url"] for r in bc.filtrer_recherche(res, 500)] == ["u500", "u12000"]


def test_filtre_deja_vu():
    corpus = bc.charger_corpus()
    gardes = bc.filtrer_deja_vu([URL_CONNUE, URL_INVENTEE], corpus, JOUR)
    assert gardes == {URL_INVENTEE: "nouveau"}


def test_tronquer_et_pipe_echappe():
    assert len(bc.tronquer("a" * 300)) == 120
    assert bc.tronquer(" a \n b ") == "a b"
    r = {"date": "2026-12-20", "min_etoiles": 500, "sources": [{"source": "s", "erreur": None, "sections": [
        {"topic": "t", "erreur": None, "depots": [{"url": "u", "etoiles": 1, "dernier_push": "2026-01-01", "statut": "nouveau", "description": "a|b"}]}]}]}
    assert "a\\|b" in bc.rapport_markdown(r)


def faux_gh(depots_topics, recherche, readme, panne_topics=False, panne_awesome=False):
    def gh(args):
        if args[:2] == ["repo", "list"]:
            if panne_topics:
                raise bc.ErreurGh("quota 403")
            assert "public" in args
            return json.dumps(depots_topics)
        if args[:2] == ["search", "repos"]:
            return json.dumps(recherche[args[args.index("--topic") + 1]])
        if args[0] == "api" and args[1].endswith("/readme"):
            if panne_awesome:
                raise bc.ErreurGh("gh introuvable")
            return readme
        if args[0] == "api":
            return json.dumps({"stargazers_count": 42, "pushed_at": "2026-12-01T10:00:00Z", "description": "desc"})
        raise AssertionError(args)

    return gh


DEPOTS = [{"name": "p", "repositoryTopics": [{"name": "claude-code"}, {"name": "ai-portfolio"}, {"name": "status-dev"}]}, {"name": "q", "repositoryTopics": None}]
RECHERCHE = {"claude-code": [
    {"url": URL_CONNUE, "stargazersCount": 9000, "isArchived": False, "description": "connu", "pushedAt": "2026-12-10T00:00:00Z"},
    {"url": URL_INVENTEE, "stargazersCount": 800, "isArchived": False, "description": "x|y", "pushedAt": "2026-12-11T00:00:00Z"},
    {"url": "https://github.com/zzqx-bas/zzqx-bas", "stargazersCount": 10, "isArchived": False, "description": "", "pushedAt": ""},
]}
README = "## Recently Added\n- https://github.com/zzqx-aw/zzqx-nouveau\n- " + URL_INVENTEE + "\n## Fin\n- https://github.com/zzqx-hors/zzqx-hors\n"


def test_balayage_complet():
    res = bc.balayer(faux_gh(DEPOTS, RECHERCHE, README), JOUR)
    assert res["urls"] == [URL_INVENTEE, "https://github.com/zzqx-aw/zzqx-nouveau"]
    awesome = res["sources"][1]["sections"][0]["depots"][0]
    assert (awesome["etoiles"], awesome["dernier_push"], awesome["description"]) == (42, "2026-12-01", "desc")
    assert res["sources"][0]["sections"][0]["depots"][0]["etoiles"] == 800


def test_panne_topics_garde_awesome():
    res = bc.balayer(faux_gh(DEPOTS, RECHERCHE, README, panne_topics=True), JOUR)
    md = bc.rapport_markdown(res)
    assert "Source en erreur" in md and "quota 403" in md
    assert "zzqx-aw/zzqx-nouveau" in md


def test_main_code_retour_et_liste(tmp_path, capsys):
    liste = tmp_path / "l.txt"
    assert bc.main(["--liste", str(liste)], faux_gh(DEPOTS, RECHERCHE, README, panne_topics=True), JOUR) == 0
    assert liste.read_text(encoding="utf-8") == "https://github.com/zzqx-aw/zzqx-nouveau\n" + URL_INVENTEE + "\n"
    assert bc.main([], faux_gh(DEPOTS, RECHERCHE, README, True, True), JOUR) == 1
    capsys.readouterr()
    assert bc.main(["--json"], faux_gh(DEPOTS, RECHERCHE, README), JOUR) == 0
    assert json.loads(capsys.readouterr().out)["urls"] == [URL_INVENTEE, "https://github.com/zzqx-aw/zzqx-nouveau"]


def test_appeler_gh_absent(monkeypatch):
    def boum(*a, **k):
        raise FileNotFoundError

    monkeypatch.setattr(bc.subprocess, "run", boum)
    with pytest.raises(bc.ErreurGh, match="introuvable"):
        bc.appeler_gh(["api", "x"])


def test_cli_deja_vu_inchangee():
    r = subprocess.run([sys.executable, "-I", str(RACINE / "scripts" / "deja_vu.py"), URL_INVENTEE], capture_output=True, text=True, encoding="utf-8", check=True)
    sortie = json.loads(r.stdout)
    assert sortie["compte"] == {"connu": 0, "indice": 0, "nouveau": 1, "a_rafraichir": 0, "avec_alerte": 0}
    assert sortie["seuil_fraicheur_jours"] == 45
    assert sortie["liens"][0]["statut"] == "nouveau"
    r2 = subprocess.run([sys.executable, "-I", str(RACINE / "scripts" / "deja_vu.py"), URL_CONNUE], capture_output=True, text=True, encoding="utf-8", check=True)
    assert json.loads(r2.stdout)["liens"][0]["statut"] == "connu"


def test_section_vide_signalee():
    res = bc.balayer(faux_gh(DEPOTS, RECHERCHE, "## Recently Added\n![img](a.svg)\n# Suite\nhttps://github.com/a/b\n"), JOUR)
    assert res["sources"][1]["note"] == "aucun lien GitHub dans la section (absente, ou rendue en image)"
    assert "Note : aucun lien GitHub" in bc.rapport_markdown(res)
