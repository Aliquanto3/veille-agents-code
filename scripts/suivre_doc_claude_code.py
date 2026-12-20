"""Suit la doc et le changelog de Claude Code pour repérer les verdicts devenus caducs.

Le contenu téléchargé est une donnée non fiable : il est seulement parsé.
Le script ne modifie jamais synthese/bilan.json ; le rapport est une liste à relire.
Usage :
  uv run --no-project python -I scripts/suivre_doc_claude_code.py [--depuis 2.1.250]
      [--enregistrer] [--json] [--hors-ligne llms.txt CHANGELOG.md]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
URL_LLMS = "https://code.claude.com/docs/llms.txt"
URL_CHANGELOG = "https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md"
DOSSIER = RACINE / "data" / "claude-code-docs"
ETAT = DOSSIER / "etat.json"
RECOUPEMENTS = DOSSIER / "recoupements.json"
BILAN = RACINE / "synthese" / "bilan.json"
DECISIONS_POSITIVES = {"Intégrer", "Déjà en place"}
AXES_POSITIFS = {"Adopter/Intégrer", "Intégrer"}
TRONQUE = 200
MAX_PAR_GROUPE = 3

RE_PAGE = re.compile(r"^\s*[-*]\s*\[(?P<titre>[^\]]+)\]\((?P<url>[^)\s]+)\)\s*(?::\s*(?P<desc>.*))?$")
RE_VERSION = re.compile(r"^##\s+\[?v?(?P<v>\d+(?:\.\d+)*)\]?")


def telecharger(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "veille-agents-code"})
    with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 (URL fixe https)
        return r.read().decode("utf-8", errors="replace")


def cle_version(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.split("."))


def parser_llms(texte: str) -> list[dict]:
    pages, vus = [], set()
    for ligne in texte.splitlines():
        m = RE_PAGE.match(ligne)
        if m and m["url"] not in vus:
            vus.add(m["url"])
            pages.append({"titre": m["titre"].strip(), "url": m["url"], "description": (m["desc"] or "").strip()})
    return pages


def parser_changelog(texte: str) -> list[dict]:
    """Retourne [{version, puces}] dans l'ordre du fichier."""
    entrees, cour = [], None
    for ligne in texte.splitlines():
        m = RE_VERSION.match(ligne)
        if m:
            cour = {"version": m["v"], "puces": []}
            entrees.append(cour)
        elif cour is not None and re.match(r"^\s*[-*]\s+\S", ligne):
            cour["puces"].append(re.sub(r"^\s*[-*]\s+", "", ligne).strip())
    return entrees


def comparer_pages(anciennes: list[dict], nouvelles: list[dict]) -> tuple[list[dict], list[dict]]:
    a = {p["url"] for p in anciennes}
    n = {p["url"] for p in nouvelles}
    return ([p for p in nouvelles if p["url"] not in a], [p for p in anciennes if p["url"] not in n])


def versions_recentes(entrees: list[dict], depuis: str | None) -> list[dict]:
    if not depuis:
        return []
    seuil = cle_version(depuis)
    sel = [e for e in entrees if cle_version(e["version"]) > seuil]
    return sorted(sel, key=lambda e: cle_version(e["version"]), reverse=True)


def charger_themes(chemin: Path = RECOUPEMENTS) -> dict[str, list[str]]:
    return json.loads(chemin.read_text(encoding="utf-8"))


def outils_positifs(bilan: dict) -> list[dict]:
    res = []
    for oid, o in bilan.get("outils", {}).items():
        axes = [a for a in (o.get("axes") or {}).values() if isinstance(a, str)]
        if o.get("decision") in DECISIONS_POSITIVES or any(a in AXES_POSITIFS for a in axes):
            res.append({"id": oid, "decision": o.get("decision", ""), "note": o.get("note", "")})
    return res


def themes_du_texte(texte: str, themes: dict[str, list[str]]) -> list[str]:
    t = texte.lower()
    return [th for th, mots in themes.items() if any(m.lower() in t for m in mots)]


def recouper(nouveautes: list[dict], bilan: dict, themes: dict[str, list[str]]) -> list[dict]:
    """nouveautes : [{origine, texte}] ; retourne les paires (outil positif, nouveauté, thème)."""
    positifs = outils_positifs(bilan)
    res, vus = [], set()
    for nv in nouveautes:
        for th in themes_du_texte(nv["texte"], themes):
            mots = [m.lower() for m in themes[th]]
            for o in positifs:
                cible = f"{o['id']} {o['note']}".lower()
                if any(m in cible for m in mots) and (o["id"], nv["texte"], th) not in vus:
                    vus.add((o["id"], nv["texte"], th))
                    res.append({"outil": o["id"], "verdict": o["decision"], "nouveaute": nv["texte"],
                                "origine": nv["origine"], "theme": th})
    return res


def court(s: str) -> str:
    s = " ".join(s.split())
    if len(s) > TRONQUE:
        s = s[: TRONQUE - 1] + "…"
    return s.replace("|", "\\|")


def lire_etat(chemin: Path = ETAT) -> dict:
    if chemin.exists():
        return json.loads(chemin.read_text(encoding="utf-8"))
    return {"date": None, "derniere_version": None, "pages": []}


