"""Historique des déplacements de verdict, reconstruit depuis l'historique git de synthese/bilan.json.

Chaque version commitée du bilan est une photo : on ne garde que les changements de valeur par outil et par axe.
Sortie : synthese/historique-verdicts.json (stable : clés triées, indentation 2, seul `genere_le` varie).
Hors ligne ; seul git est appelé (subprocess, sans shell). Les versions illisibles sont ignorées et signalées.
"""

import argparse
import json
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CHEMIN_BILAN = "synthese/bilan.json"
CHEMIN_SORTIE = Path("synthese") / "historique-verdicts.json"
AXE_PERSO = "perso_projets"
JOURS_NOUVEAU = 31
JOURS_RECENT = 45

# Rang pour dire « monté » ou « descendu » ; une valeur absente de l'échelle ou un rang égal = « reclassé ».
RANG_PERSO = {"Écarter": 0, "S'inspirer": 1, "À trancher": 1, "Intégrer": 2, "Déjà en place": 3}
RANG_AXES = {"Écarter": 0, "Veille": 1, "S'inspirer": 1, "Tester": 2, "Adopter/Intégrer": 3}


def _git(depot: Path, *args: str) -> str:
    resultat = subprocess.run(
        ["git", "-C", str(depot), *args], capture_output=True, check=True, encoding="utf-8", errors="replace"
    )
    return resultat.stdout


def lire_versions(depot: Path, ref: str = "HEAD") -> tuple[list[tuple[str, dict]], dict]:
    """Versions du bilan, de la plus ancienne à la plus récente : [(date du commit, contenu)], et les compteurs.

    Les versions illisibles (JSON invalide) et les doublons consécutifs de contenu sont ignorés.
    """
    journal = _git(depot, "log", "--reverse", "--format=%H %cs", ref, "--", CHEMIN_BILAN)
    versions: list[tuple[str, dict]] = []
    ignorees = {"illisibles": 0, "doublons": 0}
    for ligne in journal.splitlines():
        if not ligne.strip():
            continue
        sha, jour = ligne.split()
        try:
            contenu = json.loads(_git(depot, "show", f"{sha}:{CHEMIN_BILAN}"))
            if not isinstance(contenu.get("outils"), dict):
                raise ValueError("pas de table d'outils")
        except (ValueError, subprocess.CalledProcessError, AttributeError):
            ignorees["illisibles"] += 1
            continue
        if versions and versions[-1][1] == contenu:
            ignorees["doublons"] += 1
            continue
        versions.append((jour, contenu))
    return versions, ignorees


def valeurs_axes(entree: dict) -> dict[str, str]:
    """Valeurs d'axe d'une entrée du bilan. Avant la v0.3, seul `decision` existe : c'est l'axe perso."""
    axes = entree.get("axes") if isinstance(entree.get("axes"), dict) else {}
    valeurs = {a: v for a, v in axes.items() if isinstance(v, str) and v}
    if AXE_PERSO not in valeurs and isinstance(entree.get("decision"), str) and entree["decision"]:
        valeurs[AXE_PERSO] = entree["decision"]
    return valeurs


def construire(versions: list[tuple[str, dict]]) -> dict[str, dict]:
    """Table {outil: {apparu_le, axes: {axe: [{date, valeur}]}, retire_le?, reapparu_le?}}."""
    outils: dict[str, dict] = {}
    presents_avant: set[str] = set()
    for jour, contenu in versions:
        presents = set(contenu["outils"])
        for ident in presents_avant - presents:
            outils[ident]["retire_le"] = jour
            outils[ident].pop("reapparu_le", None)
        for ident in sorted(presents):
            if ident not in outils:
                outils[ident] = {"apparu_le": jour, "axes": {}}
            elif ident not in presents_avant:
                outils[ident]["reapparu_le"] = jour
            entree = contenu["outils"][ident]
            for axe, valeur in valeurs_axes(entree if isinstance(entree, dict) else {}).items():
                suite = outils[ident]["axes"].setdefault(axe, [])
                if not suite or suite[-1]["valeur"] != valeur:
                    suite.append({"date": jour, "valeur": valeur})
        presents_avant = presents
    return outils


