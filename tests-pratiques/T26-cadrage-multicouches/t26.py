"""T26 : cadrage BMAD contre fiche courte sur des stories multi-couches, chaîne agent-cost-kit constante.

Sous-commandes (`uv run --no-project python -I t26.py ...`) :
  selection                 fige l'ordre des stories dans stories26.json (gratuit)
  reference N               valide les tests cachés jusqu'à avoir N stories utilisables (gratuit)
  plan N                    montre ce que `lot N` lancerait, sans rien lancer (gratuit)
  lot N --plafond USD       PAYANT : joue et juge les N premières stories utilisables
  cout | analyse            coût cumulé ; décision selon protocole.md (gratuit)
  arbitrage                 écrit arbitrage.md, la liste à trancher par Anaël (gratuit)

Reprise : une étape dont le résultat existe n'est pas refaite. Toute erreur de session (quota compris) arrête le lot.
Dossiers jetables hors du dépôt : `_hors-depot/t26` à côté des dépôts, ou T26_TRAVAIL. T26_CLAUDE remplace la CLI (essai à blanc).
"""

import argparse
import ast
import concurrent.futures as cf
import hashlib
import json
import math
import os
import random
import re
import statistics
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "banc-rejeu"))
import banc  # noqa: E402

GITHUB = Path(os.environ.get("T26_DEPOTS") or ICI.parents[2])
TRAVAIL = Path(os.environ.get("T26_TRAVAIL") or GITHUB / "_hors-depot" / "t26")
DONNEES = Path(os.environ.get("T26_DONNEES") or ICI / "donnees")
STORIES = ICI / "stories26.json"
REFERENCES = ICI / "references.json"
CLAUDE = os.environ.get("T26_CLAUDE", "")
OPUS, SONNET, HAIKU, FABLE = "claude-opus-5-6", "claude-sonnet-5-6", "claude-haiku-5-5", "claude-fable-5-2"
GRAINE = 26
QUOTAS = {  # nombre maximal de stories par dépôt (réserve comprise)
    "devsecops-dojo": 13, "librarian-bench": 13, "service-public-slm-fine-tuning": 13,
    "usine-migration-jira-demo": 9, "eval-dojo": 4,
}  # fmt: skip
SOURCE = re.compile(r"\.(py|js|ts|tsx|html|css)$")
HORS_SOURCE = re.compile(r"(^|/)(tests?|e2e|evals|docs|bancs|static/vendor)(/|$)|_bmad")
RESERVE_USD = 18.0  # coût d'une story : le plafond n'est vérifié qu'avant d'en commencer une
VERROU_TESTS = threading.Lock()
ARRET = threading.Event()
LECTURE = ["Read", "Glob", "Grep"]
EXECUTION = [*LECTURE, "Bash(uv run:*)", "Bash(git diff:*)", "Bash(git log:*)", "Bash(git show:*)", "Bash(git status:*)", "Bash(git grep:*)", "Bash(ls:*)", "Bash(grep:*)"]
ECRITURE = [*EXECUTION, "Edit", "Write", "Bash(git add:*)", "Bash(git commit:*)", "Bash(git rev-parse:*)", "Bash(git merge-base:*)", "Bash(git rev-list:*)", "Bash(cat:*)", "Bash(sed -n:*)", "Bash(head:*)", "Bash(tail:*)", "Bash(find:*)", "Bash(wc:*)"]
INTERDITS = ["Read(**/.env)", "Bash(git push:*)", "Bash(git remote:*)", "Bash(git fetch:*)", "Bash(git pull:*)", "Bash(gh:*)", "Bash(curl:*)", "Bash(wget:*)", "WebFetch", "WebSearch", "Agent", "Workflow"]
CLAUDE_MD = """# Consignes du dépôt

- Python par `uv run --no-sync ...` ; tests ciblés : `uv run --no-sync pytest -q <chemins>`. Ne change pas l'environnement (`uv sync`, `uv add`).
- Aucun réseau ni LLM réel dans les tests. Ne lis jamais `.env`.
- Une seule story : ce qui dépasse son périmètre n'est pas implémenté.
- Avant de finir, lis `REVIEW.md`.
"""


class ArretBanc(RuntimeError):
    """Erreur qui doit arrêter tout le lot (quota, session en échec)."""


