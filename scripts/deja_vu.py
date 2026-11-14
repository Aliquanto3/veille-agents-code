"""Dit, pour chaque lien d'une liste, s'il a déjà été examiné par la veille et où.

Usage :
  uv run --no-project python -I scripts/deja_vu.py <fichier de liens | lien> [<lien> ...]

Cherche dans : sources/*.txt, synthese/donnees.json, synthese/bilan.json, data/depots.json,
synthese/complement-*.md, tests-pratiques/PLAN.md et recherche/*/research.md.
Écrit un JSON sur la sortie standard. Statut par lien :
  - "connu"    : l'URL ou le couple propriétaire/dépôt figure dans la veille ;
  - "indice"   : seul un nom (dépôt, propriétaire, domaine) apparaît, à confirmer en lisant les lignes citées ;
  - "nouveau"  : aucune trace.
Ne fait aucun appel réseau et ne modifie rien.
"""

import json
import re
import sys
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


def examiner(url: str, corpus: dict) -> dict:
    surs, indices = termes(url)
    c = canon(url)
    traces: list[dict] = []
    ids_bilan: set[str] = set()

    for vague, liens in corpus["sources"].items():
        if c in liens:
            traces.append({"force": "sûr", "ou": f"sources/{vague}", "quoi": "lien présent dans la liste"})

    for outil in corpus["donnees"].get("outils", []):
        if outil.get("url") and canon(outil["url"]) == c:
            ids_bilan.add(outil["id"])
            traces.append({"force": "sûr", "ou": "synthese/donnees.json", "quoi": f"outil « {outil['id']} », verdict initial {outil.get('verdict')}"})

    for depot in corpus["depots"].get("depots", []):
        if any(depot.get(k, "").lower() in surs for k in ("depot", "demande")):
            traces.append({"force": "sûr", "ou": "data/depots.json", "quoi": f"collecté le {corpus['depots'].get('collecte_le')}, dernier push {depot.get('dernier_push')}"})

    outils_bilan = corpus["bilan"].get("outils", {})
    for cle in outils_bilan:
        if serre(cle) in {serre(t) for t in surs[1:]}:
            ids_bilan.add(cle)
        elif cle not in ids_bilan and serre(cle) in {serre(t) for t in indices}:
            traces.append({"force": "indice", "ou": "synthese/bilan.json", "quoi": f"clé « {cle} » proche du nom", "bilan": outils_bilan[cle]})
    for cle in sorted(ids_bilan):
        if cle in outils_bilan:
            traces.append({"force": "sûr", "ou": "synthese/bilan.json", "quoi": f"outil « {cle} »", "bilan": outils_bilan[cle]})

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
    return {"lien": url, "statut": statut, "traces": traces}


def main() -> None:
    reconfigurer = getattr(sys.stdout, "reconfigure", None)
    if reconfigurer:
        reconfigurer(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    liens: list[str] = []
    for argument in sys.argv[1:]:
        chemin = Path(argument)
        brut = argument if MOTIF_URL.match(argument) else lire(chemin)
        if not brut:
            sys.exit(f"Ni un lien ni un fichier lisible : {argument}")
        liens += [u.rstrip(".,;") for u in MOTIF_URL.findall(brut)]

    # La liste passée en argument ne compte pas comme trace d'elle-même.
    exclues = {Path(a).resolve() for a in sys.argv[1:] if Path(a).is_file()}
    corpus = {
        "sources": {
            f.name: {canon(u) for u in MOTIF_URL.findall(lire(f))}
            for f in sorted((RACINE / "sources").glob("*.txt"))
            if f.resolve() not in exclues
        },
        "donnees": charger_json(RACINE / "synthese" / "donnees.json"),
        "bilan": charger_json(RACINE / "synthese" / "bilan.json"),
        "depots": charger_json(RACINE / "data" / "depots.json"),
        "textes": {
            str(f.relative_to(RACINE)).replace("\\", "/"): lire(f)
            for f in [
                *sorted((RACINE / "synthese").glob("complement-*.md")),
                RACINE / "tests-pratiques" / "PLAN.md",
                *sorted((RACINE / "recherche").glob("*/research.md")),
            ]
            if f.is_file()
        },
    }

    vus, resultats, doublons = set(), [], []
    for lien in liens:
        if canon(lien) in vus:
            doublons.append(lien)
            continue
        vus.add(canon(lien))
        resultats.append(examiner(lien, corpus))
    compte = {s: sum(r["statut"] == s for r in resultats) for s in ("connu", "indice", "nouveau")}
    json.dump({"compte": compte, "doublons_dans_la_liste": doublons, "liens": resultats}, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