def generer(depot: Path = RACINE, ref: str = "HEAD", aujourd_hui: date | None = None) -> tuple[dict, dict]:
    versions, ignorees = lire_versions(depot, ref)
    historique = {
        "genere_le": (aujourd_hui or date.today()).isoformat(),
        "versions": len(versions),
        "outils": construire(versions),
    }
    return historique, ignorees


def ecrire(historique: dict, chemin: Path) -> None:
    texte = json.dumps(historique, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    chemin.write_text(texte, encoding="utf-8", newline="\n")


# --- Lecture pour la page ---


def charger(racine: Path = RACINE) -> dict | None:
    chemin = racine / CHEMIN_SORTIE
    if not chemin.exists():
        return None
    return json.loads(chemin.read_text(encoding="utf-8"))


def sens(axe: str, avant: str, apres: str) -> str:
    """« haut », « bas » ou « reclasse » entre deux valeurs d'un axe."""
    echelle = RANG_PERSO if axe == AXE_PERSO else RANG_AXES
    if avant not in echelle or apres not in echelle or echelle[avant] == echelle[apres]:
        return "reclasse"
    return "haut" if echelle[apres] > echelle[avant] else "bas"


def marque(axe: str, suite: list[dict]) -> tuple[str, str] | None:
    """(sens, texte) du dernier déplacement d'un axe, ou None s'il n'a jamais bougé."""
    if len(suite) < 2:
        return None
    avant, apres = suite[-2], suite[-1]
    s = sens(axe, avant["valeur"], apres["valeur"])
    fleche = {"haut": "▲ depuis", "bas": "▼ depuis", "reclasse": "↔ reclassé depuis"}[s]
    return s, f"{fleche} {avant['valeur']} · {apres['date']}"


def parcours(suite: list[dict]) -> str:
    return " → ".join(f"{m['valeur']} ({m['date']})" for m in suite)


def _jours(depuis: str, aujourd_hui: date) -> int | None:
    try:
        return (aujourd_hui - date.fromisoformat(depuis)).days
    except (ValueError, TypeError):
        return None


def est_nouveau(fiche: dict, aujourd_hui: date) -> bool:
    """Apparu depuis 31 jours au plus."""
    jours = _jours(fiche.get("apparu_le", ""), aujourd_hui)
    return jours is not None and 0 <= jours <= JOURS_NOUVEAU


def mouvements_recents(historique: dict, aujourd_hui: date) -> list[dict]:
    """Déplacements des 45 derniers jours, du plus récent au plus ancien."""
    limite = aujourd_hui - timedelta(days=JOURS_RECENT)
    lignes = []
    for ident, fiche in historique["outils"].items():
        for axe, suite in fiche["axes"].items():
            for avant, apres in zip(suite, suite[1:]):
                try:
                    quand = date.fromisoformat(apres["date"])
                except ValueError:
                    continue
                if limite <= quand <= aujourd_hui:
                    lignes.append(
                        {
                            "outil": ident,
                            "axe": axe,
                            "avant": avant["valeur"],
                            "apres": apres["valeur"],
                            "date": apres["date"],
                            "sens": sens(axe, avant["valeur"], apres["valeur"]),
                        }
                    )
    lignes.sort(key=lambda m: (m["date"], m["outil"], m["axe"]))
    lignes.sort(key=lambda m: m["date"], reverse=True)
    return lignes


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--depot", type=Path, default=RACINE, help="dossier du dépôt git (défaut : ce dépôt)")
    p.add_argument("--depuis-git", default="HEAD", metavar="REF", help="référence git dont on lit l'historique")
    p.add_argument("--sortie", type=Path, default=None, help="fichier à écrire (défaut : synthese/historique-verdicts.json)")
    args = p.parse_args()
    try:
        historique, ignorees = generer(args.depot, args.depuis_git)
    except (subprocess.CalledProcessError, FileNotFoundError, OSError) as exc:
        sys.exit(f"Lecture de l'historique git impossible : {exc}")
    sortie = args.sortie or args.depot / CHEMIN_SORTIE
    ecrire(historique, sortie)
    if ignorees["illisibles"]:
        print(f"Avertissement : {ignorees['illisibles']} version(s) illisible(s) ignorée(s).", file=sys.stderr)
    print(
        f"{sortie} : {historique['versions']} versions lues, {ignorees['illisibles']} illisibles, "
        f"{ignorees['doublons']} doublons, {len(historique['outils'])} outils.",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
