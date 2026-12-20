"""Dit, pour chaque lien d'une liste, s'il a déjà été examiné par la veille, où, et s'il doit être rafraîchi.

Usage :
  uv run --no-project python -I scripts/deja_vu.py [--jours 45] <fichier de liens | lien> [<lien> ...]

Cherche dans : sources/*.txt (hors balayage-*.txt, listes pas encore examinées), synthese/donnees.json, synthese/bilan.json, data/depots.json,
synthese/complement-*.md, synthese/contre-expertise-*.md, synthese/synthese-globale-*.md,
tests-pratiques/PLAN.md et recherche/*/research.md.
Écrit un JSON sur la sortie standard. Statut par lien :
  - "connu"    : l'URL ou le couple propriétaire/dépôt figure dans la veille ;
  - "indice"   : seul un nom (dépôt, propriétaire, domaine) apparaît, à confirmer en lisant les lignes citées ;
  - "nouveau"  : aucune trace.
Ne fait aucun appel réseau et ne modifie rien.
"""

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

RACINE = Path(__file__).resolve().parent.parent
MOTIF_URL = re.compile(r"https?://[^\s<>\"')\]]+")
# Noms trop courants pour valoir un indice à eux seuls.
BANALS = {"skills", "skill", "agent", "agents", "plugin", "plugins", "claude", "docs", "design", "tools", "github", "awesome"}


