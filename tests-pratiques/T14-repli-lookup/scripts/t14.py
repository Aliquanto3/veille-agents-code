"""T14 repli de lookup : bras A (délégation à l'agent lookup, Haiku) contre bras B (lecture en ligne, Opus).

Un run = une session `claude -p` Opus 5.5 (effort medium) dans un clone jetable d'usine-migration-jira-demo :
tour 1 = la question (consigne du bras), tours 2 à 6 = 5 messages de suivi identiques dans les deux bras
(`--resume` de la même session), pour compter la relecture du contexte ajouté sur les tours suivants.

Usage (depuis la racine du dépôt veille-agents-code) :
    uv run python tests-pratiques/T14-repli-lookup/scripts/t14.py preparer
    uv run python tests-pratiques/T14-repli-lookup/scripts/t14.py lancer [--q 1 2] [--reps 1 2]
    uv run python tests-pratiques/T14-repli-lookup/scripts/t14.py mesurer   # mesurer-couts sur toutes les sessions

Au plus 2 sessions à la fois : A et B de la même (question, répétition) tournent ensemble.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from questions import COMMIT, Q  # noqa: E402

DOSSIER = ICI.parent
DONNEES = DOSSIER / "donnees"
USINE = Path(r"C:\Users\Utilisateur\Documents\GitHub\usine-migration-jira-demo")
# Chemin long obligatoire (piège T10b : UTILIS~1 fait refuser des opérations à claude -p).
CLONE = Path(os.environ.get("T14_CLONE", r"C:\Users\Utilisateur\AppData\Local\Temp\claude\t14\usine"))
LOOKUP_PLUGIN = Path.home() / ".claude/plugins/cache/agent-cost-kit/agent-cost-kit/0.16.0/agents/lookup.md"
MESURER = Path.home() / ".claude/plugins/cache/agent-cost-kit/agent-cost-kit/0.16.0/scripts/mesurer_couts.py"
CLAUDE = shutil.which("claude") or "claude"
MODELE = "claude-opus-5-5"
OUTILS = os.environ.get("T14_OUTILS", "Read,Grep,Glob,Bash,Agent")  # "" = jeu d'outils par défaut
# Frais fixes réduits pour tenir le budget (pilotes : 0,16 à 0,21 $ par run, surtout l'écriture du cache 1 h) :
# pas de serveur MCP ni de skills ; l'effet du contexte fixe réel est recalculé dans analyser.py.
STRICT = os.environ.get("T14_STRICT", "1") == "1"
AUTORISES = ["Read", "Grep", "Glob", "Agent", "Bash(grep:*)", "Bash(rg:*)", "Bash(ls:*)", "Bash(find:*)",
             "Bash(cat:*)", "Bash(head:*)", "Bash(tail:*)", "Bash(sed:*)", "Bash(wc:*)", "Bash(git grep:*)",
             "Bash(git log:*)", "Bash(git show:*)"]
REGLAGES = {"claudeMdExcludes": ["**/Utilisateur/.claude/CLAUDE.md"]}
BUDGET_TOUR = "0.60"
SUIVIS = 5
SUIVI = "Message de suivi {k}/5 : rien à faire, réponds seulement « OK »."
ENTETE = ("Question de recherche sur ce dépôt, en lecture seule (ne modifie aucun fichier). ")
CONSIGNES = {
    "A": ("Délègue la recherche à l'agent `lookup` (outil Agent, subagent_type \"lookup\") au lieu de lire le "
          "code toi-même, puis donne la réponse finale en 5 lignes au plus, avec les références `chemin:ligne`."),
    "B": ("Cherche toi-même avec Grep, Glob et Read, sans lancer de sous-agent, puis donne la réponse finale en "
          "5 lignes au plus, avec les références `chemin:ligne`."),
}
# Témoin : même session sans lookup, pour isoler le coût marginal d'un lookup (run − témoin).
OUVERTURE_TEMOIN = "Message d'ouverture : rien à faire, réponds seulement « OK »."


def preparer() -> None:
    """Clone local d'usine au commit fixé ; l'agent lookup du projet est remplacé par celui du plugin."""
    if CLONE.exists():
        print(f"déjà présent : {CLONE}")
        return
    CLONE.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(USINE), str(CLONE)], check=True)
    subprocess.run(["git", "checkout", "-q", COMMIT], cwd=CLONE, check=True)
    shutil.copyfile(LOOKUP_PLUGIN, CLONE / ".claude" / "agents" / "lookup.md")
    print(f"clone prêt : {CLONE} ({COMMIT}), lookup = agent-cost-kit 0.16.0")


def appel(cmd: list[str], entree: str) -> dict:
    t0 = time.time()
    p = subprocess.run(cmd, cwd=CLONE, input=entree, capture_output=True, text=True, encoding="utf-8",
                       timeout=900)
    try:
        brut = json.loads(p.stdout)
    except ValueError:
        brut = {"is_error": True, "stdout_debut": p.stdout[:300]}
    return {"code": p.returncode, "duree_s": round(time.time() - t0, 1), "cout_usd": brut.get("total_cost_usd"),
            "tours": brut.get("num_turns"), "usage": brut.get("usage"), "modelUsage": brut.get("modelUsage"),
            "is_error": brut.get("is_error"), "refus": len(brut.get("permission_denials") or []),
            "result": brut.get("result") or "", "stderr_fin": p.stderr[-300:]}


def base_cmd() -> list[str]:
    cmd = [CLAUDE, "-p", "--model", MODELE, "--effort", "medium", "--output-format", "json",
           "--setting-sources", "project,local", "--settings", json.dumps(REGLAGES),
           "--max-budget-usd", BUDGET_TOUR, "--allowedTools", *AUTORISES]
    if OUTILS:
        cmd += ["--tools", OUTILS]
    if STRICT:
        cmd += ["--strict-mcp-config", "--disable-slash-commands"]
    return cmd


def run(qid: int, bras: str, rep: int) -> dict:
    q = next(x for x in Q if x["id"] == qid)
    rid = f"q{qid:02d}-{bras}-r{rep}"
    session = str(uuid.uuid4())
    debut = datetime.now().astimezone().isoformat(timespec="seconds")
    premier = OUVERTURE_TEMOIN if bras == "T" else ENTETE + CONSIGNES[bras] + "\n\nQuestion : " + str(q["q"])
    tours = [appel(base_cmd() + ["--session-id", session], premier)]
    for k in range(1, SUIVIS + 1):
        tours.append(appel(base_cmd() + ["--resume", session], SUIVI.format(k=k)))
    enreg = {"id": rid, "q": qid, "bras": bras, "rep": rep, "session_id": session, "debut": debut,
             "outils": OUTILS or "défaut", "strict": STRICT, "reponse": tours[0]["result"],
             # total_cost_usd de `claude -p --resume` est cumulé sur la session : le dernier tour donne le total.
             "cout_cli_usd": round(tours[-1]["cout_usd"] or 0, 5),
             "cout_tour1_usd": tours[0]["cout_usd"], "tours": tours}
    (DONNEES / "brut").mkdir(parents=True, exist_ok=True)
    (DONNEES / "brut" / f"{rid}.json").write_text(json.dumps(enreg, ensure_ascii=False, indent=1), encoding="utf-8")
    with (DONNEES / "runs.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({k: v for k, v in enreg.items() if k != "tours"}, ensure_ascii=False) + "\n")
    print(f"{rid} {enreg['cout_cli_usd']:.4f} $ erreurs={[t['is_error'] for t in tours]}", flush=True)
    return enreg


def lancer(qs: list[int], reps: list[int], bras: str = "AB") -> None:
    faits = set()
    if (DONNEES / "runs.jsonl").exists():
        faits = {json.loads(l)["id"] for l in (DONNEES / "runs.jsonl").read_text(encoding="utf-8").splitlines()}
    for rep in reps:
        for qid in qs:
            a_faire = [b for b in bras if f"q{qid:02d}-{b}-r{rep}" not in faits]
            with ThreadPoolExecutor(max_workers=2) as ex:
                list(ex.map(lambda b: run(qid, b, rep), a_faire))


def mesurer() -> None:
    out = DONNEES / "mesures-couts"
    subprocess.run(["uv", "run", "--no-project", "python", str(MESURER), "--projet", str(CLONE), "--out", str(out)],
                   check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["preparer", "lancer", "mesurer"])
    ap.add_argument("--q", type=int, nargs="*", default=[x["id"] for x in Q])
    ap.add_argument("--reps", type=int, nargs="*", default=[1, 2])
    ap.add_argument("--bras", default="AB", help="AB, ou T pour les témoins")
    a = ap.parse_args()
    {"preparer": preparer, "mesurer": mesurer}.get(a.action, lambda: lancer(a.q, a.reps, a.bras))()
