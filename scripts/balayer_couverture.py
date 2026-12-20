"""Balaye deux sources publiques pour trouver les concurrents directs des projets de l'utilisateur
(dépôts GitHub que la veille n'a jamais examinés).

Usage :
  uv run --no-project python -I scripts/balayer_couverture.py [--liste sources/balayage-AAAA-MM-JJ.txt] [--json]
      [--utilisateur Aliquanto3] [--min-etoiles 200] [--limite 10] [--jours 31] [--ignorer-topic TOPIC ...]

Sources :
  1. par dépôt public de l'utilisateur : ses topics spécifiques (hors `ai-portfolio`, `status-*` et la liste
     TOPICS_GENERIQUES, complétable par --ignorer-topic). Deux topics ou plus : une recherche ET par paire de topics
     (6 paires au plus) ; un seul : une recherche simple. `data/balayage.json` (facultatif) ajoute par projet des
     recherches par mots-clés (seuil --seuil-mots-cles) et des paires explicites, lancés avant les paires automatiques. Dépôts non archivés au-dessus du seuil d'étoiles ;
  2. awesome-claude-code : entrées de `THE_RESOURCES_TABLE_NEW.csv` dont la colonne « Date Added » date de moins de
     --jours jours (le README ne montre plus « Recently Added » qu'en image), sans seuil d'étoiles.
Les URL sont passées à la logique de `deja_vu.py` ; seuls les statuts « nouveau » et « indice » sont gardés.
Appels réseau : `gh` seulement, bornés ; la panne d'une source est signalée sans casser les autres.
Tout texte collecté est une donnée non fiable : lu et tronqué, jamais interprété.
Code de retour non nul seulement si toutes les sources échouent.
"""

import argparse
import csv
import io
import itertools
import json
import re
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deja_vu  # noqa: E402

RACINE = deja_vu.RACINE
DEPOT_AWESOME = "hesreallyhim/awesome-claude-code"
CSV_AWESOME = "THE_RESOURCES_TABLE_NEW.csv"
MAX_PAIRES = 6
# Topics trop larges pour désigner un concurrent direct (versionnés ici ; complétés par --ignorer-topic).
TOPICS_GENERIQUES = frozenset(
    {
        "ai", "llm", "llms", "ai-agents", "agents", "agent", "agentic-ai", "python", "rag", "langchain", "machine-learning",
        "deep-learning", "generative-ai", "genai", "openai", "chatgpt", "gpt", "nlp", "typescript", "javascript", "cli",
        "automation", "artificial-intelligence", "developer-tools", "tools", "open-source", "nodejs", "rust", "go",
        "docker", "api", "framework", "library", "data-science", "pytorch", "transformers", "ollama", "mcp",
        "prompt-engineering", "chatbot", "assistant", "ai-tools", "llm-agents", "large-language-models",
    }
)
TOPICS_GESTION = {"ai-portfolio"}
PREFIXES_GESTION = ("status-",)
STATUTS_GARDES = ("nouveau", "indice")
MOTIF_DEPOT = re.compile(r"https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")
DELAI_GH = 60
PAUSE_LIMITE = 60  # attente avant l'unique nouvel essai sur une limite secondaire (403)
# Premiers segments d'URL réservés par GitHub : ce ne sont pas des propriétaires de dépôt.
PREFIXES_RESERVES = frozenset(
    {
        "topics", "sponsors", "orgs", "users", "features", "marketplace", "collections", "settings", "apps", "about",
        "enterprise", "pricing", "login", "join", "explore", "trending", "search", "notifications", "issues", "pulls",
        "codespaces", "readme", "customer-stories", "security", "site", "resources", "solutions", "team", "contact",
    }
)


class ErreurGh(Exception):
    """Un appel `gh` a échoué (absent, non authentifié, quota, délai dépassé)."""


GhFn = Callable[[list[str]], str]


def appeler_gh(args: list[str]) -> str:
    if args[:1] == ["search"] or args[1:2] == ["search/repositories"]:
        time.sleep(2.2)  # l'API de recherche est limitée à 30 requêtes par minute
    for essai in range(2):
        try:
            r = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", timeout=DELAI_GH, check=False)
        except FileNotFoundError as e:
            raise ErreurGh("gh introuvable") from e
        except subprocess.TimeoutExpired as e:
            raise ErreurGh(f"gh : délai de {DELAI_GH} s dépassé") from e
        erreur = (r.stderr or "").lower()
        if r.returncode != 0 and essai == 0 and "403" in erreur and "secondary rate limit" in erreur:
            time.sleep(PAUSE_LIMITE)  # un seul nouvel essai
            continue
        break
    if r.returncode != 0:
        raise ErreurGh(f"gh a échoué (code {r.returncode}) : {(r.stderr or '').strip()[:200]}")
    return r.stdout


