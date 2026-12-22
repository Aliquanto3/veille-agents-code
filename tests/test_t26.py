"""T26 : règles qui décident du résultat (sélection, fuites, lecture des réponses, décision)."""

import importlib.util
import sys
from pathlib import Path

import pytest

DOSSIER = Path(__file__).resolve().parents[1] / "tests-pratiques" / "T26-cadrage-multicouches"
spec = importlib.util.spec_from_file_location("t26", DOSSIER / "t26.py")
t26 = importlib.util.module_from_spec(spec)
sys.modules["t26"] = t26
spec.loader.exec_module(t26)


@pytest.mark.parametrize("sujet,attendu", [
    ("merge: 5.9 encart (revue)", "5.9"),
    ("merge: story/9-4-vocabulaire", "9.4"),
    ("merge: story 7.3 (pile 5.5 → 6.3)", "7.3"),
    ("Merge pull request #21 from x/story/8.6-annotations", "8.6"),
    ("fix: story 2.4", None),
    ("feat: 1.2 et 1.3", None),
    ("feat: v0.1.0 migrations", None),
])
def test_etiquette(sujet, attendu):
    assert t26.etiquette(sujet) == attendu


def test_cadrage_d_origine_reconnu():
    motif = t26.nom_libre("5.9")
    assert all(motif.search(n) for n in ("5-9-encart.md", "spec-5-9-encart.md", "story-5.9.md"))
    assert not any(motif.search(n) for n in ("15-9-x.md", "5-90-x.md", "5-8-x.md"))


def test_reponses_illisibles_refusees():
    assert t26.objet_json('ok {"constats": []}', "constats", ("titre",)) == []
    for texte in ("rien", '{"constats": [{"x": 1}]}', '{"constats": '):
        with pytest.raises(ValueError):
            t26.objet_json(texte, "constats", ("titre",))
    with pytest.raises(ValueError):
        t26.objet_json('{"verdicts": [{"n": 1}]}', "verdicts", ("n",), 2)


def test_borne_haute():
    assert t26.borne_haute(3, 3, 30) == pytest.approx(0.136, abs=0.001)
    assert t26.borne_haute(3, 3, 12) > 0.20


@pytest.mark.parametrize("n,b,c,high,gain,debut", [
    (11, 0, 0, 0, 0.5, "Trop tôt"),
    (12, 6, 0, 0, 0.5, "Arrêt"),
    (12, 0, 0, 0, 0.5, "Continuer"),
    (30, 3, 3, 0, 0.3, "Voie légère confirmée à 20 points près, gain d'au moins"),
    (30, 3, 3, 0, 0.1, "Voie légère confirmée à 20 points près, gain de 25 % non"),
    (30, 3, 3, 2, 0.3, "Non concluant à 30"),
    (30, 6, 3, 0, 0.3, "Non concluant à 30"),
    (44, 10, 5, 0, 0.3, "Non concluant :"),
])
def test_decision(n, b, c, high, gain, debut):
    assert t26.decision(n, b, c, high, gain).startswith(debut)