def ecrire_etat(etat: dict, chemin: Path = ETAT) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    tmp = chemin.with_suffix(chemin.suffix + ".tmp")
    tmp.write_text(json.dumps(etat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, chemin)


def analyser(llms: str | None, changelog: str | None, erreurs: dict, etat: dict, depuis: str | None,
             bilan: dict, themes: dict) -> dict:
    ref = depuis or etat.get("derniere_version")
    res = {"erreurs": erreurs, "reference": ref, "pages_ajoutees": [], "pages_retirees": [],
           "versions": [], "a_reexaminer": [], "pages": None, "derniere_version": None}
    nouveautes = []
    if llms is not None:
        pages = parser_llms(llms)
        res["pages"] = pages
        if etat.get("pages"):
            res["pages_ajoutees"], res["pages_retirees"] = comparer_pages(etat["pages"], pages)
        for p in res["pages_ajoutees"]:
            nouveautes.append({"origine": f"page {p['titre']}",
                               "texte": f"{p['titre']} {p.get('description', '')}".strip()})
    if changelog is not None:
        entrees = parser_changelog(changelog)
        if entrees:
            res["derniere_version"] = max((e["version"] for e in entrees), key=cle_version)
        res["versions"] = versions_recentes(entrees, ref)
        for e in res["versions"]:
            for p in e["puces"]:
                nouveautes.append({"origine": f"changelog {e['version']}", "texte": p})
    res["a_reexaminer"] = recouper(nouveautes, bilan, themes)
    return res


def rapport_md(r: dict) -> str:
    L = ["# Suivi de la doc et du changelog Claude Code", ""]
    for src, msg in r["erreurs"].items():
        L.append(f"- ERREUR source {src} : {court(str(msg))}")
    if r["erreurs"]:
        L.append("")
    L += ["## Pages ajoutées", ""]
    L += [f"- [{court(p['titre'])}]({p['url']})" for p in r["pages_ajoutees"]] or ["- aucune"]
    L += ["", "## Pages retirées", ""]
    L += [f"- {court(p['titre'])} ({p['url']})" for p in r["pages_retirees"]] or ["- aucune"]
    L += ["", f"## Nouvelles versions (après {r['reference'] or 'point de départ inconnu : utiliser --depuis'})", ""]
    if not r["versions"]:
        L.append("- aucune")
    for e in r["versions"]:
        L.append(f"### {e['version']}")
        L += [f"- {court(p)}" for p in e["puces"]] or ["- (sans puce)"]
    L += ["", "## Verdicts à réexaminer", "",
          "Liste à relire par un humain ; `bilan.json` n'est jamais modifié.", ""]
    if r["a_reexaminer"]:
        groupes: dict[tuple[str, str, str], list[dict]] = {}
        for x in r["a_reexaminer"]:
            groupes.setdefault((x["outil"], x["verdict"], x["theme"]), []).append(x)
        L += ["| Outil | Verdict actuel | Nouveauté native | Thème |", "|---|---|---|---|"]
        for (outil, verdict, theme), xs in groupes.items():
            vus = [f"{court(x['nouveaute'])} ({x['origine']})" for x in xs[:MAX_PAR_GROUPE]]
            if len(xs) > MAX_PAR_GROUPE:
                vus.append(f"+ {len(xs) - MAX_PAR_GROUPE} autres")
            L.append(f"| {outil} | {verdict} | {' ; '.join(vus)} | {theme} |")
    else:
        L.append("- aucun")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None, telecharge=telecharger) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--depuis", help="version de départ forcée (premier passage)")
    ap.add_argument("--enregistrer", action="store_true", help="met à jour etat.json")
    ap.add_argument("--json", action="store_true", help="sortie JSON")
    ap.add_argument("--hors-ligne", nargs=2, metavar=("LLMS", "CHANGELOG"), help="fichiers locaux")
    ap.add_argument("--etat", type=Path, default=ETAT)
    ap.add_argument("--bilan", type=Path, default=BILAN)
    ap.add_argument("--recoupements", type=Path, default=RECOUPEMENTS)
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    erreurs, textes = {}, {}
    for nom, url, loc in (("llms.txt", URL_LLMS, 0), ("changelog", URL_CHANGELOG, 1)):
        try:
            if a.hors_ligne:
                textes[nom] = Path(a.hors_ligne[loc]).read_text(encoding="utf-8")
            else:
                textes[nom] = telecharge(url)
        except Exception as e:  # noqa: BLE001 : toute panne de source est signalée
            erreurs[nom] = f"{type(e).__name__}: {e}"
            textes[nom] = None
    etat = lire_etat(a.etat)
    bilan = json.loads(a.bilan.read_text(encoding="utf-8"))
    r = analyser(textes["llms.txt"], textes["changelog"], erreurs, etat, a.depuis, bilan,
                 charger_themes(a.recoupements))
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(rapport_md(r), end="")
    if a.enregistrer and len(erreurs) < 2:
        nouvel = dict(etat)
        nouvel["date"] = date.today().isoformat()
        if r["pages"] is not None:
            nouvel["pages"] = [{"titre": p["titre"], "url": p["url"]} for p in r["pages"]]
        if r["derniere_version"]:
            nouvel["derniere_version"] = r["derniere_version"]
        nouvel.setdefault("pages", [])
        nouvel.setdefault("derniere_version", None)
        ecrire_etat({k: nouvel[k] for k in ("date", "derniere_version", "pages")}, a.etat)
    return 1 if len(erreurs) == 2 else 0


if __name__ == "__main__":
    sys.exit(main())