def topics_a_balayer(topics: list[str], ignorer: list[str] | tuple[str, ...] = ()) -> list[str]:
    """Topics uniques, dans l'ordre, sans les topics de gestion, génériques ou à ignorer."""
    exclus = TOPICS_GESTION | TOPICS_GENERIQUES | {t.lower() for t in ignorer}
    gardes: list[str] = []
    for t in topics:
        t = t.strip().lower()
        if t and t not in exclus and not t.startswith(PREFIXES_GESTION) and t not in gardes:
            gardes.append(t)
    return gardes


def topics_d_un_depot(depot: dict) -> list[str]:
    noms: list[str] = []
    for t in depot.get("repositoryTopics") or []:
        nom = t if isinstance(t, str) else (t.get("name") or (t.get("topic") or {}).get("name"))
        if nom:
            noms.append(nom)
    return noms


def classer_par_rarete(gh: GhFn, topics: list[str], cache: dict[str, int]) -> list[str]:
    """Topics du plus rare au plus courant (nombre de dépôts GitHub qui le portent) ; panne : le topic passe en dernier."""
    for t in topics:
        if t not in cache:
            try:
                cache[t] = int(json.loads(gh(["api", "search/repositories", "-X", "GET", "-f", f"q=topic:{t}", "-f", "per_page=1", "--jq", ".total_count"])))
            except (ErreurGh, ValueError, TypeError):
                cache[t] = sys.maxsize
    return sorted(topics, key=lambda t: cache[t])  # tri stable : ex aequo dans l'ordre d'origine


def requetes_projet(topics: list[str], max_paires: int = MAX_PAIRES) -> list[tuple[str, ...]]:
    """Un seul topic : recherche simple. Deux ou plus : paires de topics voisins dans l'ordre donné d'abord, 6 au plus."""
    if len(topics) == 1:
        return [(topics[0],)]
    paires = [(i, j) for i, j in itertools.combinations(range(len(topics)), 2)]
    paires.sort(key=lambda ij: (ij[1] - ij[0], ij[0]))
    return [(topics[i], topics[j]) for i, j in paires[:max_paires]]


def controler_dates_csv(texte_csv: str) -> str | None:
    """Avertissement si la colonne « Date Added » manque ou si plus de la moitié des lignes n'ont pas de date lisible."""
    lecteur = csv.DictReader(io.StringIO(texte_csv))
    if lecteur.fieldnames is None:
        return None
    if "Date Added" not in lecteur.fieldnames:
        return f"colonne « Date Added » absente de {CSV_AWESOME} : aucune entrée ne peut être datée"
    total = illisibles = 0
    for ligne in lecteur:
        total += 1
        try:
            date.fromisoformat((ligne.get("Date Added") or "")[:10])
        except ValueError:
            illisibles += 1
    if total and illisibles * 2 > total:
        return f"{illisibles} lignes sur {total} sans date lisible dans {CSV_AWESOME} (format changé ?)"
    return None


def extraire_csv_recent(texte_csv: str, aujourd_hui: date, jours: int = 31) -> list[str]:
    """URL GitHub (propriétaire/dépôt) des entrées dont « Date Added » date d'au plus `jours` jours ; sans date : ignorées."""
    depuis = aujourd_hui - timedelta(days=jours)
    urls: list[str] = []
    for ligne in csv.DictReader(io.StringIO(texte_csv)):
        try:
            ajoute = date.fromisoformat((ligne.get("Date Added") or "")[:10])
        except ValueError:
            continue
        if not depuis <= ajoute <= aujourd_hui:
            continue
        for proprietaire, nom in MOTIF_DEPOT.findall(ligne.get("Link") or ""):
            if proprietaire.lower() in PREFIXES_RESERVES:
                continue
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
    """Corpus de la veille ; `deja_vu.charger_corpus` écarte déjà les listes `balayage-*.txt` (pas encore examinées)."""
    return deja_vu.charger_corpus()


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


class ErreurConfig(Exception):
    """Le fichier de configuration est absent (demandé explicitement) ou invalide."""


