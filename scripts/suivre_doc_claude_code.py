"""Suit la doc et le changelog de Claude Code pour repérer les verdicts devenus caducs.

Le contenu téléchargé est une donnée non fiable : il est seulement parsé.
Le script ne modifie jamais synthese/bilan.json ; le rapport est une liste courte à relire.
Usage :
  uv run --no-project python -I scripts/suivre_doc_claude_code.py [--depuis 2.1.250]
      [--enregistrer] [--detail] [--json] [--hors-ligne llms.txt CHANGELOG.md]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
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
AXES_POSITIFS = {"Adopter/Intégrer", "Intégrer", "Déjà en place"}
AXES = ("perso_projets", "clients_gc", "collegues")
TRONQUE = 200
MAX_PAGES_COMPACT = 20
TAILLE_MAX = 20_000_000  # octets lus au plus par source

RE_PAGE = re.compile(r"^\s*[-*]\s*\[(?P<titre>[^\]]+)\]\((?P<url>[^)\s]+)\)\s*(?::\s*(?P<desc>.*))?$")
RE_TITRE = re.compile(r"^(?P<niv>#{1,6})\s")
RE_VERSION = re.compile(r"^##\s+\[?v?(?P<v>\d+\.\d+(?:\.\d+)*)\]?(?=\s|$)")
RE_PUCE = re.compile(r"^\s*[-*]\s+\S")
# Puce d'ajout, éventuellement préfixée (« [VSCode] Added », « Windows: Added ») : seules
# celles-ci (et les pages ajoutées) peuvent rendre un verdict caduc ; corrections et
# changements de fonctions existantes ne sont pas recoupés.
PREFIXE = r"^(?:\[[^\]]{1,40}\]\s*|[\w .'-]{1,40}:\s*)?"
RE_AJOUT = re.compile(PREFIXE + r"(?:Added|New|Introduced)\b", re.IGNORECASE)

EPILOG = ("Codes de sortie : 0 si au moins une source a été lue et reconnue (l'autre panne est "
          "signalée en tête du rapport, son état n'est pas écrasé) ; 1 si les deux sources sont "
          "en panne ou méconnaissables.")


def telecharger(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "veille-agents-code"})
    with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 (URL fixe https)
        data = r.read(TAILLE_MAX + 1)
    if len(data) > TAILLE_MAX:
        raise ValueError(f"réponse de plus de {TAILLE_MAX} octets")
    return data.decode("utf-8", errors="replace")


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
    """Retourne [{version, puces}] dans l'ordre du fichier.

    Un titre de niveau 1 ou 2 qui n'est pas une version clôt la version en cours : ses puces
    ne sont rattachées à aucune version. Les sous-titres (###) restent dans la version.
    """
    entrees, cour = [], None
    for ligne in texte.splitlines():
        m = RE_VERSION.match(ligne)
        t = RE_TITRE.match(ligne)
        if m:
            cour = {"version": m["v"], "puces": []}
            entrees.append(cour)
        elif t and len(t["niv"]) <= 2:
            cour = None
        elif cour is not None and RE_PUCE.match(ligne):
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


def motif_mot(mot: str) -> re.Pattern:
    """Mot ou expression entière, insensible à la casse (« /usage » ne prend pas « /usage-credits »)."""
    return re.compile(r"(?<![\w-])" + re.escape(mot) + r"(?![\w-])", re.IGNORECASE)


def charger_themes(chemin: Path = RECOUPEMENTS) -> dict[str, dict]:
    """{thème: {nouveautes: [motifs], outils: {ids}, mots_outils: [motifs]}}."""
    brut = json.loads(chemin.read_text(encoding="utf-8"))
    return {th: {"nouveautes": [motif_mot(m) for m in d.get("nouveautes", [])],
                 "outils": set(d.get("outils", [])),
                 "mots_outils": [motif_mot(m) for m in d.get("mots_outils", [])]}
            for th, d in brut.items() if not th.startswith("_")}


def outils_positifs(bilan: dict) -> list[dict]:
    res = []
    for oid, o in bilan.get("outils", {}).items():
        axes = o.get("axes") or {}
        if o.get("decision") in DECISIONS_POSITIVES or any(axes.get(a) in AXES_POSITIFS for a in AXES):
            res.append({"id": oid, "decision": o.get("decision", ""), "note": o.get("note", ""),
                        "axes": {a: axes.get(a, "") for a in AXES}})
    return res


def est_ajout(texte: str) -> bool:
    return bool(RE_AJOUT.match(texte))


def recouper(nouveautes: list[dict], bilan: dict, themes: dict) -> list[dict]:
    """nouveautes : [{origine, texte}] déjà filtrées ; retourne les paires (outil positif, nouveauté, thème).

    Une nouveauté compte si elle nomme une fonction précise du thème (mot entier) ; un outil
    positif compte si son id est listé dans le thème ou si son id ou sa note nomme un de ses
    « mots_outils ».
    """
    positifs = outils_positifs(bilan)
    par_theme = {th: [o for o in positifs if o["id"] in d["outils"]
                      or any(p.search(f"{o['id']} {o['note']}") for p in d["mots_outils"])]
                 for th, d in themes.items()}
    res, vus = [], set()
    for nv in nouveautes:
        for th, d in themes.items():
            if not par_theme[th] or not any(p.search(nv["texte"]) for p in d["nouveautes"]):
                continue
            for o in par_theme[th]:
                cle = (o["id"], nv["texte"], th)
                if cle not in vus:
                    vus.add(cle)
                    res.append({"outil": o["id"], "verdict": o["decision"], "axes": o["axes"],
                                "nouveaute": nv["texte"], "origine": nv["origine"], "theme": th})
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
    fd, tmp = tempfile.mkstemp(dir=chemin.parent, prefix=f".{chemin.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(etat, ensure_ascii=False, indent=2) + "\n")
        os.replace(tmp, chemin)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def ids_inconnus(bilan: dict, themes: dict) -> list[str]:
    """Ids de recoupements.json absents du bilan : ignorés, mais signalés (faute de frappe ?)."""
    connus = bilan.get("outils", {})
    return sorted({i for d in themes.values() for i in d["outils"] if i not in connus})


def analyser(llms: str | None, changelog: str | None, erreurs: dict, etat: dict, depuis: str | None,
             bilan: dict, themes: dict) -> dict:
    erreurs = dict(erreurs)
    ref = depuis or etat.get("derniere_version")
    res = {"erreurs": erreurs, "reference": ref, "pages_ajoutees": [], "pages_retirees": [],
           "versions": [], "a_reexaminer": [], "pages": None, "derniere_version": None,
           "ids_inconnus": ids_inconnus(bilan, themes)}
    nouveautes = []
    if llms is not None:
        pages = parser_llms(llms)
        if not pages:
            erreurs["llms.txt"] = "aucune page reconnue (format changé ?) : état des pages conservé"
        else:
            res["pages"] = pages
            if etat.get("pages"):
                res["pages_ajoutees"], res["pages_retirees"] = comparer_pages(etat["pages"], pages)
            for p in res["pages_ajoutees"]:
                nouveautes.append({"origine": f"page {p['titre']}",
                                   "texte": f"{p['titre']} {p.get('description', '')}".strip()})
    if changelog is not None:
        entrees = parser_changelog(changelog)
        if not entrees:
            erreurs["changelog"] = "aucune version reconnue (format changé ?) : dernière version conservée"
        else:
            res["derniere_version"] = max((e["version"] for e in entrees), key=cle_version)
            res["versions"] = versions_recentes(entrees, ref)
            for e in res["versions"]:
                for p in filter(est_ajout, e["puces"]):
                    nouveautes.append({"origine": f"changelog {e['version']}", "texte": p})
    res["a_reexaminer"] = recouper(nouveautes, bilan, themes)
    return res


def _axes_txt(x: dict) -> str:
    ax = x.get("axes") or {}
    return f"{x['verdict']} · {' / '.join(ax.get(a) or '—' for a in AXES)}"


def rapport_md(r: dict, detail: bool = False, entete: str | None = None) -> str:
    L = ["# Suivi de la doc et du changelog Claude Code", ""]
    if entete:
        L += [entete, ""]
    for src, msg in r["erreurs"].items():
        L.append(f"- ERREUR source {src} : {court(str(msg))}")
    if r.get("ids_inconnus"):
        L.append("- Avertissement : ids de recoupements.json absents du bilan, ignorés : "
                 + ", ".join(r["ids_inconnus"]))
    if r["erreurs"] or r.get("ids_inconnus"):
        L.append("")
    for titre, cle, fmt in (("Pages ajoutées", "pages_ajoutees", lambda p: f"- [{court(p['titre'])}]({p['url']})"),
                            ("Pages retirées", "pages_retirees", lambda p: f"- {court(p['titre'])} ({p['url']})")):
        pages = r[cle]
        vues = pages if detail else pages[:MAX_PAGES_COMPACT]
        L += [f"## {titre}", ""]
        L += [fmt(p) for p in vues] or ["- aucune"]
        if len(pages) > len(vues):
            L.append(f"- + {len(pages) - len(vues)} autres (`--detail`)")
        L.append("")
    L += [f"## Nouvelles versions (après {r['reference'] or 'point de départ inconnu : utiliser --depuis'})", ""]
    recoupees = {(x["origine"], x["nouveaute"]) for x in r["a_reexaminer"]}
    vs = r["versions"]
    if not vs:
        L.append("- aucune")
    else:
        nb = sum(len(e["puces"]) for e in vs)
        nb_ajouts = sum(est_ajout(p) for e in vs for p in e["puces"])
        par_v = [(e, sum((f"changelog {e['version']}", p) in recoupees for p in e["puces"])) for e in vs]
        L.append(f"- {len(vs)} versions ({vs[-1]['version']} à {vs[0]['version']}), {nb} puces dont "
                 f"{nb_ajouts} ajouts (seuls recoupés), {sum(k for _, k in par_v)} puces recoupées.")
        if not detail:
            L.append("- Puces par version (recoupées) : "
                     + ", ".join(f"{e['version']} : {len(e['puces'])} ({k})" for e, k in par_v)
                     + ". Liste intégrale avec `--detail`.")
    if detail:
        for e in vs:
            L += ["", f"### {e['version']} ({len(e['puces'])} puces)"]
            L += [f"- {court(p)}" for p in e["puces"]] or ["- (sans puce)"]
    L += ["", "## Verdicts à réexaminer", "",
          "Liste à relire par un humain ; `bilan.json` n'est jamais modifié. "
          "Verdict : décision · perso / clients / collègues.", ""]
    if r["a_reexaminer"]:
        groupes: dict[tuple[str, str, str], list[dict]] = {}
        for x in r["a_reexaminer"]:
            groupes.setdefault((x["origine"], x["nouveaute"], x["theme"]), []).append(x)
        L += ["| Origine | Nouveauté native | Thème | Outils positifs concernés (verdict) |", "|---|---|---|---|"]
        for (origine, nouveaute, theme), xs in groupes.items():
            outils = " ; ".join(f"{x['outil']} ({_axes_txt(x)})" for x in xs)
            L.append(f"| {court(origine)} | {court(nouveaute)} | {theme} | {court(outils)} |")
    else:
        L.append("- aucun")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None, telecharge=telecharger) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=EPILOG)
    ap.add_argument("--depuis", help="version de départ forcée (premier passage)")
    ap.add_argument("--enregistrer", action="store_true", help="met à jour etat.json")
    ap.add_argument("--detail", action="store_true", help="liste intégrale des puces et des pages")
    ap.add_argument("--json", action="store_true", help="sortie JSON")
    ap.add_argument("--hors-ligne", nargs=2, metavar=("LLMS", "CHANGELOG"), help="fichiers locaux")
    ap.add_argument("--etat", type=Path, default=ETAT)
    ap.add_argument("--bilan", type=Path, default=BILAN)
    ap.add_argument("--recoupements", type=Path, default=RECOUPEMENTS)
    args = sys.argv[1:] if argv is None else argv
    a = ap.parse_args(args)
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
        sources = ", ".join(a.hors_ligne) if a.hors_ligne else f"{URL_LLMS}, {URL_CHANGELOG}"
        cmd = " ".join(["uv run --no-project python -I scripts/suivre_doc_claude_code.py", *args])
        entete = f"Suivi du {date.today().isoformat()} · commande : `{cmd}` · sources : {sources}"
        print(rapport_md(r, a.detail, entete), end="")
    ok = len(r["erreurs"]) < 2
    if a.enregistrer and ok:
        nouvel = dict(etat)
        nouvel["date"] = date.today().isoformat()
        if r["pages"] is not None:
            nouvel["pages"] = [{"titre": p["titre"], "url": p["url"]} for p in r["pages"]]
        if r["derniere_version"]:
            nouvel["derniere_version"] = r["derniere_version"]
        nouvel.setdefault("pages", [])
        nouvel.setdefault("derniere_version", None)
        ecrire_etat({k: nouvel[k] for k in ("date", "derniere_version", "pages")}, a.etat)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
