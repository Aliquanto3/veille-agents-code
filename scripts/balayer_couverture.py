"""Balaye deux sources publiques pour trouver les dépôts GitHub que la veille n'a jamais examinés.

Usage :
  uv run --no-project python -I scripts/balayer_couverture.py [--liste sources/balayage-AAAA-MM-JJ.txt] [--json]
      [--utilisateur Aliquanto3] [--min-etoiles 500] [--limite 30] [--ignorer-topic TOPIC ...]

Sources :
  1. les topics des dépôts publics de l'utilisateur (hors `ai-portfolio` et `status-*`), recherchés sur GitHub
     (dépôts non archivés au-dessus du seuil d'étoiles) ;
  2. la section « Recently Added » du README d'awesome-claude-code (sans seuil d'étoiles).
Les URL sont passées à la logique de `deja_vu.py` ; seuls les statuts « nouveau » et « indice » sont gardés.
Appels réseau : `gh` seulement, bornés ; la panne d'une source est signalée sans casser les autres.
Tout texte collecté est une donnée non fiable : lu et tronqué, jamais interprété.
Code de retour non nul seulement si toutes les sources échouent.
"""

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deja_vu  # noqa: E402

RACINE = deja_vu.RACINE
DEPOT_AWESOME = "hesreallyhim/awesome-claude-code"
TOPICS_GESTION = {"ai-portfolio"}
PREFIXES_GESTION = ("status-",)
STATUTS_GARDES = ("nouveau", "indice")
MOTIF_DEPOT = re.compile(r"https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")
MOTIF_TITRE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
DELAI_GH = 60


class ErreurGh(Exception):
    """Un appel `gh` a échoué (absent, non authentifié, quota, délai dépassé)."""


GhFn = Callable[[list[str]], str]


def appeler_gh(args: list[str]) -> str:
    try:
        r = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", timeout=DELAI_GH, check=False)
    except FileNotFoundError as e:
        raise ErreurGh("gh introuvable") from e
    except subprocess.TimeoutExpired as e:
        raise ErreurGh(f"gh : délai de {DELAI_GH} s dépassé") from e
    if r.returncode != 0:
        raise ErreurGh(f"gh a échoué (code {r.returncode}) : {(r.stderr or '').strip()[:200]}")
    return r.stdout


def topics_a_balayer(topics: list[str], ignorer: list[str] | tuple[str, ...] = ()) -> list[str]:
    """Topics uniques, dans l'ordre, sans les topics de gestion ni ceux à ignorer."""
    exclus = TOPICS_GESTION | {t.lower() for t in ignorer}
    gardes: list[str] = []
    for t in topics:
        t = t.strip().lower()
        if t and t not in exclus and not t.startswith(PREFIXES_GESTION) and t not in gardes:
            gardes.append(t)
    return gardes


def topics_des_depots(depots: list[dict]) -> list[str]:
    noms: list[str] = []
    for d in depots:
        for t in d.get("repositoryTopics") or []:
            nom = t if isinstance(t, str) else (t.get("name") or (t.get("topic") or {}).get("name"))
            if nom:
                noms.append(nom)
    return noms


def extraire_recently_added(readme: str) -> list[str]:
    """URL de dépôts GitHub de la section « Recently Added » (jusqu'au titre de même niveau ou supérieur)."""
    niveau = None
    urls: list[str] = []
    for ligne in readme.splitlines():
        titre = MOTIF_TITRE.match(ligne)
        if niveau is None:
            if titre and "recently added" in titre.group(2).lower():
                niveau = len(titre.group(1))
            continue
        if titre and len(titre.group(1)) <= niveau:
            break
        for proprietaire, nom in MOTIF_DEPOT.findall(ligne):
            nom = re.sub(r"\.git$", "", nom).rstrip(".")
            url = f"https://github.com/{proprietaire}/{nom}"
            if url not in urls:
                urls.append(url)
    return urls


def filtrer_recherche(resultats: list[dict], min_etoiles: int) -> list[dict]:
    return [r for r in resultats if not r.get("isArchived") and (r.get("stargazersCount") or 0) >= min_etoiles]