def lire(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8", errors="replace") if chemin.is_file() else ""


def canon(url: str) -> str:
    """URL comparable : sans schéma, sans www, sans ancre, sans requête, sans .git ni / final, en minuscules."""
    u = urlparse(url.strip().rstrip(".,;"))
    chemin = re.sub(r"\.git$", "", u.path.rstrip("/"))
    return f"{u.netloc.lower().removeprefix('www.')}{chemin}".lower()


def serre(texte: str) -> str:
    return re.sub(r"[^a-z0-9]", "", texte.lower())


def termes(url: str) -> tuple[list[str], list[str]]:
    """Renvoie (termes sûrs, termes d'indice) à chercher dans les textes de la veille."""
    c = canon(url)
    hote, _, chemin = c.partition("/")
    morceaux = [m for m in chemin.split("/") if m]
    surs, indices = [c], []
    if hote in ("github.com", "gist.github.com") and len(morceaux) >= 2:
        proprietaire, nom = morceaux[0], morceaux[1]
        surs.append(f"{proprietaire}/{nom}")
        indices += [nom, proprietaire]
    elif hote == "arxiv.org" and morceaux:
        surs.append(re.sub(r"v\d+$", "", morceaux[-1]))  # identifiant sans version
    elif hote == "huggingface.co" and len(morceaux) >= 2:
        surs.append("/".join(morceaux[-2:]))
        indices.append(morceaux[-1])
    else:
        domaine = hote.split(".")
        indices.append(domaine[-2] if len(domaine) >= 2 else hote)
        if morceaux:
            indices.append(morceaux[-1])
    for arxiv_id in re.findall(r"\b\d{4}\.\d{5}\b", c):
        surs.append(arxiv_id)
    indices = [i for i in dict.fromkeys(indices) if len(i) >= 4 and i not in BANALS]
    return list(dict.fromkeys(surs)), indices


def lignes_citant(texte: str, terme: str, limite: int = 3) -> list[dict]:
    motif = re.compile(rf"(?<![\w-]){re.escape(terme)}(?![\w-])", re.IGNORECASE)
    trouvees = []
    for numero, ligne in enumerate(texte.splitlines(), 1):
        if motif.search(ligne):
            trouvees.append({"ligne": numero, "extrait": ligne.strip()[:220]})
            if len(trouvees) == limite:
                break
    return trouvees


def charger_json(chemin: Path) -> dict:
    try:
        return json.loads(lire(chemin) or "{}")
    except json.JSONDecodeError:
        return {}


def info_fraicheur(entree: dict, date_defaut: str | None, seuil_jours: int, aujourd_hui: date) -> dict:
    verifie_le = entree.get("verifie_le") or date_defaut
    age_jours = None
    a_rafraichir = False
    if verifie_le:
        try:
            age_jours = (aujourd_hui - date.fromisoformat(verifie_le)).days
            a_rafraichir = age_jours > seuil_jours
        except ValueError:
            pass
    info: dict = {
        "verifie_le": verifie_le,
        "age_jours": age_jours,
        "a_rafraichir": a_rafraichir,
    }
    if "axes" in entree:
        info["axes"] = entree["axes"]
    if "conformite" in entree:
        info["conformite"] = entree["conformite"]
    if entree.get("alerte"):
        info["alerte"] = entree["alerte"]
    return info


def examiner(url: str, corpus: dict, seuil_jours: int, aujourd_hui: date) -> dict:
    surs, indices = termes(url)
    c = canon(url)
    traces: list[dict] = []
    ids_bilan: set[str] = set()
    a_rafraichir = False
    alertes: list[str] = []

    for vague, liens in corpus["sources"].items():
        if c in liens:
            traces.append({"force": "sûr", "ou": f"sources/{vague}", "quoi": "lien présent dans la liste"})

    surs_set = set(surs)
    for outil in corpus["donnees"].get("outils", []):
        if outil.get("url"):
            o_surs, _ = termes(outil["url"])
            if surs_set & set(o_surs):
                ids_bilan.add(outil["id"])
                traces.append(
                    {
                        "force": "sûr",
                        "ou": "synthese/donnees.json",
                        "quoi": f"outil « {outil['id']} », verdict initial {outil.get('verdict')}",
                    }
                )

    for depot in corpus["depots"].get("depots", []):
        if any(depot.get(k, "").lower() in surs for k in ("depot", "demande")):
            date_collecte = depot.get("collecte_le") or corpus["depots"].get("collecte_le")
            traces.append(
                {
                    "force": "sûr",
                    "ou": "data/depots.json",
                    "quoi": f"collecté le {date_collecte}, dernier push {depot.get('dernier_push')}",
                }
            )

    outils_bilan = corpus["bilan"].get("outils", {})
    date_bilan = corpus["bilan"].get("date")
    for cle in outils_bilan:
        if serre(cle) in {serre(t) for t in surs[1:]}:
            ids_bilan.add(cle)
        elif cle not in ids_bilan and serre(cle) in {serre(t) for t in indices}:
            entree = outils_bilan[cle]
            fraicheur = info_fraicheur(entree, date_bilan, seuil_jours, aujourd_hui)
            traces.append(
                {
                    "force": "indice",
                    "ou": "synthese/bilan.json",
                    "quoi": f"clé « {cle} » proche du nom",
                    "bilan": entree,
                    **fraicheur,
                }
            )
    for cle in sorted(ids_bilan):
        if cle in outils_bilan:
            entree = outils_bilan[cle]
            fraicheur = info_fraicheur(entree, date_bilan, seuil_jours, aujourd_hui)
            if fraicheur["a_rafraichir"]:
                a_rafraichir = True
            if entree.get("alerte"):
                alertes.append(entree["alerte"])
            traces.append(
                {
                    "force": "sûr",
                    "ou": "synthese/bilan.json",
                    "quoi": f"outil « {cle} »",
                    "bilan": entree,
                    **fraicheur,
                }
            )

    for nom, texte in corpus["textes"].items():
        for force, liste in (("sûr", surs), ("indice", indices)):
            for terme in liste:
                lignes = lignes_citant(texte, terme)
                if lignes:
                    traces.append({"force": force, "ou": nom, "quoi": f"cite « {terme} »", "lignes": lignes})
                    break
            else:
                continue
            break

    if any(t["force"] == "sûr" for t in traces):
        statut = "connu"
    elif traces:
        statut = "indice"
    else:
        statut = "nouveau"
    resultat: dict = {"lien": url, "statut": statut, "a_rafraichir": a_rafraichir, "traces": traces}
    if alertes:
        resultat["alertes"] = alertes
    return resultat


def charger_corpus(exclues: set[Path] | None = None, racine: Path | None = None) -> dict:
    """Charge le corpus de la veille ; les fichiers de `exclues` (chemins résolus) ne comptent pas comme traces.

    Les listes `sources/balayage-*.txt` (produites par balayer_couverture.py, pas encore examinées) n'en sont jamais."""
    racine = racine or RACINE
    exclues = set(exclues or set()) | {f.resolve() for f in (racine / "sources").glob("balayage-*.txt")}
    fichiers_textes = [
        *sorted((racine / "synthese").glob("complement-*.md")),
        *sorted((racine / "synthese").glob("contre-expertise-*.md")),
        *sorted((racine / "synthese").glob("synthese-globale-*.md")),
        racine / "tests-pratiques" / "PLAN.md",
        *sorted((racine / "recherche").glob("*/research.md")),
    ]
    return {
        "sources": {
            f.name: {canon(u) for u in MOTIF_URL.findall(lire(f))}
            for f in sorted((racine / "sources").glob("*.txt"))
            if f.resolve() not in exclues
        },
        "donnees": charger_json(racine / "synthese" / "donnees.json"),
        "bilan": charger_json(racine / "synthese" / "bilan.json"),
        "depots": charger_json(racine / "data" / "depots.json"),
        "textes": {
            str(f.relative_to(racine)).replace("\\", "/"): lire(f)
            for f in fichiers_textes
            if f.is_file()
        },
    }


def main() -> None:
    reconfigurer = getattr(sys.stdout, "reconfigure", None)
    if reconfigurer:
        reconfigurer(encoding="utf-8")

    analyseur = argparse.ArgumentParser(description="Vérifie quels liens ont déjà été examinés par la veille et leur fraîcheur.")
    analyseur.add_argument("--jours", type=int, default=45, help="Seuil de fraîcheur en jours avant de signaler a_rafraichir (défaut : 45).")
    analyseur.add_argument("entrees", nargs="+", help="Fichier(s) de liens ou URL(s) directe(s).")
    args = analyseur.parse_args()

    liens: list[str] = []
    for argument in args.entrees:
        chemin = Path(argument)
        brut = argument if MOTIF_URL.match(argument) else lire(chemin)
        if not brut:
            sys.exit(f"Ni un lien ni un fichier lisible : {argument}")
        liens += [u.rstrip(".,;") for u in MOTIF_URL.findall(brut)]

    exclues = {Path(a).resolve() for a in args.entrees if Path(a).is_file()}
    corpus = charger_corpus(exclues)

    aujourd_hui = date.today()
    vus, resultats, doublons = set(), [], []
    for lien in liens:
        if canon(lien) in vus:
            doublons.append(lien)
            continue
        vus.add(canon(lien))
        resultats.append(examiner(lien, corpus, args.jours, aujourd_hui))

    compte = {
        **{s: sum(r["statut"] == s for r in resultats) for s in ("connu", "indice", "nouveau")},
        "a_rafraichir": sum(1 for r in resultats if r["a_rafraichir"]),
        "avec_alerte": sum(1 for r in resultats if r.get("alertes")),
    }
    json.dump({"seuil_fraicheur_jours": args.jours, "compte": compte, "doublons_dans_la_liste": doublons, "liens": resultats}, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
