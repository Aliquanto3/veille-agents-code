"""Fiches de démonstration `demos/*/README.md` : conformité au modèle."""

import re
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
FICHES = sorted((RACINE / "demos").glob("*/README.md"))
TITRES = [
    "Objectif",
    "Public et durée",
    "Prérequis et conformité",
    "Étapes",
    "Résultat attendu",
    "Pièges connus",
    "Pour aller plus loin",
]
IDS_PILOTES = {"natif-memoire", "contexte-fixe", "otel", "mutation", "playwright-mcp"}


def test_les_cinq_fiches_pilotes_existent():
    assert {f.parent.name for f in FICHES} >= IDS_PILOTES


def test_le_modele_porte_les_sept_titres_dans_l_ordre():
    texte = (RACINE / "demos" / "MODELE.md").read_text(encoding="utf-8")
    bloc = texte.split("```markdown", 1)[1]
    assert re.findall(r"^## (.+)$", bloc, re.M) == TITRES


@pytest.mark.parametrize("fiche", FICHES, ids=lambda f: f.parent.name)
def test_fiche_conforme(fiche):
    texte = fiche.read_text(encoding="utf-8")
    assert re.findall(r"^## (.+)$", texte, re.M) == TITRES
    assert len(texte.splitlines()) <= 60
    assert "C:\\" not in texte
    liens = re.findall(r"\]\(([^)#]*tests-pratiques/[^)#]*)\)", texte)
    assert liens, "aucun lien vers tests-pratiques/"
    for lien in liens:
        assert (fiche.parent / lien).resolve().exists(), lien


@pytest.mark.parametrize("fiche", FICHES, ids=lambda f: f.parent.name)
def test_resultat_attendu_chiffre(fiche):
    texte = fiche.read_text(encoding="utf-8")
    resultat = texte.split("## Résultat attendu", 1)[1].split("\n## ", 1)[0]
    assert re.search(r"\d", re.sub(r"\]\([^)]*\)|\bT\d+\w*", "", resultat)), "aucun nombre hors identifiants de test"