def filtrer_deja_vu(urls: list[str], corpus: dict, aujourd_hui: date, jours: int = 45) -> dict[str, str]:
    """Statut deja_vu des URL restées « nouveau » ou « indice » (les connues sont absentes du résultat)."""
    gardes: dict[str, str] = {}
    for url in urls:
        statut = deja_vu.examiner(url, corpus, jours, aujourd_hui)["statut"]
        if statut in STATUTS_GARDES:
            gardes[url] = statut
    return gardes


def charger_corpus() -> dict:
    """Corpus de la veille, sans les listes `balayage-*.txt` (produites par ce script, pas encore examinées)."""
    exclues = {f.resolve() for f in (RACINE / "sources").glob("balayage-*.txt")}
    return deja_vu.charger_corpus(exclues)


def tronquer(texte: str | None, n: int = 120) -> str:
    t = " ".join((texte or "").split())
    return t if len(t) <= n else t[: n - 1] + "…"


def _entree(url: str, etoiles, pousse: str | None, statut: str, description: str | None) -> dict:
    return {
        "url": url,
        "etoiles": etoiles,
        "dernier_push": (pousse or "")[:10] or None,
        "statut": statut,
        "description": tronquer(description),
    }


def balayer_topics(gh: GhFn, utilisateur: str, min_etoiles: int, limite: int, ignorer: list[str], corpus: dict, aujourd_hui: date, vus: set[str]) -> dict:
    source: dict = {"source": f"topics de {utilisateur}", "erreur": None, "sections": []}
    try:
        depots = json.loads(gh(["repo", "list", utilisateur, "--visibility", "public", "--limit", "200", "--json", "name,repositoryTopics"]))
        topics = topics_a_balayer(topics_des_depots(depots), ignorer)
    except (ErreurGh, ValueError, TypeError, AttributeError) as e:
        source["erreur"] = f"liste des dépôts : {e}"
        return source
    erreurs = 0
    for topic in topics:
        section: dict = {"topic": topic, "erreur": None, "depots": []}
        try:
            trouves = json.loads(
                gh(["search", "repos", "--topic", topic, "--sort", "stars", "--limit", str(limite), "--json", "fullName,url,stargazersCount,description,pushedAt,isArchived"])
            )
            retenus = filtrer_recherche(trouves, min_etoiles)
            statuts = filtrer_deja_vu([r["url"] for r in retenus], corpus, aujourd_hui)
            for r in retenus:
                if r["url"] in statuts and deja_vu.canon(r["url"]) not in vus:
                    vus.add(deja_vu.canon(r["url"]))
                    section["depots"].append(_entree(r["url"], r.get("stargazersCount"), r.get("pushedAt"), statuts[r["url"]], r.get("description")))
        except (ErreurGh, ValueError, TypeError, KeyError) as e:
            section["erreur"] = str(e)
            erreurs += 1
        source["sections"].append(section)
    if topics and erreurs == len(topics):
        source["erreur"] = "toutes les recherches par topic ont échoué"
    return source


def balayer_awesome(gh: GhFn, corpus: dict, aujourd_hui: date, vus: set[str]) -> dict:
    source: dict = {"source": f"{DEPOT_AWESOME} (Recently Added)", "erreur": None, "sections": []}
    try:
        readme = gh(["api", f"repos/{DEPOT_AWESOME}/readme", "-H", "Accept: application/vnd.github.raw"])
    except ErreurGh as e:
        source["erreur"] = str(e)
        return source
    urls = extraire_recently_added(readme)
    if not urls:
        source["note"] = "aucun lien GitHub dans la section (absente, ou rendue en image)"
    statuts = filtrer_deja_vu(urls, corpus, aujourd_hui)
    depots = []
    for url in urls:
        if url in statuts and deja_vu.canon(url) not in vus:
            vus.add(deja_vu.canon(url))
            depots.append(_entree(url, None, None, statuts[url], None))
    # Étoiles, date de push et description : un appel borné par dépôt retenu, panne tolérée.
    for d in depots:
        chemin = d["url"].removeprefix("https://github.com/")
        try:
            info = json.loads(gh(["api", f"repos/{chemin}"]))
            d["etoiles"] = info.get("stargazers_count")
            d["dernier_push"] = (info.get("pushed_at") or "")[:10] or None
            d["description"] = tronquer(info.get("description"))
        except (ErreurGh, ValueError, AttributeError):
            pass
    source["sections"].append({"topic": None, "erreur": None, "depots": depots})
    return source