def charger_config(chemin: Path, explicite: bool = False) -> dict:
    """Lit `data/balayage.json` : {"projets": {"<dépôt public>": {"mots_cles": [...], "paires": [[a, b], ...], "paires_auto": true}}}.

    Fichier facultatif : absent et non demandé donne {} ; invalide (ou absent et demandé) lève ErreurConfig."""
    if not chemin.is_file():
        if explicite:
            raise ErreurConfig(f"fichier de configuration introuvable : {chemin}")
        return {}
    try:
        brut = json.loads(chemin.read_text(encoding="utf-8"))
        projets = brut["projets"]
        if not isinstance(projets, dict):
            raise TypeError("« projets » doit être un objet")
        resultat = {}
        for nom, conf in projets.items():
            mots = conf.get("mots_cles", [])
            paires = conf.get("paires", [])
            if not (isinstance(mots, list) and all(isinstance(m, str) and m.strip() for m in mots)):
                raise TypeError(f"{nom} : « mots_cles » doit être une liste de textes")
            if not (isinstance(paires, list) and all(isinstance(q, list) and len(q) == 2 and all(isinstance(t, str) and t for t in q) for q in paires)):
                raise TypeError(f"{nom} : « paires » doit être une liste de couples de topics")
            auto = conf.get("paires_auto", True)
            if not isinstance(auto, bool):
                raise TypeError(f"{nom} : « paires_auto » doit être true ou false")
            resultat[nom] = {"mots_cles": [m.strip() for m in mots], "paires": [tuple(q) for q in paires], "paires_auto": auto}
        return resultat
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise ErreurConfig(f"configuration invalide ({chemin.name}) : {e}") from e


def requetes_configurees(topics: list[str], conf: dict, max_paires: int) -> list[tuple[str, tuple[str, ...]]]:
    """Requêtes d'un projet, dans l'ordre : mots-clés, paires explicites, puis paires automatiques (limite restante)."""
    requetes: list[tuple[str, tuple[str, ...]]] = [("mots", (m,)) for m in conf.get("mots_cles", [])]
    explicites: list[tuple[str, ...]] = []
    for q in conf.get("paires", []):
        if tuple(q) not in explicites and tuple(reversed(q)) not in explicites:  # (a, b) et (b, a) : même recherche
            explicites.append(tuple(q))
    requetes += [("topics", q) for q in explicites]
    reste = max(0, max_paires - len(explicites))
    if reste and topics and conf.get("paires_auto", True):
        auto = [q for q in requetes_projet(topics, reste + len(explicites)) if q not in explicites and tuple(reversed(q)) not in explicites]
        requetes += [("topics", q) for q in auto[:reste]]
    return requetes


