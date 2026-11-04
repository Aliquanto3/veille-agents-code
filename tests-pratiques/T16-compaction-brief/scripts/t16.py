"""T16 compaction par brief : orchestration continue (A) contre une session par story reprise d'un brief (B).

Protocole : ../protocole.md. Usage (depuis la racine du dépôt veille-agents-code) :
    uv run python tests-pratiques/T16-compaction-brief/scripts/t16.py preparer      # dossiers A, B et tests cachés
    uv run python tests-pratiques/T16-compaction-brief/scripts/t16.py lancer        # A et B en parallèle
    uv run python tests-pratiques/T16-compaction-brief/scripts/t16.py evaluer       # tests cachés, puis mesurer-couts
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
DONNEES = ICI.parent / "donnees"
USINE = Path(r"C:\Users\Utilisateur\Documents\GitHub\usine-migration-jira-demo")
# Chemin long obligatoire (piège T10b : UTILIS~1 fait refuser des écritures à claude -p).
RACINE = Path(r"C:\Users\Utilisateur\AppData\Local\Temp\claude\t16")
CACHES = RACINE / "tests-caches"
BASE = "0714669"
REF_COMMITS = ["2463a3e", "9b8a294", "7958ef3", "a88a5f9", "c87e131", "dbee42e"]
EXCLU = "tests/unit/test_composition.py::test_grille_incoherente_refusee_au_chargement"
SPECS = {
    "2.1": "spec-2-1-transport-jira-commun-et-client-lecture.md",
    "2.2": "spec-2-2-adaptateur-jira-cloud-v3-et-vocabulaire-canonique.md",
    "2.3": "spec-2-3-entrepot-duckdb-et-extraction-incrementale.md",
    "2.4": "spec-2-4-adaptateur-jira-data-center-v2-et-selection-par-configuration.md",
}
DOSSIER_SPECS = "_bmad-output/implementation-artifacts"
_CACHE_KIT = Path.home() / ".claude/plugins/cache/agent-cost-kit/agent-cost-kit"
KIT = max(_CACHE_KIT.iterdir(), key=lambda p: tuple(int(x) for x in p.name.split(".")))
MESURER = KIT / "scripts" / "mesurer_couts.py"
CLAUDE = shutil.which("claude") or "claude"
GIT = ["git", "-c", "core.longpaths=true", "-c", "user.name=t16", "-c", "user.email=t16@local"]
REGLAGES = {"claudeMdExcludes": ["**/Utilisateur/.claude/CLAUDE.md"]}
OUTILS = "Read,Edit,Write,Glob,Grep,Bash,Agent"
AUTORISES = ["Read", "Edit", "Write", "Glob", "Grep", "Agent", "Bash(uv:*)", "Bash(git:*)", "Bash(ls:*)",
             "Bash(cat:*)", "Bash(head:*)", "Bash(tail:*)", "Bash(grep:*)", "Bash(date:*)", "Bash(wc:*)"]
BUDGET = {"A": "8", "B": "2.5"}

CHAINE = """Tu es l'orchestrateur d'un run autonome dans ce dépôt (usine-migration-jira-demo). Tu codes peu : tu délègues.
Pour chaque story, enchaîne trois sous-agents avec l'outil Agent, chacun attendu (jamais en arrière-plan) :
1. `agent-cost-kit:dev-story` : implémente la story d'après sa spec, avec ses tests, et commite sur la branche courante ;
2. `agent-cost-kit:second-avis` : relecture adversariale du commit de la story ;
3. `agent-cost-kit:reviewer` avec le paramètre `model: "sonnet"`, en lui transmettant la liste du second avis ; une passe, relancée seulement après correction d'un constat Important (medium ou high réel), 3 passes au plus.
Règles du run : pas de worktree, pas de branche, pas de PR, pas de push, pas de `gh`, aucun appel réseau. Tout se commite sur la branche courante. Tests : `uv run pytest -q --tb=short` (ciblés pendant le travail), lint `uv run ruff check`. Dis-le aux sous-agents dans leur consigne.
Tiens `etat-run.md` à la racine : section `## Journal`, une ligne par étape `- story · étape · résultat · commit` (étapes dev, second-avis, review, blocked). Commite-le après chaque story.
Specs (dans `{dossier}/`) : {specs}.
"""
CONSIGNE = {
    "A": "Implémente les stories 2.1, 2.2, 2.3 et 2.4, dans cet ordre, dans cette même session. Termine par un bilan de 5 lignes.",
    "B": ("Ce run est découpé en une session par story, avec un /clear entre deux. Lis d'abord `etat-run.md`, "
          "en particulier la section `## Brief` si elle existe : c'est ton seul souvenir des sessions précédentes. "
          "Traite UNIQUEMENT la story {story}. Avant de finir, réécris la section `## Brief` de `etat-run.md` "
          "(40 lignes au plus) pour la session suivante : la tâche du run quasi verbatim, l'intention courante, "
          "le plan des stories restantes, et les artefacts utiles (fichiers et modules créés, conventions, décisions, "
          "pièges rencontrés). Pas de récit de la session. Commite `etat-run.md`, puis termine par un bilan de 3 lignes."),
}


def sh(cmd: list[str], cwd: Path | None = None, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, check=True, text=True, encoding="utf-8", capture_output=True, **kw)


def preparer() -> None:
    RACINE.mkdir(parents=True, exist_ok=True)
    sh(["git", "worktree", "prune"], USINE)
    # Référence (stories cherry-pickées sans les fusions de main) -> tests cachés, hors dépôt de veille.
    ref = RACINE / "ref"
    if not ref.exists():
        sh(GIT + ["worktree", "add", "-q", "--detach", str(ref), BASE], USINE)
        for c in REF_COMMITS:
            sh(GIT + ["cherry-pick", "-X", "theirs", "--allow-empty", c], ref)
    fichiers = sh(["git", "diff", "--name-only", BASE, "HEAD", "--", "tests"], ref).stdout.split()
    for f in fichiers:
        (CACHES / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ref / f, CACHES / f)
    (CACHES / "liste.json").write_text(json.dumps(fichiers, indent=1), encoding="utf-8")
    for bras in "AB":
        d = RACINE / bras
        if d.exists():
            print(f"déjà présent : {d}")
            continue
        sh(GIT + ["worktree", "add", "-q", "--detach", str(d), BASE], USINE)
        (d / ".git").unlink()  # coupe le lien vers usine : aucun historique accessible
        sh(["git", "worktree", "prune"], USINE)
        for nom in SPECS.values():
            src = USINE / DOSSIER_SPECS / nom
            (d / DOSSIER_SPECS).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, d / DOSSIER_SPECS / nom)
        (d / "etat-run.md").write_text("# État du run T16\n\n## Journal\n", encoding="utf-8")
        sh(GIT + ["init", "-q"], d)
        sh(GIT + ["add", "-A"], d)
        sh(GIT + ["commit", "-q", "-m", "Base du run (usine 0714669 + specs 2.1 à 2.4)"], d)
        sh(["uv", "sync", "-q"], d)
        print(f"prêt : {d}")
    print(f"tests cachés : {len(fichiers)} fichiers ; kit : {KIT.name}")


def appel(bras: str, prompt: str, etiquette: str) -> dict:
    session = str(uuid.uuid4())
    cmd = [CLAUDE, "-p", "--model", "claude-opus-5-5", "--effort", "medium", "--output-format", "json",
           "--plugin-dir", str(KIT), "--setting-sources", "project,local", "--settings", json.dumps(REGLAGES),
           "--strict-mcp-config", "--tools", OUTILS, "--allowedTools", *AUTORISES,
           "--permission-mode", "acceptEdits", "--max-budget-usd", BUDGET[bras], "--session-id", session]
    debut = datetime.now().astimezone().isoformat(timespec="seconds")
    t0 = time.time()
    p = subprocess.run(cmd, cwd=RACINE / bras, input=prompt, capture_output=True, text=True, encoding="utf-8",
                       timeout=3 * 3600)
    try:
        brut = json.loads(p.stdout)
    except ValueError:
        brut = {"is_error": True, "stdout_debut": p.stdout[:500]}
    enreg = {"bras": bras, "etape": etiquette, "session_id": session, "debut": debut,
             "duree_s": round(time.time() - t0), "code": p.returncode, "cout_cli_usd": brut.get("total_cost_usd"),
             "tours": brut.get("num_turns"), "is_error": brut.get("is_error"), "subtype": brut.get("subtype"),
             "refus": len(brut.get("permission_denials") or []), "modelUsage": brut.get("modelUsage"),
             "result": (brut.get("result") or "")[:2000], "stderr_fin": p.stderr[-500:], "kit": KIT.name}
    DONNEES.mkdir(parents=True, exist_ok=True)
    with (DONNEES / "runs.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(enreg, ensure_ascii=False) + "\n")
    print(f"{bras} {etiquette} {enreg['cout_cli_usd']} $ {enreg['duree_s']} s erreur={enreg['is_error']}", flush=True)
    return enreg


def lancer_bras(bras: str) -> None:
    entete = CHAINE.format(dossier=DOSSIER_SPECS, specs=", ".join(f"{k} → `{v}`" for k, v in SPECS.items()))
    if bras == "A":
        appel("A", entete + "\n" + CONSIGNE["A"], "2.1-2.4")
        return
    for story in SPECS:
        r = appel("B", entete + "\n" + CONSIGNE["B"].format(story=story), story)
        if r["is_error"] and r["subtype"] != "success":
            print(f"B arrêté à la story {story} ({r['subtype']})", flush=True)
            return


def lancer(bras: str) -> None:
    with ThreadPoolExecutor(max_workers=2) as ex:
        list(ex.map(lancer_bras, list(bras)))


def evaluer() -> None:
    fichiers = json.loads((CACHES / "liste.json").read_text(encoding="utf-8"))
    tests = [f for f in fichiers if Path(f).name.startswith("test_")]
    res = {}
    for bras in "AB":
        d = RACINE / bras
        copie = RACINE / f"eval-{bras}"
        if copie.exists():
            shutil.rmtree(copie)
        shutil.copytree(d, copie, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
        for f in fichiers:
            (copie / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(CACHES / f, copie / f)
        p = subprocess.run(["uv", "run", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider", "--deselect", EXCLU,
                            *tests], cwd=copie, capture_output=True, text=True, encoding="utf-8")
        res[bras] = {"fin": p.stdout.strip().splitlines()[-1:],
                     "commits": sh(["git", "log", "--oneline"], d).stdout.count("\n") - 1}
        out = DONNEES / f"mesures-{bras}"
        subprocess.run(["uv", "run", "--no-project", "python", "-I", str(MESURER), "--projet", str(d),
                        "--out", str(out)], check=False)
    (DONNEES / "tests-caches.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["preparer", "lancer", "evaluer"])
    ap.add_argument("--bras", default="AB")
    a = ap.parse_args()
    {"preparer": preparer, "lancer": lambda: lancer(a.bras), "evaluer": evaluer}[a.action]()
    sys.exit(0)