def balayer(gh: GhFn = appeler_gh, aujourd_hui: date | None = None, utilisateur: str = "Aliquanto3", min_etoiles: int = 500, limite: int = 30, ignorer: list[str] | None = None, corpus: dict | None = None) -> dict:
    aujourd_hui = aujourd_hui or date.today()
    corpus = corpus if corpus is not None else charger_corpus()
    vus: set[str] = set()
    sources = [
        balayer_topics(gh, utilisateur, min_etoiles, limite, ignorer or [], corpus, aujourd_hui, vus),
        balayer_awesome(gh, corpus, aujourd_hui, vus),
    ]
    urls = [d["url"] for s in sources for sec in s["sections"] for d in sec["depots"]]
    return {"date": aujourd_hui.isoformat(), "min_etoiles": min_etoiles, "sources": sources, "urls": urls}


def _cellule(texte) -> str:
    return str(texte if texte is not None else "").replace("|", "\\|").replace("\n", " ")


def rapport_markdown(resultat: dict) -> str:
    out = [f"# Balayage de couverture du {resultat['date']}", ""]
    for s in resultat["sources"]:
        n = sum(len(sec["depots"]) for sec in s["sections"])
        out.append(f"## {s['source']} : {n} à examiner")
        out.append("")
        if s.get("note"):
            out += [f"Note : {_cellule(s['note'])}", ""]
        if s["erreur"]:
            out += [f"**Source en erreur** : {_cellule(s['erreur'])}", ""]
            continue
        for sec in s["sections"]:
            if sec["topic"]:
                out.append(f"### Topic `{sec['topic']}` (seuil {resultat['min_etoiles']} étoiles)")
                out.append("")
            if sec["erreur"]:
                out += [f"**Recherche en erreur** : {_cellule(sec['erreur'])}", ""]
                continue
            if not sec["depots"]:
                out += ["Rien de nouveau.", ""]
                continue
            out += ["| Dépôt | Étoiles | Dernier push | Statut | Description |", "|---|---|---|---|---|"]
            for d in sec["depots"]:
                out.append(f"| {_cellule(d['url'])} | {_cellule(d['etoiles'])} | {_cellule(d['dernier_push'])} | {d['statut']} | {_cellule(d['description'])} |")
            out.append("")
    return "\n".join(out)


def main(argv: list[str] | None = None, gh: GhFn = appeler_gh, aujourd_hui: date | None = None) -> int:
    reconfigurer = getattr(sys.stdout, "reconfigure", None)
    if reconfigurer:
        reconfigurer(encoding="utf-8")
    p = argparse.ArgumentParser(description="Trouve les dépôts GitHub jamais examinés par la veille (topics de l'utilisateur, awesome-claude-code).")
    p.add_argument("--utilisateur", default="Aliquanto3")
    p.add_argument("--min-etoiles", type=int, default=500)
    p.add_argument("--limite", type=int, default=30, help="Résultats demandés par topic (défaut : 30).")
    p.add_argument("--ignorer-topic", action="append", default=[], help="Topic à ignorer en plus de ai-portfolio et status-* (répétable).")
    p.add_argument("--liste", help="Écrit les URL, une par ligne, dans ce fichier (pour la skill veille-liens).")
    p.add_argument("--json", action="store_true", help="Sortie JSON au lieu de Markdown.")
    args = p.parse_args(argv)

    resultat = balayer(gh, aujourd_hui, args.utilisateur, args.min_etoiles, args.limite, args.ignorer_topic)
    if args.liste:
        chemin = Path(args.liste)
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text("".join(f"{u}\n" for u in resultat["urls"]), encoding="utf-8")
    if args.json:
        json.dump(resultat, sys.stdout, ensure_ascii=False, indent=1)
        print()
    else:
        print(rapport_markdown(resultat))
    return 1 if all(s["erreur"] for s in resultat["sources"]) else 0


if __name__ == "__main__":
    sys.exit(main())