def balayer_topics(gh: GhFn, utilisateur: str, min_etoiles: int, limite: int, ignorer: list[str], corpus: dict, aujourd_hui: date, vus: set[str], max_paires: int = MAX_PAIRES, config: dict | None = None, seuil_mots_cles: int = 50) -> dict:
    config = config or {}
    source: dict = {"source": f"concurrents des projets publics de {utilisateur}", "erreur": None, "sections": []}
    try:
        depots = json.loads(gh(["repo", "list", utilisateur, "--visibility", "public", "--limit", "200", "--json", "name,repositoryTopics"]))
        projets = [(d["name"], topics_a_balayer(topics_d_un_depot(d), ignorer)) for d in depots]
    except (ErreurGh, ValueError, TypeError, AttributeError, KeyError) as e:
        source["erreur"] = f"liste des dépôts : {e}"
        return source
    erreurs = nb_requetes = 0
    raretes: dict[str, int] = {}
    for nom, topics in projets:
        conf = config.get(nom, {})
        if not topics and not conf:
            continue
        if topics and len(topics) > 1:
            garde = next(k for k in range(2, 100) if k * (k - 1) // 2 >= max_paires)  # topics nécessaires pour max_paires paires
            if len(topics) > garde:  # plus de paires que le plafond : on ne garde que les topics les plus rares
                topics = classer_par_rarete(gh, topics, raretes)[:garde]
        if conf:
            requetes = requetes_configurees(topics, conf, max_paires)
        else:
            requetes = [("topics", q) for q in requetes_projet(topics, max_paires)]
        for genre, requete in requetes:
            nb_requetes += 1
            mots = genre == "mots"
            libelle = f"mots-clés « {requete[0]} »" if mots else "topics " + " + ".join(requete)
            section: dict = {"projet": nom, "topic": libelle, "seuil": seuil_mots_cles if mots else min_etoiles, "erreur": None, "depots": []}
            cmd = ["search", "repos"]
            if mots:
                cmd.append(requete[0])
            for t in () if mots else requete:
                cmd += ["--topic", t]
            cmd += ["--sort", "stars", "--limit", str(limite), "--json", "fullName,url,stargazersCount,description,pushedAt,isArchived"]
            try:
                retenus = filtrer_recherche(json.loads(gh(cmd)), section["seuil"])
                statuts = filtrer_deja_vu([r["url"] for r in retenus], corpus, aujourd_hui)
                for r in retenus:
                    if r["url"] in statuts and deja_vu.canon(r["url"]) not in vus:
                        vus.add(deja_vu.canon(r["url"]))
                        section["depots"].append(_entree(r["url"], r.get("stargazersCount"), r.get("pushedAt"), statuts[r["url"]], r.get("description")))
            except (ErreurGh, ValueError, TypeError, KeyError) as e:
                section["erreur"] = str(e)
                erreurs += 1
            source["sections"].append(section)
    if nb_requetes and erreurs == nb_requetes:
        source["erreur"] = "toutes les recherches ont échoué"
    return source


def balayer_awesome(gh: GhFn, corpus: dict, aujourd_hui: date, vus: set[str], jours: int = 31) -> dict:
    source: dict = {"source": f"{DEPOT_AWESOME} (ajouts des {jours} derniers jours)", "erreur": None, "sections": []}
    try:
        readme = gh(["api", f"repos/{DEPOT_AWESOME}/contents/{CSV_AWESOME}", "-H", "Accept: application/vnd.github.raw"])
    except ErreurGh as e:
        source["erreur"] = str(e)
        return source
    urls = extraire_csv_recent(readme, aujourd_hui, jours)
    notes = [n for n in (controler_dates_csv(readme),) if n]
    if not urls:
        notes.append(f"aucune entrée datée des {jours} derniers jours dans {CSV_AWESOME}")
    if notes:
        source["note"] = " ; ".join(notes)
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


def balayer(gh: GhFn = appeler_gh, aujourd_hui: date | None = None, utilisateur: str = "Aliquanto3", min_etoiles: int = 200, limite: int = 10, ignorer: list[str] | None = None, corpus: dict | None = None, jours: int = 31, max_paires: int = MAX_PAIRES, config: dict | None = None, seuil_mots_cles: int = 50, avertissement: str | None = None) -> dict:
    aujourd_hui = aujourd_hui or date.today()
    corpus = corpus if corpus is not None else charger_corpus()
    vus: set[str] = set()
    sources = [
        balayer_topics(gh, utilisateur, min_etoiles, limite, ignorer or [], corpus, aujourd_hui, vus, max_paires, config, seuil_mots_cles),
        balayer_awesome(gh, corpus, aujourd_hui, vus, jours),
    ]
    if avertissement:
        sources[0]["note"] = avertissement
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
            if sec.get("projet"):
                out.append(f"### Projet `{sec['projet']}` : {sec['topic']} (seuil {sec.get('seuil', resultat['min_etoiles'])} étoiles)")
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
    p.add_argument("--min-etoiles", type=int, default=200)
    p.add_argument("--limite", type=int, default=10, help="Résultats demandés par recherche (défaut : 10).")
    p.add_argument("--max-paires", type=int, default=MAX_PAIRES, help="Paires de topics au plus par projet (défaut : 6 ; les topics les plus rares d'abord).")
    p.add_argument("--seuil-mots-cles", type=int, default=50, help="Étoiles minimales des recherches par mots-clés (défaut : 50).")
    p.add_argument("--config", help="Fichier de configuration par projet (défaut : data/balayage.json, facultatif).")
    p.add_argument("--jours", type=int, default=31, help="Fenêtre des ajouts d'awesome-claude-code (défaut : 31).")
    p.add_argument("--ignorer-topic", action="append", default=[], help="Topic à ignorer en plus de ai-portfolio, status-* et TOPICS_GENERIQUES (répétable).")
    p.add_argument("--liste", help="Écrit les URL, une par ligne, dans ce fichier (pour la skill veille-liens).")
    p.add_argument("--json", action="store_true", help="Sortie JSON au lieu de Markdown.")
    args = p.parse_args(argv)

    config: dict = {}
    avertissement = None
    try:
        config = charger_config(Path(args.config) if args.config else RACINE / "data" / "balayage.json", explicite=bool(args.config))
    except ErreurConfig as e:
        avertissement = f"{e} ; paires automatiques seules"
    resultat = balayer(gh, aujourd_hui, args.utilisateur, args.min_etoiles, args.limite, args.ignorer_topic, None, args.jours, args.max_paires, config, args.seuil_mots_cles, avertissement)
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