# ---------------------------------------------------------------- fichiers et git
def lire(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def ecrire(p: Path, contenu) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(contenu if isinstance(contenu, str) else json.dumps(contenu, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    os.replace(tmp, p)


def git(dossier: Path, *args: str, binaire: bool = False, verifier: bool = True):
    r = subprocess.run(["git", "-C", str(dossier), *banc.GIT_ID, *args], capture_output=True)
    if verifier and r.returncode:
        raise RuntimeError(f"git {' '.join(args[:3])} : {r.stderr.decode('utf-8', 'replace')[-300:]}")
    return r.stdout if binaire else r.stdout.decode("utf-8", "replace")


def nom_libre(label: str) -> re.Pattern:
    """Fichiers BMAD de la story (`5-9-…`, `spec-5.9-…`) : retirés de la base, ils contiendraient le cadrage d'origine."""
    a, b = label.split(".", 1)
    return re.compile(rf"(^|[^0-9]){re.escape(a)}[-_.]{re.escape(b)}([^0-9]|$)")


# ---------------------------------------------------------------- sélection
def etiquette(sujet: str) -> str | None:
    if re.match(r"(fix|chore|docs)\b", sujet, re.I) or re.search(r"Merge branch 'main'|bonus|\blot\b", sujet):
        return None
    m = re.search(r"story[/ ](\d+)[.-](\d+)\b", sujet, re.I)
    if m:
        return f"{m[1]}.{m[2]}"
    tout = set(re.findall(r"(?<![\d.v])(\d{1,2}\.\d{1,2})(?![\d.])", sujet))
    return tout.pop() if len(tout) == 1 else None


def entree_epics(depot: Path, base: str, label: str) -> str | None:
    for f in git(depot, "ls-tree", "-r", "--name-only", base).splitlines():
        if "planning-artifacts" in f and re.search(r"epics.*\.md$|stories.*\.md$", f.lower()):
            texte = git(depot, "show", f"{base}:{f}").replace("\r\n", "\n")
            m = re.search(rf"(?m)^#{{2,5}}\s+(?:Story\s+)?{re.escape(label)}\b.*$", texte)
            if m:
                fin = re.search(r"(?m)^#{1,5}\s", texte[m.end():])
                e = texte[m.start(): m.end() + (fin.start() if fin else len(texte))].strip()
                if len(e) > 300:
                    return e
    return None


def candidats(depot_nom: str) -> list[dict]:
    depot, out, vus = GITHUB / depot_nom, [], set()
    tete = git(depot, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").strip()
    journal = git(depot, "log", "--first-parent", tete, "--since=2026-09-15", "--format=@@%H|%P|%cs|%s", "-m", "--name-status", "--no-renames")
    for bloc in journal.split("@@")[1:]:
        entete, *lignes = bloc.splitlines()
        sha, parents, date, sujet = entete.split("|", 3)
        etat = [li.split("\t") for li in lignes if li.count("\t") == 1]
        src = [f for _, f in etat if SOURCE.search(f) and not HORS_SOURCE.search(f)]
        tests = [f for s, f in etat if s != "D" and re.search(r"(^|/)tests?/.*test_[^/]*\.py$", f)]
        if not (4 <= len(src) <= 10 and len({str(Path(f).parent) for f in src}) >= 3 and tests):
            continue
        base = parents.split()[0]
        ajoutees = sum(int(li.split("\t")[0]) for li in git(depot, "diff", "--numstat", "--no-renames", base, sha, "--", *src).splitlines() if li[0].isdigit())
        label = etiquette(sujet)
        if not (120 <= ajoutees <= 900 and label) or label in vus:
            continue
        socle = [f for f in git(depot, "ls-tree", "-r", "--name-only", base).splitlines() if f.endswith(".py") and not HORS_SOURCE.search(f)]
        if len(socle) < 25 or not entree_epics(depot, base, label):  # projet existant, besoin écrit avant le code
            continue
        vus.add(label)
        out.append({
            "id": f"{depot_nom.split('-')[0][:4]}-{label.replace('.', '-')}", "depot": depot_nom, "label": label, "commit": sha, "base": base,
            "date": date, "sources": src, "lignes_source": ajoutees, "tests": tests,
            "appui": [[s, f] for s, f in etat if re.search(r"(^|/)tests?/", f) and f not in tests],
        })  # fmt: skip
    return out


def selection() -> None:
    alea, files = random.Random(GRAINE), {}
    for d, q in QUOTAS.items():
        c = sorted(candidats(d), key=lambda x: x["commit"])
        alea.shuffle(c)
        files[d] = c[:q]
        print(f"{d} : {len(c)} candidates, {len(files[d])} gardées")
    ordre = []
    while any(files.values()):  # dépôts alternés : le pilote couvre déjà tous les dépôts
        ordre += [f.pop(0) for f in files.values() if f]
    ecrire(STORIES, ordre)
    print(len(ordre), "stories, ordre figé dans", STORIES.name)


# ---------------------------------------------------------------- clone jetable
def effacer(chemin: Path) -> None:
    """Suppression avec quelques essais : Windows garde parfois un fichier verrouillé un instant."""
    for essai in range(6):
        try:
            return banc.effacer(chemin)
        except OSError:
            if essai == 5:
                raise
            time.sleep(5)


def preparer(s: dict, cible: Path, commit: str | None = None, review: str | None = None) -> str:
    """Contenu du dépôt au commit donné (base par défaut), sans historique ni trace du cadrage d'origine."""
    depot = GITHUB / s["depot"]
    effacer(cible)
    cible.mkdir(parents=True)
    archive = subprocess.Popen(["git", "-C", str(depot), "archive", commit or s["base"]], stdout=subprocess.PIPE)
    subprocess.run(["tar", "-x", "-C", str(cible)], stdin=archive.stdout, check=True)
    if archive.wait():
        raise RuntimeError("git archive a échoué")
    for d in (".claude", ".github"):
        effacer(cible / d)
    for nom in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "REVIEW.md"):
        (cible / nom).unlink(missing_ok=True)
    motif = nom_libre(s["label"])
    for f in (cible / "_bmad-output").rglob("*"):
        if f.is_file() and motif.search(f.name):
            f.unlink()
    ecrire(cible / "CLAUDE.md", CLAUDE_MD)
    if review:
        ecrire(cible / "REVIEW.md", review)
    git(cible, "init", "-q", "-b", "banc")
    git(cible, "config", "core.longpaths", "true")
    git(cible, "add", "-A")
    git(cible, "commit", "-qm", "etat initial")
    return git(cible, "rev-parse", "HEAD").strip()


def synchroniser(cible: Path) -> None:
    with VERROU_TESTS:
        code, _, err, expire = banc.lancer([banc.UV, "sync", "--frozen", "-q"], cible, 900, env=banc.env_enfant())
    if code or expire:
        raise RuntimeError("uv sync : " + err[-300:])


def poser_tests(s: dict, cible: Path) -> None:
    depot = GITHUB / s["depot"]
    for statut, f in [["M", t] for t in s["tests"]] + s["appui"]:
        if statut == "D":
            (cible / f).unlink(missing_ok=True)
            continue
        (cible / f).parent.mkdir(parents=True, exist_ok=True)
        (cible / f).write_bytes(git(depot, "show", f"{s['commit']}:{f}", binaire=True))


def tester(s: dict, cible: Path) -> dict[str, bool]:
    """Issue de chaque test caché (True = réussi). Un fichier qui n'est pas importable ne donne aucun test réussi."""
    rapport = cible / "_t26.xml"
    with VERROU_TESTS:
        banc.lancer([banc.UV, "run", "--no-sync", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider", f"--junitxml={rapport}", *s["tests"]], cible, 420, env=banc.env_enfant())
    if not rapport.exists():
        return {}
    issues = {}
    for c in ET.parse(rapport).iter("testcase"):
        if c.find("skipped") is None:
            issues[f"{c.get('classname')}::{c.get('name')}"] = c.find("failure") is None and c.find("error") is None
    rapport.unlink()
    return issues


def interface(s: dict, cible: Path) -> str:
    """Noms du dépôt importés par les tests cachés et absents de la base : imposés aux deux bras."""
    racines = {Path(f).parts[1] if Path(f).parts[0] == "src" else Path(f).parts[0] for f in s["sources"] if f.endswith(".py")}
    paires = set()
    for f in s["tests"]:
        for n in ast.walk(ast.parse((cible / f).read_text(encoding="utf-8"))):
            if isinstance(n, ast.ImportFrom) and n.module and not n.level and n.module.split(".")[0] in racines:
                paires |= {(n.module, a.name) for a in n.names}
    ecrire(cible / "_sonde.py", banc.SONDE)
    _, sortie, err, _ = banc.lancer([banc.UV, "run", "--no-sync", "python", "_sonde.py", json.dumps(sorted(paires))], cible, 180, env=banc.env_enfant())
    (cible / "_sonde.py").unlink()
    if not sortie.strip():
        raise RuntimeError("sonde d'interface : " + err[-300:])
    modules: dict[str, list[str]] = {}
    for module, nom, _ in json.loads(sortie.strip().splitlines()[-1]):
        modules.setdefault(module, []).append(nom)
    lignes = [f"- `{m}` : " + ", ".join(f"`{n}`" for n in sorted(ns)) for m, ns in sorted(modules.items())]
    return "## Interface imposée\n\n" + ("Ces noms doivent exister aux chemins indiqués :\n\n" + "\n".join(lignes) if lignes else "Aucun nom nouveau n'est imposé.") + "\n"


def reference(voulu: int) -> None:
    refs = lire(REFERENCES) if REFERENCES.exists() else {}
    for s in lire(STORIES):
        if sum(r["ok"] for r in refs.values()) >= voulu:
            break
        if s["id"] in refs:
            continue
        cible = TRAVAIL / "ref"
        try:
            preparer(s, cible, s["commit"])
            synchroniser(cible)
            apres = tester(s, cible)
            stable = tester(s, cible)
            preparer(s, cible)
            synchroniser(cible)
            poser_tests(s, cible)
            avant = tester(s, cible)
            nouveaux = sorted(t for t, ok in apres.items() if ok and stable.get(t) and not avant.get(t))
            acquis = sorted(t for t, ok in apres.items() if ok and stable.get(t) and avant.get(t))
            r = {"ok": len(nouveaux) >= 3 and all(apres.values()), "nouveaux": nouveaux, "acquis": acquis, "interface": interface(s, cible) if nouveaux else ""}
            r["motif"] = "" if r["ok"] else f"{len(nouveaux)} test(s) discriminant(s), {sum(not v for v in apres.values())} échec(s) au commit d'origine"
        except Exception as e:  # noqa: BLE001  une story inutilisable est écartée avec son motif, pas le lot
            r = {"ok": False, "nouveaux": [], "acquis": [], "interface": "", "motif": f"{type(e).__name__} : {str(e)[:200]}"}
        refs[s["id"]] = r
        ecrire(REFERENCES, refs)
        print(s["id"], "OK" if r["ok"] else "ÉCARTÉE", len(r["nouveaux"]), "discriminants,", len(r["acquis"]), "acquis", r["motif"], flush=True)
    effacer(TRAVAIL / "ref")
    print(sum(r["ok"] for r in refs.values()), "stories utilisables")


def utilisables(n: int) -> list[dict]:
    refs = lire(REFERENCES)
    ok = [s | refs[s["id"]] for s in lire(STORIES) if refs.get(s["id"], {}).get("ok")]
    if len(ok) < n:
        raise SystemExit(f"{len(ok)} stories utilisables seulement : lancer `reference {n}`.")
    return ok[:n]


# ---------------------------------------------------------------- sessions
def cout_total() -> float:
    return sum((lire(p).get("total_cost_usd") or 0) for p in (DONNEES / "sessions").glob("*/*.json")) if (DONNEES / "sessions").exists() else 0.0


def session(sid: str, etape: str, cwd: Path, modele: str, prompt: str, autorises: list[str], budget: float, consigne: str | None = None, avant=None, valider=None) -> dict:
    """Une session `claude -p`. Résultat gardé dans donnees/sessions/<story>/<etape>.json ; échec : fichier .echec-N.json, arrêt du lot."""
    f = DONNEES / "sessions" / sid / f"{etape}.json"
    if f.exists():
        return lire(f)
    if ARRET.is_set():
        raise ArretBanc("lot arrêté")
    if avant:
        avant()
    outils = ["Read", "Glob", "Grep"] + (["Bash"] if autorises is not LECTURE else []) + (["Edit", "Write"] if "Edit" in autorises else [])
    reglages = {"claudeMdExcludes": ["**/.claude/CLAUDE.md", str(GITHUB / "CLAUDE.md").replace("\\", "/")], "permissions": {"deny": INTERDITS}}
    cmd = [*(json.loads(CLAUDE) if CLAUDE else [banc.CLAUDE]), "-p", "--model", modele, "--effort", "medium", "--output-format", "json", "--permission-mode", "acceptEdits" if "Edit" in autorises else "default",
           "--tools", ",".join(outils), "--allowedTools", *autorises, "--setting-sources", "project,local", "--settings", json.dumps(reglages), "--max-budget-usd", str(budget)]  # fmt: skip
    if consigne:
        cmd += ["--append-system-prompt-file", str(ICI / "consignes" / f"{consigne}.md")]
    code, sortie, err, expire = banc.lancer(cmd, cwd, 120 * 60, env=banc.env_enfant(), entree=prompt)
    try:
        r = json.loads(sortie)
    except ValueError:
        r = {"is_error": True, "result": sortie[-500:]}
    r |= {"etape": etape, "modele_demande": modele, "code": code, "expire": expire, "stderr": err[-300:]}
    probleme = "" if not (code or expire or r.get("is_error")) and (r.get("result") or "").strip() else "session en échec"
    if not probleme and valider:
        try:
            valider(r["result"])
        except ValueError as e:
            probleme = str(e)
    if probleme:
        n = len(list(f.parent.glob(f"{etape}.echec-*.json"))) + 1
        ecrire(f.parent / f"{etape}.echec-{n}.json", r)
        ARRET.set()
        raise ArretBanc(f"{sid} {etape} : {probleme} : {(r.get('result') or err or 'sortie vide')[:200]}")
    ecrire(f, r)
    print(f"{sid} {etape} {r.get('total_cost_usd') or 0:.2f} $ · cumul {cout_total():.2f} $", flush=True)
    return r


def objet_json(texte: str, cle: str, champs: tuple[str, ...], nombre: int | None = None) -> list[dict]:
    """Liste `cle` de l'objet JSON rendu ; ValueError si elle est illisible ou incomplète (la session sera rejouée)."""
    m = re.search(r"\{.*\}", texte, re.S)
    liste = json.loads(m[0]).get(cle) if m else None  # JSONDecodeError est une ValueError
    if not isinstance(liste, list) or any(not isinstance(x, dict) or not all(c in x for c in champs) for x in liste):
        raise ValueError(f"réponse JSON incomplète ({cle})")
    if nombre is not None and [x["n"] for x in liste] != list(range(1, nombre + 1)):
        raise ValueError("verdicts incomplets")
    return liste


def sans_cloture(texte: str) -> str:
    m = re.match(r"\A```(?:markdown|md)?\n(.*)\n```\Z", texte.strip(), re.S)
    return (m[1] if m else texte).strip() + "\n"


def besoin(s: dict) -> str:
    return "# Besoin\n\n" + entree_epics(GITHUB / s["depot"], s["base"], s["label"]) + "\n\n" + s["interface"]


def prompt_cadrage(s: dict, bras: str) -> str:
    p = (ICI / "prompts" / f"cadrage-{bras}.md").read_text(encoding="utf-8")
    if bras == "A":
        noms = ("workflow.md", "step-01-clarify-and-route.md", "step-02-plan.md", "spec-template.md")
        p = p.replace("{{METHODE}}", "\n\n".join(f"<!-- {n} -->\n" + (ICI / "prompts" / "bmad-build" / n).read_text(encoding="utf-8") for n in noms))
    return p + "\n\n" + besoin(s)


# ---------------------------------------------------------------- un essai
def jouer(s: dict, bras: str, review: str) -> None:
    sid, cible = s["id"], TRAVAIL / f"{s['id']}-{bras}"
    final = DONNEES / "finals" / f"{sid}-{bras}.json"
    if final.exists():
        return
    spec = f"_bmad-output/implementation-artifacts/spec-{s['label'].replace('.', '-')}.md"
    etat = TRAVAIL / f"{sid}-{bras}.etat.json"
    if not (cible / ".git").exists() or not etat.exists():
        base = preparer(s, cible, review=review)
        synchroniser(cible)
        ecrire(etat, {"base": base})
    e = lire(etat)

    def revenir(cle: str):
        def f() -> None:
            git(cible, "reset", "-q", "--hard", e[cle])
            git(cible, "clean", "-fdq")
        return f

    cadrage = session(sid, f"{bras}-1-cadrage", cible, OPUS, prompt_cadrage(s, bras), LECTURE, 5, avant=revenir("base"))
    if "spec" not in e:
        revenir("base")()
        ecrire(cible / spec, sans_cloture(cadrage["result"]) + "\n---\n\n" + besoin(s))
        git(cible, "add", "-A")
        git(cible, "commit", "-qm", "spec de la story")
        e["spec"] = git(cible, "rev-parse", "HEAD").strip()
        ecrire(etat, e)
    session(sid, f"{bras}-2-dev", cible, SONNET, f"Implémente la story décrite dans {spec}. Dépôt de travail : {cible} (branche banc, déjà créée ; il tient lieu de worktree). Lance les tests ciblés, puis commite. Pas de remote : rien à pousser ni à fusionner.", ECRITURE, 8, "dev-story", revenir("spec"))
    if "dev" not in e:
        git(cible, "add", "-A")
        git(cible, "commit", "-qm", "reste du développement", verifier=False)
        e["dev"] = git(cible, "rev-parse", "HEAD").strip()
        ecrire(etat, e)
    avis = session(sid, f"{bras}-3-avis", cible, HAIKU, f"Relis en lecture seule le diff de la story {spec} : git diff {e['spec']}..HEAD. Rends ta liste de constats.", EXECUTION, 2, "second-avis", revenir("dev"))
    session(sid, f"{bras}-4-revue", cible, OPUS, f"Relis la story {spec} : git diff {e['spec']}..HEAD. Corrige les constats Important réels, commite sur la branche banc et consigne la revue dans la spec. Pas de remote : ni rebase, ni push, ni fusion ; CI de branche : absente. Une seule passe.\nListe du second avis (à vérifier, pas à croire) :\n{avis['result']}", ECRITURE, 8, "reviewer", revenir("dev"))
    git(cible, "add", "-A")
    git(cible, "commit", "-qm", "reste de la revue", verifier=False)
    patch = git(cible, "diff", "--binary", e["base"], "HEAD", "--", ".", ":(exclude)_bmad-output", ":(exclude)REVIEW.md", binaire=True)
    (DONNEES / "patches").mkdir(parents=True, exist_ok=True)
    (DONNEES / "patches" / f"{sid}-{bras}.diff").write_bytes(patch)
    poser_tests(s, cible)
    issues = tester(s, cible)
    ecrire(final, {
        "id": sid, "bras": bras, "depot": s["depot"], "patch_octets": len(patch),
        "nouveaux_ok": sum(issues.get(t, False) for t in s["nouveaux"]), "nouveaux": len(s["nouveaux"]),
        "regressions": [t for t in s["acquis"] if not issues.get(t, False)],
    })  # fmt: skip
    effacer(cible)
    etat.unlink()


def juger(s: dict, bras: str) -> None:
    """Jugement aveugle : clone neuf sans spec, sans REVIEW.md et sans revue, désigné par un code."""
    sid = s["id"]
    code = hashlib.sha256(f"{GRAINE}-{sid}-{bras}".encode()).hexdigest()[:6]
    sortie = DONNEES / "jugements" / f"{sid}-{bras}.json"
    if sortie.exists():
        return
    cible = TRAVAIL / f"juge-{code}"
    base = preparer(s, cible)
    patch = DONNEES / "patches" / f"{sid}-{bras}.diff"
    if patch.stat().st_size:
        git(cible, "apply", "--whitespace=nowarn", str(patch))
    git(cible, "add", "-A")
    git(cible, "commit", "-q", "--allow-empty", "-m", "changement")
    synchroniser(cible)

    def prompt(nom: str) -> str:
        return (ICI / "prompts" / f"{nom}.md").read_text(encoding="utf-8").replace("{{BASE}}", base) + "\n\n" + besoin(s)

    lire_constats = lambda r: objet_json(r, "constats", ("severite", "fichier", "titre", "scenario"))  # noqa: E731
    constats = lire_constats(session(sid, f"{bras}-5-juge", cible, FABLE, prompt("juge"), EXECUTION, 5, valider=lire_constats)["result"])
    graves = [c for c in constats if c["severite"] in ("high", "medium")]
    if graves:
        liste = "\n".join(f"{i}. [{c['severite']}] {c['fichier']} : {c['titre']} — {c['scenario']}" for i, c in enumerate(graves, 1))
        lire_verdicts = lambda r: objet_json(r, "verdicts", ("n", "verdict", "severite", "preuve"), len(graves))  # noqa: E731
        texte = session(sid, f"{bras}-6-confirmation", cible, OPUS, prompt("confirmer") + "\n\n# Défauts à vérifier\n\n" + liste, EXECUTION, 4, valider=lire_verdicts)["result"]
        for c, v in zip(graves, lire_verdicts(texte), strict=True):
            c["verdict"] = v
    ecrire(sortie, {"id": sid, "bras": bras, "code": code, "constats": constats})
    effacer(cible)


def tache(s: dict, plafond: float, paralleles: int) -> str:
    if ARRET.is_set():
        return f"{s['id']} : non lancée"
    if cout_total() + RESERVE_USD * paralleles > plafond:
        ARRET.set()
        return f"{s['id']} : plafond de {plafond:.0f} $ presque atteint, lot arrêté"
    try:
        f = DONNEES / "review_md" / f"{s['id']}.md"
        if not f.exists():
            cible = TRAVAIL / f"{s['id']}-review"
            preparer(s, cible)
            r = session(s["id"], "0-review-md", cible, OPUS, (ICI / "prompts" / "review-md.md").read_text(encoding="utf-8"), LECTURE, 3)
            ecrire(f, sans_cloture(r["result"]))
            effacer(cible)
        review = f.read_text(encoding="utf-8")
        bras = ["A", "B"]
        random.Random(f"{GRAINE}-{s['id']}").shuffle(bras)
        for b in bras:
            jouer(s, b, review)
        for b in bras:
            juger(s, b)
        return f"{s['id']} : terminée"
    except Exception as e:  # noqa: BLE001  toute erreur arrête le lot, rien n'est compté comme un résultat
        ARRET.set()
        return f"{s['id']} : ARRÊT {type(e).__name__} {str(e)[:300]}"


def lot(n: int, plafond: float, paralleles: int, depuis: int = 1) -> int:
    with cf.ThreadPoolExecutor(paralleles) as pool:
        for ligne in pool.map(lambda s: tache(s, plafond, paralleles), utilisables(n)[depuis - 1 :]):
            print(ligne, flush=True)
    print(f"cumul {cout_total():.2f} $")
    return 1 if ARRET.is_set() else 0


# ---------------------------------------------------------------- analyse
def arbitrages() -> dict:
    f = ICI / "arbitrage.json"
    return lire(f) if f.exists() else {}


def important(j: dict) -> tuple[bool, bool, int]:
    """(défaut Important confirmé, dont high, constats encore à trancher). `arbitrage.json` : {"<code>-<n>": "confirme"|"refute"}."""
    tranche, graves, reste = arbitrages(), [], 0
    for n, c in enumerate((c for c in j["constats"] if "verdict" in c), 1):
        v = tranche.get(f"{j['code']}-{n}", c["verdict"]["verdict"])
        if v == "discutable":
            reste += 1
        elif v == "confirme" and c["verdict"]["severite"] in ("high", "medium"):
            graves.append(c["verdict"]["severite"])
    return bool(graves), "high" in graves, reste


def borne_haute(b: int, c: int, n: int, z: float = 1.645) -> float:
    """Borne haute unilatérale à 95 % de l'écart apparié B − A (Agresti-Min)."""
    total, b2, c2 = n + 2, b + 0.5, c + 0.5
    return (b2 - c2) / total + z * math.sqrt(max(0.0, b2 + c2 - (b2 - c2) ** 2 / total)) / total


def cout_bras(sid: str, bras: str) -> float:
    """Coût de la chaîne (cadrage compris), sans REVIEW.md ni jugement."""
    return sum(lire(DONNEES / "sessions" / sid / f"{bras}-{e}.json").get("total_cost_usd") or 0 for e in ("1-cadrage", "2-dev", "3-avis", "4-revue"))


def decision(n: int, b: int, c: int, high_b: int, gain_bas: float) -> str:
    """Règle écrite avant les runs (protocole.md). b = défaut Important chez B seul, c = chez A seul."""
    if n < 12:
        return "Trop tôt : 12 stories au moins."
    if -borne_haute(c, b, n) > 0:
        return "Arrêt : la fiche laisse plus de défauts. Garder BMAD pour le multi-couches."
    if n < 30:
        return "Continuer jusqu'à 30 : ne jamais conclure à l'équivalence avant."
    if borne_haute(b, c, n) < 0.20 and high_b <= 1:
        return "Voie légère confirmée à 20 points près" + (", gain d'au moins 25 % démontré." if gain_bas >= 0.25 else ", gain de 25 % non démontré.")
    return "Non concluant à 30 : étendre jusqu'à 44 si le budget le permet." if n < 44 else "Non concluant : garder la voie légère avec suivi, sans annoncer d'équivalence."


def analyse(premieres: int = 0) -> None:
    """Toutes les paires jugées, ou seulement celles des N premières stories de l'ordre figé (lectures du protocole)."""
    retenues = {s["id"] for s in utilisables(premieres)} if premieres else None
    paires = []
    for f in sorted((DONNEES / "jugements").glob("*-A.json")):
        sid = f.name[: -len("-A.json")]
        if (retenues is None or sid in retenues) and (DONNEES / "jugements" / f"{sid}-B.json").exists():
            paires.append((sid, *(important(lire(DONNEES / "jugements" / f"{sid}-{x}.json")) for x in "AB")))
    n = len(paires)
    if not n:
        print("Aucune paire jugée.")
        return
    reste = sum(a[2] + b[2] for _, a, b in paires)
    b, c = sum(y[0] and not x[0] for _, x, y in paires), sum(x[0] and not y[0] for _, x, y in paires)
    logs = [math.log(cout_bras(s, "B") / cout_bras(s, "A")) for s, *_ in paires]
    alea = random.Random(GRAINE)
    tirages = sorted(statistics.fmean(alea.choices(logs, k=n)) for _ in range(5000))
    gain, gain_bas = 1 - math.exp(statistics.fmean(logs)), 1 - math.exp(tirages[4749])
    fin = {x: [lire(DONNEES / "finals" / f"{s}-{x}.json") for s, *_ in paires] for x in "AB"}
    print(f"{n} paires · défaut Important : A {sum(x[0] for _, x, _ in paires)}, B {sum(y[0] for *_, y in paires)} · B seul {b}, A seul {c}")
    print(f"écart B − A {100 * (b - c) / n:+.0f} points, borne haute {100 * borne_haute(b, c, n):+.0f}")
    print(f"gain de coût de B {100 * gain:.0f} %, borne basse {100 * gain_bas:.0f} %")
    for x in "AB":
        print(f"{x} : tests cachés {100 * statistics.fmean(r['nouveaux_ok'] / r['nouveaux'] for r in fin[x]):.0f} %, régressions {sum(len(r['regressions']) for r in fin[x])}")
    if reste:
        print(f"{reste} constat(s) à trancher (`arbitrage`) : décision suspendue.")
        return
    print("Décision :", decision(n, b, c, sum(y[1] and not x[1] for _, x, y in paires), gain_bas))


def arbitrage() -> None:
    """Constats discutables, plus 10 verdicts tirés au sort, sans indiquer le bras."""
    tout = []
    for f in sorted((DONNEES / "jugements").glob("*.json")):
        j = lire(f)
        tout += [(f"{j['code']}-{n}", c) for n, c in enumerate((c for c in j["constats"] if "verdict" in c), 1)]
    faits = arbitrages()
    a_voir = [x for x in tout if x[1]["verdict"]["verdict"] == "discutable" and x[0] not in faits]
    autres = [x for x in tout if x[1]["verdict"]["verdict"] != "discutable"]
    controle = random.Random(GRAINE).sample(autres, min(10, len(autres)))
    out = ["# À trancher", "", 'Réponse dans `arbitrage.json` : `{"<code>": "confirme"}` ou `"refute"`.', ""]
    for titre, liste in (("Discutables", a_voir), ("Contrôle au hasard", controle)):
        out += [f"## {titre} ({len(liste)})", ""]
        for cle, c in sorted(liste, key=lambda x: x[0]):
            out += [f"### {cle} · {c['verdict']['severite']}", "", f"`{c['fichier']}` : {c['titre']}", "", f"- Scénario : {c['scenario']}", f"- Vérification : {c['verdict']['verdict']}, {c['verdict']['preuve']}", ""]
    ecrire(ICI / "arbitrage.md", "\n".join(out))
    print(len(a_voir), "à trancher,", len(controle), "en contrôle :", ICI / "arbitrage.md")


def main() -> int:
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    for nom in ("selection", "cout", "analyse", "arbitrage"):
        q = sp.add_parser(nom)
        if nom == "analyse":
            q.add_argument("--premieres", type=int, default=0, help="lecture limitée aux N premières stories")
    for nom in ("reference", "plan", "lot"):
        q = sp.add_parser(nom)
        q.add_argument("n", type=int)
        if nom == "lot":
            q.add_argument("--plafond", type=float, required=True, help="coût cumulé maximal, en dollars d'équivalent API")
            q.add_argument("--max", type=int, default=2, choices=(1, 2), help="stories en parallèle")
            q.add_argument("--depuis", type=int, default=1, help="rang de la première story, pour deux lots disjoints en parallèle")
    a = p.parse_args()
    if a.cmd == "reference":
        reference(a.n)
    elif a.cmd == "plan":
        for s in utilisables(a.n):
            print(s["id"], s["depot"], s["label"], len(s["sources"]), "fichiers", s["lignes_source"], "lignes", len(s["nouveaux"]), "tests cachés")
    elif a.cmd == "lot":
        return lot(a.n, a.plafond, a.max, a.depuis)
    elif a.cmd == "cout":
        print(f"{cout_total():.2f} $")
    elif a.cmd == "analyse":
        analyse(a.premieres)
    else:
        {"selection": selection, "arbitrage": arbitrage}[a.cmd]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
